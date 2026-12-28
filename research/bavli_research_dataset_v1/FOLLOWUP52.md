# V1.1 research snapshot • 28 December 2026

[Issue 52](https://github.com/shulm/AI-Talmudic-Study/issues/52) follows [PR 51](https://github.com/shulm/AI-Talmudic-Study/pull/51) at 9be81fd79d24227b535b13ad81a3fce828bf7bf4. The parent remains unchanged. [Historical readiness](reports/READINESS.md) and [current summary](reports/RELEASE_SUMMARY.json) have different pins.

| External release | Represented | Effective records | Effective relations | Weak cross-split candidates |
|---|---:|---:|---:|---:|
| bavli_v1_eefbbe8b40e2 frozen | 73,925 | 217,795 | 91,850 | 3,834 |
| bavli_v1_634a92f3b836 engineering, original pins | 73,925 | 217,795 | 91,851 | 3,834 |
| bavli_v1_c3925a513961 refreshed | 74,293 | 218,596 | 92,085 | 3,869 |

Of 81,793 coordinates, 7,500 remain outside artifacts. 25/37 have whole artifact coverage. All three retain 5,112 historical records, prior independent reviews and holds including Sanhedrin. Zero admitted, zero eligible training examples. The new 5,063 candidates do not qualify for training. There are 1,555 applied corrections and 291 separate producer-effective-view events without operation-level replay. The original unblinded 43-record assessment found nine defects and did not measure omissions.

**Checkpoint reconciliation.** The older 73,642 to 73,925 increase included 155 Chullin coordinates plus 128 previously published Megillah coordinates missed in the census. At 2a6d28e9 Chullin had 2,091 provisional coordinates, implying 74,287 overall. Of the 17 inputs only C3 had advanced from the original pins at refresh. At 6e8ca3d26d7db69dd1dc1479f116250c371600f4 it had 2,097 through 80a:10, next 80a:11. The separate one-time refresh matches that published checkpoint, adding 368 coordinates and 801 effective records. No producer assignment changed.

**Set accounting.** The [reconciliation](reports/DELTA52.json) compares segment ID sets. Frozen and engineering have 62,842 in both sets, 11,083 processed only, 26 cited only and 7,842 in neither. Refresh has 63,210 in both, 11,083 processed only, 26 cited only and 7,474 in neither. A citation can be contextual. An uncited segment requires inspection before inferring omission.

**Link migration.** All 323 prior detached rows map to assertion IDs in the reconciliation. One additional effective assertion survived, out of 94,125 original relations across all states. All 105 active C4 manifest entries resolved, zero excluded or unresolved. For Avodah Zarah 29b:5, occurrence occ_f8e5c560e5f87590411d, argument returned one embedded link before and one embedded plus one detached after. The linked-response boolean was already true. Logical rel_52c9c35723a8144da3c6 retains historical assert_60ae87afd726eb2c1657 and effective v002 assert_a5fff4520afa7b85f892. See [mapping rules](schema/MAPPINGS.md).

**Queries.** A repeated native unit ID yields ambiguous_native_unit_id with candidate IDs and scopes. Retry with a global ID. References select a primary unit first and expose alternatives. Position and pair views default to inclusive holder, holder_or_speaker and speaker. Use --strict-holder for holder alone on both endpoints. Summary lists all recorded roles by default and suppresses the aggregate network in strict mode. Transmitted is chain membership and refuses strict mode. The leakage_groups counter replaces unique_problems. Split v2 retains v1 assignments where compatible. Conflicts are excluded, and groups reaching 500 with a held-out assignment are oversized_excluded. Neither exclusion arose in the refresh. Deterministic grouping cannot guarantee semantic independence.

## Reference pilot source_first_52_v1

Two fresh, separate AI sessions read the same 60 frozen source windows without production labels or commentary. Original private readings were hash-locked before comparison. Access separation was by instructions and separate directories on a shared host. See [sampling and replay disclosure](reference/SAMPLING.md), [locks and results](reference/REFERENCE.json), [derived readings](reference/readings.json), [AI adjudications](reference/adjudication.json) and [proposals](reference/repairs.json). No human validation. Public quote pointers use all exact plain-text start offsets, lengths and digests. Private files retain exact quotations.

| Group | Selected and paired | Boundary decisions | Other decisions | Proposed repairs |
|---|---:|---:|---:|---:|
| Probability | 36 | 18 | 2 | 6 |
| Risk | 12 | 8 | 1 | 3 |
| Source controls | 12 | 8 | 1 | 1 |

A recorded 383 statements and 318 relations, B recorded 296 and 190, including context. Both supplied all 60 readings. All 1,187 evidence anchors matched. The adjudication unit was focal meaning and local window extent. The 34 unequal reference endpoints and four additional disagreements involve 38 distinct cases. Other segmentation, paraphrases, optional context and different conventions for including the holder in a chain remain in both readings. No claim of complete clause-level consensus.

The comparator preserves all competing quote matches to 262 directly citing records. It flags possible omissions, unsupported additions, roles, chains, scope, status, boundaries and directed links. Literal differences across languages and whole-segment quotations produce false positives. Flags are triage only. Of seven foci without direct citations, three were outside artifacts. Inspection of neighboring unit records supports three local additions (W019, W046, W056). W032 has a summary and needs finer review. No unsupported addition or directional reversal was established. W024 uses different proposition boundaries and W058 reverses presentation order of anonymous alternatives. Neither warrants automatic inversion. See [judgments](reference/judgments.json).

Other proposals cover four attribution or transmission issues, two argument-stage issues and one condition. Record proposals bind frozen content hashes. Additions bind the frozen occurrence row. All ten require producer review and fresh precondition checks before any replay. Zero accepted or applied. Do not pool groups, infer corpus error rates or use as a benchmark. Of 203 incident weak links, seven were examined and 196 still need semantic review. The transmission-marker queue remains targeted enrichment.

## Reproduce from this directory in PowerShell

Use fresh paths. Full releases and source-bearing packets stay outside Git. The original database remains at its old path. Archived releases use their IDs under F:/Talmud_Workspace/releases. The local pointer is BAVLI_V1_CURRENT.json.

```powershell
git fetch origin
python -m pip install -r requirements52.txt
$root='F:/Talmud_Workspace/releases'
$frozen="$root/bavli_v1_eefbbe8b40e2"
$env:BAVLI_REFERENCE_DB="$frozen/bavli_v1.sqlite"
python build_release.py --manifest inputs.json --output "$root/eng_replay"
python build_release.py --manifest inputs52.json --output "$root/new_replay"
python tools/reconcile52.py $frozen "$root/eng_replay" "$root/new_replay"
$env:BAVLI_RELEASE="$root/new_replay"
python -m pytest -q -rs
python query.py --db "$env:BAVLI_RELEASE/bavli_v1.sqlite" argument c001_u01
python query.py --db "$env:BAVLI_RELEASE/bavli_v1.sqlite" pair אביי רבא --view disputes --strict-holder
python reference/sample.py $env:BAVLI_REFERENCE_DB F:/Talmud_Workspace/ref52_new
```

Use the reviewer prompt below separately for each new folder. For an exact comparison replay, instead copy the original sealed answers.json and answers.sha256 into the corresponding new reviewer folders. Run python reference/compare.py F:/Talmud_Workspace/ref52_new and python reference/publish.py F:/Talmud_Workspace/ref52_new. Comparison reports pending when a lock is missing. Publishing requires the original locks. A fresh review needs a new reference version. Comparison never overwrites an existing private report.

> Read only your assigned source folder. Work through W001–W060 from cases.json, expand from source.json as needed and fill blank.json as answers.json. Record every focal clause and relevant context, literal evidence, independent roles, ordered chains, options, scope, exceptions, argument status, directed links with local IDs and uncertainty. Keep commentary empty for this base-only run. Do not inspect any other files or sessions. Validate exact quotations and endpoints. Seal the final bytes by writing the SHA-256 hex digest to answers.sha256.

## Verification and costs

Both new versions passed 36/36 internal checks and 79 tests each. One test per run skipped because no actual unit combined an explicitly empty edge pass with embedded relations. JSONL digests and SQLite/Parquet row counts checked for 40 frozen and 41 tables in each new release. Python 3.12.4, SQLite 3.45.3, Windows 10 x64. Final suites took 13.78 and 13.60 seconds. The original-pin build reached JSONL at 214.5 seconds, then failed exporting the now-empty anomalies table. After declaring columns, recovery from those verified JSONL files including archiving took 111.1 seconds (engineering BUILD_LOG covers recovery only). The refresh completed end to end in 285.5 seconds. The exact failed export duration, total agent-hours, tokens and aggregate CPU cost are unknown. No paid API calls. The first sampling replay and a Windows newline check failed, then passed with frozen priorities and LF-normalized public file digests. No independent duplicate full rebuild is claimed.
