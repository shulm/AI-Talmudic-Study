#!/usr/bin/env python
"""Build the Bavli research dataset from pinned inputs.

    python build_release.py --manifest inputs.json --output /path/to/release
"""
import argparse
import json
import platform
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from bavli_dataset import ADAPTER_VERSION, SCHEMA_VERSION, acceptance, core, decisions, export, ids, parallels, queue, registry   # noqa: E402

DEFAULT_PRIVATE = "F:/Talmud_Workspace/releases/bavli_v1_unpublished_inputs"
DEFAULT_SOURCE = "F:/Sefaria-Export-master/json/Talmud/Bavli"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", type=Path, default=ROOT / "inputs.json")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--repo", type=Path, default=ROOT, help="any checkout holding the pinned commits")
    ap.add_argument("--source-root", type=Path, default=Path(DEFAULT_SOURCE), help="Sefaria export .../json/Talmud/Bavli; without it a degraded build has no text, offsets or parallels")
    ap.add_argument("--unpublished-inputs", type=Path, default=Path(DEFAULT_PRIVATE), help="folder with the pinned annotation files that are not in Git")
    ap.add_argument("--reduced", action="store_true", help="build without missing unpublished inputs; the affected checks are reported, not claimed")
    ap.add_argument("--formats", default="jsonl,sqlite,parquet")
    ap.add_argument("--schema-doc", type=Path, help="also write SCHEMA.md here")
    a = ap.parse_args()
    t0 = time.time()
    formats = set(a.formats.split(","))
    out = a.output.resolve()
    if ROOT.parents[1] in out.parents:
        sys.exit("Refusing to write a release inside the Git checkout: releases contain source text.")
    manifest = json.loads(a.manifest.read_text("utf-8"))
    b = core.build_core(ROOT, manifest, a.repo, a.source_root if a.source_root and a.source_root.exists() else None, private=a.unpublished_inputs, reduced=a.reduced)

    def tick(m):
        print(f"[{time.time() - t0:6.1f}s] {m}", flush=True)

    b.rev_family = {r["revision_id"]: r["family"] for r in b.t["records"]}
    b.unit_records = Counter(r["occurrence_id"] for r in b.t["records"] if r["version_status"] == "effective")
    frozen = ROOT / "splits" / "frozen_split_v1.json"
    parallels.build(b, json.loads(frozen.read_text("utf-8"))["occurrences"] if frozen.exists() else None)
    tick(f"parallels {b.parallel_stats}")
    registry.build(b)
    decisions.build(b)
    queue.build(b, ROOT)
    tick(f"registry, decision candidates {b.decision_stats['candidates']}, queue {len(b.t['enrichment_queue'])}")
    checks = acceptance.run(b, manifest)
    failed = [c for c in checks if c["status"] == "FAIL"]
    tick(f"acceptance: {sum(c['status'] == 'PASS' for c in checks)}/{len(checks)} passed")
    for c in failed:
        print("  FAIL", c)
    tables = export.prepare(b)
    out.mkdir(parents=True, exist_ok=True)
    info = export.write_jsonl(tables, out / "jsonl")
    tick("JSONL written")
    content = ids.sha256_bytes("".join(f"{n}:{i['sha256']}\n" for n, i in sorted(info.items())).encode())
    release_id = "bavli_v1_" + content[:12]
    rel = dict(release_id=release_id, content_sha256=content, adapter_version=ADAPTER_VERSION, schema_version=SCHEMA_VERSION, manifest_sha256=ids.sha256_bytes(a.manifest.read_bytes().replace(b"\r\n", b"\n")), source_text_state=b.source.text_state, reduced_without=b.reduced,
               inputs=manifest["inputs"], supplemental=manifest["supplemental"], tables=info, counts=export.counts(b), parallels=b.parallel_stats, decision_candidates=b.decision_stats, acceptance=checks,
               status=dict(annotation_state="provisional", admitted_tractates=0, ml_eligible_records=0, note="Passing checks shows integrity, not semantic correctness."))
    (out / "RELEASE.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    qual = out / "exports" / "qualified_training_examples.jsonl"
    qual.parent.mkdir(exist_ok=True)
    qual.write_text("".join(ids.canon_json(r) + "\n" for r in b.t["decision_candidates"] if r["eligible"] and not r["exclusion_reasons"]), encoding="utf-8")
    if a.schema_doc:
        a.schema_doc.write_text(export.schema_md(tables) + "\n", encoding="utf-8", newline="\n")
    if "sqlite" in formats:
        export.write_sqlite(tables, out / "bavli_v1.sqlite", dict(release_id=release_id, content_sha256=content, schema_version=SCHEMA_VERSION, adapter_version=ADAPTER_VERSION, counts=rel["counts"]))
        tick("SQLite written, foreign keys verified")
    if "parquet" in formats:
        export.write_parquet(tables, out / "parquet")
        tick("Parquet written")
    (out / "BUILD_LOG.json").write_text(json.dumps(dict(release_id=release_id, wall_seconds=round(time.time() - t0, 1), python=sys.version.split()[0], platform=platform.platform(), built_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), indent=1), encoding="utf-8")
    tick(f"release {release_id}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
