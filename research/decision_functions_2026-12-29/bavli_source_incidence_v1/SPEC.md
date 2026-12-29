# Source-incidence and text-preservation specification

Date: 2026-12-29. Status: prospective. This is a bounded data/representation investigation following PR #56, not a predictive-model run. No scientific parameter fits, encoder tuning, or repeat of the 108 optimization fixtures are authorized.

## 1. Purpose and immutable inputs

Answer two questions: can a source-faithful text transformation preserve the distinctions needed for retrieval; and can source-based discovery produce repeated, independently supported decisions for a feasible scholar–problem experiment?

Start from the assignment commit based on PR #56 `5c01c723975430b528508d58bfe9f5ad0813897f`. Keep `local01` immutable. Its outcome remains `REFERENCE_INSUFFICIENT_FOR_PRIMARY`, with no estimate of personal-history performance. PR #32 remains primary failure; PR #20/#27 and PR #18 retain their existing states. Do not merge or change repository visibility.

Reuse PR #53 integration `a8e086d5a8bb8fed8e001ad62a21014c2629a5fd`, release `bavli_v1_c3925a513961`, and its verified source corpus. Do not refresh producers or apply pending repairs. Respect all holds, restrictions, immutable source files, independent production ownership, and original admission/eligibility guards. Full releases, source packets, labels, and model caches remain outside Git. Use configurable paths rather than assuming a new host has the original F: drive.

Published and private artifacts have different byte domains. Read the additive public digest reconciliation. Future public receipts hash exact UTF-8/LF published bytes and are read back from GitHub; private native-byte hashes are separately labeled. Never silently normalize a file while claiming its raw-byte hash matched.

## 2. Parallel lanes and finite budgets

Lane A uses already exposed cases to repair text views and perform one controlled development retrieval comparison. Lane B inventories recurring source decisions and conditionally constructs a new paired reference. Their exposure ledgers must be reconciled before selecting fresh Lane B packets. Small query-schema and receipt fixes are permitted in Lane C without optimization.

| Work | Ceiling |
| --- | ---: |
| Mechanical legacy transformation audit | All 661 original indexed views |
| Source audit of legacy displayed cases | 108 previously exposed families |
| Fixed retrieval queries / candidate IDs | 20 / 661 |
| New displayed retrieval pairs / grading judgments | 240 / 480 |
| New encoder inputs | 2,200; one unchanged encoder revision |
| Source-discovery calibration windows | 24, development only |
| Fresh validation packets commissioned | 240, six batches of at most 40 |
| Initial paired readings for calibration + validation | 528 maximum |
| Extra scoped adjudication cases | 80, including weak links/identity/overlap |
| Source context per packet, including expansions | 120 distinct segments and 4,000 whitespace-delimited source words |
| Aggregate reader-delivered source words | 600,000 across source audits, calibration, validation, and adjudication |
| Assignment-solver calls / seconds per call | 16 / 120 |
| Predictive/parameter-training fits | 0 |

Charge a packet when assigned, not when retained. Exclusions, merges, context failures, and duplicate discoveries do not refund the packet budget. Count overlapping words again when delivered in another packet or to another reader; report actual tokenizer counts separately when available. Additional source expansion consumes both packet and aggregate limits. Never truncate a case into apparent sufficiency: unresolved over-budget context is queued and excluded from scored eligibility. Budgets are engineering ceilings, not statistically powered sample sizes.

No model/provider search, paid external model API, external corpus upload, or corpus-wide LLM annotation sweep. Existing authorized AI sessions may perform the bounded readings. If required private artifacts are missing, finish public replay and runnable preparation, then name the exact access obstruction; do not fabricate readings or text results.

## 3. Lane A: recover meaning before comparing representations

### A1. Reconstruct the transformation path

For all 661 indexed IDs, reconstruct the original producer question bytes, legacy processed bytes, and exact encoding-input hashes. For each legacy deletion record the alias, alias category/provenance, matched substring, original offsets, source/record ID, and resulting hash. Link an exact source interval only where alignment is justified. Identify the actual deletion behind query 22 and the other reported negation losses; do not infer the alias from the aggregate report.

Trace source text → producer question → normalized/masked question separately. A defect already present in a producer paraphrase cannot be repaired merely by changing the name masker. Source-check up to the 108 already exposed displayed families, including all 20 queries, within the declared context budget. Preserve source-faithfulness uncertainty.

### A2. Replace indiscriminate alias deletion

Define typed transformations:

- Source-aligned text: edit only an occurrence-specific span independently supported as a personal name in that occurrence.
- Producer paraphrase: source offsets do not automatically apply. Require a verified local name span with linked source evidence; otherwise retain the text and mark unresolved identity residue.
- Neutral task formulation: render from reviewed problem/condition/proposition fields, without holder identity or target-choice markers, and retain a transformation map.

Unresolved aliases are discovery hints, never global deletion instructions. Use an edit allow-list and offset/character mapping. Except for explicitly declared Unicode/punctuation normalization and approved name spans, non-authorized text must survive. Check negation, conditionals, quantities, legal actors, scope, and conclusion markers at occurrence level. Equal token counts are not a semantic preservation proof. Hebrew combining marks and prefixes require explicit tests.

Ambiguous spans fail the identity-removal contract. Retain raw text and flag it rather than guessing. The new retrieval arm may therefore be a **partially audited span-policy view with raw fallback**, not a fully anonymized benchmark. Report how many views were source-audited, edited, left raw, and still contain identity cues. Such fallback is not automatically eligible for later scholar prediction.

### A3. Freeze one development comparison

Freeze transformation rules, query/candidate IDs, unresolved-span handling, and grading instructions before inspecting new rankings. Preserve the original 20 query IDs and 661 candidate IDs, including their original selection bias. Do not reselect queries, deduplicate again, repair only bad-performing cases, or search for better rankings.

Compare exactly:

\[
R_{legacy}:q_{legacy}\to I_{legacy},\quad
R_{raw}:q_{raw}\to I_{raw},\quad
R_{span}:q_{span}\to I_{span}.
\]

Use the original TF–IDF settings and `intfloat/multilingual-e5-small` revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`, with the same tokenizer, query prefix, pooling, and normalization. Reuse embeddings only on exact input/configuration hash matches. Fit TF–IDF separately to each fixed-arm candidate corpus with identical settings; account for these unsupervised vocabulary fits separately from zero predictive fits. Preserve the old result from saved arrays; recomputation is a labeled reproducibility check, not a replacement result.

New raw/raw and span/span outputs contain at most 240 displayed pairs before deduplication. Deduplicate by query-text hash plus candidate-text hash, not source IDs. Two clean readers receive text and the frozen 0–3 rubric without method, view-arm, score, or rank. Use the prespecified minimum of their two grades as conservative resolution and report each reader separately. Reuse an old grade only if the exact displayed pair and rubric are unchanged. New neighbors outside the source-audited set receive displayed-text relevance judgments, not implied source-truth validation.

Report useful top-three slots, queries with a useful result, raw-to-span changes, condition compatibility, identity residue, and disagreement. Do not report exhaustive recall. High cosine similarity for opposite conclusions is not automatically failure: they may be useful analogues. The target is preservation and usable recognition of the changed condition, not an arbitrary minimum distance for negation.

All newly inspected results and source context become exposed development material. Synchronize this ledger before Lane B's fresh selection. A changed text version does not reset a family's exposure.

## 4. Lane B: source-based incidence before expensive review

### B1. Census and limited development discovery

Scan the same pinned source/annotation inventory using deterministic, inspectable discovery methods. Include effective positions, claims, explicit attributions, argument relations, and source locators beyond `decision_candidates`. Scholar-name co-occurrence and disagreement formulas may nominate a window; neither establishes a dispute, holder, or chosen position.

Keep tiers separate: name mention; attributed proposition; prospective competing-decision problem; independently source-reviewed task. Keep exact canonical holders, speakers/reporters, and ambiguous identities separate. Do not merge people by literal spelling alone or turn unknown transmission into absence.

Use at most 24 calibration windows to understand missing relations, aliases, source boundaries, and alternatives. Prefer already exposed cases where informative. These are development only and do not count toward the fresh validation witness. Independent readings and all source expansions consume the stated budgets. Freeze the subsequent topic scope, discovery rules, registry policy, candidate priorities, and graph-checking code after calibration and before fresh validation.

The content scope remains civil/property decisions, prayer, and festival/Shabbat procedure. Do not equate that scope with the old nine-tractate allow-list. Include other permitted locations when their content fits and their scoped restrictions permit use. Held or unresolved scopes remain excluded from the eligible planning graph. A restriction may be recorded diagnostically without claiming it has been cleared.

### B2. Explain filter losses

Publish an ordered funnel and eight prespecified one-factor diagnostic comparisons for: candidate-table dependence; nine-tractate-only components; exact-role/identity filtering; compact focal length/span; single-tractate focus; disjoint reading-context buffers; exclusion of all external weak links; and producer quality flags. Report persons, prospective problem units, families, edges, and degree distributions at each stage. Effects overlap and are not additive causal contributions.

Diagnostic counts may expose uncertainty, but do not grant eligibility. Exposure, holds, unresolved identity, actual shared-case leakage, and semantic review requirements are not relaxed. Preserve existing strong components; do not split them to increase N. Existing components of at least 500 units stay outside the original primary-planning witness. Longer or multi-interval source contexts are allowed within the new explicit reading budget. Shared reading buffers are evaluated separately from shared problem/answer evidence; merge or quarantine genuine or unresolved relevant overlap.

The old 20-segment, single-tractate, and disjoint ±5-window rules are implementation filters being changed prospectively. Record the change; never retrofit it into local01's result.

### B3. Use a problem-aware incidence structure

Let \(S\) be candidate canonical scholars, \(P\) registered prospective problem units, \(G\) conservative source families, and \(g(p)\) the family of problem \(p\). Store candidate edges

\[
E\subseteq S\times P.
\]

An edge has source locator, role/identity evidence and review tier, but no chosen-answer value in the planning file. Preserve alternative candidate identities explicitly. Do not create the planning graph by pooling all holders from unrelated problems in the same family: the original study permits at most one task menu per family.

For the five blocks \(B=\{B_0,D_H,D_Q,T_H,T_Q\}\), let \(x_{pb}\) select a problem and block. Require

\[
\sum_{p:g(p)=g}\sum_b x_{pb}\le1\quad\text{for every }g.
\]

Let \(z_{sc}\) assign each scholar to at most one background/development/evaluation cohort. For candidate edge \((s,p)\), \(w_{spb}\) represents contribution to its cohort's block, with

\[
w_{spb}\le x_{pb},\quad w_{spb}\le z_{s,c(b)},\quad
w_{spb}\ge x_{pb}+z_{s,c(b)}-1.
\]

Every selected problem/block must contribute an observation. Every counted cohort scholar must actually contribute. Enforce the original floors: 100 background observations in 40 families and at least five scholars; 5–10 development scholars and 10–20 evaluation scholars, each with at least four independent support and four query families; and at least 40 evaluation-query families. Availability may exceed four supports, but a later K=4 learner receives exactly four labels.

The witness selects at most 240 fresh families because that is the validation ceiling. It must also fit the declared source-reading budgets. Publish chosen problems, families, cohort assignments, contributing edges, exposure exclusions, and unresolved assumptions. A separate checker must validate the witness without answer values or model fitting. A valid deterministic greedy construction is acceptable; a failed heuristic is not an infeasibility proof. Solver calls use frozen settings and explicit time/status accounting.

Distinguish `CANDIDATE_WITNESS_FOUND`, `REGISTERED_FRAME_INFEASIBLE`, `BUDGET_INSUFFICIENT`, and `SOLVER_UNRESOLVED`. A candidate witness is optimistic metadata feasibility, not a valid historical reference. The discovery graph need not contain every source-supported edge; failure on it does not prove corpus-wide impossibility.

Also publish descriptive coverage for fixed-scholar/new-problem studies, including Rav and Shmuel where identities are established. The 92-family requirement belongs to the original cold-person five-block design, not to the general idea of learning a scholar's function. If only a narrower regime is supported, propose its new estimand and future protocol explicitly. Do not lower the old floors, label the old study successful, or execute that alternative here.

### B4. Conditional fresh source validation

Commission large paired review only after an outcome-blind candidate witness is checked. Freeze a deterministic candidate selection/repair ordering based on incidence, source evidence, and reading cost. Use at most 240 fresh packets in six batches of 40. If no witness is found or a registered-frame obstruction is certified, finish the census and stop this large-review stage; Lane A still proceeds.

Two clean sessions receive source plus sufficient context and blank schemas, without producer labels, each other's reading, prior coordinator reasoning, or predictions. Seal readings before comparison. Restore the original task requirements: coherent question; material conditions; two to four genuinely competing alternatives; unique supported holder choice; stage, transmission, reversals/versions, and source provenance. Review all incident weak links within the 80-case adjudication reserve; unresolved issues quarantine the affected component. Strong families cannot be split by packet IDs.

Create self-contained neutral proposition alternatives, not bare yes/no strings for an answer-only semantic embedding. Retain actor, action, necessary conditions, and conclusion. Preserve a meaning map between source positions and candidate IDs. A polarity reversal of the question requires an explicit candidate/choice mapping; never carry over a yes/no index automatically. Keep the chosen holder label out of the neutral renderer. These alternatives carry contextual semantics, so a future answer-only baseline is not claimed to be wholly independent of the question's subject matter.

New records have their own AI-reference namespace, source evidence, independent reading/adjudication state, `human_validated=false`, `production_admitted=false`, and scoped experimental-use contract. Original corpus eligibility and existing evaluator guards remain unchanged. The present assignment permits construction and readiness analysis; no predictive fitting is authorized even if a witness is obtained.

After each batch update the reviewed problem-level graph and run the independent witness checker. Use only review validity/incidence, not chosen-answer frequencies or prediction difficulty, to select the next registered batch. Stop at the first reviewed witness satisfying every original floor and source/identity/view requirement, or at the review/resource cap.

An early count stop is valid when

\[
F_{eligible}+R_{max}<92,
\]

where \(R_{max}\) is the maximum additional independent families that the remaining budget can supply. More detailed impossibility claims must be limited to the frozen registered frame or a documented conservative completion envelope. Discovery can miss edges; do not treat it as a complete upper bound on the entire corpus. A timeout remains unresolved. Report the exact limiting scholars, problem units, and blocks where possible.

## 5. Lane C: small prerequisites, no fitting

Add a strict query-key-only schema at the preparation boundary. Reject mappings that can carry labels, extra fields, malformed/duplicate keys, and accidental unused secondary-support labels. A small dedicated contract test should demonstrate that the labeled-dictionary example fails before feature construction. Do not rerun optimizer fixtures for this interface change. Document the remaining separate-scorer, real supervisor, manifest, checkpoint, and optimizer-evidence work; do not claim it is complete from this guard alone.

Make new receipt writers explicit about UTF-8/LF versus native private bytes, and verify published bytes after upload. Preserve the original 17 hashes and local01 files. The additive reconciliation already supplied with this assignment is the starting evidence.

## 6. Deliverables and interpretation

New code belongs under `labs/bavli_source_incidence_v1/`; any small shared guard change is isolated and documented. New results belong under a new `runs/` directory here. Do not write results into local01.

Deliver a transformation trace and contract; regression/coverage report; frozen retrieval-arm manifest; new paired grades/results; identity registry and incidence tiers; filter-loss census; calibration/exposure ledger; problem-level graph and witness/checker or scoped obstruction; commissioned-packet ledger; paired reference and excluded-case reasons when commissioned; resource and public-byte receipts; `AGENT_REPORT.md`; and `NEXT_HANDOFF.md`.

Separate four outcomes: meaning preservation; retrieval on the fixed development inventory; candidate graph feasibility; and source-reviewed reference feasibility. A reviewed witness is a data-readiness milestone, not a result for personal prediction. All readings and derived labels remain AI interpretations. No historical model hypotheses are inserted into source attribution tables.

Publish a new draft execution PR and a concise issue #2 update; read them back. Nothing merges. The next handoff should propose the appropriate predictive regime from the observed graph and reference, explicitly stating which original conditions remain unmet and which real-run engineering remains unfinished.
