import hashlib
import json
import subprocess
import sys
from pathlib import Path
import jsonschema

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SOURCE_ROOT = Path("F:/Sefaria-Export-master")
PROD_ROOT = Path("F:/Sefaria_QA/bavli_production_run_20261125_01")
INTEG_REPO = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study")
COORD_REPO = Path("C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study")
RUN_DIR = INTEG_REPO / "research/bavli_dataset_runs/run_20261125_01"

sys.path.insert(0, str(INTEG_REPO / "research/bavli_production_v1"))
import runner as r

# Cache compiled Draft202012Validator once (identical schema bytes, avoids 1,400x disk parse)
_SCHEMA_OBJ = r.read(r.HERE / "schema.json")
_CACHED_VALIDATOR = jsonschema.Draft202012Validator(_SCHEMA_OBJ)
class _FastValidatorProxy:
    def __init__(self, _schema): pass
    def validate(self, p): _CACHED_VALIDATOR.validate(p)
r.jsonschema.Draft202012Validator = _FastValidatorProxy

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

res = {}

# 1. Resolve and verify all cited commits and artifact hashes
commits_to_check = {
    "integ_head_cbf760e": (INTEG_REPO, "cbf760e"),
    "earlier_integ_f10881b": (INTEG_REPO, "f10881b7658cc63b0702ac932b7a4bd7ed1d3c74"),
    "release_20261130_01_7cbcc67": (INTEG_REPO, "7cbcc673bb9b61a8f4461f6513db04edb469f29c"),
    "gate21_7a179e2": (INTEG_REPO, "7a179e25c1ce4d919b593cc008ae46c66017263f"),
    "coord_head_f508dfb": (COORD_REPO, "f508dfb"),
    "horayot_pr28_fe932a7": (Path("F:/Sefaria_QA/worktrees/bavli-l05-production-20261126"), "fe932a7fe9d3ae38e70fb29a1dc0fe108fb55762"),
    "original_assignments_fe30915": (INTEG_REPO, "fe30915948fdd3799cf7234e4cc1b21072b91d9d"),
    "runner_commit_15bba19": (INTEG_REPO, "15bba19d80273232b4554dfe507ceb37e97843a2"),
}
resolved_commits = {}
for k, (repo, ref) in commits_to_check.items():
    full_sha = subprocess.check_output(["git", "-C", str(repo), "rev-parse", f"{ref}^{{commit}}"], text=True).strip()
    subj = subprocess.check_output(["git", "-C", str(repo), "log", "-1", "--format=%ci | %s", full_sha], text=True).strip()
    resolved_commits[k] = {"full_sha": full_sha, "info": subj}
res["resolved_commits"] = resolved_commits

remote_refs = subprocess.check_output([
    "git", "-C", str(INTEG_REPO), "ls-remote", "origin",
    "refs/heads/dataset/bavli-coordination-v1",
    "refs/heads/codex/bavli-integration-release-20261126",
    "refs/heads/codex/l01-production-20261125",
    "refs/heads/codex/bavli-l02-production",
    "refs/heads/codex/bavli-l03-production-20261125",
    "refs/heads/codex/bavli-l04-production-20261126",
    "refs/heads/dataset/bavli-l05-production-20261126",
    "refs/heads/codex/bavli-l06-production-20261126",
], text=True).strip().splitlines()
res["live_remote_refs"] = [dict(zip(["sha", "ref"], ln.split())) for ln in remote_refs]

coord_ledger_bytes = (COORD_REPO / "research/bavli_dataset_runs/run_20261125_01/ASSIGNMENT_LEDGER.json").read_bytes()
integ_ledger_bytes = (RUN_DIR / "ASSIGNMENT_LEDGER.json").read_bytes()
coord_ledger = json.loads(coord_ledger_bytes)
res["ledger_check"] = {
    "coord_sha256": r.sha(coord_ledger_bytes),
    "integ_sha256": r.sha(integ_ledger_bytes),
    "identical": coord_ledger_bytes == integ_ledger_bytes,
    "revision": coord_ledger.get("revision"),
    "top_keys": [k for k in coord_ledger.keys() if k != "jobs"],
}

artifact_hashes = {
    "RUN_CONTRACT": (RUN_DIR / "RUN_CONTRACT.json", "6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174"),
    "PROSPECTIVE_SUPPLEMENT_02": (RUN_DIR / "PROSPECTIVE_ENGINEERING_CONTRACT_20261130_02.json", "551ae986a1fe7dea73704f391d6189330ad357cdbe70c5e298145a88fd960c84"),
    "OUTPUT_MANIFEST_20261130_01": (RUN_DIR / "releases/assembled_20261130_01/OUTPUT_MANIFEST.json", "70e6b539b06d244635c4bb801fe10dc6bacfa293034bba5da88aedc04347d29f"),
    "DELIVERY_MANIFEST_043": (RUN_DIR / "review_lead_20261126/DELIVERY_MANIFEST_043.json", "b55cab9deb508e73ab8240b134457a0316cfd269c8c173e768b505b8dd43d152"),
    "AUDIT_199_JSON": (RUN_DIR / "review_lead_20261126/delegated199/audit.json", "a80fe6096c1b51c00c00b91f20a5420873ccb0797ab107de20131b44d74acb24"),
    "AUDIT_199_MANIFEST": (RUN_DIR / "review_lead_20261126/delegated199/DELIVERY_MANIFEST.json", "2d1d22fed555bb747128b7fef1a242b3d6361087ffb70729898d1e2ee6a18e9d"),
    "SOURCE_MANIFEST": (INTEG_REPO / "research/bavli_sugya_corpus_v1/source_manifest.json", "11997b5ed2c4e2faf84f625164e93f85084fc36c54ce8ba874644835ce071e9c"),
}
ah_out = {}
for name, (p, exp) in artifact_hashes.items():
    actual = sha256_file(p) if p.exists() else None
    ah_out[name] = {"exists": p.exists(), "sha256": actual, "matches": actual == exp}
res["artifact_hashes"] = ah_out

# 2. Verify Wikisource source_manifest.json (including TOC!), 37 tractates, segment IDs, and SEPARATE per-pass coordinate sets + full replay!
src_manifest_path = INTEG_REPO / "research/bavli_sugya_corpus_v1/source_manifest.json"
src_manifest = json.loads(src_manifest_path.read_text(encoding="utf-8"))
toc_sha = sha256_file(SOURCE_ROOT / src_manifest["source_toc_path"])
res["source_toc_sha_matches"] = (toc_sha == src_manifest["source_toc_sha256"])

lane_pr_trees = {
    "L01": (Path("C:/Users/David/.codex/worktrees/l01-production-20261125/AI Talmudic Study"), "HEAD"),
    "L02": (Path("C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study"), "HEAD"),
    "L03": (Path("C:/Users/David/.codex/worktrees/bavli-l03-production/AI Talmudic Study"), "HEAD"),
    "L04": (Path("C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study"), "HEAD"),
    "L05": (Path("F:/Sefaria_QA/worktrees/bavli-l05-production-20261126"), "HEAD"),
    "L06": (Path("C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study"), "HEAD"),
}
lane_blobs = {}
for lid, (wt, ref) in lane_pr_trees.items():
    out_ls = subprocess.check_output(["git", "-C", str(wt), "ls-tree", "-r", "--name-only", ref], text=True).splitlines()
    lane_blobs[lid] = set(out_ls)

job_rows = []
pass_set_mismatches = []
reconciliation_prereq_violations = []
duplicate_coverage_cells = []
source_mismatch_errors = []

for jentry in coord_ledger["jobs"]:
    jid = jentry["job_id"]
    lid = jentry["lane_id"]
    tractate = jentry["tractate"]
    jdir = PROD_ROOT / lid / jid
    meta = r.read(jdir / "JOB.json")
    inv = r.read(jdir / "source_inventory.json")

    # Direct verification via r.source() against F:/Sefaria-Export-master
    m_src, recomputed_rows = r.source(SOURCE_ROOT, src_manifest_path, tractate)
    if recomputed_rows != inv or m_src["source_sha256"] != meta["source_sha256"]:
        source_mismatch_errors.append(jid)

    segs = {row["id"]: row for row in inv}
    seg_order = [row["id"] for row in inv]

    cur = r.read(jdir / "CURRENT.json")
    own = r.read(jdir / "OWNER.json")
    snap_sha = cur["snapshot_sha256"]
    snap_bytes = (jdir / "snapshots" / f"{snap_sha}.json").read_bytes()
    assert r.sha(snap_bytes) == snap_sha
    accepted = json.loads(snap_bytes)

    hist = {own["epoch"]: own}
    oh_dir = jdir / "ownership_history"
    if oh_dir.exists():
        for p in sorted(oh_dir.glob("*.json")):
            e = r.read(p)
            hist[e["epoch"]] = e
    s = r.empty()
    for ph in accepted["proposals"]:
        pb = (jdir / "proposals" / f"{ph}.json").read_bytes()
        assert r.sha(pb) == ph
        prop = json.loads(pb)
        assert hist[prop["epoch"]]["owner"] == prop["owner"]
        prev = s["proposals"]
        s = r.validate_apply(s, prop, segs, meta)
        s["proposals"] = prev + [ph]
    assert r.encoded(s) == snap_bytes

    cell_keys = [(c["layer"], c["segment_id"]) for c in s["coverage"]]
    if len(cell_keys) != len(set(cell_keys)):
        duplicate_coverage_cells.append(jid)

    sets_by_layer = {lay: set() for lay in r.LAYERS}
    non_completed_cells = []
    zero_result_reconcil_cells = 0
    zero_result_all_layers = 0
    for c in s["coverage"]:
        if c["extraction_state"] == "completed":
            sets_by_layer[c["layer"]].add(c["segment_id"])
            if not c["record_ids"]:
                zero_result_all_layers += 1
                if c["layer"] == "reconciliation":
                    zero_result_reconcil_cells += 1
        else:
            non_completed_cells.append((c["layer"], c["segment_id"], c["extraction_state"]))

    base_set = sets_by_layer["structure"]
    all_8_sets_identical = all(sets_by_layer[lay] == base_set for lay in r.LAYERS)
    if not all_8_sets_identical:
        pass_set_mismatches.append({
            "job_id": jid,
            "counts": {lay: len(sets_by_layer[lay]) for lay in r.LAYERS},
        })

    inter7 = set.intersection(*(sets_by_layer[lay] for lay in r.LAYERS[:-1]))
    if not (sets_by_layer["reconciliation"] <= inter7):
        reconciliation_prereq_violations.append(jid)

    cov_idx = [i for i, sid in enumerate(seg_order) if sid in base_set]
    miss_idx = [i for i, sid in enumerate(seg_order) if sid not in base_set]
    def idx_ranges(indices):
        if not indices:
            return []
        out_r = []
        st = pr = indices[0]
        for x in indices[1:]:
            if x == pr + 1:
                pr = x
            else:
                out_r.append(f"{inv[st]['ref']}..{inv[pr]['ref']} ({pr-st+1})")
                st = pr = x
        out_r.append(f"{inv[st]['ref']}..{inv[pr]['ref']} ({pr-st+1})")
        return out_r

    valid_recs = [rec for rec in s["records"] if rec["release_state"] == "valid"]
    sup_recs = [rec for rec in s["records"] if rec["release_state"] == "superseded"]
    lookahead_recs = [rec["id"] for rec in valid_recs if any(ev["segment_id"] not in base_set for ev in rec["evidence"])]
    lookahead_segs = sorted({segs[ev["segment_id"]]["ref"] for rec in valid_recs for ev in rec["evidence"] if ev["segment_id"] not in base_set})
    in_lane_pr = any(snap_sha in path for path in lane_blobs[lid])

    job_rows.append({
        "lane_id": lid,
        "job_id": jid,
        "tractate": tractate,
        "denom": len(inv),
        "completed_intersection": len(set.intersection(*(sets_by_layer[lay] for lay in r.LAYERS))),
        "per_pass_counts": {lay: len(sets_by_layer[lay]) for lay in r.LAYERS},
        "all_8_sets_identical": all_8_sets_identical,
        "non_completed_cells": len(non_completed_cells),
        "remaining": len(miss_idx),
        "first_missing_ref": inv[miss_idx[0]]["ref"] if miss_idx else None,
        "covered_ranges": idx_ranges(cov_idx),
        "missing_ranges": idx_ranges(miss_idx),
        "snapshot_sha256": snap_sha,
        "matches_ledger20": (snap_sha == jentry["checkpoint"]["snapshot_sha256"] and own["owner"] == jentry["owner"] and own["epoch"] == jentry["epoch"]),
        "owner": own["owner"],
        "epoch": own["epoch"],
        "proposals_accepted": len(s["proposals"]),
        "valid_records": len(valid_recs),
        "superseded_records": len(sup_recs),
        "lookahead_record_count": len(lookahead_recs),
        "lookahead_distinct_refs_count": len(lookahead_segs),
        "open_tails_count": len(s["open_tails"]),
        "zero_result_cells_total": zero_result_all_layers,
        "zero_result_reconciliation_cells": zero_result_reconcil_cells,
        "in_lane_pr_head": in_lane_pr,
    })

res["source_and_coverage_summary"] = {
    "tractate_count": len(job_rows),
    "total_denominator": sum(x["denom"] for x in job_rows),
    "total_completed_intersection": sum(x["completed_intersection"] for x in job_rows),
    "total_remaining": sum(x["remaining"] for x in job_rows),
    "source_mismatch_errors": source_mismatch_errors,
    "pass_set_mismatches": pass_set_mismatches,
    "reconciliation_prereq_violations": reconciliation_prereq_violations,
    "duplicate_coverage_cells": duplicate_coverage_cells,
    "all_37_match_ledger20": all(x["matches_ledger20"] for x in job_rows),
    "jobs_not_in_lane_pr_head": [x["job_id"] for x in job_rows if not x["in_lane_pr_head"]],
    "total_valid_records_live": sum(x["valid_records"] for x in job_rows),
    "total_superseded_records_live": sum(x["superseded_records"] for x in job_rows),
    "total_lookahead_records_live": sum(x["lookahead_record_count"] for x in job_rows),
    "total_open_tails_live": sum(x["open_tails_count"] for x in job_rows),
    "total_zero_result_cells_live": sum(x["zero_result_cells_total"] for x in job_rows),
    "total_zero_result_reconciliation_cells_live": sum(x["zero_result_reconciliation_cells"] for x in job_rows),
}
res["jobs"] = job_rows

(OUT_DIR / "step12_state_and_coverage.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "jobs"}, indent=2, ensure_ascii=False))
