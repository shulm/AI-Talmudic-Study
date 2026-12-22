# Wave 6 · Zevachim · L1 provisional handoff

## Coverage

Completed all 504 assigned IDs, Zevachim 22a:9–38a:14, in 25 sequential batches of 10–25 coordinates. The proposals contain 77 sugya units and 578 atoms, including 59 commentary-attributed atoms. C2 remains the sole writer. No canonical admission or independent review is claimed.

## Files and replay

- START.json and SCOPE.json bind the assignment, pinned source, Hebrew Steinsaltz and starting snapshot.
- NNN/IR.json contains the proposals. CHECKPOINT.json records batch hashes, coverage, gaps and next reference.
- SOURCE_AUDIT.json records source and commentary hashes by coordinate. RESERVATIONS.json records sibling scope checks.
- ROLE_AUDIT.json and role_context.py distinguish literal, normalized and contextual attributions. CHANGELOG.md records substantive review decisions.
- VALIDATION.json records mechanical checks, batch hashes and question exceptions.
- specs.txt preserves the authored readings. The local scripts produce the IR and apply the recorded corrections.

Run python -B produce.py, python -B validate.py and python -B role_audit.py from this directory to replay. Validation stops if the pinned snapshot has changed. These commands write only within this directory.

## Exposure and limits

The assignment, scope, runner and Wave 5 example format were visible before authoring. Bavli and Hebrew Steinsaltz were read together by page and paragraph. No blind or independent review credit is claimed. Mechanical validation checks evidence strings, scope, schema, links and replay. It cannot establish scholarly accuracy.

Zevachim 31b:13 and 36b:15 are chapter endings without corresponding Hebrew commentary paragraphs. The source segments remain covered. Four questions remain unresolved in the proposal at 24a:6, 30a:2, 30b:7–8 and 31b:2. See VALIDATION.json for exact unit and atom IDs. The last objection at 38a:14 links to read-only context through 38b:3. Review the alternative wording at 30b and contextual role expansions before admission.

No blocked coordinates or overlapping sibling reservations were found. No Git, canonical, source or other-worker writes were made. All proposals remain provisional for C2.

