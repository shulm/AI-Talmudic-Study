"""Refresh branch pins and write inputs.json (commits + Git tree hashes)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bavli_dataset import ids
from bavli_dataset.gitio import GitStore

root = Path(__file__).resolve().parents[1]
store = GitStore(root)
B = "research/bavli_provisional"
SPECS = [
    ("canonical", "canonical", "codex/bavli-integration-release-20261126", "research/bavli_dataset_runs/run_20261125_01/releases/assembled_20261202_01", 30),
    ("c1", "c1_compact", "provisional/masechtot-c1", "research/bavli_compact_provisional", 36),
    *[(t, "codex_fv2", f"codex/bavli-provisional-{t}", f"{B}/{t.upper()}", pr) for t, pr in (("c2", 38), ("c3", 40), ("g2", 39), ("x1", 35), ("x2", 37))],
    *[(t, "gemini_jsonl_v1", f"provisional/masechtot-{t}", f"research/provisional_{t}", pr) for t, pr in (("g1", 41), ("g3", 42), ("g4", 43), ("g5", 44))],
    ("waves", "recovered_waves", "provisional/recovered-wave-proposals", "research/bavli_provisional_waves", 50),
    ("recovered", "recovered_c4_c5", "provisional/masechtot-c4-c5", "research/bavli_provisional_recovered", 49),
    ("overlay_g1", "senior_overlay", "codex/g1-senior-cross-review", "research/cross_review/G1", 46),
    ("overlay_g3", "senior_overlay", "codex/g3-senior-cross-review", "research/cross_review/G3", 47),
    ("overlay_g4", "senior_overlay", "codex/g4-senior-cross-review", "research/cross_review/G4", 48),
    ("audit", "audit", "research/bavli-unified-audit-registry-v1", "research/bavli_unified_audit_v1", 45),
]
inputs = []
for i, fam, br, prefix, pr in SPECS:
    commit = store.run("rev-parse", "origin/" + br).decode().strip()
    inputs.append(dict(id=i, family=fam, branch=br, pull_request=pr, commit=commit, prefix=prefix, tree_sha=store.tree_sha(commit, prefix), restrictions=["provisional", "not_admitted", "ml_ineligible"]))
sup = [("source_index", "source", "source_index.json.gz", "Text-free row counts of the pinned Wikisource export"),
       ("canonical_delta", "canonical", "canonical_delta_records.jsonl.gz", "11,754 records new since assembled_20261202_01 and one revised record, from the hash-verified snapshots recorded by the 12,756 census"),
       ("canonical_census", "canonical", "canonical_coverage_census.json.gz", "Completed canonical coordinates per tractate"),
       ("pesachim_c5_errata_context", "recovered_waves", "pesachim_c5_ERRATA_CONTEXT.json", "Replay step pinned by PASS_INDEX_ERRATA.base_sha256 but absent from PR 50")]
private = Path(sys.argv[1] if len(sys.argv) > 1 else "F:/Talmud_Workspace/releases/bavli_v1_unpublished_inputs")
UNPUBLISHED = {"canonical_delta", "pesachim_c5_errata_context"}      # annotation content found in no published branch


def supplement(i, f, n, note):
    data = ((private if i in UNPUBLISHED else root / "supplemental_inputs") / n).read_bytes()
    return dict(id=i, family=f, file=n, sha256=ids.sha256_bytes(data), bytes=len(data), published=i not in UNPUBLISHED, note=note)


doc = dict(manifest_version=1, repository="https://github.com/shulm/AI-Talmudic-Study", edition=ids.EDITION, inputs=inputs, supplemental=[supplement(*x) for x in sup],
           holds=[dict(tractate="Sanhedrin", kind="expansion_hold", text="The ledger explicitly holds further expansion. Keep parked until the appropriate owner records clearance covering this provisional work.", source="Assignments_37.csv (dispatch)"),
                  dict(tractate="Chagigah", kind="admission_separate", text="Extraction complete; admission/evidence work separate.", source="Assignments_37.csv (dispatch)"),
                  dict(tractate="Tamid", kind="admission_separate", text="Extraction complete; admission/evidence work separate.", source="Assignments_37.csv (dispatch)"),
                  dict(tractate="Avodah Zarah", kind="attribution_dedup_restriction", text="Reconcile assignment 025 at 8b:7-9a:7 and retain its existing attribution/dedup restrictions.", source="Assignments_37.csv (dispatch)"),
                  dict(tractate="Bava Batra", kind="comparator_unavailable", text="Preserve restrictions including the two historical comparator originals reported unavailable.", source="Assignments_37.csv (dispatch)")])
(root / "inputs.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
for i in inputs: print(i["id"], i["commit"][:10], i["tree_sha"][:10])
