"""Gemini JSONL V1 (G1, G3, G4, G5) with v1 history and senior overlays (PR 46-48)."""
from __future__ import annotations

import copy
import json
import re

from .. import ids

CATS = ("questions", "claims", "positions", "relations", "uncertainties")
ANON_REPORTERS = {"סתמא דגמרא", "סתמא", "סתם"}


def parse(blob: bytes) -> list[dict]:
    return [json.loads(l) for l in blob.decode("utf-8").splitlines() if l.strip() and not l.startswith("```")]


def unit_key(u: dict) -> str:
    """Never a line number. Without `unit_id` the key is the ordered source range."""
    if u.get("unit_id"):
        return str(u["unit_id"])
    return "core:" + ids.content_sha(u["core_ids"])[:16]


def normalizer_for(cat):
    def norm(a):
        roles = []
        if cat in ("questions", "claims", "positions"):
            holder_role = "questioner" if cat == "questions" else "holder"
            if a.get("holder"):
                roles.append(dict(role=holder_role, surface=a["holder"], basis="producer_field:holder"))
            if a.get("reporting_speaker"):
                roles.append(dict(role="reporting_speaker", surface=a["reporting_speaker"], basis="producer_field:reporting_speaker"))
            if a.get("transmitter"):
                roles.append(dict(role="transmitter", surface=a["transmitter"]))
        text = a.get("text") or a.get("description")
        if cat == "relations":
            text = None
        return dict(kind_raw=cat, text=text, status_raw=a.get("status") if cat != "uncertainties" else a.get("kind"), origin_raw=a.get("origin"), conditions=a.get("conditions"),
                    conditions_field="conditions" in a, roles=roles, commentary_ref=a.get("commentary_ref"), transmitter_field_null="transmitter" in a and a["transmitter"] is None,
                    evidence=[{"segment_id": e.get("source_id"), "quote": e.get("quote")} for e in a.get("evidence") or []])
    return norm


def ingest(b, ar, namespace, overlays=()):
    current = [p for p in ar.match(r"/([a-z_]+)/\1_provisional\.jsonl$")]
    old = {p.replace("_provisional_v1.jsonl", "_provisional.jsonl"): p for p in ar.match(r"/([a-z_]+)/\1_provisional_v1\.jsonl$")}
    ar.preload(current + list(old.values()))
    names = {ids.slug(t): t for t in b.source.pins}
    index = {}
    for path in current:
        slug = path.rsplit("/", 2)[1]
        tract = names[slug]
        art = ar.artifact(path)
        rows = parse(ar.bytes(path))
        states = {}
        order = []
        for row, u in enumerate(rows):
            k = unit_key(u)
            if k in states:
                k += "|" + ids.content_sha(u.get("title_he"))[:8]
                b.anomaly("jsonl_unit_key_disambiguated_by_title", path=path, key=k)
            states[k] = [(u, art, None)]
            order.append(k)
        if path in old:
            hart = ar.artifact(old[path], "historical_version")
            unmatched = []
            for u in parse(ar.bytes(old[path])):
                k = unit_key(u)
                if k in states:
                    if ids.content_sha(u) != ids.content_sha(states[k][0][0]) and len(states[k]) == 1:
                        states[k].insert(0, (u, hart, None))
                else:
                    unmatched.append((k, u))
            for k, u in unmatched:
                b.add("lineage", lineage_id=ids.derived_id("lin_", hart, k), object_type="occurrence", namespace=namespace, tractate=tract, native_id=k,
                      type="historical_unit_without_current_identity", predecessor=k, successors=sorted(o for o in order if set(states[o][-1][0]["core_ids"]) & set(u["core_ids"])),
                      artifact_id=hart, note="Boundary or identifier changed between v1 and the current file; overlap is by source segment, not asserted identity.")
        for ov in overlays:
            if ov["tractate"] == tract:
                apply_overlay(b, ar, ov, namespace, tract, states, order, rows)
        for k in order:
            ingest_unit(b, ar, namespace, tract, slug, k, states[k], index)
    link(b, ar, index)
    for ev in b.t["patch_events"]:
        if ev["namespace"] == namespace:
            ev["record_id"] = index.get((ev["tractate"], ev["native_unit_id"], ev["native_record_id"]), (None,))[0]
            ev["occurrence_id"] = ids.occurrence_id(namespace, ev["tractate"], ids.slug(ev["tractate"]), ev["native_unit_id"])
            ev["result_revision_ids"] = sorted({r[1] for r in ev.pop("results", [])})
    return index


def apply_overlay(b, ar, ov, namespace, tract, states, order, rows):
    """Senior cross-review: exact expected-before replacement of single records."""
    d, art = ov["doc"], ov["artifact_id"]
    ops = d.get("operations") or d.get("changes")
    for n, op in enumerate(ops):
        row = op.get("row", d.get("unit_index"))
        k = d.get("unit_id") if d.get("unit_id") else unit_key(rows[row])
        cat, before, after = op["category"], op.get("before"), op["after"]
        unit = states[k][-1][0]
        native = (before or after)["id"]
        pos = next((i for i, a in enumerate(unit[cat]) if a["id"] == native), None)
        have = unit[cat][pos] if pos is not None else None
        ok = have == before
        ev = b.add("patch_events", patch_event_id=ids.derived_id("pat_", art, n), namespace=namespace, family=ar.family, tractate=tract, sequence=n + 1, patch_artifact_id=art,
                   target_kind="record", native_unit_id=k, native_record_id=native, expected_before_sha256=ids.content_sha(before), observed_before_sha256=ids.content_sha(have),
                   after_sha256=ids.content_sha(after), status="applied" if ok else ("already_effective" if have == after else "unresolved_expected_before_mismatch"),
                   reason=op.get("reason") or d.get("reason"), expected_check="full_record", detail={"overlay": ov["id"], "operation": "append" if before is None else "replace"})
        if ok:
            nu = copy.deepcopy(unit)
            if pos is None:
                nu[cat].append(after)
            else:
                nu[cat][pos] = after
            states[k].append((nu, art, ev))
            rid = ids.record_id(ids.occurrence_id(namespace, tract, ids.slug(tract), k), native)
            b.add("review_events", review_event_id=ids.derived_id("rvw_", art, n), scope_type="record", scope_id=rid, artifact_id=art, reviewer="senior_cross_review",
                  verdict="AMENDED", detail={"reason": op.get("reason") or d.get("reason")}, blind=False, grants_admission=False)


def ingest_unit(b, ar, ns, tract, batch, key, states, index):
    final, art, _ = states[-1]
    prev, nxt = final.get("continues_from_previous") or {}, final.get("continues_into_next") or {}

    def side(d):
        return {True: "open", False: "closed"}.get(d.get("open"), "unknown")

    ctx = list(final.get("context_ids") or [])
    core = set(final["core_ids"])
    for c in CATS:
        for a in final.get(c) or []:
            ctx += [e["source_id"] for e in a.get("evidence") or [] if e.get("source_id") not in core]
    note = " | ".join(x for x in (prev.get("note"), nxt.get("note")) if x)
    occ = b.add_occurrence(namespace=ns, family=ar.family, tractate=tract, batch=batch, unit_key=key, native_unit_id=final.get("unit_id"), title=final.get("title_he"),
                           summary=final.get("summary_he"), core_ids=final["core_ids"], context_ids=ctx, artifact_id=states[0][1], boundary_left=side(prev), boundary_right=side(nxt),
                           boundary_note=note or None)
    oid = occ["occurrence_id"]
    for n, (u, a, ev) in enumerate(states):
        b.add("occurrence_revisions", occurrence_id=oid, revision_index=n, artifact_id=a, content_sha256=ids.content_sha(u), patch_event_id=ev["patch_event_id"] if ev else None,
              version_status="effective" if n == len(states) - 1 else "superseded", title=u.get("title_he"), summary=u.get("summary_he"), atoms=sum(len(u.get(c) or []) for c in CATS))
    maps = []
    for u, a, ev in states:
        m = {}
        for c in CATS:
            for x in u.get(c) or []:
                k = x["id"]
                if k in m:
                    b.anomaly("duplicate_local_id", occurrence_id=oid, native_id=k, artifact_id=a)
                    k = f"{k}#{c}#{ids.content_sha(x)[:12]}"
                m[k] = (c, x)
        maps.append((m, a, ev))
    for k in dict.fromkeys(k for m, _, _ in maps for k in m):
        cats = {m[k][0] for m, _, _ in maps if k in m}
        cat = next(m[k][0] for m, _, _ in reversed(maps) if k in m)
        if len(cats) > 1:
            b.anomaly("record_category_changed_between_versions", occurrence_id=oid, native_id=k, categories=sorted(cats))
        versions = [(m[k][1] if k in m else None, a, ev if ev and ev["native_record_id"] == k else None) for m, a, ev in maps]
        before = len(b.t["records"])
        rid = b.add_record_versions(occ=occ, namespace=ns, family=ar.family, tractate=tract, batch=batch, unit_key=key, local_id=k, versions=versions, normalizer=normalizer_for(cat),
                                    native_id=k.split("#")[0])
        index.setdefault((tract, key, k.split("#")[0]), (rid, []))
        if cat == "relations":
            for r in b.t["records"][before:]:
                raw = next(m[k][1] for m, _, _ in maps if k in m and ids.content_sha(m[k][1]) == r["content_sha256"])
                index[(tract, key, k.split("#")[0])][1].append((r, raw))


def link(b, ar, index):
    for (tract, key, native), (rid, rels) in list(index.items()):
        for row, raw in rels:
            def res(t):
                hit = index.get((tract, key, t)) if t else None
                if hit is None and t:
                    m = re.match(r"^(.+?)[/:.](.+)$", str(t))
                    hit = index.get((tract, m.group(1), m.group(2))) if m else None
                return hit[0] if hit else None
            b.add_relation(family=ar.family, src=res(raw.get("from")), tgt=res(raw.get("to")), src_native=raw.get("from"), tgt_native=raw.get("to"), type_raw=raw.get("type"),
                           derivation="standalone_record", artifact_id=row["artifact_id"], owner=row["revision_id"], version_status=row["version_status"], native_id=native,
                           evidence=raw.get("evidence"), note="producer marks the relation open" if raw.get("open") else None)
