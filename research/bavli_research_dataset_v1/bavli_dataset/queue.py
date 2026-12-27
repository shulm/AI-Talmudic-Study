"""Targeted enrichment queue and source-checked repair proposals (never applied automatically)."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

from . import ids

PRIORITY = {"confirmed_omission": 1, "assessed_defect": 1, "constructed_view_attributed": 2, "unresolved_name": 3, "repair_proposal": 1, "low_extraction_density": 2, "transmission_unknown_marker": 2, "edge_pass_without_relations": 3, "unresolved_relation_endpoint": 3, "unmerged_overlap": 4}


def build(b, root: Path):
    def item(kind, scope_type, scope_id, tractate, action, **detail):
        b.add("enrichment_queue", queue_id=ids.derived_id("enq_", kind, scope_id, action), priority=PRIORITY[kind], kind=kind, scope_type=scope_type, scope_id=scope_id, tractate=tractate, action=action, detail=detail, state="open",
              authorizes_production=False)

    for f in b.t["quality_flags"]:
        item(f["flag_type"], "producer_batch" if f["producer_batch"] else "occurrence", f"{f['namespace']}|{f['producer_batch'] or f['occurrence_ids'][0]}", f["tractate"],
             "Restore the confirmed omission from the source" if f["confirmed_omission"] else "Source-first check for omitted material; low density alone is not an omission", segments=f["segments"], records_per_segment=f["records_per_segment"], text_ratio=f["text_ratio"], quality_flag_id=f["quality_flag_id"])
    rel = defaultdict(int)
    for r in b.t["relations"]:
        if r["version_status"] == "effective":
            if r["endpoint_state"] != "resolved":
                item("unresolved_relation_endpoint", "relation", r["relation_id"], b.rec.get(r["src_record_id"] or r["tgt_record_id"], {}).get("tractate"), "Supply the missing endpoint or mark the relation open", src=r["src_native"], tgt=r["tgt_native"], type=r["type_raw"])
            for e in ("src_record_id", "tgt_record_id"):
                if r[e]:
                    rel[b.rec[r[e]]["occurrence_id"]] += 1
    edges = {p["occurrence_id"] for p in b.t["unit_passes"] if p["layer"] == "edges"}
    for o in b.t["occurrences"]:
        if o["occurrence_id"] in edges and not rel[o["occurrence_id"]] and b.unit_records[o["occurrence_id"]] > 2:
            item("edge_pass_without_relations", "occurrence", o["occurrence_id"], o["tractate"], "Confirm whether the discussion really has no argument relations", ref=o["first_ref"], records=b.unit_records[o["occurrence_id"]])
    for x in b.t["transmissions"]:
        if x["version_status"] == "effective" and x["basis"] == "transmission_marker_in_quote_without_producer_chain" or x["version_status"] == "effective" and x["basis"] == "another_named_speaker_opens_the_quote":
            item("transmission_unknown_marker", "record", x["record_id"], b.rec[x["record_id"]]["tractate"], "The quote names another speaker or a transmission formula; record or rule out a chain", basis=x["basis"], ref=b.rec[x["record_id"]]["first_ref"])
    for v in b.t["review_events"]:
        if v["verdict"] == "SUPPORTED_WITH_DEFECT" and v["scope_id"] in b.rec:
            item("assessed_defect", "record", v["scope_id"], b.rec[v["scope_id"]]["tractate"], v["detail"]["finding"], defect=v["detail"]["defect"], ref=v["detail"]["ref"])
    # "According to Abaye" describes a view built by the Gemara; it is not Abaye speaking.
    quotes = defaultdict(list)
    for e in b.t["record_evidence"]:
        quotes[e["revision_id"]].append(e["quote"] or "")
    names = defaultdict(lambda: [0, None, set()])
    for a in b.t["attributions"]:
        if a["version_status"] != "effective" or a["role"] not in ("holder", "holder_or_speaker", "speaker"):
            continue
        r = b.rec[a["record_id"]]
        if a["identity_category"] == "individual" and r["kind"] in ("claim", "position") and r["namespace"] != "canonical":
            q, n = " ".join(quotes[a["revision_id"]]), re.escape(a["surface"])
            if re.search(rf"(?:בשלמא ל|אליבא ד|ואליבא ד){n}(?![א-ת])", q) and not re.search(rf"(?:אמר|א\"ל|אמר ליה) {n}(?![א-ת])|(?<![א-ת]){n} (?:אמר|אומר)", q):
                item("constructed_view_attributed", "record", r["record_id"], r["tractate"], "The quote speaks of the view 'according to' this scholar; check whether the record should be a reconstruction and not a stated position", ref=r["first_ref"], surface=a["surface"])
        if a["identity_state"] in ("unresolved", "ambiguous") and a["surface"]:
            c = names[a["surface"]]
            c[2].add(a["identity_state"])
            c[0] += 1
            c[1] = min(c[1] or a["record_id"], a["record_id"])
    for surface, (n, rid, states) in sorted(names.items()):
        item("unresolved_name", "surface", surface, None, "Identify the person, mark as ambiguous, or correct a role field that holds no name", states=sorted(states), mentions=n, example_record=rid)
    data = json.loads((root / "repair_proposals.json").read_text("utf-8"))
    alias = {(a["namespace"], a["tractate"], a["producer_batch"], a["native_id"]): a["object_id"] for a in b.t["aliases"] if a["object_type"] == "record" and a["namespace"] == "codex_fv2.c3"}
    occ = {(o["namespace"], o["native_unit_id"]): o for o in b.t["occurrences"] if o["namespace"] == "codex_fv2.c3"}
    for p in data["proposals"]:
        o = occ.get((p["namespace"], p["unit"]))
        rows = [r for r in b.rec.values() if o and r["occurrence_id"] == o["occurrence_id"] and r["native_id"] == p["record"]]
        r = rows[0] if rows else None
        ok = bool(r) and r["content_sha256"] == p["expected_content_sha256"]
        b.add("repair_proposals", proposal_id=ids.derived_id("rep_", p["unit"], p["record"], p["title"]), record_id=r and r["record_id"], revision_id=r and r["revision_id"], ref=p["ref"], title=p["title"], finding=p["finding"], proposed=p["proposed"],
              source_quote=p["source_quote"], supplied_by=p["supplied_by"], origin=p["origin"], expected_content_sha256=p["expected_content_sha256"], target_state="current" if ok else "target_changed_recheck", state="proposed_unapplied", review_state="unreviewed")
        if r:
            item("repair_proposal", "record", r["record_id"], r["tractate"], p["title"], ref=p["ref"])
