"""Prospective admission gate v2.1.1; never modifies pinned earlier gateways.

Trust boundary: context is supplied by the integrator from verified frozen inputs,
NOT copied from a claimant's receipt. It pins all evidence hashes and policy
authority. Hashes prove identity, not scholarly truth or reviewer independence.
This checks a documented evidentiary chain; the authority must separately approve
the policy and observe the provenance it pins. Synthetic fixtures are not receipts.
No receipt => no admission. Core admission NEVER grants ML or human certification.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

VERSION = "prospective-admission-2.1.1"
LAYERS = ("structure", "utterances", "claims", "attributions", "questions",
          "positions", "edges", "reconciliation")


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def coordinates(values, label):
    require(isinstance(values, list) and all(isinstance(x, str) and x for x in values),
            label + ": expected explicit coordinate list")
    require(len(values) == len(set(values)), label + ": duplicate coordinate")
    return set(values)


def check_prerequisites(coverage, source_ids):
    """Evaluate actual coordinate sets, never equal-count proxies."""
    source = coordinates(list(source_ids), "source")
    completed = {layer: set() for layer in LAYERS}
    seen = set()
    for row in coverage:
        sid, layer = row["segment_id"], row["layer"]
        require(sid in source and layer in completed, "unknown source coordinate/layer")
        require((sid, layer) not in seen, "duplicate coverage cell")
        seen.add((sid, layer))
        if row["extraction_state"] == "completed":
            completed[layer].add(sid)
    preceding = set.intersection(*(completed[layer] for layer in LAYERS[:-1]))
    violations = completed["reconciliation"] - preceding
    intersection = preceding & completed["reconciliation"]
    return {"gateway_version": VERSION, "pass": not violations,
            "violating_reconciliation_ids": sorted(violations),
            "completed_by_layer": {k: sorted(v) for k, v in completed.items()},
            "completed_intersection": sorted(intersection),
            "remaining_ids": sorted(source - intersection),
            "extraction_complete": bool(source) and all(v == source for v in completed.values())}


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "chronology requires timezone")
    return parsed


def source_spans(rows, source_segments):
    require(isinstance(rows, list) and rows, "expected source-span evidence rows")
    covered = set()
    for row in rows:
        sid = row["segment_id"]
        require(sid in source_segments, "foreign evidence source coordinate")
        text = source_segments[sid]
        require(type(row["start"]) is int and type(row["end"]) is int and
                0 <= row["start"] < row["end"] <= len(text) and
                text[row["start"]:row["end"]] == row["quote"], "source evidence quotation mismatch")
        covered.add(sid)
    return covered


class Evidence:
    def __init__(self, root, approved_hashes):
        self.root = Path(root).resolve()
        self.approved = set(approved_hashes)

    def read(self, ref, kind=None):
        require(isinstance(ref, dict) and set(ref) == {"path", "sha256"}, "invalid artifact reference")
        require(ref["sha256"] in self.approved, "artifact absent from integrator-approved evidence inventory")
        path = (self.root / ref["path"]).resolve()
        require(path.is_relative_to(self.root) and path != self.root, "evidence path escapes root")
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == ref["sha256"], "artifact hash mismatch")
        value = json.loads(raw)
        if kind is not None:
            require(value.get("kind") == kind, "incorrect artifact kind: " + kind)
        return value


def _validate(receipt, context, root, result):
    require(receipt.get("version") == VERSION, "unsupported receipt version")
    for key in ("job_id", "source_sha256", "snapshot_sha256", "schema_sha256", "protocol_sha256"):
        require(receipt.get(key) == context[key], "stale or missing " + key)
    require(not context.get("admission_hold", True), "admission hold unresolved")
    require(receipt.get("coverage_sha256") == digest(context["coverage"]), "coverage binding mismatch")
    require(result["prerequisites"]["pass"], "reconciliation prerequisites failed")
    require(result["extraction_complete"], "required source coverage incomplete")
    ev = Evidence(root, context["approved_evidence_sha256"])
    migration = ev.read(receipt["compatibility"], "prospective_compatibility")
    require(receipt["compatibility"]["sha256"] == context["compatibility_sha256"], "compatibility pin mismatch")
    require(migration["gateway_version"] == VERSION and
            migration["schema_sha256"] == context["schema_sha256"] and
            migration["protocol_sha256"] == context["protocol_sha256"] and
            migration["production_commit"] == context["production_commit"] and
            migration["adoption_authority"] == context["adoption_authority"] and
            migration["historical_replay_policy"] == "preserve_pinned_v1", "compatibility adoption mismatch")
    policy = ev.read(receipt["policy"], "completion_policy")
    require(receipt["policy"]["sha256"] == context["policy_sha256"], "policy pin mismatch")
    require(policy["authority"] == context["adoption_authority"] and policy["job_id"] == context["job_id"],
            "unauthorized completion policy")
    require(policy["source_sha256"] == context["source_sha256"], "policy source mismatch")
    plan = ev.read(receipt["plan"], "source_review_plan")
    require(receipt["plan"]["sha256"] == context["plan_sha256"] == policy["plan_sha256"], "review plan mismatch")
    require(plan["source_sha256"] == context["source_sha256"] and plan["job_id"] == context["job_id"], "plan scope mismatch")
    source = set(context["source_segments"])
    groups = {k: coordinates(plan[k], "plan " + k) for k in ("probability", "endpoint", "risk")}
    target = coordinates(plan["required_ids"], "plan required")
    require(target and target == set.union(*groups.values()) and target <= source, "invalid plan union")
    require(plan["mode"] in ("sampled", "census"), "unknown review mode")
    if plan["mode"] == "census":
        require(target == source, "incomplete census plan")

    readings, read_union = {}, set()
    for bundle in receipt["readings"]:
        reading = ev.read(bundle["reading"], "source_only_reading")
        exposure = ev.read(bundle["exposure"], "observed_exposure")
        rh = bundle["reading"]["sha256"]
        require(rh not in readings, "duplicate reading artifact")
        require(reading["source_sha256"] == context["source_sha256"] and reading["job_id"] == context["job_id"], "reading scope mismatch")
        ids = coordinates(reading["core_ids"], "reading cores")
        require(ids and ids <= source, "foreign reading coordinates")
        require(exposure["reading_sha256"] == rh and exposure["reader_id"] == reading["reader_id"], "exposure subject mismatch")
        require(exposure["observer_authority"] == context["adoption_authority"], "untrusted exposure observer")
        require(exposure["observed_input_sha256"] == reading["input_sha256"] and
                exposure["input_class"] == "source_and_protocol_only" and
                exposure["producer_exposure"] == "none_before_freeze", "source-only exposure not established")
        require(exposure["session_id"] and exposure["observation_refs"], "exposure lacks observed provenance")
        # Evidence refs must resolve; a free-text assertion/boolean is insufficient.
        for ref in exposure["observation_refs"]:
            observation = ev.read(ref, "session_input_observation")
            require(observation["session_id"] == exposure["session_id"] and
                    observation["input_sha256"] == reading["input_sha256"] and
                    observation["observer_authority"] == context["adoption_authority"], "session provenance mismatch")
        require(timestamp(reading["frozen_at"]) <= timestamp(exposure["attested_at"]), "invalid exposure chronology")
        require(ids <= source_spans(reading["source_findings"], context["source_segments"]),
                "reading lacks exact source evidence for its credited cores")
        readings[rh] = (reading, ids)
        read_union |= ids

    compared = set()
    require(set(context["record_source_ids"]) == set(context["record_hashes"]), "record source scope inventory incomplete")
    record_scopes = {key: coordinates(value, "record scope") for key, value in context["record_source_ids"].items()}
    require(all(value and value <= source for value in record_scopes.values()), "record scope empty/foreign")
    for ref in receipt["comparisons"]:
        comparison = ev.read(ref, "exact_version_comparison")
        require(comparison["source_sha256"] == context["source_sha256"] and
                comparison["snapshot_sha256"] == context["snapshot_sha256"] and
                comparison["job_id"] == context["job_id"], "stale comparison")
        require(comparison["reading_sha256"] in readings, "comparison has no validated reading")
        reading, read_ids = readings[comparison["reading_sha256"]]
        require(comparison["comparator_id"] != reading["reader_id"], "reader/comparator not separate")
        require(timestamp(reading["frozen_at"]) < timestamp(comparison["started_at"]) <= timestamp(comparison["finished_at"]), "comparison precedes reading freeze")
        ids = coordinates(comparison["core_ids"], "comparison cores")
        require(ids and ids <= read_ids, "comparison exceeds reading scope")
        require(comparison["findings_sha256"] == context["restrictions_sha256"], "comparison/restriction ledger mismatch")
        require(isinstance(comparison["record_checks"], list) and
                isinstance(comparison["omission_checks"], list), "comparison lacks structured evidence")
        checked_keys = set()
        expected_keys = {key for key, scope in record_scopes.items() if scope & ids}
        for row in comparison["record_checks"]:
            require(row["record_key"] in context["record_hashes"] and
                    context["record_hashes"][row["record_key"]] == row["record_sha256"] and
                    isinstance(row["finding_ids"], list), "comparison record binding mismatch")
            require(row["record_key"] not in checked_keys and row["record_key"] in expected_keys,
                    "duplicate/out-of-scope comparison record")
            require(bool(source_spans(row["source_spans"], context["source_segments"]) & ids & record_scopes[row["record_key"]]),
                    "comparison record source evidence out of scope")
            require(isinstance(row["assessment"], str) and row["assessment"].strip(), "comparison record assessment missing")
            checked_keys.add(row["record_key"])
        require(checked_keys == expected_keys, "comparison record coverage incomplete")
        omission_ids = set()
        for row in comparison["omission_checks"]:
            require(row["segment_id"] in ids and isinstance(row["observation"], str) and
                    row["observation"].strip(), "comparison omission observation missing")
            require(row["segment_id"] in source_spans(row["source_spans"], context["source_segments"]),
                    "comparison omission source evidence missing")
            omission_ids.add(row["segment_id"])
        require(omission_ids == ids, "comparison omission checks incomplete")
        compared |= ids
    result["review"] = {"mode": plan["mode"], "planned": len(target),
                        "reading_in_plan": len(read_union & target), "comparison_in_plan": len(compared & target),
                        "extra_reading_ids": sorted(read_union - target),
                        "missing_reading_ids": sorted(target - read_union),
                        "missing_comparison_ids": sorted(target - compared)}
    require(target <= read_union and target <= compared, "required planned review incomplete")

    restrictions = ev.read(receipt["restrictions"], "applicable_restrictions")
    require(receipt["restrictions"]["sha256"] == context["restrictions_sha256"], "restrictions pin mismatch")
    require(restrictions["snapshot_sha256"] == context["snapshot_sha256"], "stale restriction applicability")
    require(restrictions["entries"] == context["restrictions"], "restriction inventory mismatch")
    permitted = policy["permitted_restrictions"]
    require(set(permitted) == {r["finding_id"] for r in restrictions["entries"]}, "policy restrictions incomplete")
    for row in restrictions["entries"]:
        require(row["subject_type"] in ("producer_record", "reader_record", "source_span", "open_tail"), "unknown restriction subject type")
        require(row["binding_status"] == "exact" and row["snapshot_sha256"] == context["snapshot_sha256"], "stale/unmatched restriction")
        require(permitted[row["finding_id"]]["disposition"] == row["disposition"] and
                permitted[row["finding_id"]]["rationale"].strip(), "restriction not policy-qualified")
        require(row["origin_sha256"] in context["approved_evidence_sha256"] and row["task_consequence"], "restriction lacks evidence/consequence")
        if row["subject_type"] == "producer_record":
            require(context["record_hashes"].get(row["record_key"]) == row["record_sha256"], "stale restriction record")
        if row["disposition"] == "resolved_bounded":
            require(all(context["record_hashes"].get(key) == value for key, value in row["affected_record_hashes"].items()),
                    "stale closure dependency")
            recheck = ev.read(row["applicability_receipt"], "exact_correction_recheck")
            require(recheck["snapshot_sha256"] == context["snapshot_sha256"] and
                    row["finding_id"] in recheck["closed_finding_ids"] and recheck["record_hashes"] == row["affected_record_hashes"], "closure not valid for current records")
    pending = context["pending_context_keys"]
    require(set(policy["permitted_pending_context"]) == set(pending) and
            all(isinstance(v, str) and v.strip() for v in policy["permitted_pending_context"].values()), "pending placements not policy-qualified")

    omissions = ev.read(receipt["omission_evidence"], "source_omission_pass")
    require(omissions["source_sha256"] == context["source_sha256"] and
            omissions["snapshot_sha256"] == context["snapshot_sha256"], "stale omission evidence")
    # Bind each final coverage cell to the last native proposal that wrote it.
    # The caller verifies the chain; the export adapter binds this ordered list
    # to the actual frozen snapshot's proposal hashes.
    originating = {}
    proposal_hashes = set()
    require(context["proposal_refs"], "missing native proposal evidence")
    for ref in context["proposal_refs"]:
        require(ref["sha256"] not in proposal_hashes, "duplicate native proposal")
        proposal_hashes.add(ref["sha256"])
        proposal = ev.read(ref)
        for cell in proposal["coverage"]:
            key = cell["segment_id"], cell["layer"]
            originating[key] = (ref["sha256"], dict(cell, proposal_execution=proposal["execution"]))
    actual = {(r["segment_id"], r["layer"]): r for r in context["coverage"]}
    require(set(originating) == set(actual) and all(originating[k][1] == value for k, value in actual.items()),
            "native proposal coverage does not reconstruct frozen coverage")
    required_cells = {(r["segment_id"], r["layer"]) for r in context["coverage"]
                      if r["extraction_state"] == "completed" and
                      (r["layer"] == "reconciliation" or
                       r["extraction_result"] in ("none_found_after_pass", "not_applicable", "abstained_ambiguous") or
                       not r.get("record_ids"))}
    seen = set()
    for row in omissions["cells"]:
        cell = row["segment_id"], row["layer"]
        require(cell in required_cells and cell not in seen, "unexpected/duplicate omission cell")
        seen.add(cell)
        finding = ev.read(row["source_pass_evidence"], "source_pass_observation")
        require(finding["snapshot_sha256"] == context["snapshot_sha256"] and
                finding["proposal_sha256"] == originating[cell][0] and
                finding["coverage_cell_sha256"] == digest(actual[cell]), "stale source-pass snapshot/proposal/cell binding")
        require(finding["source_sha256"] == context["source_sha256"] and
                finding["segment_id"] == cell[0] and finding["layer"] == cell[1] and
                isinstance(finding["observer_id"], str) and finding["observer_id"] and
                isinstance(finding["observed_features"], list) and finding["observed_features"] and
                all(isinstance(x, str) and x.strip() for x in finding["observed_features"]) and
                isinstance(finding["limitations"], str) and finding["limitations"].strip(), "omission evidence lacks source-based observation")
        text = context["source_segments"][cell[0]]
        require(finding["quote"] and isinstance(finding["start"], int) and isinstance(finding["end"], int) and
                0 <= finding["start"] < finding["end"] <= len(text) and
                text[finding["start"]:finding["end"]] == finding["quote"], "omission source quotation mismatch")
        observations = finding["observations"]
        require(isinstance(observations, list) and observations, "missing substantive source-pass findings")
        observed_ids = set()
        for observation in observations:
            require(isinstance(observation["observation_id"], str) and observation["observation_id"] and
                    observation["observation_id"] not in observed_ids, "missing/duplicate source observation identifier")
            observed_ids.add(observation["observation_id"])
            require(source_spans(observation["source_spans"], context["source_segments"]) == {cell[0]},
                    "source-pass finding has wrong coordinate")
            require(observation["feature_kind"] in ("statement", "question", "reasoning", "attribution", "condition",
                    "alternative_version", "resolution", "narrative", "structure", "other_explicit_source_feature"),
                    "source-pass finding lacks feature classification")
            require(isinstance(observation["assessment"], str) and observation["assessment"].strip() and
                    observation["disposition"] in ("represented", "not_applicable_to_layer", "retained_uncertainty", "corrected_in_snapshot"),
                    "source-pass finding lacks explicit assessment/disposition")
            require(isinstance(observation["record_hashes"], dict) and all(
                context["record_hashes"].get(k) == value and cell[0] in record_scopes.get(k, set())
                for k, value in observation["record_hashes"].items()), "source-pass finding cites stale/out-of-scope records")
            if observation["disposition"] in ("represented", "corrected_in_snapshot"):
                require(observation["record_hashes"], "represented/corrected finding requires exact records")
            if observation["disposition"] == "retained_uncertainty":
                require(observation["finding_ids"] and set(observation["finding_ids"]) <=
                        {r["finding_id"] for r in context["restrictions"]}, "source uncertainty lacks restriction binding")
        require(finding["pass_disposition"] in ("complete_no_additional_omission", "complete_with_supported_uncertainty"),
                "source omission/reconciliation pass unresolved")
        require((finding["pass_disposition"] == "complete_with_supported_uncertainty") ==
                any(o["disposition"] == "retained_uncertainty" for o in observations),
                "source-pass disposition contradicts retained uncertainty")
        if actual[cell]["extraction_result"] == "abstained_ambiguous":
            # A completed abstention remains uncertain until a native correction
            # replaces that result; a prose clearance cannot erase it.
            retained = [o for o in observations if o["disposition"] == "retained_uncertainty"]
            require(retained, "ambiguous abstention lacks retained uncertainty observation")
            cited = {fid for o in retained for fid in o["finding_ids"]}
            require(any(r["finding_id"] in cited and r["disposition"] == "retained_uncertainty" and
                        {"segment_id": cell[0], "layer": cell[1]} in r.get("source_cells", [])
                        for r in context["restrictions"]),
                    "ambiguous abstention lacks exact-cell retained uncertainty restriction")
        if cell[1] == "reconciliation":
            require(coordinates(finding["checked_layers"], "reconciliation checked layers") == set(LAYERS[:-1]),
                    "reconciliation lacks all seven preceding layer checks")
            expected_records = {k: context["record_hashes"][k] for k, scope in record_scopes.items() if cell[0] in scope}
            require(finding["checked_record_hashes"] == expected_records, "reconciliation record inventory incomplete")
    require(seen == required_cells, "source omission-pass evidence incomplete")
    result["core_admitted"] = True
    result["status"] = "POLICY_QUALIFIED_CORE"


def validate_admission(receipt, context, evidence_root):
    """Return fail-closed diagnostics. context must be integrator-verified input.

    See test_admission.py's synthetic fixture for the versioned artifact schema.
    No actual tractate receipt is created or admitted by this module.
    """
    result = {"gateway_version": VERSION, "status": "UNADMITTED", "core_admitted": False,
              "human_certified": False, "ml_eligible": False, "extraction_complete": False,
              "review": None, "errors": []}
    try:
        result["prerequisites"] = check_prerequisites(context["coverage"], context["source_segments"])
        result["extraction_complete"] = result["prerequisites"]["extraction_complete"]
        if receipt is None:
            result["errors"].append("no admission receipt")
            return result
        _validate(receipt, context, evidence_root, result)
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        result["errors"].append(str(error))
    return result
