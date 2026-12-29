# Source-incidence feasibility after PR #57

Status: **PROSPECTIVE — NOT EXECUTED**. This package reviews the completed PR #56/#57 pilot and assigns one bounded source-incidence census and neutral-renderer repair. It authorizes no new prediction study or independent label-reading campaign.

Start with [NEXT_AGENT_PROMPT.md](NEXT_AGENT_PROMPT.md) and [DESIGN.json](DESIGN.json). [REVIEW_RECEIPT.json](REVIEW_RECEIPT.json) records the public arithmetic checked during preparation.

## Reviewed outcome

PR #57 at `b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24`, continuing PR #56 at `5c01c723975430b528508d58bfe9f5ad0813897f`, supports **REFERENCE_INSUFFICIENT_FOR_PRIMARY**. No real-data predictive fit occurred. General history gain, question-dependent prediction and own-versus-donor specificity remain unestimated.

The review independently recalculated the public reference dispositions, identity-map incidence, grade agreement and lower-grade retrieval counts. It did not access the external source-bearing database, independently verify historical identities or replay private source/reader files. Three parallel reviews covered the identity gate, selection/masking and next-task design.

| Public quantity | Recomputed |
| --- | ---: |
| Selected families | 87 |
| Retained local families / observations | 11 / 25 |
| Local name identifiers / maximum degree | 21 / 2 |
| Provisionally linked cross-family observations | 4 |
| Linked families / linked holders | 2 / 2 |
| Linked holders with four supports plus four queries | 0 |
| Distinct graded retrieval pairs / exact agreement | 112 / 103 |
| Useful lexical / E5 result slots | 5/60 / 3/60 |
| Broad-or-better slots | 17/60 for each |

The four identity-linked observations are coordinator inferences for two holders in two Mishnah families. The original paired readers did not independently certify cross-family historical identity. The other 21 local observations are not proven false: they did not clear this conservative pooling screen. Even accepting all 25 would not make the sample feasible.

Sources: [execution report](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/identity01/REPORT.md), [identity rationale](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/identity01/IDENTITY.md), [public gate](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/identity01/gate.json), [original reviewed reference](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/review.json).

## The avoidable structural failure

The old design uses five disjoint source-family blocks. Even with ideal sharing within blocks, its necessary minima are:

- Families: 40 background + 4 development support + 4 development query + 4 evaluation support + 40 evaluation query = **92**.
- Holder–family observations: 100 + 20 + 20 + 40 + 40 = **220**.
- People: at least 5 background, 5 development and 10 evaluation scholars, disjoint across cohorts. The 15 development/evaluation scholars each need at least eight distinct families.

These are necessary conditions, not a guarantee of a valid assignment. The frozen frame contained only 87 families before 174 readings were commissioned. Those readings supplied diagnostic evidence but could not yield the required prediction sample. Future review planning must check an explicit incidence allocation first.

The broader release was not exhausted. The prior executor reported:

| Metadata screen | Families | Name/ID entities | Entities with degree at least 8 |
| --- | ---: | ---: | ---: |
| Exact-name holder-role metadata throughout release | 837 | 292 | 54 |
| Nine-tractate screen after earlier exclusions | 194 | 112 | 16 |
| Strict-holder subset of selected components | 67 | 58 | 2 |

These are producer-metadata counts, not newly verified historical identities or decisions. This review read those reports; it did not rerun the external SQL joins. The public all-role graph separately reconciles to 1,252 families, 342 IDs and 3,310 incidence pairs; it is not the strict-holder graph above.

The compact-span, named-candidate, restriction/quality, prior-exposure and globally nonoverlapping context rules have different purposes. The next task must show their separate effects. Actual holds and leakage constraints remain binding. A convenient maximum focus length or greedy context-padding exclusion should not be mistaken for a corpus-wide impossibility result.

Sources: [feasibility report](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/DATA_FEASIBILITY.md), [selection disclosure](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/SELECTION.md), [selection implementation](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/labs/bavli_decision_geometry_pilot_v1/select_pool.py).

## Retrieval exposed an input-construction defect

The pilot collected individual/unresolved aliases and removed matching text using Hebrew-letter boundaries. That still deletes ordinary semantic words when an ambiguous alias is a condition or negation token. It is distinct from the earlier production mask's substring-replacement defect.

The 5/60 versus 3/60 result is descriptive of 20 query families with overlapping pairs, AI text grades and damaged inputs. It cannot rank the two methods on intact Talmudic questions. Word-boundary matching alone is not a solution. The new engineering lane requires approved attribution spans, source-to-output edit mappings and preservation of substantive text.

The old result and inputs remain frozen. Repair on exposed or constructed fixtures does not create a new retrieval experiment.

Sources: [geometry report](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1/runs/local01/GEOMETRY_REPORT.md), [pilot renderer](https://github.com/shulm/AI-Talmudic-Study/blob/b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24/labs/bavli_decision_geometry_pilot_v1/frame.py).

## The next deliverable

View A alone uses the original frozen exposure cutoff to replay historical selection. Views B/C and every future witness use the accumulated exposure union, including all 87 subsequently read packets.

The executor will produce three candidate-incidence views: replay of the old selection; broader attribution metadata in the same scope; and direct source-window leads beyond the decision table. It will search the full enumerated graphs and cap the proposed witness/review packet at 320 families.

The result must contain a separately checked five-block assignment, a valid obstruction for a precisely defined graph, or an explicitly unresolved search. All assignments remain candidate-level. A conditional witness can justify a targeted future review plan with named identity, attribution, family-link and semantic debts. It cannot authorize fitting or declare labels correct.

A separate engineering lane will implement an additive renderer with meaningful preservation regressions. No new encoder run, ranking, label review or model fit is part of this assignment.

The historical pair indexes are exposed discovery aids. They do not supply fresh labels, and their eight core scholars alone cannot populate the required twenty-person minimum. Keep all former source exposures and actual holds.

## Pins and preservation

- Execution parent: PR #57 `b5fbe7f2f7f50f5b547b8d72728b0cf32fc44e24`.
- Original pilot assignment: PR #55 `39acb10304a98a64250c33a97855468a386b6d60`.
- Source integration: PR #53 `a8e086d5a8bb8fed8e001ad62a21014c2629a5fd`.
- Release: `bavli_v1_c3925a513961`.
- The PR #54 coverage projection is not a replacement release.
- PR #32 remains completed / primary failure, 40/82 against 72; PR #20 remains numerically unresolved; PR #27 remains post hoc. PR #18 is not executed here.
- Original outcomes, source corpora, producer assignments, production eligibility, visibility and unmerged status remain unchanged.

This delivery contains review and instructions only. No source-bearing reconstruction, encoder use, new readings, assignment search or predictive fit ran while preparing it.
