"""Recovered C4 (Avodah Zarah, Bava Batra, Nedarim, Taanit), C5 (Sotah) and the Taanit FAST V2 pilot (PR 49).

C4/C5 atoms carry no IDs.  A local key is the fingerprint of (source segment,
source quote) at first appearance, and corrections are aligned to it: an amended
atom keeps its key, an unmatched atom gets a new one and a lineage row.
"""
from __future__ import annotations

import copy
import re
from collections import Counter, defaultdict

from .. import ids
from .fv2 import Ingestor

C4 = {"avodah_zarah": "Avodah Zarah", "bava_batra": "Bava Batra", "nedarim": "Nedarim", "taanit": "Taanit"}


def quote_of(a):
    return a.get("source_quote") or a.get("text") or ""


class Keys:
    def __init__(self):
        self.used = set()

    def new(self, a):
        base = "a:" + ids.content_sha([a["source_id"], quote_of(a)])[:12]
        k, n = base, 1
        while k in self.used:
            n += 1
            k = f"{base}.{n}"
        self.used.add(k)
        return k


def align(old, old_keys, new, keys):
    """Exact (segment, quote) first, then same segment + same paraphrase; never by position alone."""
    out = [None] * len(new)
    free = list(range(len(old)))
    for test in (lambda x, y: x == y,
                 lambda x, y: x["source_id"] == y["source_id"] and quote_of(x) == quote_of(y),
                 lambda x, y: x["source_id"] == y["source_id"] and x.get("text") == y.get("text")):
        for i, a in enumerate(new):
            if out[i] is None:
                j = next((j for j in free if test(old[j], a)), None)
                if j is not None:
                    out[i] = old_keys[j]
                    free.remove(j)
    born = []
    for i, a in enumerate(new):
        if out[i] is None:
            out[i] = keys.new(a)
            born.append(i)
    return out, [old_keys[j] for j in free], [out[i] for i in born]


def normalizer(a):
    roles = []
    if a.get("roles"):
        roles = [dict(role=r["role"], surface=r["name"], basis="producer_role") for r in a["roles"]]
    else:
        if a.get("holder"):
            roles.append(dict(role="holder_or_speaker", surface=a["holder"], basis="producer_field:holder"))
        if a.get("transmitter"):
            roles.append(dict(role="transmitter", surface=a["transmitter"]))
    com = a.get("commentary")
    origin = a.get("origin") or ("commentary_attributed" if com and not a.get("source_quote") and a.get("kind") in ("פירוש", "ביאור") else "source_explicit")
    c5 = "source_quote" in a
    return dict(kind_raw=a.get("kind"), hebrew_kind=not c5, text=a.get("text"), text_type="producer_paraphrase" if c5 else "source_quotation", status_raw=a.get("status"),
                origin_raw=origin, conditions=a.get("conditions"), conditions_field="conditions" in a, roles=roles, interpretation=a.get("interpretation"),
                commentary_ref=a.get("commentary_ref") if origin == "commentary_attributed" else None,
                note=("commentary consulted: " + str(a["commentary_ref"])) if a.get("commentary_ref") and origin != "commentary_attributed" else None,
                evidence=[{"segment_id": a.get("source_id"), "quote": quote_of(a)}])


def with_links(unit_keys, unit):
    """Positional pointers become key pointers, so an insertion is not a false revision."""
    out = []
    for a in unit["atoms"]:
        x = copy.deepcopy(a)
        for f in ("answer_to", "context_ref"):
            v = x.pop(f, None)
            x[f + "_key"] = unit_keys[v] if isinstance(v, int) and 0 <= v < len(unit_keys) else None
            if v is not None and x[f + "_key"] is None:
                x[f + "_unresolved"] = v
        out.append(x)
    return out


def ingest_c4(b, ar, ns):
    P = ar.prefix + "/C4/"
    main = {}
    for p in ar.match(r"^/C4/(avodah_zarah|bava_batra|nedarim|taanit)/\d{3}\.json$"):
        s, n = p[len(P):-5].split("/")
        main[(s, int(n))] = p
    side = [p for p in ar.files if p.startswith(P) and p.endswith(".json") and p not in main.values() and ".producer_meta" not in p and ".validation" not in p]
    ar.preload(list(main.values()) + side)
    Q = P + "quality_corrections/"
    eff = {}
    for name in ("EFFECTIVE_REVIEW_MANIFEST.json", "PRODUCER_EFFECTIVE_MANIFEST.json"):
        art = ar.artifact(P + name, "validation")
        for x in ar.json(P + name)["proposals"]:
            n = int(re.search(r"(\d{3})\.json$", x["proposal"]).group(1))
            eff.setdefault((x["tractate"], n), []).append((name, x["effective_content_sha256"], x["records"]))
    stats = Counter()
    atom_index, mism = {}, []
    seq = 0
    context_only = {}
    by_batch = defaultdict(list)
    for p in side:
        m = re.search(r"/([a-z_]+?)_(\d{3})_[^/]*$", p)
        if m:
            by_batch[(m.group(1), int(m.group(2)))].append(p)
        if p.endswith("_context.json"):
            m = re.search(r"/([a-z_]+)_(\d{3})_context\.json$", p)
            if m:
                context_only[(m.group(1), int(m.group(2)))] = (set(ar.json(p)["context_only_ids"]), ar.artifact(p, "correction"))
    for (s, n), path in sorted(main.items()):
        tract, art = C4[s], ar.artifact(path)
        # The producer hashed the Windows working copy (CRLF); Git stores LF. Same content, both forms accepted.
        raw = ar.bytes(path)
        shas = {ids.sha256_bytes(raw): "lf_git_blob", ids.sha256_bytes(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")): "crlf_working_copy"}
        units = ar.json(path)
        states = [(units, art, None)]

        def ev(patch_path, status, before, after, reason, kind="unit_batch", detail=None):
            nonlocal seq
            seq += 1
            a = ar.artifact(patch_path, "correction")
            return b.add("patch_events", patch_event_id=ids.derived_id("pat_", a, s, n), namespace=ns, family=ar.family, tractate=tract, sequence=seq, patch_artifact_id=a, target_kind=kind,
                         native_unit_id=f"{s}/{n:03}", native_record_id=None, expected_before_sha256=before, observed_before_sha256=ids.content_sha(states[-1][0]), after_sha256=after,
                         status=status, reason=reason, expected_check="batch_content_sha256", detail=detail), a

        def full(paths):
            for q in paths[-1:]:
                d = ar.json(q)
                ok = d["original_sha256"] in shas
                e, a = ev(q, "applied" if ok else "unresolved_expected_before_mismatch", d["original_sha256"], ids.content_sha(d["units"]), d.get("reason"), detail={"original_file_form": shas.get(d["original_sha256"])})
                if ok:
                    states.append((d["units"], a, e))
            for q in paths[:-1]:
                ev(q, "superseded_patch_file", ar.json(q)["original_sha256"], None, "a later version of the same correction exists")

        rx = lambda folder, tail: sorted(p for p in by_batch[(s, n)] if re.fullmatch(re.escape(Q + folder) + rf"{s}_{n:03}{tail}\.json", p))
        full(rx("", r"_v\d{3}"))
        audit = rx("producer_audit/", r"_v\d{3}")
        pend = rx("producer_audit/", r"_annotations_v\d{3}") + rx("producer_audit/", r"_additions_v\d{3}")
        if (s, n) == ("avodah_zarah", 203):      # documented special case in the producer replay
            first = [q for q in pend if q.endswith("annotations_v001.json")]
            step(ar, ev, states, first[0])
            pq = Q + "producer_audit/avodah_zarah_203_v001.patch.json"
            d = ar.json(pq)
            nu = copy.deepcopy(states[-1][0])
            for k, v in (d.get("patch") or d.get("units") or d).items():
                if str(k).isdigit():
                    nu[int(k)] = v
            e, a = ev(pq, "applied", None, ids.content_sha(nu), d.get("reason") if isinstance(d.get("reason"), str) else None)
            states.append((nu, a, e))
            for q in audit:
                ev(q, "superseded_patch_file", None, None, "replayed through annotations_v001 + patch, as the producer replay does")
            pend = [q for q in pend if q not in first]
            for q in pend:
                ev(q, "unresolved_expected_before_mismatch", ar.json(q)["base_content_sha256"], None, "not part of the producer's special-case replay")
        else:
            full(audit)
            while pend:
                h = ids.content_sha(states[-1][0])
                hit = sorted((q for q in pend if ar.json(q)["base_content_sha256"] == h), key=lambda q: (ar.json(q)["corrected_content_sha256"] != h, q))
                if not hit:
                    for q in pend:
                        ev(q, "unresolved_expected_before_mismatch", ar.json(q)["base_content_sha256"], ar.json(q)["corrected_content_sha256"], ar.json(q).get("reason"))
                    break
                step(ar, ev, states, hit[0])
                pend.remove(hit[0])
        final_sha = ids.content_sha(states[-1][0])
        want = eff.get((s, n), [])
        good = any(w[1] == final_sha for w in want)
        stats[(s, "final_hash_confirmed" if good else "final_hash_not_recorded")] += 1
        if not good:
            mism.append(f"{s}/{n:03}")
        ctx_only, ctx_art = context_only.get((s, n), (set(), None))
        unit_states(b, ar, ns, tract, f"C4/{s}/{n:03}", f"{s}.{n:03}", states, atom_index, (s, n), ctx_only)
    b.add("review_events", review_event_id=ids.derived_id("rvw_", ns, "c4replay"), scope_type="replay_hash_validation", scope_id="C4", artifact_id=None, reviewer="dataset_v1_builder",
          verdict="PASS" if not mism else "PARTIAL", detail={"counts": {"/".join(k): v for k, v in sorted(stats.items())}, "batches_without_recorded_final_hash": mism}, blind=False, grants_admission=False)
    crosslinks(b, ar, P, Q, side, atom_index)
    for p in side:
        if "/producer_supplements/" in p and p.endswith("35b_v001.json"):
            b.add("exclusions", exclusion_id=ids.derived_id("exc_", p), scope="artifact", input_id=ar.spec["id"], path=p, reason="Producer disposition: contextual comparison only; the coordinates were backfilled in batches 174-176.",
                  units=len(ar.json(p)["units"]), action="catalogued_not_imported")
    q = P + "UNRESOLVED.json"
    art = ar.artifact(q, "review")
    for i, x in enumerate(ar.json(q)["items"]):
        t = C4[x["tractate"]]
        sid = b.source.by_ref.get(f"{t} {re.split('[–-]', x['reference'])[0].strip()}")
        b.add("restrictions", restriction_id=ids.derived_id("rst_", art, i), scope_type="source_range", tractate=t, scope_id=sid, source_ref=x["reference"], kind="open_scholarly_question", binding_state="source_range",
              text=x["issue"], blocks_admission=True, artifact_id=art)
    return atom_index


def step(ar, ev, states, q):
    d = ar.json(q)
    cur = states[-1][0]
    nu = copy.deepcopy(cur)
    if "changes" in d:
        for x in d["changes"]:
            a = nu[x["unit"]]["atoms"][x["atom"]]
            assert a["source_id"] == x["source_id"], q
            a.update(x["fields"])
    else:
        for op in d["operations"]:
            atoms = nu[op["unit"]]["atoms"]
            for a in atoms:
                if a["answer_to"] is not None and a["answer_to"] >= op["index"]:
                    a["answer_to"] += 1
            atoms.insert(op["index"], copy.deepcopy(op["atom"]))
            nu[op["unit"]]["first"], nu[op["unit"]]["last"] = atoms[0]["ref"], atoms[-1]["ref"]
    got = ids.content_sha(nu)
    ok = got == d["corrected_content_sha256"]
    same = got == d["base_content_sha256"]
    e, a = ev(q, ("no_content_change" if same else "applied") if ok else "rejected_after_hash_mismatch", d["base_content_sha256"], d["corrected_content_sha256"], d.get("reason"))
    if ok and not same:
        states.append((nu, a, e))


def unit_states(b, ar, ns, tract, batch, prefix, states, atom_index, addr, ctx_only=frozenset()):
    counts = {len(u) for u, _, _ in states}
    if len(counts) > 1:
        b.anomaly("unit_count_changed_by_correction", batch=batch, counts=sorted(counts))
    nunits = len(states[-1][0])
    segs = b.source.segments
    for ui in range(nunits):
        keys = Keys()
        prev, prev_keys, per = [], [], []
        key = f"{prefix}.u{ui}"
        for units, art, e in states:
            if ui >= len(units):
                continue
            u = units[ui]
            ks, gone, born = align(prev, prev_keys, u["atoms"], keys)
            if prev and (gone or born):
                b.add("lineage", lineage_id=ids.derived_id("lin_", batch, ui, art), object_type="record", namespace=ns, tractate=tract, native_id=key, type="split_merge_or_replacement",
                      predecessor=gone, successors=born, artifact_id=art, note="Correction replaced atoms without producer IDs; predecessor and successor sets are recorded, one-to-one identity is not asserted.")
            per.append((dict(zip(ks, with_links(ks, u))), art, e, u))
            prev, prev_keys = u["atoms"], ks
        final = per[-1][3]
        core = [a["source_id"] for a in final["atoms"] if a["source_id"] not in ctx_only]
        lo, hi = (b.source.by_ref.get(f"{tract} {final[k]}") for k in ("first", "last"))
        rng = []
        if lo and hi:
            rng = b.source.by_tractate[tract][segs[lo].order:segs[hi].order + 1]
        occ = b.add_occurrence(namespace=ns, family=ar.family, tractate=tract, batch=batch, unit_key=key, native_unit_id=None, title=final.get("title"), summary=final.get("summary"),
                               core_ids=core, context_ids=rng + [a["source_id"] for a in final["atoms"]], artifact_id=per[0][1])
        for n, (m, a, e, u) in enumerate(per):
            b.add("occurrence_revisions", occurrence_id=occ["occurrence_id"], revision_index=n, artifact_id=a, content_sha256=ids.content_sha(u), patch_event_id=e["patch_event_id"] if e else None,
                  version_status="effective" if n == len(per) - 1 else "superseded", title=u.get("title"), summary=u.get("summary"), atoms=len(u["atoms"]))
        rows = {}
        for k in dict.fromkeys(k for m, *_ in per for k in m):
            before = len(b.t["records"])
            rows[k] = b.add_record_versions(occ=occ, namespace=ns, family=ar.family, tractate=tract, batch=batch, unit_key=key, local_id=k,
                                            versions=[(m.get(k), a, e) for m, a, e, _ in per], normalizer=normalizer)
            rows[k] = (rows[k], b.t["records"][before:], [m[k] for m, *_ in per if k in m])
        for i, k in enumerate(per[-1][0]):
            atom_index[(addr, ui, i)] = rows[k][0]
        kinds = {k: v[1][-1]["kind"] for k, v in rows.items()}
        for k, (rid, revs, raws) in rows.items():
            for r in revs:
                raw = next(x for x in raws if ids.content_sha(x) == r["content_sha256"])
                for f in ("answer_to", "context_ref"):
                    t = raw.get(f + "_key")
                    if t:
                        typ = raw.get("relation") or ("answers" if f == "answer_to" and kinds.get(t) == "question" else f)
                        b.add_relation(family=ar.family, src=rid, tgt=rows[t][0], src_native=k, tgt_native=t, type_raw=typ, derivation="embedded", artifact_id=r["artifact_id"], owner=r["revision_id"],
                                       version_status=r["version_status"], key=f)


def crosslinks(b, ar, P, Q, side, atom_index):
    mpath = Q + "producer_crosslink_manifest_v001.json"
    entries = ar.json(mpath)["active"]
    active = {x["path"].replace(chr(92), "/").split("/")[-1]: x["sha256"] for x in entries}
    if len(active) != len(entries):
        raise ValueError("Repeated active link name")
    b.active_links = active
    ar.artifact(mpath, "correction")
    links = [p for p in side if "/producer_crosslinks/" in p] + [p for p in side if re.search(r"_link(_v\d{3})?\.json$", p)]
    stems = defaultdict(list)
    for p in links:
        stems[re.sub(r"_v\d{3}\.json$", ".json", p)].append(p)
    for stem, versions in sorted(stems.items()):
        for p in sorted(versions, key=lambda q: (q != stem, q)):
            d = ar.json(p)
            art = ar.artifact(p, "correction")
            last = p == sorted(versions, key=lambda q: (q != stem, q))[-1]
            name = p.rsplit("/", 1)[1]
            digest = active.get(name) if "/producer_crosslinks/" in p else None
            if digest:
                raw = ar.bytes(p)
                crlf = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                if digest not in (ids.sha256_bytes(raw), ids.sha256_bytes(crlf)):
                    raise ValueError(f"Manifest hash mismatch: {p}")
            listed = bool(digest) if "/producer_crosslinks/" in p else last
            disposition = "effective" if listed else "superseded"
            addr = lambda f: re.search(r"([a-z_]+)[\\/_](\d{3})(?:_v\d{3})?\.json$", d[f].replace("\\", "/").rsplit("producer_fresh/", 1)[-1].replace("quality_corrections/producer_audit/", ""))
            m, t = addr("source_proposal" if "source_proposal" in d else "source_file"), addr("target_proposal" if "target_proposal" in d else "target_file")
            sr = atom_index.get(((m.group(1), int(m.group(2))), *d["source"]))
            tr = atom_index.get(((t.group(1), int(t.group(2))), *d["target"]))
            if listed and not (sr and tr):
                disposition = "unresolved_endpoint"
            for r, sid in ((sr, d.get("source_id")), (tr, d.get("target_id"))):
                if r and b.rec[r]["first_segment_id"] != sid:
                    b.anomaly("crosslink_endpoint_moved_by_correction", path=p, record_id=r, expected_segment=sid)
                    if listed:
                        disposition = "excluded_moved_endpoint"
            row = b.add_relation(family=ar.family, src=sr, tgt=tr, src_native=str(d["source"]), tgt_native=str(d["target"]), type_raw=d["relation"], derivation="detached_link_file", artifact_id=art, note=d.get("reason"),
                           version_status=disposition if disposition in ("effective", "superseded") else "excluded",
                           review_state="unreviewed" if disposition == "effective" else disposition)
            logical = ids.derived_id("rel_", "", sr or str(d["source"]), tr or str(d["target"]), d["relation"], "detached_link_file", "")
            b.add("detached_assertions", relation_id=row["relation_id"], logical_id=logical,
                  filename=name, manifest_sha256=digest, disposition=disposition)


def ingest_c5(b, ar, ns):
    P = ar.prefix + "/C5/"
    base = ar.match(r"^/C5/Sotah/\d{3}\.json$")
    side = [p for p in ar.files if p.startswith(P + "quality_corrections/") and p.endswith(".json")]
    ar.preload(base + side)
    corr = [p for p in side if "/effective/" not in p]
    arts = {p.rsplit("/", 1)[1]: ar.artifact(p, "correction") for p in corr}
    touched = defaultdict(list)
    Q = P + "quality_corrections/"
    for name, listing in (("CLAUSE_CORRECTIONS.json", "kind_changes"), ("CLAUSE_CORRECTIONS.json", "added_edges"), ("EDGE_CORRECTIONS.json", None), ("SUPPLEMENTAL_RECORDS.json", None),
                          ("answer_targets_001.json", "changes"), ("retrospective.json", None)):
        d = ar.json(Q + name)
        for x in d[listing] if listing else d:
            touched[x["batch"]].append((name, listing, x))
    for x in ar.json(Q + "001.review_001.json")["corrections"]:
        touched["001"].append(("001.review_001.json", None, x))
    index = {}
    seq = 0
    for p in sorted(base):
        n = p.rsplit("/", 1)[1][:-5]
        states = [(ar.json(p), ar.artifact(p), None)]
        e = f"{Q}effective/Sotah/{n}.json"
        eff = ar.json(e)
        if eff != states[0][0]:
            ea = ar.artifact(e, "effective_input")
            first = None
            for name, listing, x in touched.get(n, []):
                seq += 1
                row = b.add("patch_events", patch_event_id=ids.derived_id("pat_", arts[name], seq), namespace=ns, family=ar.family, tractate="Sotah", sequence=seq, patch_artifact_id=arts[name], target_kind="record",
                            native_unit_id=f"sotah.{n}.u{x['unit']}", native_record_id=str(x.get("atom", x.get("source", x.get("parent")))), expected_before_sha256=None, observed_before_sha256=ids.content_sha(states[0][0]),
                            after_sha256=ids.content_sha(eff), status="applied_via_producer_effective_view", reason=x.get("reason"), expected_check="producer_effective_file", detail=x)
                first = first or row
            if first is None:
                b.anomaly("effective_view_differs_without_listed_correction", batch=n)
            states.append((eff, ea, first))
        unit_states(b, ar, ns, "Sotah", f"C5/Sotah/{n}", f"sotah.{n}", states, index, ("sotah", int(n)))
    return index


def ingest_pilot(b, ar, ns):
    """IR_001 -> IR_002 -> IR_003 are successive states of one 60-segment batch, not three batches."""
    ing = Ingestor(b, ar, ns)
    files = sorted(ar.match(r"^/FV2_Taanit/IR_\d+\.json$"))
    states = {}
    for i, p in enumerate(files):
        art = ar.artifact(p, "effective_input" if i == len(files) - 1 else "historical_version")
        for u in ar.json(p)["units"]:
            hist = states.setdefault(u["id"], [])
            if not hist or hist[-1][0] != u:
                hist.append((u, art, None))
    for uid, hist in states.items():
        ing.ingest("Taanit", "FV2_Taanit", uid, hist)
    ing.link()
