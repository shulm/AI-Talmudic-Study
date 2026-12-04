# Temurah exact partial checkpoint publication

Repairs the missing lane publication identified in senior audit F06. This copies the seven already accepted proposals, without changing source coverage, canonical ownership (L05/temurah, epoch2), or checkpoint2337a2f0e5463093b74bedb777428667824c3c0d6ed7c1f914a8ae0346b0e670.

104/1150 source segments have completed extraction per layer; next missing source is Temurah5b:3. No whole-tractate independent admission or supervised eligibility is claimed. The full chain was already preserved in integration_20261129_01; this makes the lane package directly reconstructable.

The copied session22 source reading and comparison are preserved historical evidence, not new review. The comparator reports MATERIAL_CONTINUATION_REPAIR_REQUIRED. Its findings and qualifications remain open unless a later exact-version disposition explicitly closes them. Consult the coordinator's current review ledger for authoritative dispositions. Neither publication nor mechanical replay closes scholarly findings.

From the repository root, with the pinned original source available, use a NEW output directory outside Git:

```powershell
python -X utf8 research/bavli_dataset_runs/run_20261125_01/lanes/L05/temurah_delivery_20261201/reconstruct.py --repo . --source-root F:/Sefaria-Export-master --output F:/Sefaria_QA/temurah_reconstruction_new
```

The command checks pinned runner, source manifest, source and schema hashes; validates every ordered proposal; reconstructs the exact snapshot; then runs full deterministic replay and checkpoint reload. Source inventories and the reconstructed full snapshot remain outside Git. Historical proposal owner/epoch metadata stays unchanged; reconstruction does not grant submission authority.

MANIFEST.json hashes all package files except itself. Existing untracked session directories were preserved in place. No source text corpus copy or cache is included.
