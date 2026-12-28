"""Corpus-wide acceptance checks (assignment section 11). They establish integrity, not semantic correctness."""
from __future__ import annotations

from collections import Counter, defaultdict

from . import schema, vocab


def run(b, manifest):
    out = []
    t = b.t
    segs = b.source.segments
    rev = {r["revision_id"]: r for r in t["records"]}
    eff = [r for r in t["records"] if r["version_status"] == "effective"]

    def check(name, bad, **info):
        bad = list(bad)
        out.append(dict(check=name, status="FAIL" if bad else "PASS", failures=len(bad), sample=[str(x)[:200] for x in bad[:5]], **info))

    attached = {r["relation_id"]: r for r in t["relations"] if r["derivation"] == "detached_link_file"}
    active = [a for a in t["detached_assertions"] if a["manifest_sha256"]]
    expected = Counter(getattr(b, "active_links", {}).items())
    seen = Counter((a["filename"], a["manifest_sha256"]) for a in active)
    bad = list((expected - seen) + (seen - expected))
    for a in active:
        row = attached.get(a["relation_id"], {})
        if not ((a["disposition"] == "effective" and row.get("version_status") == "effective" and row.get("endpoint_state") == "resolved")
                or (a["disposition"] in ("excluded_moved_endpoint", "unresolved_endpoint") and row.get("version_status") == "excluded")):
            bad.append(a["filename"])
    check("active_detached_manifest", bad, dispositions=dict(Counter(a["disposition"] for a in active)))
    dup = []
    for name, d in schema.TABLES.items():
        if d["pk"] and t.get(name):
            c = Counter(tuple(r[k] for k in d["pk"]) for r in t[name])
            dup += [(name, k) for k, n in c.items() if n > 1]
    check("primary_keys_unique", dup)
    broken = []
    for name, d in schema.TABLES.items():
        for c, target in d["fk"].items():
            tt, tc = target.split(".")
            have = set(segs) if tt == "source_segments" else {r[tc] for r in t[tt]}
            broken += [(name, c, r[c]) for r in t.get(name, []) if r.get(c) is not None and r[c] not in have]
    check("foreign_keys_resolve", broken)
    native = defaultdict(set)
    for a in t["aliases"]:
        native[(a["object_type"], a["native_id"])].add(a["object_id"])
    check("aliases_resolve", ((a["native_id"]) for a in t["aliases"] if (a["object_type"] == "record" and a["object_id"] not in b.rec) or (a["object_type"] == "occurrence" and a["object_id"] not in b.occ)),
          reused_native_ids=sum(len(v) > 1 for v in native.values()))
    arts = {a["artifact_id"] for a in t["artifacts"]}
    check("records_resolve_to_artifact", (r["revision_id"] for r in t["records"] if r["artifact_id"] not in arts))
    no_seg = [r for r in t["records"] if r["first_segment_id"] is None]
    check("records_resolve_to_source", (r["revision_id"] for r in no_seg if r["occurrence_id"] is None and r["kind"] != "relation"), records_located_only_through_their_unit=len(no_seg))
    check("evidence_segments_known", (e["revision_id"] for e in t["record_evidence"] if e["segment_id"] not in segs))
    check("evidence_in_record_tractate", (e["revision_id"] for e in t["record_evidence"] if e["segment_id"] in segs and segs[e["segment_id"]].tractate != rev[e["revision_id"]]["tractate"]))
    if b.source.has_text:
        check("exact_quotes_match_pinned_source", (e["revision_id"] for e in t["record_evidence"] if e["start_char"] is not None and segs[e["segment_id"]].raw[e["start_char"]:e["end_char"]] != e["quote"]))
        check("no_quote_mismatch", ((e["revision_id"], e["match_state"]) for e in t["record_evidence"] if e["match_state"] in ("mismatch", "unknown_segment")),
              spelling_or_markup_only=sum(e["match_state"] == "normalized_match" for e in t["record_evidence"]))
    ends = [r for r in t["relations"] if r["endpoint_state"] == "resolved"]
    check("relation_endpoints_exist", (r["relation_id"] for r in ends if r["src_record_id"] not in b.rec or r["tgt_record_id"] not in b.rec), explicitly_unresolved=sum(r["endpoint_state"] != "resolved" for r in t["relations"]))
    n = Counter(r["record_id"] for r in eff)
    check("at_most_one_effective_revision", (k for k, v in n.items() if v > 1), effective=len(eff), historical=len(t["records"]) - len(eff))
    st = Counter(p["status"] for p in t["patch_events"])
    check("corrections_replayed", (p["patch_event_id"] for p in t["patch_events"] if p["status"].startswith(("unresolved", "rejected"))), statuses=dict(sorted(st.items())))
    check("record_patches_have_result", (p["patch_event_id"] for p in t["patch_events"] if p["status"] == "applied" and p["target_kind"] == "record" and not p.get("result_revision_ids")))
    check("producer_replay_hashes", (r["scope_id"] for r in t["review_events"] if r["scope_type"] == "replay_hash_validation" and r["verdict"] != "PASS"))
    check("restrictions_bound", (r["restriction_id"] for r in t["restrictions"] if r["scope_id"] is None or (r["scope_type"] == "record" and r["scope_id"] not in b.rec)), restrictions=len(t["restrictions"]))
    check("assessed_records_present", (r["scope_id"] for r in t["review_events"] if r["reviewer"].startswith("dataset_v1_builder") and r["scope_type"] == "record" and r["scope_id"] not in b.rec))
    check("sanhedrin_hold_present", [] if any(r["scope_id"] == "Sanhedrin" and r["kind"] == "expansion_hold" for r in t["restrictions"]) else ["Sanhedrin"])
    tr = {x["revision_id"]: x for x in t["transmissions"]}
    raw_tr = defaultdict(int)
    for p in t["record_payloads"]:
        q = p["payload"]
        if q.get("transmitter") or any(isinstance(r, dict) and vocab.role(r.get("role"))[0] == "transmitter" and (r.get("surface") or r.get("name")) for r in q.get("roles") or []):
            raw_tr[p["revision_id"]] += 1
    check("recorded_transmitter_never_absent", (k for k in raw_tr if tr.get(k, {}).get("state") != "present"), records_with_transmitter=len(raw_tr))
    check("absent_only_with_explicit_basis", (x["transmission_id"] for x in t["transmissions"] if x["state"] == "absent" and x["basis"] not in ("producer_field_explicit_null", "producer_chain_contains_only_the_authority")))
    check("reporter_or_quoted_never_holder", (a["attribution_id"] for a in t["attributions"] if a["role"] == "holder" and a["role_raw"] not in ("holder", "position_holder")))
    check("combined_role_not_promoted", (a["attribution_id"] for a in t["attributions"] if a["role_raw"] == "holder_or_speaker" and a["role"] not in ("holder_or_speaker", "commentator")))
    com = {p["person_id"] for p in t["persons"] if p["category"] == "modern_commentator"}
    check("commentator_not_primary_holder", (a["attribution_id"] for a in t["attributions"] if a["person_id"] in com and a["role"] in ("holder", "holder_or_speaker", "speaker")))
    check("commentary_flagged", (r["revision_id"] for r in t["records"] if r["origin"] == "commentary_attributed" and not r["commentary_derived"]))
    hasc = {c["revision_id"] for c in t["conditions"]}
    check("empty_conditions_not_unconditional", (r["revision_id"] for r in t["records"] if (r["conditions_state"] == "recorded") != (r["revision_id"] in hasc)), states=dict(sorted(Counter(r["conditions_state"] for r in eff).items())))
    check("inventory_complete", [] if len(t["coverage"]) == len(segs) == 81793 and len(t["coverage_ledger"]) == 37 else [len(t["coverage"])])
    can = sum(x["canonical_unqualified"] for x in t["coverage_ledger"])
    check("recorded_canonical_represented", [] if can == 12756 and not sum(x["canonical_segments_without_effective_record"] for x in t["coverage_ledger"]) else [can], canonical=can)
    check("coverage_states_partition", (x["tractate"] for x in t["coverage_ledger"] if x["canonical_unqualified"] + x["provisional_lane"] + x["provisional_recovered_net"] + x["outside_current_artifacts"] != x["inventory"]))
    pend = {p["record_id"] for p in t["pending_context"]}
    memb = {m["record_id"] for m in t["occurrence_memberships"]}
    check("every_record_has_unit_or_is_pending", (r["record_id"] for r in eff if r["occurrence_id"] is None and r["record_id"] not in memb and r["record_id"] not in pend), pending=len(pend))
    gm = Counter((m["group_type"], m["occurrence_id"]) for m in t["group_memberships"])
    check("group_membership_complete", [(k, o) for k in ("text_reuse", "leakage", "thematic") for o in b.occ if gm[(k, o)] != 1])
    of = b.group_of
    check("edge_endpoints_share_group", (e["edge_id"] for e in t["parallel_edges"] for g in e["used_in"] if of[g][e["src_occurrence_id"]] != of[g][e["tgt_occurrence_id"]]))
    sp = {}
    for m in t["group_memberships"]:
        if m["group_type"] == "leakage":
            sp[m["occurrence_id"]] = m["split"]
    segsplit = defaultdict(set)
    for s in t["occurrence_spans"]:
        if s["span_role"] == "core":
            segsplit[s["segment_id"]].add(sp[s["occurrence_id"]])
    check("no_source_segment_in_two_splits", (k for k, v in segsplit.items() if len(v) > 1), split_occurrences=dict(sorted(Counter(sp.values()).items())))
    check("no_admission_or_ml_upgrade", [x for n in ("records", "occurrences", "coverage", "coverage_ledger") for x in t[n] if x.get("ml_eligible") or x.get("admitted")][:5])
    check("no_review_grants_admission", (r["review_event_id"] for r in t["review_events"] if r["grants_admission"]))
    check("decision_candidates_ineligible", (d["example_id"] for d in t["decision_candidates"] if d["eligible"] or not d["exclusion_reasons"]), candidates=len(t["decision_candidates"]))
    check("target_name_absent_from_learner_input", (d["example_id"] for d in t["decision_candidates"] if len(d["evaluator"]["target_surface"] or "") > 3 and d["evaluator"]["target_surface"] in str(d["learner_input"])))
    return out
