# Sotah cycle2 authorized continuation

Sotah 4b:12–5a:13 is canonical: 20 new source cores, 160 layer cells,
141/1635 segments per required pass, and 1389 retained records. Owner is
`/root/sanhedrin`, epoch 4. Next source is 5a:14; only readiness is authorized.

Snapshot: `b357bcab4904703d5b35d52803d8557e2a5873acbad9bc3ece7965a9c7e861e9`.
Proposal: `4801a93cd6e6f6e4e6e4838460d0374753d3cc97a1a0ab01f10216493ecbbc72`.
Package manifest: `e3f8ebae0d0d4513f033b84b992135fa5f06f2acc074379e8d2881237045cb99`.
Promotion receipt: `d488b26a39dda6f408955e5ad18a345f87e5ad0afd89e509db8c498be7a0a05f`.
Both export manifests: `49c8142289918f609967adc1b40bd942fc7d5fd985cffa3c7441d51e059c5564`.

The frozen package includes all 11 accepted proposals, snapshot, one of two
byte-matching exports, actual submit/idempotency/replay receipts, exact root
promotion authorization, both draft versions and production observations,
source-only reading252, comparison265 and recheck276. Original source corpora
remain external and unchanged. The review artifacts were copied byte-for-byte;
producer exposure remained restricted to the safe repair request before v2 freeze.

Comparison265 requested two repair groups at 5a:6. V2 preserves 213 draft records,
revises seven with dependency closure and adds one explicit support edge. Five
coverage cells change; all 160 remain represented. The original draft and
REWORK_TARGETED verdict remain preserved. Recheck276 passes these bounded repairs,
not a new blind reading or full-tractate acceptance. All 1168 earlier canonical
records are unchanged. Actual successor/publication independent verification is
pending; native review state remains unreviewed and ML eligibility false.

Unresolved qualifications include Yosef's title expansion, botanical precision,
contextual antecedents, Avira's alternate transmitters, unordered Huna/Hisda
holders, unpointed rereading, the parenthetical bush clause, and open continuation.
No human certification or task eligibility is inferred from mechanical validation.
See review/delegated276_recheck/VERDICT.json and export/unresolved.json for details.

Reproduce without canonical writes from this checkout:

```powershell
python -X utf8 research/bavli_dataset_runs/run_20261125_01/lanes/L02/verify_sotah_cycle2_20261202.py
```

This verifies 106 frozen files and replays all 11 accepted proposals against the
pinned named-edition originals and native schema/protocol. Historical detached
validators expect the earlier base pointer and are not post-promotion entry points.
Draft PR21 remains unmerged. The five-tractate lane assignment is incomplete.
