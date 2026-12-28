#!/usr/bin/env python
"""Research queries over a built release (bavli_v1.sqlite). Every result carries refs, IDs and review status.

    python query.py --db RELEASE/bavli_v1.sqlite recommend "Chullin 48a:14"
    python query.py --db ... scholar רב --view positions --transmission present
    python query.py --db ... pair אביי רבא --view disputes
    python query.py --db ... argument "Berakhot 2a:1"
    python query.py --db ... search "ארי דבי עילאי" --in source
    python query.py --db ... decisions --scholar רבא --limit 5
    python query.py --db ... coverage Chullin
"""
import argparse
import json
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
from bavli_dataset import persons          # noqa: E402
from bavli_dataset.export import fts_text  # noqa: E402


class DB:
    def __init__(self, path):
        self.c = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)
        self.c.row_factory = sqlite3.Row

    def rows(self, sql, *a):
        return [dict(r) for r in self.c.execute(sql, a)]

    def one(self, sql, *a):
        r = self.c.execute(sql, a).fetchone()
        return dict(r) if r else None

    # -- lookups ----------------------------------------------------------
    def release(self):
        return self.one("SELECT value v FROM release_info WHERE key='release_id'")["v"]

    def occurrences(self, target, all_=False):
        """Accept an occurrence ID, a producer unit ID or a source reference."""
        hit = self.rows("SELECT * FROM occurrences WHERE occurrence_id=?", target)
        if not hit:
            hit = self.rows("SELECT * FROM occurrences WHERE native_unit_id=? ORDER BY occurrence_id", target)
            if len(hit) > 1:
                return dict(error="ambiguous_native_unit_id", target=target,
                            candidates=[{k: o[k] for k in ("occurrence_id", "namespace", "tractate", "producer_batch") if k in o} for o in hit])
        if not hit:
            hit = self.rows("""SELECT o.* FROM source_segments s JOIN occurrence_spans p ON p.segment_id=s.segment_id AND p.span_role='core' JOIN occurrences o USING(occurrence_id)
                               WHERE s.ref=? ORDER BY o.analysis_role='primary' DESC, o.core_segments, o.occurrence_id""", target)
        return hit if all_ else hit[:1]

    def person(self, name):
        res = persons.classify(name)
        row = self.one("SELECT * FROM persons WHERE person_id=?", res.person_id) if res.person_id else None
        if row is None:
            sys.exit(json.dumps(dict(error="name not resolved to exactly one registry entry", surface=name, state=res.state, candidates=list(res.candidates or ())), ensure_ascii=False))
        return row

    def evidence(self, revision):
        return self.rows("SELECT s.ref, e.quote, e.match_state FROM record_evidence e JOIN source_segments s USING(segment_id) WHERE e.revision_id=? ORDER BY e.ordinal", revision)

    def people(self, revision):
        return self.rows("SELECT role, surface, identity_state, person_id FROM attributions WHERE revision_id=? ORDER BY ordinal", revision)

    def restrictions(self, *ids_):
        q = ",".join("?" * len(ids_))
        return [r["kind"] for r in self.rows(f"SELECT DISTINCT kind FROM restrictions WHERE scope_id IN ({q}) ORDER BY kind", *ids_)]

    def records_of(self, occ):
        return self.rows("""SELECT r.* FROM record_places p JOIN records r ON r.record_id=p.record_id AND r.version_status='effective' LEFT JOIN source_segments s ON s.segment_id=r.first_segment_id
                            WHERE p.occurrence_id=? ORDER BY s.ordinal, r.native_id""", occ)


def brief(o):
    return dict(occurrence_id=o["occurrence_id"], ref=f"{o['first_ref']} - {o['last_ref']}", title=o["title"], family=o["family"], layer=o["layer"], boundary=[o["boundary_left"], o["boundary_right"]])


# A. sugya recommender ----------------------------------------------------
def rare_terms(db, table, text, n=16):
    """Highest tf-idf terms that occur elsewhere but in under half a percent of the rows."""
    total = db.one(f"SELECT max(rowid) n FROM {table}")["n"]
    tf = Counter(w for w in re.findall(r"[א-ת]{3,}|[a-z]{4,}", fts_text(text).lower()))
    df = {w: (db.one(f"SELECT doc FROM {table}_terms WHERE term=?", w) or {"doc": 0})["doc"] for w in tf}
    keep = [w for w in tf if 2 <= df[w] <= total * .005]
    idf = {w: math.log(total / df[w]) for w in keep}
    return {w: idf[w] for w in sorted(keep, key=lambda w: (-(1 + math.log(tf[w])) * idf[w], w))[:n]}


def lexical(db, oid, score, why):
    """Lexical baseline over (1) the pinned source text and (2) producer questions, claims and titles."""
    o = db.one("SELECT title, summary FROM occurrences WHERE occurrence_id=?", oid)
    src = " ".join(r["t"] or "" for r in db.rows("SELECT s.text t FROM occurrence_spans p JOIN source_segments s USING(segment_id) WHERE p.occurrence_id=? AND p.span_role='core'", oid))
    ann = " ".join([o["title"] or "", o["summary"] or ""] + [r["text"] or "" for r in db.records_of(oid) if r["kind"] in ("question", "objection", "claim", "position")])
    for table, text, label, sql in (
            ("fts_source", src, "shared rare source terms", "SELECT p.occurrence_id x, f.ref, f.body FROM fts_source f JOIN occurrence_spans p ON p.segment_id=f.segment_id AND p.span_role='core' WHERE fts_source MATCH ? ORDER BY f.rank LIMIT 600"),
            ("fts_records", ann, "shared concepts in recorded questions and claims", "SELECT p.occurrence_id x, r.first_ref ref, f.body FROM fts_records f JOIN record_places p ON p.record_id=f.record_id JOIN records r ON r.revision_id=f.revision_id WHERE fts_records MATCH ? ORDER BY f.rank LIMIT 600")):
        terms = rare_terms(db, table, text)
        if len(terms) < 2:
            continue
        hits = defaultdict(lambda: (set(), []))
        for r in db.rows(sql, " OR ".join(f'"{w}"' for w in terms)):
            got = terms.keys() & set(r["body"].lower().split())
            hits[r["x"]][0].update(got)
            if len(hits[r["x"]][1]) < 3 and r["ref"] not in hits[r["x"]][1]:
                hits[r["x"]][1].append(r["ref"])
        top = sum(sorted(terms.values(), reverse=True)[:6])
        for x, (ws, refs) in hits.items():
            if len(ws) >= 2:
                s = 3 * sum(terms[w] for w in ws) / top
                score[x] += s
                why[x].append(dict(reason=label, terms=sorted(ws), at=refs, score=round(s, 2), review_state="unreviewed_candidate"))


def recommend(db, target, k=10):
    got = db.occurrences(target)
    if isinstance(got, dict):
        return got
    alternatives = [brief(x) for x in db.occurrences(target, True)[1:]]
    if not got:
        return dict(error="no occurrence at this reference", target=target, coverage=db.one("SELECT state FROM coverage WHERE ref=?", target))
    o = got[0]
    oid = o["occurrence_id"]
    score, why = defaultdict(float), defaultdict(list)
    same = {r["x"] for r in db.rows("SELECT CASE WHEN src_occurrence_id=?1 THEN tgt_occurrence_id ELSE src_occurrence_id END x FROM parallel_edges WHERE edge_type='same_source_overlap' AND (src_occurrence_id=?1 OR tgt_occurrence_id=?1)", oid)}
    for e in db.rows("SELECT * FROM parallel_edges WHERE edge_type LIKE 'text_reuse%' AND (src_occurrence_id=?1 OR tgt_occurrence_id=?1)", oid):
        x = e["tgt_occurrence_id"] if e["src_occurrence_id"] == oid else e["src_occurrence_id"]
        flip = e["src_occurrence_id"] != oid
        ev = [[db.one("SELECT ref FROM source_segments WHERE segment_id=?", s)["ref"] for s in (p[::-1] if flip else p)] for p in json.loads(e["evidence_segments"])[:3]]
        score[x] += 1 + math.log1p(e["shared_rare_shingles"])
        why[x].append(dict(reason="shared source wording", strength=e["edge_type"], shared_rare_shingles=e["shared_rare_shingles"], here_and_there=ev, sample=json.loads(e["sample_anchors"])[:2], review_state=e["review_state"]))
    lexical(db, oid, score, why)
    for e in db.rows("SELECT * FROM thematic_edges WHERE src_occurrence_id=?1 OR tgt_occurrence_id=?1", oid):
        x = e["tgt_occurrence_id"] if e["src_occurrence_id"] == oid else e["src_occurrence_id"]
        score[x] += 2 * e["cosine"]
        why[x].append(dict(reason="similar questions and claims", cosine=round(e["cosine"], 3), review_state=e["review_state"]))
    for r in db.rows("""SELECT DISTINCT q.occurrence_id x, r.type, r.derivation FROM effective_relations r JOIN record_places p ON p.record_id=r.src_record_id JOIN record_places q ON q.record_id=r.tgt_record_id
                        WHERE p.occurrence_id=?1 AND q.occurrence_id<>?1 UNION SELECT DISTINCT p.occurrence_id, r.type, r.derivation FROM effective_relations r JOIN record_places p ON p.record_id=r.src_record_id
                        JOIN record_places q ON q.record_id=r.tgt_record_id WHERE q.occurrence_id=?1 AND p.occurrence_id<>?1""", oid):
        score[r["x"]] += 1.5
        why[r["x"]].append(dict(reason="recorded argument link", type=r["type"], review_state="unreviewed"))
    for r in db.rows("SELECT * FROM occurrence_relations WHERE src_occurrence_id=?1 OR tgt_occurrence_id=?1", oid):
        x = r["tgt_occurrence_id"] if r["src_occurrence_id"] == oid else r["src_occurrence_id"]
        if x:
            score[x] += 1
            why[x].append(dict(reason="recorded continuation or boundary link", type=r["type"], review_state=r["review_state"]))
    out = []
    for x in sorted((x for x in score if x != oid and x not in same), key=lambda x: (-score[x], x)):
        c = db.one("SELECT * FROM occurrences WHERE occurrence_id=?", x)
        if c["analysis_role"] == "overlapping_alternate":
            continue
        out.append(dict(score=round(score[x], 3), **brief(c), reasons=why[x], restrictions=db.restrictions(x, c["tractate"]), status="candidate_not_reviewed_parallel"))
        if len(out) == k:
            break
    return dict(release=db.release(), query=brief(o), other_units_at_this_ref=len(alternatives), alternatives=alternatives, results=out)


# B. scholars ---------------------------------------------------------------
def role_policy(strict):
    roles = ["holder"] if strict else ["holder", "holder_or_speaker", "speaker"]
    return "(" + ",".join("'" + role + "'" for role in roles) + ")", dict(
        mode="strict_holder" if strict else "inclusive", accepted_roles=roles)


def count(db, rows):
    rec = {r["record_id"] for r in rows}
    places = defaultdict(set)
    rl = sorted(rec)
    for i in range(0, len(rl), 800):
        part = rl[i:i + 800]
        for p in db.rows(f"SELECT record_id, occurrence_id FROM record_places WHERE record_id IN ({','.join('?' * len(part))})", *part):
            places[p["record_id"]].add(p["occurrence_id"])
    occ = sorted({o for v in places.values() for o in v})
    groups = set()
    for i in range(0, len(occ), 800):
        part = occ[i:i + 800]
        groups |= {g["group_id"] for g in db.rows(f"SELECT group_id FROM group_memberships WHERE group_type='leakage' AND occurrence_id IN ({','.join('?' * len(part))})", *part)}
    return dict(records=len(rec), occurrences=len(occ), leakage_groups=len(groups))


def show(db, r):
    t = db.one("SELECT state, basis, raw_chain FROM transmissions WHERE revision_id=?", r["revision_id"])
    if t:
        t["raw_chain"] = json.loads(t["raw_chain"] or "[]")
    return dict(record_id=r["record_id"], ref=r["first_ref"], kind=r["kind"], text=r["text"], roles=db.people(r["revision_id"]), transmission=t, conditions=[c["text"] for c in db.rows("SELECT text FROM conditions WHERE revision_id=? ORDER BY ordinal", r["revision_id"])],
                conditions_state=r["conditions_state"], argument_status=r["argument_status"], origin=r["origin"], review_state=r["review_state"], evidence=db.evidence(r["revision_id"]))


def scholar(db, name, view, transmission, limit, tractate, strict_holder=False):
    roles, policy = role_policy(strict_holder)
    p = db.person(name)
    if view == "summary":
        metric = "leakage_groups" if any(x["name"] == "leakage_groups" for x in db.rows("PRAGMA table_info(scholar_counts)")) else "unique_problems"
        clause = " AND role='holder'" if strict_holder else ""
        counts = db.rows(f"""SELECT role, record_kind, transmission_state, records, occurrences,
                            {metric} AS leakage_groups FROM scholar_counts WHERE person_id=? {clause}
                            ORDER BY records DESC""", p["person_id"])
        # Aggregated network edges have no holder-only provenance.
        network = [] if strict_holder else db.rows(f"""SELECT e.edge_type, a.canonical_name src,
                    b.canonical_name tgt, e.records, e.occurrences, e.{metric} AS leakage_groups
                    FROM scholar_edges e JOIN persons a ON a.person_id=e.src_person_id
                    JOIN persons b ON b.person_id=e.tgt_person_id WHERE e.src_person_id=?1 OR e.tgt_person_id=?1
                    ORDER BY (e.edge_type='co_discussed'), e.occurrences DESC LIMIT ?2""", p["person_id"], limit)
        if not strict_holder:
            policy = dict(mode="all_recorded_roles", accepted_roles=sorted({r["role"] for r in counts}))
        return dict(release=db.release(), person=p, counts=counts, network=network,
                    network_omitted=strict_holder, role_policy=policy)
    sql = f"""SELECT DISTINCT r.* FROM attributions a JOIN records r USING(revision_id) LEFT JOIN transmissions x USING(revision_id) WHERE a.person_id=? AND r.version_status='effective'
              AND r.kind IN ('position','claim') AND r.commentary_derived=0 AND a.role IN {roles}"""
    args = [p["person_id"]]
    if transmission:
        sql += " AND coalesce(x.state,'unknown')=?"
        args.append(transmission)
    if tractate:
        sql += " AND r.tractate=?"
        args.append(tractate)
    if view == "transmitted":
        if strict_holder:
            return dict(error="chain_membership_is_not_holder_attribution")
        policy = dict(mode="transmission_chain", accepted_roles=["chain_member"])
        sql = """SELECT DISTINCT r.* FROM transmissions x JOIN records r USING(revision_id), json_each(x.members) m WHERE r.version_status='effective' AND x.state='present' AND json_extract(m.value,'$.person_id')=?"""
        args = [p["person_id"]]
        if tractate:
            sql += " AND r.tractate=?"
            args.append(tractate)
    rows = db.rows(sql + " ORDER BY r.tractate, r.first_ref, r.record_id", *args)
    split = Counter(x["s"] for r in rows if (x := db.one("SELECT state s FROM transmissions WHERE revision_id=?", r["revision_id"])))
    return dict(release=db.release(), person=p, role_policy=policy, view=view, counts=count(db, rows), transmission=dict(split), note="'unknown' means no transmission was recorded or it is unclear; it does not mean direct.", results=[show(db, r) for r in rows[:limit]])


def pair(db, a, b, view, limit, strict_holder=False):
    roles, policy = role_policy(strict_holder)
    p, q = db.person(a), db.person(b)
    ids_ = (p["person_id"], q["person_id"])
    if view == "discussions":
        rows = db.rows(f"""SELECT o.* FROM occurrences o WHERE o.occurrence_id IN (SELECT w.occurrence_id FROM attributions a JOIN records r USING(revision_id) JOIN record_places w ON w.record_id=r.record_id WHERE a.person_id=? AND a.role IN {roles} AND r.version_status='effective' AND r.commentary_derived=0
                           INTERSECT SELECT w.occurrence_id FROM attributions a JOIN records r USING(revision_id) JOIN record_places w ON w.record_id=r.record_id WHERE a.person_id=? AND a.role IN {roles} AND r.version_status='effective' AND r.commentary_derived=0) ORDER BY o.tractate, o.occurrence_id""", *ids_)
        g = {db.one("SELECT group_id g FROM group_memberships WHERE group_type='leakage' AND occurrence_id=?", o["occurrence_id"])["g"] for o in rows}
        return dict(release=db.release(), role_policy=policy, pair=[p["canonical_name"], q["canonical_name"]], counts=dict(occurrences=len(rows), leakage_groups=len(g)), note="Both are recorded as stating something here. That alone is not a dispute.", results=[brief(o) for o in rows[:limit]])
    types = "('disagrees')" if view == "disputes" else "('disagrees','challenges','rejects')"
    rows = db.rows(f"""SELECT DISTINCT r.relation_id, r.type, r.type_raw, s.record_id sr, s.revision_id sv, t.record_id tr, t.revision_id tv FROM effective_relations r JOIN effective_records s ON s.record_id=r.src_record_id JOIN effective_records t ON t.record_id=r.tgt_record_id
                       JOIN attributions a ON a.revision_id=s.revision_id AND a.role IN {roles} JOIN attributions b ON b.revision_id=t.revision_id AND b.role IN {roles}
                       WHERE r.type IN {types} AND s.commentary_derived=0 AND t.commentary_derived=0 AND ((a.person_id=?1 AND b.person_id=?2) OR (a.person_id=?2 AND b.person_id=?1)) ORDER BY s.tractate, s.first_ref, r.relation_id""", *ids_)
    out = []
    diff = 0
    for r in rows:
        s, t = (show(db, db.one("SELECT * FROM records WHERE revision_id=?", v)) for v in (r["sv"], r["tv"]))
        quals = bool(s["conditions"] or t["conditions"]) and s["conditions"] != t["conditions"]
        diff += quals
        out.append(dict(relation=r["type"], relation_raw=r["type_raw"], source=s, target=t, different_recorded_qualifications=quals))
    return dict(release=db.release(), role_policy=policy, pair=[p["canonical_name"], q["canonical_name"]], view=view, basis="explicit recorded relation between records each stated by one of the two", counts=dict(relations=len(rows), **count(db, [{"record_id": r["sr"]} for r in rows]), with_different_recorded_qualifications=diff), results=out[:limit])


# C. argument structure -----------------------------------------------------
def argument(db, target):
    got = db.occurrences(target)
    if isinstance(got, dict):
        return got
    alternatives = [brief(x) for x in db.occurrences(target, True)[1:]]
    if not got:
        return dict(error="no occurrence at this reference", target=target)
    o = got[0]
    recs = db.records_of(o["occurrence_id"])
    ids_ = {r["record_id"]: r for r in recs}
    label = {rid: f"{r['kind']}:{r['native_id']}" for rid, r in ids_.items()}
    rels = []
    for rid in ids_:
        rels += db.rows("SELECT * FROM effective_relations WHERE src_record_id=?1 OR (tgt_record_id=?1 AND src_record_id NOT IN (SELECT record_id FROM record_places WHERE occurrence_id=?2))", rid, o["occurrence_id"])
    rels = list({r["relation_id"]: r for r in rels}.values())
    ans = {r["tgt_record_id"] for r in rels if r["type"] in ("answers", "resolves", "addresses_question", "linked_response")} | {r["src_record_id"] for r in rels if r["type"] == "has_response"}
    show_ = lambda r: dict(id=r["record_id"], label=label[r["record_id"]], ref=r["first_ref"], text=r["text"], status=r["argument_status"], who=[f"{a['role']}: {a['surface']}" for a in db.people(r["revision_id"])])
    by = lambda f: [show_(r) for r in recs if f(r)]
    p = db.one("SELECT state FROM unit_passes WHERE occurrence_id=? AND layer='edges'", o["occurrence_id"])
    kinds = Counter(r["derivation"] for r in rels)
    return dict(release=db.release(), occurrence=brief(o), alternatives=alternatives, summary=o["summary"], restrictions=db.restrictions(o["occurrence_id"], o["tractate"]), questions=[{**show_(r), "linked_response_recorded": r["record_id"] in ans} for r in recs if r["kind"] in ("question", "objection")], positions_and_claims=by(lambda r: r["kind"] in ("position", "claim")),
                rejected=by(lambda r: r["argument_status"] == "rejected"), unresolved=by(lambda r: r["argument_status"] in ("open", "open_teiku", "uncertain")),
                other=by(lambda r: r["kind"] not in ("question", "objection", "position", "claim", "relation", "utterance", "attribution", "structure", "boundary")),
                relations=[dict(relation_id=r["relation_id"], artifact_id=r["artifact_id"], type=r["type"], raw=r["type_raw"], src=label.get(r["src_record_id"], r["src_native"]), tgt=label.get(r["tgt_record_id"], r["tgt_native"]), derivation=r["derivation"], endpoint_state=r["endpoint_state"]) for r in rels],
                relation_accounting=dict(edge_pass=p["state"] if p else "not_recorded", by_derivation=dict(kinds), note="An empty edge pass is not a finding of no relations when embedded or detached links exist." if rels and p and "none" in (p["state"] or "") else None), review_state="unreviewed")


def search(db, text, where, tractate, kind, limit):
    q = " ".join(f'"{w}"' for w in fts_text(text).split())
    if where == "source":
        sql, args = "SELECT ref, segment_id, snippet(fts_source,3,'[',']','…',18) snip FROM fts_source WHERE fts_source MATCH ?", [q]
    elif where == "sugyot":
        sql, args = "SELECT o.occurrence_id, o.first_ref ref, o.title, o.family, o.layer FROM fts_occurrences JOIN occurrences o USING(occurrence_id) WHERE fts_occurrences MATCH ?", [q]
    else:
        sql, args = "SELECT r.record_id, r.first_ref ref, r.kind, r.text, r.origin, r.review_state FROM fts_records f JOIN records r USING(revision_id) WHERE fts_records MATCH ?", [q]
        if kind:
            sql += " AND r.kind=?"
            args.append(kind)
    if tractate:
        sql += {"source": " AND tractate=?", "sugyot": " AND o.tractate=?"}.get(where, " AND r.tractate=?")
        args.append(tractate)
    return dict(release=db.release(), query=text, results=db.rows(sql + " ORDER BY rank LIMIT ?", *args, limit))


def decisions(db, name, limit):
    p = db.person(name) if name else None
    rows = db.rows("SELECT * FROM decision_candidates" + (" WHERE json_extract(evaluator,'$.target_person_id')=?" if p else "") + " ORDER BY example_id", *([p["person_id"]] if p else []))
    js = ("occurrence_ids", "problem_basis", "learner_input", "evaluator", "other_response_types", "exclusion_reasons")
    return dict(release=db.release(), candidates=len(rows), eligible=sum(r["eligible"] for r in rows), exclusion_reasons=dict(Counter(w for r in rows for w in json.loads(r["exclusion_reasons"])).most_common()),
                results=[{k: json.loads(v) if k in js else v for k, v in r.items()} for r in rows[:limit]])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", required=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("recommend"); s.add_argument("target"); s.add_argument("--limit", type=int, default=10)
    s = sub.add_parser("scholar"); s.add_argument("--strict-holder", action="store_true"); s.add_argument("name"); s.add_argument("--view", choices=["summary", "positions", "transmitted"], default="summary"); s.add_argument("--transmission", choices=["present", "absent", "unknown"]); s.add_argument("--tractate"); s.add_argument("--limit", type=int, default=20)
    s = sub.add_parser("pair"); s.add_argument("--strict-holder", action="store_true"); s.add_argument("a"); s.add_argument("b"); s.add_argument("--view", choices=["discussions", "disputes", "opposition"], default="discussions"); s.add_argument("--limit", type=int, default=20)
    s = sub.add_parser("argument"); s.add_argument("target")
    s = sub.add_parser("search"); s.add_argument("text"); s.add_argument("--in", dest="where", choices=["source", "sugyot", "records"], default="source"); s.add_argument("--tractate"); s.add_argument("--kind"); s.add_argument("--limit", type=int, default=20)
    s = sub.add_parser("decisions"); s.add_argument("--scholar"); s.add_argument("--limit", type=int, default=5)
    s = sub.add_parser("coverage"); s.add_argument("tractate", nargs="?")
    a = ap.parse_args()
    db = DB(a.db)
    out = {"recommend": lambda: recommend(db, a.target, a.limit), "scholar": lambda: scholar(db, a.name, a.view, a.transmission, a.limit, a.tractate, a.strict_holder), "pair": lambda: pair(db, a.a, a.b, a.view, a.limit, a.strict_holder), "argument": lambda: argument(db, a.target),
           "search": lambda: search(db, a.text, a.where, a.tractate, a.kind, a.limit), "decisions": lambda: decisions(db, a.scholar, a.limit),
           "coverage": lambda: db.rows("SELECT * FROM coverage_ledger" + (" WHERE tractate=?" if a.tractate else ""), *([a.tractate] if a.tractate else []))}[a.cmd]()
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
