import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
PROD_ROOT = Path("F:/Sefaria_QA/bavli_production_run_20261125_01")
SOURCE_ROOT = Path("F:/Sefaria-Export-master")
INTEG_REPO = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study")
COORD_REPO = Path("C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study")
RUN_DIR = INTEG_REPO / "research/bavli_dataset_runs/run_20261125_01"

def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

report = {}

# --- 1. Remaining micro-checks on our 6-window blind comparison ---
pe_snap = json.loads(next((PROD_ROOT / "L04/bavli_pesachim/snapshots").glob("ecb3dc24813b*")).read_text("utf-8"))
pe_inv = {x["ref"]: x["id"] for x in json.loads((PROD_ROOT / "L04/bavli_pesachim/source_inventory.json").read_text("utf-8"))}
pe_7b8_sid = pe_inv["Pesachim 7b:8"]
pe_7b8_recs = [
    {"id": r["id"], "layer": r["layer"], "content": r["content"], "quotes": [e["quote"] for e in r["evidence"] if e["segment_id"] == pe_7b8_sid]}
    for r in pe_snap["records"]
    if r["release_state"] == "valid" and any(e["segment_id"] == pe_7b8_sid for e in r["evidence"])
]
yom_snap = json.loads(next((PROD_ROOT / "L05/bavli_yoma/snapshots").glob("819a5e04756c*")).read_text("utf-8"))
yom_inv = {x["ref"]: x["id"] for x in json.loads((PROD_ROOT / "L05/bavli_yoma/source_inventory.json").read_text("utf-8"))}
yom_6b45_sids = {yom_inv["Yoma 6b:4"], yom_inv["Yoma 6b:5"]}
yom_6b45_recs = [
    {"id": r["id"], "layer": r["layer"], "content": r["content"]}
    for r in yom_snap["records"]
    if r["release_state"] == "valid" and r["layer"] in ("attributions", "claims", "positions") and any(e["segment_id"] in yom_6b45_sids for e in r["evidence"])
]
report["blind_comparison_followups"] = {
    "pesachim_7b8_records": pe_7b8_recs,
    "yoma_6b4_6b5_records": yom_6b45_recs,
}

# --- 2. Frozen Release assembled_20261130_01 & Prior Release Preservation ---
asm29 = RUN_DIR / "releases/assembled_20261129_01"
asm30 = RUN_DIR / "releases/assembled_20261130_01"
report["prior_release_20261129_01_unchanged"] = (
    sha_file(asm29 / "OUTPUT_MANIFEST.json") == "9596e1d8482586ab5c80bc37652954f3abcf503ecece222dd648ec451689a875"
    and subprocess.check_output(["git", "-C", str(INTEG_REPO), "diff", "--name-only", "5be7628b5d29a635f990752f10b5c700d281cf99", "HEAD", "--", "research/bavli_dataset_runs/run_20261125_01/releases/assembled_20261129_01"], text=True).strip() == ""
)

diff_30_since_7cbcc67 = subprocess.check_output([
    "git", "-C", str(INTEG_REPO), "diff", "--name-status",
    "7cbcc673bb9b61a8f4461f6513db04edb469f29c", "HEAD", "--",
    "research/bavli_dataset_runs/run_20261125_01/releases/assembled_20261130_01",
    "research/bavli_dataset_runs/run_20261125_01/integration_20261130_01",
], text=True).strip()

sys.path.insert(0, str(INTEG_REPO / "research/bavli_integration_release_v2_1"))
import successor as succ21
import admission21 as adm21

manifest30, manifest30_raw, files30 = succ21.verified_files(asm30)
disk30_count = sum(1 for p in asm30.rglob("*") if p.is_file())

# Verify A, C, P exact set algebra!
A_set = set()
for name, raw in files30.items():
    if name.startswith("tables/") and name.endswith(".jsonl") and ".parts/" not in name:
        for ln in raw.splitlines():
            obj = json.loads(ln)
            A_set.add(obj["corpus_key"])

C_set = set()
sugya_memberships_total = 0
for entry in json.loads(files30["per_sugya/INDEX.json"]):
    sd = json.loads(files30["per_sugya/" + entry["file"]])
    for k in sd["contextual_record_keys"]:
        C_set.add(k)
        sugya_memberships_total += 1

pending_rows = [json.loads(ln) for ln in files30["pending_context.jsonl"].splitlines()]
P_set = {x["corpus_key"] for x in pending_rows}

hist_rows30 = [json.loads(ln) for ln in files30["history/records.jsonl"].splitlines()]
hist_states30 = Counter(x["assembly_state"] for x in hist_rows30)
excl_rows30 = [json.loads(ln) for ln in files30["exclusion_ledger.jsonl"].splitlines()]

# Check active vs history vs unlinked auxiliary views
aux_audit = {}
sup_or_excl_keys = {x["corpus_key"] for x in hist_rows30 if x["assembly_state"] != "integrity_valid_partial_unqualified"}
for aux in ("unresolved_ledger", "entity_mentions", "cross_link_proposals", "qualification_ledger", "exclusion_ledger"):
    root_rows = [json.loads(ln) for ln in files30[f"{aux}.jsonl"].splitlines()]
    act_rows = [json.loads(ln) for ln in files30[f"views/active/{aux}.jsonl"].splitlines()]
    his_rows = [json.loads(ln) for ln in files30[f"views/history/{aux}.jsonl"].splitlines()]
    unl_rows = [json.loads(ln) for ln in files30[f"views/unlinked/{aux}.jsonl"].splitlines()]
    leaked_in_act = [
        r.get("corpus_key", r.get("record_key"))
        for r in act_rows
        if r.get("corpus_key", r.get("record_key")) in sup_or_excl_keys or r.get("corpus_key", r.get("record_key")) not in A_set
    ]
    aux_audit[aux] = {
        "root": len(root_rows),
        "active": len(act_rows),
        "history": len(his_rows),
        "unlinked": len(unl_rows),
        "conserved": len(act_rows) + len(his_rows) + len(unl_rows) == len(root_rows),
        "leaked_non_active_in_active_view": len(leaked_in_act),
    }

# Check restrictions in assembled_20261130_01 AND check live staleness against ledger20!
restr_rows = [json.loads(ln) for ln in files30["record_restrictions.jsonl"].splitlines()]
unmatched_rows = [json.loads(ln) for ln in files30["views/unmatched_restrictions.jsonl"].splitlines()]
subj_restr_rows = [json.loads(ln) for ln in files30["views/subject_restrictions.jsonl"].splitlines()]

# Compare producer_record restrictions in OVERLAY against live ledger20 snapshots!
ledger20 = json.loads((RUN_DIR / "ASSIGNMENT_LEDGER.json").read_text("utf-8"))
live_snaps = {j["job_id"]: j["checkpoint"]["snapshot_sha256"] for j in ledger20["jobs"]}
stale_vs_live_ledger20 = []
for rr in restr_rows:
    if rr["subject_type"] == "producer_record":
        if rr.get("snapshot_sha256") != live_snaps.get(rr["job_id"]):
            stale_vs_live_ledger20.append({
                "restriction_id": rr["restriction_id"],
                "finding_id": rr["finding_id"],
                "job_id": rr["job_id"],
                "kind": rr["kind"],
                "overlay_snapshot": rr.get("snapshot_sha256", "")[:12],
                "live_snapshot": live_snaps.get(rr["job_id"], "")[:12],
            })

cov_mat30 = json.loads(files30["coverage_matrix.json"])
report["frozen_20261130_01"] = {
    "output_manifest_sha256": sha(manifest30_raw),
    "base_output_manifest_sha256": sha(files30["BASE_OUTPUT_MANIFEST.json"]),
    "disk_file_count": disk30_count,
    "manifest_listed_files": len(manifest30["files"]),
    "diff_since_7cbcc67": diff_30_since_7cbcc67,
    "cov_mat30_sample_keys": list(cov_mat30[0].keys()) if cov_mat30 else [],
    "cov_mat30_row0": cov_mat30[0] if cov_mat30 else None,
    "A_count": len(A_set),
    "C_count": len(C_set),
    "C_memberships": sugya_memberships_total,
    "P_count": len(P_set),
    "C_subset_A": C_set <= A_set,
    "P_equals_A_minus_C": P_set == (A_set - C_set),
    "A_equals_C_union_P": A_set == (C_set | P_set),
    "C_inter_P_empty": len(C_set & P_set) == 0,
    "pending_coverage_credit_sum": sum(x["coverage_credit"] for x in pending_rows),
    "history_line_count": len(hist_rows30),
    "history_states": dict(hist_states30),
    "exclusions_count": len(excl_rows30),
    "auxiliary_views_audit": aux_audit,
    "restrictions_total": len(restr_rows),
    "restrictions_by_subject_type": dict(Counter(x["subject_type"] for x in restr_rows)),
    "restrictions_by_kind": dict(Counter(x["kind"] for x in restr_rows)),
    "restrictions_by_binding_state_in_release": dict(Counter(x["binding_state"] for x in restr_rows)),
    "unmatched_in_release_count": len(unmatched_rows),
    "non_producer_subject_restrictions_count": len(subj_restr_rows),
    "restrictions_now_stale_vs_live_ledger20_count": len(stale_vs_live_ledger20),
    "restrictions_now_stale_vs_live_ledger20_samples": stale_vs_live_ledger20[:15],
}

# --- 3. Delivery 043, Coordinate Audit 199, and Berakhot 6-Coordinate Gap Investigation ---
rev_dir = RUN_DIR / "review_lead_20261126"
dm043 = json.loads((rev_dir / "DELIVERY_MANIFEST_043.json").read_text("utf-8"))
dm043_missing = []
dm043_mismatch = []
for f in dm043["files"]:
    fp = rev_dir / f["path"]
    if not fp.exists():
        dm043_missing.append(f["path"])
    else:
        b = fp.read_bytes()
        if len(b) != f["bytes"] or sha(b) != f["sha256"]:
            dm043_mismatch.append(f["path"])

# Check delegated199 files & manifest
d199_dir = rev_dir / "delegated199"
d199_files = {p.name: sha_file(p) for p in sorted(d199_dir.iterdir()) if p.is_file()}
audit199 = json.loads((d199_dir / "audit.json").read_text("utf-8"))

# Deep-dive on Berakhot 6-coordinate gap: inspect berakhot_03622eb5_batch001.json, verdict, reading, adapter!
bk_comp = json.loads((rev_dir / "comparisons/berakhot_03622eb5_batch001.json").read_text("utf-8"))
bk_verd_files = sorted(str(p.relative_to(rev_dir)) for p in rev_dir.rglob("*berakhot*"))
bk_adapter = json.loads((rev_dir / "adapters/berakhot_batch001_receipt_adapter.json").read_text("utf-8"))

report["review_043_and_audit_199"] = {
    "dm043_sha256": sha_file(rev_dir / "DELIVERY_MANIFEST_043.json"),
    "dm043_top": {k: v for k, v in dm043.items() if k != "files"},
    "dm043_file_count": len(dm043["files"]),
    "dm043_missing": dm043_missing,
    "dm043_mismatch": dm043_mismatch,
    "delegated199_files_and_hashes": d199_files,
    "audit199_top_summary": {k: v for k, v in audit199.items() if not isinstance(v, (list, dict)) or k in ("summary", "totals", "counts")},
    "berakhot_related_files_in_review_dir": bk_verd_files,
    "berakhot_comp_top_keys": {k: v for k, v in bk_comp.items() if not isinstance(v, list)},
    "berakhot_comp_list_lengths": {k: len(v) for k, v in bk_comp.items() if isinstance(v, list)},
    "berakhot_adapter_top_keys": {k: v for k, v in bk_adapter.items() if not isinstance(v, (list, dict))},
}

(OUT_DIR / "step345_deep_audit_part1.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(report["frozen_20261130_01"], indent=2, ensure_ascii=False))
print("dm043 missing/mismatch:", len(dm043_missing), len(dm043_mismatch), "d199 files:", d199_files)
