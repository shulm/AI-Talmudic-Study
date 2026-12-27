"""Recovered wave proposals (PR 50) with their documented, order-sensitive replay."""
from __future__ import annotations

import copy
import json
import re
from collections import defaultdict

from .. import ids
from ..replay import UnitStore
from .fv2 import Ingestor

TRACTATE = {"Niddah": "Niddah", "Zevachim": "Zevachim", "Shabbat": "Shabbat", "Pesachim": "Pesachim", "Berakhot": "Berakhot", "Menachot": "Menachot"}
NAMESPACE = "wave"


def ingest(b, ar, supplements):
    ing = Ingestor(b, ar, NAMESPACE)
    P = ar.prefix + "/"
    ir = [p for p in ar.match(r"/IR\.json$") if "HISTORICAL" not in p and "/history/" not in p]
    aux = [p for p in ar.files if p.endswith(".json") and p not in ir and "/history/" not in p]
    ar.preload(ir + aux)
    groups = defaultdict(list)
    for p in ir:
        wave, worker = p[len(P):].split("/")[:2]
        groups[(wave, worker)].append(p)
    replay = {}
    late = []
    for (wave, worker), paths in sorted(groups.items()):
        tract = TRACTATE[wave.rsplit("_", 1)[1]]
        base = f"{P}{wave}/{worker}/"
        st = UnitStore(b, ar, NAMESPACE, tract)
        docs = {}
        for p in sorted(paths):
            doc = ar.json(p)
            batch = p[len(P):].rsplit("/", 1)[0]
            art = ar.artifact(p)
            if doc["source_sha256"] != b.source.pins[tract]["source_sha256"]:
                b.anomaly("producer_source_pin_mismatch", path=p, producer=doc["source_sha256"])
            docs[batch] = [u["id"] for u in doc["units"]]
            for u in doc["units"]:
                st.add(batch, u, art)
        key = f"{wave}/{worker}"
        if key in ORDER:
            ORDER[key](st, ar, base, supplements)
        # Saved partial versions are historical first states of the same units.
        for p in ar.match(r"/IR\.partial_v1\.json$"):
            if p.startswith(base):
                hart = ar.artifact(p, "historical_version")
                for u in ar.json(p)["units"]:
                    if u["id"] in st.states and ids.content_sha(u) != ids.content_sha(st.states[u["id"]][0][0]):
                        st.states[u["id"]].insert(0, (u, hart, None))
        for uid, states in st.states.items():
            ing.ingest(tract, st.batch[uid], uid, states)
        for batch, uids in docs.items():
            replay[batch] = [st.current(u) for u in uids]
        late.append((key, base, tract))
    check_replay(b, ar, P, replay)
    ing.link()
    embedded_continuations(b, ing)
    for key, base, tract in late:
        detached_links(b, ar, ing, base, tract, key)
    # The patch register points at the logical record and the revision each patch produced.
    for ev in b.t["patch_events"]:
        if ev["namespace"] == NAMESPACE:
            ev["record_id"] = ing.atom_index.get((ev["tractate"], ev["native_unit_id"], ev["native_record_id"]))
            ev["occurrence_id"] = ing.unit_index.get((ev["tractate"], ev["native_unit_id"]))
            ev["result_revision_ids"] = sorted({r[1] for r in ev.pop("results", [])})
    return ing


# -- per-worker replay orders -------------------------------------------------

def niddah_c3(st, ar, base, _):
    for p in ar.match(r"/revisions_v1/\d+\.patch\.json$"):
        if p.startswith(base):
            art = ar.artifact(p, "correction")
            d = ar.json(p)
            for c in d["changes"]:
                st.patch_atom(c["unit_id"], c["atom_id"], art=art, before=c["before"], after=c["after"], reason=d.get("reason"))


def niddah_c4(st, ar, base, _):
    for p in ar.match(r"/corrections/\d+\.patch\.json$"):
        if p.startswith(base):
            art = ar.artifact(p, "correction")
            for o in ar.json(p)["operations"]:
                st.replace_unit(o["unit_id"], o["replacement_unit"], art=art, before_sha=o["before_sha256"], after_sha=o["after_sha256"], reason=o.get("reason"))


def zevachim_c3(st, ar, base, _):
    p = base + "CORRECTIONS.v1.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["patches"]:
        st.replace_unit(o["unit_id"], o["after"], art=art, before=o["before"], before_sha=ids.content_sha(o["before"]), reason="; ".join(o["reason"]))
    p = base + "LINKS_ANCHORS.v1.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["additional_exact_anchors"]:
        st.add_evidence(o["unit_id"], o["atom_id"], o["quote"], o["source_id"], art=art)
    p = base + "ANNOTATIONS.v2.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["patches"]:
        st.patch_atom(o["unit_id"], o["atom_id"], art=art, before=o["before"], after=o["after"], reason=o.get("reason"))
    for name, reason in (("ANNOTATIONS.v1.json", "superseded by ANNOTATIONS.v2"), ("REBUTTALS.v1.json", "superseded by REBUTTALS.v2")):
        st.event(patch_artifact=ar.artifact(base + name, "superseded_correction"), unit_id=None, target_kind="file", status="superseded_patch_file", reason=reason)


def zevachim_c4(st, ar, base, _):
    p = base + "ATTRIBUTION_CORRECTIONS.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["patches"]:
        st.patch_atom(o["unit_id"], o["atom_id"], art=art, before=o["before"], after=o["after"], reason=o.get("reason"))


def pesachim_c4(st, ar, base, _):
    p = base + "AMENDMENTS.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["patches"]:
        st.patch_atom(o["unit_id"], o["atom_id"], art=art, before=o["before"], after=o["after"], reason=o.get("reason"))


def _passes(st, art, patches):
    for o in patches:
        uid = o["unit"]
        cur = st.current(uid)
        have = (cur.get("passes") or {}).get(o["layer"])
        kw = dict(patch_artifact=art, unit_id=uid, target_kind="unit_pass", expected_check="pass_object", before_sha=ids.content_sha(o["before"]),
                  observed_sha=ids.content_sha(have), after_sha=ids.content_sha(o["after"]), detail={"layer": o["layer"]})
        if have == o["before"]:
            ev = st.event(status="applied", **kw)
            st._push(uid, {**cur, "passes": {**cur["passes"], o["layer"]: o["after"]}}, art, ev)
        else:
            st.event(status="already_effective" if have == o["after"] else "unresolved_expected_before_mismatch", **kw)


def _append(st, art, o):
    """Append one atom and register it in the listed passes, as the producer replay does."""
    uid, atom = o["unit"], o["append_atom"]
    cur = st.current(uid)
    kw = dict(patch_artifact=art, unit_id=uid, atom_id=atom["id"], target_kind="record", reason=o.get("reason"), after_sha=ids.content_sha(atom), expected_check="target_absent", detail={"operation": "append"})
    if any(a["id"] == atom["id"] for a in cur["atoms"]):
        return st.event(status="unresolved_expected_before_mismatch", **kw)
    ev = st.event(status="applied", **kw)
    nu = copy.deepcopy(cur)
    nu["atoms"].append(copy.deepcopy(atom))
    for layer in o["pass_additions"]:
        ps = nu["passes"][layer]
        if atom["id"] not in ps["atoms"]:
            ps["atoms"].append(atom["id"])
        ps["result"] = "records_found"
    st._push(uid, nu, art, ev)


def _derive_edges(st, art, uids):
    """Pesachim C5 states that pass-index additions follow deterministically from the relations."""
    for uid in uids:
        cur = st.current(uid)
        ps = cur["passes"]["edges"]
        add = [a["id"] for a in cur["atoms"] if a.get("relations") and a["id"] not in ps["atoms"]]
        if add:
            new = {**ps, "atoms": ps["atoms"] + add, "result": "records_found"}
            ev = st.event(patch_artifact=art, unit_id=uid, target_kind="unit_pass", status="applied", reason="edge pass index derived from relations", before_sha=ids.content_sha(ps), observed_sha=ids.content_sha(ps),
                          after_sha=ids.content_sha(new), expected_check="derived_by_producer_rule", detail={"layer": "edges", "added": add})
            st._push(uid, {**cur, "passes": {**cur["passes"], "edges": new}}, art, ev)


def pesachim_c5(st, ar, base, supplements):
    p = base + "ERRATA.json"
    art, d = ar.artifact(p, "correction"), ar.json(base + "ERRATA.json")
    batches = {o["batch"] for o in d["patches"]}
    for o in d["patches"]:
        if "append_atom" in o:
            _append(st, art, o)
            continue
        st.patch_atom(o["unit"], o["atom"], art=art, before=o["before"], after=o["after"], reason=o.get("reason"))
    _derive_edges(st, art, [u for u in st.states if int(u.split("_")[1]) in batches])
    for batch, unit, atom, why in d["skipped"]:
        st.event(patch_artifact=art, unit_id=f"Pesachim_{batch:03d}_{unit:02d}", atom_id=atom, target_kind="record", status="skipped_by_producer", reason=why)
    p = base + "ERRATA_LINKS.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["patches"]:
        st.patch_atom(o["unit"], o["atom"], art=art, before=o["before"], after=o["after"], reason=o.get("reason"))
    ctx = supplements["pesachim_c5_errata_context"]
    for o in json.loads(ctx.data)["patches"] if ctx.data else ():
        st.patch_atom(o["unit"], o["atom"], art=ctx.id, before=o["before"], after=o["after"], reason=o.get("reason"), detail={"continuation": o.get("continuation")})
    p = base + "PASS_INDEX_ERRATA.json"
    _passes(st, ar.artifact(p, "correction"), ar.json(p)["patches"])


def menachot_c5(st, ar, base, _):
    p = base + "ERRATA.json"
    art = ar.artifact(p, "correction")
    for o in ar.json(p)["patches"]:
        st.patch_atom(o["unit"], o["atom"], art=art, before=o["before"], after=o["after"], partial=True, reason=o.get("reason"))
    p = base + "PASS_INDEX_ERRATA.json"
    _passes(st, ar.artifact(p, "correction"), ar.json(p)["patches"])


ORDER = {
    "QA_wave5_Niddah/C3": niddah_c3, "QA_wave5_Niddah/C4": niddah_c4, "QA_wave6_Zevachim/C3": zevachim_c3, "QA_wave6_Zevachim/C4": zevachim_c4,
    "QA_wave8_Pesachim/C4": pesachim_c4, "QA_wave8_Pesachim/C5": pesachim_c5, "QA_wave9_Menachot/C5": menachot_c5,
}


def check_replay(b, ar, P, replay):
    """Compare our replayed batches with the hashes the producers recorded after replay."""
    def h(units, batch, newline):
        src = b.source.pins[TRACTATE[batch.split("/")[0].rsplit("_", 1)[1]]]["source_sha256"]
        data = ids.canon_json({"source_sha256": src, "units": units}) + ("\n" if newline else "")
        return ids.sha256_bytes(data.encode())

    specs = [("QA_wave8_Pesachim/C5", "VALIDATION_REPLAY_FINAL.json", "reports", "replay_sha256", lambda r: r["batch"]),
             ("QA_wave9_Menachot/C5", "VALIDATION_FINAL.json", "reports", "replay_sha256", lambda r: r["batch"]),
             ("QA_wave5_Niddah/C4", "VALIDATION.json", "batches", "replayed_ir_sha256", lambda r: f"{r['batch']:03d}"),
             ("QA_wave8_Pesachim/C4", "VALIDATION.json", "batches", "effective_sha256", lambda r: f"Pesachim_{r['batch']:03d}")]
    for base, name, listing, field, batch_of in specs:
        art = ar.artifact(f"{P}{base}/{name}", "validation")
        ok = bad = 0
        misses = []
        for r in ar.json(f"{P}{base}/{name}")[listing]:
            batch = f"{base}/{batch_of(r)}"
            want = r.get(field)
            got = {h(replay[batch], batch, nl) for nl in (True, False)}
            raw = ids.sha256_bytes(ar.bytes(f"{P}{batch}/IR.json"))
            untouched = want in (r.get("input_sha256"), r.get("sha256"), r.get("original_sha256")) and want == raw
            if want in got or untouched:
                ok += 1
            else:
                bad += 1
                misses.append(batch)
        b.add("review_events", review_event_id=ids.derived_id("rvw_", art, "replay"), scope_type="replay_hash_validation", scope_id=base, artifact_id=art,
              reviewer="dataset_v1_builder", verdict="PASS" if not bad else "MISMATCH", detail={"batches_matched": ok, "batches_mismatched": bad, "mismatches": misses},
              blind=False, grants_admission=False)


def embedded_continuations(b, ing):
    """`continuations` written inside units by the L1 workers (outgoing side only, so pairs count once)."""
    for tract, uid, conts, art in ing.continuations:
        for n, c in enumerate(conts):
            target = c.get("target") or {}
            tu = target.get("unit_id")
            if c.get("direction") != "outgoing" and tu:
                continue
            ctx = [x["id"] for x in target.get("external_context_only", [])]
            b.add("occurrence_relations", occurrence_relation_id=ids.derived_id("orl_", art, uid, tu, n), src_occurrence_id=ing.unit_index[(tract, uid)],
                  tgt_occurrence_id=ing.unit_index.get((tract, tu)), src_segment_id=ctx[0] if ctx else None, tgt_segment_id=target.get("first_id"),
                  type=c.get("kind") or "continuation", basis="producer_recorded", review_state="unreviewed", artifact_id=art, note=c.get("note"))


def detached_links(b, ar, ing, base, tract, key):
    def rec(unit, atom):
        return ing.atom_index.get((tract, unit, atom))

    def rel(art, fu, fa, tu, ta, typ, note=None, review="unreviewed", k=""):
        b.add_relation(family=ar.family, src=rec(fu, fa), tgt=rec(tu, ta), src_native=f"{fu}/{fa}", tgt_native=f"{tu}/{ta}", type_raw=typ, derivation="detached_link_file",
                       artifact_id=art, note=note, review_state=review, key=k,
                       version_status="excluded" if review == "excluded_candidate" else "effective")

    def seg(x):
        """One link names a reference range instead of a segment ID; use its first segment."""
        if x is None or x in b.source.segments:
            return x
        return b.source.by_ref.get(re.split("[–-]", x)[0])

    def cont(art, fs, ts, typ, note=None, fu=None, tu=None):
        if seg(fs) != fs or seg(ts) != ts:
            note = f"{note or ''} [producer endpoints: {fs} -> {ts}]".strip()
            fs, ts = seg(fs), seg(ts)
        b.add("occurrence_relations", occurrence_relation_id=ids.derived_id("orl_", art, fs, ts, fu, tu, typ), src_occurrence_id=ing.unit_index.get((tract, fu)),
              tgt_occurrence_id=ing.unit_index.get((tract, tu)), src_segment_id=fs, tgt_segment_id=ts, type=typ, basis="producer_recorded", review_state="unreviewed",
              artifact_id=art, note=note)

    for name in ("CROSS_LINKS.json", "LINKS.json", "SEAMS.json", "RESPONSE_LINKS.v2.json", "REBUTTALS.v2.json", "CORRECTIONS.v1.json", "CONTINUATIONS.json",
                 "BOUNDARIES.json", "QUESTION_LINK_REVIEW.json", "QUESTIONS.json"):
        p = base + name
        if p not in ar.files:
            continue
        d = ar.json(p)
        art = ar.artifact(p, "correction")
        if name == "CROSS_LINKS.json":
            for x in d["links"]:
                rel(art, x["from"]["unit_id"], x["from"]["atom_id"], x["to"]["unit_id"], x["to"]["atom_id"], x["type"], x.get("reason"))
        elif name == "LINKS.json" and isinstance(d, dict):
            for x in d["cross_unit_links"]:
                rel(art, x["from_unit"], x["from_atom"], x["to_unit"], x["to_atom"], x["type"])
            for x in d["boundary_context"]:
                cont(art, b.source.by_ref.get(x["context_ref"]), b.source.by_ref.get(x["from_ref"]), "context_precedes", x.get("note"))
        elif name in ("LINKS.json", "SEAMS.json"):
            for x in d:
                if x.get("source") and x.get("target"):
                    rel(art, x["source"]["unit_id"], x["source"]["local_id"], x["target"]["unit_id"], x["target"]["local_id"], x["type"], x.get("note"))
        elif name == "RESPONSE_LINKS.v2.json":
            for x in d["links"]:
                rel(art, x["from_unit"], x["from_atom"], x["to_unit"], x["to_atom"], x["relation"])
            for x in d["excluded_candidates"]:
                rel(art, x["from_unit"], x["from_atom"], x["to_unit"], x["to_atom"], x["relation"], d.get("reason"), "excluded_candidate")
        elif name == "REBUTTALS.v2.json":
            for x in d["links"]:
                rel(art, x["from_unit"], x["from_atom"], x["to_unit"], x["to_atom"], x["relation"], x.get("note_he"))
            for x in d["residual"]:
                b.add("review_events", review_event_id=ids.derived_id("rvw_", art, x["unit_id"], x["atom_id"]), scope_type="record", scope_id=rec(x["unit_id"], x["atom_id"]), artifact_id=art,
                      reviewer="producer_self_review", verdict="RESIDUAL_OPEN", detail=x, blind=False, grants_admission=False)
        elif name == "CORRECTIONS.v1.json":
            for x in d.get("boundary_links", []):
                cont(art, x.get("from_source") or x.get("from_source_id"), x.get("to_source") or x.get("to_source_id"), x.get("type") or x.get("relation") or "continuation", x.get("reason_he"), x.get("from_unit"), x.get("to_unit"))
        elif name == "CONTINUATIONS.json":
            for x in d if isinstance(d, list) else d["boundaries"]:
                if "from_atom" in x:
                    rel(art, x["from_unit"], x["from_atom"], x["to_unit"], x["to_atom"], x["type"])
                elif "from_unit" in x:
                    cont(art, x["from_source"], x["to_source"], x["type"], x.get("note"), x["from_unit"], x["to_unit"])
                else:
                    cont(art, x["from_id"], x["to_id"], "continuation", x.get("note_he"))
        elif name == "BOUNDARIES.json":
            for x in d if isinstance(d, list) else d.get("internal_batch_boundaries", []):
                if "left" in x:
                    cont(art, x["left"]["id"], x["right"]["id"], x["kind"], x.get("note_he"))
                else:
                    cont(art, x["context_id"], x["scope_id"], x["relation"], x.get("note"))
        elif name == "QUESTION_LINK_REVIEW.json":
            for x in d["questions"]:
                b.add("review_events", review_event_id=ids.derived_id("rvw_", art, x["unit_id"], x["atom_id"]), scope_type="record", scope_id=rec(x["unit_id"], x["atom_id"]), artifact_id=art,
                      reviewer="producer_self_review", verdict="LINKAGE_PENDING", detail={"note": x.get("note")}, blind=False, grants_admission=False)
