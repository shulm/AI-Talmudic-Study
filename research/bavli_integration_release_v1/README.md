# Deterministic partial corpus assembly

See [the current partial release](../bavli_dataset_runs/run_20261125_01/releases/INTEGRATION_20261127_02_REVIEW015.md) for exact versions, commands and limitations. Prior releases remain immutable. `capture.py` freezes producer state under per-job locks; `assemble.py` verifies source, schema, ownership and replay before generating deterministic derivatives. It cannot promote producer state or grant task eligibility.

For new format 1.1 releases, `assemble_sharded.py` runs the unchanged base assembler and splits JSONL streams larger than 48 MiB at complete record boundaries. `JSONL_STREAMS.json` lists ordered parts and the exact logical-stream hash. Reconstruct a split stream by concatenating the listed part bytes, without parsing or reserializing them. Smaller files retain their original paths and bytes. The output manifest pins both assembler implementations and every physical file; this packaging does not change annotations, exclusions or eligibility.

Use `assemble.py` at the historical release's pinned commit to reproduce format 1.0 releases. Use `assemble_sharded.py --input <frozen-input> --output <new-output> --source-root F:/Sefaria-Export-master` for a new format 1.1 build. Never point either command at a different existing release directory.
