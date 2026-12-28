"""Relational builder shared by all adapters."""
from __future__ import annotations

from collections import Counter, defaultdict

from . import ids, persons, schema, vocab
from .source import SourceIndex, normalize

TABLES = list(schema.TABLES)


class Builder:
    def __init__(self, source: SourceIndex):
        self.source = source
        self.t: dict[str, list[dict]] = {name: [] for name in TABLES}
        self.occ: dict[str, dict] = {}
        self.rec: dict[str, dict] = {}       # record_id -> current row (effective or latest)
        self.alias: dict[tuple, str] = {}     # (namespace, tractate, batch, unit, local) -> record_id
        self.rev_index: dict[tuple, str] = {}  # (record_id, content sha) -> latest revision with that content
        self._rel_ids: dict[str, dict] = {}
        self.voc: Counter = Counter()
        self.persons = persons.Registry()
        self._quote_cache: dict[tuple, tuple] = {}
        self._norm: dict[str, str] = {}
        self.ev_stats = Counter()

    # -- small helpers -------------------------------------------------
    def add(self, table: str, **row) -> dict:
        self.t[table].append(row)
        return row

    def map(self, dimension: str, family: str, raw, result):
        norm, rule = result
        self.voc[(dimension, family, "" if raw is None else str(raw), norm, rule)] += 1
        return norm

    def anomaly(self, code: str, **detail):
        self.add("anomalies", anomaly_id=ids.derived_id("ano_", code, ids.canon_json(detail)), code=code, detail=detail)

    def seg_norm(self, sid: str) -> str:
        if sid not in self._norm:
            seg = self.source.segments.get(sid)
            self._norm[sid] = normalize(seg.raw) if seg and seg.raw else ""
        return self._norm[sid]

    # -- evidence ------------------------------------------------------
    def match_quote(self, sid, quote, start=None, end=None):
        """Exact match against pinned source; offsets are into the raw segment text."""
        seg = self.source.segments.get(sid)
        if seg is None:
            return "unknown_segment", None, None
        if seg.raw is None:
            return "not_checked", start, end
        if not quote:
            return "empty_quote", None, None
        key = (sid, quote, start, end)
        if key in self._quote_cache:
            return self._quote_cache[key]
        if start is not None and end is not None and seg.raw[start:end] == quote:
            res = ("exact_offsets", start, end)
        else:
            n = seg.raw.count(quote)
            if n:
                p = seg.raw.find(quote)
                state = ("exact_unique" if n == 1 else "exact_repeated") if start is None else "exact_offsets_corrected"
                res = (state, p, p + len(quote))
            elif (q := normalize(quote)) and q in self.seg_norm(sid):
                res = ("normalized_match", None, None)
            else:
                res = ("mismatch", None, None)
        self._quote_cache[key] = res
        return res

    # -- occurrences ---------------------------------------------------
    def add_occurrence(self, *, namespace, family, tractate, batch, unit_key, title, summary, core_ids, context_ids=(),
                       artifact_id, native_unit_id=None, boundary_left="unknown", boundary_right="unknown", boundary_note=None,
                       producer_title_lang="he", unit_type="producer_unit", layer="provisional"):
        oid = ids.occurrence_id(namespace, tractate, batch, unit_key)
        if oid in self.occ:
            raise ValueError(f"occurrence collision {namespace}|{tractate}|{batch}|{unit_key}")
        segs = self.source.segments
        core = [s for s in dict.fromkeys(core_ids)]
        bad = [s for s in core if s not in segs or segs[s].tractate != tractate]
        if bad:
            self.anomaly("occurrence_segment_not_in_tractate", occurrence_id=oid, segments=bad)
        known = sorted((s for s in core if s in segs), key=lambda s: segs[s].order)
        row = dict(occurrence_id=oid, namespace=namespace, family=family, layer=layer, tractate=tractate, producer_batch=batch,
                   native_unit_id=native_unit_id, unit_key=unit_key, unit_type=unit_type, title=title, summary=summary,
                   text_lang=producer_title_lang, first_segment_id=known[0] if known else None,
                   last_segment_id=known[-1] if known else None, first_ref=segs[known[0]].ref if known else None,
                   last_ref=segs[known[-1]].ref if known else None, core_segments=len(known),
                   boundary_left=boundary_left, boundary_right=boundary_right, boundary_note=boundary_note,
                   artifact_id=artifact_id, analysis_role="primary", ml_eligible=False, admitted=False)
        self.occ[oid] = row
        self.t["occurrences"].append(row)
        # Order is source order, independent of producer list order.
        for n, s in enumerate(known):
            self.add("occurrence_spans", occurrence_id=oid, segment_id=s, ordinal=n, span_role="core")
        ctx = sorted((s for s in dict.fromkeys(context_ids) if s in segs and s not in set(core)), key=lambda s: segs[s].order)
        for n, s in enumerate(ctx):
            self.add("occurrence_spans", occurrence_id=oid, segment_id=s, ordinal=n, span_role="context")
        if native_unit_id:
            self.add("aliases", object_type="occurrence", object_id=oid, namespace=namespace, tractate=tractate,
                     producer_batch=batch, native_id=native_unit_id)
        return row

    # -- records -------------------------------------------------------
    def add_record_versions(self, *, occ: dict | None, namespace, family, tractate, batch, unit_key, local_id, versions,
                            normalizer, extra_aliases=(), native_id=None, scope_id=None, final_status="effective"):
        """`versions`: [(raw|None, artifact_id, patch_event)] oldest first; None = withdrawn at that step."""
        scope = scope_id or (occ["occurrence_id"] if occ else ids.derived_id("occ_", namespace, tractate, batch, unit_key))
        rid = ids.record_id(scope, local_id)
        if rid in self.rec:
            raise ValueError(f"record collision {namespace}|{tractate}|{batch}|{unit_key}|{local_id}")
        # Collapse identical consecutive states; later artifacts of an unchanged state are not revisions.
        states = []
        for raw, art, patch in versions:
            if states and states[-1][0] == raw:
                continue
            states.append((raw, art, patch))
        if states and states[0][0] is None:
            states = states[1:]
        rows, prev = [], None
        content = [s for s in states if s[0] is not None]
        withdrawn = states[-1][0] is None
        for i, (raw, art, patch) in enumerate(content):
            rev = ids.revision_id(rid, raw if not rows else [i, raw])
            last = i == len(content) - 1
            status = final_status if last and not withdrawn else ("withdrawn" if last else "superseded")
            row = dict(record_id=rid, revision_id=rev, revision_index=i, version_status=status, supersedes_revision_id=prev,
                       occurrence_id=occ["occurrence_id"] if occ else None, namespace=namespace, family=family, tractate=tractate,
                       native_id=native_id or local_id, artifact_id=art, content_sha256=ids.content_sha(raw),
                       ml_eligible=False, admitted=False)
            norm = normalizer(raw)
            self._finish(row, raw, norm, family)
            if patch is not None:
                patch.setdefault("results", []).append((rid, rev, prev))
            self.rev_index[(rid, row["content_sha256"])] = rev
            rows.append(row)
            prev = rev
        self.rec[rid] = rows[-1]
        for alias in dict.fromkeys([native_id or local_id, *extra_aliases]):
            self.add("aliases", object_type="record", object_id=rid, namespace=namespace, tractate=tractate,
                     producer_batch=batch, native_id=alias)
        return rid

    def _finish(self, row, raw, norm, family):
        rev, rid = row["revision_id"], row["record_id"]
        k = self.map("record_kind", family, norm.get("kind_raw"), vocab.kind(norm.get("kind_raw"), norm.get("hebrew_kind", False)))
        st = self.map("argument_status", family, norm.get("status_raw"), vocab.argument_status(norm.get("status_raw"), k))
        og = self.map("origin", family, norm.get("origin_raw"), vocab.origin(norm.get("origin_raw")))
        conds = [c for c in norm.get("conditions") or [] if c not in (None, "", [])]
        if conds:
            cstate = "recorded"
        elif k in ("boundary", "relation", "uncertainty", "attribution"):
            cstate = "not_applicable"
        elif norm.get("conditions_field", True):
            cstate = "unknown_empty_field"      # empty list never means unconditional
        else:
            cstate = "not_extracted"
        segs = self.source.segments
        ev_segs = []
        for n, e in enumerate(norm.get("evidence") or []):
            sid, quote = e.get("segment_id"), e.get("quote")
            state, a, b = self.match_quote(sid, quote, e.get("start"), e.get("end"))
            self.ev_stats[(family, state)] += 1
            if sid in segs:
                ev_segs.append(sid)
            self.add("record_evidence", revision_id=rev, record_id=rid, ordinal=n, segment_id=sid, quote=quote, start_char=a,
                     end_char=b, match_state=state)
        first = min(ev_segs, key=lambda s: segs[s].order) if ev_segs else None
        commentary = og == "commentary_attributed" or bool(norm.get("commentary_ref"))
        row.update(kind=k, kind_raw=norm.get("kind_raw"), text=norm.get("text"), text_lang=norm.get("text_lang", "he"),
                   text_type=norm.get("text_type", "producer_paraphrase"), argument_status=st, argument_status_raw=norm.get("status_raw"),
                   origin=og, origin_raw=norm.get("origin_raw"), assertion_mode=norm.get("assertion_mode"),
                   scope=norm.get("scope"), conditions_state=cstate, commentary_derived=commentary,
                   commentary_ref=norm.get("commentary_ref"), interpretation=norm.get("interpretation"),
                   uncertainty=norm.get("uncertainty"), first_segment_id=first, first_ref=segs[first].ref if first else None,
                   annotation_state=norm.get("annotation_state", "provisional"), review_state=norm.get("review_state", "unreviewed"),
                   confidence_note=norm.get("note"))
        self.t["records"].append(row)
        self.add("record_payloads", revision_id=rev, record_id=rid, payload=raw)
        for n, c in enumerate(conds):
            self.add("conditions", condition_id=ids.derived_id("cnd_", rev, n), revision_id=rev, record_id=rid, ordinal=n,
                     text=c if isinstance(c, str) else ids.canon_json(c), qualification_state="stated_by_producer",
                     supplied_by=norm.get("conditions_supplied_by"), origin=og, evidence_basis="record_evidence")
        self._attribute(row, norm, family, ev_segs)

    # -- attribution ---------------------------------------------------
    def _attribute(self, row, norm, family, ev_segs):
        rev, rid = row["revision_id"], row["record_id"]
        roles = norm.get("roles") or []
        out = []
        for n, r in enumerate(roles):
            nr = self.map("role", family, r.get("role"), vocab.role(r.get("role")))
            surface = r.get("surface")
            if nr == "transmitter":
                continue
            res = self.persons.resolve(surface, r.get("resolution"), hint=r.get("candidates"))
            if row["commentary_derived"] and res.category in ("individual", "unresolved") and nr in ("holder_or_speaker", "speaker", "unresolved_role") \
                    and persons.is_commentator(surface):
                nr = "commentator"
            if res.category == "modern_commentator":
                nr = "commentator"
            if nr == "anonymous_voice" and res.category == "individual":
                nr = "unresolved_role"      # `narrator` or `tanna` with a personal name is not anonymous
            if res.category == "anonymous_voice" and nr in ("speaker", "holder", "holder_or_speaker"):
                role_voice = True
            else:
                role_voice = nr == "anonymous_voice"
            a = dict(attribution_id=ids.derived_id("att_", rev, n, r.get("role"), surface), revision_id=rev, record_id=rid,
                     occurrence_id=row["occurrence_id"], ordinal=n, role=nr, role_raw=r.get("role"), surface=surface,
                     producer_resolution=r.get("resolution") if isinstance(r.get("resolution"), str) else None,
                     person_id=res.person_id, identity_state=res.state, identity_category=res.category,
                     identity_candidates=res.candidates, scope=r.get("scope"), basis=r.get("basis", "producer_role"),
                     anonymous_voice=role_voice, version_status=row["version_status"])
            out.append(a)
            self.t["attributions"].append(a)
        self._transmission(row, norm, roles, out, ev_segs)

    def _transmission(self, row, norm, roles, attrs, ev_segs):
        """Defect B: independent transmission fact, never inferred to be direct."""
        # Boundary, relation and uncertainty rows get a transmission fact only when a transmitter is recorded.
        if row["kind"] in ("boundary", "relation", "uncertainty") and not any(vocab.role(r.get("role"))[0] == "transmitter" and r.get("surface") for r in roles):
            return
        holders = [a for a in attrs if a["role"] in ("holder", "speaker", "holder_or_speaker", "holder_candidate", "quoted_authority")
                   and not a["anonymous_voice"]]
        chains = [r for r in roles if vocab.role(r.get("role"))[0] == "transmitter" and r.get("surface")]
        explicit = norm.get("transmission_chain") or []
        if not holders and not chains and not explicit:
            return
        members, raw_chain = [], []
        terminus = None
        for r in [] if explicit else chains:
            raw_chain.append(r["surface"])
            res = r.get("resolution") if isinstance(r.get("resolution"), str) else None
            parts = persons.split_chain(r["surface"])
            members += [(p, res if len(parts) == 1 else None) for p in parts]
        for c in explicit:
            s = c if isinstance(c, str) else (c.get("surface") or c.get("name") or ids.canon_json(c))
            raw_chain.append(s)
            members += [(p, None) for p in persons.split_chain(s)]
        holder = next((a for r in ("holder", "holder_or_speaker", "holder_candidate", "quoted_authority", "speaker")
                       for a in attrs if a["role"] == r and not a["anonymous_voice"]), None)
        reporter = next((a for a in attrs if a["role"] == "reporter" and not a["anonymous_voice"]
                         and a["identity_category"] not in ("non_person", "anonymous_voice", "collective")), None)
        if explicit and members:
            last = self.persons.resolve(members[-1][0])
            terminus = dict(surface=members[-1][0], person_id=last.person_id)
            # The recorded chain ends with the authority; only the preceding members transmit.
            if (holder and last.person_id and last.person_id == holder["person_id"]) or (not holder and len(members) > 1):
                members = members[:-1]
        if members:
            state, basis = "present", "producer_transmitter_or_chain"
        elif holder and reporter and reporter["person_id"] != holder["person_id"]:
            state, basis = "unknown", "named_reporter_differs_from_holder_without_chain"
        elif holder and persons.transmission_marker([e.get("quote") for e in norm.get("evidence") or []], holder["surface"]):
            state, basis = "unknown", "transmission_marker_in_quote_without_producer_chain"
        elif explicit:
            state, basis = "absent", "producer_chain_contains_only_the_authority"
        elif norm.get("transmitter_field_null"):
            state, basis = "absent", "producer_field_explicit_null"
        else:
            # Silence is not evidence of a direct statement.
            state, basis = "unknown", "not_recorded_and_no_marker_in_quote"
        if state == "absent" and holder and holder["person_id"]:
            first = persons.opening_speaker([e.get("quote") for e in norm.get("evidence") or []])
            if first and first.person_id != holder["person_id"]:
                state, basis = "unknown", "another_named_speaker_opens_the_quote"
        resolved = []
        for n, (surface, hint) in enumerate(members):
            res = self.persons.resolve(surface, hint)
            resolved.append(dict(position=n, surface=surface, person_id=res.person_id, identity_state=res.state,
                                 identity_category=res.category))
        self.add("transmissions", transmission_id=ids.derived_id("trn_", row["revision_id"]), revision_id=row["revision_id"],
                 record_id=row["record_id"], occurrence_id=row["occurrence_id"], state=state, basis=basis,
                 raw_chain=raw_chain, chain_terminus=terminus, members=resolved, chain_order=norm.get("chain_order", "outermost_reporter_first"),
                 unresolved_members=sum(m["identity_state"] != "exact_name" for m in resolved),
                 holder_attribution_id=holder["attribution_id"] if holder else None,
                 holder_person_id=holder["person_id"] if holder else None,
                 reporter_attribution_id=reporter["attribution_id"] if reporter else None,
                 reporter_person_id=reporter["person_id"] if reporter else None,
                 version_status=row["version_status"])

    # -- relations -----------------------------------------------------
    def add_relation(self, *, family, src, tgt, type_raw, derivation, artifact_id, owner=None, evidence=None, src_native=None,
                     tgt_native=None, version_status="effective", note=None, review_state="unreviewed", key="", native_id=None):
        rt = self.map("relation_type", family, type_raw, vocab.relation(type_raw))
        state = "resolved" if src and tgt else "unresolved_endpoint"
        rel = dict(relation_id=ids.derived_id("rel_", owner or "", src or src_native, tgt or tgt_native, type_raw, derivation, key),
                   src_record_id=src, tgt_record_id=tgt, src_native=src_native, tgt_native=tgt_native, type=rt, type_raw=type_raw,
                   derivation=derivation, owner_revision_id=owner, family=family, artifact_id=artifact_id, evidence=evidence or [],
                   endpoint_state=state, version_status=version_status, review_state=review_state, note=note, native_id=native_id)
        if derivation == "detached_link_file":
            # A producer can renew provenance without changing either endpoint.
            rel["relation_id"] = ids.derived_id("assert_", rel["relation_id"], artifact_id)
        old = self._rel_ids.get(rel["relation_id"])
        if old is not None:        # the producer listed the same edge twice in one record
            self.anomaly("duplicate_relation_collapsed", relation_id=rel["relation_id"], type_raw=type_raw)
            return old
        self._rel_ids[rel["relation_id"]] = rel
        self.t["relations"].append(rel)
        return rel

    def finalize(self):
        for (dim, fam, raw, norm, rule), n in sorted(self.voc.items()):
            self.add("vocab_mappings", dimension=dim, family=fam, raw=raw, normalized=norm, rule=rule, uses=n)
        rows, aliases = self.persons.export()
        self.t["persons"], self.t["person_aliases"] = rows, aliases
        return defaultdict(list, self.t)
