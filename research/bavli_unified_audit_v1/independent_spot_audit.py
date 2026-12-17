"""Agent B/E: Deterministic 30-coordinate stratified sampler for independent source-first quality audit.

Samples 10 coordinates from each of the 3 committed GitHub producer families:
  - jsonl_v1 (G1, G3, G4, G5)
  - c1_chunks (C1)
  - codex_fv2 (C2, C3, G2, X1, X2)
Stratified per family: 5 marker-hard (איפוך, לא פליגי, חד אמר, תיובתא, תיקו, רבה/רבא, רב+patronymic) + 5 uniform spread.
Saves raw Sefaria context strictly in gitignored local_only/SPOT_30_INSPECTION_PACKET.json.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any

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

MARKER_RE = re.compile(
    r"(איפוך|אפוך|לא פליגי|חד אמר|וחד אמר|תיובתא|תיקו|רבה\b|רבא\b|רב אסי|רב יהודה|רב הונא|רב חסדא|רב נחמן|רב ששת|רב פפא|רב אשי)"
)
SEED = 20261217


def build_spot_packet(out_dir: Path) -> dict[str, Any]:
    rng = random.Random(SEED)
    assignments = load_assignments()
    lookup = build_tractate_name_lookup(list(assignments.keys()))

    source_cache: dict[str, dict[str, Any]] = {}
    pool_by_family: dict[str, dict[str, list[dict[str, Any]]]] = {
        "jsonl_v1": {"marker": [], "spread": []},
        "c1_chunks": {"marker": [], "spread": []},
        "codex_fv2": {"marker": [], "spread": []},
    }

    for spec in BRANCH_SPECS:
        head_sha = get_git_head(spec["root"])
        for batch in iter_branch_batches(spec, lookup):
            t = batch["tractate"]
            if t not in source_cache:
                source_cache[t] = load_tractate_source_index(t, expected_sha256=assignments[t]["source_sha256"])
            s_idx = source_cache[t]
            seg_map = s_idx["seg_map"]
            ordered = s_idx["ordered_ids"]
            pos_map = {sid: idx for idx, sid in enumerate(ordered)}

            units = load_batch_units(batch, head_sha=head_sha)
            for u in units:
                for sid in u["source_ids"]:
                    if sid not in seg_map:
                        continue
                    src_plain = plain_hebrew(seg_map[sid]["text"])
                    entry = {
                        "family": batch["family"],
                        "ticket": batch["ticket"],
                        "branch": batch["branch"],
                        "tractate": t,
                        "batch_id": batch["batch_id"],
                        "unit_id": u["unit_id"],
                        "source_id": sid,
                        "ref": seg_map[sid]["ref"],
                        "pos_idx": pos_map[sid],
                        "is_marker_hard": bool(MARKER_RE.search(src_plain)),
                        "unit_raw": u["raw"],
                    }
                    bucket = "marker" if entry["is_marker_hard"] else "spread"
                    pool_by_family[batch["family"]][bucket].append(entry)

    selected: list[dict[str, Any]] = []
    for fam in ("jsonl_v1", "c1_chunks", "codex_fv2"):
        markers = sorted(pool_by_family[fam]["marker"], key=lambda x: (x["tractate"], x["pos_idx"]))
        spreads = sorted(pool_by_family[fam]["spread"], key=lambda x: (x["tractate"], x["pos_idx"]))
        # Deduplicate by source_id
        pick_m = rng.sample(markers, 5)
        used_ids = {x["source_id"] for x in pick_m}
        spreads_filt = [x for x in spreads if x["source_id"] not in used_ids]
        pick_s = rng.sample(spreads_filt, 5)

        for stratum, picks in (("marker_hard", pick_m), ("uniform_spread", pick_s)):
            for item in picks:
                t = item["tractate"]
                s_idx = source_cache[t]
                ordered = s_idx["ordered_ids"]
                seg_map = s_idx["seg_map"]
                p = item["pos_idx"]
                ctx = []
                for j in range(max(0, p - 2), min(len(ordered), p + 3)):
                    csid = ordered[j]
                    ctx.append({
                        "source_id": csid,
                        "ref": seg_map[csid]["ref"],
                        "is_target": csid == item["source_id"],
                        "text_plain": plain_hebrew(seg_map[csid]["text"]),
                    })
                selected.append({
                    "sample_index": len(selected) + 1,
                    "family": fam,
                    "stratum": stratum,
                    "ticket": item["ticket"],
                    "branch": item["branch"],
                    "tractate": t,
                    "batch_id": item["batch_id"],
                    "unit_id": item["unit_id"],
                    "source_id": item["source_id"],
                    "ref": item["ref"],
                    "context_window": ctx,
                    "provisional_unit": item["unit_raw"],
                })

    local_dir = out_dir / "local_only"
    local_dir.mkdir(parents=True, exist_ok=True)
    packet_path = local_dir / "SPOT_30_INSPECTION_PACKET.json"
    packet = {
        "seed": SEED,
        "total_samples": len(selected),
        "family_counts": {fam: sum(1 for x in selected if x["family"] == fam) for fam in ("jsonl_v1", "c1_chunks", "codex_fv2")},
        "pool_sizes": {fam: {k: len(v) for k, v in buckets.items()} for fam, buckets in pool_by_family.items()},
        "samples": selected,
    }
    packet_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8")
    # Also write 3 split packets (10 each) for parallel read-only subagent auditing
    for idx, fam in enumerate(("jsonl_v1", "c1_chunks", "codex_fv2"), 1):
        sub_p = local_dir / f"SPOT_10_{fam}.json"
        sub_p.write_text(json.dumps([x for x in selected if x["family"] == fam], ensure_ascii=False, indent=2), encoding="utf-8")
    return {"packet_path": str(packet_path), "pool_sizes": packet["pool_sizes"], "family_counts": packet["family_counts"]}


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent
    info = build_spot_packet(out_dir)
    print(json.dumps(info, ensure_ascii=False, indent=2))
