"""Candidate decision examples for P(answer | question, alternatives, observed history).

Nothing here is a training record.  Each row lists why it is not eligible; the
qualified export contains only rows without exclusions and is empty in this release.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from functools import lru_cache

from . import ids
from .source import normalize

RESPONDS = {"answers", "resolves", "addresses_question", "linked_response"}
MASK = "[חכם]"


def build(b):
    leak = b.group_of["leakage"]
    split = {m["group_id"]: m["split"] for m in b.t["group_memberships"] if m["group_type"] == "leakage"}
    rec = {k: r for k, r in b.rec.items() if r["version_status"] == "effective"}
    trans = {x["record_id"]: x for x in b.t["transmissions"] if x["version_status"] == "effective"}
    attr = defaultdict(list)
    for a in b.t["attributions"]:
        r = rec.get(a["record_id"])
        if r and r["revision_id"] == a["revision_id"]:
            attr[a["record_id"]].append(a)
    conds = defaultdict(list)
    for c in b.t["conditions"]:
        if c["record_id"] in rec and rec[c["record_id"]]["revision_id"] == c["revision_id"]:
            conds[c["record_id"]].append(c["text"])
    restricted = defaultdict(set)
    for x in b.t["restrictions"]:
        if x["scope_type"] in ("record", "occurrence", "tractate") and x["scope_id"]:
            restricted[x["scope_id"]].add(x["kind"])
    flagged = {o for f in b.t["quality_flags"] for o in f["occurrence_ids"]}
    names = {a["surface"] for a in b.t["person_aliases"] if a["surface"] and a["identity_category"] in ("individual", "unresolved")}
    long = sorted((n for n in names if len(n) > 4), key=lambda x: (-len(x), x))
    short = re.compile(r"(?<![א-ת])([ולשבמדכה]{0,2})(?:" + "|".join(sorted((re.escape(n) for n in names if 2 <= len(n) <= 4), key=lambda x: (-len(x), x)) + ["רב"]) + r")(?![א-ת\"״'׳])")

    @lru_cache(None)
    def mask(text):
        out = text or ""
        for n in long:
            if n in out:
                out = out.replace(n, MASK)
        return short.sub(lambda m: m.group(1) + MASK, out)

    problems = {}            # key -> dict(question, answers, basis)
    disputes = defaultdict(set)
    for rel in b.t["relations"]:
        if rel["version_status"] != "effective" or rel["endpoint_state"] != "resolved":
            continue
        s, t = rec.get(rel["src_record_id"]), rec.get(rel["tgt_record_id"])
        if not s or not t:
            continue
        if rel["type"] == "has_response":          # recorded question -> response
            s, t = t, s
        if (rel["type"] in RESPONDS or rel["type"] == "has_response") and t["kind"] == "question" and s["kind"] in ("claim", "position"):
            problems.setdefault(t["record_id"], dict(question=t, answers={}, basis=set()))
            problems[t["record_id"]]["answers"][s["record_id"]] = s
            problems[t["record_id"]]["basis"].add("linked_responses:" + rel["type"])
        elif rel["type"] == "disagrees" and s["kind"] in ("claim", "position") and t["kind"] in ("claim", "position"):
            disputes[s["record_id"]].add(t["record_id"])
            disputes[t["record_id"]].add(s["record_id"])
    covered = {a for p in problems.values() if len(p["answers"]) > 1 for a in p["answers"]}
    seen = set()
    for r in sorted(disputes):
        if r in seen:
            continue
        comp, todo = set(), [r]
        while todo:
            x = todo.pop()
            if x not in comp:
                comp.add(x)
                todo += disputes[x]
        seen |= comp
        if not comp <= covered:
            problems["dispute:" + min(comp)] = dict(question=None, answers={x: rec[x] for x in comp}, basis={"explicit_dispute_relation"})
    n_single = 0
    for key in sorted(problems):
        p = problems[key]
        q = p["question"]
        ans = [p["answers"][k] for k in sorted(p["answers"])]
        if len({normalize(a["text"] or "") for a in ans}) < 2:
            n_single += 1
            continue
        occs = sorted({o for a in ans + ([q] if q else []) for o in b.places.get(a["record_id"], ())})
        groups = sorted({leak[o] for o in occs})
        pid = ids.derived_id("prb_", key)
        alts = sorted(({"alternative_id": ids.derived_id("alt_", pid, a["record_id"]), "text": mask(a["text"]), "conditions": [mask(c) for c in conds[a["record_id"]]]} for a in ans), key=lambda x: x["alternative_id"])
        for a in ans:
            for h in attr[a["record_id"]]:
                if h["identity_category"] not in ("individual", "unresolved") or h["role"] not in ("holder", "holder_or_speaker", "speaker", "holder_candidate", "answerer"):
                    continue
                tr = trans.get(a["record_id"]) or {}
                why = ["not_admitted", "semantically_unreviewed", "alternatives_not_verified_as_competing"]
                if q is None:
                    why.append("question_not_recorded")
                if h["identity_state"] != "exact_name":
                    why.append("identity_" + h["identity_state"])
                if h["role"] != "holder":
                    why.append("role_not_established_as_holder:" + h["role"])
                if tr.get("state") != "absent":
                    why.append("transmission_" + tr.get("state", "unknown"))
                if a["commentary_derived"]:
                    why.append("commentary_derived")
                if a["conditions_state"] != "recorded":
                    why.append("conditions_" + a["conditions_state"])
                if a["argument_status"] in ("rejected", "retracted", "proposed", "uncertain", "open", "open_teiku", "challenged"):
                    why.append("argument_status_" + a["argument_status"])
                if len(groups) != 1:
                    why.append("multiple_or_no_leakage_groups")
                why += ["restriction:" + k for k in sorted(restricted[a["record_id"]] | {k for o in occs for k in restricted[o]} | restricted[a["tractate"]])]
                if any(o in flagged for o in occs):
                    why.append("quality_flag:low_extraction_density")
                if any(b.occ[o]["analysis_role"] == "overlapping_alternate" for o in occs):
                    why.append("overlapping_alternate_annotation")
                b.add("decision_candidates", example_id=ids.derived_id("dex_", pid, a["record_id"], h["attribution_id"]), problem_id=pid, occurrence_ids=occs, tractate=a["tractate"], ref=a["first_ref"], problem_basis=sorted(p["basis"]),
                      learner_input=dict(question=mask(q["text"]) if q else None, question_conditions=[mask(c) for c in conds[q["record_id"]]] if q else [], alternatives=alts),
                      evaluator=dict(target_person_id=h["person_id"], target_surface=h["surface"], chosen_alternative_id=ids.derived_id("alt_", pid, a["record_id"]), position_record_id=a["record_id"], position_revision_id=a["revision_id"],
                                     role=h["role"], identity_state=h["identity_state"], transmission_state=tr.get("state", "unknown"), argument_status=a["argument_status"], review_state=a["review_state"],
                                     question_record_id=q["record_id"] if q else None),
                      other_response_types=["conditional", "unresolved", "no_recorded_position"], leakage_group=groups[0] if len(groups) == 1 else None, split=split.get(groups[0]) if len(groups) == 1 else None,
                      chronology="not_inferable_from_daf_order", eligible=False, exclusion_reasons=why)
    b.decision_stats = dict(problems_with_responses=len(problems), problems_with_fewer_than_two_distinct_alternatives=n_single, candidates=len(b.t["decision_candidates"]),
                            exclusions=dict(Counter(w for d in b.t["decision_candidates"] for w in d["exclusion_reasons"]).most_common()))
