# Frozen Taanit next20b comparison

Verdict: **REWORK_TARGETED**, bounded to the issues below. This is a nonblind comparison of independently frozen producer060 and source-only reader initial plus two precomparison errata, with a fresh reread of the pinned original Wikisource Talmud Bavli. It does not authorize promotion, publication, admission, or ML use.

Exactly **Taanit26a:8–26b:13,20 segments and160 layer cells** were assessed. Context contributes no core coverage. Candidate remains761 completed segments per layer; canonical remains741. No frozen-side, canonical, owner, or ledger changes were made.

## Required producer work

- **P01,26a:8:** add a qualification edge from the Friday-Mincha exception to the general maamad reading schedule. “ערב שבת במנחה לא היו נכנסין מפני כבוד השבת” is already correctly represented as a rule and a Sabbath-honor reason. The missing item is the explicit relation to the general schedule, not the exception itself. Reader initial had the same graph gap; independent ERRATA.001 adds the edge.
- **P02,26b:9–10:** add three directed contrast/distinction relations between the actual contrary outcomes: Meir/Yehuda on Mincha and Neila, Meir/Yosi on Mincha, Yehuda/Yosi on Neila. “במאי קמיפלגי” explicitly frames a dispute. Producer preserves the right rules and reasons but lacks direct opposing-outcome edges. Do not invent a Yosi early-service dispute. Effective reader has the three edges; its initial reading did not.

These are **four bounded graph additions**, not four missing factual propositions. Exact original record bindings, quotes, offsets, and proposed actions are in FINDINGS.json. Preserve original versions and revalidate affected closure/coverage after any separately authorized repair.

## Reader findings kept separate

**R01:** ten explanatory utterances at26b:10–12 label their textual voice only with Meir, Yehuda, or Yosi. Their holder attributions and substantive conditions are correct, but the anonymous Gemara account introduced by “סבר” should remain distinct from a direct quotation by that tanna. Producer explicitly represents both levels. Revise the ten voice labels and add linked anonymous explanatory attributions without replacing the named position holders.

**R02:** at26b:7, `ta060.ind.c.b7.challenge` describes the occurrence of an objection but marks that meta-proposition `challenged`, inherited by its position row. The initial understanding of the Mishnah is challenged; the occurrence of the objection is attested. Use an asserted meta-proposition or explicitly formulate the challenged premise. The underlying question and reconstruction are preserved.

All22 source-only self-audit events remain visible, including the initial receiving-boundary defect at26a:10, question/lemma voice additions, relation additions, and atomic expansions. They are not automatically counted as22 independently confirmed errors. Initial496 records,555 retained versions,553 effective active records remain separate.

## Unresolved and non-error differences

**U01:** attribution of the26b:4 immersion tail remains unresolved. The named Rabban Shimon ben Gamliel opening clearly frames the festival report; “כל הכלים טעונין טבילה” has no renewed speaker formula. Reader categorically assigns him; producer retains anonymous-tail uncertainty. A broad continuing-speech reading is possible, so this is not certified false attribution. Exclude categorical scholar-choice use pending resolution.

**G01–G03:** composite/atomic claims, narrative position rows, and grouped/per-segment structures differ. They are not factual omissions merely because record counts differ. Both preserve calendar groups, all ten calamity events, both Temple destructions, narrative and scriptural content, Akiva’s changed teaching, Ben Azzai→Yehoshua transmission, Nachman→Rabbah bar Avuha transmission, and Rav Yehuda→Rav transmission. They do not force the image installer’s identity. Prayers remain wishes; rejected or initially retracted views remain recoverable. Producer inherited058 records are actual reused active records, not new textual occurrences.

**C01:** the reader fully read immediate context through27a:2 and declared later-chapter limitations. Producer selectively read later chapter continuations. Comparator reread both relevant ranges: oral-reading parsing, clan alternatives, Hallel, breach dates, Temple fire timing, week/Thursday/final-meal restrictions, bed disagreement, and differentiated vineyard speeches. Producer’s extra context is neither reader core omission nor extra core credit. Neither receives full later-chapter extraction credit.

No wholly absent core factual proposition was identified in this exact comparison. This is not a completeness theorem, representative accuracy result, or recall estimate. The manual78-group bidirectional map accounts for81 producer core claim records,92 initial-reader and94 effective-reader core claim records; these are overlapping record occurrences, not unique topics.

## Integrity and retained failures

The exact61 accepted raw-byte native proposals replay to the pinned base. Applying the frozen proposal reproduces candidate SHA256 `1f25e583a1cc7f601cc776fc17cbf798572fcdcd87f5c3022ca9e03d0a866024`. Reader initial plus both errata replay natively to `8907c06a9c45fc1b292b7ea108e9128333793cbdeb5d8ca09f5730910b030c9a`. Exact160-cell scope, literal quotes/offsets, primary partitions, active links, coverage reverse closure and native constraints pass. Supplemental linked-scope checks pass for all491 records in the new060 plus reused-core transitive dependency closure.

The broader all-history supplemental audit found **four inherited, out-of-window attribution scopes** that contain a record ID followed by prose instead of an exact active ID: `ta.gemara001.opening.attributions.50.r20261126`, `.54.r20261126`, `.71.r20261126`, `.75.r20261126`. These are enumerated in SCOPE_EXCEPTIONS.json. They are outside the491-record closure. **Full-history supplemental linked-scope is not PASS.** Native replay PASS does not erase these exceptions.

The original strict comparator assertion failure and helper text are preserved. An interim diagnostic enumeration still used an overly broad PASS label; its output is retained as INTEGRITY.prereport001.json and explicitly superseded by final INTEGRITY.json. The helper reconstruction provenance is disclosed in PRESERVED_FAILURES.json.

Producer’s prefreeze zero-edge-rationale failure, failed author bytes, and frozen repeated-CR exception remain pinned. Reader’s command-length transport failure, cp1252 decoding failure, and premature initial-only final-validation output remain pinned. None is silently repaired or credited as a successful attempt.

## Reproduction and artifacts

Run `python -X utf8 verify.py` in this directory. It checks frozen hashes, reruns the independent61+proposal and initial+twoerrata native replay without writes, verifies deterministic manual mapping/matrix outputs, and checks original source spans. `compare.py --verify-only` and `semantic.py --verify-only` are the component commands.

MATRIX.assessed.json contains all160 individual assessments, including all zero cells and all20 reused inherited record IDs, with exact frozen rationales, hashes, original/effective bindings and source-specific dispositions. BIDIRECTIONAL_CLAIM_MAP.json contains every core claim in both directions. FINDINGS.json keeps classified issues and adjudication states separate. FINAL_MANIFEST.json binds the delivery; temporary display views and caches are excluded.

Source: Wikisource Talmud Bavli, Taanit, Hebrew, CC-BY-SA (no numeric license version inferred). All task eligibility counts remain zero; human certification, admission and ML eligibility remain false. No automatic agreement rule or recall estimate was used.
