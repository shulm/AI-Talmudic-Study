"""Cross-tractate parallel sugya clustering engine (Sugya Equivalence Groups) for leakage-free splits."""
from __future__ import annotations

import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from build_scholar_registry import classify_attribution, extract_item_attributions
from corpus_loader import (
    BRANCH_SPECS,
    build_tractate_name_lookup,
    get_git_head,
    iter_branch_batches,
    load_assignments,
    load_batch_units,
    load_tractate_source_index,
    plain_hebrew,
)

# High-frequency Talmudic formulaic tokens kept out of rare-shingle matching via df cutoff + explicit stop-phrases
HEBREW_WORD_RE = re.compile(r"[א-ת]+")
SHINGLE_K = 5
MAX_DF = 6
MIN_SHARED_SHINGLES = 8
MIN_UNIQUE_ANCHOR_WORDS = 20


def tokenize_hebrew(text: str) -> list[str]:
    cleaned = plain_hebrew(text)
    # Strip geresh/gershayim inside words so א"ר and א״ר normalize identically, keep Hebrew letters
    cleaned = cleaned.replace('"', "").replace("״", "").replace("'", "").replace("׳", "")
    return HEBREW_WORD_RE.findall(cleaned)


def make_shingles(tokens: list[str], k: int = SHINGLE_K) -> list[str]:
    if len(tokens) < k:
        return []
    return [" ".join(tokens[i : i + k]) for i in range(len(tokens) - k + 1)]


class UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]


def build_parallel_clusters(
    out_dir: Path | None = None,
    write_outputs: bool = True,
    max_df: int = MAX_DF,
    min_shared_shingles: int = MIN_SHARED_SHINGLES,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    assignments = load_assignments()
    lookup = build_tractate_name_lookup(list(assignments.keys()))
    source_cache: dict[str, dict[str, Any]] = {}

    units_meta: list[dict[str, Any]] = []
    unit_shingles: list[set[str]] = []
    df_counts: Counter[str] = Counter()

    for spec in BRANCH_SPECS:
        head_sha = get_git_head(spec["root"])
        for batch in iter_branch_batches(spec, lookup):
            t = batch["tractate"]
            if t not in source_cache:
                source_cache[t] = load_tractate_source_index(t, expected_sha256=assignments[t]["source_sha256"])
            s_idx = source_cache[t]
            seg_map = s_idx["seg_map"]
            pos_map = {sid: idx for idx, sid in enumerate(s_idx["ordered_ids"])}

            for u in load_batch_units(batch, head_sha=head_sha):
                sids = [sid for sid in u["source_ids"] if sid in seg_map]
                if not sids:
                    continue
                sh_set: set[str] = set()
                for sid in sids:
                    toks = tokenize_hebrew(seg_map[sid]["text"])
                    sh_set.update(make_shingles(toks))

                scholars: set[str] = set()
                has_dispute = False
                for item in u["items"]:
                    raw = item["raw"]
                    if item["kind"] == "edge":
                        if str(raw.get("type") or raw.get("relation") or "").lower() in {"disputes", "rejects", "refutes", "attacks", "challenges"}:
                            has_dispute = True
                        continue
                    for r in raw.get("relations", []):
                        if str(r.get("type", "")).lower() in {"disputes", "rejects", "refutes", "attacks", "challenges"}:
                            has_dispute = True
                    if item["kind"] in ("boundary", "uncertainty"):
                        continue
                    att = extract_item_attributions(item, batch["family"])
                    for h in att["holders"]:
                        c = classify_attribution(h)
                        if c["category"] == "named_scholar":
                            scholars.add(c["canonical"])

                p_min = min(pos_map[s] for s in sids)
                p_max = max(pos_map[s] for s in sids)
                units_meta.append({
                    "idx": len(units_meta),
                    "tractate": t,
                    "unit_id": u["unit_id"],
                    "batch_id": batch["batch_id"],
                    "ref_start": seg_map[sids[0]]["ref"],
                    "ref_end": seg_map[sids[-1]]["ref"],
                    "pos_min": p_min,
                    "pos_max": p_max,
                    "scholars": sorted(scholars),
                    "is_dispute_unit": has_dispute and len(scholars) >= 2,
                })
                unit_shingles.append(sh_set)
                for sh in sh_set:
                    df_counts[sh] += 1

    # Inverted index over rare shingles (2 <= df <= max_df)
    rare_postings: dict[str, list[int]] = defaultdict(list)
    for uidx, sh_set in enumerate(unit_shingles):
        for sh in sh_set:
            df = df_counts[sh]
            if 2 <= df <= max_df:
                rare_postings[sh].append(uidx)

    pair_shared: dict[tuple[int, int], list[str]] = defaultdict(list)
    for sh, ulist in rare_postings.items():
        if len(ulist) < 2:
            continue
        for i in range(len(ulist)):
            u1 = ulist[i]
            for j in range(i + 1, len(ulist)):
                u2 = ulist[j]
                pair = (u1, u2) if u1 < u2 else (u2, u1)
                pair_shared[pair].append(sh)

    uf_cross = UnionFind(len(units_meta))
    uf_all = UnionFind(len(units_meta))
    cross_edges: list[dict[str, Any]] = []
    intra_edges_count = 0

    for (u1, u2), shared_shingles in pair_shared.items():
        if len(shared_shingles) < min_shared_shingles:
            continue
        # Ensure anchor spans enough distinct content words (avoids overlapping 1-word-shifted repeats of one short phrase)
        unique_words = set()
        for sh in shared_shingles:
            unique_words.update(sh.split())
        if len(unique_words) < MIN_UNIQUE_ANCHOR_WORDS:
            continue

        m1, m2 = units_meta[u1], units_meta[u2]
        is_cross = m1["tractate"] != m2["tractate"]
        if not is_cross:
            # Skip adjacent units in same tractate
            if abs(m1["pos_min"] - m2["pos_max"]) <= 5 or abs(m2["pos_min"] - m1["pos_max"]) <= 5:
                continue
            intra_edges_count += 1
            uf_all.union(u1, u2)
        else:
            uf_cross.union(u1, u2)
            uf_all.union(u1, u2)
            shared_scholars = sorted(set(m1["scholars"]) & set(m2["scholars"]))
            cross_edges.append({
                "u1": f"{m1['tractate']} {m1['ref_start']} ({m1['unit_id']})",
                "u2": f"{m2['tractate']} {m2['ref_start']} ({m2['unit_id']})",
                "shared_shingles": len(shared_shingles),
                "unique_anchor_words": len(unique_words),
                "shared_scholars": shared_scholars,
                "sample_anchors": sorted(shared_shingles)[:3],
            })

    # Build Sugya Equivalence Groups (using all non-adjacent parallels: cross + distant intra-tractate)
    groups: dict[int, list[int]] = defaultdict(list)
    for idx in range(len(units_meta)):
        groups[uf_all.find(idx)].append(idx)

    multi_clusters = []
    cross_tractate_clusters = []
    for root, idxs in groups.items():
        if len(idxs) <= 1:
            continue
        members = [units_meta[i] for i in idxs]
        tractates = sorted({m["tractate"] for m in members})
        all_sch = Counter()
        for m in members:
            for s in m["scholars"]:
                all_sch[s] += 1
        shared_sch = [s for s, cnt in all_sch.most_common() if cnt >= 2]
        c_obj = {
            "group_id": f"SEG_GRP_{root:04d}",
            "unit_count": len(members),
            "tractate_count": len(tractates),
            "tractates": tractates,
            "shared_scholars": shared_sch[:10],
            "dispute_units_in_cluster": sum(1 for m in members if m["is_dispute_unit"]),
            "members": [
                {
                    "tractate": m["tractate"],
                    "unit_id": m["unit_id"],
                    "ref_range": f"{m['ref_start']}–{m['ref_end']}",
                    "is_dispute_unit": m["is_dispute_unit"],
                }
                for m in members
            ],
        }
        multi_clusters.append(c_obj)
        if len(tractates) >= 2:
            cross_tractate_clusters.append(c_obj)

    multi_clusters.sort(key=lambda x: (x["tractate_count"], x["unit_count"]), reverse=True)
    cross_tractate_clusters.sort(key=lambda x: (x["tractate_count"], x["unit_count"]), reverse=True)

    # Deterministic 70/15/15 group split check on dispute units
    dispute_groups = defaultdict(list)
    for idx, m in enumerate(units_meta):
        if m["is_dispute_unit"]:
            dispute_groups[uf_all.find(idx)].append(idx)
    sorted_dgroups = sorted(dispute_groups.keys())
    n_dg = len(sorted_dgroups)
    tr_cut = int(0.70 * n_dg)
    dv_cut = int(0.85 * n_dg)
    split_counts = {
        "train_groups": tr_cut,
        "dev_groups": dv_cut - tr_cut,
        "test_groups": n_dg - dv_cut,
        "train_dispute_units": sum(len(dispute_groups[g]) for g in sorted_dgroups[:tr_cut]),
        "dev_dispute_units": sum(len(dispute_groups[g]) for g in sorted_dgroups[tr_cut:dv_cut]),
        "test_dispute_units": sum(len(dispute_groups[g]) for g in sorted_dgroups[dv_cut:]),
    }

    wall_s = round(time.perf_counter() - t0, 4)
    summary = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_seconds": wall_s,
        "parameters": {"shingle_k": SHINGLE_K, "max_df": max_df, "min_shared_shingles": min_shared_shingles, "min_unique_anchor_words": MIN_UNIQUE_ANCHOR_WORDS},
        "total_units_scanned": len(units_meta),
        "total_equivalence_groups": len(groups),
        "multi_unit_parallel_clusters": len(multi_clusters),
        "cross_tractate_parallel_clusters": len(cross_tractate_clusters),
        "units_in_multi_clusters": sum(c["unit_count"] for c in multi_clusters),
        "units_in_cross_tractate_clusters": sum(c["unit_count"] for c in cross_tractate_clusters),
        "cross_tractate_edges": len(cross_edges),
        "distant_intra_tractate_edges": intra_edges_count,
        "max_cluster_size": max((c["unit_count"] for c in multi_clusters), default=1),
        "leakage_free_dispute_split_70_15_15": split_counts,
        "top_30_cross_tractate_clusters": cross_tractate_clusters[:30],
        "top_30_cross_edges_sample": sorted(cross_edges, key=lambda x: x["shared_shingles"], reverse=True)[:30],
    }

    if write_outputs and out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "PARALLEL_SUGYA_CLUSTERS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    return summary


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent
    res = build_parallel_clusters(out_dir=out_dir, write_outputs=True)
    print(json.dumps({k: v for k, v in res.items() if k not in ("top_30_cross_tractate_clusters", "top_30_cross_edges_sample")}, ensure_ascii=False, indent=2))
