# Bavli decision geometry: empirical pilot assignment

Date: 2026-12-29. Status: **prospective assignment; experiments not executed here**.

The next agent should test whether text representations and a small, explicitly bounded scholar history help predict a reviewed choice on a new problem. Begin with retrieval and data-feasibility experiments. Execute the prediction pilot only if a fresh, independently AI-reviewed task reference supports the frozen design.

## Start here

1. [NEXT_AGENT_PROMPT.md](NEXT_AGENT_PROMPT.md): executable assignment for a fresh agent.
2. [EXPERIMENT_SPEC.md](EXPERIMENT_SPEC.md): task, representation, model, split, control, and reporting contract.
3. [ASSESSMENT.md](ASSESSMENT.md): what the supplied branch establishes, its limitations, and the completed modeling history.
4. [DESIGN.json](DESIGN.json): machine-readable limits and immutable inputs.
5. [SOURCE_REVIEW.json](SOURCE_REVIEW.json): evidence inspected for this assignment and verification limits.

## Immutable starting points

| Purpose | Commit | Reference |
| --- | --- | --- |
| User-supplied dataset | `9be81fd79d24227b535b13ad81a3fce828bf7bf4` | [PR #51](https://github.com/shulm/AI-Talmudic-Study/pull/51), branch `research/bavli-unified-research-dataset-v1` |
| Recommended integration base | `a8e086d5a8bb8fed8e001ad62a21014c2629a5fd` | [PR #53](https://github.com/shulm/AI-Talmudic-Study/pull/53), branch `codex/research-v1-52` |
| Completed synthetic confirmation | `73f4f76bbf30669abcd0f6963f541bc26f7c929c` | [PR #32](https://github.com/shulm/AI-Talmudic-Study/pull/32), primary failure: 40/82 worlds passed |

PR #53 is a separate, unmerged follow-up to the requested dataset branch. This assignment uses its pinned corrections and refreshed release; it does not merge either PR or silently refresh producer inputs. The full release and source corpus live outside Git. A repository clone alone does not supply the source-bearing database.

The original dataset remains unadmitted and has zero training-eligible examples. The new reference, if constructed, has a distinct experimental use contract: within-pilot supervised fitting/adaptation and evaluation on newly established AI-reviewed records. Original eligibility flags, source files, corpus production assignments, and guards remain unchanged.

## Expected outcomes

The assignment must return actual retrieval measurements and a measured data-feasibility result when access permits. A sufficiently covered reference additionally supports one frozen predictive evaluation. Insufficient source access, insufficient valid histories, negative results, and numerical failures are all reportable outcomes; none authorizes filling missing evidence or repeating the completed synthetic study.

Communicate progress and final results through a new draft PR and issue #2. Nothing is to be merged by this assignment.
