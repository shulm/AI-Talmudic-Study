"""Versioned relational schema.  One definition drives validation, SQLite DDL, Parquet types and SCHEMA.md."""
T, I, F, B, J = "TEXT", "INTEGER", "REAL", "BOOLEAN", "JSON"


def cols(spec):
    out = []
    for part in spec.split():
        name, _, typ = part.partition(":")
        out.append((name, {"": T, "i": I, "f": F, "b": B, "j": J}[typ]))
    return out


SEG, OCC, REV, ART, PER = "source_segments.segment_id", "occurrences.occurrence_id", "records.revision_id", "artifacts.artifact_id", "persons.person_id"
TABLES = {
    # Layer A
    "artifacts": dict(pk=["artifact_id"], fk={}, doc="Catalogue of every producer file at the pinned commits, with Git blob ID. Bytes stay in Git; nothing is rewritten.", columns=None),
    # Layer B
    "source_segments": dict(pk=["segment_id"], fk={}, doc="81,793 source segments. `text*` columns are present only in local builds with the source export.", columns=cols("segment_id tractate ordinal:i ref amud_index:i row_index:i edition source_sha256 text_sha256 text text_plain text_normalized")),
    "occurrences": dict(pk=["occurrence_id"], fk={"first_segment_id": SEG, "last_segment_id": SEG, "artifact_id": ART}, doc="Local discussion units exactly as producers bounded them. A unit is not claimed to be a complete sugya; see boundary_*."),
    "occurrence_spans": dict(pk=["occurrence_id", "segment_id"], fk={"occurrence_id": OCC, "segment_id": SEG}, doc="Ordered core and context segments of an occurrence."),
    "occurrence_revisions": dict(pk=["occurrence_id", "revision_index"], fk={"occurrence_id": OCC, "artifact_id": ART}, doc="States of a unit through the correction replay."),
    "occurrence_relations": dict(pk=["occurrence_relation_id"], fk={"src_occurrence_id": OCC, "tgt_occurrence_id": OCC, "src_segment_id": SEG, "tgt_segment_id": SEG}, doc="Continuations, seams and boundary links between units."),
    "occurrence_memberships": dict(pk=["occurrence_id", "record_id"], fk={"occurrence_id": OCC}, doc="Canonical records placed in structures by source overlap (not exclusive ownership)."),
    "occurrence_overlaps": dict(pk=["occurrence_id", "other_occurrence_id"], fk={"occurrence_id": OCC, "other_occurrence_id": OCC}, doc="Units from different producer families over the same source; both annotations are kept."),
    "unit_passes": dict(pk=["occurrence_id", "layer"], fk={"occurrence_id": OCC}, doc="Producer-declared pass state per layer."),
    "records": dict(pk=["revision_id"], fk={"occurrence_id": OCC, "artifact_id": ART, "first_segment_id": SEG, "supersedes_revision_id": REV}, doc="All record revisions. Current state: version_status='effective'."),
    "record_payloads": dict(pk=["revision_id"], fk={"revision_id": REV}, doc="Original producer object of the revision, unmodified."),
    "record_evidence": dict(pk=["revision_id", "ordinal"], fk={"revision_id": REV, "segment_id": SEG}, doc="Quotations with verified offsets into the pinned raw source."),
    "attributions": dict(pk=["attribution_id"], fk={"revision_id": REV, "person_id": PER, "occurrence_id": OCC}, doc="One row per recorded role. Roles are not promoted to holder."),
    "transmissions": dict(pk=["transmission_id"], fk={"revision_id": REV, "holder_person_id": PER, "reporter_person_id": PER}, doc="Transmission state present / absent / unknown with its basis, raw chain and ordered members."),
    "conditions": dict(pk=["condition_id"], fk={"revision_id": REV}, doc="Recorded circumstances. An empty producer list is not a claim of 'unconditional'; see records.conditions_state."),
    "detached_assertions": dict(pk=["relation_id"], fk={"relation_id": "relations.relation_id"}, doc="Detached assertion to legacy logical edge and producer manifest disposition."),
    "relations": dict(pk=["relation_id"], fk={"artifact_id": ART}, doc="Embedded, standalone and detached argument links in one directed table."),
    "persons": dict(pk=["person_id"], fk={}, doc="Resolved names, schools, voices and commentators, by category."),
    "person_aliases": dict(pk=None, fk={"person_id": PER}, doc="Every raw surface with its resolution outcome."),
    "aliases": dict(pk=None, fk={}, doc="Producer IDs mapped to global IDs. Not unique without namespace, tractate and batch."),
    "review_events": dict(pk=["review_event_id"], fk={"artifact_id": ART}, doc="Reviews, audits and replay checks with their scope. None grants admission."),
    "patch_events": dict(pk=["patch_event_id"], fk={}, doc="Patch application register: expected-before, observed-before, after, status."),
    "restrictions": dict(pk=["restriction_id"], fk={}, doc="Holds, quarantines and open questions, bound to their scope."),
    "quality_flags": dict(pk=["quality_flag_id"], fk={"artifact_id": ART}, doc="Producer-reported thin extraction, separated from confirmed omissions."),
    "pending_context": dict(pk=["record_id"], fk={}, doc="Effective canonical records that no structure interval covers."),
    "coverage": dict(pk=["segment_id"], fk={"segment_id": SEG}, doc="Production state per source segment and layer."),
    "coverage_ledger": dict(pk=["tractate"], fk={}, doc="37-tractate totals reconciled by segment ID."),
    "lineage": dict(pk=["lineage_id"], fk={}, doc="Splits, merges and replacements where one-to-one identity is not asserted."),
    "vocab_mappings": dict(pk=None, fk={}, doc="Every original enum value, its normalized value, and the rule used."),
    "exclusions": dict(pk=["exclusion_id"], fk={}, doc="Inputs catalogued but not imported, with reasons."),
    "anomalies": dict(columns=[("anomaly_id","TEXT"), ("code","TEXT"), ("detail","JSON")], pk=None, fk={}, doc="Unexpected producer states found while importing."),
    # Layer C
    "segment_parallel_edges": dict(pk=["edge_id"], fk={"src_segment_id": SEG, "tgt_segment_id": SEG}, doc="Rare-wording matches across the whole source, annotated or not."),
    "parallel_edges": dict(pk=["edge_id"], fk={"src_occurrence_id": OCC, "tgt_occurrence_id": OCC}, doc="Every retained occurrence pair with its evidence and use."),
    "thematic_edges": dict(pk=["edge_id"], fk={"src_occurrence_id": OCC, "tgt_occurrence_id": OCC}, doc="Mutual nearest neighbours by producer wording. Similarity only."),
    "groups": dict(pk=["group_id"], fk={}, doc="text_reuse, thematic and leakage groups, singletons included."),
    "group_memberships": dict(pk=["group_id", "occurrence_id"], fk={"group_id": "groups.group_id", "occurrence_id": OCC}, doc="Every occurrence's group of each type, with the frozen split on leakage groups."),
    "scholar_counts": dict(pk=["person_id", "role", "record_kind", "transmission_state"], fk={"person_id": PER}, doc="Record, occurrence and leakage-group counts kept apart."),
    "scholar_edges": dict(pk=["edge_id"], fk={"src_person_id": PER, "tgt_person_id": PER}, doc="Transmission, recorded argument links and co-occurrence between scholars."),
    "decision_candidates": dict(pk=["example_id"], fk={}, doc="Candidate decision examples; learner_input and evaluator fields are separated."),
    "enrichment_queue": dict(pk=["queue_id"], fk={}, doc="Targeted repair work. Grants no production authority."),
    "repair_proposals": dict(pk=["proposal_id"], fk={}, doc="Source-checked, unapplied repairs with the exact target version."),
}


def infer(rows):
    """Column order from first appearance; type from observed values (stable for identical input)."""
    seen = {}
    for r in rows:
        for k, v in r.items():
            t = seen.get(k)
            if v is None:
                seen.setdefault(k, None)
                continue
            n = B if isinstance(v, bool) else I if isinstance(v, int) else F if isinstance(v, float) else T if isinstance(v, str) else J
            if t is None or t == n:
                seen[k] = n
            elif {t, n} == {I, F}:
                seen[k] = F
            else:
                seen[k] = J
    return [(k, t or T) for k, t in seen.items()]
