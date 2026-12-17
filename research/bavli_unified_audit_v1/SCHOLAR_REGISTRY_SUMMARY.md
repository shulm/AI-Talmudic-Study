# Global Scholar Registry & Attribution Reconciliation Summary

Generated: `2026-12-17T18:54:26Z`  
Source scope: **24 committed GitHub provisional tractates** (`3,453` units, `50,646` total records/atoms; `ml_eligible=false`, unreviewed provisional).  
Machine artifacts: [GLOBAL_SCHOLAR_REGISTRY.json](GLOBAL_SCHOLAR_REGISTRY.json), [DECISION_EXTRACTION_FEASIBILITY.json](DECISION_EXTRACTION_FEASIBILITY.json).

## 1. Attribution Breakdown Across 24 Tractates

Every non-boundary, non-uncertainty item across all 3 GitHub schemas (`jsonl_v1`, `c1_chunks`, `codex_fv2`) was classified into mutually exclusive provenance buckets:

| Category | Count | Share | Modeling Treatment |
|---|---:|---:|---|
| `named_own_position_direct` | 18,409 | 48.5% | Direct own-position candidate for scholar history $H_a$ / target |
| `anonymous_stam` | 12,534 | 33.0% | Population/editorial discourse $g(x)$; exclude from personal $H_a$ |
| `unattributed` | 4,674 | 12.3% | Missing/implicit attribution; exclude until resolved |
| `named_position_transmitted` | 1,708 | 4.5% | Attributed to `holder` via distinct `transmitter` (`אמר X אמר Y`) |
| `ambiguous_or_compound` | 349 | 0.9% | Ambiguous abbreviations (`ר״א`, `ר״ל`), compound pairs (`אביי ורבא`) |
| `collective_school` | 177 | 0.5% | Collective schools (`בית שמאי`, `בית הלל`) |
| `transmitted_only_no_named_holder` | 104 | 0.3% | Transmitter named without resolved original holder |
| **Total classified items** | **37,955** | **100.0%** | *(Excludes 12,691 structural/edge/uncertainty items)* |

## 2. Disambiguation Rules Enforced (`AGENTS.md` Compliant)

1. **`רב` vs. patronymics**: `"רב"` (`539` own-position units, `505` direct, `315` transmitted) is strictly isolated from `422` distinct `"רב <patronymic>"` strings (`רב יהודה`, `רב הונא`, `רב חסדא`, `רב נחמן`, `רב אשי`, `רב פפא`, `רב אסי`, etc.).
2. **`רבה` vs. `רבא`**: Strictly separated (`רבא` = `891` units; `רבה` = `222` units). Flagged **`72` sugya units** where both `רבה` and `רבא` co-occur inside the same unit (high priority for independent textual-witness review).
3. **`רבי יוחנן` vs. `רבי יוחנן הסנדלר`**: Strictly separated (`רבי יוחנן` = `576` units vs. Tanna `רבי יוחנן הסנדלר` kept distinct).
4. **Resh Lakish aliases & ambiguous `ר״ל` / `ר״א`**: Unified exact aliases (`רבי שמעון בן לקיש`, `ריש לקיש`, `רשב״ל`, `בר לקיש` → `186` units). Bare `ר״ל` and `ר״א` are flagged under `ambiguous_abbreviation` (`3` sampled occurrences across provisional records).
5. **Stam & Tannaitic anonymous markers**: `מתני׳`, `תנא קמא`, `תנא דמתניתין`, `תנו רבנן`, `סתם`, `סתמא דגמרא`, `חד אמר`, `איכא דאמרי`, `רבנן` are routed to `anonymous_stam` rather than polluting named-scholar counts.

## 3. Top 20 Canonical Scholars (Provisional Units)

| Rank | Canonical Scholar | Own-Pos Units | Direct Statements | Transmitted-By-Other | Tractates |
|---:|---|---:|---:|---:|---:|
| 1 | רבא | 891 | 1,359 | 66 | 23 |
| 2 | רבי יוחנן | 576 | 602 | 267 | 23 |
| 3 | אביי | 563 | 785 | 18 | 23 |
| 4 | רב | 539 | 505 | 315 | 24 |
| 5 | שמואל | 476 | 491 | 200 | 23 |
| 6 | רבי יהודה | 384 | 586 | 12 | 23 |
| 7 | רב אשי | 321 | 421 | 1 | 22 |
| 8 | רב פפא | 306 | 399 | 2 | 23 |
| 9 | רב נחמן | 260 | 317 | 48 | 22 |
| 10 | רבי מאיר | 253 | 308 | 26 | 23 |
| 11 | רב יוסף | 247 | 342 | 8 | 23 |
| 12 | רבי שמעון | 246 | 344 | 26 | 22 |
| 13 | רבה | 222 | 319 | 6 | 22 |
| 14 | רב חסדא | 207 | 260 | 20 | 23 |
| 15 | רב הונא | 207 | 223 | 33 | 21 |
| 16 | רבי שמעון בן לקיש (ריש לקיש) | 186 | 209 | 20 | 23 |
| 17 | רבי אלעזר | 181 | 217 | 15 | 23 |
| 18 | רבי אליעזר | 171 | 239 | 16 | 22 |
| 19 | רבי עקיבא | 170 | 224 | 18 | 23 |
| 20 | רבינא | 166 | 207 | 1 | 22 |

## 4. Cross-Tractate Normalization Backlog

- Total distinct canonical strings observed across raw provisional records: **`2,977`** (reflecting a long tail of rare Tannaim/Amoraim, orthographic variants such as `רבי אלעזר בן פדת` vs `רבי אלעזר`, and patronymic variants like `בר מתנא` / `בר מתנה`).
- Before canonical admission, Agent D should normalize orthographic doublets (`מתנא`/`מתנה`, `זירא`/`זעירא`) via an explicit reviewed synonym table rather than ad-hoc string stripping.
- Notice the sharp empirical split between **direct** vs. **transmitted** positions: early Amoraim (`רב`: 315/820 transmitted = 38.4%; `רבי יוחנן`: 267/869 = 30.7%; `שמואל`: 200/691 = 28.9%) have large transmitted shares, whereas late Amoraim (`רב אשי`: 1/422 = 0.2%; `רב פפא`: 2/401 = 0.5%; `רבא`: 66/1,425 = 4.6%) are overwhelmingly direct.
