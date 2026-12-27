"""Vocabulary mappings.

Original producer values are always kept in `*_raw`.  Each function returns
`(normalized, rule)`; every (dimension, family, raw, normalized, rule) used in a
release is exported to `vocab_mappings`, so no value is silently coerced.
"""
from __future__ import annotations

import re

KINDS = {
    "claim": "claim", "claims": "claim", "question": "question", "questions": "question",
    "position": "position", "positions": "position", "utterance": "utterance", "utterances": "utterance",
    "attribution": "attribution", "attributions": "attribution", "boundary": "boundary", "structure": "boundary",
    "uncertainty": "uncertainty", "uncertainties": "uncertainty", "edge": "relation", "edges": "relation",
    "relations": "relation",
}

# Hebrew discourse kinds of the recovered C4 passages. Whole-word tests, first match wins.
HEB_KIND = [
    ("objection", ("קושיה", "קושייה", "קושיא", "תמיהה", "השגה")),
    ("question", ("שאלה", "בעיה", "איבעיא", "בירור", "בקשת")),
    ("uncertainty", ("ספק",)),
    ("position", ("עמדה", "דעה", "שיטה", "מחלוקת")),
    ("claim", ("תשובה", "תירוץ", "ראיה", "דין", "טענה", "הלכה", "דחיה", "דחייה", "פסק", "טעם", "הסבר",
               "דרשה", "לימוד", "מסקנה", "כלל", "הבחנה", "חילוק", "פירוש", "ביאור", "הוכחה", "סיוע", "תנאי",
               "אוקימתא", "העמדה", "סברה", "הגדרה", "פרשנות", "מקור",
               "הצעה", "סייג", "הגבלה", "אפשרות", "תיקון", "תגובה", "דיוק", "היסק", "הכרעה", "חלופה", "הוראה", "נימוק",
               "יישוב", "הנחה", "תוצאה", "השוואה")),
    ("utterance", ("משנה", "ברייתא", "מימרא", "מסורת", "ציטוט", "פסוק", "מעשה", "סיפור", "אגדה", "פתיחה",
                   "תוספתא", "למה", "כותרת", "דו־שיח", "דיבור", "מאמר", "אמירה",
                   "מימרה", "גרסה", "עדות", "מקרה", "מסירה", "בקשה", "לשון אחרת")),
]


# English discourse kinds of the recovered C5 (Sotah) and Taanit batches.
DISCOURSE_KIND = {
    **dict.fromkeys(("objection", "challenge", "refutation"), "objection"),
    **dict.fromkeys(("rule", "inference", "reason", "proof", "answer", "alternative", "qualification", "rejection", "argument", "explanation",
                     "conditional", "resolution", "derivation", "limitation", "distinction", "interpretation", "conclusion", "response"), "claim"),
    **dict.fromkeys(("case", "speech", "report", "narrative", "baraita", "mishnah", "mishna", "quotation", "testimony"), "utterance"),
}


def kind(raw, hebrew=False):
    if raw in KINDS:
        return KINDS[raw], "exact"
    if raw in DISCOURSE_KIND:
        return DISCOURSE_KIND[raw], "discourse_kind"
    if hebrew and raw:
        for norm, words in HEB_KIND:
            if any(w in raw for w in words):
                return norm, "hebrew_keyword"
    return "other", "unmapped"


ORIGINS = {
    "source_explicit": "source_explicit", "literal": "source_literal", "source_paraphrase": "source_paraphrase",
    "editorial_inference": "editorial_inference", "commentary_attributed": "commentary_attributed",
}


def origin(raw):
    return (ORIGINS[raw], "exact") if raw in ORIGINS else ("unknown", "missing" if raw is None else "unmapped")


# Values that describe annotation state, not the argument.
ANNOTATION_ONLY = {"provisional", "flagged", "recorded", "self_contained", "structural", "valid", "attributed"}

# Canonical `answer_set_status`: how complete the recorded answers are, not whether the Gemara resolved it.
ANSWER_SET = {"partial", "none", "unreviewed_alternatives", "complete"}

STATUS_EXACT = {
    "asserted": "asserted", "stated": "asserted", "accepted": "accepted", "cited": "asserted", "asserted locally": "asserted",
    "answered": "answered", "answered_in_unit": "answered", "provisional_answered": "answered", "resolved": "answered",
    "answered_across_amud": "answered", "answered_cross_unit": "answered",
    "open": "open", "open_unanswered": "open", "open_unresolved": "open", "unresolved": "open", "teiku": "open_teiku",
    "open_teiku": "open_teiku", "asked": "asked", "provisional_open": "open",
    "rejected": "rejected", "rejected_hypothesis": "rejected", "rejected_proposal": "rejected", "rejected_proof": "rejected",
    "proposed_rejected": "rejected", "proposed_then_rejected": "rejected", "proof_rejected": "rejected", "refuted": "rejected",
    "proposed": "proposed", "proposal": "proposed", "hypothetical": "proposed", "considered_side": "proposed",
    "side_of_inquiry": "proposed", "challenged": "challenged", "disputed": "disputed", "retracted": "retracted",
    "retracted_or_revised": "retracted", "uncertain": "uncertain", "ambiguous": "uncertain", "conditional": "qualified",
    "qualified": "qualified", "transmission_variant": "variant", "alternative_version": "variant", "alternative": "variant",
    "answer": "asserted", "superseded": "retracted", "queried": "challenged", "reconciled": "answered",
}

STATUS_KEYWORDS = [
    ("variant", ("variant", "alternative_version", "version")),
    ("retracted", ("retract", "withdraw", "חזרה", "חזר בו")),
    ("rejected", ("reject", "refut", "defeated", "disproved", "נדח", "דחוי", "תיובתא")),
    ("open_teiku", ("teiku", "teyku", "תיקו")),
    ("open", ("unanswered", "unresolved", "open", "pending", "לא נפתר", "פתוח", "לא הוכרע")),
    ("answered", ("answered", "resolved", "נענ", "נפתר", "מיושב")),
    ("challenged", ("challeng", "objection", "קושי", "מוקשה")),
    ("disputed", ("disput", "contested", "מחלוקת", "שנוי")),
    ("proposed", ("propos", "hypothe", "tentative", "suggest", "considered", "הצעה", "הווה אמינא", "הוה אמינא")),
    ("uncertain", ("uncertain", "ambigu", "doubt", "ספק")),
    ("qualified", ("qualif", "condition", "limited", "מותנ", "מוגבל")),
    ("accepted", ("accept", "conclu", "sustain", "מסקנ", "התקבל")),
    ("boundary", ("boundary", "continu", "starts", "ends", "cross_unit")),
    ("asserted", ("assert", "stated", "claim", "answer", "נאמר", "מפורש")),
]


def argument_status(raw, record_kind=None):
    """Argument status only. `provisional` is an annotation state -> `not_stated`."""
    if raw is None or raw == "":
        return "not_stated", "missing"
    s = str(raw).strip()
    if record_kind == "question" and s in ANSWER_SET:
        return "not_stated", "answer_inventory_state_not_argument"
    if s in ANNOTATION_ONLY:
        return "not_stated", "annotation_state_not_argument"
    if s in STATUS_EXACT:
        return STATUS_EXACT[s], "exact"
    low = s.lower()
    if record_kind == "boundary":
        return "boundary", "boundary_kind"
    # Producers often add caveats after the status ("asserted at cited stage; rejected hypotheses separately
    # linked"). Only the leading clause describes this record, and its first keyword decides.
    clause = re.split(r"[;,.(]| but | with |;| not | no ", low, maxsplit=1)[0]
    if low.startswith(("no ", "not ", "non")) or not clause.strip():
        return "unmapped", "unmapped"
    if "teiku" in clause or "תיקו" in clause:
        return "open_teiku", "leading_clause_keyword"
    best = min(((clause.find(w), rank, norm) for rank, (norm, words) in enumerate(STATUS_KEYWORDS) for w in words if w in clause), default=None)
    if best:
        return best[2], "leading_clause_keyword"
    return "unmapped", "unmapped"


RELATIONS = {
    "answers": "answers", "answer": "answers", "proposes_answer": "answers", "proposed_answer": "answers",
    "answers_initially": "answers", "attempts_answer": "answers", "answers_in_part": "answers",
    "answers_partially": "answers", "alternative_answer": "answers", "responds_to": "answers", "responds": "answers",
    "answers_negatively": "answers", "answers_by_counterexample": "answers", "answers_finally": "answers",
    "answers_alternatively": "answers", "initial_answer": "answers", "resolves": "resolves", "reconciles": "resolves",
    "resolution": "resolves", "resolves_as_open": "leaves_open", "leaves_open": "leaves_open",
    "supports": "supports", "support": "supports", "grounds": "supports", "reinforces": "supports", "validates": "supports",
    "supports_question": "supports", "supports_objection": "supports", "evidence_for": "supports", "adopts": "supports",
    "agrees": "supports", "accepts": "supports",
    "challenges": "challenges", "objects_to": "challenges", "contradicts": "challenges", "attacks": "challenges",
    "opposes": "challenges", "objection": "challenges", "questions": "challenges", "counters": "challenges",
    "undercuts": "challenges", "probes": "challenges", "challenge": "challenges",
    "refutes": "rejects", "rejects": "rejects", "rebuts": "rejects", "rebuttal": "rejects", "rejects_proof": "rejects",
    "rejects_argument": "rejects", "refutation": "rejects", "rejection": "rejects", "defeats_derivation": "rejects",
    "qualifies": "qualifies", "limits": "qualifies", "limitation": "qualifies", "qualification": "qualifies",
    "refines": "qualifies", "limits_evidence_for": "qualifies", "limits_proof": "qualifies", "distinguishes": "distinguishes",
    "distinction": "distinguishes", "contrasts_with": "distinguishes", "contrasts": "distinguishes", "contrast": "distinguishes",
    "disagrees": "disagrees", "disagrees_with": "disagrees", "disputes": "disagrees", "disagreement": "disagrees",
    "alternative_to": "alternative_to", "alternative": "alternative_to", "proposes_alternative": "alternative_to",
    "alternative_derivation": "alternative_to", "variant_of": "variant_of", "alternative_version_of": "variant_of",
    "parallel_version": "variant_of", "parallels": "parallels", "parallel": "parallels", "same_topic_as": "parallels",
    "repeats": "parallels", "derives_from": "derives_from", "derived_from": "derives_from", "derivation": "derives_from",
    "inferred_from": "derives_from", "infers": "derives_from", "cites": "cites", "quotation": "cites", "citation": "cites",
    "uses": "cites", "explains": "explains", "clarifies": "explains", "elaborates": "explains", "interprets": "explains",
    "interpretation": "explains", "explanation": "explains", "explicates": "explains", "expounds": "explains",
    "comments_on": "explains", "extends": "explains", "exemplifies": "explains", "contextualizes": "explains",
    "sets_context": "explains", "motivates": "explains", "corrects": "revises", "replaces": "revises", "revises": "revises",
    "retracts": "revises", "retraction": "revises", "supersedes": "revises", "revision": "revises",
    "continues": "continues", "continuation": "continues", "completes": "continues", "continues_question": "continues",
    "position_states_claim": "states_claim", "position_addresses_question": "addresses_question", "answer_to": "linked_response", "context_ref": "linked_response", "response_or_support": "linked_response", "answers_or_challenges": "linked_response",
    "correction": "revises", "analogy": "analogy", "local_resolution": "resolves", "unresolved_outcome": "leaves_open", "harmonizes": "resolves", "endorses": "supports", "retracts_and_supersedes": "revises",
    "has_response": "has_response", "objection_answered": "has_response",
}


def relation(raw):
    if raw in RELATIONS:
        return RELATIONS[raw], "exact"
    low = str(raw or "").lower()
    for word, norm in (("answer", "answers"), ("respon", "answers"), ("refut", "rejects"), ("reject", "rejects"),
                       ("rebut", "rejects"), ("challeng", "challenges"), ("object", "challenges"), ("disagree", "disagrees"),
                       ("disput", "disagrees"), ("limit", "qualifies"), ("qualif", "qualifies"), ("support", "supports"),
                       ("contrast", "distinguishes"), ("distin", "distinguishes"), ("deriv", "derives_from"), ("altern", "alternative_to"),
                       ("parallel", "parallels"), ("explain", "explains"), ("continu", "continues")):
        if word in low:
            return norm, "keyword_heuristic"
    return "other", "unmapped"


# Producer role -> normalized role. `holder_or_speaker` stays ambiguous (Defect C).
ROLES = {
    "speaker": "speaker", "holder": "holder", "position_holder": "holder", "holder_candidate": "holder_candidate",
    "holder_or_speaker": "holder_or_speaker", "holder_or_quoted_speaker": "holder_or_speaker", "transmitter": "transmitter",
    "reporter": "reporter", "reporting_speaker": "reporter", "quoted_authority": "quoted_authority",
    "source_authority": "quoted_authority", "questioner": "questioner", "answerer": "answerer", "addressee": "addressee",
    "recipient": "addressee", "narrator": "anonymous_voice", "stam": "anonymous_voice", "tanna": "anonymous_voice",
    "anonymous": "anonymous_voice", "collective": "collective", "commentator": "commentator",
    "interpreter": "unresolved_role", "corrector": "unresolved_role", "other_holder": "unresolved_role",
    "anonymous_alternative": "unresolved_role", "alternative_attribution": "unresolved_role",
    "reported_holder": "unresolved_role",
}


def role(raw):
    if raw in ROLES:
        return ROLES[raw], "exact"
    return "unresolved_role", "missing" if raw is None else "unmapped"
