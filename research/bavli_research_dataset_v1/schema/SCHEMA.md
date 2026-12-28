# Field reference

Generated from `bavli_dataset/schema.py` and the built tables. JSON columns hold canonical JSON text in SQLite and Parquet, and native JSON in JSONL.

## artifacts

Catalogue of every producer file at the pinned commits, with Git blob ID. Bytes stay in Git; nothing is rewritten.

Primary key: `artifact_id`

| column | type | references |
|---|---|---|
| `artifact_id` | TEXT |  |
| `input_id` | TEXT |  |
| `family` | TEXT |  |
| `branch` | TEXT |  |
| `commit` | TEXT |  |
| `path` | TEXT |  |
| `git_blob` | TEXT |  |
| `sha256` | TEXT |  |
| `bytes` | INTEGER |  |
| `role` | TEXT |  |
| `imported` | BOOLEAN |  |
| `restrictions` | JSON |  |

## source_segments

81,793 source segments. `text*` columns are present only in local builds with the source export.

Primary key: `segment_id`

| column | type | references |
|---|---|---|
| `segment_id` | TEXT |  |
| `tractate` | TEXT |  |
| `ordinal` | INTEGER |  |
| `ref` | TEXT |  |
| `amud_index` | INTEGER |  |
| `row_index` | INTEGER |  |
| `edition` | TEXT |  |
| `source_sha256` | TEXT |  |
| `text_sha256` | TEXT |  |
| `text` | TEXT |  |
| `text_plain` | TEXT |  |
| `text_normalized` | TEXT |  |

## occurrences

Local discussion units exactly as producers bounded them. A unit is not claimed to be a complete sugya; see boundary_*.

Primary key: `occurrence_id`

| column | type | references |
|---|---|---|
| `occurrence_id` | TEXT |  |
| `namespace` | TEXT |  |
| `family` | TEXT |  |
| `layer` | TEXT |  |
| `tractate` | TEXT |  |
| `producer_batch` | TEXT |  |
| `native_unit_id` | TEXT |  |
| `unit_key` | TEXT |  |
| `unit_type` | TEXT |  |
| `title` | TEXT |  |
| `summary` | TEXT |  |
| `text_lang` | TEXT |  |
| `first_segment_id` | TEXT | source_segments.segment_id |
| `last_segment_id` | TEXT | source_segments.segment_id |
| `first_ref` | TEXT |  |
| `last_ref` | TEXT |  |
| `core_segments` | INTEGER |  |
| `boundary_left` | TEXT |  |
| `boundary_right` | TEXT |  |
| `boundary_note` | TEXT |  |
| `artifact_id` | TEXT | artifacts.artifact_id |
| `analysis_role` | TEXT |  |
| `ml_eligible` | BOOLEAN |  |
| `admitted` | BOOLEAN |  |

## occurrence_spans

Ordered core and context segments of an occurrence.

Primary key: `occurrence_id`, `segment_id`

| column | type | references |
|---|---|---|
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `segment_id` | TEXT | source_segments.segment_id |
| `ordinal` | INTEGER |  |
| `span_role` | TEXT |  |

## occurrence_revisions

States of a unit through the correction replay.

Primary key: `occurrence_id`, `revision_index`

| column | type | references |
|---|---|---|
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `revision_index` | INTEGER |  |
| `artifact_id` | TEXT | artifacts.artifact_id |
| `content_sha256` | TEXT |  |
| `patch_event_id` | TEXT |  |
| `version_status` | TEXT |  |
| `title` | TEXT |  |
| `summary` | TEXT |  |
| `atoms` | INTEGER |  |

## occurrence_relations

Continuations, seams and boundary links between units.

Primary key: `occurrence_relation_id`

| column | type | references |
|---|---|---|
| `occurrence_relation_id` | TEXT |  |
| `src_occurrence_id` | TEXT | occurrences.occurrence_id |
| `tgt_occurrence_id` | TEXT | occurrences.occurrence_id |
| `src_segment_id` | TEXT | source_segments.segment_id |
| `tgt_segment_id` | TEXT | source_segments.segment_id |
| `type` | TEXT |  |
| `basis` | TEXT |  |
| `review_state` | TEXT |  |
| `artifact_id` | TEXT |  |
| `note` | TEXT |  |

## occurrence_memberships

Canonical records placed in structures by source overlap (not exclusive ownership).

Primary key: `occurrence_id`, `record_id`

| column | type | references |
|---|---|---|
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `record_id` | TEXT |  |
| `basis` | TEXT |  |
| `exclusive` | BOOLEAN |  |

## occurrence_overlaps

Units from different producer families over the same source; both annotations are kept.

Primary key: `occurrence_id`, `other_occurrence_id`

| column | type | references |
|---|---|---|
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `other_occurrence_id` | TEXT | occurrences.occurrence_id |
| `shared_core_segments` | INTEGER |  |
| `shared_identical_records` | INTEGER |  |
| `records` | INTEGER |  |
| `other_records` | INTEGER |  |
| `classification` | TEXT |  |
| `disposition` | TEXT |  |

## unit_passes

Producer-declared pass state per layer.

Primary key: `occurrence_id`, `layer`

| column | type | references |
|---|---|---|
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `layer` | TEXT |  |
| `state` | TEXT |  |
| `result` | TEXT |  |
| `rationale` | TEXT |  |
| `declared_records` | INTEGER |  |

## records

All record revisions. Current state: version_status='effective'.

Primary key: `revision_id`

| column | type | references |
|---|---|---|
| `record_id` | TEXT |  |
| `revision_id` | TEXT |  |
| `revision_index` | INTEGER |  |
| `version_status` | TEXT |  |
| `supersedes_revision_id` | TEXT | records.revision_id |
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `namespace` | TEXT |  |
| `family` | TEXT |  |
| `tractate` | TEXT |  |
| `native_id` | TEXT |  |
| `artifact_id` | TEXT | artifacts.artifact_id |
| `content_sha256` | TEXT |  |
| `ml_eligible` | BOOLEAN |  |
| `admitted` | BOOLEAN |  |
| `kind` | TEXT |  |
| `kind_raw` | TEXT |  |
| `text` | TEXT |  |
| `text_lang` | TEXT |  |
| `text_type` | TEXT |  |
| `argument_status` | TEXT |  |
| `argument_status_raw` | TEXT |  |
| `origin` | TEXT |  |
| `origin_raw` | TEXT |  |
| `assertion_mode` | TEXT |  |
| `scope` | TEXT |  |
| `conditions_state` | TEXT |  |
| `commentary_derived` | BOOLEAN |  |
| `commentary_ref` | TEXT |  |
| `interpretation` | TEXT |  |
| `uncertainty` | JSON |  |
| `first_segment_id` | TEXT | source_segments.segment_id |
| `first_ref` | TEXT |  |
| `annotation_state` | TEXT |  |
| `review_state` | TEXT |  |
| `confidence_note` | TEXT |  |

## record_payloads

Original producer object of the revision, unmodified.

Primary key: `revision_id`

| column | type | references |
|---|---|---|
| `revision_id` | TEXT | records.revision_id |
| `record_id` | TEXT |  |
| `payload` | JSON |  |

## record_evidence

Quotations with verified offsets into the pinned raw source.

Primary key: `revision_id`, `ordinal`

| column | type | references |
|---|---|---|
| `revision_id` | TEXT | records.revision_id |
| `record_id` | TEXT |  |
| `ordinal` | INTEGER |  |
| `segment_id` | TEXT | source_segments.segment_id |
| `quote` | TEXT |  |
| `start_char` | INTEGER |  |
| `end_char` | INTEGER |  |
| `match_state` | TEXT |  |

## attributions

One row per recorded role. Roles are not promoted to holder.

Primary key: `attribution_id`

| column | type | references |
|---|---|---|
| `attribution_id` | TEXT |  |
| `revision_id` | TEXT | records.revision_id |
| `record_id` | TEXT |  |
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `ordinal` | INTEGER |  |
| `role` | TEXT |  |
| `role_raw` | TEXT |  |
| `surface` | TEXT |  |
| `producer_resolution` | TEXT |  |
| `person_id` | TEXT | persons.person_id |
| `identity_state` | TEXT |  |
| `identity_category` | TEXT |  |
| `identity_candidates` | JSON |  |
| `scope` | TEXT |  |
| `basis` | TEXT |  |
| `anonymous_voice` | BOOLEAN |  |
| `version_status` | TEXT |  |

## transmissions

Transmission state present / absent / unknown with its basis, raw chain and ordered members.

Primary key: `transmission_id`

| column | type | references |
|---|---|---|
| `transmission_id` | TEXT |  |
| `revision_id` | TEXT | records.revision_id |
| `record_id` | TEXT |  |
| `occurrence_id` | TEXT |  |
| `state` | TEXT |  |
| `basis` | TEXT |  |
| `raw_chain` | JSON |  |
| `chain_terminus` | JSON |  |
| `members` | JSON |  |
| `chain_order` | TEXT |  |
| `unresolved_members` | INTEGER |  |
| `holder_attribution_id` | TEXT |  |
| `holder_person_id` | TEXT | persons.person_id |
| `reporter_attribution_id` | TEXT |  |
| `reporter_person_id` | TEXT | persons.person_id |
| `version_status` | TEXT |  |

## conditions

Recorded circumstances. An empty producer list is not a claim of 'unconditional'; see records.conditions_state.

Primary key: `condition_id`

| column | type | references |
|---|---|---|
| `condition_id` | TEXT |  |
| `revision_id` | TEXT | records.revision_id |
| `record_id` | TEXT |  |
| `ordinal` | INTEGER |  |
| `text` | TEXT |  |
| `qualification_state` | TEXT |  |
| `supplied_by` | TEXT |  |
| `origin` | TEXT |  |
| `evidence_basis` | TEXT |  |

## detached_assertions

Detached assertion to legacy logical edge and producer manifest disposition.

Primary key: `relation_id`

| column | type | references |
|---|---|---|
| `relation_id` | TEXT | relations.relation_id |
| `logical_id` | TEXT |  |
| `filename` | TEXT |  |
| `manifest_sha256` | TEXT |  |
| `disposition` | TEXT |  |

## relations

Embedded, standalone and detached argument links in one directed table.

Primary key: `relation_id`

| column | type | references |
|---|---|---|
| `relation_id` | TEXT |  |
| `src_record_id` | TEXT |  |
| `tgt_record_id` | TEXT |  |
| `src_native` | TEXT |  |
| `tgt_native` | TEXT |  |
| `type` | TEXT |  |
| `type_raw` | TEXT |  |
| `derivation` | TEXT |  |
| `owner_revision_id` | TEXT |  |
| `family` | TEXT |  |
| `artifact_id` | TEXT | artifacts.artifact_id |
| `evidence` | JSON |  |
| `endpoint_state` | TEXT |  |
| `version_status` | TEXT |  |
| `review_state` | TEXT |  |
| `note` | TEXT |  |
| `native_id` | TEXT |  |
| `explicitness` | TEXT |  |

## persons

Resolved names, schools, voices and commentators, by category.

Primary key: `person_id`

| column | type | references |
|---|---|---|
| `person_id` | TEXT |  |
| `canonical_name` | TEXT |  |
| `category` | TEXT |  |
| `homonym_note` | TEXT |  |
| `identity_basis` | TEXT |  |
| `historically_disambiguated` | BOOLEAN |  |
| `mentions` | INTEGER |  |

## person_aliases

Every raw surface with its resolution outcome.

Primary key: none

| column | type | references |
|---|---|---|
| `person_id` | TEXT | persons.person_id |
| `surface` | TEXT |  |
| `identity_state` | TEXT |  |
| `identity_category` | TEXT |  |
| `candidates` | JSON |  |
| `mentions` | INTEGER |  |

## aliases

Producer IDs mapped to global IDs. Not unique without namespace, tractate and batch.

Primary key: none

| column | type | references |
|---|---|---|
| `object_type` | TEXT |  |
| `object_id` | TEXT |  |
| `namespace` | TEXT |  |
| `tractate` | TEXT |  |
| `producer_batch` | TEXT |  |
| `native_id` | TEXT |  |

## review_events

Reviews, audits and replay checks with their scope. None grants admission.

Primary key: `review_event_id`

| column | type | references |
|---|---|---|
| `review_event_id` | TEXT |  |
| `scope_type` | TEXT |  |
| `scope_id` | TEXT |  |
| `artifact_id` | TEXT | artifacts.artifact_id |
| `reviewer` | TEXT |  |
| `verdict` | TEXT |  |
| `detail` | JSON |  |
| `blind` | BOOLEAN |  |
| `grants_admission` | BOOLEAN |  |

## patch_events

Patch application register: expected-before, observed-before, after, status.

Primary key: `patch_event_id`

| column | type | references |
|---|---|---|
| `patch_event_id` | TEXT |  |
| `namespace` | TEXT |  |
| `family` | TEXT |  |
| `tractate` | TEXT |  |
| `sequence` | INTEGER |  |
| `patch_artifact_id` | TEXT |  |
| `target_kind` | TEXT |  |
| `native_unit_id` | TEXT |  |
| `native_record_id` | TEXT |  |
| `expected_before_sha256` | TEXT |  |
| `observed_before_sha256` | TEXT |  |
| `after_sha256` | TEXT |  |
| `status` | TEXT |  |
| `reason` | TEXT |  |
| `expected_check` | TEXT |  |
| `detail` | JSON |  |
| `record_id` | TEXT |  |
| `occurrence_id` | TEXT |  |
| `result_revision_ids` | JSON |  |
| `results` | JSON |  |

## restrictions

Holds, quarantines and open questions, bound to their scope.

Primary key: `restriction_id`

| column | type | references |
|---|---|---|
| `restriction_id` | TEXT |  |
| `scope_type` | TEXT |  |
| `tractate` | TEXT |  |
| `scope_id` | TEXT |  |
| `source_ref` | TEXT |  |
| `kind` | TEXT |  |
| `binding_state` | TEXT |  |
| `text` | TEXT |  |
| `blocks_admission` | BOOLEAN |  |
| `artifact_id` | TEXT |  |
| `detail` | JSON |  |

## quality_flags

Producer-reported thin extraction, separated from confirmed omissions.

Primary key: `quality_flag_id`

| column | type | references |
|---|---|---|
| `quality_flag_id` | TEXT |  |
| `namespace` | TEXT |  |
| `tractate` | TEXT |  |
| `producer_batch` | TEXT |  |
| `occurrence_ids` | JSON |  |
| `segments` | INTEGER |  |
| `records_per_segment` | REAL |  |
| `text_ratio` | REAL |  |
| `flag_type` | TEXT |  |
| `confirmed_omission` | BOOLEAN |  |
| `revision_scope` | TEXT |  |
| `artifact_id` | TEXT | artifacts.artifact_id |
| `raw_row` | TEXT |  |

## pending_context

Effective canonical records that no structure interval covers.

Primary key: `record_id`

| column | type | references |
|---|---|---|
| `record_id` | TEXT |  |
| `tractate` | TEXT |  |
| `native_id` | TEXT |  |
| `reason` | TEXT |  |
| `coverage_credit` | INTEGER |  |
| `segment_ids` | JSON |  |

## coverage

Production state per source segment and layer.

Primary key: `segment_id`

| column | type | references |
|---|---|---|
| `segment_id` | TEXT | source_segments.segment_id |
| `tractate` | TEXT |  |
| `ref` | TEXT |  |
| `state` | TEXT |  |
| `canonical_state` | TEXT |  |
| `canonical_snapshot` | TEXT |  |
| `lane_occurrences` | JSON |  |
| `recovered_occurrences` | JSON |  |
| `effective_records` | INTEGER |  |
| `canonical_records` | INTEGER |  |
| `layer_state` | JSON |  |
| `admitted` | BOOLEAN |  |
| `ml_eligible` | BOOLEAN |  |
| `review_state` | TEXT |  |

## coverage_ledger

37-tractate totals reconciled by segment ID.

Primary key: `tractate`

| column | type | references |
|---|---|---|
| `tractate` | TEXT |  |
| `inventory` | INTEGER |  |
| `canonical_recorded` | INTEGER |  |
| `canonical_unqualified` | INTEGER |  |
| `provisional_lane` | INTEGER |  |
| `provisional_recovered_net` | INTEGER |  |
| `combined_represented` | INTEGER |  |
| `outside_current_artifacts` | INTEGER |  |
| `coverage_percent` | REAL |  |
| `full_artifact_coverage` | BOOLEAN |  |
| `lane_recovered_overlap` | INTEGER |  |
| `canonical_provisional_overlap` | INTEGER |  |
| `segments_with_effective_records` | INTEGER |  |
| `canonical_segments_without_effective_record` | INTEGER |  |
| `admitted` | BOOLEAN |  |
| `ml_eligible` | BOOLEAN |  |
| `holds` | JSON |  |

## lineage

Splits, merges and replacements where one-to-one identity is not asserted.

Primary key: `lineage_id`

| column | type | references |
|---|---|---|
| `lineage_id` | TEXT |  |
| `object_type` | TEXT |  |
| `namespace` | TEXT |  |
| `tractate` | TEXT |  |
| `native_id` | TEXT |  |
| `type` | TEXT |  |
| `predecessor` | JSON |  |
| `successors` | JSON |  |
| `artifact_id` | TEXT |  |
| `note` | TEXT |  |

## vocab_mappings

Every original enum value, its normalized value, and the rule used.

Primary key: none

| column | type | references |
|---|---|---|
| `dimension` | TEXT |  |
| `family` | TEXT |  |
| `raw` | TEXT |  |
| `normalized` | TEXT |  |
| `rule` | TEXT |  |
| `uses` | INTEGER |  |

## exclusions

Inputs catalogued but not imported, with reasons.

Primary key: `exclusion_id`

| column | type | references |
|---|---|---|
| `exclusion_id` | TEXT |  |
| `scope` | TEXT |  |
| `input_id` | TEXT |  |
| `path` | TEXT |  |
| `reason` | TEXT |  |
| `units` | INTEGER |  |
| `action` | TEXT |  |

## anomalies

Unexpected producer states found while importing.

Primary key: none

| column | type | references |
|---|---|---|
| `anomaly_id` | TEXT |  |
| `code` | TEXT |  |
| `detail` | JSON |  |

## segment_parallel_edges

Rare-wording matches across the whole source, annotated or not.

Primary key: `edge_id`

| column | type | references |
|---|---|---|
| `edge_id` | TEXT |  |
| `src_segment_id` | TEXT | source_segments.segment_id |
| `tgt_segment_id` | TEXT | source_segments.segment_id |
| `shared_rare_shingles` | INTEGER |  |
| `unique_anchor_words` | INTEGER |  |
| `local_repetition` | BOOLEAN |  |
| `sample_anchors` | JSON |  |
| `review_state` | TEXT |  |

## parallel_edges

Every retained occurrence pair with its evidence and use.

Primary key: `edge_id`

| column | type | references |
|---|---|---|
| `edge_id` | TEXT |  |
| `src_occurrence_id` | TEXT | occurrences.occurrence_id |
| `tgt_occurrence_id` | TEXT | occurrences.occurrence_id |
| `edge_type` | TEXT |  |
| `shared_rare_shingles` | INTEGER |  |
| `unique_anchor_words` | INTEGER |  |
| `shared_segments` | INTEGER |  |
| `evidence_segments` | JSON |  |
| `sample_anchors` | JSON |  |
| `used_in` | JSON |  |
| `review_state` | TEXT |  |

## thematic_edges

Mutual nearest neighbours by producer wording. Similarity only.

Primary key: `edge_id`

| column | type | references |
|---|---|---|
| `edge_id` | TEXT |  |
| `src_occurrence_id` | TEXT | occurrences.occurrence_id |
| `tgt_occurrence_id` | TEXT | occurrences.occurrence_id |
| `cosine` | REAL |  |
| `review_state` | TEXT |  |

## groups

text_reuse, thematic and leakage groups, singletons included.

Primary key: `group_id`

| column | type | references |
|---|---|---|
| `group_id` | TEXT |  |
| `group_type` | TEXT |  |
| `size` | INTEGER |  |
| `singleton` | BOOLEAN |  |
| `tractates` | JSON |  |
| `split` | TEXT |  |
| `review_state` | TEXT |  |

## group_memberships

Every occurrence's group of each type, with the frozen split on leakage groups.

Primary key: `group_id`, `occurrence_id`

| column | type | references |
|---|---|---|
| `group_id` | TEXT | groups.group_id |
| `group_type` | TEXT |  |
| `occurrence_id` | TEXT | occurrences.occurrence_id |
| `split` | TEXT |  |
| `weak_links_across_split` | INTEGER |  |

## scholar_counts

Record, occurrence and leakage-group counts kept apart.

Primary key: `person_id`, `role`, `record_kind`, `transmission_state`

| column | type | references |
|---|---|---|
| `person_id` | TEXT | persons.person_id |
| `role` | TEXT |  |
| `record_kind` | TEXT |  |
| `transmission_state` | TEXT |  |
| `records` | INTEGER |  |
| `occurrences` | INTEGER |  |
| `leakage_groups` | INTEGER |  |
| `tractates` | INTEGER |  |

## scholar_edges

Transmission, recorded argument links and co-occurrence between scholars.

Primary key: `edge_id`

| column | type | references |
|---|---|---|
| `edge_id` | TEXT |  |
| `src_person_id` | TEXT | persons.person_id |
| `tgt_person_id` | TEXT | persons.person_id |
| `edge_type` | TEXT |  |
| `records` | INTEGER |  |
| `occurrences` | INTEGER |  |
| `leakage_groups` | INTEGER |  |
| `sample_record_ids` | JSON |  |
| `review_state` | TEXT |  |
| `basis` | TEXT |  |

## decision_candidates

Candidate decision examples; learner_input and evaluator fields are separated.

Primary key: `example_id`

| column | type | references |
|---|---|---|
| `example_id` | TEXT |  |
| `problem_id` | TEXT |  |
| `occurrence_ids` | JSON |  |
| `tractate` | TEXT |  |
| `ref` | TEXT |  |
| `problem_basis` | JSON |  |
| `learner_input` | JSON |  |
| `evaluator` | JSON |  |
| `other_response_types` | JSON |  |
| `leakage_group` | TEXT |  |
| `split` | TEXT |  |
| `chronology` | TEXT |  |
| `eligible` | BOOLEAN |  |
| `exclusion_reasons` | JSON |  |

## enrichment_queue

Targeted repair work. Grants no production authority.

Primary key: `queue_id`

| column | type | references |
|---|---|---|
| `queue_id` | TEXT |  |
| `priority` | INTEGER |  |
| `kind` | TEXT |  |
| `scope_type` | TEXT |  |
| `scope_id` | TEXT |  |
| `tractate` | TEXT |  |
| `action` | TEXT |  |
| `detail` | JSON |  |
| `state` | TEXT |  |
| `authorizes_production` | BOOLEAN |  |

## repair_proposals

Source-checked, unapplied repairs with the exact target version.

Primary key: `proposal_id`

| column | type | references |
|---|---|---|
| `proposal_id` | TEXT |  |
| `record_id` | TEXT |  |
| `revision_id` | TEXT |  |
| `ref` | TEXT |  |
| `title` | TEXT |  |
| `finding` | TEXT |  |
| `proposed` | JSON |  |
| `source_quote` | TEXT |  |
| `supplied_by` | TEXT |  |
| `origin` | TEXT |  |
| `expected_content_sha256` | TEXT |  |
| `target_state` | TEXT |  |
| `state` | TEXT |  |
| `review_state` | TEXT |  |

