# Wave 5 · Niddah · L1 provisional handoff

## Result

Completed 410 of 410 assigned coordinates, Niddah 8b:9–20a:7, in 22 batches (000–021), 93 units and 569 atoms. There are no blocked coordinates or coverage gaps. These are provisional proposals for X2, the sole writer. No records were admitted or submitted to canonical data.

## Files

- START.json and SCOPE.json identify the pinned inputs and exact assignment.
- NNN/IR.json contains the compact proposals, evidence, attribution, conditions, relations and continuation links.
- CHECKPOINT.json records each batch's hash, coverage and final next reference.
- SOURCE_AUDIT.json records per-coordinate source and Hebrew commentary alignment and hashes.
- VALIDATION.json records input hashes, batch hashes, checks and exceptions.
- specs.txt and the local Python scripts preserve the authored proposals and deterministic replay.

## Review notes

The pinned Bavli was read with Hebrew Steinsaltz by page and paragraph, checking words and context. Interpretive additions are attributed to the commentary. Source, assignment, runner and example format were visible before authoring. This work has no blind or independent review credit. The preceding 8b:8 and following 20a:8–9 are read-only context; the final unit links to the continuation.

Two questions retain unresolved status in this proposal: ND_X2_L1_008_02:a0 (דינא תנן או לטותא תנן) and ND_X2_L1_009_03:a1 (והא חוששת אמרת לן). The questions at ND_X2_L1_010_00:a1 and ND_X2_L1_018_00:a0 link to answers in later units. Review these links and the unresolved readings. Niddah 12b:11 is a chapter ending with no corresponding Hebrew commentary paragraph in the pinned input; the Bavli remains covered.

## Replay and limits

From this directory, run python -B produce.py followed by python -B validate.py to rebuild local proposals and validate the pinned inputs, exact IDs, evidence, compact schema, roles and links. The validation checks the snapshot again and stops if it has changed. Mechanical checks do not establish scholarly correctness. X2 should independently review the proposals before any admission. No Git writes, original corpus edits or other-worker writes were made.
