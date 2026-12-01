import copy
import hashlib
import json
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
PROD_ROOT = Path("F:/Sefaria_QA/bavli_production_run_20261125_01")
INTEG_REPO = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study")
RUN_DIR = INTEG_REPO / "research/bavli_dataset_runs/run_20261125_01"
REV_DIR = RUN_DIR / "review_lead_20261126"
CONT_DIR = RUN_DIR / "releases/continuation_20261130"

sys.path.insert(0, str(INTEG_REPO / "research/bavli_integration_release_v2"))
import admission as adm20
sys.path.insert(0, str(INTEG_REPO / "research/bavli_integration_release_v2_1"))
import admission21 as adm21
import test_admission as t_adm21

res = {}

# 1. List key files in continuation_20261130 & review_lead_20261126 (160..201)
res["cont_files"] = sorted(p.relative_to(CONT_DIR).as_posix() for p in CONT_DIR.rglob("*") if p.is_file())
res["rev_160_201"] = sorted(
    p.name for p in REV_DIR.iterdir()
    if p.is_file() and any(f"_{n}." in p.name or f"{n}_" in p.name for n in range(160, 202))
)

# 2. Inspect Hold 160 & dispositions
hold_files = [p for p in list(CONT_DIR.glob("*HOLD*")) + list(REV_DIR.glob("*160*")) + list(CONT_DIR.glob("*DISPOSITION*"))]
res["hold_artifacts"] = {p.name: json.loads(p.read_text("utf-8")) for p in hold_files if p.suffix == ".json"}

# 3. Inspect Tamid174-P1 withdrawal, Tamid177/187, Sanhedrin172/189, Arakhin repair, and Horayot 5b:13 / 6a:3 / 6a:10 live records
tamid_rev_files = sorted(p.name for p in REV_DIR.iterdir() if p.is_file() and "TAMID" in p.name.upper())
sanh_rev_files = sorted(p.name for p in REV_DIR.iterdir() if p.is_file() and "SANHEDRIN" in p.name.upper())
hor_rev_files = sorted(p.name for p in REV_DIR.iterdir() if p.is_file() and "HORAYOT" in p.name.upper())
res["lineage_review_filenames"] = {"tamid": tamid_rev_files, "sanhedrin": sanh_rev_files, "horayot": hor_rev_files}

# Check OVERLAY.json for Tamid174-P1 and 21 reader-record bindings
overlay = json.loads((CONT_DIR / "overlay_current/OVERLAY.json").read_text("utf-8"))
res["overlay_tamid_and_reader_bindings"] = {
    "withdrawn_findings": [r for r in overlay["restrictions"] if r["kind"] == "withdrawn_finding" or "174" in r["finding_id"]],
    "reader_record_count": sum(1 for r in overlay["restrictions"] if r["subject_type"] == "reader_record"),
    "reader_record_by_job": dict(Counter(r["job_id"] for r in overlay["restrictions"] if r["subject_type"] == "reader_record")),
    "reader_record_sample": [
        {"id": r["restriction_id"], "finding_id": r["finding_id"], "job_id": r["job_id"], "kind": r["kind"], "native_record_id": r["native_record_id"]}
        for r in overlay["restrictions"] if r["subject_type"] == "reader_record"
    ][:8],
}

# Check Horayot live snapshot ac774de1 records at 5b:13, 6a:2, 6a:3, 6a:10
hor_jdir = PROD_ROOT / "L05/bavli_horayot"
hor_inv = {x["id"]: x["ref"] for x in json.loads((hor_jdir / "source_inventory.json").read_text("utf-8"))}
hor_snap = json.loads((hor_jdir / "snapshots/ac774de113c151bbbb0774381c319c07cadd2e37116d09b6eac0d48920fc57f3.json").read_text("utf-8"))
hor_prop = json.loads((hor_jdir / "proposals/e882cfed5b25709f49967c7f16247768c9767b2f916edff0072ad7a732708aab.json").read_text("utf-8"))

hor_focus_recs = {}
for target_ref in ("Horayot 5b:13", "Horayot 6a:2", "Horayot 6a:3", "Horayot 6a:4"):
    hor_focus_recs[target_ref] = [
        {"id": r["id"], "layer": r["layer"], "release_state": r["release_state"], "supersedes": r.get("supersedes"), "origin": r["origin"], "content": r["content"], "uncertainty": r["uncertainty"]}
        for r in hor_snap["records"]
        if any(hor_inv[e["segment_id"]] == target_ref for e in r["evidence"]) and r["release_state"] == "valid" and r["layer"] in ("claims", "attributions", "positions")
    ]
# Also check how 6a:10 temporary-ruling context is preserved (in claims.scope / uncertainty / lookahead!)
hor_6a10_mentions = [
    {"id": r["id"], "layer": r["layer"], "content": r["content"], "uncertainty": r["uncertainty"]}
    for r in hor_snap["records"]
    if r["release_state"] == "valid" and ("6a:10" in json.dumps(r, ensure_ascii=False) or "שעה" in json.dumps(r, ensure_ascii=False) or "temporary" in json.dumps(r, ensure_ascii=False).lower())
]
res["horayot_specific_verifications"] = {
    "proposal_e882cfed_record_count": len(hor_prop["records"]),
    "proposal_e882cfed_supersedes_count": sum(1 for r in hor_prop["records"] if r.get("supersedes")),
    "focus_refs_active_records": hor_focus_recs,
    "temporary_ruling_6a10_context_records": hor_6a10_mentions[:10],
}

# Check Arakhin live snapshot repair
ar_jdir = PROD_ROOT / "L03/bavli_arakhin"
ar_cur = json.loads((ar_jdir / "CURRENT.json").read_text("utf-8"))["snapshot_sha256"]
ar_snap = json.loads((ar_jdir / "snapshots" / f"{ar_cur}.json").read_text("utf-8"))
ar_last_prop_sha = ar_snap["proposals"][-1]
ar_last_prop = json.loads((ar_jdir / "proposals" / f"{ar_last_prop_sha}.json").read_text("utf-8"))
res["arakhin_repair_verification"] = {
    "live_snapshot_sha256": ar_cur,
    "repair_proposal_sha256": ar_last_prop_sha,
    "repair_owner": ar_last_prop["owner"],
    "repair_epoch": ar_last_prop["epoch"],
    "records_in_proposal": len(ar_last_prop["records"]),
    "supersedes_in_proposal": sum(1 for r in ar_last_prop["records"] if r.get("supersedes")),
    "sample_repaired_records": [
        {"id": r["id"], "supersedes": r.get("supersedes"), "layer": r["layer"], "content": r["content"]}
        for r in ar_last_prop["records"][:8]
    ],
}

# 4. Berakhot 6-coordinate gap exhaustive check
bk_read = json.loads((REV_DIR / "readings/berakhot_batch001.json").read_text("utf-8"))
bk_comp = json.loads((REV_DIR / "comparisons/berakhot_03622eb5_batch001.json").read_text("utf-8"))
bk_rep = json.loads((REV_DIR / "comparisons/berakhot_03622eb5_replay.json").read_text("utf-8"))
bk_snap036 = json.loads((PROD_ROOT / "L01/bavli_berakhot/snapshots/03622eb5170ef5507fa5846f93156fe872c2bd99f326f7d6c7641ade69050f1e.json").read_text("utf-8"))
bk_inv = {x["id"]: x["ref"] for x in json.loads((PROD_ROOT / "L01/bavli_berakhot/source_inventory.json").read_text("utf-8"))}
bk_036_completed_refs = {bk_inv[c["segment_id"]] for c in bk_snap036["coverage"] if c["layer"] == "claims" and c["extraction_state"] == "completed"}

# Check what keys bk_read has and whether any file explicitly lists the 24 compared core refs
res["berakhot_6_gap_forensics"] = {
    "bk_read_keys": list(bk_read.keys()),
    "bk_replay_content": bk_rep,
    "bk_036_completed_count": len(bk_036_completed_refs),
    "comp_has_explicit_compared_core_refs_field": any("core_ref" in k or "compared_ref" in k for k in bk_comp.keys()),
}

# 5. Independent Adversarial Tests on Admission 2.0 vs Admission 2.1!
adv = {}
# Reproduce the 2.0 flaw vs 2.1 fix directly!
ft = t_adm21.AdmissionTests()
ft.records_found_tail = True
ft.setUp()
# Strip s2 reconciliation observation:
ev_data = json.loads((ft.root / ft.receipt["omission_evidence"]["path"]).read_bytes())
stripped_cells = [x for x in ev_data["cells"] if not (x["segment_id"] == "s2" and x["layer"] == "reconciliation")]
ft.receipt["omission_evidence"] = ft.mutate(ft.receipt["omission_evidence"], cells=stripped_cells)
res_21_unsampled_rec = adm21.validate_admission(ft.receipt, ft.ctx, ft.root)
# Test same structure against 2.0 (adapting version string to 2.0's VERSION):
rc20 = copy.deepcopy(ft.receipt)
rc20["version"] = adm20.VERSION
comp20 = json.loads((ft.root / ft.receipt["compatibility"]["path"]).read_bytes())
comp20["gateway_version"] = adm20.VERSION
raw_c20 = json.dumps(comp20, sort_keys=True).encode()
(ft.root / "comp20.json").write_bytes(raw_c20)
c20_sha = hashlib.sha256(raw_c20).hexdigest()
ctx20 = copy.deepcopy(ft.ctx)
ctx20["approved_evidence_sha256"].append(c20_sha)
ctx20["compatibility_sha256"] = c20_sha
rc20["compatibility"] = {"path": "comp20.json", "sha256": c20_sha}
res_20_unsampled_rec = adm20.validate_admission(rc20, ctx20, ft.root)
ft.doCleanups()

adv["repro_20_accepts_missing_unsampled_records_found_reconciliation"] = res_20_unsampled_rec["core_admitted"]
adv["repro_21_rejects_missing_unsampled_records_found_reconciliation"] = (not res_21_unsampled_rec["core_admitted"], res_21_unsampled_rec["errors"])

# Novel Probe A: Non-reconciliation completed cell with extraction_result == "abstained_ambiguous" and record_ids == [] (zero-result cell!)
ft2 = t_adm21.AdmissionTests()
ft2.setUp()
# Mutate (s2, claims) to abstained_ambiguous with record_ids=[] and OMIT (s2, claims) from omission_evidence!
for cell in ft2.ctx["coverage"]:
    if cell["segment_id"] == "s2" and cell["layer"] == "claims":
        cell["extraction_result"] = "abstained_ambiguous"
        cell["record_ids"] = []
# Rebuild proposal/snapshot/omission_evidence WITHOUT (s2, claims) observation:
exec_meta = dict(agent_id="synthetic-producer", model_id=None, route="fixture_only")
prop_cov = [{k: v for k, v in c.items() if k != "proposal_execution"} for c in ft2.ctx["coverage"]]
prop2 = ft2.save("native_proposal_abstain", dict(coverage=prop_cov, execution=exec_meta))
ft2.ctx["proposal_refs"] = [prop2]
snap2 = ft2.save("snap_abstain", dict(coverage=ft2.ctx["coverage"], proposals=[prop2["sha256"]]))
ft2.ctx["snapshot_sha256"] = snap2["sha256"]
ft2.receipt["snapshot_sha256"] = snap2["sha256"]
ft2.receipt["coverage_sha256"] = adm21.digest(ft2.ctx["coverage"])
ft2.receipt["restrictions"] = ft2.save("restr_abstain", dict(kind="applicable_restrictions", snapshot_sha256=snap2["sha256"], entries=[]))
ft2.ctx["restrictions_sha256"] = ft2.receipt["restrictions"]["sha256"]
ft2.receipt["comparisons"][0] = ft2.mutate(ft2.receipt["comparisons"][0], snapshot_sha256=snap2["sha256"], findings_sha256=ft2.ctx["restrictions_sha256"])
cells_no_abstain = []
for idx, cell in enumerate(ft2.ctx["coverage"]):
    s, layer = cell["segment_id"], cell["layer"]
    if s == "s2" and layer == "claims":
        continue  # OMIT source_pass_observation on zero-result abstained_ambiguous cell!
    txt = ft2.ctx["source_segments"][s]
    ref = ft2.save(f"om_ab_{idx}", dict(
        kind="source_pass_observation", source_sha256="source", segment_id=s,
        snapshot_sha256=snap2["sha256"], proposal_sha256=prop2["sha256"], coverage_cell_sha256=adm21.digest(cell),
        checked_layers=list(adm21.LAYERS[:-1]), checked_record_hashes={}, pass_disposition="complete_no_additional_omission",
        observations=[dict(observation_id=f"ob_{idx}", feature_kind="attribution", assessment="Synthetic", disposition="not_applicable_to_layer",
                           record_hashes={}, finding_ids=[], source_spans=[dict(segment_id=s, start=0, end=len(txt), quote=txt)])],
        layer=layer, observer_id="synthetic-producer",  # ALSO note: producer self-observer!
        observed_features=["Synthetic"], limitations="Synthetic", start=0, end=len(txt), quote=txt
    ))
    cells_no_abstain.append(dict(segment_id=s, layer=layer, source_pass_evidence=ref))
ft2.receipt["omission_evidence"] = ft2.save("omissions_abstain", dict(kind="source_omission_pass", source_sha256="source", snapshot_sha256=snap2["sha256"], cells=cells_no_abstain))
res_abstain_probe = adm21.validate_admission(ft2.receipt, ft2.ctx, ft2.root)
ft2.doCleanups()

adv["novel_probe_abstained_ambiguous_zero_result_cell_and_self_observer_accepted_in_21"] = {
    "core_admitted": res_abstain_probe["core_admitted"],
    "errors": res_abstain_probe["errors"],
}
res["adversarial_admission_audit"] = adv

# 6. Build Full 37-Tractate Corrected Progress Matrix joining step12_state_and_coverage.json + audit199 + exact-version comparison check!
step12 = {x["job_id"]: x for x in json.loads((OUT_DIR / "step12_state_and_coverage.json").read_text("utf-8"))["jobs"]}
audit199 = json.loads((REV_DIR / "delegated199/audit.json").read_text("utf-8"))
a199_jobs = {x["job_id"]: x for x in audit199["tractates"]} if "tractates" in audit199 else {x["job_id"]: x for x in audit199.get("jobs", [])}

# Also check frozen 20261130_01 coverage per job
cov30_by_job = {x["job_id"]: x for x in json.loads((RUN_DIR / "releases/assembled_20261130_01/coverage_matrix.json").read_text("utf-8"))}

res["audit199_tractate_sample_keys"] = list(next(iter(a199_jobs.values())).keys()) if a199_jobs else list(audit199.keys())
res["audit199_tractate_row0"] = next(iter(a199_jobs.values())) if a199_jobs else None

(OUT_DIR / "step345_lineages_adversarial.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({
    "adversarial_admission_audit": res["adversarial_admission_audit"],
    "overlay_tamid_and_reader_bindings": res["overlay_tamid_and_reader_bindings"],
    "berakhot_6_gap_forensics": res["berakhot_6_gap_forensics"],
    "audit199_tractate_sample_keys": res["audit199_tractate_sample_keys"],
}, indent=2, ensure_ascii=False))
