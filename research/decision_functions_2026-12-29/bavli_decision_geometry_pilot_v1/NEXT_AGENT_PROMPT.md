# Fresh-agent assignment: empirical text-to-decision research

You are continuing `shulm/AI-Talmudic-Study`. Execute a bounded empirical investigation of text representations and scholar-conditioned decision prediction. Produce measurements and executable artifacts, not another plan-only handoff. Follow `EXPERIMENT_SPEC.md` and `DESIGN.json` in this directory. Communicate through a new draft GitHub PR and issue #2; do not merge anything.

## Scientific objective

For a neutral question with conditions and an explicitly supplied answer menu, estimate

\[
p_s(a\mid q,c,\mathcal A(q),H_s).
\]

Test separately whether text geometry retrieves decision-relevant analogues, whether a scholar's history improves prediction, whether their own history is better than a matched other scholar's history, and whether question-dependent personal features improve over a general semantic tendency.

The answer menu is local to the problem. Do not treat its numerical indices as common classes across sugyot. The primary total available labeled history is four observations, not four retrieved examples from an unreported larger history. This pilot concerns a fixed panel of held-out scholars and new source families. It does not yet test unrestricted answer generation or establish a uniquely recovered scholarly decision rule.

## Read and pin the actual current state

Read `AGENTS.md`, the root `AGENT_HANDOFF.md`, and this directory's assessment/specification.

- Requested dataset: branch `research/bavli-unified-research-dataset-v1`, PR #51, commit `9be81fd79d24227b535b13ad81a3fce828bf7bf4`.
- Recommended integration base: PR #53, branch `codex/research-v1-52`, commit `a8e086d5a8bb8fed8e001ad62a21014c2629a5fd`. Use its corrected interface and pinned release `bavli_v1_c3925a513961`; retain comparison with the requested snapshot. Neither PR is merged by this assignment.
- Read `research/bavli_research_dataset_v1/FOLLOWUP52.md`, `inputs52.json`, the release summary/schema, `bavli_dataset/decisions.py`, and `bavli_dataset/evaluate.py` at these pins.
- PR #32 already completed the 82-world confirmation at `73f4f76bbf30669abcd0f6963f541bc26f7c929c`: verified complete, primary failure, 40/82 passed versus 72 required. Read its final handoff/status. Do not repeat that experiment, reopen a synthetic penalty/cap search, execute PR #18, or reinterpret earlier unresolved/failure statuses as successes. TID-8 is not a prerequisite for this new Bavli assignment.

Start a new execution branch from the assignment commit. Preserve producer assignments, source files, historical evidence, and repository visibility. Keep full corpora, full release databases, caches, and source-bearing review packets outside Git.

## J0 — Establish access and real task feasibility

Find the full source-bearing release and authorized local source corpus. Reported locations include `F:/Talmud_Workspace/releases/` and `F:/Sefaria-Export-master/json/Talmud/Bavli`; resolve actual paths on your host. Verify the declared content/manifest digests using the release's documented procedure; keep raw file-byte hashes separate. Rebuild once from pinned inputs only if necessary. Do not assume a Git clone contains the full database or replace missing source with recalled text.

Compute the observation funnel and person–question incidence graph: unique families, reconstructible questions, competing alternatives, verified holders, conditions, argument stage, transmissions, duplicates, and support/query coverage. The current 218,596 effective records and 5,063 candidate decisions are provisional; the release has zero training-eligible examples. Preserve its eligibility flags and evaluator guards.

Respect each recorded hold and scope qualification. Exclude held/unresolved scopes from scored use unless the documented terms permit that use. Do not apply the ten pending PR #53 repairs or redo the corpus producers' work.

If source access is missing, complete metadata/code inspection and prepare the runnable pipeline and exact source request. Report the access block honestly. Do not report unexecuted text measurements.

## J1 — Run immediate representation experiments

Compare character TF–IDF with one frozen `intfloat/multilingual-e5-small` encoder. Pin the exact encoder/tokenizer revision, license, pooling, normalization, prefix, and package versions. One public model download is permitted if the model is not cached; no fine-tuning, additional encoder search, paid external calls, or corpus upload to a new service.

Use at most 10,000 deduplicated question-like views. Select 20 fresh query families in civil/property, prayer, or festival/Shabbat procedure contexts, retrieve three neighbors per method, and obtain two independent, method-blinded AI relevance readings for the deduplicated union, at most 120 pairs. Separate broad topical similarity from a useful decision analogue under compatible conditions. Add at most 12 explicitly constructed negation/condition/role-change probes. Measure retrieval quality, truncation, name leakage, masking damage, and producer/topic concentration.

Audit the current name masking: substring replacement can corrupt words, and removing names does not remove a conclusion already present in the input. Preserve legally relevant conditions and negation. Keep a family exposure ledger. These diagnostics must produce results even if the later prediction sample is infeasible.

## J2 — Construct a separate source-reviewed experimental reference

Use at most 320 new source families, in fixed batches of 80. Select with outcome-blind metadata/incidence rules, freeze priorities, and stop at the first completed batch that supports the predeclared split. Do not replace examples because models predict them poorly.

Give two fresh readers only source packets, sufficient continuation, and blank schemas, in clean sessions without inherited builder/coordinator conversation. They must not inspect producer answers, each other, or predictions. Seal readings before comparison. At most 640 initial readings and 80 additional scoped adjudication cases, including extra semantic weak-link review, are authorized. Quarantine unresolved components when that budget is exhausted. Record access-separation limitations and unresolved disagreements.

For each retained task, independently establish a neutral question, material conditions, two to four genuinely competing conclusions, the position holder, and the source-supported chosen conclusion. Check continuation for attribution reversals, retractions, rejected premises, and versions. Separate a holder from a speaker/reporter. Unknown transmission is not direct speech; empty conditions are not unconditionality. A transmitted position is usable only when its holder and chain are established. Exclude unresolved single-choice labels.

Create the neutral learner view without holder identity or chosen-answer markers; preserve evidence separately. Source addresses, names, producer IDs, explanations, and labels cannot be model features. Label researcher reformulations explicitly. Record transformations and source provenance.

This is a new AI-reviewed experimental reference with `human_validated=false` and a scoped contract allowing within-pilot fitting, adaptation, and evaluation. It is not canonical admission or validation of producer labels. Do not relabel existing ineligible candidate rows or bypass the production evaluator.

Use the old 43-record assessment and PR #53's 60-window reference for development/regression only. Exclude their related families and all manually exposed J1 families from fresh held-out histories/queries. Preserve conservative leakage groups, resolve incident weak links, and quarantine uncertain cross-partition connections. Select at most one task menu per family and one choice per holder–family pair.

## J3 — Freeze a feasible experiment before fitting

Separate background, development, and evaluation scholars. Also separate five whole-family blocks: background training, development supports, development queries, evaluation supports, evaluation queries. Train no population/feature model on evaluation-scholar labels or held-out families.

Minimums: 100 background holder–family observations across 40 families and five scholars; 5–10 development scholars with four support and at least four query families each; 10–20 evaluation scholars with the same minimum coverage; at least 40 distinct evaluation query families. Each personal method sees exactly the same four available labels. These are feasibility floors, not a power guarantee.

Finish family merging, eligibility, neutralization, and token-length exclusions before the final feasibility check; recheck every floor and nested-history requirement after exclusions. If the reviewed graph cannot meet these conditions within 320 families, return a complete feasibility/geometry result and runnable pipeline, with the exact missing coverage. Do not weaken the primary definition after seeing results. Eight- and sixteen-observation analyses are optional, predeclared, count-qualified subsets with nested histories, fixed settings, and cohort-matched four-observation comparisons.

Freeze source/review hashes, partitions, episodes, donor assignments, feature transforms, model revisions, fit IDs/counts, numerical settings, and analysis code in a pre-fit commit. Keep evaluation-query choice labels out of the fitting process; supply exactly the designated K evaluation-support choices, excluding unused K=8/16 labels from K=4 inputs. Use constructed fixtures and non-optimizing background/development checks for engineering before this freeze.

## J4 — Fit the bounded model suite and evaluate once

Implement the exact features and scaling in `EXPERIMENT_SPEC.md`. Fit preprocessing only on background inputs. Use a common 16-coordinate PCA, center candidate features within each menu, and apply background RMS scales.

Compare uniform and lexical baselines, a 33-feature population conditional-softmax model, three personal heads, and a query-weighted semantic history kernel:

- S8: eight answer-semantic personal coordinates.
- S16: sixteen answer-semantic coordinates, the capacity control.
- I16: eight answer-semantic plus eight question–answer interaction coordinates.

Fit three population ridge values and select on development data. Fit the three personal heads at the same three ridge values; select one common personal ridge using their mean development loss. Select lexical/kernel effect sizes from the fixed three-value grids. No post-selection population refit or test-guided model search.

Evaluate complete matched donor histories on the recipient's questions/menus, one fixed random-choice-corrupted history shared across heads and nested budgets, candidate-order invariance, uniform kernel weighting, and a forward-only personal-question-vector control. Donor matching uses support-question characteristics, never outcomes. Transfer the whole head; do not row-copy a donor's predictions. Random-choice corruption is a diagnostic, not an inferential null test.

The exact optimizer count is `3 + 9*Ndev + 6*Ntest + 6*N8 + 6*N16`. Tune solvers on constructed fixtures only; real-data engineering checks cannot include uncounted optimization. Freeze solver settings before the first real fit. Record planned/completed fits and forward evaluations separately. No scientific retries, seed sweeps, additional encoder, or neural fine-tuning. Cap unique encoded texts at 12,000. Report actual CPU/wall time, memory, review calls/tokens where measurable, and incomplete accounting honestly.

Use float64 heads/metrics and save probabilities plus stable log-softmax values. Calculate NLL directly from saved log probabilities, without retrospective flooring. Report equal-family NLL, Brier score, accuracy, coverage, per-scholar results, and paired family-bootstrap intervals using 2,000 replicates. Report I16 versus population, nested S8, capacity-matched S16, and matched donor history as separate predeclared contrasts. Complete execution plus positive lower interval bounds for all four is an exploratory interaction candidate only; otherwise preserve the negative, inconclusive, generic-calibration, or unresolved outcome. No synthetic oracle metrics or old scientific-qualification flags transfer to this task.

Verify exact history/split isolation, label-free inputs, provenance, fit inventory, probability normalization, and saved-array metric replay. Record any discovered leakage or numerical failure without retroactive repair of the primary result.

## J5 — Publish evidence and a specific next investigation

Put code under `labs/bavli_decision_geometry_pilot_v1/` and results in a new `runs/` directory here. Deliver feasibility and geometry reports, reference/use-contract and review receipts, exposure/split/pre-fit manifests, model selection, saved prediction artifacts when executed, verification/resource receipts, an agent report, and a concrete next handoff. Keep source-bearing artifacts outside Git with hashes and access instructions.

Open a new draft PR and post/read back a concise result in issue #2. Separate engineering completion, source-reference quality, geometry, general history gain, question-dependent gain, and donor specificity. Preserve all prior failures. Propose the next step based on the measured obstruction or evidence; do not automatically run another study.

Any predictions for historically unrecorded scholar–question pairs are explicitly labeled model hypotheses, with supplied alternatives, probabilities, and supporting neighbors. They must never become attributed corpus statements.
