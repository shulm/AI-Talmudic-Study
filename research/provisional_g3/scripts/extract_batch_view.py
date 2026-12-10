"""Extract readable Bavli + Hebrew Steinsaltz slices outside Git for sequential G1 production."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path


def daf_from_amud(amud_index: int) -> str:
    return f"{amud_index // 2 + 1}{'a' if amud_index % 2 == 0 else 'b'}"


def seg_id(tractate: str, edition: str, amud_index: int, row_index: int) -> str:
    raw = f"{tractate}|{edition}|{amud_index}|{row_index}".encode("utf-8")
    return "seg_" + hashlib.sha256(raw).hexdigest()[:20]


def plain(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", s))).strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--packet", type=Path, required=True)
    ap.add_argument("--start", type=int, required=True, help="0-based index in core coordinates")
    ap.add_argument("--end", type=int, required=True, help="exclusive end index in core coordinates")
    ap.add_argument("--context-before", type=int, default=8)
    ap.add_argument("--context-after", type=int, default=8)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    pkt = json.loads(args.packet.read_text(encoding="utf-8"))
    scope = pkt["scope"]
    tractate = scope["tractate"]
    edition = scope["source_edition"]
    coords = scope["coordinates"]
    core_map = {c["id"]: (idx, c) for idx, c in enumerate(coords)}

    all_rows: list[dict] = []
    stein_by_amud: dict[int, list[str]] = {}
    for page in pkt["pages"]:
        a = page["amud_index"]
        daf = daf_from_amud(a)
        stein_by_amud[a] = page.get("Steinsaltz_rows", [])
        for j, txt in enumerate(page["base_rows"]):
            sid = seg_id(tractate, edition, a, j)
            core_idx, cmeta = core_map.get(sid, (None, None))
            all_rows.append(
                {
                    "id": sid,
                    "ref": f"{tractate} {daf}:{j + 1}",
                    "amud": daf,
                    "amud_index": a,
                    "row_index": j,
                    "core_idx": core_idx,
                    "cmeta": cmeta,
                    "text": txt,
                }
            )

    first_core_id = coords[args.start]["id"]
    last_core_id = coords[args.end - 1]["id"]
    pos_by_id = {r["id"]: k for k, r in enumerate(all_rows)}
    lo = max(0, pos_by_id[first_core_id] - args.context_before)
    hi = min(len(all_rows), pos_by_id[last_core_id] + 1 + args.context_after)

    lines: list[str] = [
        f"=== {tractate} SLICE core[{args.start}:{args.end}] ({coords[args.start]['ref']} .. {coords[args.end-1]['ref']}) ===",
        "",
    ]
    seen_amuds: list[int] = []
    for r in all_rows[lo:hi]:
        if r["amud_index"] not in seen_amuds:
            seen_amuds.append(r["amud_index"])
        role = f"CORE[{r['core_idx']}]" if (r["core_idx"] is not None and args.start <= r["core_idx"] < args.end) else (
            "OTHER_CORE" if r["core_idx"] is not None else "CONTEXT"
        )
        lines.append(f"[{role}] {r['ref']} ({r['id']}): {r['text']}")
        if r["cmeta"] and r["cmeta"].get("commentary_candidate"):
            cand_ref = r["cmeta"]["commentary_candidate"]
            m = re.search(r":(\d+)$", cand_ref)
            if m:
                st_idx = int(m.group(1)) - 1
                st_rows = stein_by_amud.get(r["amud_index"], [])
                if 0 <= st_idx < len(st_rows):
                    lines.append(f"  [Steinsaltz cand {cand_ref}] {plain(st_rows[st_idx])}")
        elif r["cmeta"]:
            lines.append("  [Steinsaltz: check_amud_context — see full amud Steinsaltz below]")

    lines.append("")
    lines.append("=== FULL STEINSALTZ BY AMUD IN SLICE (for check_amud_context & multi-row checks) ===")
    for a in seen_amuds:
        daf = daf_from_amud(a)
        lines.append(f"--- Steinsaltz on {tractate} {daf} ---")
        for j, st in enumerate(stein_by_amud.get(a, []), 1):
            lines.append(f"  {daf}:{j} | {plain(st)}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote slice {coords[args.start]['ref']}..{coords[args.end-1]['ref']} ({args.end - args.start} core rows) to {args.out}")


if __name__ == "__main__":
    main()
