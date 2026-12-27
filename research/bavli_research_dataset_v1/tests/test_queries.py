"""The research functions run on the built release and keep their guarantees."""
import pytest

import query
from conftest import RELEASE


@pytest.fixture(scope="module")
def q():
    p = RELEASE / "bavli_v1.sqlite"
    if not p.exists():
        pytest.skip("no built release")
    return query.DB(p)


def test_recommender_returns_reasons_and_never_the_same_source(q):
    r = query.recommend(q, "Chullin 48a:14")
    assert r["results"] and all(x["reasons"] and x["status"] == "candidate_not_reviewed_parallel" for x in r["results"])
    here = {s["segment_id"] for s in q.rows("SELECT segment_id FROM occurrence_spans WHERE occurrence_id=? AND span_role='core'", r["query"]["occurrence_id"])}
    for x in r["results"]:
        assert not here & {s["segment_id"] for s in q.rows("SELECT segment_id FROM occurrence_spans WHERE occurrence_id=? AND span_role='core'", x["occurrence_id"])}


def test_recommender_finds_known_wording_parallel(q):
    e = q.one("SELECT * FROM parallel_edges WHERE edge_type='text_reuse_family_candidate' ORDER BY shared_rare_shingles DESC, edge_id LIMIT 1")
    got = [x["occurrence_id"] for x in query.recommend(q, e["src_occurrence_id"], 5)["results"]]
    assert e["tgt_occurrence_id"] in got


@pytest.mark.parametrize("here,there", [("Chullin 48a:14", "Chullin 55b"), ("Berakhot 26a:5", "Shabbat 10a")])
def test_recommender_finds_known_related_discussions(q, here, there):
    assert any(x["ref"].startswith(there) for x in query.recommend(q, here, 3)["results"])


def test_scholar_counts_are_separate_and_ordered(q):
    c = query.scholar(q, "רב", "positions", None, 3, None)["counts"]
    assert c["records"] > c["occurrences"] >= c["unique_problems"] > 100


def test_transmitted_positions_carry_their_chain(q):
    r = query.scholar(q, "רב", "positions", "present", 10, None)
    assert r["results"] and all(x["transmission"]["state"] == "present" and x["transmission"]["raw_chain"] != "[]" for x in r["results"])


def test_pair_disputes_come_from_recorded_relations(q):
    r = query.pair(q, "אביי", "רבא", "disputes", 50)
    d = query.pair(q, "אביי", "רבא", "discussions", 1)
    assert 0 < r["counts"]["relations"] < d["counts"]["occurrences"]
    for x in r["results"]:
        who = [{a["surface"] for a in x[k]["roles"]} for k in ("source", "target")]
        assert who[0] and who[1] and x["relation"] == "disagrees"


def test_argument_shows_embedded_relations_when_the_edge_pass_is_empty(q):
    o = q.one("""SELECT p.occurrence_id FROM unit_passes p WHERE p.layer='edges' AND p.state LIKE '%none%' AND EXISTS (SELECT 1 FROM records r JOIN relations l ON l.src_record_id=r.record_id
                 WHERE r.occurrence_id=p.occurrence_id AND r.version_status='effective' AND l.version_status='effective' AND l.derivation='embedded') ORDER BY 1 LIMIT 1""")
    if o is None:
        pytest.skip("no unit combines an empty edge pass with embedded relations")
    r = query.argument(q, o["occurrence_id"])
    assert r["relations"] and "not a finding" in r["relation_accounting"]["note"]


def test_unresolvable_name_is_refused(q):
    with pytest.raises(SystemExit):
        query.scholar(q, "חד אמר", "positions", None, 5, None)


def test_decisions_are_candidates_only(q):
    r = query.decisions(q, "רבא", 3)
    assert r["candidates"] > 0 and r["eligible"] == 0 and all(x["exclusion_reasons"] for x in r["results"])
