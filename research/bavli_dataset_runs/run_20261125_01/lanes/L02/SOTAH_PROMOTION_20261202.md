# Authorized Sotah continuation

Sotah4a:13–4b:11, exactly20 new source segments and160 layer cells, is now
canonical under `/root/sanhedrin`, epoch4. Coverage is121/1635 in each required
pass. Next4b:12 is not authorized for canonical advancement.

Actual snapshot: `36781cf8ec855d72533217ef3d2acb10468c855c84a3eb48ad4781d4f36cfd96`.
Accepted proposal: `d2746eeb2c6ae55306a25bde2952c2bf6f7363291857f1892d1dc2b7b1d3b1fb`.
Package manifest: `68b09dd8868e9eccce8e8f6df9347729288b5988de0b8068fe4253065673223a`.
Export manifest: `a885516139d3cfc9627353ac67b26dacc37bd2c3f8fd6b061e06c66ec816e00b`.
Actual promotion receipt: `9bdaafccfce9e86b3ab4e7e4607a5dfa859f4547d150f407680eb5d30b18a06b`.

`sotah_20261202_promotion001/` includes all accepted proposals, authoritative
snapshot, versioned exports, authorization, actual submit/idempotency/replay
receipts, frozen drafts, observation sidecars and review233/238/245 evidence.
Full corpus originals and inventory remain external. Source metadata/license
are retained in JOB.json. Root alone updates the coordination ledger.

Comparison233 reviewed the original20-segment candidate and requested four typed
repairs. Exact nonblind source recheck245 accepted those repairs at v2 only.
Initial findings, reader corrections/errors and draft lineage remain immutable.
All160 rationale strings received version notes:34 cells changed typed record
membership,126 changed rationale only. Those notes earn no new full-pass,
source or review credit. Reader R02 name-expansion and R03 rationale-status
limitations remain recorded. This is not full-tractate admission, human
certification or ML/task eligibility.

Submit, exact idempotent resubmit, full native replay and isolated export hashes
passed. To reproduce the frozen result without modifying canonical pointers:

```powershell
python -X utf8 research/bavli_dataset_runs/run_20261125_01/lanes/L02/verify_sotah_promotion_20261202.py
```

This uses the pinned originals and live JOB metadata at their recorded external
paths, verifies all99 packaged files, and replays the exact saved accepted chain.
Historical detached validators intentionally expected the pre-promotion pointer;
use the publication verifier above after promotion. Draft PR21 remains unmerged.
