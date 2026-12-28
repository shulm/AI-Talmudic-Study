import json
import subprocess
from pathlib import Path

import pytest
import query
from bavli_dataset import parallels
from bavli_dataset.adapters.recovered import crosslinks
from bavli_dataset.model import Builder


def test_real_revisions():
    root = Path(__file__).resolve().parents[1]
    spec = next(i for i in json.loads((root/"inputs.json").read_bytes())["inputs"] if i["id"] == "recovered")
    prefix = spec["commit"] + ":" + spec["prefix"] + "/C4/"
    stem = "quality_corrections/producer_crosslinks/avodah_zarah_099_1_2__099_1_1"
    paths = [stem+".json", stem+"_v002.json"]
    manifest = "quality_corrections/producer_crosslink_manifest_v001.json"

    class Archive:
        family = spec["family"]

        def bytes(self, path):
            return subprocess.check_output(["git", "show", prefix+path], cwd=root)

        def json(self, path):
            item = json.loads(self.bytes(path))
            if path == manifest:
                item["active"] = [x for x in item["active"] if x["path"].endswith(paths[1].split("/")[-1])]
            return item

        def artifact(self, path, role):
            return path

    ar = Archive()
    current = ar.json(paths[1])
    def run(order):
        b = Builder(None)
        index = {}
        for role in ("source", "target"):
            b.rec[role] = dict(first_segment_id=current[role+"_id"])
            index[(("avodah_zarah",99),*current[role])] = role
        crosslinks(b, ar, "", "quality_corrections/", order, index)
        rows = b.t["relations"]
        assert len(rows) == 2
        assert {r["version_status"]: r["artifact_id"] for r in rows} == {"effective": paths[1], "superseded": paths[0]}
        assert len({r["logical_id"] for r in b.t["detached_assertions"]}) == 1
        row, = [r for r in rows if r["version_status"] == "effective"]
        assert (row["src_record_id"], row["tgt_record_id"], row["type_raw"], row["note"]) == (
            "source", "target", current["relation"], current["reason"])
        return row
    assert run(paths) == run(paths[::-1])


@pytest.mark.parametrize("prior,expected", [
    ([], "train"), (["train"], "train"), (["dev"], "oversized_excluded"),
    (["test"], "oversized_excluded"), (["test","dev"], "conflict_excluded"),
    (["train","test"], "conflict_excluded")])
def test_growth(prior, expected):
    frozen = dict(enumerate(prior))
    assert parallels.assign_split("x", range(500), frozen) == expected
    if len(prior) == 1:
        assert parallels.assign_split("x", range(499), frozen) == prior[0]
    assert frozen == dict(enumerate(prior))


def test_native_ambiguity(db):
    q = query.DB.__new__(query.DB)
    q.c = db
    a = query.argument(q, "c001_u01")
    assert a["error"] == "ambiguous_native_unit_id"
    assert {"Meilah", "Bava Kamma"} <= {x["tractate"] for x in a["candidates"]}
    assert query.recommend(q, "c001_u01") == a
    assert len(q.occurrences(a["candidates"][0]["occurrence_id"])) == 1
    assert "alternatives" in query.argument(q, "Chullin 48a:14")


def test_role_modes(db):
    q = query.DB.__new__(query.DB)
    q.c = db
    for fn,args in [(query.scholar,("רב","positions",None,0,None)),
                    (query.pair,("אביי","רבא","discussions",0)),
                    (query.pair,("אביי","רבא","disputes",0))]:
        wide, narrow = [fn(q,*args,strict_holder=x) for x in (False,True)]
        assert narrow["role_policy"]["accepted_roles"] == ["holder"]
        assert "speaker" in wide["role_policy"]["accepted_roles"]
        assert narrow["counts"]["occurrences"] <= wide["counts"]["occurrences"]
    assert all(x["role"]=="holder" for x in query.scholar(q,"רב","summary",None,0,None,True)["counts"])


def test_active_links(db):
    if not db.execute("select 1 from sqlite_master where name='detached_assertions'").fetchone():
        pytest.skip("pre-1.1 database")
    rows = db.execute("""select a.*,r.version_status,r.endpoint_state,p.path from detached_assertions a
       join relations r using(relation_id) join artifacts p using(artifact_id) where manifest_sha256 is not null""").fetchall()
    assert len(rows)==len({r["filename"] for r in rows})==105
    for r in rows:
        assert r["path"].endswith("/"+r["filename"])
        assert (r["version_status"],r["endpoint_state"]) == ("effective","resolved") or (
            r["version_status"]=="excluded" and r["disposition"] in ("excluded_moved_endpoint","unresolved_endpoint"))
