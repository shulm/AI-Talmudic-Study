"""Deterministic validator for Ticket G1 provisional UTF-8 JSONL outputs.

Compatible with the compact Taanit schema in validate_candidate.py while adding:
- origin ('source_explicit' | 'editorial_inference' | 'commentary_attributed') + mandatory commentary_ref
- prefix/slice coverage verification against starting_scopes/G1.json or packet coordinates
- exact unique substring checks (count == 1) on every Bavli evidence quote
- anti-leakage guard checking no full Steinsaltz commentary strings are copied into Git JSONL
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

REQUIRED_OBJ_KEYS = (
    "core_ids",
    "title_he",
    "summary_he",
    "continues_from_previous",
    "continues_into_next",
    "questions",
    "claims",
    "positions",
    "relations",
    "uncertainties",
)
REQUIRED_ITEM_KEYS = (
    "id",
    "text",
    "reporting_speaker",
    "transmitter",
    "holder",
    "conditions",
    "status",
    "origin",
    "evidence",
)
ALLOWED_ORIGINS = ("source_explicit", "editorial_inference", "commentary_attributed")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def daf_from_amud(amud_index: int) -> str:
    return f"{amud_index // 2 + 1}{'a' if amud_index % 2 == 0 else 'b'}"


def seg_id(tractate: str, edition: str, amud_index: int, row_index: int) -> str:
    raw = f"{tractate}|{edition}|{amud_index}|{row_index}".encode("utf-8")
    return "seg_" + hashlib.sha256(raw).hexdigest()[:20]


def plain_he(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", s))).strip()


def load_packet_maps(packet_path: Path) -> tuple[dict, dict[str, dict], list[str], list[str]]:
    pkt = json.loads(packet_path.read_text(encoding="utf-8"))
    scope = pkt["scope"]
    tractate = scope["tractate"]
    edition = scope["source_edition"]
    src_by_id: dict[str, dict] = {}
    for page in pkt["pages"]:
        a = page["amud_index"]
        daf = daf_from_amud(a)
        for j, txt in enumerate(page["base_rows"]):
            sid = seg_id(tractate, edition, a, j)
            src_by_id[sid] = {
                "id": sid,
                "ref": f"{tractate} {daf}:{j + 1}",
                "amud_index": a,
                "row_index": j,
                "text": txt,
            }
    core_order = [c["id"] for c in scope["coordinates"]]
    core_set = set(core_order)
    # Verify core_order matches src_by_id hashes
    for c in scope["coordinates"]:
        s = src_by_id[c["id"]]
        if sha256_bytes(s["text"].encode("utf-8")) != c["text_sha256"]:
            raise ValueError(f"Packet base hash mismatch at {c['ref']}")
    # Long normalized Steinsaltz snippets (>80 chars) for anti-leakage check
    steinsaltz_snippets: list[str] = []
    for page in pkt["pages"]:
        for st in page.get("Steinsaltz_rows", []):
            p_st = plain_he(st)
            if len(p_st) >= 90:
                steinsaltz_snippets.append(p_st[:90])
    return pkt, src_by_id, core_order, steinsaltz_snippets


def check_quote(src_by_id: dict[str, dict], sid: str, quote: str, where: str, rep: dict) -> None:
    if sid not in src_by_id:
        rep["unknown_source_ids"].append({"at": where, "source_id": sid})
        return
    if not isinstance(quote, str) or not quote:
        rep["empty_quotes"].append({"at": where})
        return
    txt = src_by_id[sid]["text"]
    c = sum(1 for i in range(len(txt)) if txt.startswith(quote, i))
    if c == 1:
        rep["evidence"]["unique"] += 1
    elif c == 0:
        rep["evidence"]["absent"] += 1
        rep["evidence_absent"].append({"at": where, "source_id": sid, "quote": quote})
    else:
        rep["evidence"]["ambiguous"] += 1
        rep["evidence_ambiguous"].append({"at": where, "source_id": sid, "quote": quote, "matches": c})


def validate_jsonl(packet_path: Path, jsonl_path: Path, expect_prefix: int | None = None) -> dict:
    pkt, src_by_id, core_order, st_snippets = load_packet_maps(packet_path)
    core_set = set(core_order)
    raw = jsonl_path.read_bytes()
    rows = []
    unparseable = []
    for ln_no, ln in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not ln.strip():
            continue
        try:
            rows.append((ln_no, json.loads(ln)))
        except ValueError as exc:
            unparseable.append({"line": ln_no, "error": str(exc)})

    rep = {
        "file": str(jsonl_path),
        "file_sha256": sha256_bytes(raw),
        "lines_parsed": len(rows),
        "unparseable_lines": unparseable,
        "missing_fields": [],
        "invalid_values": [],
        "duplicate_ids": [],
        "context_in_core_ids": [],
        "noncontiguous": [],
        "dangling_endpoints": [],
        "unknown_source_ids": [],
        "empty_quotes": [],
        "evidence": {"unique": 0, "ambiguous": 0, "absent": 0},
        "evidence_absent": [],
        "evidence_ambiguous": [],
        "commentary_leakage": [],
        "counts": {
            "units": len(rows),
            "questions": 0,
            "claims": 0,
            "positions": 0,
            "relations": 0,
            "uncertainties": 0,
            "commentary_attributed_items": 0,
        },
    }

    seen_rows: set[str] = set()
    seen_core: list[str] = []
    st_set = [s for s in st_snippets if s]

    for ln_no, obj in rows:
        canon = json.dumps(obj, sort_keys=True, ensure_ascii=False)
        if canon in seen_rows:
            rep["duplicate_ids"].append({"line": ln_no, "duplicate_row": True})
        seen_rows.add(canon)

        for key in REQUIRED_OBJ_KEYS:
            if key not in obj:
                rep["missing_fields"].append({"line": ln_no, "field": key})

        for bkey in ("continues_from_previous", "continues_into_next"):
            bv = obj.get(bkey)
            if not isinstance(bv, dict) or not isinstance(bv.get("open"), bool) or not isinstance(bv.get("note"), str):
                rep["invalid_values"].append({"line": ln_no, "field": bkey})

        if not isinstance(obj.get("title_he"), str) or not obj["title_he"].strip():
            rep["missing_fields"].append({"line": ln_no, "field": "title_he"})
        if not isinstance(obj.get("summary_he"), str) or not obj["summary_he"].strip():
            rep["missing_fields"].append({"line": ln_no, "field": "summary_he"})

        cids = obj.get("core_ids", [])
        if not isinstance(cids, list) or not cids:
            rep["missing_fields"].append({"line": ln_no, "field": "core_ids"})
        else:
            seen_core.extend(cids)
            for cid in cids:
                if cid not in core_set:
                    rep["context_in_core_ids"].append({"line": ln_no, "id": cid})
            expected_slice = core_order[len(seen_core) - len(cids) : len(seen_core)]
            if cids != expected_slice:
                rep["noncontiguous"].append({"line": ln_no, "got": cids[:2], "expected": expected_slice[:2]})

        # Check leakage on summary_he
        p_sum = plain_he(obj.get("summary_he", ""))
        for snip in st_set:
            if snip in p_sum:
                rep["commentary_leakage"].append({"line": ln_no, "at": "summary_he", "snippet": snip[:40]})

        local_ids: set[str] = set()
        for cat in ("questions", "claims", "positions", "uncertainties", "relations"):
            items = obj.get(cat, [])
            if not isinstance(items, list):
                rep["invalid_values"].append({"line": ln_no, "field": cat})
                continue
            rep["counts"][cat] += len(items)
            for it in items:
                iid = it.get("id")
                if not isinstance(iid, str) or not iid:
                    rep["missing_fields"].append({"line": ln_no, "field": f"{cat}/id"})
                elif iid in local_ids:
                    rep["duplicate_ids"].append({"line": ln_no, "id": iid})
                else:
                    local_ids.add(iid)

                if cat in ("questions", "claims", "positions"):
                    for fk in REQUIRED_ITEM_KEYS:
                        if fk not in it:
                            rep["missing_fields"].append({"line": ln_no, "field": f"{cat}/{iid}/{fk}"})
                    if it.get("origin") not in ALLOWED_ORIGINS:
                        rep["invalid_values"].append({"line": ln_no, "field": f"{cat}/{iid}/origin", "val": it.get("origin")})
                    if it.get("origin") == "commentary_attributed":
                        rep["counts"]["commentary_attributed_items"] += 1
                        if not isinstance(it.get("commentary_ref"), str) or not it["commentary_ref"].strip():
                            rep["missing_fields"].append({"line": ln_no, "field": f"{cat}/{iid}/commentary_ref"})
                    if not isinstance(it.get("conditions"), list):
                        rep["invalid_values"].append({"line": ln_no, "field": f"{cat}/{iid}/conditions"})
                    if not it.get("evidence"):
                        rep["missing_fields"].append({"line": ln_no, "field": f"{cat}/{iid}/evidence"})
                    p_txt = plain_he(it.get("text", ""))
                    for snip in st_set:
                        if snip in p_txt:
                            rep["commentary_leakage"].append({"line": ln_no, "at": f"{cat}/{iid}", "snippet": snip[:40]})

                for ev in it.get("evidence", []):
                    check_quote(src_by_id, ev.get("source_id"), ev.get("quote"), f"line {ln_no} {cat}/{iid}", rep)

        for rel in obj.get("relations", []):
            rid = rel.get("id")
            if not rel.get("type"):
                rep["missing_fields"].append({"line": ln_no, "field": f"relations/{rid}/type"})
            for end in ("from", "to"):
                val = rel.get(end)
                if val is None:
                    if not rel.get("open"):
                        rep["dangling_endpoints"].append({"line": ln_no, "relation": rid, "end": end, "reason": "null without open=true"})
                elif val not in local_ids:
                    rep["dangling_endpoints"].append({"line": ln_no, "relation": rid, "end": end, "target": val})

    dup_core = sorted({i for i in seen_core if seen_core.count(i) > 1})
    target_n = expect_prefix if expect_prefix is not None else len(core_order)
    expected_core = core_order[:target_n]
    rep["coverage"] = {
        "tractate_core_total": len(core_order),
        "expected_prefix": target_n,
        "covered": len(seen_core),
        "unique_covered": len(set(seen_core)),
        "exact_prefix_match": seen_core == expected_core,
        "duplicated_core": dup_core,
        "missing_from_expected": [i for i in expected_core if i not in set(seen_core)],
        "first_ref": src_by_id[seen_core[0]]["ref"] if seen_core else None,
        "last_ref": src_by_id[seen_core[-1]]["ref"] if seen_core else None,
        "next_ref": src_by_id[core_order[len(seen_core)]]["ref"] if len(seen_core) < len(core_order) else None,
    }

    rep["passed"] = (
        not rep["unparseable_lines"]
        and not rep["missing_fields"]
        and not rep["invalid_values"]
        and not rep["duplicate_ids"]
        and not rep["context_in_core_ids"]
        and not rep["noncontiguous"]
        and not rep["dangling_endpoints"]
        and not rep["unknown_source_ids"]
        and not rep["empty_quotes"]
        and rep["evidence"]["absent"] == 0
        and rep["evidence"]["ambiguous"] == 0
        and not rep["commentary_leakage"]
        and rep["coverage"]["exact_prefix_match"]
        and not dup_core
    )
    return rep


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--packet", type=Path, required=True)
    ap.add_argument("--jsonl", type=Path, required=True)
    ap.add_argument("--expect-prefix", type=int, default=None)
    args = ap.parse_args()
    rep = validate_jsonl(args.packet, args.jsonl, args.expect_prefix)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if not rep["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
