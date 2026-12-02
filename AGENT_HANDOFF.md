> **2026-12-02 current resume state (ledger37/review062):** Read [CURRENT_PROGRESS_001.json](research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/coordinator_ledger37/CURRENT_PROGRESS_001.json). Live production 12,156/81,793 per pass; 69,637 remaining. Imported review: 2,826 source coordinates and 1,687 reported comparisons. Frozen release remains ledger29/review049; zero full admissions. Earlier text is preserved.

> **2026-12-02 current resume state (ledger33):** Read [CURRENT_PROGRESS_001.json](research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/coordinator_ledger33/CURRENT_PROGRESS_001.json). Live production12036/pass; published partial release remains ledger29/review049. Imported review054 and later pending work are distinct. Prior text below is preserved.

> **2026-12-02 current integration state:** Read [CURRENT_PROGRESS_001.json](research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/coordinator_ledger30/CURRENT_PROGRESS_001.json) before resuming. Ledger30:11,976 per pass; imported review050. Later review and ledger29 assembly remain pending as recorded. Earlier text below is preserved.

# Research handoff — updated 2026-11-24

## Audit continuation — 2026-12-01

**2026-12-01 current update:** Ledger 25 records 11,916 of 81,793 segments in each required pass; 69,877 remain. All 37 owner/checkpoint pairs match the canonical stores. Eight tractates have bounded published corrections. Horayot adds 20 source segments; its repaired checkpoint is `6198b17a`. Tamid, Chagigah and Horayot passed independent checks of their actual accepted versions, with all qualifications retained. [Prospective admission 2.1.1](research/bavli_dataset_runs/run_20261125_01/PROSPECTIVE_ENGINEERING_CONTRACT_20261201_03.json) passed 46 tests and independent adversarial checks. There are zero full admissions or supervised-eligible tractates. Review 046 is imported separately: 2,525 source readings, 1,401 mapped comparisons and six unmapped historical comparison credits. The original release at ledger 12/review 039 remains unchanged. See [all 37 remaining jobs](research/bavli_dataset_runs/run_20261125_01/releases/LIVE_REMAINING_20261201_LEDGER25.md) and [audit evidence and qualified dispositions](research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261201/). Earlier dated states below are historical.

## Rolling Bavli integration — 2026-11-30

Continue from [the new partial release](research/bavli_dataset_runs/run_20261125_01/releases/INTEGRATION_20261130_01.md), its immutable manifests and [37-job remaining-work matrix](research/bavli_dataset_runs/run_20261125_01/releases/REMAINING_INTEGRATION_20261130_01.md). Frozen ledger12/review039 records11,856/81,793 coordinates in every required pass,98,438 included records,100,090 preserved versions and13 exclusions. Every included record is explicitly contextual97,888 or pending550. Typed restrictions and active/history views are additive; no full admission or supervised eligibility. Live ledger20 separately records11,896 completed coordinates per pass (69,897 remaining), including Sanhedrin20 and Horayot20 plus independently checked Arakhin/Tamid/Sanhedrin/Horayot corrections. Horayot195/198 original-comparator recheck accepted the bounded correction with mandatory exceptions; review043 is separately imported and frozen039 unchanged. Read the current run README and engineering supplement02: admission2.0 is withdrawn for core admission; independently verified2.1 is adopted, with no real admission yet. Read current coordinator OWNER/CURRENT and scoped authorization before production; general hold160 remains otherwise. Draft PRs stay unmerged. Preserve all earlier release bytes and initial judgments.

## Rolling Bavli integration — 2026-11-29

See [the current partial release](research/bavli_dataset_runs/run_20261125_01/releases/INTEGRATION_20261129_01.md). Frozen production spans11,819/81,793 segments per required pass,98,010 included provisional records,99,654 preserved versions and12 active exclusions. All37 tractates remain incomplete and eligibility is zero. Two independent builds matched1,795files; independent export audit passed. Format1.1 history parts reconstruct exact logical bytes. Frozen review cutoff031; later032–034 and Tamid010 recheck stay separate. Coordinator ledger9 preserves later Tamid epoch2 extraction207/207 (new37UNREVIEWED) and Makkot bounded-correction epoch4; never reset live jobs to this capture. Draft PR30 stays unmerged.

## Rolling Bavli integration — 2026-11-27, review015

See [the current partial release](research/bavli_dataset_runs/run_20261125_01/releases/INTEGRATION_20261127_02_REVIEW015.md). Frozen production spans 10,519/81,793 segments per required pass, with 84,263 included provisional records, 85,429 preserved versions and 21 exclusions. All 37 tractates remain incomplete and task eligibility is zero. All 37 source/proposal chains replayed; two builds matched 1,606 files. Coordinator ledger 6 preserves within-lane ownership. Later producer/review versions remain separate; do not reset them to this capture. Draft PR30 stays unmerged.


## Rolling Bavli integration — 2026-11-26

See [the partial release and exact resume instructions](research/bavli_dataset_runs/run_20261125_01/releases/INTEGRATION_20261126_01.md). Integration branch `codex/bavli-integration-release-20261126` assembles 2,450/81,793 segments per required pass and 19,128 included provisional records; 0/37 tractates are complete. Ledger revision 5 preserves later lane ownership. Exact source/proposal replay, output hash validation and a second byte-identical build passed. Later live output and review receipts remain separate; do not reset producers to this frozen capture.

## Bavli production coordination — 2026-11-25

The active reusable Bavli dataset run is `run_20261125_01` on `dataset/bavli-coordination-v1`, draft PR #17. Start with [the immutable active-run pointer](research/bavli_dataset_runs/ACTIVE_RUN.json), [run evidence and resume instructions](research/bavli_dataset_runs/run_20261125_01/README.md), and [the exact unfinished-work matrix](research/bavli_dataset_runs/run_20261125_01/REMAINING_WORK.md). Preserve the other research tracks below.

Status: **PARTIAL_REQUIRED_WORK_REMAINS**. Real production runner and source packages are implemented and verified; all six lanes produced local semantic checkpoints. Snapshot 004 records 82/81,793 segments per required pass, 764 active typed records (one quarantined), 64 preserved superseded records, and **0/37 delivered tractates**. The remaining 81,711 segments per pass and full-tractate independent review are unfinished. The corrected new core was reconstructed from 18 frozen proposals with matching hashes for all 37 job states. Source inventory and historical pilot coverage are not semantic completion.

Assignment ledger revision 3 records checkpointed inactive producers and per-job epochs. Remote source transfers/sessions are unestablished; all six lanes have verified local access. No background service or human certification is claimed. Resume existing lane ownership and checkpoints; only the global coordinator transfers tractates across lanes. Complete source copies and job stores remain outside Git.

## Active modeling continuation: general decision functions — 2026-11-24

The current modeling task is to learn `P(answer | problem, available answers, person's observed history)` on general corpora, then investigate the Talmudic application. This supersedes the scholar-position attribution objective in draft PR #1; retain that PR as historical context.

Read [the continuation entry point](research/decision_functions_2026-11-24/README.md), [the research plan](research/decision_functions_2026-11-24/RESEARCH_PLAN.md), and [the executable next-agent prompt](research/decision_functions_2026-11-24/NEXT_AGENT_PROMPT.md). Communicate and return evidence through [the coordination issue](https://github.com/shulm/AI-Talmudic-Study/issues/2) and linked draft PRs.

Status: **PLAN_READY / EXPERIMENTS_NOT_STARTED**. The next assignment is a bounded DICES350 audit and general personalization pilot, with a frozen protocol and one held-out evaluation if valid. A negative or inconclusive result completes the assignment. No new training, data extraction, or scientific measurements have been performed in preparing this plan. The existing source-index tracks below remain intact.

## Current source-index research: Rabbah and Rav Yosef

User requested all disputes of רבה and רב יוסף across Talmud, committed and pushed. Start with `rabbah_yosef_results/rabbah_yosef_index.json` and its README. Scan: 37 Bavli and 39 Yerushalmi tractates, 94,045 segments. Index: **101 source locations in 27 Bavli tractates**, grouped from 102 selected pattern candidates and 12 supplemental dialogue/continuation windows. One entry (Yevamot 45a:18) is classified as a resolved objection. No Yerushalmi entry was selected; this does not prove absence.

Review: all 207 pattern candidates and broad windows not already represented at selected opening refs received compact excerpt triage; selected supplements were read with fuller context. 47 pattern candidates are excluded as agreements and 58 remain `needs_review`. Broad windows not selected are NOT certified exclusions. Full sugyot have not all been checked. Counts preserve repeats and continuations, not unique topics.

Identity: רבה and רבא are separate. Explicit patronymics are filtered, but raw matches still include ordinary words such as מרבה and גברא רבה; do not trust raw candidates. Sotah 21a:10 attributes the objection to רבה but the alternative answer to רבא. Sanhedrin 98b:3 prints [רבה]. Bava Batra 32b uses both spellings. Preserve these readings and check textual witnesses before assigning all stages. Bava Kamma 51b has חד אמר formulations: do not assign views by order. Gittin 67a has ואיכא דאפיך להו. Menachot 39a is an attribution correction, not opposing rulings.

Narrow independent recall probe: 23 segments have literal רבה אמר/אומר and רב יוסף אמר/אומר; 22 are selected main refs. The remaining Eruvin 88a:9 gives the same ruling from different teachers. This small check is not evidence of exhaustive recall. `audit_rabbah_yosef_recall.py` reproduces it.

The builder and review script pin raw candidate SHA-256 values to prevent silent renumbering. Remap decisions by stable keys if changing retrieval. `verify_rabbah_yosef_sources.py` checks all 101 addresses and 626 context quotations directly against raw source arrays; it does not certify selection quality. UI tests and the required Rav–Shmuel test pass. A complete scan/build/audit rebuild was checked byte-for-byte. Source corpora and previous generated reports are unchanged.

Next research pass: read complete sugyot for the selected entries, resolve the 58 undecided candidates and remaining broad windows, audit indirect/anonymous formulations and name variants, and link parallel topics without deleting occurrences.

## Previous research: Rabbi Yohanan and Resh Lakish

The user requested the same research for רבי יוחנן versus רבי שמעון בן לקיש (ריש לקיש / בר לקיש / רשב״ל / ר״ל), followed by commit and push. Read `yochanan_lakish_results/yochanan_lakish_index.json` and its README first. The scan covers all 76 local tractates (94,045 segments). The selected index has **563 source locations: 338 Bavli and 225 Yerushalmi in 71 tractates (33 Bavli, 38 Yerushalmi)**. Counts include parallel occurrences and continued discussions, not unique topics.

Review: 1,409 declaration/joint candidates, of which 722 were selected, 134 excluded as pairings, and 553 left needing review. Another 17 explicit dialogue/rebuttal windows were selected from 2,109 broad windows, and 2 group statements were added manually (see the review below). Stable keys and frozen IDs are retained. Selection was based on first-pass excerpts, often compact views; it is NOT full-sugya certification. The broad appendix and unselected candidates have not been exhaustively audited. Do not estimate remaining misses without a new representative audit.

The scanner matches abbreviations and alternative names, and excludes explicit Yohanan patronymics. Ambiguous ר״ל is flagged. Other identities, variants, distant statements, anonymous pronouns and indirect disputes can still escape the patterns. Joint mentions are not automatically disputes. Zevachim 46b:4 has two pairs of amoraim and was not silently assigned to Yohanan vs Resh Lakish. In חד אמר cases the report quotes the continuation and does not assign opinions by name order. Yerushalmi Ketubot 6:1:2 is especially important: an initial attribution is replaced by a later report. Automatic warnings for inversions/retractions may concern nearby material; verify them manually.

`verify_yochanan_lakish_sources.py` independently reads raw JSON arrays and verifies every selected quotation, address, main index and source hash. UI tests are in `yochanan_lakish_results/verify_report.cjs`; also run the required `rav_shmuel_results/verify_report.cjs`. These checks do not prove classification accuracy or completeness. Original corpora and earlier reports were not modified.

Recommended next pass: review full sugyot tractate by tractate, then all unresolved candidates/proximity windows, especially dialogue forms and Yerushalmi implicit opinions. Separate practical rulings, explanations, derivations and resolved objections; link parallel topics without deleting occurrences.

Repository visibility: the user decided on 2026-11-23 that the repository should be PUBLIC, and it is now public. Do not make it private unless the user asks.

### Yohanan–Resh Lakish review — 2026-11-23

All checks passed, and a full rebuild reproduced every output byte-for-byte. A random sample of 14 entries, the Shabbat 71b–72a series and the 23 entries that depend only on ר״ל were read; all are Rabbi Yohanan vs Resh Lakish.

Independent recall check: a strict pattern (רבי יוחנן אמר … ריש לקיש אמר, either order, within one segment) hit 270 segments; 263 were already main entries. Of the other 7, two were clear misses and are now added: Eruvin 8b:11 (entry ID 562) and Menachot 54a:8 (ID 563). In both, the two amoraim stand in opposing groups with a plural verb (אמרו / אמרי), which the scanner's singular-verb patterns do not match. They are added in `build_yochanan_lakish_report.py` with fixed IDs, so all 561 earlier entries kept their IDs and content; the two new entries appear in tractate order but carry the higher IDs. The rest: Yerushalmi Kiddushin 1:4:10 (agreement) and Sotah 5:6:2 (unrelated) are correctly excluded. Borderline, left unselected: Yerushalmi Bava Metzia 10:6:2 (possibly complementary rulings), Berakhot 1:1:25 (different aggadic explanations), and Sanhedrin 7:9:8 (both are printed as saying כמחלוקת, probably a textual corruption).

Known scanner gap: רבי יוחנן הסנדלר (a tanna) is not excluded. It appears only in 5 broad proximity windows (Ketubot 58b, Kiddushin 63a, Yerushalmi Ketubot 5:5:2–3, Nedarim 11:4:2), none selected. It was not fixed in the scanner, because that would renumber `broad_candidates.json`, which the 17 supplemental selections address by index. Fix both together if the scanner is changed.

## Previous research: Abaye and Rava

The latest user request was to find all disputes between אביי and רבא across Talmud. Read `abaye_rava_results/abaye_rava_index.json` and `abaye_rava_results/README.md` for this task. The scan covered 76 tractates and 94,045 segments; the first-pass selected report has **498 source-location entries in 36 Bavli tractates**. This is not a count of unique topics or a certified exhaustive list.

Raw retrieval: 1,052 declaration/joint candidates, plus 2,455 overlapping proximity windows. Manual excerpt decisions selected 565 declaration/joint candidates; 3 broad dialogue excerpts were added. Quotations were reviewed partly through shortened views. Complete sugyot have NOT all been reviewed. Unselected candidates must not automatically be treated as rejected disputes. See stable candidate keys and reasons in `review_decisions.json` and `supplemental_decisions.json`.

No Yerushalmi pair was found by the implemented patterns. The patterns can miss distant, implicit, variant-name and dialogue-form disputes. The scanner also has an incomplete exclusion of names such as בר רבא; several known false identities were excluded during review. Preserve the frozen snapshot IDs if editing decisions. Do not silently equate רבא and רבה. Rosh Hashanah 18a has an attribution warning in the selected index.

Validation: `python -X utf8 verify_abaye_rava_sources.py` checks retained text against the normalized original source, addresses, source hashes, and six coverage probes. `node abaye_rava_results/verify_report.cjs` checks UI behavior. Neither certifies that a passage is a dispute or that the index is complete. The prior Rav–Shmuel report was not regenerated or changed.

Recommended next work: audit complete Abaye–Rava sugyot tractate by tractate; classify practical disputes vs alternative explanations and proofs; trace retractions and attribution corrections; then review remaining broad windows and deduplicate topics while preserving parallel references.

### Abaye–Rava review — 2026-11-23

An independent check re-read every entry's main segment from the raw `merged.json`; all quotations and daf addresses matched. The full pipeline reran and reproduced every output byte-for-byte. All 19 selected entries whose second speaker appears after 500 characters were read; each has differing Abaye and Rava statements in the same sugya.

Recall gap: the 362 `declaration_pair` candidates marked `not_selected` were only partly reviewed. In a random sample of 25, one was a clear miss: Megillah 8b:13 (review ID 230), where Abaye rejects Rava's derivation and gives his own. It is now selected. Chagigah 22b:10 (ID 178) is borderline: Rava's answer is refuted by the Gemara and Abaye then answers differently. Expect roughly a dozen or more further misses among the unselected declaration pairs; review them before claiming coverage.

## Current request and outcome

The user requested: “אני רוצה שתחפש בכל תלמוד כל מחלוקת בין רב ושמואל ותשמור את זה בקובץ”. The implemented scope was base Bavli and Yerushalmi in the available local Sefaria export. The current deliverable is a searchable Hebrew report plus TXT and JSON, containing 512 source-location entries (509 in the 2026-11-22 snapshot, plus 3 added on 2026-11-23; see "Review corrections" below). Full scholarly completeness has not been established.

## Useful inputs

Read `rav_shmuel_results/rav_shmuel_index.json` first:

- `metadata`: scope, counts, method, and limitations.
- `entries`: `ref`, `he_ref`, `work`, `branch`, `status`, `opening`, `evidence`, `source_units`, `notes`, `source_file`, `json_index`, and `candidate_ids`.
- `source_units`: surrounding source segments with references, quotations, and links. These can contain adjacent unrelated material as context.
- `coverage`: every scanned tractate, including those without selected entries.

Raw retrieval found 1,494 broad windows and 1,384 declaration/joint-mention candidates (1,382 in the original snapshot). Their counts do not represent disputes. The primary index groups selections by source segment. Full quotations and raw candidates are retained for auditing and recall improvement.

## Critical reference issue

The normalized corpus had an observed Bavli reference offset: the opening of Berakhot was labeled `Berakhot 3a:1` rather than `Berakhot 2a:1`. This project instead derives addresses from the original export arrays:

- Bavli: zero-based page-array index `i` maps to daf `i // 2 + 1`, with `a` for even `i`, `b` for odd `i`; segment index + 1.
- Yerushalmi: nested indices + 1 give chapter, halakha, segment. Do not invent a folio mapping.

The source corpus itself was not edited. Check unusual schemas before extending this mapping beyond the current inputs.

## Classification and known limitations

The retrieval searches name proximity and declaration patterns, followed by first-pass reading of excerpts. Some review views were abbreviated, and complete sugyot have not all been read. Selected entries are research leads with source evidence, not individually certified conclusions.

The search scripts have incomplete name-exclusion lists. Some unselected candidates are other amoraim, agreements, transmission chains, or unrelated topics. Conversely, dialogue forms and distant opinions can be missed. Three manually located dialogue/source entries were added in the builder (Sukkah 11a, Sukkah 14a, and Ketubot 77a).

`review_decisions.py` preserves selection decisions; the builder adds further selections and exclusions. `strong.json` came from an exploratory filtering step and is committed because that step is not a standalone maintained script. Do not describe the entire workflow as reproducible from scratch without addressing this gap.

Recommended next work:

1. Audit each selected entry against its complete sugya and record an explicit decision with supporting text.
2. Review excluded and remaining candidates for missed indirect disputes, while filtering names and transmission chains reliably.
3. Add topic labels and separate Rav's view from Shmuel's view only when attribution is established.
4. Group parallel occurrences into unique disputes without losing references or alternative versions.
5. Consolidate scripts into a reproducible pipeline with configurable source paths and explicit review records.

## User's local corpus locations

These paths are context for the original machine, not included repository data:

```text
F:/Sefaria_Corpus_Normalized
F:/Sefaria_Responsa_Normalized
F:/Sefaria_norm
F:/Sefaria-Export-master
F:/TORA/text_extract
```

The current scan uses only the original export's base Talmud files. Commentary and responsa research is a separate extension. An earlier project task extracted Hebrew lesson images into Word documents under `F:/TORA/text_extract/output`; those files are not part of this upload.

## Validation already performed

The report was rendered in a headless browser and visually inspected for Hebrew RTL layout. Node verification exercised rendering, Hebrew search for שמוטת גף, and filtering to the 89 Yerushalmi entries. These checks do not validate completeness or every scholarly classification.

## Review corrections — 2026-11-23

An independent review re-read every entry's segment from the original `merged.json`. All quotations matched, and every reference matched the daf mapping above. All 150 entries of an older, separate Bavli extraction (`F:/Sefaria_Corpus_Normalized/reports/rav_shmuel_bavli_disputes.json`) are present here. That older file's references are one daf too high (the normalized-corpus offset), so do not cite from it.

Changes made:

- `classify_rav_shmuel.py`: the anonymous pattern accepted only space, comma, period, or colon after רב ושמואל, so the semicolon form רב ושמואל; חד אמר was missed. A widened pattern (also semicolon and dash) now finds Gittin 68b:16, Bava Batra 91a:4, and Bava Batra 91b:7. To keep snapshot candidate IDs stable, Bava Batra 91a:4 (ID 864) is upgraded in place from `explicit_mention` to `anonymous`, and the other two are appended as IDs 1383 and 1384. No other candidate record changed.
- `build_rav_shmuel_report.py`: the three IDs are added to `more`. The manual Sukkah/Ketubot entries now use their published IDs (2529–2531) instead of a count-dependent ID. Two invalid escape sequences (future syntax errors) were fixed. Three malformed `</option value=…>` tags had hidden the Bavli, dispute, and reconciled filter options in the HTML report; the tags are fixed.
- `verify_report.cjs`: now also checks the filter-option markup.

`remaining.json` and `supplements.json` were not regenerated, so they do not list IDs 1383–1384; both were selected directly in the builder.

Entries to read in full: Eruvin 12a:8 and Avodah Zarah 57a:5 (Shmuel's view appears only indirectly, through another amora's report).

