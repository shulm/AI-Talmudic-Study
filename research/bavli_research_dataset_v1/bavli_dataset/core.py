"""Layer B: unified effective core."""
from __future__ import annotations

import gc
import gzip
import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

from . import ids
from .adapters import canonical, fv2, gemini, recovered, waves
from .archive import Archive, Supplement
from .gitio import GitStore
from .model import Builder
from .source import SourceIndex

LANES = ("c2", "c3", "g2", "x1", "x2")
C1 = {"C1-MEILAH": "Meilah", "C1-BEITZAH": "Beitzah", "C1-BAVA-KAMMA": "Bava Kamma"}


def build_core(root: Path, manifest: dict, repo: Path, source_root: Path | None, log=print, only=None, private: Path | None = None, reduced: bool = False) -> Builder:
    t0 = time.time()
    gc.disable()        # millions of long-lived small objects; collection passes only cost time

    def tick(msg):
        log(f"[{time.time() - t0:6.1f}s] {msg}")

    sup = {s["id"]: s for s in manifest["supplemental"]}
    src = SourceIndex.load(root / "supplemental_inputs" / sup["source_index"]["file"], source_root)
    b = Builder(src)
    b.manifest = manifest
    supp = {k: Supplement(root, b, v, private, reduced) for k, v in sup.items()}
    store = GitStore(repo)
    missing = [i for i in manifest["inputs"] if not store.has_commit(i["commit"])]
    if missing:
        raise SystemExit("Pinned commits are missing locally; run `git fetch origin`: " + ", ".join(f"{i['id']}={i['commit']}" for i in missing))
    ar = {i["id"]: Archive(store, b, i) for i in manifest["inputs"]}
    tick(f"source index: {len(src.segments)} segments, text {'verified' if src.has_text else 'UNAVAILABLE (degraded mode)'}")

    census = json.loads(gzip.decompress(supp["canonical_census"].data))
    want = (lambda k: True) if only is None else only.__contains__      # `only` is a development aid; releases use every input
    if want("canonical"):
        canonical.ingest(b, ar["canonical"], supp["canonical_delta"], census)
    tick(f"canonical: {len(b.t['records'])} record revisions")

    names = {ids.slug(t): t for t in src.pins}
    if want("c1"):
        fv2.ingest_lane(b, ar["c1"], "c1_compact", lambda p: C1[p.split("/chunks/")[0].rsplit("/", 1)[1]], r"/chunks/c\d+\.json$",
                        lambda p: p.split("/chunks/")[0].rsplit("/", 1)[1] + "/" + p.rsplit("/", 1)[1][:-5])
    for lane in filter(want, LANES):
        a = ar[lane]

        def batch_of(p):
            return p.split("/output/")[0].rsplit("/", 1)[1]

        def tract_of(p):
            return names[ids.slug(re.sub(r"_\d+$", "", batch_of(p)))]

        def history(batch, a=a):
            hit = [p for p in a.match(r"/history/.*IR_initial\.json$") if f"/{batch}/" in p]
            out = {}
            for p in hit:
                art = a.artifact(p, "historical_version")
                for u in a.json(p)["units"]:
                    out[u["id"]] = (u, art)
            return out

        fv2.ingest_lane(b, a, f"codex_fv2.{lane}", tract_of, r"/output/compact_ir\.json$", batch_of, history)
    tick(f"C1 + Codex FAST V2: {len(b.t['records'])}")
    for g in filter(want, ("g1", "g3", "g4", "g5")):
        ovs = []
        o = ar.get("overlay_" + g)
        if o:
            for p in o.match(r"/001\.json$"):
                d = o.json(p)
                slug = d["path"].rsplit("/", 2)[1]
                ovs.append(dict(id=o.spec["id"], doc=d, artifact_id=o.artifact(p, "correction"), tractate=names[slug]))
        gemini.ingest(b, ar[g], f"gemini_jsonl_v1.{g}", ovs)
    tick(f"Gemini JSONL V1: {len(b.t['records'])}")
    if want("waves"):
        waves.ingest(b, ar["waves"], supp)
    tick(f"waves: {len(b.t['records'])}")
    if want("recovered"):
        recovered.ingest_c4(b, ar["recovered"], "recovered.c4")
        recovered.ingest_c5(b, ar["recovered"], "recovered.c5")
        recovered.ingest_pilot(b, ar["recovered"], "recovered.fv2_pilot")
    tick(f"recovered C4/C5: {len(b.t['records'])}")
    from . import coverage, reviews
    reviews.ingest(b, ar)
    reviews.ingest_assessments(b, root)
    coverage.build(b, census)
    for a in ar.values():
        a.catalogue_rest()
    for sid, seg in src.segments.items():
        from .source import normalize, plain
        b.add("source_segments", segment_id=sid, tractate=seg.tractate, ordinal=seg.order, ref=seg.ref, amud_index=seg.amud, row_index=seg.row, edition=ids.EDITION,
              source_sha256=src.pins[seg.tractate]["source_sha256"], text_sha256=ids.sha256_bytes(seg.raw.encode()) if seg.raw is not None else None,
              text=seg.raw, text_plain=plain(seg.raw) if seg.raw is not None else None, text_normalized=b.seg_norm(sid) if seg.raw is not None else None)
    b.finalize()
    tick("core complete")
    return b
