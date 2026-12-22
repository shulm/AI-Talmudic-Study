# Wave 7 C3 provisional handoff

Proposals saved for 34 batches, Shabbat 121–154, covering all 673 scoped IDs from Shabbat 111b:1 through 134b:23. There is no next assigned reference. X1 remains sole writer.

## Files

- `Shabbat_NNN/IR.json` contains provisional semantic proposals.
- `CONTINUATIONS.json` records 25 cross-batch or outgoing links.
- `CHECKPOINT.json` records final batch hashes.
- `VALIDATION.json` contains per-batch hashes, checks, and attribution exceptions.
- `validate_local.py` reruns the mechanical checks using read-only pinned inputs.

## Validation and limitations

All 34 compact checks passed without warnings. Exact scope order, pinned Bavli text, snapshot and commentary hashes, evidence substrings, answer targets, and duplicate exclusion against the pinned snapshot and current inbox were checked. Canonical JSON round-trip replay passed. The replay does not regenerate authored interpretations.

The validation report flags 119 role surfaces for review and 55 contextual role surfaces. Review these against the passage and its context before accepting the proposals. Semantic completeness and attribution remain provisional. The checker cannot establish scholarly correctness.

The source and Hebrew Steinsaltz were read for proposal preparation. Commentary-dependent claims are labeled. No canonical records, inbox entries, source corpora, or Git state were written by this work. No admission or independent-review credit is asserted.
