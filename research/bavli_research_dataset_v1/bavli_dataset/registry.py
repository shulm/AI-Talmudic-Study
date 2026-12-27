"""Layer C: scholar counts and network, rebuilt from corrected attribution data."""
from __future__ import annotations

from collections import defaultdict

from . import ids

STATED = {"holder", "holder_or_speaker", "speaker"}          # who the producer says states or holds the record


def places(b):
    """record -> occurrences: exclusive unit, or source-overlap memberships for canonical records."""
    m = defaultdict(list)
    for x in b.t["occurrence_memberships"]:
        m[x["record_id"]].append(x["occurrence_id"])
    for r in b.rec.values():
        if r["occurrence_id"] and r["record_id"] not in m:
            m[r["record_id"]].append(r["occurrence_id"])
    return m


def build(b):
    leak = b.group_of["leakage"]
    where = b.places = places(b)
    trans = {x["revision_id"]: x for x in b.t["transmissions"] if x["version_status"] == "effective"}
    eff = {r["revision_id"]: r for r in b.rec.values() if r["version_status"] == "effective"}
    counts = defaultdict(lambda: (set(), set(), set(), set()))

    def hit(key, rid):
        c = counts[key]
        c[0].add(rid)
        for o in where.get(rid, ()):
            c[1].add(o)
            c[2].add(leak[o])
        c[3].add(b.rec[rid]["tractate"])

    holders = defaultdict(dict)          # record -> {person: role}
    for a in b.t["attributions"]:
        r = eff.get(a["revision_id"])
        if r is None or not a["person_id"]:
            continue
        hit((a["person_id"], a["role"], r["kind"], (trans.get(a["revision_id"]) or {}).get("state", "not_applicable")), r["record_id"])
        hit((a["person_id"], "any_role", "any", "any"), r["record_id"])
        if a["role"] in STATED and a["identity_category"] == "individual" and a["identity_state"] == "exact_name" and not r["commentary_derived"]:
            holders[r["record_id"]].setdefault(a["person_id"], a["role"])
    net = defaultdict(set)
    for x in trans.values():
        r = eff.get(x["revision_id"])
        if r is None or x["state"] != "present":
            continue
        chain = [m["person_id"] if m["identity_state"] == "exact_name" else None for m in x["members"]]
        for p in {p for p in chain if p}:
            hit((p, "transmitter", r["kind"], "present"), r["record_id"])
            hit((p, "any_role", "any", "any"), r["record_id"])
        for p, q in zip(chain, chain[1:] + [x["holder_person_id"]]):     # outermost reporter first
            if p and q and p != q:
                net[(p, q, "transmits_from")].add(r["record_id"])
    KIND = {"disagrees": "recorded_dispute", "challenges": "recorded_challenge", "rejects": "recorded_rejection", "supports": "recorded_support", "answers": "recorded_answer"}
    for rel in b.t["relations"]:
        if rel["version_status"] == "effective" and rel["type"] in KIND and rel["endpoint_state"] == "resolved":
            for p in holders.get(rel["src_record_id"], ()):
                for q in holders.get(rel["tgt_record_id"], ()):
                    if p != q:
                        net[(p, q, KIND[rel["type"]])].add(rel["src_record_id"])
    inocc = defaultdict(lambda: defaultdict(set))
    for rid, ps in holders.items():
        for o in where.get(rid, ()):
            for p in ps:
                inocc[o][p].add(rid)
    co = defaultdict(set)
    for o, ps in inocc.items():
        ps = sorted(ps)
        for i, p in enumerate(ps):
            for q in ps[i + 1:]:
                co[(p, q)].add(o)
    for (p, role, kind, tr), (r, o, g, t) in sorted(counts.items()):
        b.add("scholar_counts", person_id=p, role=role, record_kind=kind, transmission_state=tr, records=len(r), occurrences=len(o), unique_problems=len(g), tractates=len(t))
    for (p, q, typ), rs in sorted(net.items()):
        os_ = {o for r in rs for o in where.get(r, ())}
        b.add("scholar_edges", edge_id=ids.derived_id("sed_", p, q, typ), src_person_id=p, tgt_person_id=q, edge_type=typ, records=len(rs), occurrences=len(os_), unique_problems=len({leak[o] for o in os_}),
              sample_record_ids=sorted(rs)[:20], review_state="unreviewed", basis="recorded_relation_or_chain")
    for (p, q), os_ in sorted(co.items()):
        b.add("scholar_edges", edge_id=ids.derived_id("sed_", p, q, "co_discussed"), src_person_id=p, tgt_person_id=q, edge_type="co_discussed", records=None, occurrences=len(os_), unique_problems=len({leak[o] for o in os_}),
              sample_record_ids=[], review_state="unreviewed", basis="co_occurrence_only_not_agreement_or_dispute")
    b.holders = holders
