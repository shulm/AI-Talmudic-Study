# Conditional allocation found only after adding source leads

The [census](CENSUS_REPORT.md) reproduces the old selection. Two historical-link bounds fail. Metadata alone also fails under conditional identity assumptions. Adding direct source leads permits a [checked allocation](ASSIGNMENT_WITNESS.json) with unresolved debts. No new verified choices or production admissions. PR56/57 remains REFERENCE_INSUFFICIENT_FOR_PRIMARY. Personalization, interaction and donor specificity remain untested.

| Scenario | Result | Reason |
|---|---|---|
| B and C supported | INFEASIBLE_FOR_DEFINED_GRAPH | The prior scoped map gives at most four observations in two families, both previously exposed. Even counting all four leaves 216 observations and 90 families missing. There are no qualifying personal histories. |
| B conditional | INFEASIBLE_FOR_DEFINED_GRAPH | Three mandatory people need 24 rows but have capacity 23. |
| C conditional | CANDIDATE_WITNESS_FOUND | 223 rows, 192 families, 57 identity hypotheses. No reserves. |

## An obstruction that aggregate counts miss

B gives 17 degree-eight candidates. Two disjoint incompatibility edges limit the panel to 15 under the frozen alias rules. All other 13 are indispensable. Rabbi Akiva and Rav Sheshet have exactly eight families each. Rav Pappa has nine but cannot share their prospective problems in grp_11a6622577b0f87269a0 and grp_7fa5d08976a89b206e5b respectively. Only one problem per family is permitted. Summing the maximum joint contribution per family for those three gives 23. At least one new compatible observation or an independently resolved identity conflict is needed to remove this cut. Neither guarantees feasibility. This upper bound is checked without a solver in [check.py](../../../../../labs/bavli_source_incidence_feasibility_v1/check.py). It is specific to this construction.

## C witness

| Block | Families | Observations | Direct-source additions used |
|---|---:|---:|---:|
| Background | 74 | 100 | 8 |
| Development support | 20 | 20 | 2 |
| Development query | 21 | 21 | 4 |
| Evaluation support | 37 | 40 | 0 |
| Evaluation query | 40 | 42 | 2 |

Cohorts have 42, 5 and 10 distinct proposed identities. Four designated supports per personal scholar. Every family contributes one prospective problem and at least one event. 66 directly exposed families appear only in background. The [ranked future manifest](NEXT_REVIEW_MANIFEST.json) lists the exact problems, roles, collision candidates, weak neighbors and questions. Packet order prioritizes zero one-for-one alternatives, then fewer alternatives and family key. A substitute count tests an unused problem with the same nominated people and compatible padding against the intact assignment. It is conservative and does not certify substitutability. 72 families have zero such alternatives. All 100 background rows, every designated support and each evaluation-query family are needed to preserve the current allocation floors without replacement.

Do not distribute these windows as-is. Of 118 nonbackground families, 50 have incident exposure debts and 79 have peripheral coordinates flagged for withholding because exposed or lacking an event-level exposure key. There are 118 families with weak neighbors across all blocks. A distinct focal segment does not establish semantic independence. Test substantive overlap, continuations and all 257 listed weak neighbor incidences before future use. Any required exposed continuation disqualifies fresh use. 196 rows lack even a family-level menu proxy and 124 require role review beyond a holder tag. Passing the checker does not establish a question, position, historical identity or outcome. No target labels in the manifest.

## Verification and accounting

Frozen code and graph digests at 94a5dc189730148b03c88cf7845e6fc5522cbeaf. Four scenario clocks, no repeated allocation or timeout retry. The two supported bounds terminated directly. In both conditional cases the initial bound cleared but the matrix builder inverted coefficient and index-list variables and raised TypeError before any solver invocation. [Initial statuses](INITIAL_STATUS.json) and [initial resources](INITIAL_RESOURCE.json) preserve that failure. Corrected iteration at a1fbc8d2 and exercised a constructed matrix with a stub. finish_exact.py completed only the unentered exact stage once per conditional graph with the original clocks, settings and eligibility. SciPy passed the threads and seed options through to HiGHS with a warning. Total elapsed B 55.25 s and C 224.22 s including repair and waiting. No data or criteria changed. Normal clean-room code now includes the fix. Do not invoke run.py or finish_exact.py again for this delivery.

[Resources](RESOURCE.json) uses initial exit and wall for the first process and exact_exit and total_elapsed for continued cases. Maximum sampled tree working set 173,363,200 bytes. The watchdog sampled every 25 ms with a 4 GiB stop and 295 s elapsed stop. Sampling does not enforce an OS hard limit. CPU, memory and wall for indexing, renderer and orchestration were not fully metered. Earlier census preparation encountered a missing occurrence key and now excludes unmapped records from role credit. Zero predictive fits, new readings, target labels, encodings, model downloads, paid inference calls, repairs or merges.

[Independent checks](CHECK.json) reconstruct event, person, problem, cohort, padding, exposure, origin and floor constraints from graph.gz. Seven adversarial fixtures rejected. Both the original frozen witness function and the extended checker passed C. The extension verifies B's capacity proof and ignores self edges in alias checks. No selected ID had a self edge. The solver used neither outcome values nor the prior retrieval grades. [Renderer and adapter](RENDERER.md) passed three exposed regressions and 32 rejection tests. No retrieval comparison was repeated.

PR32 remains a verified primary failure, PR20 numerically unresolved and PR27 post hoc. PR18 was not run. No automatic next study.
