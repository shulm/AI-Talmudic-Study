import pytest

from bavli_dataset import evaluate as ev


def row(i, person, stance, split, other):
    q = f"question about {'cattle' if i % 2 else 'vessels'} number{i}"
    alts = [dict(alternative_id=f"{i}s", text=f"strict forbidden {'cattle' if i % 2 else 'vessels'}", conditions=[]), dict(alternative_id=f"{i}l", text=f"lenient permitted {'cattle' if i % 2 else 'vessels'}", conditions=[])]
    return dict(example_id=f"{person}{i:03}", eligible=True, exclusion_reasons=[], split=split, leakage_group=f"g{i}", learner_input=dict(question=q, question_conditions=[], alternatives=alts), evaluator=dict(target_person_id=person, chosen_alternative_id=f"{i}{stance}"))


def data():
    # A is strict and B lenient on the same problems, so only the right history helps.
    return [row(i, p, s, "train" if i < 30 else "test", None) for i in range(40) for p, s in (("A", "s"), ("B", "l"))]


def test_history_beats_controls_only_when_it_is_the_right_scholar():
    r = ev.evaluate(data())["log_loss"]
    assert r["own_history"] < r["text_only"] and r["own_history"] < r["shuffled_history"] < r["matched_other_history"]


def test_ineligible_and_leaking_rows_are_refused():
    d = data()
    with pytest.raises(ev.IneligibleRecord):
        ev.evaluate([dict(d[0], eligible=False, exclusion_reasons=["not_admitted"])] + d[1:])
    with pytest.raises(ValueError, match="evaluator fields"):
        ev.evaluate([dict(d[0], learner_input=dict(d[0]["learner_input"], holder="A"))] + d[1:])
    with pytest.raises(ValueError, match="crosses splits"):
        ev.evaluate([dict(d[0], split="test")] + d[1:])


def test_renaming_people_changes_nothing():
    d = data()
    e = [dict(r, evaluator=dict(r["evaluator"], target_person_id={"A": "person_x", "B": "person_y"}[r["evaluator"]["target_person_id"]])) for r in d]
    a, b = ev.evaluate(d)["log_loss"], ev.evaluate(e)["log_loss"]
    assert a == b
