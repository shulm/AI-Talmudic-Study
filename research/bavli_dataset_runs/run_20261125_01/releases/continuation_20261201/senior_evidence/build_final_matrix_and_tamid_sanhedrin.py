import json
from collections import Counter
from pathlib import Path

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
PROD_ROOT = Path("F:/Sefaria_QA/bavli_production_run_20261125_01")
INTEG_REPO = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study")
RUN_DIR = INTEG_REPO / "research/bavli_dataset_runs/run_20261125_01"
REV_DIR = RUN_DIR / "review_lead_20261126"
CONT_DIR = RUN_DIR / "releases/continuation_20261130"

out = {}

# 1. Read Tamid (174, 177, 187), Sanhedrin (172, 189), and Hold 160 / Coordinator hold disposition files!
for fname in sorted(p.name for p in REV_DIR.iterdir() if p.is_file() and any(k in p.name.upper() for k in ("160", "172", "174", "177", "184", "187", "189", "194", "198", "200", "201"))):
    if fname.endswith(".json"):
        d = json.loads((REV_DIR / fname).read_text("utf-8"))
        out.setdefault("rev_json_summaries", {})[fname] = {k: v for k, v in d.items() if not isinstance(v, list) or len(v) <= 10}

for p in sorted(CONT_DIR.iterdir()):
    if p.is_file() and p.suffix == ".json":
        d = json.loads(p.read_text("utf-8"))
        out.setdefault("cont_json_summaries", {})[p.name] = {k: v for k, v in d.items() if not isinstance(v, list) or len(v) <= 10}

# 2. Check Berakhot 6-coordinate gap: compare bk_read['core_refs'] (30) vs bk_036 completed (71) vs bk_comp['claim_comparison'] (18)
bk_read = json.loads((REV_DIR / "readings/berakhot_batch001.json").read_text("utf-8"))
bk_comp = json.loads((REV_DIR / "comparisons/berakhot_03622eb5_batch001.json").read_text("utf-8"))
bk_snap036 = json.loads((PROD_ROOT / "L01/bavli_berakhot/snapshots/03622eb5170ef5507fa5846f93156fe872c2bd99f326f7d6c7641ade69050f1e.json").read_text("utf-8"))
bk_inv = {x["id"]: x["ref"] for x in json.loads((PROD_ROOT / "L01/bavli_berakhot/source_inventory.json").read_text("utf-8"))}
bk_036_refs = {bk_inv[c["segment_id"]] for c in bk_snap036["coverage"] if c["layer"] == "claims" and c["extraction_state"] == "completed"}

read_cores_30 = set(bk_read["core_refs"])
in_036_scope = sorted(read_cores_30 & bk_036_refs)
outside_036_scope = sorted(read_cores_30 - bk_036_refs)
mapped_in_comp_claims = set()
outside_in_comp_claims = set()
for row in bk_comp["claim_comparison"]:
    refs = {ev["ref"] for ev in row["independent_claim"]["evidence"]}
    if row["producer_records"]:
        mapped_in_comp_claims |= (refs & read_cores_30)
    else:
        outside_in_comp_claims |= (refs & read_cores_30)

out["berakhot_6_gap_exact_math"] = {
    "read_core_count": len(read_cores_30),
    "overlap_with_036_completed_71_count": len(in_036_scope),
    "outside_036_completed_71_count": len(outside_036_scope),
    "positive_claim_mapped_core_refs_count": len(mapped_in_comp_claims),
    "positive_claim_mapped_core_refs": sorted(mapped_in_comp_claims),
    "why_not_recoverable_without_inference": "berakhot_03622eb5_batch001.json reports compared_core_segments=24 and unprocessed_core_segments=6 as scalar integers only, and only attaches refs to independent_claim rows (which cover 18 core refs). Identifying the other 6 core refs via (read_cores_30 & bk_036_refs) - mapped_in_comp_claims would rely on producer-coverage overlap / absence-of-claim inference rather than positive comparator enumeration.",
}

# 3. Check remaining C30-D02 status candidates across live ledger20!
step12 = json.loads((OUT_DIR / "step12_state_and_coverage.json").read_text("utf-8"))["jobs"]
live_status_cands = Counter()
for j in step12:
    jid, lid = j["job_id"], j["lane_id"]
    snap = json.loads((PROD_ROOT / lid / jid / "snapshots" / f"{j['snapshot_sha256']}.json").read_text("utf-8"))
    valid = [r for r in snap["records"] if r["release_state"] == "valid"]
    claims_mode = {r["id"]: r["content"]["assertion_mode"] for r in valid if r["layer"] == "claims"}
    for r in valid:
        if r["layer"] == "positions":
            cm = claims_mode.get(r["content"]["claim_id"])
            ls = r["content"]["local_status"]
            if cm in ("rejected", "hypothetical", "challenged") and ls in ("asserted locally", "source assertion; not independently reviewed"):
                live_status_cands[f"{jid}|{cm}"] += 1
out["live_ledger20_remaining_c30_d02_candidates"] = {
    "total": sum(live_status_cands.values()),
    "by_job_mode": dict(live_status_cands),
}

# 4. Build Full 37-Tractate Corrected Progress Matrix with exact-version comparison validity!
audit199 = json.loads((REV_DIR / "delegated199/audit.json").read_text("utf-8"))
a199_by_job = {x["job_id"]: x for x in audit199["tractates"]}
cov30_by_job = {x["job_id"]: x for x in json.loads((RUN_DIR / "releases/assembled_20261130_01/coverage_matrix.json").read_text("utf-8"))}

# Inspect comparison events in audit199 to check which events bind the CURRENT live ledger20 snapshot_sha256!
out["audit199_events_keys"] = [k for k in audit199.keys() if "event" in k.lower() or "comp" in k.lower()]
comp_events = audit199.get("comparison_events", audit199.get("events", []))
out["comp_event_sample"] = comp_events[0] if comp_events else None

live_snap_by_job = {j["job_id"]: j["snapshot_sha256"] for j in step12}
exact_ver_comp_refs_by_job = {j["job_id"]: set() for j in step12}
stale_ver_comp_events_by_job = Counter()
exact_ver_comp_events_by_job = Counter()

for ev in comp_events:
    if ev.get("kind") == "source_reading" or "comparison" not in str(ev.get("event_kind", ev.get("kind", "comparison"))).lower() and "comparison_events" not in audit199:
        pass
    jid = ev.get("job_id")
    if not jid:
        continue
    ev_snap = ev.get("producer_snapshot_sha256") or ev.get("snapshot_sha256")
    refs = set(ev.get("mapped_core_refs", ev.get("core_refs", ev.get("refs", []))))
    if ev_snap == live_snap_by_job.get(jid):
        exact_ver_comp_refs_by_job[jid] |= refs
        exact_ver_comp_events_by_job[jid] += 1
    else:
        stale_ver_comp_events_by_job[jid] += 1

matrix37 = []
for j in step12:
    jid = j["job_id"]
    a = a199_by_job[jid]
    c30 = cov30_by_job[jid]
    f30_cov = c30["layers"]["structure"]["completed_segments"]
    matrix37.append({
        "lane": j["lane_id"],
        "tractate": j["tractate"],
        "job_id": jid,
        "denom": j["denom"],
        "frozen30_cov": f30_cov,
        "live20_cov": j["completed_intersection"],
        "rem_cov": j["remaining"],
        "next_ref": j["first_missing_ref"] or "Complete (extr. only)",
        "plan_target": a["planned"]["union"],
        "read_in_plan": a["mapped_source"]["original_plan_union"],
        "read_extra": a["mapped_source"]["outside_original_plan"],
        "read_union": a["mapped_source"]["union"],
        "plan_read_rem": len(a["planned_not_in_mapped_source_refs"]),
        "comp_in_plan": a["mapped_comparison"]["original_plan_union"],
        "comp_extra": a["mapped_comparison"]["outside_original_plan"],
        "comp_mapped_union": a["mapped_comparison"]["union"],
        "comp_unmapped": 6 if jid == "bavli_berakhot" else 0,
        "exact_live_comp_cores": len(exact_ver_comp_refs_by_job[jid]),
        "exact_live_comp_events": exact_ver_comp_events_by_job[jid],
        "stale_comp_events": stale_ver_comp_events_by_job[jid],
        "live_snap_12": j["snapshot_sha256"][:12],
        "owner_epoch": f"{j['owner']} (e{j['epoch']})",
        "admitted": False,
        "ml_eligible": 0,
    })

out["matrix37_totals"] = {
    "denom": sum(x["denom"] for x in matrix37),
    "frozen30_cov": sum(x["frozen30_cov"] for x in matrix37),
    "live20_cov": sum(x["live20_cov"] for x in matrix37),
    "rem_cov": sum(x["rem_cov"] for x in matrix37),
    "plan_target": sum(x["plan_target"] for x in matrix37),
    "read_in_plan": sum(x["read_in_plan"] for x in matrix37),
    "read_extra": sum(x["read_extra"] for x in matrix37),
    "read_union": sum(x["read_union"] for x in matrix37),
    "plan_read_rem": sum(x["plan_read_rem"] for x in matrix37),
    "comp_in_plan": sum(x["comp_in_plan"] for x in matrix37),
    "comp_extra": sum(x["comp_extra"] for x in matrix37),
    "comp_mapped_union": sum(x["comp_mapped_union"] for x in matrix37),
    "comp_unmapped": sum(x["comp_unmapped"] for x in matrix37),
    "exact_live_comp_cores": sum(x["exact_live_comp_cores"] for x in matrix37),
}
out["matrix37"] = matrix37

(OUT_DIR / "step6_matrix_and_holds.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("TOTALS:", json.dumps(out["matrix37_totals"], indent=2))
print("LIVE C30-D02 REMAINING:", json.dumps(out["live_ledger20_remaining_c30_d02_candidates"], indent=2))
print("AUDIT199 EVENT KEYS:", out["audit199_events_keys"], "SAMPLE:", out["comp_event_sample"])
