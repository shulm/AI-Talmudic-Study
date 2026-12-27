"""Synthetic fixtures for the hard cases (defects A-G). No corpus access needed."""
import json

import pytest

from bavli_dataset import decisions, ids, parallels, persons, vocab
from bavli_dataset.adapters import canonical, gemini, recovered
from bavli_dataset.model import Builder
from bavli_dataset.replay import UnitStore
from bavli_dataset.source import Segment, SourceIndex


def make(texts=("אמר רב יהודה אמר רב הלכה כרבי מאיר", "אמר אביי אין הלכה כן", "רבא אמר הלכה כן"), tract="Meilah"):
    src = SourceIndex()
    src.pins[tract] = dict(source_sha256="0" * 64, amudim=[])
    src.by_tractate[tract] = []
    for i, x in enumerate(texts):
        sid = f"seg_{tract[:2]}{i}"
        kw = dict(id=sid, tractate=tract, order=i, amud=2, row=i, ref=f"{tract} 2a:{i + 1}", raw=x)
        names = Segment.__dataclass_fields__ if hasattr(Segment, "__dataclass_fields__") else Segment._fields
        src.segments[sid] = Segment(**{k: kw.get(k, kw.get({"segment_id": "id"}.get(k))) for k in names})
        src.by_tractate[tract].append(sid)
        src.by_ref[kw["ref"]] = sid
    src.text_state[tract] = "verified"
    b = Builder(src)
    b.manifest = {"holds": []}
    return b


def add(b, atom, norm, unit="u1", ns="t", tract="Meilah", states=None, occ=None):
    occ = occ or b.occ.get(ids.occurrence_id(ns, tract, "b", unit)) or b.add_occurrence(namespace=ns, family="codex_fv2", tractate=tract, batch="b", unit_key=unit, native_unit_id=unit, title="כותרת", summary=None,
                                                                                         core_ids=list(b.source.by_tractate[tract]), artifact_id="art_x")
    return b.add_record_versions(occ=occ, namespace=ns, family="codex_fv2", tractate=tract, batch="b", unit_key=unit, local_id=atom["id"], versions=states or [(atom, "art_x", None)], normalizer=lambda a: norm)


def trans(b, rid):
    return next((x for x in b.t["transmissions"] if x["record_id"] == rid), None)


# A ---------------------------------------------------------------------
def test_A_same_local_ids_in_two_tractates_do_not_collide():
    a, c = (ids.occurrence_id("c1_compact", t, "c001", "c001_u01") for t in ("Meilah", "Bava Kamma"))
    assert a != c and ids.record_id(a, "a01") != ids.record_id(c, "a01")


def test_A_revision_changes_but_logical_identity_does_not():
    b = make()
    n = dict(kind_raw="claim", text="x", evidence=[])
    v1, v2 = dict(id="a1", text="x"), dict(id="a1", text="y")
    rid = add(b, v1, n, states=[(v1, "art_x", None), (v1, "art_y", None), (v2, "art_y", None)])
    rows = [r for r in b.t["records"] if r["record_id"] == rid]
    assert [r["version_status"] for r in rows] == ["superseded", "effective"]
    assert rows[1]["supersedes_revision_id"] == rows[0]["revision_id"]


def test_A_reverting_to_old_content_is_a_new_revision():
    b = make()
    v1, v2 = dict(id="a1", text="x"), dict(id="a1", text="y")
    rid = add(b, v1, dict(kind_raw="claim", text="x"), states=[(v1, "p", None), (v2, "q", None), (v1, "r", None)])
    revs = [r["revision_id"] for r in b.t["records"] if r["record_id"] == rid]
    assert len(revs) == len(set(revs)) == 3


def test_A_gemini_key_is_not_a_line_number():
    u = dict(core_ids=["seg_a", "seg_b"], title_he="x")
    assert gemini.unit_key(u) == gemini.unit_key(dict(u)) and gemini.unit_key(u).startswith("core:")
    assert gemini.unit_key(dict(u, unit_id="kr_u002")) == "kr_u002"


def test_canonical_json_accelerator_matches_standard_library():
    for v in ({"b": [1, 2.5, None, True], "a": "ש״ס \u2028 \"x\"\n\t\x01", "é": {"z": [], "y": {}}}, [1e-7, 1e16, 123456789012, -0.0, 0.1]):
        assert ids.canon_json(v) == ids.canon_json_std(v)


# B ---------------------------------------------------------------------
def role(r, s):
    return dict(role=r, surface=s)


def test_B_unresolved_transmitter_chain_stays_transmitted():
    b = make()
    rid = add(b, dict(id="a0"), dict(kind_raw="position", text="x", roles=[role("holder_or_speaker", "רב"), role("transmitter", "רב חנן בר רב חסדא בשם רב חסדא בשם רב חנן בריה דרבא")]))
    t = trans(b, rid)
    assert t["state"] == "present" and [m["surface"] for m in t["members"]] == ["רב חנן בר רב חסדא", "רב חסדא", "רב חנן בריה דרבא"]
    rid = add(b, dict(id="a1"), dict(kind_raw="position", text="x", roles=[role("holder", "רב"), role("transmitter", "פלוני אלמוני השלישי")]))
    t = trans(b, rid)
    assert t["state"] == "present" and t["unresolved_members"] == 1 and t["raw_chain"] == ["פלוני אלמוני השלישי"]


def test_B_silence_is_unknown_and_formula_in_quote_is_flagged():
    b = make()
    s = b.source.by_tractate["Meilah"]
    ev = lambda i: [dict(segment_id=s[i], quote=b.source.segments[s[i]].raw)]
    a = trans(b, add(b, dict(id="a0"), dict(kind_raw="position", text="x", roles=[role("holder", "אביי")], evidence=ev(1))))
    c = trans(b, add(b, dict(id="a1"), dict(kind_raw="position", text="x", roles=[role("holder", "רב")], evidence=ev(0), transmitter_field_null=True)))
    d = trans(b, add(b, dict(id="a2"), dict(kind_raw="position", text="x", roles=[role("holder", "אביי")], evidence=ev(1), transmitter_field_null=True)))
    assert (a["state"], a["basis"]) == ("unknown", "not_recorded_and_no_marker_in_quote")
    assert (c["state"], c["basis"]) == ("unknown", "transmission_marker_in_quote_without_producer_chain")
    assert d["state"] == "absent"


def test_B_canonical_chain_ends_with_the_authority():
    b = make()
    t = trans(b, add(b, dict(id="a0"), dict(kind_raw="position", text="x", roles=[role("holder", "רב")], transmission_chain=["רב יהודה", "רב"])))
    assert [m["surface"] for m in t["members"]] == ["רב יהודה"] and t["chain_terminus"]["surface"] == "רב"
    t = trans(b, add(b, dict(id="a1"), dict(kind_raw="position", text="x", roles=[role("holder", "רב")], transmission_chain=["רב"])))
    assert t["state"] == "absent" and t["basis"] == "producer_chain_contains_only_the_authority"


def test_B_explicit_null_yields_to_another_named_speaker():
    b = make(["אמר רבה אשכחתינהו לרבנן דיתבי וקאמרי הכי לאביי", "ב", "ג"])
    s = b.source.by_tractate["Meilah"][0]
    t = trans(b, add(b, dict(id="a0"), dict(kind_raw="position", text="x", roles=[role("holder", "אביי")], transmitter_field_null=True, evidence=[dict(segment_id=s, quote=b.source.segments[s].raw)])))
    assert (t["state"], t["basis"]) == ("unknown", "another_named_speaker_opens_the_quote")


def test_one_unknown_candidate_is_not_ambiguity():
    from bavli_dataset.persons import Registry
    g = Registry()
    assert g.resolve("Honi", hint=["Honi"]).state == "unresolved"
    assert g.resolve("פלוני", hint=["רבי אליעזר", "רבי אלעזר"]).state == "ambiguous"


# C ---------------------------------------------------------------------
@pytest.mark.parametrize("raw,norm", [("holder_or_speaker", "holder_or_speaker"), ("quoted_authority", "quoted_authority"), ("answerer", "answerer"), ("questioner", "questioner"), ("reporting_speaker", "reporter"), ("transmitter", "transmitter"), ("addressee", "addressee")])
def test_C_roles_are_not_promoted_to_holder(raw, norm):
    assert vocab.role(raw)[0] == norm


def test_C_unknown_role_is_reported_not_guessed():
    assert vocab.role("mystery_role")[0] == "unresolved_role"


def test_C_names_keep_ambiguity():
    c = persons.classify
    assert c("רב").person_id and c("רב").person_id not in {c(x).person_id for x in ("רב אסי", "רב יהודה", "רבא", "רבה")}
    assert c("רבא").person_id != c("רבה").person_id
    for x in ("חד אמר", "רבי אמי ורבי אסי", "רבה או רבא"):
        assert c(x).state != "exact_name", x
    assert c("בית הלל").category == "school"
    assert c("שטיינזלץ").category == "modern_commentator" and c("סתם").category == "anonymous_voice"


def test_C_commentary_is_never_a_primary_opinion():
    b = make()
    rid = add(b, dict(id="a0"), dict(kind_raw="claim", text="x", origin_raw="commentary_attributed", commentary_ref="Steinsaltz", roles=[role("holder_or_speaker", "שטיינזלץ")]))
    assert b.rec[rid]["commentary_derived"] and [a["role"] for a in b.t["attributions"]] == ["commentator"]


# D ---------------------------------------------------------------------
def test_D_empty_conditions_are_unknown():
    b = make()
    st = lambda i, **k: b.rec[add(b, dict(id=i), dict(kind_raw=k.pop("kind", "claim"), text="x", **k))]["conditions_state"]
    assert st("a", conditions=[]) == "unknown_empty_field"
    assert st("b", conditions_field=False) == "not_extracted"
    assert st("c", conditions=["בכוליא"]) == "recorded"
    assert st("d", kind="boundary") == "not_applicable"


def test_provisional_is_not_an_argument_status():
    assert vocab.argument_status("provisional", "claim") == ("not_stated", "annotation_state_not_argument")


@pytest.mark.parametrize("raw,kind,norm", [
    ("asserted at cited stage; qualifications and rejected hypotheses separately linked", "claim", "asserted"), ("asserted in specified version", "claim", "asserted"),
    ("conditional; AI provisional; wider dispute retained", "claim", "qualified"), ("local proof stage; counterexamples, rejected distinctions retained", "claim", "unmapped"),
    ("rejected_in_unit", "claim", "rejected"), ("unanswered_in_unit", "question", "open"), ("unresolved_teiku", "question", "open_teiku"), ("partial", "question", "not_stated")])
def test_caveats_after_the_status_do_not_change_it(raw, kind, norm):
    assert vocab.argument_status(raw, kind)[0] == norm


# F ---------------------------------------------------------------------
class FakeArchive:
    family = "recovered_waves"


def store(atom):
    b = make()
    s = UnitStore(b, FakeArchive(), "wave", "Meilah")
    s.add("b", dict(id="u", atoms=[atom], source_ids=[]), "art_x")
    return b, s


def test_F_expected_before_is_enforced():
    a = dict(id="a1", text="old")
    b, s = store(a)
    assert s.patch_atom("u", "a1", art="p1", before=dict(id="a1", text="OTHER"), after=dict(id="a1", text="new"))["status"] == "unresolved_expected_before_mismatch"
    assert s.current("u")["atoms"][0]["text"] == "old"
    assert s.patch_atom("u", "a1", art="p2", before=a, after=dict(id="a1", text="new"))["status"] == "applied"
    assert s.current("u")["atoms"][0]["text"] == "new" and a["text"] == "old"
    assert s.patch_atom("u", "a1", art="p2", before=a, after=dict(id="a1", text="new"))["status"] == "already_effective"
    assert s.patch_atom("u", "a9", art="p3", before={}, after={})["status"] == "rejected_target_missing"


def test_F_id_less_atoms_survive_insertions():
    A = lambda t, ans=None: dict(source_id="seg", text=t, answer_to=ans)
    k = recovered.Keys()
    k1, _, _ = recovered.align([], [], [A("q"), A("r", 0)], k)
    k2, gone, born = recovered.align([A("q"), A("r", 0)], k1, [A("q"), A("new", 0), A("r", 0)], k)
    assert (k2[0], k2[2]) == tuple(k1) and not gone and born == [k2[1]]
    before, after = recovered.with_links(k1, dict(atoms=[A("q"), A("r", 0)])), recovered.with_links(k2, dict(atoms=[A("q"), A("new", 0), A("r", 0)]))
    assert before[1] == after[2]


def test_canonical_supersession_one_to_one_vs_split():
    R = lambda i, sup=None, layer="claims": [(dict(id=i, layer=layer, supersedes=sup or []), "a", "")]
    heads, one, succ, _ = canonical.chains({"a": R("a"), "a2": R("a2", ["a"]), "b": R("b"), "b1": R("b1", ["b"]), "b2": R("b2", ["b"])})
    assert one == {"a": "a2"} and sorted(succ["b"]) == ["b1", "b2"] and set(heads) == {"a", "b", "b1", "b2"}


# G ---------------------------------------------------------------------
def test_G_every_occurrence_is_grouped_and_reuse_never_crosses_a_split():
    shared = " ".join("אבגדהוזחטיכלמנסעפצקרשת"[i % 22] * 2 + "אבגדה"[i % 5] for i in range(30))
    texts = ["פתיחה אחת " + shared] + [f"מילוי {'אב' * (i + 2)} {'גד' * (i + 2)}" for i in range(12)] + ["פתיחה אחרת לגמרי " + shared]
    b = make(texts)
    segs = b.source.by_tractate["Meilah"]
    occ = [b.add_occurrence(namespace="t", family="codex_fv2", tractate="Meilah", batch="b", unit_key=f"u{i}", title=f"נושא {i}", summary=None, core_ids=[s], artifact_id="x")["occurrence_id"] for i, s in enumerate(segs)]
    parallels.build(b)
    for kind in ("leakage", "text_reuse", "thematic"):
        assert sorted(m["occurrence_id"] for m in b.t["group_memberships"] if m["group_type"] == kind) == sorted(occ)
    assert b.group_of["leakage"][occ[0]] == b.group_of["leakage"][occ[-1]] and b.group_of["text_reuse"][occ[0]] == b.group_of["text_reuse"][occ[-1]]
    assert any(e["edge_type"] == "text_reuse_family_candidate" and e["sample_anchors"] for e in b.t["parallel_edges"])
    assert any(g["singleton"] for g in b.t["groups"])


def test_G_split_is_stable_and_frozen_conflicts_are_excluded():
    assert parallels.split_of("k") == parallels.split_of("k")
    b = make(["א ב", "ג ד"])
    s = b.source.by_tractate["Meilah"]
    o = [b.add_occurrence(namespace="t", family="codex_fv2", tractate="Meilah", batch="b", unit_key=k, title=k, summary=None, core_ids=s, artifact_id="x")["occurrence_id"] for k in ("u", "v")]
    parallels.build(b, {o[0]: "train", o[1]: "test"})
    assert {g["split"] for g in b.t["groups"] if g["group_type"] == "leakage"} == {"conflict_excluded"}


# Decisions ---------------------------------------------------------------
def test_two_scholars_in_a_unit_are_not_an_example_and_names_are_masked():
    b = make()
    n = lambda k, t, who, r="holder": dict(kind_raw=k, text=t, roles=[role(r, who)])
    q = add(b, dict(id="q"), n("question", "מה דינו לדעת אביי", "סתם", "questioner"))
    x = add(b, dict(id="x"), n("position", "אביי מתיר", "אביי"))
    y = add(b, dict(id="y"), n("position", "אסור", "רבא"))
    b.places = {r: [b.rec[r]["occurrence_id"]] for r in b.rec}
    b.group_of = {"leakage": {o: "g" for o in b.occ}}
    b.finalize()
    decisions.build(b)
    assert not b.t["decision_candidates"]
    for s in (x, y):
        b.add_relation(family="codex_fv2", src=s, tgt=q, type_raw="answers", derivation="embedded", artifact_id="a", key=s)
    decisions.build(b)
    rows = b.t["decision_candidates"]
    assert len(rows) == 2 and all(not r["eligible"] and "not_admitted" in r["exclusion_reasons"] for r in rows)
    assert "אביי" not in json.dumps([r["learner_input"] for r in rows], ensure_ascii=False)
    assert all(len(r["learner_input"]["alternatives"]) == 2 and "unresolved" in r["other_response_types"] for r in rows)
