# Original release readiness (historical)

See [the follow-up](../FOLLOWUP52.md) for the current snapshot. The checks and build comparisons below are historical producer reports.

Release `bavli_v1_eefbbe8b40e2`, 27 December 2026. Figures come from [frozen summary](FROZEN_SUMMARY.json). Tractate figures are in [frozen coverage](FROZEN_COVERAGE.md).

**In short.** The dataset is ready for exploration, retrieval and planning annotation work. It is not ready for statistical claims about scholars, or for training. No tractate is admitted, no text parallel has been reviewed, and a 43-record source check found a usable but imperfect level of role and transmission data.

## What was observed

### Coverage

| | Starting figure | This release |
|---|---:|---:|
| Source segments in the inventory | 81,793 | 81,793 |
| Canonical | 12,756 | 12,756 |
| Production lanes | 45,040 | 45,323 |
| Recovered, without overlap | 15,846 | 15,846 |
| Combined | 73,642 | 73,925 (90.38%) |
| Outside | 8,151 | 7,868 |
| Tractates fully represented | 25 of 37 | 25 of 37 |
| Admitted | 0 | 0 |

- The increase of 283 comprises 155 new Chullin coordinates and 128 previously published Megillah coordinates omitted by the earlier census.
- "Represented" means a producer processed the segment. 62,868 segments are cited by at least one effective record.
- Gaps: Sanhedrin 4,133 (expansion hold in force), Chullin 2,496 (C3 still in progress), Megillah 665, Pesachim 189, Berakhot 143, Horayot 110, Shabbat 32, and 20 each in Arakhin, Avodah Zarah, Bekhorot, Sotah and Taanit.
- Recovered waves also cover 2,427 segments that a lane covers. Both annotations are kept and coverage counts each segment once.

### Records by family

| Family | Effective | Superseded | Withdrawn or excluded |
|---|---:|---:|---:|
| `c1_compact` | 10,425 | 0 | 0 |
| `canonical` | 111,277 | 2,034 | 49 |
| `codex_fv2` | 37,131 | 2 | 0 |
| `gemini_jsonl_v1` | 25,804 | 68 | 0 |
| `recovered_c4_c5` | 14,904 | 1,962 | 92 |
| `recovered_waves` | 18,254 | 902 | 3 |
| **Total** | 217,795 | 4,968 | 144 |

Records are not opinions. The canonical family stores a claim, its attribution, its position and its utterance separately.

### Corrections

| Family | Applied | No content change | Replaced by a later file | Skipped by the producer | Unresolved |
|---|---:|---:|---:|---:|---:|
| `gemini_jsonl_v1` | 12 | 0 | 0 | 0 | 0 |
| `recovered_c4_c5` | 611 | 36 | 5 | 0 | 0 |
| `recovered_waves` | 932 | 11 | 2 | 2 | 0 |

- The table counts 1,555 applied operations. A separate 291 applied_via_producer_effective_view events import C5 corrected files without independent operation replay.
- Replayed output matches every hash the producers published: Pesachim C5 37 of 37 batches, Menachot C5 16 of 16, Niddah C4 21 of 21, Pesachim C4 37 of 37, and all 1,463 recovered C4 units.
- C3's review proposals are catalogued as artifacts. They are not imported as corrections because the lane has not applied them.

### Evidence

Every stored quote was found in the pinned source: 235,996 exactly, 75 exactly but more than once in the segment, and 552 after normalizing punctuation or markup. There were no mismatches.

### Regression results

| Defect | Result in this release |
|---|---|
| A. ID collisions | Global IDs are unique, and local IDs repeat safely across tractates |
| B. Transmission lost | Chullin 63a:17 is `present` with its chain. Unrecorded transmission is `unknown`, never `absent` |
| C. Roles merged | Speaker, reporter and quoted authority are never promoted to holder. Commentators are never primary holders |
| D. Missing scope | Chullin 48a:14–15 is unchanged. Three evidence-based repairs are proposed and not applied |
| E. Unit boundaries | Producer units keep their recorded open or closed edges and continuations |
| F. Correction replay | The Zevachim wave replays fully, with every patch in the register |
| G. Parallel exports | Every occurrence has a group of each type, singletons included, and all candidate edges are exported |

- Acceptance checks: 35 of 35 passed. Automated tests: 61 passed, 1 skipped (no real unit has the combination it tests).
- Two builds from the same pins, with different hash seeds, were identical in all 40 tables.
- After only the C3 pin was moved forward, all 12,804 earlier units and 222,817 earlier record states kept their IDs. No unit changed its split, and none were set aside as conflicts.
- One of those two builds ran in a fresh clone of the branch, so the committed files are enough for the full build.

### Source-based sample

This unblinded check did not measure omissions or estimate a corpus error rate. 43 records from 20 producer strata were read against their source segments ([details](../assessments/bounded_source_check_20261227.json)).

- 34 were supported. 9 were grounded in the text but had a defect that could mislead a use. None contradicted the text.
- The defects: views that the Gemara constructs for a scholar were recorded as his own statement (2), wrong text in a name field (2), narrator recorded as an unnamed "we expound" (1), a lost reporter (1), an omitted named school (1), merged question and answer (1), and an unclear paraphrase (1).
- **Limits.** The reader built this dataset and saw the annotations beside the text. Omissions were not looked for. The sample does not validate the corpus and gives no per-family error rate.
- The findings led to two new automatic flags and entries in the enrichment queue. The producer records were not changed.

## Readiness by application

| Use | State | What limits it |
|---|---|---|
| Source and record search | Ready | Hebrew is matched by word form, without stemming |
| Sugya recommender | Ready to explore | Results give reasons but have not been judged. Short sugyot get weak suggestions |
| Argument browsing | Ready to explore | 496 units went through an edge pass that recorded no relations; density differs by family |
| Scholar profiles | Ready to explore | Names are exact matches, not identified people. 57,911 of 71,972 transmission states are unknown |
| Agreement and disagreement | Candidates only | Relations are unreviewed and coverage is uneven. For Abaye and Rava there are 15 explicit dispute relations |
| Transmission network | Candidates only | Unknown is far more common than recorded, so missing links mean nothing |
| Clustering | Ready to explore | Text families and themes are automatic. None is a reviewed parallel |
| Individual decision modeling | Not ready | 5,029 candidates, 0 eligible. Prior independent audit and senior reviews exist, but there is no admission or task-qualified training set, and conditions are mostly unknown |
| Commentary integration | Structure ready | Attribution and origin fields exist. No commentary text was added |

The four decision controls (text only, scholar tendency, other scholars' matched histories, shuffled history) are implemented and tested on synthetic data only. They refuse ineligible records.

## Known limits

- The enrichment queue has 5,597 items. The largest kinds are unidentified names and quotes whose wording suggests an unrecorded transmitter.
- Producers flagged low extraction density in Menachot (1,697 segments), Bava Kamma (1,619 segments), Pesachim (1,387 segments), Berakhot (1,196 segments), Shabbat (917 segments).
- 11,755 newer canonical records were found in no producer branch. They are committed in `supplemental_inputs/` with their original snapshot hashes.
- The older export of 2,976 parallel groups is not reproduced. The corpus and thresholds changed, and that export dropped singletons and edges.
- Large leakage groups are expected. The largest has 1,324 units and is assigned to training.
- `INTEGRATION_20261202_01_POINTER.json` was not found in the repository, so nothing depends on it.

## Resources

About 3.5 minutes on an 8-core Windows 10 desktop with Python 3.12, without a GPU or paid services. JSONL and SQLite take about 1 GB each. Producer inputs can be bundled offline with `tools/bundle_archive.py`.

## Recommended next steps

1. **Independent review of a small gold set.** Choose units with explicit disputes and recorded conditions. This is the only route to admission and to a first training set.
2. **Transmission repair.** Work through the `transmission_unknown_marker` items, whose quotes already show the formula.
3. **Judge parallels.** Review the strongest text families first, which would give the recommender its first relevance labels.
4. **Coverage.** Let C3 finish Chullin. Sanhedrin needs a decision about its hold, which this work does not make.
