# Independent Source-First Quality Audit (Seed 20261217, N = 30 Coordinates)

> **Status Disclaimer**: All audited records remain **`provisional`**, **`ml_eligible = false`**, **`admitted = false`**. Passing or failing this 30-coordinate stratified spot check does **not** promote any provisional coordinate to independently verified or canonical status.

Machine ledger: [INDEPENDENT_QUALITY_AUDIT.json](INDEPENDENT_QUALITY_AUDIT.json)  
Sampling script: [independent_spot_audit.py](independent_spot_audit.py)

## 1. Sampling Design & Methodology

- **Fixed deterministic seed**: `20261217`.
- **Stratification**: `10` coordinates per committed GitHub producer family (`jsonl_v1`, `c1_chunks`, `codex_fv2`), split evenly into:
  - `5` **marker-hard** coordinates (containing `איפוך`, `לא פליגי`, `חד אמר`, `תיובתא`, `תיקו`, `רבה`/`רבא`, or `רב <patronymic>`), and
  - `5` **uniform-spread** coordinates.
- **Audit protocol**: Three independent read-only auditor subagents compared each coordinate's pinned Wikisource Talmud Bavli Hebrew `±2` context window against the committed provisional unit on five binary criteria: (1) `source_grounding`, (2) `speaker_vs_stam`, (3) `own_vs_transmitted`, (4) `argument_linkage`, (5) `no_hallucination`.

## 2. Quantitative Results

| Producer Family | Audited | PASS | MINOR | ERROR | Pass Rate |
|---|---:|---:|---:|---:|---:|
| `c1_chunks` (`C1`: Meilah, Beitzah, Bava Kamma) | 10 | 10 | 0 | 0 | 100.0% |
| `codex_fv2` (`C2`, `C3`, `G2`, `X1`, `X2`) | 10 | 5 | 4 | 1 | 50.0% |
| `jsonl_v1` (`G1`, `G3`, `G4`, `G5`) | 10 | 3 | 5 | 2 | 30.0% |
| **Total** | **30** | **18** | **9** | **3** | **60.0%** |

### Criterion Pass Rates Across All 30 Coordinates

| Criterion | Passed | Rate |
|---|---:|---:|
| `no_hallucination` (no fabricated claims or copied Steinsaltz prose) | 30 / 30 | 100.0% |
| `source_grounding` | 28 / 30 | 93.3% |
| `own_vs_transmitted` | 28 / 30 | 93.3% |
| `speaker_vs_stam` | 24 / 30 | 80.0% |
| `argument_linkage` | 21 / 30 | 70.0% |

## 3. All Flagged Errors & Minor Findings

### Critical Errors (`3 / 30`)

| # | Family | Tractate & Ref | `source_id` | Failed Criteria | Factual Finding |
|---:|---|---|---|---|---|
| 2 | `jsonl_v1` (G4) | Yevamot `36b:15` | `seg_c78be30e9d4b171d21ac` | grounding, speaker, transmitted, linkage | Target `36b:15` (`רב משרשיא משמיה דרבא`) omitted from all items/evidence; `c4` misattributes `37a:1` (`רב משרשיא`) to `רבא via רבינא` and mislinks `r8`. |
| 5 | `jsonl_v1` (G3) | Bava Metzia `40a:6` | `seg_306f2db557c42b19bd6c` | grounding, transmitted, linkage | `r3` mislinks `p3` as answering `q1`; `c1` in `40a:7` inverts `רבה בר בר חנה א"ר יוחנן` into `רבי יוחנן (בשם רבה בר בר חנה ור' חייא)` and conflates two transmission chains. |
| 21 | `codex_fv2` (C3) | Temurah `7b:7` | `seg_7372d7cef7fe8686dd84` | linkage | `a0` omits subject (`המעלה אברי בעלי מומין`); `a2` (`מיתיבי`) unlinked to `a1`; `a4` lacks `challenges` edge to `a3` and drops `תיובתא דאביי`; `a5` mislinked as answering `a4` instead of `a2`. |

### Minor Findings (`9 / 30`)

| # | Family | Tractate & Ref | `source_id` | Failed Criteria | Factual Finding |
|---:|---|---|---|---|---|
| 3 | `jsonl_v1` (G3) | Gittin `74a:12` | `seg_147ac8b5b87d54163cca` | speaker_vs_stam | `c2` assigns `רשב"ג` to two anonymous/Tanna Kamma beraitot; `p2` folds Stam explanation (`כח דהיתירא עדיף ליה`) into Rav Yehuda's position. |
| 4 | `jsonl_v1` (G5) | Ketubot `44b:7` | `seg_1f6a7255ddf9ccec7be3` | speaker_vs_stam, linkage | `q1`/`c1` assign `סתמא דגמרא` to an objection/self-resolution explicitly voiced by `ר' יוסי בר אבין / ר' יוסי בר זבידא`; `q1`/`q2` lack `objects_to` links. |
| 7 | `jsonl_v1` (G4) | Kiddushin `8b:15` | `seg_8fce0cfef397fb025fd2` | linkage | `r2` mislinks `c2` (`תנהו לעני`) as qualifying `q1`; `c3` (`רב חמא`) duplicates `רב זביד`'s ruling already in `c4`. |
| 8 | `jsonl_v1` (G1) | Eruvin `53a:17` | `seg_caef16fb84d3cc069acb` | speaker_vs_stam | `ev_u142_c2` bundles statements by `רבי` (`53a:15`) and `אביי`/`רבא`/`רב אשי` (`53a:19`) under holder `רבי יוחנן`. |
| 10 | `jsonl_v1` (G5) | Ketubot `33a:1` | `seg_a5e29547f95b49039aeb` | speaker_vs_stam, linkage | `c2` bundles named Amoraim (`ר' יוחנן`, `אביי`, `עולא`/`רבא` in `33a:2–3`) under `סתמא דגמרא` and omits Stam counter-step `אחותו בוגרת`. |
| 22 | `codex_fv2` (C3) | Temurah `11b:6` | `seg_7baffe2fdf32533e7efa` | linkage | Surrounding unit lacks `alternative_to` edges among `a6–a8`, `challenges` edges from `a13–a14`, and a role entry for `רבי אלעזר` in `a12`. |
| 23 | `codex_fv2` (X2) | Menachot `25a:9` | `seg_d86594c038ac28476e05` | linkage | `q_blemish` folds `דאמר מר` without a quoted-authority role; objections `q_out`, `q_left`, `q_blemish` lack `challenges` edges (`passes` abstained). |
| 24 | `codex_fv2` (G2) | Pesachim `20a:8` | `seg_a93045df9a329e16653d` | linkage | Earlier context inverts proof-texts cited inside Stam objections (`a5` in `q2`, `a7` in `q3`) as `answers` rather than objection support. |
| 30 | `codex_fv2` (X2) | Menachot `51a:17` | `seg_02e7155c9a1f99b823d1` | speaker_vs_stam | `a06–a07` assign `והכי קאמר` / `כמנחת מחבת דמיא` to Stam in `roles`, whereas `summary_he` attributes that explanation to `רב הונא בריה דרב יהושע`. |

## 4. Key Audit Takeaways

1. **Zero Steinsaltz copying / zero hallucination (`30/30`)**: No audited unit fabricated rulings or copied CC-BY-NC commentary prose; several units (`Bava Kamma 43a:11`, `Menachot 68b:11`) explicitly caught Steinsaltz textual/speaker discrepancies and adhered to the Bavli source.
2. **Schema discipline drives quality**: `c1_chunks` (which enforced `c_check.py`'s strict question-answer linkage and clause-level speaker roles at acceptance time) achieved **10/10 PASS**, whereas `jsonl_v1` (which lacked strict clause-level speaker/edge enforcement) had **7/10** minor or error flags—especially bundling named Amoraim under `סתמא דגמרא` and mislinking relations.
3. **Mandatory gating**: Independent source-first verification and targeted repair of `speaker_vs_stam` and `argument_linkage` are strictly required before any provisional tractate can be promoted to `ml_eligible = true`.
