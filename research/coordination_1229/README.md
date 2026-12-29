# Coordination audit · 29 December 2026

[Tractate ledger](LEDGER.md) · [Chullin review](source265.md) · [Bekhorot proposal](w032.md)

## Snapshot and assignments

Base PR53 a8e086d5a8bb8fed8e001ad62a21014c2629a5fd. Among inputs52 branch pins only PR40 moved, from 6e8ca3d26d7db69dd1dc1479f116250c371600f4 to 5ae3ddb1bae1e448979878cd96b92f51a8e74164. The ledger projects this delta onto bavli_v1_c3925a513961. No rebuild or release pointer change. Direct SQLite counts give 74,293 represented, 63,236 cited, 111,277 canonical and 107,319 provisional records before the delta. The projection adds 168 previously outside IDs and 423 provisional atoms assuming one effective row each. 25 whole and 12 partial tractates. Zero independently qualified records. Separate reviews include ten Meilah occurrence events and 30 independent segment events. None grant admission.

PR11 calibration and PR17 lanes feed the later integration work. Use PR30 assembled data once, preserve PR51 frozen references and PR53 revisions. Avoid double counting closed PR34 inside PR36, recovered waves overlapping lanes, or PR46–48 amendments as additional production. Shevuot (X1), Meilah, Beitzah and Bava Kamma (C1) have full artifact coverage. Worktrees can lag remote tips. No evidence that all prior producers are still active.

This session closed three parallel tasks. Annotation proposed eleven W032 clauses after eleven anchor checks. Independent reader checked twelve batch 265 atoms and raised two issues. Schema reviewer delivered the delta checker. Coordinator checked prior IDs, original offsets, registry and inference. No changes applied to producers. Next route W032 to G5 and 265 to C3 for hash-bound decisions. Reserve Chullin 85a:18 onward for C3, keep Sanhedrin's 4,133 missing coordinates on hold and check existing reservations before assigning any remaining gaps. For future packets key one writer by lane, source digest and coordinate range. Give a separate reader only source and continuation, lock their reading before comparison, then require adjudication and release gates. Preserve negative decisions.

## Reproduction and constraints

From this directory run python -B check_delta.py and python -B ledger.py PATH_TO_bavli_v1_c3925a513961_SQLITE with both C3 commits fetched. The former also accepts base and head for additive batches. The latter is snapshot-specific. Offset checks use source_segments.text because cleaned text changed some offsets. Do not publish the database. A failed initial subdirectory run led to resolving the Git root explicitly.

Three Git processes read 89 blobs in one batch after ancestry and path checks. Structural run reported 0.365 s, empty delta rejected. 29 batches, 1,344 layer rows, 103 internal links, 423 exact evidence matches. Checkpoint totals, manifest hashes for coverage and atoms, delta IDs and prior C3 record ID collisions checked. No semantic certification. Reuse the local release and send readers only changed windows. Full gates remain necessary at integration. PR53 reports 36 gates and 79 tests with one fixture skip per release, ten unapplied proposals and 196 outstanding weak links from the pilot. Context costs, live agent utilization and relative model speeds are unmeasured. This audit used local files and GitHub, three AI workers, zero paid external inference requests, zero fits and no new corpus downloads. Total tokens, billing, CPU and RSS unavailable.

## Decision research

Issue 2 and PR32 at 73f4f76bbf30669abcd0f6963f541bc26f7c929c supersede PR31. Recounted 82 public H1 statuses and matched verification receipt SHA-256. Summing binomial masses from 40 through 82 at .80 gives .99999999992784. Only 40 passed against 72 required. 42 failed, none unresolved. VERIFIED_COMPLETE / PRIMARY_FAILURE, qualification false. Reported lower bound .392429, mean contrast .502822, all failures missed contrast. Reported 246 shared fits, 656 wrappers, 31,488 personal solves, 1,856.0625 CPU seconds and 158,326,784 sampled peak bytes within 3,600 seconds and 4 GiB. No replay of private arrays. Do not rerun.

Earlier reported evidence, without independent refit

- PR4 DICES B3 and M1 NLL both .720449, interaction difference below tolerance. PR5 SRO eight choices inconclusive against matched donors, PR8 follow-up cannot restore blindness.
- PR7 diagnostic null failure, PR12 bounded two-realization synthetic success. PR15 short histories failed null degradation at .052186 and .057411 against .01. PR18 separate unexecuted plan.
- PR20 remains numerically unresolved at 1.22325e-6 versus 1e-6, contrast failed throughout. PR26 saved evidence and PR27 post hoc diagnostics with 384 engineering attempts do not repair it. Preserve reporting recovery and E/101 contrast .516557.
- Next external study awaits separate review. First audit TID-8 CommitmentBank terms, revision, respondent linkage, semantics and 16 supports without outcomes. Stop on failure. No automatic replacement, launch or estimated-base .009 guarantee.

## Corpus pilot decision rule

SQLite gives 5,063 candidates and zero eligible. All 1,614 registry entries lack historical disambiguation. Among effective holder mentions 486 are ambiguous and 2,536 unresolved. Grouping effective holder attributions by surface with more than one tractate and more than one distinct person ID yields 45 reconciliation targets. Resolve against chains and generation evidence before pooling.

Proposed feasibility floor, not a powered validation design. Require 20 independently identified scholars each with 16 distinct support and four held-out binary decisions (400 scholar-decisions minimum), plus disjoint development scholars and at least three tractates. Require two source readings and adjudication of actual alternatives, conditions, holder and final status. Retain competing versions, anonymous arguments, reporters and rejected stages as context only. Mask identity, conclusions and answer clues. Group parallel questions, variants and linked discussions before splitting. Keep every test query family out of training and support. Treat textual order as nonchronological unless dated independently.

Freeze grouped new-person splits and separate leave-tractate and leave-generation tests. Compare population frequency, text alone, history alone, text plus personal offset and interaction against matched shuffled histories. Use equal supports, paired log loss against offset, Brier, accuracy and calibration with scholar and question clustering. Estimate power on development data before setting confirmation size. Stop if support, chronology for temporal claims, or group independence fails.
