# Source-incidence and text-preservation investigation

Status: **prospective assignment; not executed**. Date: 2026-12-29.

The first empirical pilot returned `REFERENCE_INSUFFICIENT_FOR_PRIMARY`. The next task addresses the two measured upstream problems: damaged text views and loss of repeated scholar coverage during sampling.

- [NEXT_AGENT_PROMPT.md](NEXT_AGENT_PROMPT.md): fresh-agent execution instructions.
- [SPEC.md](SPEC.md): exact scientific-development scope, graph contract, budgets, and stop rules.
- [DESIGN.json](DESIGN.json): machine-readable limits.
- [Review of local01](../reviews/bavli_local01/REVIEW.md): findings and evidence limits.
- [Public arithmetic replay](../reviews/bavli_local01/PUBLIC_ARITHMETIC_REPLAY.json) and [digest reconciliation](../reviews/bavli_local01/PUBLIC_DIGEST_REPLAY.json).

Start from the assignment commit, based on PR #56 at `5c01c723975430b528508d58bfe9f5ad0813897f`. Reuse its pinned PR #53 release `bavli_v1_c3925a513961` and encoder `intfloat/multilingual-e5-small` at `614241f622f53c4eeff9890bdc4f31cfecc418b3`. Do not refresh producer inputs.

The work may run text encoding, retrieval, graph-assignment optimization, and bounded independent source review. **It performs zero predictive/parameter-training fits and does not repeat the 108 optimization fixtures.** TF–IDF vocabulary fitting and graph solver calls are accounted separately from supervised fits.

The source lane measures the broad candidate graph, uses at most 24 development discovery windows, freezes its rules, and requires an explicit metadata assignment witness before commissioning up to 240 fresh paired family reviews. These are ceilings, not quotas. A witness is provisional until source review establishes its edges and semantic task fields. Preserve all holds, source files, existing strong families, and production eligibility fields.

Publish execution in a new draft PR and issue #2. Nothing merges automatically. Missing private source/cache access must be reported precisely; public reports do not substitute for the underlying source-bearing artifacts.
