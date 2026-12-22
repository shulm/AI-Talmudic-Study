# Wave 6 C3 — Zevachim provisional handoff

Scope 74a:10–91b:7, 504 exact IDs, 26 batches (000–025). No next assigned reference. The following passage 91b:8–11 was read for context only.

## Review files

- NNN/IR.json and RECEIPT.json contain the original provisional proposals and hashes.
- CORRECTIONS.v1.json contains 18 unit replacements with before/after hashes.
- LINKS_ANCHORS.v1.json adds 658 exact phrase anchors. Use RESPONSE_LINKS.v2.json for the retained response links.
- ANNOTATIONS.v2.json adds seven atom amendments after the unit corrections and anchors.
- REBUTTALS.v2.json records eight rhetorical responses and residual issues. Earlier versions remain for provenance.
- VALIDATION.v2.json reports final schema, evidence, ID and deterministic replay results. CHECKPOINT.json records batch completion.

Replay order is original IR, CORRECTIONS.v1, phrase anchors, then ANNOTATIONS.v2. Response and rebuttal links are detached. The read-only load and application functions are in final_reader.py and check_replay.py. Running check_replay.py again will refuse to overwrite its existing report. Its finalized() function can be imported to obtain the replayed in-memory IR.

## Limitations

All 134 units retain an abstained structure pass pending character-level partition. The other seven layers contain provisional authored judgments. Exact phrase matches and link integrity do not establish semantic adequacy. Source and commentary were displayed in sequence during batch reading, and separate blind source freezes were not made. The response links and remaining open questions need senior review. No independent review credit, admission, canonical writes or Git operations were performed.
