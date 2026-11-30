# Prospective admission gateway 2.0

`admission.py` is an opt-in, prospective validator. It does not modify the pinned
runner, historical proposals, immutable run contract, or production jobs. It
creates no real admission receipts. The release exporter must remain unadmitted
unless the integration authority supplies a separately verified context and an
actual receipt that passes this gateway. The production hold remains in force.

## API

`check_prerequisites(coverage, source_ids)` takes native coverage rows and source
IDs. It returns completed coordinate sets, their intersection, missing source
coordinates, and reconciliation coordinates lacking any of the preceding seven
passes. Duplicate cells and foreign coordinates are rejected. Equal pass counts
are never used as evidence of equal sets. This is a mechanical prerequisite gate,
not a source-omission or scholarly validator.

`validate_admission(receipt, context, evidence_root)` returns separate
`extraction_complete`, `review`, `core_admitted`, `human_certified`, and
`ml_eligible` values, plus fail-closed errors. A missing receipt stays unadmitted.
Human certification and ML eligibility are always false; separate future task
adapters and human attestations must handle those claims.

## Trust boundary

The integrator, not the admission claimant, constructs `context` from verified
frozen inputs. It contains:

- `job_id`, `source_sha256`, `snapshot_sha256`, `schema_sha256`,
  `protocol_sha256`, `production_commit`, native `coverage`, and exact
  `source_segments` mapping IDs to pinned text (in memory; do not commit corpus).
- `admission_hold` (missing means held), `adoption_authority`,
  `compatibility_sha256`, `policy_sha256`, `plan_sha256`.
- `approved_evidence_sha256`: independently accepted artifact inventory. It must
  never be filled merely by copying hashes from a candidate receipt.
- `restrictions_sha256` and exact `restrictions` entries; `record_hashes` and
  `record_source_ids` maps with identical key sets, including all active records
  in the snapshot. Record scopes must reflect actual source evidence.
- `pending_context_keys`: exact active records without established placement.

Hashes establish artifact identity, not independent provenance or scholarly
truth. The authority must verify observed session evidence and policy adoption.
An attacker who controls the trusted context controls the trust root; this tool
is not a signature system. Do not call its result expert certification.

Every evidence reference is `{path, sha256}` relative to `evidence_root`. The
validator checks bytes, approved inventory membership, safe resolved paths, and
artifact kind. The synthetic tests contain a complete minimal schema example;
they explicitly contain artificial evidence and are never production receipts.

## Receipt and evidence contracts

The receipt binds version `prospective-admission-2.0`, job/source/snapshot/schema/
protocol hashes, and `coverage_sha256` using `digest(context['coverage'])`.
It references:

1. `compatibility`: `prospective_compatibility`, adopted by the pinned authority,
   matching gateway/schema/protocol/production pins, with
   `historical_replay_policy: preserve_pinned_v1`. This is a required prospective
   adoption artifact, not authorization to rewrite historical replay.
2. `policy`: `completion_policy`, authority/job/source/plan binding, and exact
   `permitted_restrictions` / `permitted_pending_context` mappings. Each allowed
   pending key needs an explicit rationale. Each restriction needs an authorized
   disposition and rationale. The gateway does not invent a new review policy.
3. `plan`: `source_review_plan`, source/job binding, explicit probability,
   endpoint, risk, and required coordinate lists. Required coordinates must equal
   the deduplicated union. Mode is `sampled` or `census`; a census must cover all
   source coordinates. Additional risk readings do not inflate plan completion.
4. `readings`: pairs of `source_only_reading` and `observed_exposure` references.
   Exact source spans must support every credited core. The exposure must bind
   reader/session/input, source-and-protocol-only inputs, no producer exposure
   before freeze, and independently approved `session_input_observation` artifacts.
5. `comparisons`: `exact_version_comparison` artifacts against this exact snapshot
   and validated reading. Separate reader/comparator identities and ordered
   freeze/start/finish times are required. Every active record whose source scope
   intersects the comparison cores must have an exact-hash check with source
   quotes and assessment. Every compared core must have source-based omission
   checks. Reading and comparison completion use actual plan intersections.
6. `restrictions`: `applicable_restrictions`, exact snapshot and complete context
   inventory. Stale/unmatched subjects fail this job's admission. Producer record
   hashes must match. A `resolved_bounded` restriction additionally requires an
   `exact_correction_recheck` and current hashes of every affected dependency.
   Allowed subject types are producer record, reader record, source span and open
   tail; reader errors remain separate from producer defects.
7. `omission_evidence`: `source_omission_pass`, source/snapshot binding, with one
   cell per completed `none_found_after_pass` or `not_applicable` coverage cell.
   Each references approved `source_pass_observation` evidence with exact source
   quote offsets, observer, observed features, and limitations. A coverage
   rationale alone is not evidence. Mechanical quote checks do not certify the
   observer's scholarly conclusion.

Existing differently shaped review artifacts require an explicit, versioned
adapter or adjudication receipt preserving the originals. Do not rewrite old
receipts to make this prospective schema pass. Source-only work may remain usable
after annotation changes if source and scope match; comparison artifacts must
bind the current snapshot. This conservative gateway intentionally does not
silently transfer a bounded closure to changed records.

## Export integration

`successor.py` accepts optional `--admission-bundle PATH` and
`--admission-bundle-sha256 HASH`. The hash must come from the adoption authority,
not be trusted simply because the bundle supplied it. Omitting both keeps zero
admissions. A receipt embedded in the restriction overlay is rejected.

The JSON bundle has `format_version: "2.0"`, `base_output_manifest_sha256`, and a
`jobs` list. Each entry supplies `job_id`, hash-bound `context`, `receipt`, and
`snapshot` references relative to the bundle directory, plus `evidence_root`
within that directory. All references use `{path, sha256}`. The context also
needs `source_manifest_sha256`, `contract_sha256`, and sorted
`release_restriction_ids`. Each context restriction also binds
`release_restriction_id` and `release_restriction_sha256` (SHA-256 of the canonical
JSON-with-newline release restriction row). The adapter compares the context to the frozen base,
hashes the actual snapshot bytes and checks its coverage, verifies all source
text against per-coordinate hashes, derives record hashes/scopes from release
tables, verifies pending keys, and rejects unknown/stale jobs, exclusions,
partial overlays, and blocking restrictions. The tests exercise an actually
accepted synthetic bundle and rejected unknown/stale/unauthorized bundles.

Only successful gateway results contribute to `full_tractates_admitted` in the
new manifest and `CORE_ADMISSIONS.json`; task eligibility remains zero. The
manifest pins admission gateway code and authority bundle hashes. Frozen base
tables and historical coverage matrices remain byte-preserved observations;
the additive core-admission output is the current prospective decision. Context
containing source text stays external; do not commit complete source copies.

## Nonproducer restriction subjects

The overlay can supply `subject_registry` entries with `subject_id`,
`subject_type` (`reader_record`, `source_span`, or `open_tail`), `job_id`, an
`evidence: {path, sha256}` reference listed in `evidence_files`, `json_pointer`,
and `subject_sha256`. The pointer uses JSON Pointer escaping and resolves against
the actual verified JSON evidence artifact. The subject hash is the SHA-256 of
the selected object serialized using `successor.encoded` (sorted compact JSON,
UTF-8, trailing newline). A present subject-native job ID is checked; a present
`id`/`record_id` is checked against the restriction's `native_record_id`.

Nonproducer restrictions bind `subject_id` and `subject_sha256`, and cannot
masquerade as a producer `corpus_key`. An exact reader error remains a reader
error with its task consequence. It blocks core admission only when explicitly
marked `blocks_core_admission`, rather than merely because it is a nonproducer
subject. Unmatched/stale subjects remain visible and block the affected claim.
Producer bounded-correction closures must still target producer records and
cannot be applied to reader subjects. All nonproducer restrictions are exported
in `views/subject_restrictions.jsonl`; original evidence stays preserved.

## Verification

From repository root:

```
python -X utf8 -m unittest discover -s research/bavli_integration_release_v2 -p test_admission.py -v
```

Tests exercise an explicitly synthetic policy-qualified receipt, missing and
boolean-only evidence, reconciliation-only completion, equal-count/different-set
coverage, stale versions, incomplete review, absent existing-record checks,
omission rationales without source evidence, holds, provenance gaps, tampered
artifacts, path traversal, and pending placements without policy. No passing test
admits any actual tractate.
