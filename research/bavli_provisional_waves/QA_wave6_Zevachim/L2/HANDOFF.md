# Wave 6 · Zevachim · L2

Provisional proposal author handoff for C2. Scope **38a:15–55a:17**, 504 pinned coordinates. All 21 batches of 24 are saved in source order. The proposals contain 102 units and 630 atoms. C2 remains the sole writer.

## Files and replay

- `NNN/IR.json` contains the compact proposals. `NNN/EVIDENCE.json` records input hashes, coverage, exposure and cross-unit links originating in that batch.
- `LINKS.json` resolves cross-unit relations to stable IDs. Within-unit relations are in the IR. `SEAMS.json` records all 20 batch continuations. `BOUNDARIES.json` identifies adjacent read-only context.
- `QUESTIONS.json` records 184 provisionally answered questions and 9 open or qualified questions. `CHANGES.json` records reconciliation changes and additions. `BASELINE.json` preserves the initial batch hashes. The authored `bNNN.txt` files and `enrich.py` permit replay.
- Run `python -B finalize.py --check` from this directory for read-only deterministic comparison. Running `finalize.py` without the flag rewrites local derived files. Avoid `build.py` on the reconciled output because it writes the initial proposal form.
- `VALIDATION.json` records mechanical validation and final hashes. `CHECKPOINT.json` records the completed scope. `RESERVATIONS.json` records the overlap check.

## Review points

The following remain open or qualified in the question ledger.

| Reference | Review point |
|---|---|
| 42b:1 | Rav Ashi’s reconstruction remains difficult against the wording בין בין. |
| 48b:26 | The objection concerning sin offerings and excision remains; a different rationale and an alternative derivation follow. |
| 49b:15 | The leprosy example does not settle the sacrificial case. |
| 50a:2 | Rabbi Yirmeya’s proposed inference by בנין אב is challenged. |
| 50b:5 | Explicit תיקו for גזירה שווה to בנין אב. |
| 50b:6 | The קל וחומר to היקש depends on accepting Rav Pappa; otherwise תיקו. |
| 50b:12 | The proposed קל וחומר to בנין אב is rejected as evidence. |
| 52b:10 | Rava’s challenge depends on reading the phrase as referring to remnants; the פרוכת reading defeats that inference. |
| 52b:14 | Two accounts of the difference remain. The attribution to the two amoraim is unresolved. |

At 44b:17–45a:1 the short introduction and reply cross a page boundary. The source introduces רבא, while Steinsaltz mentions רב יוסף in explaining the reply. The proposal leaves the reply’s attribution uncertain. At 52a:6–7 the named tannaitic positions follow Steinsaltz’s explanation of the anonymous מר סבר clauses. The commentary attribution is marked in the IR.

## Exposure and limits

The pinned Wikisource Bavli and Hebrew Steinsaltz were viewed by amud and wording throughout the assigned range. The handoff, scope, pinned metadata and format references were also viewed. Adjacent passages were read for continuity only. No full commentary was copied. No independent qualification, admission or ML credit is claimed. Mechanical validation checks schema, exact anchors, IDs, links and replay. Scholarly judgments remain provisional for C2.

The pinned snapshot had zero existing records or coverage in this scope. The other Wave 6 reservations checked had zero overlapping IDs. No Git, canonical, source or other-worker writes were made.
