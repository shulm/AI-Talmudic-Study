# Assessment of the supplied dataset and next experimental opportunity

Date: 2026-12-29. This is a source/code/report review, not a fresh corpus reconstruction or an executed prediction study.

## 1. The dataset is useful, with a narrower present claim

The supplied branch provides a substantial research substrate: source coordinates, effective versus historical records, roles and identities, transmissions, conditions, argument relations, parallel/leakage groups, candidate decisions, and provenance. This is useful for retrieving related discussions, measuring text geometry, selecting source-review packets, and constructing a task-specific reference.

It does not yet provide thousands of verified independent scholar decisions. The published record count mixes claims, questions, utterances, positions, attributions, relations, boundaries, and uncertainty records. Multiple records can describe one source event. A producer occurrence is not necessarily a complete sugya, and a leakage component is not a certified unique problem.

### Pinned release comparison

| Measure | Requested branch / PR #51 | Follow-up / PR #53 |
| --- | ---: | ---: |
| Represented source coordinates | 73,925 / 81,793 | 74,293 / 81,793 |
| Effective heterogeneous records | 217,795 | 218,596 |
| Candidate decision rows | 5,029 | 5,063 |
| Admitted tractates | 0 | 0 |
| Training-eligible examples | 0 | 0 |
| Weak cross-split candidates | 3,834 | 3,869 |
| Tractates with whole artifact coverage | 25 / 37 | 25 / 37 |

These are published release/build counts reconciled against the inspected reports. The source-bearing SQLite release was not available for an independent full rebuild during this review. Represented coordinates, coordinates cited by records, full-sugya verification, and scholarly admission are different quantities.

Sources: [PR #51 readiness at the requested commit](https://github.com/shulm/AI-Talmudic-Study/blob/9be81fd79d24227b535b13ad81a3fce828bf7bf4/research/bavli_research_dataset_v1/reports/READINESS.md); [PR #53 follow-up](https://github.com/shulm/AI-Talmudic-Study/blob/a8e086d5a8bb8fed8e001ad62a21014c2629a5fd/research/bavli_research_dataset_v1/FOLLOWUP52.md); [refreshed release summary](https://github.com/shulm/AI-Talmudic-Study/blob/a8e086d5a8bb8fed8e001ad62a21014c2629a5fd/research/bavli_research_dataset_v1/reports/RELEASE_SUMMARY.json).

## 2. Why start from the pinned follow-up

PR #53 is based on the requested branch. Its integration changes include restored effective detached assertions, explicit ambiguity handling for repeated native unit identifiers, `--strict-holder` queries, clearer leakage-group terminology, revised split safeguards, and a one-time C3 input refresh. These changes improve the research interface without establishing scholarly eligibility.

Use commit `a8e086d5a8bb8fed8e001ad62a21014c2629a5fd` and release `bavli_v1_c3925a513961`. The release content digest is `c3925a513961fd1edf4aec6047dd808c8db7345f58804ff57c75741579f1d82c`; its input manifest digest is `ed61412746625f9259239cb77c51e264124072a7d97d71fd6a1d088f2ad0db10`. The adapter/schema version is 1.1.0 and split-policy version is 2.

The relevant source files and full release reside outside Git, documented under `F:/Talmud_Workspace/releases/` and `F:/Sefaria-Export-master/json/Talmud/Bavli`. These are reported locations, not evidence of availability on the next agent's host. First locate and hash-check an existing release. Rebuild once from pinned `inputs52.json` only if needed and authorized source files are accessible. A source-free degraded build cannot substitute for source-based review or validate quotation alignment.

Source: [pinned follow-up instructions](https://github.com/shulm/AI-Talmudic-Study/blob/a8e086d5a8bb8fed8e001ad62a21014c2629a5fd/research/bavli_research_dataset_v1/FOLLOWUP52.md).

## 3. Specific obstacles to supervised use

### Candidate decisions need independent semantic construction

The current decision builder collects linked responses or disagreement components and requires different normalized answer strings. Different strings do not establish mutually competing conclusions under the same conditions. Some components have no recorded question. A row is generated for an answer-attribution combination; this is not necessarily a unique holder–problem decision.

All 5,063 refreshed candidates retain `not_admitted`, `semantically_unreviewed`, and `alternatives_not_verified_as_competing`. Additional overlapping reasons include 4,520 rows with unknown conditions represented by an empty field, 2,412 with unknown transmission, 1,036 with a holder-or-speaker role, and 347 without a recorded question. These counts are overlapping diagnostics, not independent error rates.

The builder always sets `eligible=False`. The existing evaluation entry point rejects ineligible rows or rows with exclusions. It is a fixed lexical demonstration, not an executed learned-model benchmark. Its personal histories are not a frozen four-observation experiment. Preserve these guards.

Sources: [decision builder](https://github.com/shulm/AI-Talmudic-Study/blob/9be81fd79d24227b535b13ad81a3fce828bf7bf4/research/bavli_research_dataset_v1/bavli_dataset/decisions.py); [existing evaluator](https://github.com/shulm/AI-Talmudic-Study/blob/9be81fd79d24227b535b13ad81a3fce828bf7bf4/research/bavli_research_dataset_v1/bavli_dataset/evaluate.py); [refreshed exclusions](https://github.com/shulm/AI-Talmudic-Study/blob/a8e086d5a8bb8fed8e001ad62a21014c2629a5fd/research/bavli_research_dataset_v1/reports/RELEASE_SUMMARY.json).

### Input construction can destroy meaning or disclose answers

The inspected masking code uses unrestricted string replacement for some longer name aliases. A public example contains replacements inside words. The new task therefore needs a source-span or token-aware implementation plus an explicit inspection of resulting sentences. Removing names is also insufficient: the input can still contain the chosen conclusion, a reporting formula, an identifying quotation, or an attribution-bearing condition.

Build neutral question, condition, and candidate views independently of the chosen holder label. Keep the evidence view separate. Preserve negation, quantifiers, exceptions, and legally relevant roles. Do not turn unknown conditions into unconditional conclusions, unknown transmission into direct speech, or a reporter into the position holder.

### Existing splits do not settle semantic independence

The refreshed release reports 3,869 weak cross-split candidates and a largest leakage component of 1,325 units. Automatic grouping is useful infrastructure, but not a complete semantic audit. The experimental reference must review or conservatively quarantine incident unresolved links, source overlap, continuations, and duplicate producer annotations before assigning benchmark partitions.

Daf order is not a defensible chronological sequence of a scholar's decisions. This study uses a fixed observed-history set; it does not claim temporal prediction.

Source: [schema](https://github.com/shulm/AI-Talmudic-Study/blob/9be81fd79d24227b535b13ad81a3fce828bf7bf4/research/bavli_research_dataset_v1/schema/SCHEMA.md) and the release sources above.

## 4. Existing review work is valuable development evidence

The older 43-record builder assessment was unblinded, identified nine defects, and did not measure omissions. PR #53 additionally produced a 60-window source-first AI reference with two separate readings, 38 scoped adjudication cases, and ten proposed repairs. It reports no human validation, no canonical admission, and no applied repairs. Only seven of 203 incident weak links were examined; 196 remained unreviewed. The reference explicitly is not a benchmark or a corpus error-rate estimate.

Use these exposed examples for engineering regression and error taxonomy. Exclude their entire related families from the fresh held-out sample. Do not repeat the same 60-window assignment or apply the pending repairs as part of this pilot.

A genuinely new reference is possible: fresh source-only packets, two independent readings locked before comparison, explicit attribution/condition/alternative evidence, and a distinct experimental-use contract. Such a reference can authorize within-pilot fitting and evaluation while keeping all production eligibility fields false. Merely renaming an eligibility flag on the existing candidate rows would not establish this boundary.

Source: [PR #53 reference disclosure](https://github.com/shulm/AI-Talmudic-Study/blob/a8e086d5a8bb8fed8e001ad62a21014c2629a5fd/research/bavli_research_dataset_v1/FOLLOWUP52.md).

## 5. The synthetic continuation already finished

The latest modeling evidence is beyond the H0–H4 summary in the conversation. PR #32 executed the fresh 82-world confirmation at commit `73f4f76bbf30669abcd0f6963f541bc26f7c929c`. Its status is verified complete / primary failure: 40 worlds passed, 42 failed, none were unresolved; the required count was 72. All primary gain/recovery gates passed, but 42 contrast gates failed, and one world also exceeded the inactive-degradation limit. Engineering and saved-array verification did not turn that scientific failure into success.

This review read the public status/handoff and reconciled the public primary arrays. It did not independently replay the full private verifier. Preserve the original status, PR #20's unresolved status, PR #27's diagnostic status, and the earlier failures. Do not rerun the 82 worlds, reopen a cap/penalty search, or execute PR #18's separate protocol.

The unsuccessful synthetic procedure does not establish that text-based scholar prediction is impossible. It also does not validate it. The next study is a distinct empirical task with observed AI-reviewed choices and no synthetic oracle. The older TID-8 proposal is not a prerequisite for this newly requested Bavli investigation.

Sources: [PR #32](https://github.com/shulm/AI-Talmudic-Study/pull/32); [pinned handoff](https://github.com/shulm/AI-Talmudic-Study/blob/73f4f76bbf30669abcd0f6963f541bc26f7c929c/research/decision_functions_2026-11-24/runs/uncapped_single_history_confirmation_v1/NEXT_HANDOFF.md); [result status](https://github.com/shulm/AI-Talmudic-Study/blob/73f4f76bbf30669abcd0f6963f541bc26f7c929c/research/decision_functions_2026-11-24/runs/uncapped_single_history_confirmation_v1/RESULT_STATUS.json).

## 6. What the proposed pilot can establish

The task is supplied-choice prediction: infer a probability distribution over a problem's explicitly provided alternatives from its neutral text and a bounded observed scholar history. It can measure retrieval quality, label-construction yield, incremental predictive value of history, donor-history specificity, and the value of question-dependent personal features.

It cannot yet establish recovery of a uniquely true scholarly decision function, human-certified accuracy, a calibrated posterior over historical intent, or free-form generation of all possible conclusions. Pretrained encoders may have encountered Talmudic text. Neutral reformulations and identity masking reduce direct cues but cannot certify absence of pretraining exposure. Report performance as agreement with the fresh AI reference on the declared supplied-choice task.

The distinction between four total history observations and retrieving four from a much larger known history is central. The primary pilot will exclude evaluation scholars from population training and provide exactly four labeled source-family observations to every personal method. The resulting test is adaptation on a fixed held-out scholar panel, with new problem families; its uncertainty does not cover the population of all scholars.

## 7. Reusable research ideas

- [Sentence-BERT, Reimers and Gurevych, 2019](https://aclanthology.org/D19-1410/): metric-trained sentence representations motivate testing cosine geometry instead of assuming an arbitrary hidden layer has the required metric properties.
- [LaMP, Salemi et al., 2024](https://aclanthology.org/2024.acl-long.399/): personalization from supplied histories motivates controlled history retrieval and explicit evaluation regimes. It does not validate performance on this corpus.
- [Multilingual E5 technical report, 2024](https://arxiv.org/abs/2402.05672) and the [official small-model card](https://huggingface.co/intfloat/multilingual-e5-small): one bounded, frozen multilingual representation candidate. The card specifies 384 dimensions, attention-masked mean pooling, normalized embeddings, task prefixes, a 512-token limit, and an MIT license. Its quality for this task remains to be measured.
- [Conditional Neural Processes, Garnelo et al., 2018](https://proceedings.mlr.press/v80/garnelo18a.html): a context set of observed input–output pairs conditions predictions for a function. This is a later model family once the task and simple empirical baselines are credible.

This is a focused reuse of primary ideas, not a claim to have completed a systematic literature review.
