"""Leakage-safe evaluation protocol for P(answer | question, alternatives, observed history).

No weights are learned. The scorer is a fixed lexical kernel, there to exercise the
protocol and its controls. Ineligible rows are refused, so in this release the
harness runs only on synthetic fixtures.
"""
from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict

ALLOWED = {"question", "question_conditions", "alternatives"}
ARMS = ("text_only", "scholar_tendency", "own_history", "matched_other_history", "shuffled_history")


class IneligibleRecord(ValueError):
    pass


def check(rows):
    for r in rows:
        if not r["eligible"] or r["exclusion_reasons"]:
            raise IneligibleRecord(f"{r['example_id']}: {r['exclusion_reasons'] or 'eligible=False'}")
        if set(r["learner_input"]) - ALLOWED:
            raise ValueError("evaluator fields leaked into the learner input: " + str(set(r["learner_input"]) - ALLOWED))
        if r["leakage_group"] is None or r["split"] not in ("train", "dev", "test"):
            raise ValueError("row has no leakage group or split")
    split = defaultdict(set)
    for r in rows:
        split[r["leakage_group"]].add(r["split"])
    if any(len(v) > 1 for v in split.values()):
        raise ValueError("a leakage group crosses splits")


def bag(t):
    return Counter(re.findall(r"[א-ת]{2,}|[a-z]{3,}", (t or "").lower()))


def cos(a, b):
    d = sum(n * b[w] for w, n in a.items() if w in b)
    return d / math.sqrt(sum(n * n for n in a.values()) * sum(n * n for n in b.values())) if d else 0.0


def softmax(x):
    m = max(x)
    e = [math.exp(v - m) for v in x]
    return [v / sum(e) for v in e]


def predict(row, history, arm, beta=4.0):
    """`history` rows come from the training split only; their choices are observed behaviour."""
    q = bag(row["learner_input"]["question"])
    alts = [bag(a["text"]) for a in row["learner_input"]["alternatives"]]
    if arm == "text_only":
        return softmax([beta * cos(q, a) for a in alts])
    s = [0.0] * len(alts)
    for h in history:
        hq = bag(h["learner_input"]["question"])
        w = 1.0 if arm == "scholar_tendency" else .1 + cos(q, hq)
        for a in h["learner_input"]["alternatives"]:
            sign = 1 if a["alternative_id"] == h["observed_choice"] else -1 / max(1, len(h["learner_input"]["alternatives"]) - 1)
            for i, x in enumerate(alts):
                s[i] += w * sign * cos(x, bag(a["text"]))
    z = max(1, len(history)) ** .5
    return softmax([beta * v / z for v in s])


def evaluate(rows, seed=20261224):
    check(rows)
    rng = random.Random(seed)
    train = defaultdict(list)
    for r in rows:
        if r["split"] == "train":
            train[r["evaluator"]["target_person_id"]].append({**r, "observed_choice": r["evaluator"]["chosen_alternative_id"]})
    people = sorted(train)
    # Shuffled control: the same histories with each choice replaced at random within its problem.
    shuffled = {p: [{**h, "observed_choice": rng.choice([a["alternative_id"] for a in h["learner_input"]["alternatives"]])} for h in train[p]] for p in people}
    loss = {a: [] for a in ARMS}
    for r in sorted((r for r in rows if r["split"] == "test"), key=lambda r: r["example_id"]):
        p = r["evaluator"]["target_person_id"]
        own = train.get(p, [])
        # Matched other scholar: closest history length, ties by ID.
        other = min((q for q in people if q != p), key=lambda q: (abs(len(train[q]) - len(own)), q), default=None)
        ids = [a["alternative_id"] for a in r["learner_input"]["alternatives"]]
        gold = ids.index(r["evaluator"]["chosen_alternative_id"])
        for arm, h in (("text_only", []), ("scholar_tendency", own), ("own_history", own), ("matched_other_history", train.get(other, [])), ("shuffled_history", shuffled.get(p, []))):
            loss[arm].append(-math.log(max(1e-9, predict(r, h, arm)[gold])))
    return dict(test_rows=len(loss["text_only"]), log_loss={a: round(sum(v) / len(v), 4) if v else None for a, v in loss.items()}, uniform_reference="log(number of alternatives)")
