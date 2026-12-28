import hashlib
import json
import pytest
from reference.compare import compare, run, locked
from reference.sample import blank
from bavli_dataset import schema


def test_empty_anomalies_have_columns():
    assert dict(schema.TABLES["anomalies"]["columns"])["detail"]=="JSON"


def test_absent_and_tamper(tmp_path):
    assert run(tmp_path)["missing"]==["A","B"]
    p=tmp_path/"answers.json"
    p.write_bytes(b"[]")
    (tmp_path/"answers.sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest())
    p.write_bytes(b"[{}]")
    with pytest.raises(ValueError,match="lock mismatch"):
        locked(tmp_path)


def test_many_to_many_and_reversed_relation():
    s=blank("W")["statements"][0]
    def statement(i,q):
        return dict(s,id=i,ref="F",quote=q,status="rejected",conditions="winter",holder="X",chain=["Y"])
    reading=dict(statements=[statement("a","alpha"),statement("b","beta"),statement("c","alpha"),
                             statement("d","delta")],boundaries="",relations=[dict(src="a",tgt="b",type="answers")])
    ids=["r1","r2","r3","r4"]
    case=dict(record_ids=ids,segment_id="S",ref="F",occurrence_ids=[])
    prod=dict(records=[dict(record_id=r,scope="",argument_status="asserted",content_sha256="abc") for r in ids],
              record_evidence=[dict(record_id=r,segment_id="S",quote=q)
                               for r,q in zip(ids,["alpha","alpha","beta","unrelated"])],
              attributions=[],conditions=[],transmissions=[],occurrences=[],
              relations=[dict(src_record_id="r3",tgt_record_id="r1",type="answers")])
    result=compare(case,reading,prod)
    assert result["alignment"]["a"]==result["alignment"]["c"]==["r1","r2"]
    assert {f["task"] for f in result["flags"]}=={
        "chain","role","condition_scope","argument_status","boundary","check_direction",
        "possible_unsupported_addition","possible_omission"}


def test_published_reference():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]/"reference"
    meta = json.loads((root/"REFERENCE.json").read_bytes())
    for name, digest in meta["files"].items():
        assert hashlib.sha256((root/name).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==digest
    readings = json.loads((root/"readings.json").read_bytes())
    assert set(readings["A"]) == set(readings["B"]) == {f"W{i:03}" for i in range(1,61)}
    assert meta["admitted"] is meta["training_eligible"] is False
    for r in json.loads((root/"repairs.json").read_bytes()):
        assert not r["accepted"] and not r["replayed"] and len(r["expected_before_sha256"])==64
