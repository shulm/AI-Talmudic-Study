# O01 · Procedure disputes beyond the PR60 candidate graph

**Prospective assignment only.** [Execution prompt](NEXT_AGENT_PROMPT.md) · [Machine contract](DESIGN.json) · [Independent accounting](PUBLIC_REPLAY.json)

## Review of PR63 and issue 2

[PR63](https://github.com/shulm/AI-Talmudic-Study/pull/63) at b16b33698de19d87e727ee142cb83c25a3440c95 delivered the [S01 report](../bavli_decision_supply_audit_v1/runs/s01/REPORT.md) and [issue handoff](https://github.com/shulm/AI-Talmudic-Study/issues/2#issuecomment-8265195690). The historical issue opening predates the executions. Use the dated handoffs and immutable commits.

I accept SUPPLY_AUDIT_COMPLETE as a bounded inventory. All 34 new packets and six relevant cached cards are accounted for. N31 and P2 receive one conservative component credit. Thirteen components support coherent target problems, eleven have scoped historical links and three clear the inventory filters. Two clearances came from new material and one from the cache. The independent count is conditional on the recorded semantic judgments.

| Target hypothesis | New packets | Coherent decisions incl. cache | Historical links on decisions | Cleared | Conditional ceiling |
|---|---:|---:|---:|---:|---:|
| רבה | 8 | 1 | 1 | 0 | 0 |
| רב הונא | 11 | 6 | 5 | 1 | 4 |
| רבי יהודה הנשיא | 9 | 2 | 2 | 2 | 2 |
| רבי שמעון | 6 | 4 | 3 | 0 | 5 |

The ceilings depend on enumerated pending cases, exposure decisions and review judgments. They are not mathematical bounds on the corpus. No target reaches eight. The twelve background packets stayed unopened. Preserve the old 97/100 optimistic background and PR61 FIXED_WITNESS_REFUTED. PR56/57 remains insufficient. PR32 remains a primary failure, PR20 unresolved and PR27 post hoc. No PR18 execution. Personalization remains untested.

### Verification and limitations

Run python -B -X utf8 research/decision_functions_2026-12-31/bavli_outside_graph_disputes_v1/review.py from the repository root. It uses git show at the PR63 SHA and recomputes the layered ledger counts, component collapse, selected-event accounting, exposure and identity flag consistency, gate and budget. Compare parsed output to PUBLIC_REPLAY.json. It does not independently judge the Hebrew or prove that every graph lead was correctly classified.

The original S01 read-only verifier also passed on this workstation with committed S01 bytes, checking 40 private cards, packet lines and 88 private JSON digests. A normal Windows checkout first failed at the gate digest. The file PRIVATE_DIGESTS.json in Git uses LF while the working copy used CRLF. Both hashes are in PUBLIC_REPLAY.json. Use a separate checkout with core.autocrlf=false at checkout time or materialize exact S01 blobs in a temporary mirror. Keep the original private bytes unchanged. No new labels, source readings, discovery scan, fit or allocation were commissioned here.

Two review limitations matter for O01. First, inventory.py encodes reviewed decisions and exclusions in case-specific sets. Replaying them checks consistency, not source truth. Require a per-case reason and pre-adjudication evidence for each verdict. Second, the prior identity dossiers reuse reader sessions and their local evidence. Historical links are interpretive. O01 measures local disputes only, with separate counts for textual hypotheses. Never treat a new mention as a new historical choice.

## Why this next question

S01 accounted for every direct unexposed target family in its finite graph. Reordering those families cannot reveal additional sources. In PR60, broad topic and role screening and the segment-level problem proxy could miss compact direct rulings or different thresholds expressed across nearby clauses. O01 asks whether genuinely new families contain two maintained rulings under the same conditions. Its denominator excludes all 1,194 strong roots of C, not just the saved allocation. The screen gives first priority to the four previous hypotheses but accepts other scholars. It is a targeted discovery exercise, not a prevalence estimate.

One pass in the inherited nine tracts, at most 24 new families, six per batch, two independent source readers each and at most six adjudications. These are new planning choices intended to bound the next review. No backfilling. PR #64 already reported five direct local contrasts and one application among 60 leads. These are prior observations. Exclude their contacts from fresh review. See the [prompt](NEXT_AGENT_PROMPT.md).

**Atlas coordination required.** Under [issue #2](https://github.com/shulm/AI-Talmudic-Study/issues/2#issuecomment-8265328986), O01 is a proposed module of the larger programme. Do not dispatch separately. Before claiming or processing data, verify a recorded atlas assignment of an exclusive residual partition to O01. Without it return COORDINATION_ALREADY_ASSIGNED and cite the current coordination record. Treat [PR #64](https://github.com/shulm/AI-Talmudic-Study/pull/64) at d3f264874c8e8b4d2c72913cad2efbb947e521c8 as a completed preliminary screen. Reconcile later updates too.
