# Wave 8 C5 provisional handoff

Saved all 37 batches 018–054, covering 950 exact IDs from Pesachim 25b:1 through 57b:3. The original IR files remain the inputs to the additive corrections.

Apply the sidecars in order: ERRATA.json, ERRATA_LINKS.json, ERRATA_CONTEXT.json, then PASS_INDEX_ERRATA.json. They preserve before/after values and input hashes. check_replay.py verifies the saved replay hashes. VALIDATION_REPLAY_FINAL.json records 37/37 checker passes and exact ordered coverage. VALIDATION_INITIAL.json preserves the earlier failing checker report.

The drafts contain condensed clauses. The link repair uses draft readings and includes cross-boundary cases, notably 018/07, 020/06 and the transmission at 021/06–022/01. Senior review should verify clause-level completeness, speaker surfaces and the semantic correctness of individual links. Passing the checker does not establish scholarly completeness or admission. G2 remains sole writer. No canonical, inbox or Git writes were made.

Historical note: an earlier repair rewrote batches 018–021 in place. HISTORICAL_IR contains the recovered pre-repair files, each verified against its recorded before SHA256 in QA_CHANGES.json. HISTORICAL_RECOVERY.json records the checks. The replay above starts from the current saved IR files.
