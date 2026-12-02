# Frozen partial Bavli release — 2026-12-02

This is a reviewable partial dataset at **ledger 29 / review delivery 049**. It contains 99,814 included records (99,264 contextual and 550 pending context), 101,605 historical versions, 49 exclusions and 1,816 sugya exports. Declared extraction coverage is 11,956 of 81,793 source segments in each of eight layers. **Zero tractates are admitted; zero records are eligible for supervised tasks.** Coverage completion, independent review and disposition work remain. Later ledger 30 and later review deliveries are outside this frozen cutoff.

The immutable sibling directory `assembled_20261202_01` contains 3,461 files. Its `OUTPUT_MANIFEST.json` SHA-256 is `dc5a9bdff3a6028b85e2db129c23e375c2c0cd00eaabd2898189d0bae45d42af`. This review directory is intentionally outside that artifact manifest. Two isolated base builds and two isolated successor builds produced identical paths, lengths and SHA-256 hashes. Read the included independent review and deterministic receipts; technical verification does not grant scholarly review credit.

The original 114 restrictions and 21 typed reader subjects remain. Of the restriction bindings, 30 match exactly and 84 remain unmatched or stale and visibly blocked. Supersession does not clear a finding. The 49 exclusions include conservative quarantine of descendants pending disposition; this does not assert that every excluded corrected record is false. New review evidence is preserved without pretending that every finding has already received a typed adjudication. Native uncertainty, historical records and source occurrences remain available. No entity identity merges or benchmark eligibility are implied.

## Source access and reconstruction

Obtain an authorized exact Sefaria export outside Git. The historical local root is `F:/Sefaria-Export-master`. The included `source_manifest.json` identifies all 37 original source JSON paths, schema paths and their exact byte hashes. Its approved SHA-256 is `11997b5ed2c4e2faf84f625164e93f85084fc36c54ce8ba874644835ce071e9c`. A current download is not a substitute unless its hashes match. Full corpus/source JSON copies are not bundled. `SOURCE_LICENSES.json` retains edition attribution, CC-BY-SA metadata and source/version notes.

From the repository root, verify the external source and every coordinate:

```powershell
python -X utf8 research/bavli_dataset_runs/run_20261125_01/releases/assembled_20261202_01_review/verify_source_reconstruction.py --source-root F:/Sefaria-Export-master --release research/bavli_dataset_runs/run_20261125_01/releases/assembled_20261202_01
```

For a source row, use its `job_id` to select the source hash from `SOURCE_LICENSES.json`, find that edition in the pinned manifest, then read `text[source_index[0]][source_index[1]]`. Its UTF-8 SHA-256 must equal `text_sha256`. Keep exact source text separate from extracted titles, claims and interpretations. Limited source quotes in research records are evidence, not a replacement corpus.

## Rebuild and resume

The exact 37-job capture remains external at `F:/Sefaria_QA/integration_capture_ledger29_review048_20261202`; its legacy name says review048, but its adopted policy explicitly binds review049. Included input and policy manifests pin every required file. The public artifact alone does not contain all native proposal inputs; obtain this exact frozen capture and verified external source for a full rebuild, rather than substituting live producer snapshots.

Run from the integration checkout into new, empty external destinations:

```powershell
python -X utf8 research/bavli_integration_release_v1/assemble_sharded.py --input F:/Sefaria_QA/integration_capture_ledger29_review048_20261202 --output F:/Sefaria_QA/NEW_BASE --source-root F:/Sefaria-Export-master
python -X utf8 research/bavli_integration_release_v2_1_1/successor.py --base F:/Sefaria_QA/NEW_BASE --overlay F:/Sefaria_QA/rolling_assembly_ledger29_review048_20261202/overlay/OVERLAY.json --output F:/Sefaria_QA/NEW_SUCCESSOR
```

First verify code hashes in `OUTPUT_MANIFEST.json` and input/policy hashes. The reconstructed base manifest must equal `1b5bdffc9ab070b4af3c57a810643c6663b3b09d30cf26c6427fbfca189a4e82`; the overlay must equal `0a90b3da1cfb7343754840d623f0298fd713ac7139d4fe66aaaa33bf038120a6`. Do not pass an admission bundle. Compare every resulting file with the immutable output manifest. The included source-verification helper only verifies source reconstruction; it does not rebuild the producer history.

Continue per-tractate incomplete layers and independent review through the current authoritative ownership ledger, not the historical captured owners. Retain unresolved restrictions until exact successor evidence and authorized disposition justify changes. Tamid actual gate attempt 002 remains unadmitted at the observed-exposure artifact-kind check; its four provenance and nine chronology requirements remain, and later gate stages were not evaluated. Preserve initial judgments and supported uncertainty. Before any supervised export, separately establish family grouping, overlap/derivative controls, input cutoffs and leakage checks. Optional enrichment does not replace missing core work.

Publication: only these two new release directories are intended for staging after coordinator inspection. Preserve previous releases and keep PRs draft and unmerged. No full source corpora, credentials, environment files or caches belong in Git.
