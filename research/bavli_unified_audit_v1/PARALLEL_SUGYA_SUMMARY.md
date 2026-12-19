# Cross-Tractate Parallel Sugya Clustering (`PARALLEL_SUGYA_SUMMARY.md`)

Generated: `2026-12-17T19:08:36Z` | Engine: [build_parallel_clusters.py](build_parallel_clusters.py) | Machine ledger: [PARALLEL_SUGYA_CLUSTERS.json](PARALLEL_SUGYA_CLUSTERS.json).

## 1. Purpose & Anti-Leakage Rationale

The Babylonian Talmud repeats identical legal debates, Tannaitic sources, and Amoraic disputes across multiple tractates (`סוגיות מקבילות`). Splitting training/dev/test examples at the coordinate, batch, or even tractate-local unit level would leak parallel versions of the same debate across splits. This engine partitions all committed provisional units into **Sugya Equivalence Groups** before dataset splitting.

## 2. Clustering Parameters & Quantitative Findings

- **Parameters**: 5-word Hebrew source shingles (`shingle_k = 5`), corpus document-frequency filter (`2 <= df <= 6` to remove common formulaic phrases/verses), minimum edge support `>= 8` shared rare shingles spanning `>= 20` distinct anchor words (excluding adjacent intra-tractate units within `<= 5` segments).
- **Corpus scanned**: **`3,477`** sugya units across 24 committed provisional tractates (`12.89s` wall time).
- **Equivalence Groups built**: **`2,976`** disjoint Sugya Equivalence Groups.
  - **`254`** multi-unit parallel clusters (`755` units total).
  - **`178`** **cross-tractate parallel clusters** (`588` units total, `344` cross-tractate edges, `209` distant intra-tractate edges).
  - **Largest cluster size**: `19` units (zero false-positive giant chaining).
- **Leakage-Free 70/15/15 Split Simulation on Multi-Scholar Dispute Units**:
  - `train`: `643` equivalence groups (`704` dispute units)
  - `dev`: `138` equivalence groups (`141` dispute units)
  - `test`: `138` equivalence groups (`139` dispute units)

## 3. Sample Verified Cross-Tractate Parallel Pairs

| Unit 1 | Unit 2 | Shared Rare 5-Grams | Unique Words | Shared Scholars |
|---|---|---:|---:|---|
| `Arakhin 30a:7` | `Kiddushin 20a:9` | 142 | 157 | `רב נחמן בר יצחק`, `רבי יוסי ברבי חנינא` |
| `Bava Metzia 18a:8` | `Gittin 27a:1` | 111 | 137 | `רב אשי`, `רבה`, `רבה בר בר חנה` |
| `Gittin 74a:6` | `Kiddushin 60a:12` | 100 | 105 | `רב הונא`, `רב יהודה`, `רבי יוחנן` |
| `Rosh Hashanah 18a:5` | `Yevamot 104a:16` | 87 | 109 | `רבא` |
| `Bava Kamma 41a:17` | `Kiddushin 56b:3` | 83 | 111 | `רבי עקיבא` |
| `Sukkah 41a:6` | `Rosh Hashanah 30a:16` | 75 | 101 | `רב נחמן בר יצחק` |
| `Ketubot 18a:2` | `Shevuot 42a:12` | 73 | 86 | `רבה`, `רבי אליעזר בן יעקב` |
| `Gittin 51a:18` | `Ketubot 18a:2` | 65 | 85 | `רבי אליעזר בן יעקב` |
| `Kiddushin 11a:6` | `Bekhorot 49b:10` | 63 | 83 | `רב אסי` |
| `Sukkah 22a:1` | `Eruvin 13b:15` | 62 | 53 | `אביי`, `רב`, `רשב"ג` |
| `Arakhin 32a:10` | `Shevuot 16a:13` | 61 | 72 | `רבי אלעזר ברבי יוסי`, `רבי ישמעאל ברבי יוסי` |
| `Sukkah 24b:2` | `Eruvin 15a:20` | 59 | 69 | `רבי יוסי הגלילי` |

## 4. Usage Rule for Downstream Decision Modeling

Every future train/dev/test split or cross-tractate generalization benchmark **must** group by `group_id` from [PARALLEL_SUGYA_CLUSTERS.json](PARALLEL_SUGYA_CLUSTERS.json) (and recompute after remaining tractates finish). For example, `Bava Kamma` and `Kiddushin` share `Bava Kamma 41a:17 <-> Kiddushin 56b:3` (`83` rare 5-grams), and `Gittin`, `Ketubot`, and `Shevuot` share the R. Eliezer b. Yaakov parallel (`60–73` rare 5-grams) — in a Leave-One-Tractate-Out evaluation, parallel clusters spanning train and held-out tractates must be held out from training to avoid parallel-text memorization.
