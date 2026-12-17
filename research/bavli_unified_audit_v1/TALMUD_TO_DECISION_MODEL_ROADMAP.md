# Research Roadmap: Bridging the Computational Talmud Corpus to Individual Decision Modeling

Grounded in `DECISION_EXTRACTION_FEASIBILITY.json` (`2026-12-17`) and the verified empirical outcomes of PR #1–#32.

## 1. Scientific Foundation & Lessons from PR #1–#32

The mathematical modeling track tested whether low-rank / personalized decision models of
$$P(\text{answer} \mid \text{question},\ \text{available alternatives},\ \text{personal decision history})$$
reliably recover individual-specific interaction structure from limited histories ($k=16$):

- **DICES350 (PR #4)**: Personal history improved NLL over text-only B2 ($\approx 0.0521$) and shuffled history ($\approx 0.0941$), but the M1 interaction collapsed numerically onto personal bias B3 ($\Delta \approx 1.9 \times 10^{-12}$).
- **SRO Kirby → Holt–Laury (PR #5/#8)**: Own profile beat population (`+0.111276` NLL, 95% CI `[0.085830, 0.135950]`) and simple summary (`+0.064917`), **but failed the matched-other-person donor control** (`-0.007573`, 95% CI `[-0.029800, 0.013568]`) — **INCONCLUSIVE** specificity.
- **Synthetic v1 / v2 / short-history / ES / 82-world confirmation (PR #7, #12, #15, #20, #27, #32)**:
  - Synthetic v2 (PR #12) qualified at $k=96$ in 2D (gain `.647/.649`, null excess `.0056/.0066`).
  - Short-history at $k=16$ (PR #15) failed null control (`0.0522/0.0574 > 0.01`).
  - Evidence shrinkage PR #20 ended `INCOMPLETE / NUMERICALLY_UNRESOLVED`.
  - Uncapped single-history confirmation at $k=16$ (PR #32, **I0–I4**) finished `VERIFIED_COMPLETE / PRIMARY_FAILURE` (**40/82 H1 passes** vs 72 required; exact $p = 0.999999999928$; contrast NRMSE mean `0.5028`; world U056 inactive excess `0.0186 > 0.01`).

**Core takeaway for Talmudic modeling**:
1. Never assume the `.009` oracle-generator theorem transfers to estimated population predictors $g(x)$ or small-$k$ human/scholarly cohorts.
2. Any Talmudic model claiming individual-scholar specificity **must** beat **both**:
   - **B2** (text-only question+alternatives baseline) and **B3** (scholar's overall tendency / prior offset without question-interaction), AND
   - **Matched-other-scholar donor control** (another scholar's history of equal size $k$ and same era/role) and **shuffled-history permutation**!

## 2. Empirical Feasibility on Current Corpus (`24` Provisional Tractates)

From `DECISION_EXTRACTION_FEASIBILITY.json` (provisional, `ml_eligible=false` — **do not train on these before independent verification**):
- **3,453** sugya units (`3,387` with explicit relations).
- **2,859** units contain $\ge 2$ named scholar positions; **1,359** units contain explicit dispute/rejection/challenge relations (`disputes`, `rejects`, `refutes`, `attacks`, `challenges`, `contradicts`, `counters`).
- **18,409** direct own-position records vs **1,708** transmitted positions vs **12,534** anonymous Stam records.
- **Scholar history support across $\ge 2$ tractates**:
  - $\ge 16$ own-position sugya units across $\ge 2$ tractates: **92 scholars** (and **100** with $\ge 16$ direct own-position records across $\ge 2$ tractates); **55** with $\ge 32$ units; **33** with $\ge 64$ units; **24** with $\ge 128$ units; **9** with $\ge 256$ units.
  - Top scholars: `רבא` (891 units / 23 tractates), `רבי יוחנן` (576 / 23), `אביי` (563 / 23), `רב` (539 / 24), `שמואל` (476 / 23), `רבי יהודה` (384 / 23), `רב אשי` (321 / 22), `רב פפא` (306 / 23), `רב נחמן` (260 / 22), `רבי מאיר` (253 / 23), `רב יוסף` (247 / 23), `רבי שמעון` (246 / 22), `רבה` (222 / 22).

## 3. Concrete 8-Point Operational Design

### (1) Extracting Training Examples
Each candidate example is derived from a verified **multi-position dispute sugya** (target: `>= 2` explicit competing legal/interpretive positions $A_1, \dots, A_m$ answering the same `question` node or opposing `claim` node):
- Extract a tuple $(q, \mathcal{A}_q, s, y_{q,s}, m_{q,s})$ where $q$ is the question/topic text (Hebrew source excerpt + normalized problem statement, **excluding** the scholar's name or verdict), $\mathcal{A}_q = \{a_1, \dots, a_m\}$ is the set of available competing rulings/interpretations present in that sugya (typically $m \in \{2, 3\}$), $s$ is the canonical scholar ID, and $y_{q,s} \in \mathcal{A}_q$ is the position held by $s$.
- Restrict initially to **symmetric dispute pairs/triples** where alternatives are mutually exclusive (`מחלוקת`, `פליגי`, `איתמר`, `איפוך` resolved). Exclude simple complementary explanations (`לא פליגי` / `מר אמר חדא ומר אמר חדא`) from forced-choice accuracy unless modeled as multi-label.

### (2) Representing Questions and Answer Alternatives
- Never encode raw label indices (`option 0` vs `option 1`) as fixed semantics; enforce **option-permutation invariance** (as validated in PR #8): score each alternative $a_j \in \mathcal{A}_q$ independently as $f_\theta(x_q, x_{a_j}, h_s)$ and normalize via softmax over $j \in \{1, \dots, m\}$.
- Mask all speaker names, patronymics, era markers, and post-hoc editorial verdicts (`הלכתא כ...`, `תיובתא`) from $(x_q, x_{a_j})$ before embedding/featurization so the model cannot cheat by memorizing name-to-position clichés.
- Evaluate frozen multilingual/Hebrew text embeddings (e.g., E5/LaBSE/BGE-M3 or TF-IDF/BM25 lexical + structured halakhic-concept features) with **no gradient leakage** from held-out tractates.

### (3) Constructing Individual Scholar Histories $H_s$
- Represent scholar $s$'s history as a set of **preceding/other-cluster** tuples $\{(q', \mathcal{A}_{q'}, y_{q',s})\}$ strictly outside the target sugya cluster.
- Test learning curves over nested history sizes $k \in \{0, 4, 16, 32, 64\}$ (matching the corpus's empirical support where 33–55 verified scholars will exceed $k=32\text{–}64$).
- Include structured **methodological features** alongside text: e.g., tendency toward stringency vs leniency (`לחומרא`/`לקולא`), literal vs expansive interpretation, sensitivity to scriptural `גזרה שוה`/`סברא`, and prior dispute alignment/opposition with frequent interlocutors (`אביי–רבא`, `רב–שמואל`, `רבי יוחנן–ריש לקיש`).

### (4) Separating Own Positions from Transmitted Positions
- Enforce a strict provenance flag on every scholar-position edge:
  - `direct_own`: `holder == s` and no distinct `transmitter` (18,409 provisional records).
  - `transmitted_attributed`: `holder == s` via distinct `transmitter == t` (`אמר רב יהודה אמר רב` → 1,708 provisional records).
  - `transmitter_role`: `t` transmitting `s`'s view (104+ records).
- **Rule**: Primary models train and evaluate scholar $s$ ONLY on `direct_own` records (or explicitly separate `direct_own` vs `transmitted_attributed` strata in ablation). Never credit a transmitter $t$ with holding $s$'s substantive view as $t$'s own personal preference, and explicitly report sensitivity when `transmitted_attributed` is included (crucial for 1st-generation Amoraim like `רב` where 38.4% of appearances are transmitted!).

### (5) Handling Anonymous Stam and Ambiguous Attributions
- **Anonymous Stam (`סתם`, `12,534` records)**: Do NOT discard Stam; use Stam arguments and resolved consensus outcomes strictly to estimate the **population/shared baseline** $g(x)$ (and the background legal framing of $q$), NEVER as an individual scholar's personal history.
- **Ambiguous / Compound / `חד אמר` / `ר״ל` / `ר״א` (`349` records) / `רבה` vs `רבא` co-occurrence (`72` units)**: Exclude completely from primary evaluation splits until textual witnesses or continuation checks resolve attribution; track an explicit `exclusion_audit` count so no silent cherry-picking occurs.

### (6) Preventing Data Leakage Across Questions and Scholars
- **Sugya Equivalence Groups (Parallel Clustering)**: The Talmud repeats identical disputes across multiple tractates (`סוגיות מקבילות`, e.g., Rav–Shmuel or Abaye–Rava parallels appearing in 2–6 tractates). Before splitting, cluster all units across all 37 tractates by shared source quotes, shared scholar-pair + topic n-gram similarity, and cross-reference links into **Sugya Equivalence Groups**.
- **Two-axis strict splitting**:
  1. **Group-level split**: All parallel occurrences of the same sugya belong strictly to the same fold (Train / Dev / Test).
  2. **Cold-start scholar & cross-tractate split**: Evaluate BOTH *seen-scholar / unseen-sugya-group* AND *new-scholar (history-only at test time, unseen during shared parameter fitting) / unseen-sugya-group*.

### (7) Generalization Tests Across Tractates and Generations
- **Leave-One-Seder-Out / Cross-Tractate Transfer**: Train shared representations on Sedarim *Moed* + *Nashim*, evaluate on *Nezikin* or *Kodashim* to test whether decision signatures generalize across halakhic domains (ritual vs. civil/sacrificial law).
- **Cross-Generation Transfer**: Test whether shared models fitted on Tannaim / early Amoraim (Generations 1–2: `רב`, `שמואל`, `רבי יוחנן`) transfer to later Amoraim (Generations 3–5: `אביי`, `רבא`, `רב פפא`, `רב אשי`) or vice versa, and compare within-pair (`אביי–רבא`) vs cross-pair predictability.

### (8) Model Comparison Protocol
Before accessing any held-out test labels, freeze a protocol comparing:
- **B0 / B1**: Uniform / empirical global option-frequency baseline (invariant to option order).
- **B2**: Text-only shared predictor $P(y \mid q, \mathcal{A}_q)$ (no personal history).
- **B3**: Personal bias / global tendency offset + B2 (captures scholar-level stringency/majority preference without question-specific interaction).
- **Controls**: (a) **Matched-other-scholar donor history** (same $k$, same generation/tractate availability), (b) **Shuffled-history permutation** within scholar.
- **Candidate Interaction Models**:
  - Low-rank bilinear / residual interaction (with strong shrinkage & adaptive evidence gating),
  - Hierarchical Bayesian scholar-trait model (posterior shrinkage toward generation/era prior),
  - Relational/Graph-augmented predictor using the scholar's historical agreement/opposition graph (`co_occurring_scholars` restricted strictly to training/history clusters).
- **Primary Evaluation Metrics**: Paired per-scholar mean natural-log loss (NLL) reduction over B2, B3, and Matched-Donor with 2,000-draw scholar-cluster bootstrap 95% CIs, supplemented by calibration (ECE), Brier score, and accuracy.

## 4. Minimum Independently Verified Dataset Needed Before First Model Training

Do **NOT** train or tune models on unverified provisional data. Minimum threshold for the **first meaningful Talmudic decision experiment**:
1. **At least 25 distinct canonical scholars** each with **$\ge 32$ independently verified `direct_own` dispute units** spanning **$\ge 3$ distinct tractates** (and **$\ge 800$ distinct verified Sugya Equivalence Groups** total across $\ge 10$ tractates spanning at least 3 Sedarim).
2. **Zero unresolved attribution/text flags** (`רבה/רבא`, `איפוך`, `חד אמר`) in the evaluation set, with independent human or high-rigor dual-agent source verification reaching **$\ge 95\%$ agreement** on speaker + position polarity.
3. **Current status**: On provisional data alone, `55` scholars already exceed $\ge 32$ units across $\ge 2$ tractates (`33` exceed $\ge 64$), and `1,359` multi-scholar dispute units exist — proving the **corpus scale is already sufficient once verified**, while **independent source verification & parallel-sugya clustering** remain the gating prerequisites.
