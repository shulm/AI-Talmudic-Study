"""Draw the bounded source-based assessment sample from a built release (hash-ordered, stratified, reproducible).

    python tools/draw_assessment_sample.py RELEASE/bavli_v1.sqlite
"""
import hashlib
import json
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")
SEED = "dataset-v1-assessment-20261227"
c = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
seen = {r[0] for r in c.execute("SELECT scope_id FROM review_events WHERE scope_type='source_segment'")}
h = lambda x: hashlib.sha256(f"{SEED}|{x}".encode()).hexdigest()
strata = {}
for r in c.execute("""SELECT r.*, s.text_plain FROM effective_records r JOIN source_segments s ON s.segment_id=r.first_segment_id WHERE r.kind IN ('claim','position','question','objection')"""):
    if r["first_segment_id"] in seen:          # not previously audited segments
        continue
    ns = r["namespace"] if r["family"] not in ("recovered_waves",) else "wave." + r["tractate"]
    strata.setdefault(ns, []).append(r)
out = []
for ns in sorted(strata):
    k = 5 if ns == "canonical" else 2
    done = set()
    for r in sorted(strata[ns], key=lambda r: h(r["record_id"])):
        if r["tractate"] in done and len(done) < 2 and len({x["tractate"] for x in strata[ns]}) > 1:
            continue
        done.add(r["tractate"])
        rev = r["revision_id"]
        t = c.execute("SELECT state, basis, raw_chain FROM transmissions WHERE revision_id=?", (rev,)).fetchone()
        out.append(dict(stratum=ns, record_id=r["record_id"], ref=r["first_ref"], kind=r["kind"], text=r["text"], status=r["argument_status_raw"], origin=r["origin"], conditions=[x[0] for x in c.execute("SELECT text FROM conditions WHERE revision_id=?", (rev,))],
                        roles=[f"{x[0]}:{x[1]}" for x in c.execute("SELECT role, surface FROM attributions WHERE revision_id=? ORDER BY ordinal", (rev,))], transmission=list(t) if t else None,
                        quotes=[x[0] for x in c.execute("SELECT quote FROM record_evidence WHERE revision_id=? ORDER BY ordinal", (rev,))], source=r["text_plain"],
                        relations=[f"{x[0]}->{x[1]}" for x in c.execute("SELECT l.type_raw, t.text FROM effective_relations l LEFT JOIN effective_records t ON t.record_id=l.tgt_record_id WHERE l.src_record_id=?", (r["record_id"],))]))
        k -= 1
        if not k:
            break
print(json.dumps(out, ensure_ascii=False, indent=1))
