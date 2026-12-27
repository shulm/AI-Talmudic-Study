"""37-tractate coverage ledger, reconciled by source segment IDs (never by branch totals)."""
from __future__ import annotations

from collections import Counter, defaultdict

from . import ids

LAYERS = ("structure", "utterances", "claims", "attributions", "questions", "positions", "edges", "reconciliation")
RANK = {"c1_compact": 1, "codex_fv2": 1, "gemini_jsonl_v1": 1, "recovered_c4_c5": 2, "recovered_waves": 3}


def build(b, census):
    segs = b.source.segments
    occ = {o["occurrence_id"]: o for o in b.t["occurrences"]}
    cover = defaultdict(lambda: defaultdict(set))
    for s in b.t["occurrence_spans"]:
        if s["span_role"] == "core":
            o = occ[s["occurrence_id"]]
            cover[s["segment_id"]][o["family"]].add(o["occurrence_id"])
    done, partial = {}, {}
    for t, c in census["tractates"].items():
        for s in c["completed_all_layers"]:
            done[s] = c["snapshot_sha256"]
        partial.update(c["partial_layers"])
    passes = defaultdict(dict)
    for p in b.t["unit_passes"]:
        passes[p["occurrence_id"]][p["layer"]] = p["state"]
    exposure = Counter(e["segment_id"] for e in b.t["record_evidence"] if (r := b.rec[e["record_id"]])["revision_id"] == e["revision_id"] and r["version_status"] == "effective")
    canon_rec = Counter(e["segment_id"] for e in b.t["record_evidence"] if b.rec[e["record_id"]]["namespace"] == "canonical" and b.rec[e["record_id"]]["revision_id"] == e["revision_id"]
                        and b.rec[e["record_id"]]["version_status"] == "effective")

    # Overlaps: a production lane is primary; a recovered unit is an alternate when lanes already cover it all.
    pairs = defaultdict(int)
    for s, fams in cover.items():
        lanes = [o for f, v in fams.items() if RANK.get(f) == 1 for o in v]
        waves = [o for f, v in fams.items() if RANK.get(f, 0) > 1 for o in v]
        for w in waves:
            for l in lanes:
                pairs[(w, l)] += 1
        cano = fams.get("canonical", ())
        for o in lanes + waves:
            for c in cano:
                pairs[(o, c)] += 1
    fp = record_fingerprints(b)
    for (x, y), n in sorted(pairs.items()):
        ox, oy = occ[x], occ[y]
        fx, fy = fp.get(x, frozenset()), fp.get(y, frozenset())
        both = len(fx & fy)
        full = n == ox["core_segments"] == oy["core_segments"]
        if fx and fx == fy and full:
            kind = "exact_duplicate_content"
        elif full:
            kind = "same_range_distinct_annotation"
        else:
            kind = "overlapping_coverage"
        b.add("occurrence_overlaps", occurrence_id=x, other_occurrence_id=y, shared_core_segments=n, shared_identical_records=both, records=len(fx), other_records=len(fy), classification=kind,
              disposition="both_retained_unmerged")
    alt = 0
    core = defaultdict(list)
    for s in b.t["occurrence_spans"]:
        if s["span_role"] == "core":
            core[s["occurrence_id"]].append(s["segment_id"])
    for oid, ss in core.items():
        o = occ[oid]
        if RANK.get(o["family"], 0) > 1:
            hit = sum(any(RANK.get(f) == 1 for f in cover[s]) for s in ss)
            if hit * 2 > len(ss):
                o["analysis_role"] = "overlapping_alternate"
                alt += 1
        elif o["family"] == "canonical" and o["unit_type"] == "canonical_nested_structure":
            o["analysis_role"] = "nested_structure"
    led = {t: Counter() for t in b.source.by_tractate}
    for t, order in b.source.by_tractate.items():
        for s in order:
            fams = cover.get(s, {})
            lane = sorted(o for f, v in fams.items() if RANK.get(f) == 1 for o in v)
            rec = sorted(o for f, v in fams.items() if RANK.get(f, 0) > 1 for o in v)
            cstate = "completed_unqualified" if s in done else "partial_layers" if s in partial else "none"
            if cstate == "completed_unqualified":
                state = "canonical_unqualified"
            elif lane:
                state = "provisional_lane"
            elif rec:
                state = "provisional_recovered"
            else:
                state = "outside_current_artifacts"
            layer_state = {}
            for l in LAYERS:
                vals = {passes[o].get(l) for o in lane + rec if passes.get(o)} - {None}
                layer_state[l] = "canonical_completed_unqualified" if s in done else ("+".join(sorted(vals)) if vals else ("producer_does_not_record_pass_state" if lane or rec else "not_produced"))
            b.add("coverage", segment_id=s, tractate=t, ref=segs[s].ref, state=state, canonical_state=cstate, canonical_snapshot=done.get(s), lane_occurrences=lane, recovered_occurrences=rec, effective_records=exposure.get(s, 0),
                  canonical_records=canon_rec.get(s, 0), layer_state=layer_state, admitted=False, ml_eligible=False, review_state="unreviewed")
            c = led[t]
            c["inventory"] += 1
            c[state] += 1
            c["lane_and_recovered_overlap"] += bool(lane and rec)
            c["canonical_and_provisional_overlap"] += bool(s in done and (lane or rec))
            c["represented_by_records"] += bool(exposure.get(s))
            c["canonical_without_effective_record"] += bool(s in done and not canon_rec.get(s))
    holds = defaultdict(list)
    for r in b.t["restrictions"]:
        if r["scope_type"] == "tractate":
            holds[r["tractate"]].append(r["kind"])
    for t in sorted(led):
        c = led[t]
        comb = c["inventory"] - c["outside_current_artifacts"]
        b.add("coverage_ledger", tractate=t, inventory=c["inventory"], canonical_recorded=len(census["tractates"][t]["completed_all_layers"]), canonical_unqualified=c["canonical_unqualified"], provisional_lane=c["provisional_lane"],
              provisional_recovered_net=c["provisional_recovered"], combined_represented=comb, outside_current_artifacts=c["outside_current_artifacts"], coverage_percent=round(100 * comb / c["inventory"], 2),
              full_artifact_coverage=c["outside_current_artifacts"] == 0, lane_recovered_overlap=c["lane_and_recovered_overlap"], canonical_provisional_overlap=c["canonical_and_provisional_overlap"],
              segments_with_effective_records=c["represented_by_records"], canonical_segments_without_effective_record=c["canonical_without_effective_record"], admitted=False, ml_eligible=False, holds=holds.get(t, []))


def record_fingerprints(b):
    out = defaultdict(set)
    for r in b.rec.values():
        if r["version_status"] == "effective" and r["occurrence_id"] and r["kind"] != "relation":
            out[r["occurrence_id"]].add(ids.content_sha([r["kind"], r["text"]])[:16])
    return {k: frozenset(v) for k, v in out.items()}
