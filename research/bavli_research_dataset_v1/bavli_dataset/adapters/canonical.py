"""Canonical integration release plus the census delta (PR 30 + supplemental)."""
from __future__ import annotations

import gzip
import json
import re
from collections import defaultdict

from .. import ids, persons

NS = "canonical"
LAYER_KIND = {"structure": "structure", "utterances": "utterances", "claims": "claims", "attributions": "attributions", "questions": "questions", "positions": "positions", "edges": "edges"}


def lang(t):
    if not t:
        return None
    h, l = len(re.findall(r"[א-ת]", t)), len(re.findall(r"[A-Za-z]", t))
    return "he" if h > l else "en" if h * 4 < l else "mixed"


def load(ar, delta):
    parts = ar.match(r"/history/records\.parts/\d+\.jsonl$")
    ar.preload(parts)
    jobs = defaultdict(dict)       # tractate -> native_id -> [(record, artifact, state)]
    names = {}
    for p in sorted(parts):
        art = ar.artifact(p)
        for line in ar.bytes(p).decode("utf-8").splitlines():
            r = json.loads(line)
            # The integration release hashes compact sorted JSON with a trailing newline.
            if ids.sha256_bytes((ids.canon_json(r["record"]) + "\n").encode()) != r["record_sha256"]:
                raise RuntimeError(f"canonical record hash mismatch {r['corpus_key']}")
            jobs[r["job_id"]].setdefault(r["native_record_id"], []).append((r["record"], art, r["assembly_state"]))
    n = 0
    for line in gzip.decompress(delta.data).decode("utf-8").splitlines() if delta.data else ():
        r = json.loads(line)
        if ids.content_sha(r["record"]) != r["record_sha256"]:
            raise RuntimeError("delta record hash mismatch")
        jobs[r["job_id"]].setdefault(r["record"]["id"], []).append((r["record"], delta.id, r["delta_kind"]))
        names[r["job_id"]] = r["tractate"]
        n += 1
    return jobs, n


def ingest(b, ar, delta, census):
    names = {"bavli_" + ids.slug(t): t for t in b.source.pins}
    jobs, ndelta = load(ar, delta)
    excluded = {json.loads(l)["corpus_key"] for l in ar.bytes(ar.prefix + "/exclusion_ledger.jsonl").decode().splitlines()}
    alias = {}
    for job in sorted(jobs):
        ingest_job(b, ar, names[job], job, jobs[job], excluded, alias)
    side_tables(b, ar, alias, names)
    return alias


def chains(recs):
    """1:1 same-layer supersession keeps one logical identity; anything else is explicit lineage."""
    succ, pred = defaultdict(list), defaultdict(list)
    for nid, vs in recs.items():
        s = vs[-1][0].get("supersedes") or []
        for old in [s] if isinstance(s, str) else s:
            if old in recs:
                succ[old].append(nid)
                pred[nid].append(old)
    one = {o: n[0] for o, n in succ.items() if len(n) == 1 and len(pred[n[0]]) == 1 and recs[o][-1][0]["layer"] == recs[n[0]][-1][0]["layer"]}
    heads = [n for n in recs if not (len(pred[n]) == 1 and one.get(pred[n][0]) == n)]
    return heads, one, succ, pred


def ingest_job(b, ar, tract, job, recs, excluded, alias):
    segs = b.source.segments
    heads, one, succ, pred = chains(recs)
    line = {}
    for h in heads:
        c = [h]
        while c[-1] in one:
            c.append(one[c[-1]])
        line[h] = c
    head_of = {n: h for h, c in line.items() for n in c}
    status = {}
    for h, c in line.items():
        last = c[-1]
        if succ.get(last):
            status[h] = "superseded"
        elif recs[last][-1][2] == "excluded" or f'["{job}","{last}"]' in excluded:
            status[h] = "excluded"
        elif recs[last][-1][0].get("release_state") not in (None, "valid"):
            status[h] = "superseded" if recs[last][-1][0]["release_state"] == "superseded" else "excluded"
        else:
            status[h] = "effective"
    scope = ids.derived_id("occ_", NS, tract, "corpus")
    rid = {}
    for h, c in line.items():
        for n in c:
            rid[n] = ids.record_id(scope, h)
            alias[(job, n)] = rid[n]
    # occurrences from effective structure records
    occs, by_seg = {}, defaultdict(list)
    for h in sorted(line):
        r, art, _ = recs[line[h][-1]][-1]
        if r["layer"] == "structure" and status[h] == "effective":
            c = r["content"]
            core = [e["segment_id"] for e in r["evidence"]]
            left = {"open_left": "open", "open_both": "open", "closed": "closed", "open_right": "closed"}.get(c["boundary"], "unknown")
            right = {"open_right": "open", "open_both": "open", "closed": "closed", "open_left": "closed"}.get(c["boundary"], "unknown")
            o = b.add_occurrence(namespace=NS, family=ar.family, tractate=tract, batch=job, unit_key=h, native_unit_id=line[h][-1], title=c["title"], summary=None, core_ids=core, artifact_id=art,
                                 boundary_left=left, boundary_right=right, boundary_note=None if c["primary"] else "producer marks this as a non-primary (nested or alternative) structure",
                                 producer_title_lang=lang(c["title"]), unit_type="canonical_structure" if c["primary"] else "canonical_nested_structure", layer="canonical_partial_unqualified")
            occs[h] = o
            for s in dict.fromkeys(core):
                by_seg[s].append(o)
    # attribution records linked to claims/questions/utterances
    linked = defaultdict(list)
    for h in sorted(line):
        if status[h] == "effective":
            r = recs[line[h][-1]][-1][0]
            if r["layer"] == "attributions":
                for t in r["links"]:
                    linked[t].append(r)

    def attr_roles(record):
        direct = linked.get(record["id"], [])
        basis = "linked_attribution_record"
        if not direct and record["layer"] in ("claims", "questions"):
            direct = [a for t in record["links"] if t in recs and recs[t][-1][0]["layer"] == "utterances" for a in linked.get(t, [])]
            basis = "attribution_record_of_linked_utterance"
        return [dict(role=a["content"]["role"], surface=a["content"]["surface"], candidates=a["content"]["candidates"], scope=a["content"]["scope"], basis=f"{basis}:{a['id']}",
                     chain=a["content"]["transmission_chain"]) for a in direct]

    def norm(record):
        c, L = record["content"], record["layer"]
        d = dict(kind_raw=LAYER_KIND[L], origin_raw=record["origin"], review_state=record["review_state"], annotation_state="canonical_partial_unqualified",
                 uncertainty=record["uncertainty"] or None, scope=c.get("scope"),
                 evidence=[dict(segment_id=e["segment_id"], quote=e["quote"], start=e["start_char"], end=e["end_char"]) for e in record["evidence"]])
        if L == "claims":
            d.update(text=c["proposition"], assertion_mode=c["assertion_mode"], status_raw=c["assertion_mode"], conditions=c["conditions"], roles=attr_roles(record))
        elif L == "positions":
            claim = recs.get(c["claim_id"], [[{}]])[-1][0]
            hs = [h if isinstance(h, str) else h.get("surface") or ids.canon_json(h) for h in c["holder_candidates"]]
            roles = [dict(role="holder" if len(hs) == 1 else "holder_candidate", surface=h, basis="producer_field:holder_candidates") for h in hs]
            near = attr_roles(claim) if claim else []
            names = {persons.classify(h).name for h in hs} - {None}
            chain = next((a["chain"] for a in near if len(a["chain"]) > 1 and persons.classify(str(a["chain"][-1])).name in names), [])
            d.update(text=(claim.get("content") or {}).get("proposition"), text_type="inherited_from_linked_claim", status_raw=c["local_status"], conditions=c["conditions"], roles=roles, transmission_chain=chain)
        elif L == "questions":
            d.update(text=c["formulation"], status_raw=c["answer_set_status"], conditions=c["conditions"], roles=[{**r, "role": "questioner" if r["role"] == "speaker" else r["role"]} for r in attr_roles(record)])
        elif L == "utterances":
            d.update(text=c["discourse_role"], text_type="discourse_label", roles=[dict(role="speaker", surface=c["textual_voice"], basis="producer_field:textual_voice")], conditions_field=False)
        elif L == "attributions":
            d.update(text=c["scope"], text_type="attribution_scope", conditions_field=False, transmission_chain=c["transmission_chain"],
                     roles=[dict(role=c["role"], surface=c["surface"], candidates=c["candidates"], scope=c["scope"], basis="attribution_record")])
        elif L == "structure":
            d.update(text=c["title"], text_type="structure_title", status_raw=c["boundary"])
        elif L == "edges":
            d.update(text=None, conditions_field=False)
        d["roles"] = [r for r in d.get("roles") or []]
        d["text_lang"] = lang(d.get("text"))
        d["chain_order"] = "as_recorded_outermost_first_authority_last"
        return d

    for h in sorted(line):
        c = line[h]
        versions = [(r, art, None) for n in c for r, art, _ in recs[n]]
        final = versions[-1][0]
        cand = {}
        if h in occs:
            cand = {occs[h]["occurrence_id"]: occs[h]}
        else:
            for e in final["evidence"]:
                for o in by_seg.get(e["segment_id"], []):
                    cand[o["occurrence_id"]] = o
        occ = next(iter(cand.values())) if len(cand) == 1 else None
        got = b.add_record_versions(occ=occ, namespace=NS, family=ar.family, tractate=tract, batch=job, unit_key="corpus", local_id=h, versions=versions, normalizer=norm, native_id=c[-1],
                                    extra_aliases=c[:-1], scope_id=scope, final_status=status[h])
        assert got == rid[h]
        if status[h] == "effective":
            if cand:
                for oid in sorted(cand):
                    b.add("occurrence_memberships", occurrence_id=oid, record_id=got, basis="own_structure" if h in occs else "source_overlap", exclusive=len(cand) == 1)
            else:
                b.add("pending_context", record_id=got, tractate=tract, native_id=c[-1], reason="No effective structure interval overlaps the record evidence; semantic context unresolved", coverage_credit=0,
                      segment_ids=sorted({e["segment_id"] for e in final["evidence"]}))
        if status[h] == "superseded" and succ.get(c[-1]):
            b.add("lineage", lineage_id=ids.derived_id("lin_", job, c[-1]), object_type="record", namespace=NS, tractate=tract, native_id=c[-1], type="split_or_merge" if len(succ[c[-1]]) > 1 or any(len(pred[x]) > 1 for x in succ[c[-1]]) else "cross_layer_replacement",
                  predecessor=[rid[c[-1]]], successors=sorted({rid[x] for x in succ[c[-1]]}), artifact_id=None, note="canonical supersession")
    # relations
    for h in sorted(line):
        for n in line[h]:
            for r, art, _ in recs[n]:
                sha = ids.content_sha(r)
                current = n == line[h][-1] and r is recs[n][-1][0]
                kw = dict(family=ar.family, artifact_id=art, owner=b.rev_index[(rid[h], sha)], version_status=status[h] if current else "superseded", key=n)
                c = r["content"]
                if r["layer"] == "edges":
                    ends = (c["source_id"], c["target_id"])
                    moved = [x for x in ends if x in rid and (line[head_of[x]][-1] != x or status[head_of[x]] != "effective")]
                    rel = b.add_relation(src=rid.get(ends[0]), tgt=rid.get(ends[1]), src_native=ends[0], tgt_native=ends[1], type_raw=c["relation"], derivation="standalone_record", native_id=n,
                                         note="endpoint native ID has a later, superseding or excluded state: " + ", ".join(moved) if moved else None,
                                         evidence=[{"segment_id": e["segment_id"], "quote": e["quote"]} for e in r["evidence"]], **kw)
                    rel["explicitness"] = c["explicitness"]
                elif r["layer"] == "positions":
                    b.add_relation(src=rid[h], tgt=rid.get(c["claim_id"]), src_native=n, tgt_native=c["claim_id"], type_raw="position_states_claim", derivation="embedded", **kw)
                    if c.get("question_id"):
                        b.add_relation(src=rid[h], tgt=rid.get(c["question_id"]), src_native=n, tgt_native=c["question_id"], type_raw="position_addresses_question", derivation="embedded", **kw)


def side_tables(b, ar, alias, names):
    def rows(name, role):
        p = ar.prefix + "/" + name
        art = ar.artifact(p, role)
        return art, [json.loads(l) for l in ar.bytes(p).decode("utf-8").splitlines()]

    art, rs = rows("record_restrictions.jsonl", "restriction")
    for r in rs:
        rid = alias.get((r["job_id"], r.get("native_record_id")))
        b.add("restrictions", restriction_id=ids.derived_id("rst_", art, r["restriction_id"]), scope_type="record" if rid else r.get("subject_type") or "subject", tractate=names[r["job_id"]], scope_id=rid or r.get("subject_id"), source_ref=None,
              kind=r["kind"], binding_state=r["binding_state"], text=r.get("disposition"), blocks_admission=bool(r["blocks_core_admission"] or r["affected_admission_blocked"]), artifact_id=art, detail=r)
    art, rs = rows("exclusion_ledger.jsonl", "restriction")
    for r in rs:
        # Dependents of an excluded record carry no entry of their own.
        job, native = json.loads(r["corpus_key"])
        e = r.get("entry") or {"job_id": job, "record_id": native, "reason": "Depends on excluded record(s): " + ", ".join(r["dependency_ids"])}
        b.add("restrictions", restriction_id=ids.derived_id("rst_", art, r["corpus_key"]), scope_type="record", tractate=names[e["job_id"]], scope_id=alias.get((e["job_id"], e["record_id"])), source_ref=None, kind=r["kind"],
              binding_state="exact", text=e["reason"], blocks_admission=True, artifact_id=art, detail=e)
    art, rs = rows("cross_link_proposals.jsonl", "review")
    proposed = {alias.get(tuple(json.loads(r["record_key"]))): r["reconciliation"] for r in rs}
    owners = {rev: rid for (rid, _), rev in b.rev_index.items() if rid in proposed}
    for rel in b.t["relations"]:
        if rel["owner_revision_id"] in owners:
            rel["review_state"] = "cross_link_proposal_" + proposed[owners[rel["owner_revision_id"]]]
    ar.artifact(ar.prefix + "/RESTRICTION_OVERLAY.json", "restriction")
    ar.artifact(ar.prefix + "/history/supersession.jsonl", "correction")
    ar.artifact(ar.prefix + "/pending_context.jsonl", "review")
