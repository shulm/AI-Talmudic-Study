# Wave 6 · Zevachim · L3

Provisional semantic proposals for Zevachim 55a:18–74a:9 are complete. C2 remains sole writer to the production dataset. Nothing has been admitted, independently qualified, or marked ML eligible.

## Deliverables

- SCOPE.json and START.json record the assigned IDs and pinned inputs.
- 001/IR.json through 026/IR.json contain 504 coordinates, 93 units and 594 atoms.
- CHECKPOINT.json records incremental batch hashes and progress. No assigned coordinates remain.
- CHANGELOG.json and REFINEMENT.json retain the refinement history.
- VALIDATION.json records exact evidence coverage, schema and link checks, replay, exposures and exceptions.

## Review notes

The pinned Wikisource Bavli and Hebrew Steinsaltz were consulted by page and wording during authorship. Commentary-derived interpretations are attributed. This is exposed authoring and carries no independent review credit.

Three chapter endings, 57b:12, 66a:6 and 70b:14, have no corresponding Hebrew Steinsaltz segment. The Bavli was read directly. No reservation conflicts or existing records were found at the checked snapshot.

Review the open objection at 60a:12 (ZV_C2_L3_008_02), the unresolved question about a decapitated goat at 70b:5 (ZV_C2_L3_023_02), and the superseded ten-priest proposal at 73b:2 (ZV_C2_L3_025_03). The latter is rejected in the continuation. Read-only links beyond the assignment are recorded through 74b:2.

## Verification

From this directory run `python -B replay.py` and `python -B validate.py`. Both passed on the saved proposals. Validation refreshes the local validation report. Review substantive interpretations and any unresolved items before any separate admission decision.
