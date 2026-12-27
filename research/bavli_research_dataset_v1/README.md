# Bavli Research Dataset V1

One dataset built from the annotations that the project's agents already produced for all 37 tractates. It has stable global IDs, replayed corrections, separate attribution and transmission facts, complete parallel exports, and runnable research queries.

**Everything here is provisional.** Admitted tractates: 0 of 37. Records eligible for training: 0. Passing the checks shows integrity (IDs, quotes, links, replay). It does not show that an annotation reads the Gemara correctly.

## Build

```
git fetch origin
pip install -r requirements.txt
python build_release.py --manifest inputs.json --output /path/outside/git/release --source-root ".../json/Talmud/Bavli" --unpublished-inputs DIR
```

- `inputs.json` pins every producer branch by commit and tree hash. The builder reads Git blobs at those commits, so checkouts and line endings do not matter. If a commit is missing locally, it stops and names it.
- `--source-root` is the Sefaria export's `json/Talmud/Bavli` folder (Hebrew, Wikisource Talmud Bavli). Each tractate file is checked against its pinned SHA-256. Without it the build runs in a degraded mode: no source text, no quote verification, no text parallels.
- Two pinned annotation files are not in Git, because they were found in no published branch: 11,755 newer canonical records and the Pesachim C5 errata context. Pass their folder with `--unpublished-inputs DIR`. Without them, add `--reduced`: the build still completes, lists what is missing in `RELEASE.json`, and marks the affected checks `REDUCED_INPUTS` instead of passed.
- Two builds from the same pins give the same `content_sha256` in `RELEASE.json`. SQLite and Parquet are generated views of the JSONL tables.
- Releases contain source text and must stay outside Git. The builder refuses to write inside this checkout.
- `python tools/pin_inputs.py` refreshes the pins to the current branch heads. `python tools/compare_builds.py A B` compares two releases.

## What a release contains

| Path | Content |
|---|---|
| `RELEASE.json` | release ID, input pins, per-table hashes, counts, corrections, acceptance results |
| `jsonl/*.jsonl` | the authoritative tables; fields in [schema/SCHEMA.md](schema/SCHEMA.md), producer mappings in [schema/MAPPINGS.md](schema/MAPPINGS.md) |
| `bavli_v1.sqlite` | the same tables with keys, indexes, views and three full-text indexes |
| `parquet/*.parquet` | the same tables for analysis |
| `exports/qualified_training_examples.jsonl` | qualified examples only; empty in this release |

**Layers.** A: `artifacts` lists every producer file with its Git blob ID; bytes stay in Git, unmodified. B: source segments, occurrences, records, evidence, attributions, transmissions, conditions, relations, reviews, patches, restrictions, coverage. C: parallels, groups, scholar network, decision candidates, enrichment queue.

**Current and historical state.** Use the views `effective_records`, `historical_records`, `effective_attributions` and `effective_relations`. `patch_events` lists every correction with its expected and observed hashes.

## Queries

```
python query.py --db RELEASE/bavli_v1.sqlite recommend "Chullin 48a:14"
python query.py --db ... scholar רב --view positions --transmission present
python query.py --db ... scholar "רב יהודה" --view transmitted
python query.py --db ... pair אביי רבא --view disputes
python query.py --db ... argument "Chullin 48a:14"
python query.py --db ... search "מליא מוגלא" --in source
python query.py --db ... decisions --scholar רבא
python query.py --db ... coverage Chullin
```

Example outputs are in [reports/QUERY_EXAMPLES.md](reports/QUERY_EXAMPLES.md).

## Reading the data correctly

- **IDs.** `record_id` is the logical record; `revision_id` is one state of it. Producer IDs are in `aliases` and repeat across tractates, so join them with namespace, tractate and batch.
- **Units.** An occurrence is a producer's local unit, not a claim about a complete sugya. Check `boundary_left`, `boundary_right` and `occurrence_relations`.
- **Transmission.** `present`, `absent` or `unknown`. `absent` appears only when a producer said so explicitly. Most records are `unknown` because nothing was recorded, so do not read `unknown` as direct speech.
- **Roles.** `holder_or_speaker`, `quoted_authority`, `answerer` and `reporter` are never promoted to `holder`.
- **Conditions.** `unknown_empty_field` means the producer left the list empty. It does not mean unconditional.
- **Statuses.** `argument_status` is about the argument. Annotation and review state have their own columns. Raw values are kept in `*_raw`, and every mapping used is in `vocab_mappings`.
- **Overlaps.** Where a recovered wave covers the same source as a production lane, both annotations are kept. The wave unit is marked `overlapping_alternate`, and coverage counts the segment once.
- **Counts.** Report records, occurrences and unique problems separately. "Unique problems" counts leakage groups, which is a conservative merge and not a scholarly judgment.
- **Names.** A resolved person means an exact normalized name match, not a historical identification. Names shared by several sages stay flagged in `persons.homonym_note`.

**Three kinds of group, never interchangeable.** `text_reuse`: candidate families that share long rare wording. `thematic`: similar producer titles, summaries and claims. `leakage`: over-inclusive groups that must stay on one side of a split. No group has been reviewed as a scholarly parallel.

## Tests

```
python -m pytest tests/test_units.py tests/test_evaluate.py      # synthetic, no corpus needed
BAVLI_RELEASE=/path/to/release python -m pytest tests/test_release.py tests/test_queries.py
```

## Limits and next steps

See [reports/READINESS.md](reports/READINESS.md) and [reports/COVERAGE.md](reports/COVERAGE.md) for coverage, regression results, the source-based sample, readiness by application, and open work.

## Restrictions

This release admits nothing, authorizes no production and changes no ownership. The recorded Sanhedrin expansion hold is carried in `restrictions`. Commentary-derived records are flagged, and commentary text is not included beyond what producers already published in their branches.
