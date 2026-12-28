"""Write the generated reports from a built release: python tools/write_reports.py RELEASE [--freeze-split]

--freeze-split creates splits/frozen_split_v2.json once. Do that only when starting a new split version.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import query  # noqa: E402

rel = Path(sys.argv[1])
db = query.DB(rel / "bavli_v1.sqlite")
r = json.loads((rel / "RELEASE.json").read_text("utf-8"))
dump = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
summary = {k: r[k] for k in ("split_policy_version", "release_id", "content_sha256", "adapter_version", "schema_version", "manifest_sha256", "status", "counts", "parallels", "decision_candidates", "acceptance")}
summary["tables"] = {k: dict(rows=v["rows"], sha256=v["sha256"]) for k, v in r["tables"].items()}
summary["coverage_ledger"] = db.rows("SELECT * FROM coverage_ledger ORDER BY tractate")
summary["groups"] = db.rows("SELECT group_type, count(*) groups, sum(size>1) multi_unit_groups, sum(CASE WHEN size>1 THEN size ELSE 0 END) units_in_multi_unit_groups, max(size) largest FROM groups GROUP BY group_type")
summary["splits"] = db.rows("SELECT split, count(*) occurrences, count(DISTINCT group_id) groups FROM group_memberships WHERE group_type='leakage' GROUP BY split")
summary["enrichment_queue"] = db.rows("SELECT kind, priority, count(*) items FROM enrichment_queue GROUP BY kind ORDER BY priority, kind")
summary["quality_flag_segments"] = db.rows("SELECT tractate, flag_type, count(*) batches, sum(segments) segments FROM quality_flags GROUP BY tractate, flag_type")
dump(ROOT / "reports" / "RELEASE_SUMMARY.json", summary)
C = ["# Coverage by tractate", "", f"Source segments represented by pinned artifacts, from `{r['release_id']}`. Representation is not review: nothing is admitted.", "",
     "\"With records\" counts segments that at least one effective record cites. Recovered counts exclude segments that a production lane already covers.", "",
     "| Tractate | Inventory | Canonical | Lanes | Recovered | Combined | % | Outside | With records |", "|---|" + "---:|" * 8]
keys = ("inventory", "canonical_recorded", "provisional_lane", "provisional_recovered_net", "combined_represented", None, "outside_current_artifacts", "segments_with_effective_records")
row = lambda n, x: "| " + " | ".join([n] + [f"{x[k]:,}" if k else f"{100 * x['combined_represented'] / x['inventory']:.2f}" for k in keys]) + " |"
C += [row(x["tractate"], x) for x in summary["coverage_ledger"]] + [row("**Total**", {k: sum(x[k] for x in summary["coverage_ledger"]) for k in keys if k}), ""]
(ROOT / "reports" / "COVERAGE.md").write_text("\n".join(C), encoding="utf-8", newline="\n")
if "--freeze-split" in sys.argv:
    split = {x["occurrence_id"]: x["split"] for x in db.rows("SELECT occurrence_id, split FROM group_memberships WHERE group_type='leakage' ORDER BY occurrence_id")}
    (ROOT / "splits").mkdir(exist_ok=True)
    with (ROOT / "splits" / "frozen_split_v2.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(dict(split_version="v2", release_id=r["release_id"], parent="v1",
                       rule="Conflicts excluded. Oversized held-out groups excluded. Threshold 500.",
                       occurrences=split),f,indent=0)
        f.write("\n")

L = ["# Query examples", "", f"Real output from `{r['release_id']}`, shortened. All results are unreviewed candidates.", ""]


def block(cmd, x):
    L.extend([f"### `python query.py --db RELEASE/bavli_v1.sqlite {cmd}`", "", "```json", json.dumps(x, ensure_ascii=False, indent=1), "```", ""])


for t in ("Chullin 48a:14", "Berakhot 26a:5"):
    x = query.recommend(db, t, 3)
    block(f'recommend "{t}" --limit 3', dict(query=x["query"]["title"], results=[dict(ref=y["ref"], title=y["title"], score=y["score"], reasons=[{k: v for k, v in z.items() if k in ("reason", "terms", "at", "sample", "cosine")} for z in y["reasons"]], status=y["status"]) for y in x["results"]]))
x = query.scholar(db, "רב", "positions", None, 0, None)
block("scholar רב --view positions", dict(counts=x["counts"], transmission=x["transmission"], note=x["note"]))
x = query.scholar(db, "רב יהודה", "transmitted", None, 0, None)
block('scholar "רב יהודה" --view transmitted', dict(counts=x["counts"]))
for v in ("discussions", "disputes", "opposition"):
    x = query.pair(db, "אביי", "רבא", v, 1)
    y = x["results"][0]
    block(f"pair אביי רבא --view {v}", dict(counts=x["counts"], first=dict(ref=y["ref"], title=y["title"]) if v == "discussions" else {k: dict(ref=y[k]["ref"], text=y[k]["text"], who=[a["surface"] for a in y[k]["roles"]]) if isinstance(y[k], dict) else y[k] for k in ("relation", "relation_raw", "source", "target")}))
x = query.argument(db, "Chullin 48a:14")
block('argument "Chullin 48a:14"', dict(questions=[dict(text=y["text"], linked_response_recorded=y["linked_response_recorded"]) for y in x["questions"]], positions_and_claims=[dict(label=y["label"], text=y["text"], who=y["who"]) for y in x["positions_and_claims"][:4]], relations=x["relations"][:4], relation_accounting=x["relation_accounting"]))
x = query.decisions(db, "רבא", 1)
y = x["results"][0]
block("decisions --scholar רבא --limit 1", dict(candidates=x["candidates"], eligible=x["eligible"], first=dict(ref=y["ref"], learner_input=y["learner_input"], split=y["split"], exclusion_reasons=y["exclusion_reasons"])))
(ROOT / "reports" / "QUERY_EXAMPLES.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
print("ok")
