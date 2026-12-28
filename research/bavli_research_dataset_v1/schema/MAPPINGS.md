# Schema 1.1.0: concepts and mappings

Field-by-field reference: [SCHEMA.md](SCHEMA.md) (generated). This page explains how producer formats become the unified core.

## Identity

| ID | Built from | Changes when |
|---|---|---|
| `occurrence_id` | namespace, tractate, producer batch, producer unit key | never, for the same producer unit |
| `record_id` | occurrence (or canonical tractate corpus) and producer record ID | never, for the same producer record |
| `revision_id` | record ID and the content of that state | any content change |

- JSONL line numbers and traversal order are never part of an ID. Gemini units without `unit_id` use their ordered source range.
- Recovered C4 and C5 atoms have no producer IDs. Their key is a fingerprint of the segment and quote at first appearance. Corrections are aligned to that key; when alignment is not certain, `lineage` lists predecessors and successors and no one-to-one identity is claimed.
- Canonical supersession of one record by one record in the same layer is a new revision. Splits, merges and layer changes are `lineage` rows.

## Families

| Family | Input | Notes |
|---|---|---|
| `canonical` | PR 30 release and the pinned census delta | A claim, its attribution, its position and its utterance are separate records. Do not add them up as separate opinions. |
| `c1_compact`, `codex_fv2` | compact chunks and `compact_ir.json` | Same adapter. Edge atoms become relation records as well as rows in `relations`. |
| `gemini_jsonl_v1` | provisional JSONL, `_v1` history, senior overlays | Overlays are applied only when the full expected-before record matches. |
| `recovered_waves` | IR files and their correction chains | Replayed in the order each worker documented. |
| `recovered_c4_c5` | original passages, annotations, additions, effective views, crosslinks | C5 corrections were applied through the producer's effective files. |

## Dimensions kept apart

`kind`, `origin`, `argument_status`, `annotation_state`, `review_state`, `version_status`, `analysis_role`, and eligibility (`admitted`, `ml_eligible`) are independent columns. `provisional` is an annotation state, so it maps to `argument_status = not_stated`.

**Argument status.** Exact values map directly. For free text, only the clause before the first `;`, `,` or `.` is read, because producers put caveats after it. Canonical `answer_set_status` says how complete the recorded answers are, so it is not treated as an argument status. Anything else is `unmapped`.

**Relations.** 100+ producer types map to a short list; `type_raw` is always kept. `linked_response` covers producer links that say only "responds or supports". `has_response` runs from the question to the answer; `answers` runs from the answer to the question.

**Roles.** `holder`, `holder_candidate`, `holder_or_speaker`, `speaker`, `reporter`, `transmitter`, `quoted_authority`, `questioner`, `answerer`, `addressee`, `anonymous_voice`, `collective`, `commentator`, `unresolved_role`.

## Transmission

| State | Basis | Meaning |
|---|---|---|
| present | `producer_transmitter_or_chain` | A transmitter was recorded, whether or not the name was identified |
| absent | `producer_field_explicit_null`, `producer_chain_contains_only_the_authority` | The producer said there is none |
| unknown | `not_recorded_and_no_marker_in_quote` | Nothing recorded |
| unknown | `transmission_marker_in_quote_without_producer_chain` | The quote has a formula such as "X in the name of" the holder |
| unknown | `another_named_speaker_opens_the_quote` | An explicit null conflicts with a different named speaker at the start of the quote |
| unknown | `named_reporter_differs_from_holder_without_chain` | A named reporter exists but no chain |

`members` are ordered from the outermost reporter inward. `chain_terminus` is the authority that ends a canonical chain.

## Conditions

`conditions_state`: `recorded`, `unknown_empty_field`, `not_extracted`, `not_applicable`. No producer recorded a reviewed absence, so that state does not occur in this release.

## Quote matching

`exact_offsets`: the producer's offsets match. `exact_unique`: found once. `exact_repeated`: found more than once, first offset stored. `normalized_match`: same letters, different punctuation or markup, so no offset is stored.

## Decision candidates

`learner_input` holds the question, its conditions and the masked alternatives. Everything about the target scholar is in `evaluator`. This follows the learner and evaluator boundary in `research/decision_functions_2026-11-24/`. The raw source text is not in the learner input because it contains the answer.

## Detached assertions in 1.1

For detached files only, the assertion ID hashes the former logical relation ID and the commit/path artifact ID. Distinct producer files survive even with identical endpoints. Use reports/DELTA52.json for the old-to-new ID mapping including recovered waves. For C4 use detached_assertions.logical_id to follow revisions. Manifest entries are verified against raw Git bytes or the equivalent producer CRLF bytes. Missing entries fail acceptance. Unresolved and moved endpoints are excluded with explicit dispositions. A manifest selection takes precedence over filename sort. Files outside that manifest retain their version-order policy. The link artifact carries provenance. Join each endpoint to effective_records and record_evidence to inspect quoted text. An empty link evidence array means the producer supplied no separate quotation.
