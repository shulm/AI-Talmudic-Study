"""Tests for #52 source windows, separation, and the archived conditional draw."""
import json
import os
from collections import Counter
from pathlib import Path
import sqlite3

import pytest

from reference import sample


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def test_unlabelled_schema():
    row = sample.blank("W001")
    assert row["case_id"] == "W001"
    assert set(row["statements"][0]) == set(
        "id ref quote text holder reporter questioner transmitter chain conditions exceptions scope status".split())
    assert not any(row["statements"][0].values())
    assert not any(row["relations"][0].values())
    assert not row["commentary"]


def test_hash_draw_metadata():
    manifest = read(Path(sample.__file__).with_name("sample_manifest.json"))
    selected = manifest["selection"]
    assert manifest["seed"] == sample.SEED
    assert manifest["replacements"] == []
    assert Counter(r["group"] for r in selected) == {"risk":12, "control":12, "probability":36}
    assert len({r["segment_id"] for r in selected}) == 60
    assert [r["case_id"] for r in selected] == [f"W{i:03}" for i in range(1,61)]
    assert selected == sorted(selected, key=lambda x:sample.rank("blind/"+x["segment_id"]))
    sizes = Counter(r["stratum"] for r in selected)
    assert [sizes[k] for k in sample.FAMILIES] == [6]*6
    for r in selected:
        assert r["probability"] == f'{sizes[r["stratum"]]}/{manifest["sizes"][r["stratum"]]}'
        assert bool(r["queue_id"]) == (r["group"] == "risk")
    for name in ["blank","cases","source","raw"]:
        assert manifest["artifacts"][f"A/{name}.json"] == manifest["artifacts"][f"B/{name}.json"]


def test_nonfrozen_database_refused(tmp_path):
    db = sqlite3.connect(":memory:")
    db.execute("create table release_info(key,value)")
    db.execute("insert into release_info values ('release_id','wrong')")
    with pytest.raises(ValueError, match="wrong frozen release"):
        sample.sample(db,tmp_path)
    assert not list(tmp_path.iterdir())


def test_frozen_full_replay(tmp_path):
    dbfile = Path(os.environ.get("BAVLI_REFERENCE_DB",
       "F:/Talmud_Workspace/releases/bavli_research_dataset_v1/bavli_v1.sqlite"))
    if not dbfile.is_file():
        pytest.skip("set BAVLI_REFERENCE_DB to frozen eefbbe8b40e2 sqlite")
    with sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        manifest = sample.sample(db,tmp_path)
        candidates = {oid for ids, in db.execute("select occurrence_ids from decision_candidates")
                      for oid in json.loads(ids)}
        refs = {r[0] for r in db.execute("select ref from decision_candidates")}
        core = {(s,o) for s,o in db.execute("select segment_id,occurrence_id from occurrence_spans where span_role='core'")}
        core_candidate = {s for s,o in core if o in candidates}
    assert manifest == read(Path(sample.__file__).with_name("sample_manifest.json"))
    cases = read(tmp_path/"A/cases.json")
    rows = read(tmp_path/"coordinator/map.json")
    frames = read(tmp_path/"coordinator/frame.json")
    assert len(rows) == len(cases) == 60
    segments, clusters = set(),set()
    for case,row in zip(cases,rows):
        assert set(case) == {"case_id","ref","edition","source_sha256","window"}
        assert case["case_id"] == row["case_id"]
        assert case["ref"] == row["ref"] == case["window"][2]["ref"]
        assert all(set(x)=={"ref","text"} for x in case["window"])
        assert not segments.intersection(row["window"])
        assert not clusters.intersection(row["clusters"])
        segments.update(row["window"])
        clusters.update(row["clusters"])
        if row["group"]=="control":
            assert not core_candidate.intersection(row["window"])
            assert not refs.intersection(x["ref"] for x in case["window"])
        else:
            assert (row["segment_id"],row["occurrence_id"]) in core
    for key,frame in frames.items():
        draw = sorted(frame,key=lambda x:sample.rank("draw/"+key+"/"+x["segment_id"]))
        selected = {r["segment_id"] for r in rows if r["stratum"]==key}
        assert selected == {r["segment_id"] for r in draw[:len(selected)]}
