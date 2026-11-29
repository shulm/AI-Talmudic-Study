# Bavli rolling partial release — 20261129_01

**Partial required work remains.** This assembly records **11,819/81,793 source segments in each of eight required passes**, 1,300 more than the previous release; **69,974 remain per pass**. It includes **98,010 provisional records**, preserves **99,654 record versions**, and excludes **12 active records**: seven direct exact-version exclusions and five dependents. **0/37 tractates are fully admitted; supervised eligibility is zero.** Production counts are not scholarly certification.

## Exact contract and versions

The existing [active-run pointer](../../ACTIVE_RUN.json) and [run contract](../RUN_CONTRACT.json) remain authoritative. Frozen production commit: `15bba19d80273232b4554dfe507ceb37e97843a2`. This capture retains ledger revision6; coordinator revision7 reconciled checkpoints without ownership changes. Later revision8 transfers only Tamid within L03 to its replacement producer at epoch2; revision9 records Tamid207/207 extraction and transfers only Makkot to its bounded-correction producer at epoch4. The frozen capture still contains Tamid170/epoch1; later production is separate.

| Artifact | SHA-256 |
|---|---|
| Run contract | `6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174` |
| Schema | `43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa` |
| Protocol | `ee727cd4cb9f19f893a2d4f2232c7df0e9e323647d7336c6eae3edbc86b1ceb2` |
| Source manifest | `11997b5ed2c4e2faf84f625164e93f85084fc36c54ce8ba874644835ce071e9c` |
| [Input manifest](../integration_20261129_01/INPUT_MANIFEST.json) | `929a04089519b3ec66d6b5d26390abfff1085782a54fe9de0f75438687102b38` |
| [Policy manifest](../integration_20261129_01/POLICY_MANIFEST.json) | `eef41f97d62670f17fc41ede593397ea3ef190e5e3379e9c9e14538b60ac70a0` |
| [Output manifest](assembled_20261129_01/OUTPUT_MANIFEST.json) | `9596e1d8482586ab5c80bc37652954f3abcf503ecece222dd648ec451689a875` |
| Frozen review031 | `1fc5c4598d52bb1df5b9b0ec9892a42fa97f3009ef1c67a15d488cc403296b78` |
| Sharded assembler | `652f713b48488af820ee96fca931d148a2f8337a9dbce8578168e1024ea38189` |
| Unchanged base assembler | `86f934d738078b612418fc3cddcc95f63e7572310a6684d56d6dd4a1813e682c` |

All six lanes have verified local access to the pinned source at `F:/Sefaria-Export-master`; the [source-access audit](SOURCE_ACCESS_AUDIT_20261129.json) checks all37 tractates and81793 nonempty segments. [Packages and verification instructions](../../../bavli_source_access_v1/README.md) remain valid. Full corpus copies remain outside Git; remote transfers are not established.

| Lane | Captured segments per pass | Source denominator |
|---|---:|---:|
| L01 | 3,641 | 13,657 |
| L02 | 413 | 13,669 |
| L03 | 1,310 | 13,635 |
| L04 | 3,339 | 13,593 |
| L05 | 809 | 13,598 |
| L06 | 2,307 | 13,641 |

## Outputs, review and exclusions

The [normalized tables](assembled_20261129_01/tables/), [1,768 per-sugya exports](assembled_20261129_01/per_sugya/INDEX.json), [coverage matrix](assembled_20261129_01/coverage_matrix.json), qualification/history/uncertainty ledgers and [Hebrew reader](assembled_20261129_01/reader.html) preserve source occurrences and separate quotations from annotation. Per-sugya membership is contextual source overlap, not semantic equivalence or unique ownership. No identity merges or unsupported parallel families are inferred.

Format1.1 splits the118,738,329-byte history stream into three complete-record files. [JSONL_STREAMS.json](assembled_20261129_01/JSONL_STREAMS.json) gives ordered parts and the original logical-stream hash `6461b4e2956d7764b4d15c3f8fe747c351c6ab577f298f29e70baaa4302016bf`. Concatenate part bytes in listed order without reserializing. Other logical files retain their paths and bytes. The original format1.0 assembler and historical releases remain unchanged.

The frozen [review context](assembled_20261129_01/REVIEW_CONTEXT.json) retains2,278 declared source-reading cores and1,130 historical compared coordinates, with root/lane, probability/context and exact-version provenance separate. These are not acceptance of all records in this later capture. Every full-review/admission flag remains false.

All14 historical exact exclusion entries remain in [the policy](../integration_20261129_01/exclusions.json). Seven older L04 originals are now superseded; their historical exclusions remain preserved, with no automatic successor acceptance. Seven still-active Chullin/Chagigah defects plus five dependents are excluded. Missing relations/questions, unresolved answer-status semantics, reader-only graph/identity restrictions, shared translation errors, context limits and bounded-recheck scope remain explicit. Original failed judgments, withdrawn findings, delta-only versus full replay and validation/exposure chronology are retained.

[Later review evidence](LATER_REVIEW_EVIDENCE_20261129.json) records delivery032–034 and the new Tamid010 bounded recheck separately. MA132's interrupted helper earns zero credit; its fresh replacement completed10 source-only cores, with its later comparison finding targeted edge/identity repairs and retained reader uncertainty. Tamid010's two corrected findings passed a fresh NONBLIND bounded recheck. Later Tamid production reached207/207 across all8passes with37newsegments UNREVIEWED; this is outside the frozen capture. None of this changes the frozen policy or grants full admission.

No supervised dataset is exported. Family grouping, source overlaps, derivatives, input cutoffs and leakage through titles, summaries, rationales, continuations or retrieval must be checked before any task admission. Unknown pretraining exposure is separate. Optional enrichment and benchmark adapters do not block core completion.

## Verification and reconstruction

All37 source/schema/protocol/ownership and proposal-chain checks passed. Two independent assemblies produced **1,795 byte-identical files**, including1,794 manifest-listed files. The [build receipt](ASSEMBLY_BUILD_VALIDATION_20261129_01.json) verifies physical hashes and logical stream reconstruction. The [independent export audit](ASSEMBLY_EXPORT_AUDIT_20261129_01.json) checks all81793 coordinates, native/history correspondence, exclusion closure, zero dangling active dependencies, zero eligibility and every per-sugya membership. Six assembly/sharding tests passed. Integrity checks do not establish scholarly completeness.

From this release's committed code, reconstruct into a new external directory:

```powershell
python -X utf8 research/bavli_dataset_runs/verify_active_run.py
python -X utf8 research/bavli_integration_release_v1/assemble_sharded.py --input research/bavli_dataset_runs/run_20261125_01/integration_20261129_01 --output F:/Sefaria_QA/bavli_release_20261129_REBUILD_NEW --source-root F:/Sefaria-Export-master
```

Compare output-manifest and stream hashes above. Existing outputs must match exactly; do not overwrite another release or reset live jobs. Source edition/license metadata remains in SOURCE_LICENSES.json.

## Work resumed and exact remaining jobs

[Agent status](AGENT_PROGRESS_20261129.json), [production audit](PRODUCTION_PROGRESS_AUDIT_20261129.json), [PR readback](PR_PROGRESS_AUDIT_20261129.json) and [packaging recovery](PACKAGING_RECOVERY_20261129.json) preserve the observations. L02 completed repairs and L03 completed checkpoint artifacts were recovered and published; L05 received a blocker/resume packet because its repair is unsubmitted. All lane PRs and [integration PR30](https://github.com/shulm/AI-Talmudic-Study/pull/30) remain draft and unmerged. Several original workers stopped at usage limits; fresh available review/production workers have been used without new metered API spending.

[The remaining-work matrix](REMAINING_INTEGRATION_20261129_01.md) lists all37 jobs, missing counts, first missing references and resume constraints. Complete missing required passes and independent review before declaring core delivery. This is a useful partial release, not a final complete release candidate or a promise of unattended completion.
