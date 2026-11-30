# Bavli partial release — 20261130_01

**Required work remains: 11,856/81,793 source coordinates completed in each of eight passes; 69,937 remain. No tractate is fully admitted and no supervised records are eligible.** Actual coordinate intersections were checked for all37 jobs, rather than inferred from equal pass counts.

This immutable capture preserves ledger12 and review delivery039. The live coordinator ledger14 subsequently records the independently checked Arakhin correction; the scoped Sanhedrin20 continuation is separately authorized. Never reset live jobs to this capture. All prior releases retain their original bytes and qualifications.

**Post-publication admission finding:** A further synthetic audit found that admission2.0 did not require source-pass observations for every completed reconciliation coordinate. [Core admission using that version is now held](continuation_20261130/ADMISSION_GATE_20_HOLD.json); [Admission2.1 has since passed independent verification and been adopted](continuation_20261130/ADMISSION_GATE_21_ADOPTION.json), with39 tests,11 independent adversarial rejections and a real-data export check. No real admission receipt has been issued. No actual tractate was admitted, and the immutable zero-admission release and export-accounting checks remain valid. Coordinate-prerequisite checks are unaffected.

## Contract and source access

The authoritative [run contract](../RUN_CONTRACT.json) remains unchanged; the [active pointer](../../ACTIVE_RUN.json) and coordinator assignment ledger describe live ownership. Frozen production commit is `15bba19d80273232b4554dfe507ceb37e97843a2`. Prospective export/admission engineering is published at commit `0282ddbb7933b16ac743512021598811b91a0210`; it adds opt-in gates without modifying historical execution.

|Artifact|SHA-256|
|---|---|
|Run contract|`6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174`|
|Production schema|`43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa`|
|Production protocol|`ee727cd4cb9f19f893a2d4f2232c7df0e9e323647d7336c6eae3edbc86b1ceb2`|
|Source manifest|`11997b5ed2c4e2faf84f625164e93f85084fc36c54ce8ba874644835ce071e9c`|
|[Input manifest](../integration_20261130_01/INPUT_MANIFEST.json)|`782683caf27ab2b46dbb8a418b01872b309ef3756d0de78be32a4865a90abfc8`|
|[Policy manifest](../integration_20261130_01/POLICY_MANIFEST.json)|`b0a35e53ac0feac49957b0d85d584b9419ee18c0774bc914267e6aa6d684217a`|
|Base output manifest|`545463bfdff518c78fba24af4e6d58530878cbe177ef384c291b27e296848fef`|
|[Successor output manifest](assembled_20261130_01/OUTPUT_MANIFEST.json)|`70e6b539b06d244635c4bb801fe10dc6bacfa293034bba5da88aedc04347d29f`|
|[Review overlay](continuation_20261130/overlay_current/OVERLAY.json)|`e5b8ebe938047f19aa42c903abd479201dc442b519d5fd426c0f7643002ce49b`|
|Successor code|`613ba03a3a6f0ffa4375c761497a955e34d02f5436dcfe42c23875657d09e43a`|
|Prospective admission code|`85f4deb9c8a7b4c4a08f386dd680d1610441cdcdd922e50e008e633f6ea2c9e3`|

All six lanes have verified local source access at `F:/Sefaria-Export-master`, covering37 files and81,793 segments. [Source audit](continuation_20261130/SOURCE_ACCESS.json) and [package verification instructions](../../../bavli_source_access_v1/README.md) preserve exact hashes and commands. Full source copies remain outside Git. No remote-platform source transfer is claimed.

## Export accounting and review restrictions

The release includes98,438 provisional active records, preserves100,090 record versions, and excludes13 active records. Every included key is accounted for:97,888 occur in the contextual sugya union and550 are explicitly pending placement. Pending rows retain native IDs, exact hashes and source coordinates; they earn no new source credit and do not assert semantic attachment. Contextual sugya overlap remains permitted.

The original tables, ledgers and historical versions remain byte-preserved. Additive `views/active`, `views/history` and `views/unlinked` separate applicable active rows from excluded/superseded or nonrecord subjects. Consult the active companion restrictions when using records. Existing root auxiliary ledgers are historical all-version views, not cleared active-only data.

There are114 exact restriction bindings, including21 typed reader-record bindings. The overlay distinguishes detector candidates, confirmed producer defects, reader errors, bounded closures, uncertainty and optional recommendations. It preserves Tamid P1/S1 bounded closures, P2/P3 optional scope, R1/R2 reader omissions and U1/U2/U3 uncertainty. Makkot U1/U2 remain qualified. No bounded closure implies full-tractate admission or automatically transfers to a newer snapshot. The overlay is explicitly partial evidence, not an exhaustive clearance inventory.

The senior audit's frozen577-record omission was reproduced on its original input. Its status query yielded45 matches, with17 additional conditional/unresolved cases tracked separately. Matches require source adjudication. Arakhin review confirmed13 local-stage status errors and one transmission-role error, while three other candidates remained coherent. The later repaired checkpoint is preserved separately in [promotion receipts](continuation_20261130/arakhin_promotion_receipts/); this frozen release retains the earlier snapshot and quarantines its confirmed role defect.

Review039 reports2,325 source-reading cores and1,177 historical comparison coordinates; these are not exact-version acceptance of all records in this capture or a planned-review percentage. Later delivery040 is imported separately, including completed Tamid census reading, additional targeted Sanhedrin reading, and pending comparison findings. It does not change this release cutoff. Required review, source-based omission evidence and qualified admission remain incomplete.

## Integrity and reconstruction

All37 captured proposal chains replayed against pinned sources. Independent verification checked every output hash, base-byte preservation, active/context/pending partition, complete auxiliary-history conservation, typed evidence pointers and all114 restriction bindings. Thirty prospective-gate tests and eight independent adversarial admission cases passed. The old runner's reconciliation-prerequisite gap was reproduced and remains historically unchanged; prospective production must enforce actual coordinate prerequisites before canonical submission. Mechanical checks do not certify scholarly truth or observed independence.

The [independent final gate receipt](continuation_20261130/INDEPENDENT_VERIFICATION.json) approves these bounded partial-release gates and explicitly retains0/37 admissions. See [independent current verification](continuation_20261130/independent_current_verification_20261130.json), [actual-coordinate prerequisites](continuation_20261130/independent_actual_prerequisites_20261130.json), and [two clean rebuilds](continuation_20261130/DETERMINISTIC_REBUILD.json): all1,809 base files and1,848 successor files matched byte-for-byte. No real admission bundle is supplied. Human certification and ML eligibility remain false.

Reconstruct in new external directories, using the committed code and exact source copy:

```powershell
python -X utf8 research/bavli_integration_release_v1/assemble_sharded.py --input research/bavli_dataset_runs/run_20261125_01/integration_20261130_01 --output F:/Sefaria_QA/REBUILD_BASE_NEW --source-root F:/Sefaria-Export-master
python -X utf8 research/bavli_integration_release_v2/successor.py --base F:/Sefaria_QA/REBUILD_BASE_NEW --overlay research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261130/overlay_current/OVERLAY.json --output F:/Sefaria_QA/REBUILD_SUCCESSOR_NEW
```

Compare both manifest hashes above and every listed physical hash. Reconstruct sharded logical streams by concatenating the listed part bytes in `JSONL_STREAMS.json`, without reserialization. The overlay is committed with its evidence; rebuilding it from mutable live review directories is unnecessary. Source attribution and license metadata remain in `SOURCE_LICENSES.json`.

## Continued work

[All37 remaining jobs](REMAINING_INTEGRATION_20261130_01.md) retain exact missing counts, first missing references and captured ownership. The current general production hold is preserved, with an explicit exception for [gated Sanhedrin20](continuation_20261130/SANHEDRIN20_AUTHORIZATION_001.json). Horayot preparation awaits review capacity and a scoped owner authorization. Later review corrections must bind exact snapshots and dependencies before promotion or admission.

No supervised export is made. Before any future task adapter, verify family grouping, source overlap, derivatives, input cutoffs and leakage through summaries, titles, rationales, continuations and retrieval. Global identity merges and unsupported parallel families are not inferred. Optional enrichment and benchmark adapters do not block core delivery. Draft PRs remain unmerged; this is a valid partial corpus, not a completed full-corpus release candidate.
