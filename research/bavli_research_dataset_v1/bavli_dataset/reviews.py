"""Review events, quality flags and restrictions that live outside the unit files."""
from __future__ import annotations

import re
from collections import defaultdict

from . import ids


def ingest(b, ar):
    occ_batch = defaultdict(list)
    for o in b.t["occurrences"]:
        occ_batch[(o["namespace"], o["producer_batch"])].append(o)
    spans = defaultdict(set)
    for s in b.t["occurrence_spans"]:
        if s["span_role"] == "core":
            spans[s["segment_id"]].add(s["occurrence_id"])
    fam = {o["occurrence_id"]: o for o in b.t["occurrences"]}

    # C3 review.json: one senior-style provisional review per batch.
    a = ar["c3"]
    rev = a.match(r"/review\.json$")
    a.preload(rev + a.match(r"/proposal\.json$"))
    for p in rev:
        d, art = a.json(p), a.artifact(p, "review")
        batch = p.rsplit("/", 2)[1]
        prop = p.replace("review.json", "proposal.json")
        n0 = sum(len(u.get("atoms", [])) for u in a.json(prop)) if prop in a.files else None
        repl = d.get("replacement_units") or []
        b.add("review_events", review_event_id=ids.derived_id("rvw_", art), scope_type="producer_batch", scope_id=f"codex_fv2.c3|{batch}", artifact_id=art, reviewer="codex_provisional_senior_review",
              verdict="UNITS_REPLACED" if repl else "REVIEWED", detail={"input_hashes": d.get("input_hashes"), "proposal_artifact": a.artifact(prop, "historical_version") if n0 is not None else None,
                                                                          "proposal_atoms": n0, "replacement_atoms": sum(len(u["atoms"]) for u in repl) or None, "changes": len(d.get("changes") or [])}, blind=False, grants_admission=False)
        for i, text in enumerate(d.get("restrictions") or []):
            for o in occ_batch.get(("codex_fv2.c3", batch), []):
                b.add("restrictions", restriction_id=ids.derived_id("rst_", art, i, o["occurrence_id"]), scope_type="occurrence", tractate=o["tractate"], scope_id=o["occurrence_id"], source_ref=None, kind="review_restriction",
                      binding_state="exact", text=text if isinstance(text, str) else ids.canon_json(text), blocks_admission=True, artifact_id=art)
    b.add("exclusions", exclusion_id=ids.derived_id("exc_", "c3proposals"), scope="artifact_group", input_id="c3", path="C3/*/proposal.json", reason="Pre-review proposals were replaced as whole units with a different atom inventory and no atom mapping. "
          "They are catalogued as historical_version artifacts and linked from review_events, not converted into record revisions.", units=len(a.match(r"/proposal\.json$")), action="catalogued_not_imported")

    # X2 scope qualifications
    a = ar["x2"]
    for p in a.match(r"QUALIFICATIONS\.json$"):
        d, art = a.json(p), a.artifact(p, "review")
        notes = d.get("scope_notes") if isinstance(d, dict) else d
        items = notes.items() if isinstance(notes, dict) else enumerate(notes or [])
        for k, v in items:
            b.add("restrictions", restriction_id=ids.derived_id("rst_", art, k), scope_type="producer_unit_note", tractate=None, scope_id=str(v.get("unit_id") or v.get("batch") or k) if isinstance(v, dict) else str(k), source_ref=None, kind="scope_qualification",
                  binding_state="producer_reference", text=v if isinstance(v, str) else ids.canon_json(v), blocks_admission=True, artifact_id=art)

    # Quality flags
    specs = [(k, p) for k in ("c1", "c2", "g2", "x1", "x2") for p in ar[k].match(r"QUALITY_FLAG[^/]*\.md$")]
    for key, p in specs:
        a = ar[key]
        art, text = a.artifact(p, "quality_flag"), a.bytes(p).decode("utf-8")
        ns = "c1_compact" if key == "c1" else f"codex_fv2.{key}"
        for m in re.finditer(r"^\| c(\d{3})-c(\d{3}) \| ([\d.]+) \| ([\d.]+) \| (\d+) \|$", text, re.M):
            if m.group(1) not in p:      # only the flagged range; the other rows are the comparison baseline
                continue
            for i in range(int(m.group(1)), int(m.group(2)) + 1):
                batch = f"C1-BAVA-KAMMA/c{i:03}"
                occs = occ_batch.get((ns, batch), [])
                b.add("quality_flags", quality_flag_id=ids.derived_id("qfl_", art, batch), namespace=ns, tractate="Bava Kamma", producer_batch=batch, occurrence_ids=[o["occurrence_id"] for o in occs],
                      segments=sum(o["core_segments"] for o in occs), records_per_segment=float(m.group(3)), text_ratio=float(m.group(4)), flag_type="low_extraction_density", confirmed_omission=False,
                      revision_scope="all current revisions in the batch", artifact_id=art, raw_row=m.group(0))
        for line in text.splitlines():
            cells = [c.strip(" `*") for c in line.strip().strip("|").split("|")]
            if len(cells) < 5 or not re.match(r"^(?:c\d{3}|[A-Z][A-Za-z_]+_\d{3})$", cells[0]):
                continue
            batch = f"C1-BAVA-KAMMA/{cells[0]}" if key == "c1" else cells[0]
            occs = occ_batch.get((ns, batch), [])
            if not occs:
                b.anomaly("quality_flag_batch_not_found", path=p, batch=batch)
            num = [float(x) for c in cells[3:] for x in re.findall(r"^\d+(?:\.\d+)?$", c)]
            low = text.lower()
            b.add("quality_flags", quality_flag_id=ids.derived_id("qfl_", art, batch), namespace=ns, tractate=occs[0]["tractate"] if occs else None, producer_batch=batch, occurrence_ids=[o["occurrence_id"] for o in occs],
                  segments=int(num[0]) if num else None, records_per_segment=num[1] if len(num) > 1 else None, text_ratio=num[2] if len(num) > 2 else None, flag_type="low_extraction_density",
                  confirmed_omission=False, revision_scope="all current revisions in the batch", artifact_id=art, raw_row=line.strip())
        for ref_, what in (("83a:3", "The Greek-wisdom clause is omitted from the unit."), ("118b:17", "The claim drops its subject.")):
            if key == "c1" and ref_ in text:
                sid = b.source.by_ref["Bava Kamma " + ref_]
                b.add("quality_flags", quality_flag_id=ids.derived_id("qfl_", art, ref_), namespace=ns, tractate="Bava Kamma", producer_batch=None, occurrence_ids=sorted(o for o in spans[sid] if fam[o]["namespace"] == ns), segments=1,
                      records_per_segment=None, text_ratio=None, flag_type="confirmed_omission", confirmed_omission=True, revision_scope="current revision", artifact_id=art, raw_row=f"{ref_}: {what}")

    # Producer spot checks and the independent audits
    for key in ("c1", "g1", "g3", "g4", "g5"):
        a = ar[key]
        ns = "c1_compact" if key == "c1" else f"gemini_jsonl_v1.{key}"
        for p in a.match(r"SPOT_CHECK(_REPORT)?\.json$"):
            d, art = a.json(p), a.artifact(p, "review")
            items = d.get("items") or d.get("findings_and_dispositions") or []
            for i, x in enumerate(items if isinstance(items, list) else []):
                sid = x.get("source_id")
                b.add("review_events", review_event_id=ids.derived_id("rvw_", art, i), scope_type="source_segment", scope_id=sid, artifact_id=art, reviewer="producer_side_source_first_reader", verdict=str(x.get("verdict") or x.get("severity")),
                      detail={"namespace": ns, "ref": x.get("ref"), "issues": x.get("issues"), "finding": x.get("finding"), "disposition": x.get("disposition")}, blind=None, grants_admission=False)
    a = ar["audit"]
    p = a.prefix + "/INDEPENDENT_QUALITY_AUDIT.json"
    art = a.artifact(p, "review")
    for i, x in enumerate(a.json(p)["samples"]):
        b.add("review_events", review_event_id=ids.derived_id("rvw_", art, i), scope_type="source_segment", scope_id=x["source_id"], artifact_id=art, reviewer="independent_audit_20261217", verdict=x["verdict"],
              detail={k: x.get(k) for k in ("family", "ref", "stratum", "criteria", "finding")}, blind=None, grants_admission=False)
    p = a.prefix + "/MEILAH_FULL_INDEPENDENT_AUDIT.json"
    art = a.artifact(p, "review")
    index = {(o["namespace"], o["tractate"], o["native_unit_id"]): o["occurrence_id"] for o in b.t["occurrences"]}
    for x in a.json(p)["units"]:
        b.add("review_events", review_event_id=ids.derived_id("rvw_", art, x["unit_id"]), scope_type="occurrence", scope_id=index.get(("c1_compact", "Meilah", x["unit_id"])), artifact_id=art, reviewer="independent_audit_meilah",
              verdict=x["verdict"], detail={k: x.get(k) for k in ("criteria", "specific_atom_issues", "finding")}, blind=None, grants_admission=False)
    for h in b.manifest["holds"]:
        b.add("restrictions", restriction_id=ids.derived_id("rst_", h["tractate"], h["kind"]), scope_type="tractate", tractate=h["tractate"], scope_id=h["tractate"], source_ref=None, kind=h["kind"], binding_state="exact", text=h["text"],
              blocks_admission=True, artifact_id=None, detail={"source": h["source"]})


def ingest_assessments(b, root):
    """This package's own bounded source check, attached to the records it read."""
    import json
    for p in sorted((root / "assessments").glob("*.json")):
        d = json.loads(p.read_text("utf-8"))
        for x in d["items"]:
            b.add("review_events", review_event_id=ids.derived_id("rvw_", d["assessment_id"], x["record_id"]), scope_type="record", scope_id=x["record_id"], artifact_id=None, reviewer="dataset_v1_builder_not_independent",
                  verdict=x["verdict"], detail=dict(assessment=d["assessment_id"], ref=x["ref"], defect=x["defect"], finding=x["finding"], target_present=x["record_id"] in b.rec), blind=False, grants_admission=False)
