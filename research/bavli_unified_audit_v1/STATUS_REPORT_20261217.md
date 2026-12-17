# AI Talmudic Study — Senior Research & Audit Status Report (2026-12-17)

Baseline Coordination Branch: `dataset/bavli-coordination-v1` (`f6d358264ceb8cf15ee4a59162f79f52613e139d`, Ledger 52).  
Machine Ledgers: [UNIFIED_37_LEDGER.json](UNIFIED_37_LEDGER.json), [SCHEMA_VALIDATION_REPORT.json](SCHEMA_VALIDATION_REPORT.json), [DECISION_EXTRACTION_FEASIBILITY.json](DECISION_EXTRACTION_FEASIBILITY.json), [INDEPENDENT_QUALITY_AUDIT.json](INDEPENDENT_QUALITY_AUDIT.json).

---

## A. Corpus Production (All 37 Bavli Tractates)

> **Verified Fact vs. Agent-Reported Claim Distinction**: All canonical counts below are verified against `ALL37_ACTUAL_CENSUS.json` and `Assignments_37.csv` (37/37 SHA-256 verified against local `Wikisource Talmud Bavli.json`). All GitHub provisional counts are directly parsed and cross-checked by `unified_validator.py` across 444 batches. Local-only counts (`C4_luna`, `C5_luna`, `fast_v2_pilot_20261206`) are directly measured from local disk files and remain **uncommitted to GitHub**.

### Aggregate Totals

| Metric | Verified Count | Share of 81,793 | Status / Provenance |
|---|---:|---:|---|
| Total Bavli source segments (37 tractates) | **81,793** | 100.0% | Pinned `Wikisource Talmud Bavli` |
| Ledger 52 canonical completed per required pass | **12,756** | 15.6% | `dataset/bavli-coordination-v1` (`f6d358264c`) |
| Ledger 52 independent source-reading review (`review080`) | **3,076** | 3.8% | `1,987` comparison credits; **0 / 37 admitted** |
| Remaining canonical gap (`81,793 - 12,756`) | **69,037** | 84.4% | Unverified / provisional / unstarted |
| Committed GitHub provisional coordinates (10 branches) | **34,670** | 42.4% | `3,477` units, `51,000` records across 24 tractates (`0` canonical overlap, `0` cross-branch collisions) |
| Combined GitHub coverage (`canonical + git_provisional`) | **47,426** | 58.0% | `18` tractates 100% covered in Git (`16` provisional-complete + `2` canonical `HOLD`), `8` partial, `11` zero-Git |
| Local-only uncommitted provisional coordinates | **7,095** | 8.7% | `C4_luna` (`5,661`), `C5_luna` (`1,374`), `fast_v2_pilot_20261206` (`60`) |
| **Total produced (`Git + local-only`)** | **54,521** | **66.7%** | `ml_eligible = false`, `admitted = false` on all provisional work |
| Remaining unproduced coordinates | **27,272** | 33.3% | `4,133` Sanhedrin (`HELD`) + **`23,139` eligible** across 11 tractates |

### All 37 Tractates Breakdown

| Tractate | Tkt | Lane | Source | Canon | Git Prov | Recs | Rem (Git) | Local-Only | Rem (Total) | Branch / PR |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Arakhin | G4 | L03 | 1,183 | 250 | 913 | 1,074 | 20 (held) | 0 | 20 | `provisional/masechtot-g4` / PR #43 |
| Avodah Zarah | C4 | L04 | 2,131 | 215 | 0 | 0 | 1,916 | 1,896 | 20 (held) | Local `C4_luna` (no PR) |
| Bava Batra | C4 | L04 | 3,804 | 397 | 0 | 0 | 3,407 | 3,407 | 0 | Local `C4_luna` + `C5_luna` review (no PR) |
| Bava Kamma | C1 | L06 | 4,314 | 404 | 2,291 | 5,553 | 1,619 | 0 | 1,619 | `provisional/masechtot-c1` / PR #36 |
| Bava Metzia | G3 | L02 | 3,660 | 84 | 3,576 | 4,623 | 0 | 0 | 0 | `provisional/masechtot-g3` / PR #42 |
| Beitzah | C1 | L06 | 1,151 | 412 | 739 | 2,239 | 0 | 0 | 0 | `provisional/masechtot-c1` / PR #36 |
| Bekhorot | G5 | L01 | 1,957 | 621 | 1,316 | 1,042 | 20 (held) | 0 | 20 | `provisional/masechtot-g5` / PR #44 |
| Berakhot | C2 | L01 | 2,749 | 858 | 364 | 1,373 | 1,527 | 0 | 1,527 | `codex/bavli-provisional-c2` / PR #38 |
| Chagigah | HOLD | L01 | 735 | 735 | 0 | 0 | 0 | 0 | 0 | Canonical-complete (`HOLD`) |
| Chullin | C3 | L05 | 4,393 | 168 | 0 | 0 | 4,225 | 0 | 4,225 | `codex/bavli-provisional-c3` / PR #40 (active Codex) |
| Eruvin | G1 | L03 | 3,646 | 190 | 3,456 | 4,391 | 0 | 0 | 0 | `provisional/masechtot-g1` / PR #41 |
| Gittin | G3 | L02 | 2,992 | 110 | 2,882 | 3,083 | 0 | 0 | 0 | `provisional/masechtot-g3` / PR #42 |
| Horayot | X1 | L05 | 451 | 341 | 0 | 0 | 110 | 0 | 110 | `codex/bavli-provisional-x1` / PR #35 (queued) |
| Keritot | G3 | L02 | 1,211 | 100 | 1,111 | 1,305 | 0 | 0 | 0 | `provisional/masechtot-g3` / PR #42 |
| Ketubot | G5 | L01 | 3,038 | 312 | 2,726 | 2,812 | 0 | 0 | 0 | `provisional/masechtot-g5` / PR #44 |
| Kiddushin | G4 | L03 | 2,406 | 90 | 2,316 | 2,344 | 0 | 0 | 0 | `provisional/masechtot-g4` / PR #43 |
| Makkot | G2 | L04 | 709 | 253 | 456 | 1,101 | 0 | 0 | 0 | `codex/bavli-provisional-g2` / PR #39 |
| Megillah | X2 | L06 | 1,213 | 420 | 0 | 0 | 793 | 0 | 793 | `codex/bavli-provisional-x2` / PR #37 (queued) |
| Meilah | C1 | L06 | 515 | 416 | 99 | 215 | 0 | 0 | 0 | `provisional/masechtot-c1` / PR #36 |
| Menachot | X2 | L06 | 3,783 | 540 | 2,186 | 4,484 | 1,057 | 0 | 1,057 | `codex/bavli-provisional-x2` / PR #37 |
| Moed Katan | G2 | L04 | 1,026 | 512 | 514 | 774 | 0 | 0 | 0 | `codex/bavli-provisional-g2` / PR #39 |
| Nazir | G1 | L03 | 1,299 | 110 | 1,189 | 1,513 | 0 | 0 | 0 | `provisional/masechtot-g1` / PR #41 |
| Nedarim | C4 | L04 | 1,509 | 1,165 | 0 | 0 | 344 | 344 | 0 | Local `C4_luna` (no PR) |
| Niddah | X2 | L06 | 2,665 | 215 | 0 | 0 | 2,450 | 0 | 2,450 | `codex/bavli-provisional-x2` / PR #37 (queued) |
| Pesachim | G2 | L04 | 3,519 | 236 | 444 | 1,305 | 2,839 | 0 | 2,839 | `codex/bavli-provisional-g2` / PR #39 |
| Rosh Hashanah | G1 | L03 | 1,025 | 342 | 683 | 1,297 | 0 | 0 | 0 | `provisional/masechtot-g1` / PR #41 |
| Sanhedrin | C5 | L02 | 4,171 | 38 | 0 | 0 | 4,133 | 0 | 4,133 | **HELD** (parked by ledger) |
| Shabbat | X1 | L05 | 3,778 | 119 | 326 | 1,668 | 3,333 | 0 | 3,333 | `codex/bavli-provisional-x1` / PR #35 |
| Shevuot | X1 | L05 | 1,555 | 97 | 1,458 | 2,787 | 0 | 0 | 0 | `codex/bavli-provisional-x1` / PR #35 |
| Sotah | C5 | L02 | 1,635 | 241 | 0 | 0 | 1,394 | 1,374 | 20 (held) | Local `C5_luna` (no PR) |
| Sukkah | C2 | L01 | 1,361 | 401 | 960 | 2,029 | 0 | 0 | 0 | `codex/bavli-provisional-c2` / PR #38 |
| Taanit | C4 | L04 | 895 | 801 | 0 | 0 | 94 | 74 (`14+60`) | 20 (held) | Local `C4_luna` + `fast_v2_pilot` (PR #33 holds 60) |
| Tamid | HOLD | L03 | 207 | 207 | 0 | 0 | 0 | 0 | 0 | Canonical-complete (`HOLD`) |
| Temurah | C3 | L05 | 1,150 | 104 | 1,046 | 1,617 | 0 | 0 | 0 | `codex/bavli-provisional-c3` / PR #40 |
| Yevamot | G4 | L03 | 3,869 | 278 | 3,591 | 2,313 | 0 | 0 | 0 | `provisional/masechtot-g4` / PR #43 |
| Yoma | C3 | L05 | 2,271 | 180 | 28 | 58 | 2,063 | 0 | 2,063 | `codex/bavli-provisional-c3` / PR #40 (active Codex) |
| Zevachim | C2 | L01 | 3,817 | 794 | 0 | 0 | 3,023 | 0 | 3,023 | `codex/bavli-provisional-c2` / PR #38 (queued) |

### Active Agent Verification (Observed via Processes, Disk, and GitHub Commits)

- **Active live external process**: `codex` (PIDs `3760`, `18288`) actively running on `C3` (`codex/bavli-provisional-c3`, PR #40, `ece35c8eef`: Temurah complete `1,046` + Yoma `28` coords).
- **Idle/stopped local queues**: `C1` (`bc44ca8f`, `c070`/`c072` accepted), `C2`, `G2` (`3de0c30b`, `Pesachim_015`/`016` accepted), `X1`, `X2`; **`5` failing inbox batches remain unaccepted** (`Berakhot_017`, `Pesachim_017`, `Shabbat_019`, `Menachot_074`, `Menachot_075` — logged in [INBOX_TRIAGE_20261217.json](INBOX_TRIAGE_20261217.json)). `G1`, `G3`, `G4`, `G5` are complete and exposed via PRs #41–#44.

---

## B. Scientific Research Status (Mathematical Decision Models)

| Study / PR | Branch / Commit | Outcome & Qualification | Key Verified Numerical Results |
|---|---|---|---|
| **DICES350 Pilot** (PR #4) | `codex/decision-functions-execution-v1` (`0e5c4ea6`) | Literal sign-only positive, **no resolvable interaction gain** | 104 raters × 350 items (271 groups); B3 ≈ M1 ≈ `0.720449` NLL ($\Delta = 1.9 \times 10^{-12}$); history beats text-only B2 (`~0.0521`) and shuffled history (`~0.0941`). |
| **SRO Pilot & Follow-up** (PR #5 / #8) | `codex/individual-decision-followup-pr5` (`165bd826`) | **INCONCLUSIVE** specificity | 304 train / 102 val / 102 test (Kirby → Holt–Laury). Own profile beats population (`+0.111276` NLL, 95% CI `[0.085830, 0.135950]`) & summary (`+0.064917`), **fails matched-other donor** (`-0.007573`, 95% CI `[-0.029800, 0.013568]`). |
| **Synthetic Diagnostics v1** (PR #7) | `codex/interaction-diagnostics-v1` (`6da06a4b`) | Null control failed | Recovers planted interaction, but null degradation `0.0119493 > 0.01`. |
| **Synthetic Diagnostics v2** (PR #12) | `codex/interaction-diagnostics-v2` (`40d20199`) | Qualified on 2D `k=96` synthetic only | $\rho=0.01, \lambda_b=0.1$: NLL gains `.647037` / `.648746`; contrast NRMSE `.133680` / `.123272`; null excess `.005626` / `.006592 < 0.01`. |
| **Short-History `k=16`** (PR #15) | `codex/short-history-v1` (`ee2b0a5a`) | `VERIFIED_COMPLETE / COMPLETED_PRIMARY_FAILURE` | At `k=16`: gains `.594196/.602815`, but null excess `.052186/.057411 > 0.01` fails in both C and D; `.06/.6` control D still fails (`.010921`). |
| **Null-Control Proposal** (PR #18) | `codex/short-history-null-control-v1` (`cdcafb41`) | Frozen, **unexecuted** planning package | R1/R2 engineering repairs closed; execution explicitly unauthorized. |
| **Evidence Shrinkage** (PR #20 / #26) | `codex/evidence-shrinkage-v1` (`f18255c5`) | **`INCOMPLETE / NUMERICALLY_UNRESOLVED`**, qualification `false` | Batch H7 prob diff `1.223e-6 > 1e-6` tol; stopped before `scientific_summary.json`; contrast NRMSE `.5347–.5649 > .50` failed E/F/G/H. |
| **Post-ES Diagnostics** (PR #27) | `codex/post-es-diagnostics-v1` (`16ef28b1`) | Post hoc diagnostic (`DESCRIPTIVE_COMPLETE`), qualification `false` | 384 toy Newton attempts passed; uncapped ablation E/F/G/H aggregate `.4822/.4828/.4389/.4759`, but E/101 still failed at `.516557`. |
| **PR #31 Confirmation (`I0–I4`)** → **Executed in PR #32** | `codex/uncapped-single-history-confirmation-v1` (`73f4f76bbf`) | **`VERIFIED_COMPLETE / PRIMARY_FAILURE`**, qualification `false` | **Already completed 2026-11-27**: 82/82 fresh worlds, **40 H1 PASS / 42 FAIL / 0 UNRESOLVED** (req `72/82`; exact binomial $p = 0.99999999992784$, 95% LB `0.392429`). Contrast NRMSE mean `0.502822`; U056 inactive excess `0.018629 > 0.01`. 246 shared fits, 31,488 personal solves, 32,229 verifier groups + 31,817 audit checks passed; `1,856.06s` CPU, `158.3 MB` peak RSS. |

- **Current Scientific Qualification Status**: `qualification = false`. No synthetic or real-world interaction model has passed prospective primary confirmation at `k=16`.
- **Next Executable Scientific Step**: Per `PR #32`'s `NEXT_HANDOFF.md`, the automatic same-family oracle-generator loop is closed. The next scientific step is either (1) an outcome-blind **TID-8 CommitmentBank** admission audit (no model fitting before verifying respondent overlap and `k >= 16` support), or (2) advancing the Talmudic corpus to the minimum verified threshold (`>= 25` scholars × `>= 32` verified direct dispute units across `>= 3` tractates) as specified in [TALMUD_TO_DECISION_MODEL_ROADMAP.md](TALMUD_TO_DECISION_MODEL_ROADMAP.md).

---

## C. Engineering, QA & Resource Consumption

- **Completed Infrastructure**: Pinned Sefaria `Wikisource Talmud Bavli` + Steinsaltz SHA-256 verification (37/37 matched), Ledger 52 admission/quarantine contract, FAST V2 detached validator (`compact.py`, `c_check.py`, `hx.py`), unified cross-branch validator (`unified_validator.py`), incremental hash cache (`fast_incremental_validator.py`), global scholar registry (`build_scholar_registry.py`), parallel sugya clusterer (`build_parallel_clusters.py`), 30-coord spot audit ([INDEPENDENT_QUALITY_AUDIT.md](INDEPENDENT_QUALITY_AUDIT.md)), and 100% full-tractate Meilah audit ([MEILAH_FULL_INDEPENDENT_AUDIT.md](MEILAH_FULL_INDEPENDENT_AUDIT.md)).
- **Unified Validator Findings (`444` batches, `51,000` records, `44,753` evidence quotes)**: `0` canonical overlap, `0` cross-branch collisions, `0` invalid `seg_*` IDs, `0` dangling relations, `0` absent/ambiguous quotes, `0` missing `commentary_ref`, **`0` Steinsaltz CC-BY-NC commentary prose leakage**. Informational schema drift: `651` `jsonl_v1` `uncertainties` using `description` instead of `text`, and `120` strict (`89` extended) non-open unlinked questions.
- **Measured Bottlenecks & Speedup**: 4 incompatible schemas, `5` failing inbox batches (`Berakhot_017`, `Pesachim_017`, `Shabbat_019`, `Menachot_074`, `Menachot_075`, after accepting `4` valid batches `+120` coords), stale PR metadata (#35–#39), and redundant cold re-reading of Sefaria/Steinsaltz JSONs. Lazy-loading Sefaria/Steinsaltz only on cache misses in `fast_incremental_validator.py` yielded a **`3.21x` CPU speedup** (`15.09s -> 4.70s`) and **`1.84x` wall speedup** (`17.76s -> 9.63s`) across 438 batches.
- **Resource & API Consumption (This Session)**: `0` paid external API calls (`0` OpenAI/Anthropic/Google API charges); all Python scripts run locally on CPU using Python 3.12 stdlib + local Sefaria export.
