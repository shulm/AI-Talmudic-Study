"""Prepare gitignored local inspection packets for 100% independent audit of C1-MEILAH (all 10 units / 99 coords)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from corpus_loader import load_assignments, load_tractate_source_index, plain_hebrew  # noqa: E402


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "local_only"
    out_dir.mkdir(parents=True, exist_ok=True)
    assignments = load_assignments()
    s_idx = load_tractate_source_index("Meilah", expected_sha256=assignments["Meilah"]["source_sha256"])
    seg_map = s_idx["seg_map"]
    ordered = s_idx["ordered_ids"]
    pos_map = {sid: idx for idx, sid in enumerate(ordered)}

    chunks_dir = Path(r"F:/Talmud_Workspace/repos/wt/c1/research/bavli_compact_provisional/C1-MEILAH/chunks")
    summary = []
    for cf in sorted(chunks_dir.glob("*.json")):
        ch = json.loads(cf.read_bytes())
        units_out = []
        for u in ch["units"]:
            sids = u["source_ids"]
            p_min = min(pos_map[s] for s in sids)
            p_max = max(pos_map[s] for s in sids)
            ctx = []
            for j in range(max(0, p_min - 2), min(len(ordered), p_max + 3)):
                csid = ordered[j]
                ctx.append({
                    "source_id": csid,
                    "ref": seg_map[csid]["ref"],
                    "in_unit_core": csid in sids,
                    "text_plain": plain_hebrew(seg_map[csid]["text"]),
                })
            units_out.append({
                "chunk": cf.stem,
                "unit_id": u["id"],
                "ref_range": f"{seg_map[sids[0]]['ref']} - {seg_map[sids[-1]]['ref']}",
                "coord_count": len(sids),
                "atom_count": len(u["atoms"]),
                "source_window": ctx,
                "provisional_unit": u,
            })
        out_p = out_dir / f"MEILAH_{cf.stem}.json"
        out_p.write_text(json.dumps(units_out, ensure_ascii=False, indent=2), encoding="utf-8")
        summary.append({"chunk": cf.stem, "units": len(units_out), "coords": sum(x["coord_count"] for x in units_out), "atoms": sum(x["atom_count"] for x in units_out), "path": str(out_p)})
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
