"""Generate LEDGER.md from the external PR53 SQLite snapshot and local Git objects."""
import sqlite3
import sys
from pathlib import Path
from check_delta import audit, require

db = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri() + "?mode=ro", uri=True)
sql = db.execute
outside = dict(sql("""select segment_id,text from source_segments join coverage
 using(segment_id) where coverage.tractate='Chullin' and state='outside_current_artifacts'"""))
prior = {i for i, in sql("select native_id from records where namespace='codex_fv2.c3'")}


def verify(atom):
    require(atom["id"] not in prior, atom["id"])
    for e in atom["evidence"]:
        text = outside[e["source_id"]]
        require(text[e["start_char"]:e["end_char"]] == e["quote"], atom["id"])


delta = audit(check_atom=verify)
print(delta)
lines = ["# Production ledger", "",
         "PR53 plus pending C3 batches 237–265. Lanes identify artifacts, not live agents. "
         "Canonical records are partial and unqualified. Cited counts include context. "
         "Verified requires independent record qualification. No promotions.", "",
         "Tractate | Additional lanes | Source | Represented | Cited | Outside | Canonical records | Provisional records | Verified",
         "---|---|---:|---:|---:|---:|---:|---:|---:"]
totals = [0] * 7
for name, size, represented, cited in sql("""select tractate,count(*),
 sum(state!='outside_current_artifacts'),sum(effective_records>0)
 from coverage group by tractate order by tractate"""):
    lanes, canonical, prov, other = sql("""select group_concat(distinct namespace),
      sum(annotation_state='canonical_partial_unqualified'),sum(annotation_state='provisional'),
      sum(review_state!='unreviewed' or admitted or ml_eligible)
      from records where tractate=? and version_status='effective'""", (name,)).fetchone()
    require(other == 0, name)
    if name == "Chullin":
        represented += delta["coordinates"]
        cited += delta["cited"]
        prov += delta["atoms"]
    counts = [size, represented, cited, size-represented, canonical, prov, 0]
    totals = [a+b for a,b in zip(totals, counts)]
    labels = sorted(i.split(".")[-1] for i in lanes.split(",") if i != "canonical")
    lines.append(" | ".join(map(str, [name, ", ".join(labels) or "—", *counts])))
require(len(lines) == 43 and totals[0] == 81793, totals)
lines.append(" | ".join(map(str, ["Total", "", *totals])))
Path("LEDGER.md").write_text("\n".join(lines)+"\n", encoding="utf8")
print(totals)
