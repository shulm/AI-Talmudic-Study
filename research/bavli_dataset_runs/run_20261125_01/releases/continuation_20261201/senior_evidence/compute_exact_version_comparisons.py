import json
from collections import defaultdict
from pathlib import Path

OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")
INTEG_REPO = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study")
RUN_DIR = INTEG_REPO / "research/bavli_dataset_runs/run_20261125_01"
REV_DIR = RUN_DIR / "review_lead_20261126"

step12 = {x["job_id"]: x for x in json.loads((OUT_DIR / "step12_state_and_coverage.json").read_text("utf-8"))["jobs"]}
title_to_jid = {x["tractate"]: x["job_id"] for x in step12.values()}
a199 = json.loads((REV_DIR / "delegated199/audit.json").read_text("utf-8"))
a199_by_job = {x["job_id"]: x for x in a199["tractates"]}
cov30_by_job = {x["job_id"]: x for x in json.loads((RUN_DIR / "releases/assembled_20261130_01/coverage_matrix.json").read_text("utf-8"))}

exact_refs = defaultdict(set)
older_refs = defaultdict(set)
for ev in a199["events"]:
    if ev["kind"] != "comparison" or not ev["refs"]:
        continue
    jid = title_to_jid[ev["refs"][0].rsplit(" ", 1)[0]]
    live_sha = step12[jid]["snapshot_sha256"]
    rel = ev["artifact"].split("AI Talmudic Study\\", 1)[1].replace("\\", "/")
    txt = (INTEG_REPO / rel).read_text("utf-8", errors="ignore")
    if ev.get("scope_artifact"):
        srel = ev["scope_artifact"].split("AI Talmudic Study\\", 1)[1].replace("\\", "/")
        txt += "\n" + (INTEG_REPO / srel).read_text("utf-8", errors="ignore")
    pins_txt = json.dumps(ev.get("accepted_version_pins", {}))
    if live_sha in txt or live_sha in pins_txt:
        exact_refs[jid] |= set(ev["refs"])
    else:
        older_refs[jid] |= set(ev["refs"])

# Check delegated180 / 174 directories!
d174_180_dirs = sorted(p.name for p in REV_DIR.iterdir() if p.is_dir() and any(x in p.name for x in ("174", "177", "180", "187", "172", "189")))
d180_content = {}
for dn in ("delegated174", "delegated180"):
    dp = REV_DIR / dn
    if dp.exists():
        d180_content[dn] = sorted(p.name for p in dp.iterdir())
        if (dp / "verdict.json").exists():
            d180_content[dn + "_verdict"] = json.loads((dp / "verdict.json").read_text("utf-8"))

bounded_recheck_notes = {
    "bavli_makkot": "MA147 bounded recheck at live 90a507d4 (10c; U1/U2+R1)",
    "bavli_tamid": "TAMID187 bounded recheck at live 13f03ad8 (140c; 156 at 66c1f86a; 010 at older)",
    "bavli_sanhedrin": "SAN189 bounded recheck at live fdce751c (20c; U1-U3 + q07 edge)",
    "bavli_horayot": "HOR195/198 bounded recheck at live ac774de1 (20c; R01/U01/5b13/6a3/6a10)",
    "bavli_arakhin": "Detached bounded repair review at live 99b811d1 (13 status + 1 role)",
}

rows = []
for jid, j in step12.items():
    a = a199_by_job[jid]
    f30_cov = cov30_by_job[jid]["layers"]["structure"]["completed_segments"]
    ex_c = len(exact_refs[jid])
    st_c = len(older_refs[jid] - exact_refs[jid])
    rows.append({
        "lane": j["lane_id"],
        "tractate": j["tractate"],
        "job_id": jid,
        "denom": j["denom"],
        "frozen30": f30_cov,
        "live20": j["completed_intersection"],
        "rem_extr": j["remaining"],
        "next_ref": j["first_missing_ref"] or "Complete (extr. only)",
        "plan_target": a["planned"]["union"],
        "read_plan": a["mapped_source"]["original_plan_union"],
        "read_extra": a["mapped_source"]["outside_original_plan"],
        "read_union": a["mapped_source"]["union"],
        "read_rem": len(a["planned_not_in_mapped_source_refs"]),
        "comp_plan": a["mapped_comparison"]["original_plan_union"],
        "comp_extra": a["mapped_comparison"]["outside_original_plan"],
        "comp_mapped": a["mapped_comparison"]["union"],
        "comp_unmapped": 6 if jid == "bavli_berakhot" else 0,
        "comp_exact_live_snap": ex_c,
        "comp_older_snap_only": st_c,
        "bounded_recheck_at_live": bounded_recheck_notes.get(jid, "None"),
        "live_snap": j["snapshot_sha256"][:12],
        "owner_epoch": f"{j['owner']} (e{j['epoch']})",
    })

totals = {
    "denom": sum(x["denom"] for x in rows),
    "frozen30": sum(x["frozen30"] for x in rows),
    "live20": sum(x["live20"] for x in rows),
    "rem_extr": sum(x["rem_extr"] for x in rows),
    "plan_target": sum(x["plan_target"] for x in rows),
    "read_plan": sum(x["read_plan"] for x in rows),
    "read_extra": sum(x["read_extra"] for x in rows),
    "read_union": sum(x["read_union"] for x in rows),
    "read_rem": sum(x["read_rem"] for x in rows),
    "comp_plan": sum(x["comp_plan"] for x in rows),
    "comp_extra": sum(x["comp_extra"] for x in rows),
    "comp_mapped": sum(x["comp_mapped"] for x in rows),
    "comp_unmapped": sum(x["comp_unmapped"] for x in rows),
    "comp_exact_live_snap": sum(x["comp_exact_live_snap"] for x in rows),
    "comp_older_snap_only": sum(x["comp_older_snap_only"] for x in rows),
}
(OUT_DIR / "final_37_corrected_progress_matrix.json").write_text(json.dumps({"totals": totals, "d174_180_dirs": d174_180_dirs, "d180_content": d180_content, "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
print("TOTALS:", json.dumps(totals, indent=2))
print("d174_180_dirs:", d174_180_dirs)
print("d180_content:", json.dumps(d180_content, indent=2, ensure_ascii=False)[:1500])
for x in rows:
    if x["comp_exact_live_snap"] or x["comp_older_snap_only"] or x["comp_unmapped"]:
        print(f"  {x['tractate']}: mapped={x['comp_mapped']}{'+6u' if x['comp_unmapped'] else ''}, exact_live={x['comp_exact_live_snap']}, older_only={x['comp_older_snap_only']} | {x['bounded_recheck_at_live']}")
