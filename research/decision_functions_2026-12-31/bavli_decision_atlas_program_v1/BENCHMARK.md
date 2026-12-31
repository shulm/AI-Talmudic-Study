# Conditional exploratory benchmark

This is an executable stage of the atlas programme. It uses **only the new development bank** and its explicit `atlas_v1_exploratory_only` permission. It does not use the protected reserve, alter S01's original permissions, repeat an old study, or test the old five-block allocation.

## 1. Target and limits

Predict a documented position attributed to an already observed textual scholar cluster on another development problem family, given four reviewed history observations.

This is agreement with a scoped AI research reference. It is not human-certified truth, historical psychology, transfer to entirely new historical persons, or independent confirmation. Prior development exposure and exploratory selection are disclosed.

Score only maintained or explicitly qualified, single interpretable positions in a coherent two-to-four-proposition problem. Textual cluster links must be supported by the new identity review; historical identity is reported separately. Exclude unresolved material interpretation, source integrity, polarity, identity, continuation, scope or dependency. No single-position records forced into menus.

## 2. Freeze reference, folds and episodes once

After all source work, identity and dependency reconciliation, choose one eligible focal problem per conservative family by source order then ID. Count one observation per holder-family. Components with at least 500 source units are excluded. Resolve weak links or conservatively group them; unresolved separation cannot enter scoring.

Select at most 30 supported textual clusters from the predeclared dossier targets, ordered by eligible development-family incidence then ID. This is an outcome-independent eligibility rule. Never select identities by preference direction or model performance.

Assign entire development dependency components to three outer folds with the stable program hash, modulo three. All scholars and versions within a component share the fold. No reseeding, balancing by answer, moving cases to fill a floor or searching for a passing split.

For each target cluster and outer fold:

1. Select exactly four target history families from the other two folds using the stable hash over target ID, fold and family ID. No query-answer or history-choice values enter selection.
2. For every other eligible cluster with four available training-fold families disjoint from the target history, form its four-item donor history with the same rule.
3. Choose one donor using neutral question/condition metadata only: minimize L1 distance between the normalized domain-count vectors of the two four-item histories; then minimize mean token-length difference; then canonical ID. Do not match on answers, correctness or outcome polarity.
4. Define common background by excluding the target and donor clusters entirely, the outer test fold, and both sets of history dependency components. This gives all compared methods the same population evidence and prevents hidden additional personal labels.
5. Require at least 50 background holder-family observations from at least 20 independent components. Otherwise this target-fold episode is structurally ineligible before any score.
6. Query all eligible target observations in the held-out fold, one per selected family. No additional target or donor labels are accessible to the learner.

A target-fold combination with fewer than four eligible target-history families, no donor with four eligible disjoint history families, no held-out target queries, or insufficient common background is structurally ineligible. Freeze its reason. Do not reduce history size, borrow query-family observations, replace donors after reading positions or change folds.

Write the episode list, history IDs, donor IDs, background membership, queries, folds, admission receipts, code/config hashes and pending-attempt ledger to BENCHMARK_FREEZE.json before training or producing predictions. Evaluation labels remain in a scorer-only artifact.

### Fixed execution gate

Run the benchmark only if this single frozen episode construction supplies:

- At least 10 distinct target textual clusters.
- At least 100 query holder-family observations.
- At least 50 distinct query dependency components.

These are operational minimums, not a power calculation. A failed gate produces a measured insufficiency report and leaves the mandatory atlas work complete. Do not lower the gate or draw another split. Query labels are not inspected to decide the gate.

## 3. Neutral features and information budget

Allowed query fields are neutral question, material conditions and all candidate propositions. Target identity is an opaque routing key for supplying the four-item history; it is not a lexical feature. Source references, names, producer IDs, evidence quotations, reasons supporting a chosen answer, correctness flags and chosen-option fields are forbidden in query features.

The neutral input builder receives no selected-choice field. Preserve material conditions, negation and polarity. Record approved transformations and independent semantic checks. Full propositions may contain question context; the summary baseline below is therefore not claimed to be entirely question-information-free.

Counterbalance menu ordering with a deterministic family-level hash independent of the chosen answer. Track the proposition permutation. Query-option permutation must permute predicted probabilities accordingly.

Use character TF-IDF with `char_wb` n-grams 3–5, sublinear term frequency, L2 normalization, maximum 20,000 features. Fit one vocabulary per target-fold using only its common background neutral question/condition and all-proposition text. Transform histories and queries with that vocabulary. Do not use the explorer's all-corpus index, a global vocabulary or a test-fitted embedding.

Let v(q) denote the vector of question plus conditions, and v(a) the vector of a standalone proposition. If either vector has zero norm, define its cosine similarity as zero. No new encoder download, fine-tuning or external model prediction.

## 4. Five fixed probability methods

All methods score exactly the same frozen queries and menus.

### U: uniform

Probability 1 divided by the number of alternatives.

### P: pooled question-and-option scorer

For each background observation and each of its candidate propositions, form sparse features

`x(q,a) = [v(q), v(a), v(q) elementwise-multiplied-by v(a)]`.

The binary training target is one for the documented chosen proposition, zero for the other supplied propositions. For option j of background observation i, use sample_weight w_ij = 1 / (N_c(i) * |A_i|), where N_c(i) is the number of eligible background holder-family observations in i's dependency component and |A_i| is its menu size. Summing over options and observations gives each component aggregate weight one.

Fit one L2 logistic regression with C=1, intercept enabled, no class reweighting, maximum 1000 iterations and tolerance 1e-4 using the installed CPU library. Freeze solver and version before fit; use a deterministic supported solver. No parameter search. At query time apply softmax to its option logits to obtain the local-menu probability vector P(a).

This is a deliberately transparent shared baseline, not a claim that character features capture every relevant distinction.

### S: own-history summary

For each permitted history item i with chosen proposition a_i+ and alternative set A_i, compute the contrast:

`d_i(a) = cosine(v(a),v(a_i+)) - mean_{b in A_i except a_i+} cosine(v(a),v(b))`.

Let `r_S(a)` be the unweighted mean of these four contrasts. Define

`S(a) = softmax(log(max(P(a),1e-12)) + r_S(a))`.

This pools history without weighting by similarity to the query question. Candidate proposition meaning still includes conditions; no universal yes/no polarity is assumed.

### O: own history conditioned on the question

Set `w_i = max(0, cosine(v(q),v(q_i)))`. Let `r_O(a)` be the weighted mean of the four contrasts. If all weights are zero, use the unweighted summary and record the fallback.

`O(a) = softmax(log(max(P(a),1e-12)) + r_O(a))`.

### D: matched donor history conditioned on the question

Use the identical O formula and the preselected donor's four history items, retaining exactly the same population scorer and vocabulary. No extra donor labels are available.

The history multiplier is fixed at one. There is no temperature/blend tuning, alternative model search, selection of a better donor after scoring or extended history lookup.

## 5. Metrics, interpretation and diagnostics

Primary descriptive metric: mean query negative log likelihood, first averaging observations within independent query component, then equally across components. Report macro-cluster results separately. Report multiclass Brier score as the sum of squared class-probability errors, accuracy, sample counts, zero-vector rates and history fallback rates.

Predeclare paired differences P minus O, S minus O and D minus O in loss. Positive means the own question-conditioned method has lower loss. Provide 2,000 paired bootstrap resamples of complete query components, with fixed seed, and per-cluster/domain summaries where counts permit. These intervals are conditional descriptive uncertainty for this fixed AI reference and development experiment; they do not include source-annotation, model-selection or historical-identity uncertainty.

Do not estimate a psychological trait from option index. Do not extrapolate targeted review yields to the corpus. A gain in O versus D would be exploratory evidence in this reference only. A lack of gain would not prove that every richer decision-function model fails.

Before fitting, use constructed or exposed tests to verify: query labels cannot cross the feature interface; exactly four histories are used; target/donor extra labels and query components stay outside background; vocabulary is training-only; option permutation is respected; condition/negation edits are logged; family grouping includes all scholars and versions. Reuse relevant existing fixtures without repeating old scientific runs.

After a new post-freeze semantic or dependency problem is discovered, preserve the frozen result, mark affected analyses invalid/unresolved, and report it. Do not silently replace, repartition or refit.

## 6. Compute and delivery

At most 30 targets times three folds = 90 population-estimator fit attempts. S/O/D require no separate supervised fit. Failed, interrupted and nonconvergent attempts consume their recorded attempt and measured resources; do not reset counters or retry scientific fits. A pre-fit input-construction error may be corrected before any fit starts, with the incident preserved.

Total benchmark CPU ceiling is eight hours within the 24-hour programme ceiling, with the same 8 GiB process-tree RAM limit. Persist each attempt start, end, status, CPU and artifacts. Unknown expenditure remains unresolved before further fit scheduling. No paid inference, new model downloads, neural training, allocation solver or old fixture optimization.

A nonconvergent or missing frozen episode means the full benchmark is incomplete; any complete-case table is explicitly partial and not a replacement primary result. The atlas may still be complete.

Deliver the frozen design, episode and permission manifests, code/version receipt, attempt ledger, probabilities, metrics, paired differences, limitations and a future-confirmation proposal. Keep source-bearing predictions and labels private. Publish aggregate results and reproducible interfaces. The reserve remains unopened and unscored.
