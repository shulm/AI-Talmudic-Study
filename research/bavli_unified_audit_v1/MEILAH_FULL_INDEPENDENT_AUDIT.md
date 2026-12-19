# Full-Tractate Independent Source-First Audit: `C1-MEILAH` (100% of Provisional Scope)

> **Status Disclaimer**: This audit covers **100% of `C1-MEILAH`** (`Meilah 18a:8–22a:4`: **99 coordinates**, **10 units**, **215 atoms**; canonical `416` coordinates untouched). All records remain **`provisional` / `ml_eligible=false` / `admitted=false`** until owner-approved canonical admission into the ledger contract.

Machine ledger: [MEILAH_FULL_INDEPENDENT_AUDIT.json](MEILAH_FULL_INDEPENDENT_AUDIT.json)

## 1. Summary Metrics

| Metric | Result | Rate |
|---|---:|---:|
| Units audited (`c001_u01..u03`, `c002_u01..u04`, `c003_u01..u03`) | **10 / 10** | 100.0% |
| Coordinates audited (`18a:8–22a:4`) | **99 / 99** | 100.0% |
| Clean `PASS` units | **8 / 10** (`77` coords) | 80.0% (`77.8%` coords) |
| `MINOR` linkage/label units | **2 / 10** (`22` coords) | 20.0% (`22.2%` coords) |
| Critical `ERROR` units | **0 / 10** (`0` coords) | **0.0%** |

### Criterion Pass Rates Across All 10 Units

| Criterion | Units Passed | Rate |
|---|---:|---:|
| `source_grounding` (all 99 segments faithfully grounded) | 10 / 10 | 100.0% |
| `speaker_vs_stam` (named sages vs. anonymous Stam) | 10 / 10 | 100.0% |
| `own_vs_transmitted` (`אמר X אמר Y` / `משמיה ד...` preserved) | 10 / 10 | 100.0% |
| `no_hallucination` (zero fabricated claims or copied Steinsaltz) | 10 / 10 | 100.0% |
| `argument_linkage` (relation direction & completeness) | 8 / 10 | 80.0% |

## 2. Unit-by-Unit Verdicts

| Unit | Ref Range | Coords | Atoms | Verdict | Notes / Actionable Fixes |
|---|---|---:|---:|---|---|
| `c001_u01` | `18a:8–18a:12` | 5 | 14 | **PASS** | All 5 segments grounded; R. Akiva vs. Sages, Stam, Rava, and commentary tags clean. |
| `c001_u02` | `18a:13–19a:8` | 22 | 31 | **PASS** | All 22 segments grounded; baraita (`ר' שמעון` / `ר' יהודה`) cleanly separated from Stam `אמר מר` / `פשיטא`. |
| `c001_u03` | `19a:9–19a:11` | 3 | 9 | **PASS** | Rav Kahana, Rav Zevid (`אמר ליה` uncertainty flagged), Stam, and Rav Pappa grounded cleanly. |
| `c002_u01` | `19b:1` | 1 | 5 | **PASS** | Full Mishnah segmentation with Steinsaltz gloss isolated (`a04`). |
| `c002_u02` | `19b:2–19b:11` | 10 | 29 | **PASS** | Tannaim (`ת"ק`, `רבי`, `ר' נחמיה`, `חכמים`), Stam, Rava, and Rav Pappa cleanly separated and linked. |
| `c002_u03` | `19b:12–20a:11` | 12 | 26 | **MINOR** | Grounding/speakers clean; `q05` (`20a:9`) missing `challenges` edge to Reish Lakish (`a08`), and `20a:8` baraita embedded in `q04`. |
| `c002_u04` | `20a:12–21a:1` | 14 | 35 | **PASS** | Transmission (`כי אמרו רבנן קמיה דרבא`), Rav Chisda, Abaye, Rashbag, Rav Pappa, Rav Sheshet all clean. |
| `c003_u01` | `21a:2–21a:12` | 11 | 23 | **PASS** | Grounding/speakers/linkage pass (`u1_14` labels `כאותה ששנינו` as `ברייתא`; `u1_20` surface `"ר ששת"` has resolution `"רב ששת"`). |
| `c003_u02` | `21a:13–21b:7` | 11 | 19 | **PASS** | `ת"ק` vs `ר' יהודה` and Rav Pappa dialectic clean (`u2_6` has parenthetical `(סלעים)` noted in `u2_18`). |
| `c003_u03` | `21b:8–22a:4` | 10 | 24 | **MINOR** | Three transmission versions (Rav Dimi, Ravin, Rav Pappa) clean; `u3_17` reverses `cites` edge (`-> u3_16`), `u3_12`/`u3_16` lack target edges to `u3_7`, and `u3_16` generalizes `ר' יהודה/ר' יוסי/ר"ש` as `חכמים`. |

## 3. Admission Readiness Assessment

`C1-MEILAH` is **structurally and substantively ready for targeted minor repair + canonical admission review**: only **two edge/label cleanups** (`c002_u03/q05` and `c003_u03/u3_12,u3_16,u3_17`) remain to bring all 10/10 units (`99/99` coordinates) to clean `PASS`.
