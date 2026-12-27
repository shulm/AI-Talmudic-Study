"""FAST V2 / C1 compact units: production lanes and recovered waves."""
from __future__ import annotations

import re

from .. import ids

BOUNDARY_LEFT = re.compile(r"continues_from|starts_before|open_left|from_previous|boundary_open_both", re.I)
BOUNDARY_RIGHT = re.compile(r"continues_to|continues_after|open_right|into_next|cross_boundary|open_continuation|cross_unit|boundary_open_both|continues_question", re.I)


def normalizer(a: dict) -> dict:
    return dict(kind_raw=a.get("kind"), text=a.get("text"), status_raw=a.get("status"), origin_raw=a.get("origin"),
                conditions=a.get("conditions"), conditions_field="conditions" in a,
                evidence=[{"segment_id": e.get("source_id"), "quote": e.get("quote")} for e in a.get("evidence") or []],
                roles=[dict(role=r.get("role"), surface=r.get("surface"), resolution=r.get("resolution"), scope=r.get("scope"))
                       for r in a.get("roles") or []],
                commentary_ref=a.get("commentary_ref"),
                note=a.get("resolution_note") or a.get("question_note") or a.get("commentary_note") or a.get("continuation_note"))


class Ingestor:
    """Turns ordered unit states into occurrences, revisions and relations."""

    def __init__(self, builder, archive, namespace):
        self.b, self.ar, self.ns = builder, archive, namespace
        self.atom_index: dict[tuple, str] = {}         # (tractate, unit, atom) -> record_id
        self.unit_index: dict[tuple, str] = {}
        self.pending: list = []
        self.continuations: list = []

    def ingest(self, tractate, batch, uid, states, stable_ids=None):
        b = self.b
        final, art, _ = states[-1]
        left = right = False
        notes = []
        for a in final["atoms"]:
            s = str(a.get("status") or "")
            if a.get("kind") == "boundary" or "bound" in s or "continu" in s:
                left |= bool(BOUNDARY_LEFT.search(s))
                right |= bool(BOUNDARY_RIGHT.search(s))
                if a.get("kind") == "boundary":
                    notes.append(a.get("text"))
        if final.get("continuations"):
            notes += [c.get("note") for c in final["continuations"]]
            self.continuations.append((tractate, uid, final["continuations"], art))
        occ = b.add_occurrence(namespace=self.ns, family=self.ar.family, tractate=tractate, batch=batch, unit_key=uid, native_unit_id=uid,
                               title=final.get("title_he"), summary=final.get("summary_he"), core_ids=final["source_ids"], artifact_id=states[0][1],
                               context_ids=[e["source_id"] for a in final["atoms"] for e in a.get("evidence") or [] if e["source_id"] not in set(final["source_ids"])],
                               boundary_left="open" if left else "unknown", boundary_right="open" if right else "unknown",
                               boundary_note=" | ".join(n for n in notes if n) or None)
        oid = occ["occurrence_id"]
        self.unit_index[(tractate, uid)] = oid
        for n, (u, a, ev) in enumerate(states):
            b.add("occurrence_revisions", occurrence_id=oid, revision_index=n, artifact_id=a, content_sha256=ids.content_sha(u),
                  patch_event_id=ev["patch_event_id"] if ev else None, version_status="effective" if n == len(states) - 1 else "superseded",
                  title=u.get("title_he"), summary=u.get("summary_he"), atoms=len(u["atoms"]))
        for layer, p in (final.get("passes") or {}).items():
            if isinstance(p, dict):
                b.add("unit_passes", occurrence_id=oid, layer=layer, state=p.get("state"), result=p.get("result"), rationale=p.get("rationale"),
                      declared_records=len(p.get("atoms") or []))
        order = dict.fromkeys(a["id"] for u, _, _ in states for a in u["atoms"])
        per_state = []
        for u, a, ev in states:
            m = {}
            for x in u["atoms"]:
                if x["id"] in m:
                    b.anomaly("duplicate_local_id", occurrence_id=oid, native_id=x["id"], artifact_id=a)
                    m[f"{x['id']}#{ids.content_sha(x)[:12]}"] = x
                else:
                    m[x["id"]] = x
            per_state.append((m, a, ev))
        keys = dict.fromkeys(k for m, _, _ in per_state for k in m)
        for k in keys:
            versions = [(m.get(k), a, ev if ev and (ev["native_record_id"] in (None, k)) else None) for m, a, ev in per_state]
            native = k.split("#")[0]
            rid = b.add_record_versions(occ=occ, namespace=self.ns, family=self.ar.family, tractate=tractate, batch=batch, unit_key=uid, local_id=k,
                                        versions=versions, normalizer=normalizer, native_id=native, extra_aliases=(stable_ids or {}).get((uid, native), ()))
            self.atom_index.setdefault((tractate, uid, native), rid)
            seen = None
            row_revs = [r for r in b.t["records"][-len(states):] if r["record_id"] == rid]
            for r in row_revs:
                raw = next(m[k] for m, _, _ in per_state if k in m and ids.content_sha(m[k]) == r["content_sha256"])
                self.pending.append((tractate, uid, rid, r, raw))
        return occ

    def link(self):
        """Embedded relations, resolved after every unit is known."""
        b = self.b
        for tract, uid, rid, row, raw in self.pending:
            for n, rel in enumerate(raw.get("relations") or []):
                t = rel.get("target")
                tgt = self.resolve(tract, uid, t)
                b.add_relation(family=self.ar.family, src=rid, tgt=tgt, src_native=raw["id"], tgt_native=None if t is None else str(t), type_raw=rel.get("type"),
                               derivation="embedded", artifact_id=row["artifact_id"], owner=row["revision_id"], version_status=row["version_status"], key=n)
            if raw.get("kind") == "edge" or (raw.get("from") and raw.get("to")):
                b.add_relation(family=self.ar.family, src=self.resolve(tract, uid, raw.get("from")), tgt=self.resolve(tract, uid, raw.get("to")),
                               src_native=str(raw.get("from")), tgt_native=str(raw.get("to")), type_raw=raw.get("relation"), derivation="standalone_record",
                               artifact_id=row["artifact_id"], owner=row["revision_id"], version_status=row["version_status"], native_id=raw["id"])

    def resolve(self, tract, uid, target):
        if target is None:
            return None
        t = str(target)
        hit = self.atom_index.get((tract, uid, t))
        if hit:
            return hit
        for sep in ("/", ":", "#", "."):
            if sep in t:
                u, _, a = t.rpartition(sep)
                hit = self.atom_index.get((tract, u, a))
                if hit:
                    return hit
        # Unit-qualified IDs such as `<unit>_a03` that live in another unit of the batch family.
        m = re.match(r"^(.*_u\d+)_", t)
        if m:
            return self.atom_index.get((tract, m.group(1), t))
        return None


def ingest_lane(builder, archive, namespace, tractate_of, pattern, batch_of, history=None):
    ing = Ingestor(builder, archive, namespace)
    files = archive.match(pattern)
    archive.preload(files)
    atoms_files = [p.replace("compact_ir.json", "atoms.json") for p in files if p.endswith("compact_ir.json")]
    atoms_files = [p for p in atoms_files if p in archive.files]
    archive.preload(atoms_files)
    for path in files:
        doc = archive.json(path)
        batch = batch_of(path)
        tract = tractate_of(path)
        art = archive.artifact(path)
        pin = builder.source.pins[tract]["source_sha256"]
        if doc.get("source_sha256") and doc["source_sha256"] != pin:
            builder.anomaly("producer_source_pin_mismatch", path=path, producer=doc["source_sha256"], pinned=pin)
        stable = {}
        ap = path.replace("compact_ir.json", "atoms.json")
        if ap != path and ap in archive.files:
            for a in archive.json(ap):
                stable.setdefault((a["unit_id"], a["local_id"]), []).append(a["id"])
        old = history(batch) if history else {}
        for u in doc["units"]:
            states = ([(old[u["id"]][0], old[u["id"]][1], None)] if u["id"] in old else []) + [(u, art, None)]
            ing.ingest(tract, batch, u["id"], states, stable)
    ing.link()
    return ing
