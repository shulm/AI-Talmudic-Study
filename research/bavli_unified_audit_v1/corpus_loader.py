"""Shared read-only loader for the 37-tractate Bavli corpus, census, and all provisional schemas."""
from __future__ import annotations

import csv
import hashlib
import html
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any, Iterator

EDITION = "Wikisource Talmud Bavli"
STEINSALTZ_FILE = "William Davidson Edition - Hebrew.json"

DEFAULT_PATHS = {
    "repo_main": Path(r"C:/Users/David/Documents/ChatGPT/AI Talmudic Study"),
    "sefaria_root": Path(r"F:/Sefaria-Export-master"),
    "census_json": Path(r"F:/Sefaria_QA/resume_20261206/ledger52_preparation/ALL37_ACTUAL_CENSUS.json"),
    "assignments_csv": Path(r"F:/Talmud_Workspace/Bavli_Whole_Masechtot_Dispatch/Assignments_37.csv"),
    "bavli_c_work": Path(r"F:/Talmud_Workspace/bavli_c_work"),
    "c4_luna": Path(r"F:/Sefaria_QA/C4_luna/producer_fresh"),
    "c5_luna": Path(r"F:/Sefaria_QA/C5_luna/producer_fresh"),
    "fast_v2_pilot": Path(r"F:/Sefaria_QA/fast_v2_pilot_20261206"),
}

BRANCH_SPECS = [
    {
        "ticket": "C1",
        "branch": "provisional/masechtot-c1",
        "family": "c1_chunks",
        "pr_number": 36,
        "root": Path(r"F:/Talmud_Workspace/repos/wt/c1"),
        "rel_subpath": Path("research/bavli_compact_provisional"),
    },
    {
        "ticket": "C2",
        "branch": "codex/bavli-provisional-c2",
        "family": "codex_fv2",
        "pr_number": 38,
        "root": Path(r"F:/Sefaria_QA/worktrees/bavli-provisional-c2"),
        "rel_subpath": Path("research/bavli_provisional/C2"),
    },
    {
        "ticket": "C3",
        "branch": "codex/bavli-provisional-c3",
        "family": "codex_fv2",
        "pr_number": 40,
        "root": Path(r"F:/Sefaria_QA/worktrees/bavli-provisional-c3"),
        "rel_subpath": Path("research/bavli_provisional/C3"),
    },
    {
        "ticket": "G1",
        "branch": "provisional/masechtot-g1",
        "family": "jsonl_v1",
        "pr_number": 41,
        "root": Path(r"F:/Sefaria_QA/worktrees/provisional-masechtot-g1"),
        "rel_subpath": Path("research/provisional_g1"),
    },
    {
        "ticket": "G2",
        "branch": "codex/bavli-provisional-g2",
        "family": "codex_fv2",
        "pr_number": 39,
        "root": Path(r"C:/Users/David/.codex/worktrees/bavli-provisional-g2/AI Talmudic Study"),
        "rel_subpath": Path("research/bavli_provisional/G2"),
    },
    {
        "ticket": "G3",
        "branch": "provisional/masechtot-g3",
        "family": "jsonl_v1",
        "pr_number": 42,
        "root": Path(r"F:/Sefaria_QA/worktrees/provisional-masechtot-g3"),
        "rel_subpath": Path("research/provisional_g3"),
    },
    {
        "ticket": "G4",
        "branch": "provisional/masechtot-g4",
        "family": "jsonl_v1",
        "pr_number": 43,
        "root": Path(r"F:/Sefaria_QA/worktrees/provisional-masechtot-g4"),
        "rel_subpath": Path("research/provisional_g4"),
    },
    {
        "ticket": "G5",
        "branch": "provisional/masechtot-g5",
        "family": "jsonl_v1",
        "pr_number": 44,
        "root": Path(r"F:/Sefaria_QA/worktrees/provisional-masechtot-g5"),
        "rel_subpath": Path("research/provisional_g5"),
    },
    {
        "ticket": "X1",
        "branch": "codex/bavli-provisional-x1",
        "family": "codex_fv2",
        "pr_number": 35,
        "root": Path(r"C:/Users/David/.codex/worktrees/bavli-provisional-x1/AI Talmudic Study"),
        "rel_subpath": Path("research/bavli_provisional/X1"),
    },
    {
        "ticket": "X2",
        "branch": "codex/bavli-provisional-x2",
        "family": "codex_fv2",
        "pr_number": 37,
        "root": Path(r"F:/Sefaria_QA/worktrees/bavli-provisional-x2"),
        "rel_subpath": Path("research/bavli_provisional/X2"),
    },
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def daf_from_amud(amud_index: int) -> str:
    return f"{amud_index // 2 + 1}{'a' if amud_index % 2 == 0 else 'b'}"


def compute_seg_id(tractate: str, amud_index: int, row_index: int, edition: str = EDITION) -> str:
    raw = f"{tractate}|{edition}|{amud_index}|{row_index}".encode("utf-8")
    return "seg_" + hashlib.sha256(raw).hexdigest()[:20]


def plain_hebrew(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", text))).strip()


def normalize_tractate_key(name: str) -> str:
    return re.sub(r"[\s\-_]+", "", name.lower().removeprefix("c1-"))


def load_assignments(csv_path: Path = DEFAULT_PATHS["assignments_csv"]) -> dict[str, dict[str, Any]]:
    roster: dict[str, dict[str, Any]] = {}
    with csv_path.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            roster[row["tractate"]] = {
                "ticket": row["ticket"],
                "preferred_platform": row["preferred_platform"],
                "lane": row["source_package_lane"],
                "order_in_ticket": int(row["order_in_ticket"]) if row["order_in_ticket"] else None,
                "source_total": int(row["source_total"]),
                "canonical_per_pass": int(row["canonical_per_pass"]),
                "canonical_gap": int(row["canonical_gap"]),
                "hold_note": row["known_provisional_or_hold"],
                "source_sha256": row["source_sha256"],
                "canonical_snapshot_at_52": row["canonical_snapshot_at_52"],
            }
    return roster


def load_census(census_path: Path = DEFAULT_PATHS["census_json"]) -> dict[str, dict[str, Any]]:
    items = json.loads(census_path.read_bytes())
    out: dict[str, dict[str, Any]] = {}
    for item in items:
        csets = item.get("coordinate_sets", {})
        canon_ids = set(next(iter(csets.values()))) if isinstance(csets, dict) and csets else set()
        out[item["tractate"]] = {
            "tractate": item["tractate"],
            "owner": item.get("owner"),
            "source_segments": int(item["source_segments"]),
            "source_sha256": item["source_sha256"],
            "canonical_ids": canon_ids,
            "completed_by_layer": item.get("completed_by_layer", {}),
            "snapshot_sha256": item.get("checkpoint", {}).get("snapshot_sha256"),
        }
    return out


def build_tractate_name_lookup(tractates: list[str]) -> dict[str, str]:
    return {normalize_tractate_key(t): t for t in tractates}


def resolve_tractate(raw: str, lookup: dict[str, str]) -> str:
    k = normalize_tractate_key(raw)
    if k in lookup:
        return lookup[k]
    raise KeyError(f"Unknown tractate name: {raw!r}")


def find_sefaria_files(tractate: str, sefaria_root: Path = DEFAULT_PATHS["sefaria_root"]) -> tuple[Path, Path]:
    b_hits = list(sefaria_root.glob(f"json/Talmud/Bavli/Seder */{tractate}/Hebrew/{EDITION}.json"))
    s_hits = list(
        sefaria_root.glob(
            f"json/Talmud/Bavli/Modern Commentary on Talmud/Steinsaltz/Seder */Steinsaltz on {tractate}/Hebrew/{STEINSALTZ_FILE}"
        )
    )
    if len(b_hits) != 1:
        raise FileNotFoundError(f"Expected 1 Wikisource file for {tractate}, found {len(b_hits)}")
    if len(s_hits) != 1:
        raise FileNotFoundError(f"Expected 1 Steinsaltz file for {tractate}, found {len(s_hits)}")
    return b_hits[0], s_hits[0]


def load_tractate_source_index(
    tractate: str,
    sefaria_root: Path = DEFAULT_PATHS["sefaria_root"],
    expected_sha256: str | None = None,
) -> dict[str, Any]:
    b_path, s_path = find_sefaria_files(tractate, sefaria_root)
    b_raw = b_path.read_bytes()
    b_sha = sha256_bytes(b_raw)
    if expected_sha256 and b_sha != expected_sha256:
        raise ValueError(f"Source SHA256 mismatch for {tractate}: {b_sha} != {expected_sha256}")
    b_json = json.loads(b_raw)
    seg_map: dict[str, dict[str, Any]] = {}
    ordered_ids: list[str] = []
    for a_idx, page in enumerate(b_json.get("text", [])):
        if not isinstance(page, list):
            continue
        daf = daf_from_amud(a_idx)
        for r_idx, seg_text in enumerate(page):
            sid = compute_seg_id(tractate, a_idx, r_idx)
            seg_map[sid] = {
                "id": sid,
                "ref": f"{tractate} {daf}:{r_idx + 1}",
                "amud_index": a_idx,
                "row_index": r_idx,
                "text": seg_text,
            }
            ordered_ids.append(sid)

    s_json = json.loads(s_path.read_bytes())
    steinsaltz_chunks: list[str] = []
    for page in s_json.get("text", []):
        if not isinstance(page, list):
            continue
        for seg in page:
            items = seg if isinstance(seg, list) else [seg]
            for sub in items:
                if isinstance(sub, str):
                    # Remove bolded Bavli/Mishnah lemma quotes (CC-BY-SA) so only Steinsaltz prose is checked for leakage
                    prose_only = re.sub(r"<(?:b|strong)>.*?</(?:b|strong)>", " ", sub)
                    p = plain_hebrew(prose_only)
                    if len(p) >= 60:
                        steinsaltz_chunks.append(p)
    return {
        "tractate": tractate,
        "source_sha256": b_sha,
        "seg_map": seg_map,
        "ordered_ids": ordered_ids,
        "steinsaltz_chunks": steinsaltz_chunks,
    }


def get_git_head(repo_dir: Path) -> str | None:
    if not repo_dir.exists():
        return None
    res = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else None


def safe_read_json(path: Path, repo_root: Path | None = None, head_sha: str | None = None) -> Any:
    try:
        return json.loads(path.read_bytes())
    except Exception:
        if repo_root and head_sha:
            rel = path.relative_to(repo_root).as_posix()
            raw = subprocess.check_output(["git", "-C", str(repo_root), "show", f"{head_sha}:{rel}"])
            return json.loads(raw)
        raise


def iter_branch_batches(spec: dict[str, Any], tractate_lookup: dict[str, str]) -> Iterator[dict[str, Any]]:
    """Yield batch descriptors across all 3 GitHub provisional schemas."""
    root: Path = spec["root"]
    base: Path = root / spec["rel_subpath"]
    family: str = spec["family"]
    ticket: str = spec["ticket"]
    if not base.exists():
        return

    if family == "jsonl_v1":
        for entry in sorted(base.iterdir()):
            if not entry.is_dir() or entry.name == "scripts":
                continue
            jp = entry / f"{entry.name}_provisional.jsonl"
            if not jp.exists():
                continue
            tractate = resolve_tractate(entry.name, tractate_lookup)
            yield {
                "ticket": ticket,
                "branch": spec["branch"],
                "family": family,
                "tractate": tractate,
                "batch_id": f"{ticket}/{entry.name}",
                "files": [jp],
                "primary_file": jp,
                "spot_report": entry / "SPOT_CHECK_REPORT.json",
                "manifest": entry / "MANIFEST.json",
                "root": root,
            }
    elif family == "c1_chunks":
        for entry in sorted(base.iterdir()):
            if not entry.is_dir() or not entry.name.startswith("C1-"):
                continue
            tractate = resolve_tractate(entry.name, tractate_lookup)
            chunks_dir = entry / "chunks"
            if not chunks_dir.is_dir():
                continue
            for cf in sorted(chunks_dir.glob("*.json")):
                yield {
                    "ticket": ticket,
                    "branch": spec["branch"],
                    "family": family,
                    "tractate": tractate,
                    "batch_id": f"{ticket}/{entry.name}/{cf.stem}",
                    "files": [cf],
                    "primary_file": cf,
                    "spot_report": entry / "SPOT_CHECK.json",
                    "manifest": entry / "COVERAGE.json",
                    "root": root,
                }
    elif family == "codex_fv2":
        for r_str, _dirs, files in os.walk(base):
            r = Path(r_str)
            rel_parts = r.relative_to(base).parts
            if any(p.lower() in ("superseded", "005_prepublication", "prepublication") for p in rel_parts):
                continue
            if "compact_ir.json" in files:
                top = rel_parts[0]
                # C3 uses Temurah_001 directly; C2/G2/X1/X2 use Tractate/Tractate_001
                parts = top.split("_")
                raw_t = "_".join(parts[:-1]) if parts[-1].isdigit() else top
                tractate = resolve_tractate(raw_t, tractate_lookup)
                ir_p = r / "compact_ir.json"
                atoms_p = r / "atoms.json"
                man_p = r / "manifest.json"
                file_list = [p for p in (ir_p, atoms_p, man_p) if p.exists()]
                yield {
                    "ticket": ticket,
                    "branch": spec["branch"],
                    "family": family,
                    "tractate": tractate,
                    "batch_id": f"{ticket}/{'/'.join(rel_parts)}",
                    "files": file_list,
                    "primary_file": ir_p,
                    "atoms_file": atoms_p if atoms_p.exists() else None,
                    "manifest_file": man_p if man_p.exists() else None,
                    "root": root,
                }


def load_batch_units(batch: dict[str, Any], head_sha: str | None = None) -> list[dict[str, Any]]:
    """Return normalized list of units from a batch regardless of producer schema."""
    family = batch["family"]
    root = batch["root"]
    pf: Path = batch["primary_file"]

    if family == "jsonl_v1":
        raw_text = pf.read_bytes().decode("utf-8")
        units = []
        for idx, line in enumerate(raw_text.splitlines(), 1):
            s = line.strip()
            if not s or s.startswith("```"):
                continue
            obj = json.loads(s)
            items = []
            for cat, kind in (
                ("questions", "question"),
                ("claims", "claim"),
                ("positions", "position"),
                ("uncertainties", "uncertainty"),
            ):
                for it in obj.get(cat, []):
                    items.append({"category": cat, "kind": kind, "raw": it})
            for it in obj.get("relations", []):
                items.append({"category": "relations", "kind": "edge", "raw": it})
            units.append({
                "unit_id": f"{batch['batch_id']}#L{idx}",
                "source_ids": obj.get("core_ids", []),
                "title_he": obj.get("title_he", ""),
                "summary_he": obj.get("summary_he", ""),
                "items": items,
                "raw": obj,
                "schema_family": "jsonl_v1",
            })
        return units

    ir = safe_read_json(pf, root, head_sha)
    units = []
    for u in ir.get("units", []):
        items = [{"category": "atoms", "kind": a.get("kind", "unknown"), "raw": a} for a in u.get("atoms", [])]
        units.append({
            "unit_id": u.get("id", ""),
            "source_ids": u.get("source_ids", []),
            "title_he": u.get("title_he", ""),
            "summary_he": u.get("summary_he", ""),
            "items": items,
            "raw": u,
            "schema_family": family,
        })
    return units


def scan_local_uncommitted(
    canon_ids_by_tractate: dict[str, set[str]],
    committed_ids_by_tractate: dict[str, set[str]],
) -> dict[str, Any]:
    """Read-only scan of local-only uncommitted C4_luna, C5_luna, FAST V2 Taanit, and inbox queues."""
    local_counts: dict[str, dict[str, Any]] = {}

    def _extract_seg_ids(obj: Any, out: set[str]) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("source_id", "coord_id", "coordinate_id", "segment_id") and isinstance(v, str) and v.startswith("seg_"):
                    out.add(v)
                elif k in ("source_ids", "core_ids", "coord_ids", "coordinate_ids", "segment_ids", "covered_source_ids") and isinstance(v, list):
                    for x in v:
                        if isinstance(x, str) and x.startswith("seg_"):
                            out.add(x)
                else:
                    _extract_seg_ids(v, out)
        elif isinstance(obj, list):
            for x in obj:
                _extract_seg_ids(x, out)

    def _scan_dir(label: str, path: Path, tractate: str) -> None:
        if not path.is_dir():
            return
        ids: set[str] = set()
        files_n = 0
        units_n = 0
        recs_n = 0
        for fn in sorted(os.listdir(path)):
            if fn.endswith(".json") and fn[:-5].isdigit():
                files_n += 1
                d = json.loads((path / fn).read_bytes())
                if isinstance(d, list):
                    units_n += len(d)
                    for u in d:
                        if isinstance(u, dict):
                            recs_n += len(u.get("atoms", [])) + len(u.get("records", [])) + len(u.get("clauses", []))
                _extract_seg_ids(d, ids)
        canon = canon_ids_by_tractate.get(tractate, set())
        git_p = committed_ids_by_tractate.get(tractate, set())
        net = ids - canon - git_p
        local_counts[tractate] = {
            "source_dir": label,
            "batch_files": files_n,
            "units": units_n,
            "records": recs_n,
            "raw_ids": len(ids),
            "net_new_ids": len(net),
            "canonical_overlap": len(ids & canon),
            "git_provisional_overlap": len(ids & git_p),
        }

    c4 = DEFAULT_PATHS["c4_luna"]
    for sub, t_name in [("taanit", "Taanit"), ("nedarim", "Nedarim"), ("bava_batra", "Bava Batra"), ("avodah_zarah", "Avodah Zarah")]:
        _scan_dir(f"C4_luna/{sub}", c4 / sub, t_name)
    _scan_dir("C5_luna/Sotah", DEFAULT_PATHS["c5_luna"] / "Sotah", "Sotah")

    # Add FAST V2 Taanit pilot IR_001..003 (60 coords)
    fv2 = DEFAULT_PATHS["fast_v2_pilot"]
    fv2_ids: set[str] = set()
    fv2_units = 0
    fv2_recs = 0
    for fn in ("IR_001.json", "IR_002.json", "IR_003.json"):
        fp = fv2 / fn
        if fp.exists():
            ir = json.loads(fp.read_bytes())
            for u in ir.get("units", []):
                fv2_units += 1
                fv2_ids.update(u.get("source_ids", []))
                fv2_recs += len(u.get("atoms", []))
    if fv2_ids:
        t_entry = local_counts.setdefault(
            "Taanit",
            {"source_dir": "C4_luna/taanit", "batch_files": 0, "units": 0, "records": 0, "raw_ids": 0, "net_new_ids": 0, "canonical_overlap": 0, "git_provisional_overlap": 0},
        )
        t_entry["source_dir"] += "+fast_v2_pilot_20261206"
        t_entry["fv2_pilot_ids"] = len(fv2_ids)
        t_entry["units"] += fv2_units
        t_entry["records"] += fv2_recs
        t_entry["net_new_ids"] += len(fv2_ids - canon_ids_by_tractate.get("Taanit", set()) - committed_ids_by_tractate.get("Taanit", set()))

    # Unaccepted inbox files in bavli_c_work
    inbox_pending: dict[str, list[str]] = {}
    q_map = [
        ("C1-BAVA-KAMMA", Path(r"F:/Talmud_Workspace/repos/wt/c1/research/bavli_compact_provisional/C1-BAVA-KAMMA/chunks"), "chunks"),
        ("HC2B", Path(r"F:/Sefaria_QA/worktrees/bavli-provisional-c2/research/bavli_provisional/C2/Berakhot"), "dirs"),
        ("HG2P", Path(r"C:/Users/David/.codex/worktrees/bavli-provisional-g2/AI Talmudic Study/research/bavli_provisional/G2/Pesachim"), "dirs"),
        ("HX1S", Path(r"C:/Users/David/.codex/worktrees/bavli-provisional-x1/AI Talmudic Study/research/bavli_provisional/X1/Shabbat"), "dirs"),
        ("HX2", Path(r"F:/Sefaria_QA/worktrees/bavli-provisional-x2/research/bavli_provisional/X2/Menachot"), "dirs"),
    ]
    for qname, target, mode in q_map:
        inb = DEFAULT_PATHS["bavli_c_work"] / qname / "inbox"
        if not inb.is_dir():
            continue
        inb_names = {p.stem for p in inb.glob("*.json")}
        if mode == "chunks":
            comm = {p.stem for p in target.glob("*.json")} if target.is_dir() else set()
        else:
            comm = {p.name for p in target.iterdir() if p.is_dir() and "_" in p.name} if target.is_dir() else set()
        diff = sorted(inb_names - comm)
        if diff:
            inbox_pending[qname] = diff

    return {"local_tractates": local_counts, "unaccepted_inbox": inbox_pending}
