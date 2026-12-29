# Experimental specification: Bavli decision geometry pilot v1

Status: **prospective and exploratory**. This document authorizes a bounded empirical investigation, including within-pilot supervised fitting on a genuinely new AI-reviewed reference. It does not authorize production admission, corpus repair replay, external paid model calls, or another synthetic confirmation.

## 1. Research object and estimand

Represent a task observation as

\[
d_i=(q_i,c_i,\mathcal A_i,s_i,y_i,\pi_i),\qquad y_i\in\mathcal A_i.
\]

Here \(q_i\) is a neutral problem, \(c_i\) contains relevant conditions, \(\mathcal A_i\) is a supplied set of two to four competing conclusions, \(s_i\) is the reviewed position holder, and \(\pi_i\) preserves source and transformation provenance. Candidate indices are local to their menu. They are never common decision classes across sugyot.

The target is

\[
f_s(a\mid q,c,\mathcal A,H_s),\qquad
H_s=\{(q_j,c_j,\mathcal A_j,y_j)\}_{j=1}^{K}.
\]

The primary total available labeled history is \(K=4\). Retrieval may select or weight items inside this set; it may not inspect an unreported larger personal history. The population model must not train on other labels of a development or evaluation scholar. Missing recorded positions are not negative labels. Daf order supplies no chronology for this experiment.

The primary predictive estimand is the equal-family mean observed-choice NLL, on a fixed held-out scholar panel and fixed histories:

\[
L(m)=\frac1{|G|}\sum_{g\in G}\frac1{n_g}
\sum_{i:\,g(i)=g}-\log p_m(y_i\mid q_i,c_i,\mathcal A_i,H_{s_i}).
\]

Every compared method scores the same rows and menus. Report per-scholar and macro-scholar results separately; the primary statistic does not give every scholar equal weight. This is agreement with an AI-reviewed reference, not a measurement against a synthetic oracle or human-certified historical truth.

## 2. J0: immutable inputs and access

Read repository `AGENTS.md`, the root handoff, this assignment, the pinned PR #53 follow-up, and PR #32's final status. The root handoff may contain older prospective modeling instructions; PR #32's immutable final evidence establishes that the 82-world confirmation is already complete and failed.

Use integration commit `a8e086d5a8bb8fed8e001ad62a21014c2629a5fd`, release `bavli_v1_c3925a513961`, and its pinned `inputs52.json`. Verify the declared content/manifest digests from `DESIGN.json` using the release's documented table/content procedure. These are not interchangeable with a raw SQLite-file hash; record any file-byte digest separately. Do not chase moving producer branches. Preserve the requested PR #51 snapshot for comparison; do not merge PR #51 or #53.

Locate the full SQLite/JSONL release and authorized local source corpus. Reuse verified artifacts; rebuild once only if necessary. Source-free degraded mode cannot establish source alignment or task labels. If source access is missing, complete metadata/schema/CLI inspection and prepare executable packets, then report the exact required path or artifact. Do not claim text experiments ran on unavailable text, and do not replace source with recalled passages.

Compute a funnel from actual joins: source families, question menus, position holders, unique holder–family observations, role/identity uncertainty, conditions, argument stage, transmissions, exclusions, and candidate support/query coverage. Report differences between heterogeneous record counts and the required observation counts. This is a feasibility audit, not a new full-corpus extraction assignment.

Respect source immutability, producer ownership, pending repair preconditions, and all scoped restrictions. In particular preserve the Sanhedrin expansion hold, held Megillah coordinates, Avodah Zarah attribution/dedup scope, unavailable Bava Batra comparators, Chagigah/Tamid admission separation, and occurrence-level review/scope qualifications. Inspect each restriction's actual scope. Exclude specifically held or unresolved scopes from scored endpoints unless their recorded terms clearly permit the proposed use; this pilot does not clear a hold.

## 3. J1: immediate text and retrieval experiments

Run these before deciding whether the prediction reference is large enough.

### Representations

1. Character TF–IDF: `char_wb`, n-grams 3–5, sublinear term frequency, L2 row normalization, maximum 50,000 features. Record Unicode normalization and the handling of punctuation/vowels. Preserve negation and conditions.
2. One frozen encoder: `intfloat/multilingual-e5-small`. Resolve and record an exact immutable model/tokenizer revision before use. Use attention-masked mean pooling and L2 normalization, 512 tokens maximum, and the official `query:` prefix for this symmetric semantic-feature task. No encoder fine-tuning or search across encoders. A cached exact revision is preferable; one public model download is permitted. Do not send corpus data to a new external service.

Record license, package versions, device, input templates, token counts, truncation, and zero-vector handling. A hidden-layer vector is not assumed to be a validated decision metric. If the encoder is unavailable, complete the lexical experiment and report the missing embedding arm; do not substitute an unregistered model.

### Finite diagnostic workload

- Select at most 10,000 deduplicated question-like text views by a seeded, tractate-stratified, outcome-blind rule. Keep this exploratory index separate from predictive preprocessing.
- Select 20 query families in civil/property, prayer, or festival/Shabbat procedure contexts. Retrieve three neighbors per query under each representation; exclude the query's own strong family. Deduplicate the union, at most 120 reviewed query–neighbor pairs.
- Two separate AI readers, blinded to representation identity and rank, grade each pair: 0 unrelated; 1 same broad topic; 2 useful decision analogue with conditions distinguished; 3 equivalent decision problem and material conditions. Report each reader and agreement, then the adjudicated grades. Relevance at three and the proportion of condition-compatible analogues are valid summaries; exhaustive recall is not available.
- Inspect up to 12 minimal text-pair diagnostics involving negation, a relevant condition change, or role-name replacement. Mark constructed variants as experimental text, not source quotations or historical positions. Report similarity/rank changes and source-review judgments without assuming that every meaningful change must make cosine distance large.
- Quantify truncation, name/attribution residue, intra-word masking damage, near-duplicates, and concentration of neighbors by tractate and producer. Compare raw versus neutralized views on the inspected examples. Record every manually inspected query/result/context family in an exposure ledger.

These judgments are exploratory AI references, not gold labels. Do not evaluate an encoder against parallel groups generated by that same encoder and call this independent semantic validation. Automatic parallel links may be diagnostic features only.

The predictive TF–IDF vocabulary, PCA, and scaling are fitted anew on background training inputs only. Do not reuse an index fitted on all diagnostic texts as predictive preprocessing.

## 4. J2: fresh task reference, with a finite source-review budget

### Sampling and separation

Select a ranked pool of at most 320 new source families using source/identity incidence metadata, topic scope, and fixed random priorities. Use four batches of at most 80. Publish the selection rule and candidate list before reading choices. Stop after the first completed batch for which the split conditions in section 5 are feasible, or after 320 families. Count-based stopping is allowed; prediction-dependent replacement is not.

Exclude all families exposed by the earlier 43-record assessment, PR #53's 60-window reference, this assignment's inspected examples, and J1's manual inspections from fresh held-out histories and queries. Reconstruct exposed source IDs from the cited artifacts; if an exposed passage cannot be mapped uniquely, quarantine all plausible overlapping families instead of claiming freshness. Existing exposed examples are development/regression material only. A quote/source/parallel overlap expands the excluded family; a new identifier does not make old evidence fresh.

For each selected family, provide raw source, sufficient surrounding continuation, and a blank schema to two fresh readers. Use clean sessions with no inherited builder/coordinator conversation, supplying only the reviewer materials. They must not see producer labels, each other's outputs, or model predictions. Seal both readings before comparison. Separate directories/instructions on a shared host are an access convention, not an enforcement claim. Record model identities, instructions, packet hashes, and any exposure violation. At most 640 initial family readings and 80 additional scoped adjudication cases are allowed. The 80-case budget also covers semantic weak-link adjudication beyond the initial packets. Quarantine unresolved cases when evidence or the review budget is exhausted.

### Required task fields

Each retained problem needs a source-supported question, explicit relevant conditions, two to four genuinely competing conclusions under those conditions, a single interpretable choice for each included holder, and sufficient continuation to assess reversals, resolved attributions, rejected assumptions, retractions, and alternative versions. Questions may be explicit or a clearly labeled researcher reformulation; unsupported reconstruction is excluded.

Separate holder, speaker, reporter, and transmission chain. A clearly evidenced transmitted position need not be discarded merely because it is transmitted; its holder and chain must be established. Unknown transmission cannot become absent. Anonymous or ambiguous identities, unresolved versions, multi-answer labels, and non-competing alternatives are excluded from single-choice scoring.

Create a neutral question/conditions/menu view from the reviewed content. Its renderer must receive no holder identity or chosen-answer marker. Use consistent phrasing and span/token-aware masking; log every transformation. Check that conditions, negation, and relevant roles survive, and that the question does not already assert one candidate conclusion. No source address, record ID, scholar name, producer identity, argument explanation, or label field enters model features.

Keep literal evidence, source spans, role decisions, uncertainty, original/neutral views, reader differences, and source hashes in a separate evidence artifact. Source-bearing packets and full corpora remain outside Git. Public derived annotations and compact receipts must follow the project's existing publication practice.

### Experimental use contract

Construct new source-derived records under a new namespace. Required status fields include `reference_origin=independent_ai_source_review`, `human_validated=false`, `production_admitted=false`, review agreement/adjudication state, and a scoped permission for **within-pilot fitting, adaptation, and evaluation**. Preserve every original production eligibility field and exclusion reason. Do not copy existing candidate rows and rename their eligibility flag. Do not weaken or bypass `bavli_dataset/evaluate.py`.

This separate reference may support the new evaluator because its task fields were independently established and its use contract is explicit. It does not admit producer annotations or certify a tractate. Keep proposed corpus repairs in a separate queue; do not apply PR #53's pending repairs.

### Family construction

Begin with the existing conservative leakage components. Add confirmed source overlap, continuations, exact duplicates, parallel versions, and duplicate producer descriptions. Do not split an existing component merely to obtain more data. Existing components with at least 500 units are excluded from this small scored pilot. Review all weak links incident to prospective scored components; resolve them before partitioning, conservatively merge relevant ones, and quarantine endpoints whose separation remains unresolved.

Select at most one task question/menu per resulting source family using a fixed source-order/identifier rule among independently eligible problems. Preserve other reviewed problems as unscored material. Include at most one choice per holder–family pair; multiple passages may support that choice. This prevents annotation density from becoming sample size.

## 5. J3: freeze the incidence graph, information budget, and fit inventory

Complete source review, eligibility decisions, family merging/quarantine, neutral input construction, and token-length exclusions before testing final feasibility or freezing episodes. The section 6 input rules apply during this preparation. Recheck every floor and nested-history requirement after any pre-fit exclusion; use the same frozen assignment rule and report insufficiency if the remaining reference cannot support it. After predictive fitting begins, a newly discovered invalid input or cross-partition overlap invalidates the affected primary evaluation; do not silently repartition, replace rows, or refit.

Choose disjoint background, development, and evaluation scholar sets by a deterministic, outcome-blind graph assignment. Freeze the assignment algorithm and tie-breaking before its execution. It may optimize coverage using IDs, family membership, and incidence counts; it must not inspect which alternative was chosen or model scores.

Assign whole source families to five disjoint blocks: background training; development histories; development queries; evaluation histories; evaluation queries. All opinions/versions in a family stay in its block; observations from the wrong scholar cohort in that block are unused. No held-out scholar labels enter population training, feature fitting, or development selection outside their declared role.

Primary feasibility floors:

| Quantity | Minimum / bound |
| --- | --- |
| Background data | 100 holder–family observations, 40 families, 5 scholars |
| Development panel | 5–10 scholars, each 4 independent support families and at least 4 query families |
| Evaluation panel | 10–20 scholars, each 4 independent support families and at least 4 query families |
| Evaluation query coverage | At least 40 distinct source families |
| Reference review | At most 320 families; no expansion to rescue a result |

Use all assigned query families after fixed duplicate handling, with the same rows for every model. Select four support observations by fixed priorities, independent of choices and query performance. Record the full incidence graph and every unused row/reason. These floors are feasibility conditions, not a power calculation.

If the five-block design is infeasible, finish J1, the reference, funnel, and executable code, and return `REFERENCE_INSUFFICIENT_FOR_PRIMARY`. Do not silently change to known-scholar training, relax the history budget, lower the sample floors, or run the primary under a new interpretation. Propose the smallest concrete data addition needed.

Optional total histories of 8 and 16 are fixed count-qualified subsets of the primary evaluation panel, using nested histories and the same query rows. Extra labels remain in the evaluation-history block. Determine eligibility before predictive fits. Report the K=4 comparator on each secondary cohort as well. No additional source review or hyperparameter search is authorized to obtain a secondary result.

Freeze the reference, five partitions, episodes, complete donor assignments, random-choice corruptions, feature definitions, model revision, hyperparameter lists, numerical tolerances, exact fit IDs/counts, and analysis code in a pre-fit commit. Evaluation-query choices must remain unavailable to the fitting process and must not drive debugging. The fitting process receives only the designated K evaluation-support choices; unused K=8/16 labels are absent from K=4 fitting inputs. Log the actual separation mechanism and its limitations.

## 6. Predictors and controlled model comparison

Let \(\phi\) be the frozen normalized encoder. Encode the neutral question plus conditions and each candidate's text plus candidate-specific conditions separately. Audit all 512-token overflows. Use one source-reviewed concise form where possible; otherwise exclude the task from primary modeling before fitting and record the lost coverage. Never silently truncate away material conditions.

Fit one 16-component, unwhitened PCA on deduplicated background question/answer texts, uniformly over unique texts. Transform question and answer embeddings with the same PCA; normalize the resulting 16-vectors to unit length. Let these be \(z_{16}(q,c)\) and \(r_{16}(a)\). Their first eight coordinates define \(z_8,r_8\), without another normalization. Record rank and zero-vector cases; use deterministic zero coordinates where needed rather than silently changing dimensions.

For each feature map \(x(q,a)\), center across its local menu before scaling:

\[
\widetilde x(q,a)=x(q,a)-|\mathcal A|^{-1}\sum_{b\in\mathcal A}x(q,b).
\]

Estimate each coordinate's RMS from background menus only, with equal family and equal candidate weight. Divide by that RMS. For RMS below \(10^{-8}\), set the coordinate identically zero and log it. Shared semantic coordinates have exactly the same centering/scales in every head. No held-out data fit PCA, TF–IDF, or these scales.

### Population and lexical baselines

- Uniform: \(p_U(a)=1/|\mathcal A|\).
- Lexical: \(p_L(a\mid q)\propto\exp[\beta\cos(\mathrm{tfidf}(q,c),\mathrm{tfidf}(a))]\), with TF–IDF fitted only to background texts and \(\beta\in\{0,1,4\}\) selected on development query NLL.
- Population: \(p_0(a\mid q)\propto\exp g_\theta(q,a)\), using the 33 raw features \([r_{16},z_{16}\odot r_{16},\cos(\phi(q,c),\phi(a))]\), centered/scaled as above. Fit a linear conditional-softmax head with background family-weighted mean NLL plus \(\lambda_0\|\theta\|^2/2\). Fit exactly three candidates, \(\lambda_0\in\{0.1,1,10\}\), select by development query NLL, and do not refit after selection.

### Personal heads

Keep the selected population model fixed. Fit personal coefficients using only the scholar's declared support set, minimizing mean support NLL plus \(\lambda_P\|w_s\|^2/2\).

| Head | Personal score added to \(g_\theta\) | Parameters |
| --- | --- | ---: |
| S8 | \(b_s^\top r_8(a)\) | 8 |
| S16 | \(b_s^\top r_{16}(a)\) | 16 |
| I16 | \(b_s^\top r_8(a)+u_s^\top[z_8(q,c)\odot r_8(a)]\) | 16 |

Apply the prescribed menu centering/scaling to each score feature. S8 is the nested no-interaction baseline; S16 is the equal-parameter capacity control. The answer features contain no concatenated question. Equal parameter count alone does not isolate every difference in inductive bias; both controls matter.

On each development scholar, fit all three heads at \(\lambda_P\in\{0.1,1,10\}\). Select a **single common personal ridge** minimizing the mean of the three heads' development family-weighted NLLs. This avoids choosing the ridge specifically to favor the interaction head. For tied scores within \(10^{-8}\), choose the larger ridge. Use the same tie preference for population ridge; lexical/kernel ties prefer the smaller effect size.

### Query-weighted semantic history kernel

Use full normalized encoder vectors for this nonparametric comparison. A support residual is

\[
v_j=\phi(y_j)-\sum_{b\in\mathcal A_j}p_0(b\mid q_j,c_j)\phi(b).
\]

For the same K available observations,

\[
w_j(q)=\exp\{5[\cos(\phi(q,c),\phi(q_j,c_j))-1]\},\quad
u_s(q)=\frac{\sum_jw_j(q)v_j}{1+\sum_jw_j(q)},
\]

\[
p_K(a\mid q,H_s)\propto\exp[g_\theta(q,a)+\tau u_s(q)^\top\phi(a)].
\]

Select \(\tau\in\{0,1,4\}\) on development query NLL. These are forward evaluations, not fitted heads. This is a kernel/neighbor version of the proposed metric-space approach. It transfers semantic answer residuals; it never votes over unrelated local candidate indices. As a forward-only diagnostic, also replace query weights with uniform weights while preserving the denominator convention.

## 7. Controls and exact execution limits

Evaluate own history, a complete matched donor history, and one fixed random-choice-corrupted history for each personal head and the kernel. The corruption independently draws a legal local candidate uniformly for each support row. Share the same corrupted history across S8, S16, I16, and the kernel; preserve its first four/eight draws in nested K=8/16 histories. Record the fraction of corrupted choices that happen to equal the original choice. Call it **random-choice corruption**, not a label permutation, calibrated null, or proof of the former synthetic safety guarantee.

Choose one minimum-cost donor derangement within the same evaluation panel and K budget. Use only support-question metadata/features: equal-weight normalized tractate-histogram L1 distance and cosine distance between support-question embedding centroids. Resolve ties deterministically; publish costs and residual topic imbalance. No query outcomes or support choice labels enter matching. Recompute within each optional K-qualified panel; if fewer than two donors are available, donor results are NA, with no shorter-history substitution.

Transfer the donor's **whole personal head**, and evaluate it on the recipient's question and menu. Do not copy the donor's own-query probability rows. Recompute donor kernel weights for the recipient question. The population model remains common. This control tests specificity relative to the chosen topical match, not a causal theory of stable scholarly character.

Also produce forward-only I16 predictions after replacing only its personal interaction question vector with a different held-out family question via a fixed derangement. Keep the true question in the population score. Use the existing background scaling. This diagnoses the contribution of personal question dependence; it is not an inferential permutation test.

The exact optimizer inventory is

\[
3+9N_{dev}+6N_{test}+6N_{8}+6N_{16}.
\]

The three population fits and nine fits per development scholar perform selection. For each evaluation scholar/budget, three own-history and three corrupted-history fits are performed. Donor heads reuse those fitted states. Optional cohorts may be empty. There is no final refit, seed sweep, extra encoder, neural fine-tuning, or test-guided retry. Record forward evaluations separately from fits and review calls.

Cap encoded unique text inputs at 12,000 across diagnostics and the pilot; preserve a manifest and caching scheme. Maximum fresh reference review is 320 families, plus the separate J1 diagnostic budget. Tune numerical solver settings only on small constructed fixtures; real background/development data may support forward/derivative checks without optimization. Freeze the solver before the first counted real-data fit. Use float64 for heads, optimization, and metric calculations. Do not use a failed scientific fit as permission to adjust tolerances. Record planned versus completed fits, preserve failures, and return unresolved status if needed. Saved-array verification performs no refitting.

## 8. J4: evaluation and verification

Compute saved per-row probabilities and stable log-softmax values. Calculate observed-choice NLL directly from the saved log probabilities, never by taking a log of an underflowed probability or introducing a retrospective probability floor. Check normalization and consistency of probabilities with exponentiated log probabilities under frozen floating-point tolerances. Report NLL, unnormalized multiclass Brier sum, accuracy, and coverage. Report pre-fit exclusions and any unresolved predictions; do not score only successful rows and conceal a failure. No test-fitted probability calibration or decision threshold is allowed.

Predeclared primary contrasts, all with positive values favoring I16 own history:

\[
\Delta_{pop}=L(p_0)-L(I16_{own}),\quad
\Delta_{nested}=L(S8_{own})-L(I16_{own}),
\]
\[
\Delta_{capacity}=L(S16_{own})-L(I16_{own}),\quad
\Delta_{specific}=L(I16_{donor})-L(I16_{own}).
\]

Report all contrasts and all baselines; do not select a winner on test scores and relabel its comparison primary. Use 2,000 paired source-family bootstrap replicates, sampling whole evaluation families with replacement and preserving every included row in the family. Recompute the equal-family mean statistic with multiplicity. Use the same resample indices for every method and percentile 95% intervals. Intervals are conditional on this fixed panel, these histories, fitted models, and AI reference; they do not quantify new-scholar, reference-label, or refitting uncertainty. No individual-attribution-row bootstrap and no synthetic oracle-gap/contrast-NRMSE criteria apply.

A positive **exploratory interaction candidate** requires valid complete execution and lower interval endpoints above zero for all four primary contrasts. Otherwise distinguish inconclusive intervals, supported generic history calibration, negative interaction comparisons, and protocol/numerical invalidity. This criterion is a prioritization rule for a new independent study, not a confirmatory population claim. Report the forward-only controls even when unfavorable. Do not reuse old `scientific_qualification` flags to certify this task.

For K=8/16, keep all selected settings fixed, report cohort-matched K=4 comparisons, and mark analyses secondary. A different prolific-scholar subset is not a common-population support-size learning curve.

Verify schema/provenance, source-family and scholar separation, exact K budgets, absence of label fields in model inputs, complete fit inventory, finite normalized probabilities, and saved-array metric replay. Test candidate-menu permutation equivariance and batch/single-item scoring on small fixtures before scientific fitting. Freeze tolerances appropriate to stored float precision; report any violation without retrospective threshold changes. Preserve historical Git objects and experiment artifacts; no historical retraining is needed.

Report resources: wall/CPU time, peak memory with sampling limitations, device, model download/cache use, review calls/tokens where measurable, and any failed engineering attempt. Do not invent unavailable aggregate costs.

## 9. J5: artifacts, interpretation, and next decision

Place implementation under `labs/bavli_decision_geometry_pilot_v1/` and results under a new `runs/` subdirectory of this assignment. Publish a new draft PR and a linked issue #2 summary. Read back the published links and summary. Nothing merges automatically.

Deliver `DATA_FEASIBILITY.md`, `GEOMETRY_REPORT.md`, the reference schema/use contract and exposure ledger, source-review receipts, `SPLIT_MANIFEST.json`, `PREFIT_MANIFEST.json`, `MODEL_SELECTION.json`, saved prediction/metric artifacts when executed, `VERIFICATION.json`, `RESOURCE_USAGE.json`, `AGENT_REPORT.md`, and `NEXT_HANDOFF.md`. Source-bearing files stay outside Git with paths/hashes and access instructions. When a stage is blocked, its report states exactly what ran and what remains missing.

The final handoff must distinguish: engineering completion; reference availability/quality; retrieval findings; generic history gain; question-dependent interaction; and specificity relative to donor history. Preserve all unsuccessful outcomes.

Choose the next investigation from the observed obstruction: source-review coverage if data are insufficient; tokenization/condition-aware representations if retrieval fails; simpler semantic personalization if only calibration helps; or a larger independent reference and an additional corpus if the interaction candidate survives. A context-set model such as a Conditional Neural Process or a learned metric can be proposed after the simple task is credible, not silently added to this run.

At most ten optional absent scholar–question predictions may be displayed after evaluation as explicitly labeled model hypotheses, with their supplied alternatives, probabilities, nearest supporting cases, and limitations. Never insert those predictions into historical attribution tables. Returning an answer text uses its supplied candidate record; the embedding map is not assumed invertible.
