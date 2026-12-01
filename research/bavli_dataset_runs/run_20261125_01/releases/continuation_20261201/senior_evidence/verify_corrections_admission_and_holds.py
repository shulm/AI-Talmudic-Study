import copy
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
PROD_ROOT = Path("F:/Sefaria_QA/bavli_production_run_20261125_01")
INTEG_REPO = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study")
COORD_REPO = Path("C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study")
RUN_DIR = INTEG_REPO / "research/bavli_dataset_runs/run_20261125_01"
REV_DIR = RUN_DIR / "review_lead_20261126"

out = {}

# 1. List all new files in continuation_20261130 and review_lead_20261126 (>159)
cont_dir = RUN_DIR / "releases/continuation_20261130"
out["continuation_20261130_files"] = sorted(p.relative_to(cont_dir).as_posix() for p in cont_dir.rglob("*") if p.is_file())
out["review_files_160_to_205"] = sorted(
    p.relative_to(REV_DIR).as_posix()
    for p in REV_DIR.iterdir()
    if any(str(n) in p.name for n in range(160, 205)) or "ARAKHIN" in p.name.upper() or "HORAYOT" in p.name.upper() or "SANHEDRIN" in p.name.upper() or "TAMID" in p.name.upper()
)

# 2. Inspect Horayot exact correction lineage: PR28 commit fe932a7, snapshot ac774de1..., proposal e882cfed...
hor_jdir = PROD_ROOT / "L05/bavli_horayot"
hor_cur = json.loads((hor_jdir / "CURRENT.json").read_text("utf-8"))["snapshot_sha256"]
hor_snap = json.loads((hor_jdir / "snapshots" / f"{hor_cur}.json").read_text("utf-8"))
hor_prop_sha = "e882cfed5b25709f49967c7f16247768c9767b2f916edff0072ad7a732708aab"
hor_prop = json.loads((hor_jdir / "proposals" / f"{hor_prop_sha}.json").read_text("utf-8"))
hor_inv = {x["id"]: x["ref"] for x in json.loads((hor_jdir / "source_inventory.json").read_text("utf-8"))}

# Check Horayot 5b:13, 6a:3, 6a:10 records in ac774de1
hor_check_refs = {"Horayot 5b:13", "Horayot 6a:3", "Horayot 6a:4", "Horayot 6a:10"}
hor_prop_recs = []
for r in hor_prop["records"]:
    refs = sorted({hor_inv[e["segment_id"]] for e in r["evidence"]})
    hor_prop_recs.append({
        "id": r["id"],
        "supersedes": r.get("supersedes"),
        "layer": r["layer"],
        "origin": r["origin"],
        "refs": refs,
        "content": r["content"],
        "uncertainty": r["uncertainty"],
    })

l05_wt = Path("F:/Sefaria_QA/worktrees/bavli-l05-production-20261126")
pr28_commit_files = subprocess.check_output(["git", "-C", str(l05_wt), "show", "--name-status", "--format=%H | %s", "fe932a7fe9d3ae38e70fb29a1dc0fe108fb55762"], text=True).strip().splitlines()

out["horayot_lineage"] = {
    "current_snapshot_sha256": hor_cur,
    "matches_expected_ac774de1": hor_cur == "ac774de113c151bbbb0774381c319c07cadd2e37116d09b6eac0d48920fc57f3",
    "proposal_in_accepted_chain": hor_prop_sha in hor_snap["proposals"],
    "proposal_position": hor_snap["proposals"].index(hor_prop_sha) + 1,
    "total_proposals": len(hor_snap["proposals"]),
    "pr28_commit_fe932a7_files": pr28_commit_files,
    "correction_proposal_record_count": len(hor_prop_recs),
    "correction_proposal_records": hor_prop_recs,
}

# 3. Inspect Arakhin, Tamid, Sanhedrin live snapshots & latest proposals
for lid, jid in [("L03", "bavli_arakhin"), ("L03", "bavli_tamid"), ("L02", "bavli_sanhedrin")]:
    jdir = PROD_ROOT / lid / jid
    cur_sha = json.loads((jdir / "CURRENT.json").read_text("utf-8"))["snapshot_sha256"]
    snap = json.loads((jdir / "snapshots" / f"{cur_sha}.json").read_text("utf-8"))
    last_props = []
    for ph in snap["proposals"][-2:]:
        p = json.loads((jdir / "proposals" / f"{ph}.json").read_text("utf-8"))
        last_props.append({
            "proposal_sha256": ph,
            "owner": p["owner"],
            "epoch": p["epoch"],
            "record_count": len(p["records"]),
            "supersedes_count": sum(1 for r in p["records"] if r.get("supersedes")),
            "sample_ids": [(r["id"], r.get("supersedes"), r["layer"]) for r in p["records"][:12]],
        })
    out[f"{jid}_live_tail"] = {
        "current_snapshot_sha256": cur_sha,
        "total_proposals": len(snap["proposals"]),
        "last_proposals": last_props,
    }

# Also check Arakhin 4a:2 in live snapshot!
ar_snap = json.loads((PROD_ROOT / "L03/bavli_arakhin/snapshots" / f"{out['bavli_arakhin_live_tail']['current_snapshot_sha256']}.json").read_text("utf-8"))
out["arakhin_live_b005_shmuel"] = [
    {"id": r["id"], "release_state": r["release_state"], "supersedes": r.get("supersedes"), "layer": r["layer"], "content": r["content"]}
    for r in ar_snap["records"]
    if "b005" in r["id"] and ("shmuel" in r["id"] or "yehuda" in r["id"] or "suspend_tefillah.p" in r["id"] or "no_join_hyp.p" in r["id"])
]

# 4. Run v2_1 unit tests AND our own novel adversarial probes on admission21.py vs v2/admission.py!
v21_test_out = subprocess.run(
    [sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", str(INTEG_REPO / "research/bavli_integration_release_v2_1"), "-p", "test*.py"],
    capture_output=True, text=True
)
out["v21_builtin_tests"] = {"returncode": v21_test_out.returncode, "stderr": v21_test_out.stderr[-600:]}

# Check exact diff between v2/admission.py and v2_1/admission21.py
diff_adm = subprocess.check_output([
    "git", "-C", str(INTEG_REPO), "diff", "--no-index", "--",
    str(INTEG_REPO / "research/bavli_integration_release_v2/admission.py"),
    str(INTEG_REPO / "research/bavli_integration_release_v2_1/admission21.py"),
], text=True) if False else ""
# git diff --no-index exits 1 when files differ, so use subprocess.run:
diff_run = subprocess.run([
    "git", "-C", str(INTEG_REPO), "diff", "--no-index", "--unified=2",
    str(INTEG_REPO / "research/bavli_integration_release_v2/admission.py"),
    str(INTEG_REPO / "research/bavli_integration_release_v2_1/admission21.py"),
], capture_output=True, text=True)
out["diff_admission20_to_21"] = diff_run.stdout

# 5. Check lane PR publication of all 37 ledger20 snapshot_sha256 hashes via git grep!
ledger20 = json.loads((RUN_DIR / "ASSIGNMENT_LEDGER.json").read_text("utf-8"))
lane_wts = {
    "L01": Path("C:/Users/David/.codex/worktrees/l01-production-20261125/AI Talmudic Study"),
    "L02": Path("C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study"),
    "L03": Path("C:/Users/David/.codex/worktrees/bavli-l03-production/AI Talmudic Study"),
    "L04": Path("C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study"),
    "L05": Path("F:/Sefaria_QA/worktrees/bavli-l05-production-20261126"),
    "L06": Path("C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study"),
}
pr_pub_matrix = []
for j in ledger20["jobs"]:
    sh = j["checkpoint"]["snapshot_sha256"]
    lid = j["lane_id"]
    g_lane = subprocess.run(["git", "-C", str(lane_wts[lid]), "grep", "-l", sh, "HEAD"], capture_output=True, text=True)
    g_integ = subprocess.run(["git", "-C", str(INTEG_REPO), "grep", "-l", sh, "HEAD"], capture_output=True, text=True)
    in_30_capture = (RUN_DIR / f"integration_20261130_01/jobs/{j['job_id']}/snapshots/{sh}.json").exists()
    pr_pub_matrix.append({
        "lane": lid,
        "job_id": j["job_id"],
        "snapshot_sha256": sh[:12],
        "in_lane_pr_grep": bool(g_lane.stdout.strip()),
        "in_integ_pr30_grep": bool(g_integ.stdout.strip()),
        "full_snapshot_in_20261130_01_capture": in_30_capture,
    })
out["pr_publication_check"] = {
    "not_in_lane_pr": [x for x in pr_pub_matrix if not x["in_lane_pr_grep"]],
    "not_in_20261130_01_capture": [x for x in pr_pub_matrix if not x["full_snapshot_in_20261130_01_capture"]],
}

(OUT_DIR / "step345_deep_audit_part2.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("cont files:", len(out["continuation_20261130_files"]))
print("v21_builtin_tests:", out["v21_builtin_tests"])
print("pr_publication_check:", json.dumps(out["pr_publication_check"], indent=2))
