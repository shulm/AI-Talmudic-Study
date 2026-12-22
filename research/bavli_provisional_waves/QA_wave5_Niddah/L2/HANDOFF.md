# Wave 5 Niddah · L2

Provisional proposal complete for the 410 assigned coordinates, Niddah 20a:8–30a:12. X2 retains sole writing and admission authority.

## Deliverables

- `001/IR.json` through `021/IR.json` contain 88 units and 527 semantic atoms. Each batch has an `EVIDENCE.json` with source IDs, hashes, exposure and cross-unit links.
- `LINKS.json` records 10 cross-unit links, question statuses and boundary context. Of 137 questions, 130 have proposed answers and seven remain open.
- `VALIDATION.json` records the mechanical checks and before/after hashes. All 410 coordinates have exact quoted evidence. No gaps, duplicate IDs, dangling links or invalid quotes were found.
- `RESERVATIONS.json` records the read-only scope comparison and absence of existing source records, coverage or proposed-ID collisions. The other worker scopes had no overlap at verification.
- `CHECKPOINT.json` records completion and final hashes. Batch 021 contains coordinates 301–320, recovered during the coverage check. Batch 020 contains the final ten coordinates.

## Open questions for X2

| Reference | Reason |
| --- | --- |
| Niddah 20b:15 | The Yalta example does not settle the general reliability question. |
| Niddah 21a:12 | The first formulation leaves the objection standing. A second formulation follows. |
| Niddah 22b:6 | Duration of soaking remains תיקו. |
| Niddah 23a:23 | The viability objection does not yield an explicit ruling on the proposed betrothal. |
| Niddah 23b:4 | The dove analogy is rejected. The human form in an animal remains unresolved here. |
| Niddah 24b:5 | The alternative readings do not explicitly settle the seven-month animal birth question. |
| Niddah 28a:3 | Ravina proposes Rabbi Eliezer. No explicit reply from Rav Ashi appears in the continuation. |

## Exposure and limits

The author consulted AGENT_HANDOFF.md, the scope, pinned Wikisource Bavli and Hebrew Steinsaltz, the prescribed format references and adjacent source context. The source and commentary were read together by amud and wording. Commentary explanations are attributed where used. The opening continues the black-garment episode from 20a:7. The closing continues into 30a:13–17, followed by a new mishnah at 30a:18. Adjacent material is read-only context.

This is an AI-authored provisional proposal. The eight qualification passes remain abstained pending independent scholarly review. No admission, ML eligibility, canonical write, source edit or Git write was performed. Mechanical validation does not certify the interpretations.

## Replay

From this directory, run `python -B finalize.py --check` and `python -B reserve.py --check`. The authored `bNNN.txt` files, `enrich.py` and `build.py` provide the derivation. Running `finalize.py` without `--check` regenerates local proposal files. Avoid invoking `build.py` directly on the final outputs because it writes intermediate batches.
