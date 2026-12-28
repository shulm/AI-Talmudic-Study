"""Audit releases read-only and publish non-textual before/after metrics."""
import hashlib
import json
from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]


def inspect(path):
    meta = json.loads((path/"RELEASE.json").read_bytes())
    if any(x["status"] != "PASS" for x in meta["acceptance"]):
        raise ValueError("failed checks")
    for name, table in meta["tables"].items():
        with (path/"jsonl"/(name+".jsonl")).open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=table["sha256"]:
                raise ValueError(name)
    with closing(sqlite3.connect((path/"bavli_v1.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as c:
        c.row_factory=sqlite3.Row
        def scalar(sql):
            return c.execute(sql).fetchone()[0]
        if scalar("select value from release_info where key='content_sha256'") != meta["content_sha256"]:
            raise ValueError("release mismatch")
        represented={r[0] for r in c.execute("select segment_id from coverage where state!='outside_current_artifacts'")}
        cited={r[0] for r in c.execute("select distinct segment_id from record_evidence join effective_records using(revision_id)")}
        links=[dict(x) for x in c.execute("""select r.*,a.path from relations r join artifacts a using(artifact_id)
                   where derivation='detached_link_file' order by relation_id""")]
        result=dict(release_id=meta["release_id"],content_sha256=meta["content_sha256"],
                    manifest_sha256=meta["manifest_sha256"],wall_seconds=json.loads((path/"BUILD_LOG.json").read_bytes())["wall_seconds"],
                    represented=len(represented),cited=len(cited),both=len(represented & cited),
                    processed_only=len(represented-cited),citation_only=len(cited-represented),
                    neither=scalar("select count(*) from coverage")-len(cited|represented),
                    records=scalar("select count(*) from effective_records"),
                    historical=scalar("select count(*) from historical_records"),
                    effective_relations=scalar("select count(*) from effective_relations"),
                    decision_candidates=scalar("select count(*) from decision_candidates"),
                    eligible=scalar("select count(*) from decision_candidates where eligible"),
                    whole=scalar("select count(*) from coverage_ledger where full_artifact_coverage"),
                    admitted=scalar("select count(*) from coverage_ledger where admitted"),
                    patches=dict(c.execute("select status,count(*) from patch_events group by status")),
                    detached=Counter(r["version_status"] for r in links),
                    weak_cross=meta["parallels"]["weak_pairs_across_splits"])
        return result,represented,links


def key(r):
    return tuple(r[k] for k in ("artifact_id","src_record_id","tgt_record_id","type_raw","src_native","tgt_native"))


def main(paths):
    old,eng,new=map(inspect,paths)
    assert old[1]==eng[1] and eng[1]<=new[1]
    index={key(r):r for r in eng[2]}
    assert len(index)==len(eng[2])
    migration={}
    for r in old[2]:
        after=index.pop(key(r))
        assert r["version_status"]==after["version_status"]
        migration[r["relation_id"]]=after["relation_id"]
    diff=[{k:r[k] for k in ("relation_id","path","src_record_id","tgt_record_id","type_raw","version_status")} for r in index.values()]
    assert eng[2]==new[2]
    out=dict(frozen=old[0],engineering=eng[0],refresh=new[0],added_assertions=diff,
             detached_id_migration=migration,new_coordinates=len(new[1]-eng[1]))
    (ROOT/"reports/DELTA52.json").write_text(json.dumps(out,indent=2)+"\n","utf8")
    print(json.dumps({k:v for k,v in out.items() if k!="detached_id_migration"}))


if __name__=="__main__":
    main(map(Path,sys.argv[1:]))
