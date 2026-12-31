# Shabbat 61a and 155b · independent verification of PR 64

**Both readers confirmed the six named local attributions in PR 64 cases 42, 57 and 58. Zero fresh history rows.** Case 57 remains an application of two definitions. Case 58 has a substantive parallel at Shabbat 18a. No new holder is credited from a parallel, an objection or a narrator’s attempted inference.

This is a developmental audit of existing leads at d3f264874c8e8b4d2c72913cad2efbb947e521c8. The [issue 2 coordination note](https://github.com/shulm/AI-Talmudic-Study/issues/2#issuecomment-8265328986) and PR 65 reserve residual discovery for the atlas. No uninspected partition was searched or assigned here. References use the pinned Wikisource segment numbering. The descriptions below are interpretations. Quotations, local choices and full evidence stay private.

## 42 · One sandal, Shabbat 60b:22–61a:11

Both readers needed 60b:22. It supplies the condition from which the discussion infers an exception when one foot is wounded. At 61a:1–2 **רב הונא and חייא בר רב** are the two speakers. The second name includes a patronymic. Neither view is a transmission on behalf of Rav. In :3–4 an attempt to infer Rabbi Yohanan’s allegiance from an incident meets an alternative interpretation. The subsequent right/left discussion concerns the order of putting shoes on. It neither settles the disputed allegiance nor reverses the original pair.

Both identity assessments found the link to Rav Huna, the student of Rav, plausible but circumstantial. The earlier Shabbat 128a:17 dossier (P4) provides a teacher relationship, and N8 and N10 supply transmissions. The sandal passage lacks a distinctive bridge to those occurrences. Neither the opponent’s patronymic nor the alias collision with אבא מרי supplies one. **Historical link unresolved.**

The three detector records all point from the same ancillary attribution at :3 to Menachot 109a:12. Their recorded shared phrases are attribution formulae. They do not establish a duplicate ruling. Menachot is outside the nine-tractate scope. Its ten-line core was withheld, so semantic separation remains unverified. The necessary 60b:22 already had historical contact independently of that link.

## 57 · Calf feeding, Shabbat 155b:3–13

The Mishnah in :3 distinguishes feeding procedures. **רב יהודה and רב חסדא** give competing definitions in :5. PR 64’s hand-feeding scenario at a specified depth distinguishes them, but is a researcher application. Keep it labeled as such. Rav Yosef raises the objection in :6–7. The proposed answer in :8 prevents treating :7 as a final rejection. Rav Ashi’s support in :9 is challenged in :10. The baraita in :13 is presented as support, without an explicit final ruling or a verbatim statement of the constructed scenario.

The two readers recognize the speakers locally. They did not infer a cross-family biography or equate רב יהודה with רבי יהודה. No external weak edge is recorded for this root. Both readers required previously exposed :3, :9 and :10. Absence of graph edges does not establish freshness.

## 58 · Adding water, Shabbat 155b:14–156a:6

Both readings distinguish **רבי and ר׳ יוסי בר יהודה** in two baraitot. The flour dispute concerns liability at a particular stage when two people act in sequence. The bran dispute concerns permission. The challenge in :15 tests transfer between materials and is answered with separate evidence. A liability threshold is insufficient to infer permission. Abaye’s report is not an additional vote. No name is supplied for his teacher by borrowing one from the parallel.

The historical identification of רבי as רבי יהודה הנשיא is **well supported as an inference**. Both readers cited the explicitly glossed title in Levi’s account at 156a:6, together with the recurrence of the pair in Shabbat 87a:8 (P7) and the earlier attribution dossier. At 156a:5 Ze’iri’s teacher is identified differently. The title cannot be expanded mechanically. The local baraita does not spell out the full name. The prior P7 narrative remains outside procedural scope.

- **Shabbat 18a:2–4** repeats the flour dispute. The counterpart is called רבי יוסי in the flour line there, with a fuller patronymic in the ash discussion. Preserve the shorter reading. The ink, ash and earth discussion cannot simply replace the bran evidence. Keep the two flour occurrences in one dependence group for any future use.
- **Shabbat 77a:5** is the actual linked endpoint in the mixed component. Both readers found an analogy in argument form, without the same decision problem. Its accessible Shabbat and Eruvin passages concern measures. Eighteen of 38 component segments in other tractates were withheld. The entire component is not cleared.
- **Shared context with 57.** Both readers needed 155b:3. These are different procedural questions, with no dependence of either conclusion on the other. Retain the shared Mishnah as a context constraint. Do not assume independent partitioning. Both readers marked :3 necessary for 58. One additionally required the parallel and later discussion. Even the intersection of their requirements blocks fresh use.

## Audit boundary

Two separate GPT-6 sessions without inherited coordinator discussion received identical Hebrew windows, anchor references, in-scope linked lines and blank field instructions. They saw source conclusions, without PR 64’s interpretations, nominated identities, previous choices or predictions. The coordinator clarified which neighbor was partial by size. Each reader saw 75 main entries (overlapping 155b windows) and 23 link entries. Both sealed initial findings before receiving the unchanged S01 comparison dossiers 1 and 2 (74 and 52 entries). The same sessions independently assessed identity. Case 57 had local identity review only. No outside-scope source readings, third vote or human certification. Instructions and separate folders on one host provided separation, without OS access enforcement. The coordinator compared the sealed readings with the private PR 64 findings, including propositions, and inspected relevant source lines. This is reference exposure.

The [receipt](REPLAY.json) records 208 distinct supplied coordinates including identity evidence, six original holder/reference matches per reader, and 16 exact quote matches across readers including the additional bran evidence. Automated comparisons check text and keys. Agreement on meaning is the coordinator’s judgment. The [edge inventory](edges.json) separates detector hits from independent sources. Prior contact means the inherited pre-64 exposure union, including controlled earlier reviews. All three focal passages were also exposed by PR 64. No human validation, production admission, training, solver, encoder, gate reopening or change to the refuted witness. S01 remains 0/1/2/0.

## Replay and handoff

From the repository root run Python 3.12 with -B -X utf8 and the relative path to verify.py. Compare parsed JSON with REPLAY.json. [Locks](LOCKS.json) are native-byte SHA-256 under ~/verify64private. Verification also requires ~/outside60private, ~/s62private and the original F:/Talmud_Workspace/releases/bavli_v1_c3925a513961. prepare.py records packet assembly from pinned component definitions, with deterministic link order and an overwrite guard added after staging. It does not rerun discovery. edges.py reproduces the endpoint inventory using read-only SQLite. Public files alone cannot re-establish private semantic judgments.

For the atlas, preserve the flour parallel, the shared 155b context and these reference contacts. The unresolved Menachot link and mixed component should stay flagged. The six original local positions remain useful for development. No extra occurrence here creates an independent history.
