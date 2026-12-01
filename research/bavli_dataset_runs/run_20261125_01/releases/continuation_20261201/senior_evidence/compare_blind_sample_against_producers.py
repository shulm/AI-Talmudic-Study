import datetime
import json
from pathlib import Path

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
PROD_ROOT = Path("F:/Sefaria_QA/bavli_production_run_20261125_01")

# Record exact timestamp when producer annotations are first opened (NONBLIND transition)
exp_path = OUT_DIR / "EXPOSURE_CHRONOLOGY_20261201.json"
exp = json.loads(exp_path.read_text(encoding="utf-8"))
exp["nonblind_producer_comparison_started_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
exp_path.write_text(json.dumps(exp, indent=2), encoding="utf-8")

packets = json.loads((OUT_DIR / "blind_sample_source_packets.json").read_text(encoding="utf-8"))
job_map = {
    "Zevachim": ("L01", "bavli_zevachim", ["Zevachim 3a:17"]),
    "Sotah": ("L02", "bavli_sotah", []),
    "Yevamot": ("L03", "bavli_yevamot", []),
    "Pesachim": ("L04", "bavli_pesachim", ["Pesachim 7b:8"]),
    "Yoma": ("L05", "bavli_yoma", ["Yoma 7a:1", "Yoma 7a:3"]),
    "Menachot": ("L06", "bavli_menachot", ["Menachot 5a:17"]),
}

comparisons = []
for pkt in packets:
    title = pkt["tractate"]
    lid, jid, extra_refs = job_map[title]
    jdir = PROD_ROOT / lid / jid
    inv = json.loads((jdir / "source_inventory.json").read_text(encoding="utf-8"))
    ref_to_id = {x["ref"]: x["id"] for x in inv}
    id_to_ref = {x["id"]: x["ref"] for x in inv}
    snap_sha = json.loads((jdir / "CURRENT.json").read_text(encoding="utf-8"))["snapshot_sha256"]
    snap = json.loads((jdir / "snapshots" / f"{snap_sha}.json").read_text(encoding="utf-8"))

    target_sids = {w["id"] for w in pkt["window"]}
    for er in extra_refs:
        if er in ref_to_id:
            target_sids.add(ref_to_id[er])

    recs = []
    for rec in snap["records"]:
        if rec["release_state"] != "valid":
            continue
        ev_sids = {e["segment_id"] for e in rec["evidence"]}
        if ev_sids & target_sids:
            recs.append({
                "id": rec["id"],
                "layer": rec["layer"],
                "origin": rec["origin"],
                "content": rec["content"],
                "uncertainty": rec["uncertainty"],
                "links": rec["links"],
                "evidence_refs": [(id_to_ref[e["segment_id"]], e["quote"][:90]) for e in rec["evidence"]],
            })
    cov = [
        {"ref": id_to_ref[c["segment_id"]], "layer": c["layer"], "result": c["extraction_result"], "record_ids": c["record_ids"], "rationale": c["rationale"][:120]}
        for c in snap["coverage"]
        if c["segment_id"] in target_sids and c["layer"] in ("questions", "positions", "edges", "reconciliation")
    ]
    comparisons.append({
        "lane": lid,
        "job_id": jid,
        "tractate": title,
        "snapshot_sha256": snap_sha,
        "record_count_in_window": len(recs),
        "records": recs,
        "selected_coverage_cells": cov,
    })

(OUT_DIR / "nonblind_producer_window_dump.json").write_text(json.dumps(comparisons, indent=2, ensure_ascii=False), encoding="utf-8")
for c in comparisons:
    print(f"{c['lane']} | {c['job_id']} | snap={c['snapshot_sha256'][:12]} | recs={c['record_count_in_window']}")
