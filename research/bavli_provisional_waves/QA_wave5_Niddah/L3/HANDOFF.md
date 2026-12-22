# Wave 5 Niddah L3 handoff

Provisional proposals for X2 review only. X2 remains the sole writer. No admission, independent qualification or ML eligibility is asserted.

## Scope and results

All 410 exact scope IDs, Niddah 30a:13–41a:3, are represented in 21 batches, 66 units and 477 atoms. Each coordinate has exact pinned Bavli evidence. No gaps or blocked coordinates remain.

Each numbered directory contains IR.json. START.json records the initial pin and conflict checks. CHECKPOINT.json records batch ranges and final hashes. VALIDATION.json contains per-batch results, input hashes, exposure, exceptions and open items.

## Review and replay

The pinned Bavli and Hebrew Steinsaltz were consulted by page and wording. Interpretations identified as commentary-derived carry a commentary reference. Source and commentary exposure preceded some proposals, so this is not blind review. Check the interpretation and speaker assignments independently before any admission.

Run python -B replay.py and python -B validate.py from this directory. Replay reconstructs the authored proposals and both amendment stages and checks the recorded hashes. The recorded file hashes use Windows CRLF serialization. validate.py refreshes VALIDATION.json locally. Do not run the batch authoring scripts or save switches against the finished files.

REFINEMENT.json and FINAL_AMENDMENTS.json record before/after hashes. The authoring scripts and transformation code preserve the changes for replay. Source and snapshot hashes are pinned in START.json and SCOPE.json.

## Exceptions and unresolved items

At Niddah 31b:17 and 39b:12 the Bavli has chapter endings with no corresponding Hebrew Steinsaltz segment. The Bavli was reviewed directly.

- Niddah 31b:9 · ND_X2_L3_004_02 / ob · open — רב יוסף מקשה: הרי זו שבועה במזיד התלויה בחרטה, ועוד נדרש קרבן שבועה אחר.
- Niddah 34b:5 · ND_X2_L3_009_03 / open · open — הדיון בחום הגוף ובסירחון הזרע לאחר שלושה ימים נשאר בתיקו.
- Niddah 35a:3 · ND_X2_L3_010_02 / ob · open — רב יהודה מדסקרתא דוחה את הקל וחומר משעיר המשתלח.
- Niddah 41a:3 · ND_X2_L3_021_01 / ob2 · open_at_scope_end — הרי דין בכור נלמד מפטר רחם; מדוע נצרך המיעוט כאן?

The question at 41a:3 continues beyond scope. Read-only context through 41a:10 is linked in 021/IR.json. No proposals were made for those outside-scope coordinates.

No existing records or completed coverage intersected the assigned IDs at the pinned snapshot. No source, canonical, Git or other worker files were written.
