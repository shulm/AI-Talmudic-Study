"""Synthetic gateway tests; fixtures do NOT certify or admit any real tractate."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from admission211 import LAYERS, VERSION, check_prerequisites, digest, validate_admission


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ctx = dict(job_id="synthetic", source_sha256="source", snapshot_sha256="snapshot",
                        schema_sha256="schema", protocol_sha256="protocol", production_commit="v1pin",
                        adoption_authority="coordinator", admission_hold=False,
                        source_segments={"s1": "אמר רב", "s2": "אמר שמואל"},
                        approved_evidence_sha256=[], restrictions=[], record_hashes={}, record_source_ids={}, pending_context_keys=[])
        self.ctx["coverage"] = [dict(segment_id=s, layer=l, extraction_state="completed",
                                     extraction_result="none_found_after_pass") for s in ("s1", "s2") for l in LAYERS]
        selected_ids = ["s1", "s2"]
        if getattr(self, "records_found_tail", False):
            selected_ids = ["s1"]
            self.ctx["record_hashes"] = {"r2": "synthetic-record-hash"}
            self.ctx["record_source_ids"] = {"r2": ["s2"]}
            for cell in self.ctx["coverage"]:
                if cell["segment_id"] == "s2" and cell["layer"] in ("claims", "reconciliation"):
                    cell.update(extraction_result="records_found", record_ids=["r2"])
        execution = dict(agent_id="synthetic-producer", model_id=None, route="fixture_only")
        proposal = self.save("native_proposal", dict(coverage=copy.deepcopy(self.ctx["coverage"]), execution=execution))
        self.ctx["proposal_refs"] = [proposal]
        for cell in self.ctx["coverage"]:
            cell["proposal_execution"] = execution
        self.snapshot_ref = self.save("snapshot", dict(coverage=self.ctx["coverage"], proposals=[proposal["sha256"]]))
        self.ctx["snapshot_sha256"] = self.snapshot_ref["sha256"]
        self.receipt = {k: self.ctx[k] for k in ("job_id", "source_sha256", "snapshot_sha256", "schema_sha256", "protocol_sha256")}
        self.receipt.update(version=VERSION, coverage_sha256=digest(self.ctx["coverage"]))
        self.receipt["compatibility"] = self.save("compatibility", dict(kind="prospective_compatibility",
            gateway_version=VERSION, schema_sha256="schema", protocol_sha256="protocol", production_commit="v1pin",
            adoption_authority="coordinator", historical_replay_policy="preserve_pinned_v1"))
        self.ctx["compatibility_sha256"] = self.receipt["compatibility"]["sha256"]
        self.receipt["plan"] = self.save("plan", dict(kind="source_review_plan", job_id="synthetic", source_sha256="source",
            mode="census" if len(selected_ids) == 2 else "sampled", probability=["s1"], endpoint=["s2"] if len(selected_ids) == 2 else [], risk=[], required_ids=selected_ids))
        self.ctx["plan_sha256"] = self.receipt["plan"]["sha256"]
        self.receipt["policy"] = self.save("policy", dict(kind="completion_policy", authority="coordinator", job_id="synthetic",
            source_sha256="source", plan_sha256=self.ctx["plan_sha256"], permitted_restrictions={}, permitted_pending_context={}))
        self.ctx["policy_sha256"] = self.receipt["policy"]["sha256"]
        self.receipt["restrictions"] = self.save("restrictions", dict(kind="applicable_restrictions", snapshot_sha256="snapshot", entries=[]))
        self.ctx["restrictions_sha256"] = self.receipt["restrictions"]["sha256"]
        spans = [dict(segment_id=s, start=0, end=len(text), quote=text) for s, text in self.ctx["source_segments"].items()]
        reading = self.save("reading", dict(kind="source_only_reading", job_id="synthetic", source_sha256="source",
            reader_id="readerA", input_sha256="input", core_ids=selected_ids, frozen_at="2026-11-30T10:00:00Z", source_findings=[x for x in spans if x["segment_id"] in selected_ids]))
        observation = self.save("observation", dict(kind="session_input_observation", session_id="sessionA", input_sha256="input", observer_authority="coordinator"))
        exposure = self.save("exposure", dict(kind="observed_exposure", reading_sha256=reading["sha256"], reader_id="readerA",
            observer_authority="coordinator", observed_input_sha256="input", input_class="source_and_protocol_only",
            producer_exposure="none_before_freeze", session_id="sessionA", observation_refs=[observation], attested_at="2026-11-30T10:01:00Z"))
        self.receipt["readings"] = [dict(reading=reading, exposure=exposure)]
        self.receipt["comparisons"] = [self.save("comparison", dict(kind="exact_version_comparison", job_id="synthetic",
            source_sha256="source", snapshot_sha256="snapshot", reading_sha256=reading["sha256"], comparator_id="comparatorB",
            started_at="2026-11-30T10:02:00Z", finished_at="2026-11-30T10:03:00Z", core_ids=selected_ids,
            findings_sha256=self.ctx["restrictions_sha256"], record_checks=[],
            omission_checks=[dict(segment_id=s, observation="Synthetic no-record finding compared against source reading",
                                 source_spans=[span for span in spans if span["segment_id"] == s]) for s in selected_ids]))]
        cells = []
        for index, cell in enumerate(self.ctx["coverage"]):
            s, layer = cell["segment_id"], cell["layer"]
            if cell["extraction_result"] == "records_found" and layer != "reconciliation":
                continue
            text = self.ctx["source_segments"][s]
            record_bindings = {k: self.ctx["record_hashes"][k] for k, scope in self.ctx["record_source_ids"].items() if s in scope}
            ref = self.save("omission_" + str(index), dict(kind="source_pass_observation", source_sha256="source", segment_id=s,
                snapshot_sha256="snapshot", proposal_sha256=proposal["sha256"], coverage_cell_sha256=digest(cell),
                checked_layers=list(LAYERS[:-1]), checked_record_hashes=record_bindings, pass_disposition="complete_no_additional_omission",
                observations=[dict(observation_id="synthetic_"+str(index), feature_kind="attribution",
                    assessment="Synthetic fixture: the explicit speech attribution is outside this artificial layer's modeled record inventory; no real scholarly judgment is asserted",
                    disposition="not_applicable_to_layer", record_hashes={}, finding_ids=[],
                    source_spans=[dict(segment_id=s, start=0, end=len(text), quote=text)])],
                layer=layer, observer_id="sourcePassReader", observed_features=["Synthetic fixture only"], limitations="Not real scholarly evidence",
                start=0, end=len(text), quote=text))
            cells.append(dict(segment_id=s, layer=layer, source_pass_evidence=ref))
        self.receipt["omission_evidence"] = self.save("omissions", dict(kind="source_omission_pass", source_sha256="source", snapshot_sha256="snapshot", cells=cells))

    def save(self, name, value):
        def replace(v):
            if isinstance(v, dict):
                return {k: replace(x) for k, x in v.items()}
            if isinstance(v, list):
                return [replace(x) for x in v]
            return self.ctx["snapshot_sha256"] if v == "snapshot" else v
        value = replace(value)
        raw = json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
        path = name + ".json"
        (self.root / path).write_bytes(raw)
        sha = hashlib.sha256(raw).hexdigest()
        self.ctx["approved_evidence_sha256"].append(sha)
        return dict(path=path, sha256=sha)

    def mutate(self, ref, **changes):
        data = json.loads((self.root / ref["path"]).read_bytes())
        data.update(changes)
        return self.save(Path(ref["path"]).stem + "_changed", data)

    def result(self):
        return validate_admission(self.receipt, self.ctx, self.root)

    def rejected(self, substring):
        out = self.result()
        self.assertFalse(out["core_admitted"], out)
        self.assertIn(substring, str(out["errors"]))
        self.assertFalse(out["ml_eligible"])

    def test_qualified_synthetic_receipt_does_not_enable_ml_or_human_certification(self):
        out = self.result()
        self.assertTrue(out["core_admitted"], out)
        self.assertEqual(out["review"]["comparison_in_plan"], 2)
        self.assertFalse(out["ml_eligible"])
        self.assertFalse(out["human_certified"])

    def test_default_and_boolean_only_fail_closed(self):
        self.assertFalse(validate_admission(None, self.ctx, self.root)["core_admitted"])
        self.receipt = {"version": VERSION, "all_checks_passed": True}
        self.rejected("job_id")

    def test_reconciliation_only_cannot_complete(self):
        rows = [dict(segment_id="s1", layer="reconciliation", extraction_state="completed")]
        out = check_prerequisites(rows, ["s1", "s2"])
        self.assertFalse(out["pass"])
        self.assertEqual(out["violating_reconciliation_ids"], ["s1"])

    def test_equal_counts_do_not_prove_same_coordinates(self):
        rows = [dict(segment_id="s1" if l != "edges" else "s2", layer=l, extraction_state="completed") for l in LAYERS]
        out = check_prerequisites(rows, ["s1", "s2"])
        self.assertFalse(out["pass"])
        self.assertEqual(out["completed_intersection"], [])

    def test_duplicate_coverage_rejected(self):
        self.ctx["coverage"].append(copy.deepcopy(self.ctx["coverage"][0]))
        self.rejected("duplicate coverage")

    def test_stale_snapshot(self):
        self.receipt["snapshot_sha256"] = "old"
        self.rejected("snapshot")

    def test_hold(self):
        self.ctx["admission_hold"] = True
        self.rejected("hold")

    def test_tampered_artifact(self):
        (self.root / self.receipt["plan"]["path"]).write_text("{}")
        self.rejected("hash mismatch")

    def test_unapproved_self_authored_policy(self):
        self.ctx["approved_evidence_sha256"].remove(self.receipt["policy"]["sha256"])
        self.rejected("approved evidence")

    def test_path_escape(self):
        self.receipt["compatibility"]["path"] = "../outside.json"
        self.rejected("escapes root")

    def test_comparison_before_freeze(self):
        self.receipt["comparisons"][0] = self.mutate(self.receipt["comparisons"][0], started_at="2026-11-30T09:59:00Z")
        self.rejected("precedes reading")

    def test_same_reader_comparator(self):
        self.receipt["comparisons"][0] = self.mutate(self.receipt["comparisons"][0], comparator_id="readerA")
        self.rejected("not separate")

    def test_incomplete_review_is_not_admission(self):
        self.receipt["comparisons"][0] = self.mutate(self.receipt["comparisons"][0], core_ids=["s1"], omission_checks=[dict(segment_id="s1", observation="checked",
            source_spans=[dict(segment_id="s1", start=0, end=6, quote="אמר רב")])])
        self.rejected("planned review incomplete")

    def test_empty_record_checks_cannot_review_existing_records(self):
        self.ctx["record_hashes"] = {"record1": "hash1"}
        self.ctx["record_source_ids"] = {"record1": ["s1"]}
        self.rejected("record coverage incomplete")

    def test_omission_comment_without_source_evidence_rejected(self):
        self.receipt["comparisons"][0] = self.mutate(self.receipt["comparisons"][0], omission_checks=[dict(segment_id="s1", observation="checked", source_spans=[])])
        self.rejected("source-span evidence")

    def test_comparison_stale(self):
        self.receipt["comparisons"][0] = self.mutate(self.receipt["comparisons"][0], snapshot_sha256="old")
        self.rejected("stale comparison")

    def test_rationale_without_source_omission_evidence(self):
        self.receipt["omission_evidence"] = self.mutate(self.receipt["omission_evidence"], cells=[], rationale="All passes checked")
        self.rejected("omission-pass evidence incomplete")

    def test_pending_placement_requires_explicit_policy(self):
        self.ctx["pending_context_keys"] = ["synthetic:claim:1"]
        self.rejected("pending placements")

    def test_incomplete_source_coverage(self):
        self.ctx["coverage"] = self.ctx["coverage"][:-1]
        self.receipt["coverage_sha256"] = digest(self.ctx["coverage"])
        self.rejected("source coverage incomplete")

    def test_missing_session_observation_not_boolean_substitute(self):
        bundle = self.receipt["readings"][0]
        bundle["exposure"] = self.mutate(bundle["exposure"], observation_refs=[], independent=True)
        self.rejected("observed provenance")

    def bundle_fixture(self):
        import successor
        self.ctx.update(source_manifest_sha256="source_manifest", contract_sha256="contract", release_restriction_ids=[])
        receipt_ref = self.save("receipt", self.receipt)
        context_ref = self.save("context", self.ctx)
        bundle = self.save("bundle", dict(format_version="2.0", base_output_manifest_sha256="base", jobs=[
            dict(job_id="synthetic", context=context_ref, receipt=receipt_ref, snapshot=self.snapshot_ref, evidence_root=".")]))
        args = [self.root / bundle["path"], bundle["sha256"],
                dict(source_manifest_sha256="source_manifest", contract_sha256="contract"), "base",
                {"synthetic": dict(snapshot_sha256=self.ctx["snapshot_sha256"], excluded_records=0)},
                [dict(job_id="synthetic", id=s, text_sha256=hashlib.sha256(t.encode()).hexdigest()) for s, t in self.ctx["source_segments"].items()],
                {}, [], [], dict(scope="complete_for_admission")]
        return successor, args

    def test_export_adapter_admits_only_validated_bundle(self):
        module, args = self.bundle_fixture()
        accepted, bound = module.admission_bundle(*args)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(bound, args[1])
        self.assertFalse(accepted[0]["result"]["ml_eligible"])
        self.assertEqual(module.admission_bundle(None, None, *args[2:]), ([], None))

    def test_export_adapter_rejects_unknown_job_and_missing_authority_pin(self):
        module, args = self.bundle_fixture()
        args[1] = None
        with self.assertRaisesRegex(ValueError, "authority-supplied hash"):
            module.admission_bundle(*args)
        module, args = self.bundle_fixture()
        args[4] = {}
        with self.assertRaisesRegex(ValueError, "Unknown/duplicate"):
            module.admission_bundle(*args)

    def test_export_adapter_rejects_stale_base_and_partial_overlay(self):
        module, args = self.bundle_fixture()
        args[4]["synthetic"]["snapshot_sha256"] = "stale"
        with self.assertRaisesRegex(ValueError, "snapshot/job differs"):
            module.admission_bundle(*args)
        module, args = self.bundle_fixture()
        args[-1] = dict(scope="partial_evidence_only")
        with self.assertRaisesRegex(ValueError, "Partial review"):
            module.admission_bundle(*args)

    def tail_fixture(self):
        fixture = AdmissionTests()
        fixture.records_found_tail = True
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        return fixture

    def test_sampled_review_with_full_production_reconciliation_is_allowed(self):
        f = self.tail_fixture()
        out = f.result()
        self.assertTrue(out["core_admitted"], out)
        self.assertEqual(out["review"]["planned"], 1)

    def test_records_found_reconciliation_still_requires_source_observation(self):
        f = self.tail_fixture()
        evidence = json.loads((f.root / f.receipt["omission_evidence"]["path"]).read_bytes())
        f.receipt["omission_evidence"] = f.mutate(f.receipt["omission_evidence"],
            cells=[x for x in evidence["cells"] if not (x["segment_id"] == "s2" and x["layer"] == "reconciliation")])
        f.rejected("source omission-pass evidence incomplete")

    def change_observation(self, **changes):
        data = json.loads((self.root / self.receipt["omission_evidence"]["path"]).read_bytes())
        row = next(x for x in data["cells"] if x["layer"] == "reconciliation")
        row["source_pass_evidence"] = self.mutate(row["source_pass_evidence"], **changes)
        self.receipt["omission_evidence"] = self.save("omissions_changed", data)

    def test_reconciliation_generic_rationale_not_substantive_evidence(self):
        self.change_observation(observations=[], rationale="All source checked")
        self.rejected("substantive source-pass")

    def test_source_pass_stale_snapshot_proposal_or_cell_rejected(self):
        for field in ("snapshot_sha256", "proposal_sha256", "coverage_cell_sha256"):
            with self.subTest(field=field):
                f = self.tail_fixture()
                f.change_observation(**{field: "stale"})
                f.rejected("snapshot/proposal/cell")

    def test_reconciliation_requires_seven_layer_checks(self):
        self.change_observation(checked_layers=["claims"])
        self.rejected("seven preceding layer")

    def test_source_pass_cannot_claim_unresolved_omission_complete(self):
        self.change_observation(pass_disposition="unresolved_missing_records")
        self.rejected("pass unresolved")

    def test_native_proposal_coverage_binding_rejected(self):
        self.ctx["proposal_refs"] = []
        self.rejected("native proposal evidence")

    def test_native_proposal_cannot_assert_different_coverage(self):
        self.ctx["proposal_refs"][0] = self.mutate(self.ctx["proposal_refs"][0], coverage=[])
        self.rejected("does not reconstruct frozen coverage")

    def test_reconciliation_cannot_skip_existing_record_inventory(self):
        f = self.tail_fixture()
        ledger = json.loads((f.root / f.receipt["omission_evidence"]["path"]).read_bytes())
        row = next(x for x in ledger["cells"] if x["segment_id"] == "s2" and x["layer"] == "reconciliation")
        row["source_pass_evidence"] = f.mutate(row["source_pass_evidence"], checked_record_hashes={})
        f.receipt["omission_evidence"] = f.save("omission_missing_inventory", ledger)
        f.rejected("record inventory incomplete")


if __name__ == "__main__":
    unittest.main()
