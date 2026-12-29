# Review of the first empirical Bavli pilot

Date: 2026-12-29. Reviewed execution: [PR #56](https://github.com/shulm/AI-Talmudic-Study/pull/56), commit `5c01c723975430b528508d58bfe9f5ad0813897f`. Assignment: PR #55, commit `39acb10304a98a64250c33a97855468a386b6d60`.

## Decision

Keep **REFERENCE_INSUFFICIENT_FOR_PRIMARY**. No real predictive fits ran, so personal-history gain, interaction, and donor specificity remain unestimated. The completed work establishes a source/reference feasibility obstruction and a text-transformation defect. It does not establish that the corpus lacks recurring decisions or that embeddings/personal prediction fail.

The current execution assignment is already published in [PR #58](https://github.com/shulm/AI-Talmudic-Study/pull/58), based on PR #57's additional identity audit. This package supplies an [independent review and coordinated launch addendum](../../bavli_source_incidence_v1/NEXT_AGENT_PROMPT.md). Follow PR #58's census/engineering-only scope: zero new label readings, encodings or predictive fits. The wider proposal in this PR's initial commit `b897f9bfb8a08e9a05a6a9d69873c1c6bcf16a7b` is withdrawn as an execution instruction to avoid duplicate/conflicting assignments.

### Parallel historical-holder audit

[PR #57](https://github.com/shulm/AI-Talmudic-Study/pull/57), commit `b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24`, adds a conservative identity check. Four of the 25 local observations receive provisional cross-family links, involving two holders in two families. Neither holder reaches four supports plus four queries. The other local observations are unresolved under that screen, not proven false or necessarily different historical persons. This review read the [report](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/identity01/REPORT.md) and [public gate](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/identity01/gate.json); it did not independently certify historical identities or replay private evidence. The new census must keep identity hypotheses and their uncertainty explicit.

## 1. What was independently checked here

Three parallel reviews inspected public reports, code, and receipts: sampling/reference construction; masking/retrieval; execution/numerical boundaries. The parent separately replayed retrieval grades, reference counts, fixture inventory arithmetic, and public artifact digests. See [PUBLIC_ARITHMETIC_REPLAY.json](PUBLIC_ARITHMETIC_REPLAY.json) and [PUBLIC_DIGEST_REPLAY.json](PUBLIC_DIGEST_REPLAY.json).

No private source readings, source-release reconstruction, embedding inference, optimizer run, or historical verifier replay occurred during this review. The executor's successful source and release checks remain reported evidence rather than newly reproduced checks. Public artifacts cannot independently establish private reader isolation, quotations, or the historical correctness of the AI reference.

## 2. Sampling removed the recurrence needed by the task

The published strict-holder audit reports:

| Frame | Families | Identity entries | At least eight families |
| --- | ---: | ---: | ---: |
| Exact-name holder metadata across the release | 837 | 292 | 54 |
| Nine-tractate and prior-exposure screen | 194 | 112 | 16 |
| Within the 87 selected components | 67 | 58 | 2 |
| Retained paired reference | 11 | 21 literal-name hashes | 0 |

The first three rows are provisional producer-metadata counts reported by `audit.json`; they are not independently established holder histories. The final reference pools literal name spellings and has not resolved a complete cross-passage identity registry. Even if some aliases later merge, the total of 25 observations independently proves insufficiency.

The selection imposed more than the original scientific requirements: membership in `decision_candidates`; nine-tractate-only components; at most 20 focal segments; a single tractate and an ordinal span below 20; nonoverlapping five-segment context buffers; exact-name candidate metadata; and no restriction/quality/overlap prefix. Berakhot also required prayer markers. The filters were declared before readings, and their limitations were disclosed. Their combined effect left only 87 families, despite a review ceiling of 320.

The next design should retain genuine holds, unresolved identity/semantic exclusions, conservative strong families, and exposure separation. It should measure and revise the implementation filters prospectively, particularly candidate-table dependence, compact windows, and context-buffer exclusion. A context provided to a reader is not automatically the evidence core of a different scored problem; conversely, shared cases or conclusions must not be split to inflate sample size.

Sources: [feasibility report](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/DATA_FEASIBILITY.md), [sampling code](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/labs/bavli_decision_geometry_pilot_v1/select_pool.py), [audit counts](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/audit.json).

### The final review funnel reconciles

| Disposition | Families |
| --- | ---: |
| Both readers excluded | 62 |
| Only one reader proposed a task | 2 |
| Both proposed, quarantined for links/duplicates | 11 |
| Both proposed, excluded as a public example | 1 |
| Retained | 11 |
| Total | 87 |

The 11 retained families have 25 distinct holder–family observations: 17 name hashes occur once and four twice. Agreement on proposing/excluding a task was 85/87; that is not a full semantic-accuracy or choice-agreement rate. The private full readings were not rejudged here.

Sources: [reference contract](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/REFERENCE.md) and [public review decisions](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/review.json).

### Ninety-two is necessary, not sufficient

The five family blocks require the optimistic lower bound

\[
40_{background}+4_{dev\ support}+4_{dev\ query}
+4_{test\ support}+40_{test\ query}=92.
\]

Their observation lower bound is

\[
100+20+20+40+40=220.
\]

Thus the 87-family frame could not meet the primary design even with perfect retention. The 174 readings remain useful yield evidence, but they could not make that frame sufficient. The next assignment must check prospective graph feasibility before another large review pass.

The deficits of 81 families and 195 observations are lower bounds, not a sufficient acquisition list. A feasible assignment also needs fifteen personal scholars with appropriate independent support/query coverage, a separate background cohort, and one coherent question/menu per selected family. A person–family graph that pools holders from unrelated problems in the same family can give a false feasibility witness; the new planner therefore retains candidate problem identity.

## 3. The apparent retrieval advantage is entirely on a damaged query

Public arrays reproduce 112 unique graded pairs, 103 exact reader agreements, and the declared minimum-of-two-grades rule. Each method returned 60 slots for the same 20 queries.

| Useful pair | TF–IDF | E5 |
| --- | --- | --- |
| 101 → 133 | Yes | Yes |
| 577 → 604 | Yes | Yes |
| 587 → 612 | Yes | Yes |
| 22 → 50 | Yes | No |
| 22 → 74 | Yes | No |

All three useful E5 pairs are shared with TF–IDF. The entire two-slot difference arises from query 22, which the execution report identifies as losing the denial of responsibility for guarding. This strengthens the report's own caution: **5/60 versus 3/60 is a descriptive result on compromised displayed text, not a valid encoder ranking for the intended source problem**.

The new `frame.py` constructs a global regex from individual and unresolved person-alias strings, then deletes every matching boundary occurrence in a question. Boundary matching prevents some within-word cuts but does not establish that the matched text is a name in that occurrence. A noisy alias or multiword match can remove a negator or condition. The exact offending alias cannot be identified from the public files; the private transformation trace is required.

The audit reports marker disappearances in the 661-view index: 68 for לא, 63 for אם, seven for לאו, ten for חייב, and ten for פטור. These are overlapping regex sentinels, not independently verified legal errors. They are separate from the older production-mask audit of 2,264 question strings.

The existing raw-query sensitivity check kept the processed candidate index. It therefore does not measure raw-to-raw retrieval. A future controlled development repair could hold the 20 query IDs and 661 candidate IDs fixed and compare legacy/legacy, raw/raw, and a span-policy view on both sides. Changed text would require new relevance judgments even if the source IDs were unchanged. Such a fixed-inventory experiment would still be conditional on the original selected index; it could not recover candidates previously lost through masked-text selection or deduplication. This is a prospective design note only: PR #58 and the coordinated addendum authorize no new encoding, ranking or grading now.

High similarity between a condition and its negation is not itself proof of a bad retrieval space. Closely related cases can lead to different decisions. The necessary first requirement is preserving the changed condition and representing the alternatives correctly; cosine distance alone is not entailment.

Sources: [geometry report](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/GEOMETRY_REPORT.md), [frame.py](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/labs/bavli_decision_geometry_pilot_v1/frame.py), [retrieval arrays](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/retrieval.json), [grades](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/grades.json).

## 4. Alternatives need transferable meaning

The reference report notes short generic yes/no answers. For an answer-only representation \(r(a)\), a bare yes/no is not a stable legal conclusion across differently worded questions. Reversing question polarity can reverse the label while preserving the underlying position.

The next source reference should retain explicit neutral propositions with the necessary actors, action, conditions, and conclusion, together with a candidate-meaning map. A question-conditioned answer representation is another possible model design, but it changes the meaning of the old answer-only baseline. Do not silently make that model change.

Even self-contained answer propositions carry topic/context information. A later comparison should describe S8/S16 as answer-only feature heads and I16 as adding explicit question–answer interactions, rather than claiming that the baseline is entirely independent of the problem's semantics. No real fit was affected in local01.

## 5. Engineering and reproducibility findings

The 108 constructed optimizations reconcile as

\[
3+9(5)+6(10)=108.
\]

The receipt also reproduces 360 development-selection forward rows and 680 prediction-method rows. The real pre-fit manifest remains `frozen=false` with no episodes or fit IDs. The implemented S8/I16 nesting, common scaling, stable log-softmax, and complete donor transfer are coherent within the inspected K=4 prototype. Optional K=8/16 support is not implemented or executed.

Two practical issues need explicit treatment:

1. **Public digest domains.** All 17 hashes in the historical `VERIFICATION.json` match the committed files after LF-to-CRLF reconstruction; none equals the raw committed UTF-8/LF SHA-256. Git blob hashes match the fetched committed content. This identifies a newline-domain difference, not unexplained content drift. The additive digest replay in this review supplies both domains. Preserve the historical receipt; future public receipts must hash the published byte representation and read it back.
2. **Query-label access.** `predict.prepare()` documents keys-only query inputs but accepts a labeled dictionary because its checks iterate keys. `run()` does not use those dictionary values; this is not evidence of actual leakage in local01. Before any real run, require a strict key-only schema, reject mappings/extra fields, and complete the separate scorer boundary. The executor also correctly disclosed the missing real partition builder, execution manifest, supervisor, and full model/optimizer evidence path.

Sources: [fixture receipt](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/fixture_receipt.json), [verification receipt](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/VERIFICATION.json), [predictor](https://github.com/shulm/AI-Talmudic-Study/blob/5c01c723975430b528508d58bfe9f5ad0813897f/labs/bavli_decision_geometry_pilot_v1/predict.py).

## 6. Next work and preservation

Execute the existing PR #58 once, following current issue #2 ownership. Its three incidence views and four bounded searches establish a candidate review packet or a scoped obstruction. Its renderer lane uses exposed/constructed regressions. The addendum clarifies one coherent problem/menu per family, meaningful answer propositions, a strict query-key adapter in the new namespace, and explicit public-byte receipts. No new reading campaign or retrieval comparison is activated.

The original primary floors and source/identity standards remain. Candidate-level sampling changes are prospective and do not rescue local01 retrospectively. A future source reference would still require independent semantic review and its own exposure/identity evidence before predictive use. Report fixed-scholar/new-problem coverage descriptively as a possible separate future regime; no extra assignment search or alternative predictive run is authorized.

PR #56/#57 remain insufficient for primary prediction; PR #32 remains verified complete / primary failure; PR #20 and PR #27 retain their earlier statuses. No merges, corpus edits, historical receipt replacements, new model selection, or scientific fits accompany this review.
