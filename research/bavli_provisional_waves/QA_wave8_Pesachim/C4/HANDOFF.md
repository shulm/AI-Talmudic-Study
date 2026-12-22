# Pesachim Wave 8 C4

All 37 assigned batches, 055–091, are saved provisionally. The scope contains 938 unique IDs, from Pesachim 58a:1 through 87a:14. G2 remains the sole writer.

Each batch contains an IR.json. CHECKPOINT.json records the original proposal hashes. AMENDMENTS.json contains 18 additive atom replacements with before/after hashes and reasons. Apply them in order to the matching original batch and atom. CONTINUATIONS.json records adjoining passages and the read-only continuation at 87b:1.

VALIDATION.json records schema, exact evidence, ID coverage, ordering, attribution surfaces and additive replay checks. Authored replay passed for 36 batches. Batch 084's current author_084.txt does not reproduce the saved IR. Its saved hash and evidence validate. Preserve that IR and treat the text file as an unmatched working draft.

The checks establish mechanical integrity. Some clauses are compressed into single atoms and layer declarations and interpretations need senior scholarly review. Commentary-derived interpretation and cross-boundary links need particular attention. No qualification, admission, publication or Git changes are claimed.

Run audit.py and continuations.py with PYTHONDONTWRITEBYTECODE=1 and PYTHONUTF8=1 to regenerate the local reports. audit.py reads the HG2P packets and checks for inbox conflicts before validation.
