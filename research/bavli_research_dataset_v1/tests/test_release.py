"""Known regressions checked on real records of a built release."""
import json


def rec(db, tract, unit, native):
    return db.execute("SELECT r.* FROM records r JOIN occurrences o USING(occurrence_id) WHERE o.tractate=? AND o.native_unit_id=? AND r.native_id=? AND r.version_status='effective'", (tract, unit, native)).fetchone()


def roles(db, rev):
    return {(r["role"], r["surface"]) for r in db.execute("SELECT role, surface FROM attributions WHERE revision_id=?", (rev,))}


def test_A_colliding_native_unit(db):
    rows = db.execute("SELECT DISTINCT occurrence_id, tractate FROM occurrences WHERE native_unit_id='c001_u01'").fetchall()
    assert {"Meilah", "Bava Kamma"} <= {r["tractate"] for r in rows} and len({r["occurrence_id"] for r in rows}) == len(rows)


def test_B_chullin_63a17_is_transmitted(db):
    r = rec(db, "Chullin", "CH_C3_147_1", "a0")
    t = db.execute("SELECT * FROM transmissions WHERE revision_id=?", (r["revision_id"],)).fetchone()
    assert r["first_ref"] == "Chullin 63a:17" and t["state"] == "present"
    assert [m["surface"] for m in json.loads(t["members"])] == ["רב חנן בר רב חסדא", "רב חסדא", "רב חנן בריה דרבא"]
    assert ("holder_or_speaker", "רב") in roles(db, r["revision_id"])


def test_C_commentator_in_same_unit_is_not_a_holder(db):
    r = rec(db, "Chullin", "CH_C3_147_1", "a5")
    assert roles(db, r["revision_id"]) == {("commentator", "שטיינזלץ")} and r["commentary_derived"]


def test_D_scope_repairs_are_proposals_and_leave_records_unchanged(db):
    a3 = rec(db, "Chullin", "CH_C3_090_1", "a3")
    assert a3["conditions_state"] == "unknown_empty_field" and ("holder_or_speaker", "רב מתנא") in roles(db, a3["revision_id"])
    p = db.execute("SELECT * FROM repair_proposals WHERE record_id=?", (a3["record_id"],)).fetchone()
    assert p["state"] == "proposed_unapplied" and p["target_state"] == "current" and "שמואל" in p["proposed"]
    seg = db.execute("SELECT text_plain FROM source_segments WHERE ref='Chullin 48a:14'").fetchone()[0]
    assert p["source_quote"] in seg


def test_E_unit_end_is_not_a_sugya_end(db):
    o = db.execute("SELECT * FROM occurrences WHERE native_unit_id='CH_C3_147_1'").fetchone()
    assert o["last_ref"] == "Chullin 63b:4" and o["boundary_right"] != "closed"


def test_F_zevachim_c3_replay(db):
    q = "SELECT status, count(*) n FROM patch_events WHERE family='recovered_waves' AND tractate='Zevachim' GROUP BY status"
    st = {r["status"]: r["n"] for r in db.execute(q)}
    assert st.get("applied", 0) > 0 and not any(k.startswith(("unresolved", "rejected")) for k in st)
    n = db.execute("SELECT count(*) FROM records WHERE family='recovered_waves' AND tractate='Zevachim' AND version_status='superseded'").fetchone()[0]
    assert n > 0
    assert db.execute("SELECT count(*) FROM relations WHERE family='recovered_waves' AND derivation='detached_link_file' AND endpoint_state='resolved'").fetchone()[0] > 0


def test_F_patches_point_to_effective_or_later_revisions(db):
    bad = db.execute("""SELECT count(*) FROM patch_events p, json_each(p.result_revision_ids) j LEFT JOIN records r ON r.revision_id=j.value WHERE r.revision_id IS NULL""").fetchone()[0]
    assert bad == 0


def test_G_parallel_export_is_complete(db):
    n = db.execute("SELECT count(*) FROM occurrences").fetchone()[0]
    for k in ("text_reuse", "leakage", "thematic"):
        assert db.execute("SELECT count(DISTINCT occurrence_id) FROM group_memberships WHERE group_type=?", (k,)).fetchone()[0] == n
        assert db.execute("SELECT sum(size) FROM groups WHERE group_type=?", (k,)).fetchone()[0] == n
    assert db.execute("SELECT count(*) FROM group_memberships WHERE group_type='leakage' AND split IS NULL").fetchone()[0] == 0


def test_overlapping_waves_do_not_inflate_coverage(db):
    r = db.execute("SELECT sum(inventory) i, sum(canonical_unqualified) c, sum(combined_represented) r, sum(outside_current_artifacts) o FROM coverage_ledger").fetchone()
    assert (r["i"], r["c"]) == (81793, 12756) and r["r"] + r["o"] == 81793
    assert db.execute("SELECT count(*) FROM coverage WHERE state<>'outside_current_artifacts'").fetchone()[0] == r["r"]


def test_holds_survive(db):
    assert db.execute("SELECT count(*) FROM restrictions WHERE scope_id='Sanhedrin' AND kind='expansion_hold' AND blocks_admission=1").fetchone()[0] == 1
    for t in ("records", "occurrences", "coverage", "coverage_ledger"):
        assert db.execute(f"SELECT count(*) FROM {t} WHERE ml_eligible OR admitted").fetchone()[0] == 0


def test_embedded_relations_are_effective(db):
    assert db.execute("SELECT count(*) FROM relations WHERE derivation='embedded' AND version_status='effective'").fetchone()[0] > 60000


def test_search_finds_hebrew_with_abbreviations(db):
    assert db.execute("SELECT count(*) FROM fts_source WHERE fts_source MATCH '\"מליא\" \"מוגלא\"'").fetchone()[0] >= 1


def test_no_training_export(db):
    assert db.execute("SELECT count(*) FROM decision_candidates WHERE eligible").fetchone()[0] == 0
    assert db.execute("SELECT count(*) FROM decision_candidates").fetchone()[0] > 0
