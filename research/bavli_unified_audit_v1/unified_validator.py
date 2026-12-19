"""Agent C: Unified cross-branch validator across all 37 Bavli tractates and 3 provisional schemas."""
from __future__ import annotations

import json
import os
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from corpus_loader import (
    BRANCH_SPECS,
    DEFAULT_PATHS,
    build_tractate_name_lookup,
    get_git_head,
    iter_branch_batches,
    load_assignments,
    load_batch_units,
    load_census,
    load_tractate_source_index,
    plain_hebrew,
    scan_local_uncommitted,
    sha256_bytes,
)

ANSWER_TYPES = {"answers", "resolves", "refutes", "rejects", "answers_partially", "resolves_by_distinction"}
EXTENDED_ANSWER_PREFIXES = ("answers", "resolves", "refutes", "rejects", "proposed_answer", "objects_to", "counters")
OPEN_PREFIX = ("open", "unresolved", "teiku", "left_open", "unanswered")
ALLOWED_ORIGINS = {"source_explicit", "editorial_inference", "commentary_attributed"}
VALIDATOR_VERSION = "1.1.0"


def build_steinsaltz_shingle_index(steinsaltz_chunks: list[str], shingle_len: int = 50, stride: int = 10) -> tuple[set[str], str]:
    shingles: set[str] = set()
    for chunk in steinsaltz_chunks:
        if len(chunk) < shingle_len:
            continue
        for i in range(0, len(chunk) - shingle_len + 1, stride):
            shingles.add(chunk[i : i + shingle_len])
        shingles.add(chunk[-shingle_len:])
    joined = "\n".join(steinsaltz_chunks)
    return shingles, joined


def check_steinsaltz_leakage(text: str, shingles: set[str], joined_steinsaltz: str, shingle_len: int = 50, min_match_len: int = 60) -> str | None:
    norm = plain_hebrew(text)
    if len(norm) < min_match_len or not shingles:
        return None
    for i in range(0, len(norm) - shingle_len + 1):
        sub = norm[i : i + shingle_len]
        if sub in shingles:
            # Verify >= min_match_len contiguous match
            if i + min_match_len <= len(norm) and norm[i : i + min_match_len] in joined_steinsaltz:
                return norm[i : i + min_match_len]
            if i >= (min_match_len - shingle_len) and norm[i - (min_match_len - shingle_len) : i + shingle_len] in joined_steinsaltz:
                return norm[i - (min_match_len - shingle_len) : i + shingle_len]
    return None


def validate_batch(
    batch: dict[str, Any],
    source_idx: dict[str, Any],
    shingles: set[str],
    joined_stz: str,
    head_sha: str | None = None,
) -> dict[str, Any]:
    seg_map = source_idx["seg_map"]
    units = load_batch_units(batch, head_sha=head_sha)
    family = batch["family"]

    coords_seen: list[str] = []
    record_count = 0
    schema_errors: list[dict[str, Any]] = []
    uncertainties_description_drift = 0
    dangling_relations: list[dict[str, Any]] = []
    unlinked_questions_strict = 0
    unlinked_questions_extended = 0
    invalid_source_ids: list[dict[str, Any]] = []
    missing_commentary_refs: list[dict[str, Any]] = []
    leakage_hits: list[dict[str, Any]] = []
    ev_counts = {"unique": 0, "ambiguous": 0, "absent": 0, "unknown_source_id": 0, "empty_quote": 0}
    commentary_attributed_count = 0

    for u in units:
        uid = u["unit_id"]
        sids = u["source_ids"]
        if not sids:
            schema_errors.append({"unit": uid, "error": "empty_source_ids"})
        for sid in sids:
            coords_seen.append(sid)
            if sid not in seg_map:
                invalid_source_ids.append({"unit": uid, "source_id": sid})

        title_he = u.get("title_he", "")
        summary_he = u.get("summary_he", "")
        if not isinstance(title_he, str) or not title_he.strip():
            schema_errors.append({"unit": uid, "error": "missing_title_he"})
        if not isinstance(summary_he, str) or not summary_he.strip():
            schema_errors.append({"unit": uid, "error": "missing_summary_he"})

        for field_name, field_val in (("title_he", title_he), ("summary_he", summary_he)):
            if isinstance(field_val, str):
                leak = check_steinsaltz_leakage(field_val, shingles, joined_stz)
                if leak:
                    leakage_hits.append({"unit": uid, "field": field_name, "snippet": leak})

        # Collect local IDs and answered targets for relation/question checks
        local_ids: set[str] = set()
        answered_strict: set[str] = set()
        answered_ext: set[str] = set()
        for item in u["items"]:
            raw = item["raw"]
            iid = raw.get("id")
            if iid:
                local_ids.add(iid)
            if family == "jsonl_v1":
                if item["category"] == "relations" and raw.get("to"):
                    rt = str(raw.get("type", "")).lower()
                    if rt in ANSWER_TYPES:
                        answered_strict.add(raw["to"])
                    if rt.startswith(EXTENDED_ANSWER_PREFIXES):
                        answered_ext.add(raw["to"])
            else:
                for rel in raw.get("relations", []):
                    if rel.get("target"):
                        rt = str(rel.get("type", "")).lower()
                        if rt in ANSWER_TYPES:
                            answered_strict.add(rel["target"])
                        if rt.startswith(EXTENDED_ANSWER_PREFIXES):
                            answered_ext.add(rel["target"])
                if item["kind"] == "edge" and raw.get("to"):
                    rt = str(raw.get("relation", "")).lower()
                    if rt in ANSWER_TYPES:
                        answered_strict.add(raw["to"])
                    if rt.startswith(EXTENDED_ANSWER_PREFIXES):
                        answered_ext.add(raw["to"])

        for item in u["items"]:
            raw = item["raw"]
            kind = item["kind"]
            if family == "jsonl_v1":
                if item["category"] in ("questions", "claims", "positions", "relations", "uncertainties"):
                    record_count += 1
            else:
                record_count += 1

            iid = raw.get("id", "<missing>")
            where = f"{uid}/{iid}"

            if item["category"] != "relations":
                txt = raw.get("text", "")
                if kind == "uncertainty" and (not isinstance(txt, str) or not txt.strip()):
                    alt = raw.get("description") or raw.get("note") or ""
                    if isinstance(alt, str) and alt.strip():
                        txt = alt
                        uncertainties_description_drift += 1
                if not isinstance(txt, str) or not txt.strip():
                    schema_errors.append({"at": where, "error": "missing_text"})
                else:
                    leak = check_steinsaltz_leakage(txt, shingles, joined_stz)
                    if leak:
                        leakage_hits.append({"at": where, "field": "text", "snippet": leak})

                origin = raw.get("origin")
                if origin is not None and origin not in ALLOWED_ORIGINS:
                    schema_errors.append({"at": where, "error": f"invalid_origin:{origin}"})
                if origin == "commentary_attributed":
                    commentary_attributed_count += 1
                    if not raw.get("commentary_ref"):
                        missing_commentary_refs.append({"at": where})

                # Evidence quote grounding
                for ev in raw.get("evidence", []):
                    esid = ev.get("source_id")
                    eq = ev.get("quote")
                    if esid not in seg_map:
                        ev_counts["unknown_source_id"] += 1
                    elif not isinstance(eq, str) or not eq:
                        ev_counts["empty_quote"] += 1
                    else:
                        src_txt = seg_map[esid]["text"]
                        c = src_txt.count(eq)
                        if c == 1:
                            ev_counts["unique"] += 1
                        elif c == 0:
                            ev_counts["absent"] += 1
                        else:
                            ev_counts["ambiguous"] += 1

            # Question answer linkage
            if kind == "question":
                st = str(raw.get("status", "")).lower()
                if iid not in answered_strict and not st.startswith(OPEN_PREFIX):
                    unlinked_questions_strict += 1
                if iid not in answered_ext and not st.startswith(OPEN_PREFIX):
                    unlinked_questions_extended += 1

            # Relation endpoint integrity
            if family == "jsonl_v1" and item["category"] == "relations":
                for end in ("from", "to"):
                    val = raw.get(end)
                    if val is None:
                        if not raw.get("open"):
                            dangling_relations.append({"at": where, "end": end, "reason": "null_not_open"})
                    elif val not in local_ids:
                        dangling_relations.append({"at": where, "end": end, "target": val})
            elif family != "jsonl_v1":
                for rel in raw.get("relations", []):
                    tgt = rel.get("target")
                    if tgt not in local_ids:
                        dangling_relations.append({"at": where, "end": "target", "target": tgt})
                if kind == "edge":
                    for end in ("from", "to"):
                        if raw.get(end) not in local_ids:
                            dangling_relations.append({"at": where, "end": end, "target": raw.get(end)})

    return {
        "batch_id": batch["batch_id"],
        "ticket": batch["ticket"],
        "branch": batch["branch"],
        "family": family,
        "tractate": batch["tractate"],
        "units": len(units),
        "records": record_count,
        "coords_list": sorted(set(coords_seen)),
        "duplicate_coords_in_batch": len(coords_seen) - len(set(coords_seen)),
        "schema_errors": schema_errors,
        "uncertainties_description_drift": uncertainties_description_drift,
        "dangling_relations": dangling_relations,
        "unlinked_questions": unlinked_questions_strict,
        "unlinked_questions_extended": unlinked_questions_extended,
        "invalid_source_ids": invalid_source_ids,
        "missing_commentary_refs": missing_commentary_refs,
        "commentary_attributed_count": commentary_attributed_count,
        "leakage_hits": leakage_hits,
        "evidence_counts": ev_counts,
    }


def batch_fingerprint(batch: dict[str, Any], source_sha256: str) -> str:
    h_parts = [VALIDATOR_VERSION, source_sha256]
    for fp in sorted(batch["files"], key=lambda p: str(p)):
        if fp.exists():
            st = fp.stat()
            h_parts.append(f"{fp.name}:{st.st_size}:{st.st_mtime_ns}")
    return sha256_bytes("|".join(h_parts).encode("utf-8"))


def run_validation(out_dir: Path | None = None, cache_path: Path | None = None, write_outputs: bool = True) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    t0_cpu = time.process_time()

    assignments = load_assignments()
    census = load_census()
    lookup = build_tractate_name_lookup(list(assignments.keys()))

    # Verify assignments vs census consistency
    census_mismatches = []
    for t, row in assignments.items():
        c = census.get(t)
        if not c:
            census_mismatches.append({"tractate": t, "error": "missing_in_census"})
            continue
        if c["source_segments"] != row["source_total"]:
            census_mismatches.append({"tractate": t, "error": "source_segments_mismatch", "csv": row["source_total"], "census": c["source_segments"]})
        if c["source_sha256"] != row["source_sha256"]:
            census_mismatches.append({"tractate": t, "error": "source_sha256_mismatch"})

    cache_data: dict[str, Any] = {}
    if cache_path and cache_path.exists():
        cache_data = json.loads(cache_path.read_bytes())
    new_cache: dict[str, Any] = {}
    cache_hits = 0
    cache_misses = 0

    source_cache: dict[str, dict[str, Any]] = {}
    shingle_cache: dict[str, tuple[set[str], str]] = {}
    branch_heads: dict[str, str | None] = {}

    batch_results: list[dict[str, Any]] = []
    for spec in BRANCH_SPECS:
        head_sha = get_git_head(spec["root"])
        branch_heads[spec["branch"]] = head_sha
        for batch in iter_branch_batches(spec, lookup):
            t = batch["tractate"]
            # Use expected pinned SHA256 from assignments so warm cache hits avoid loading Sefaria/Steinsaltz
            src_sha = assignments[t]["source_sha256"]
            fp = batch_fingerprint(batch, src_sha)
            bid = batch["batch_id"]
            if cache_path and bid in cache_data and cache_data[bid].get("fingerprint") == fp:
                res = cache_data[bid]["result"]
                cache_hits += 1
            else:
                if t not in source_cache:
                    s_idx = load_tractate_source_index(t, expected_sha256=src_sha)
                    source_cache[t] = s_idx
                    shingle_cache[t] = build_steinsaltz_shingle_index(s_idx["steinsaltz_chunks"])
                shingles, joined_stz = shingle_cache[t]
                res = validate_batch(batch, source_cache[t], shingles, joined_stz, head_sha=head_sha)
                cache_misses += 1
            new_cache[bid] = {"fingerprint": fp, "result": res}
            batch_results.append(res)

    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(new_cache, ensure_ascii=False), encoding="utf-8")

    # Aggregate by tractate & cross-branch overlap
    prov_by_tractate: dict[str, set[str]] = defaultdict(set)
    owner_of_coord: dict[tuple[str, str], list[str]] = defaultdict(list)
    tractate_agg: dict[str, dict[str, Any]] = defaultdict(lambda: {
        "tickets": set(),
        "branches": set(),
        "families": set(),
        "batches": 0,
        "units": 0,
        "records": 0,
        "duplicate_coords_in_batch": 0,
        "schema_errors": [],
        "uncertainties_description_drift": 0,
        "dangling_relations": [],
        "unlinked_questions": 0,
        "unlinked_questions_extended": 0,
        "invalid_source_ids": [],
        "missing_commentary_refs": [],
        "commentary_attributed_count": 0,
        "leakage_hits": [],
        "evidence_counts": {"unique": 0, "ambiguous": 0, "absent": 0, "unknown_source_id": 0, "empty_quote": 0},
    })

    for br in batch_results:
        t = br["tractate"]
        agg = tractate_agg[t]
        agg["tickets"].add(br["ticket"])
        agg["branches"].add(br["branch"])
        agg["families"].add(br["family"])
        agg["batches"] += 1
        agg["units"] += br["units"]
        agg["records"] += br["records"]
        agg["duplicate_coords_in_batch"] += br["duplicate_coords_in_batch"]
        agg["schema_errors"].extend(br["schema_errors"])
        agg["uncertainties_description_drift"] += br["uncertainties_description_drift"]
        agg["dangling_relations"].extend(br["dangling_relations"])
        agg["unlinked_questions"] += br["unlinked_questions"]
        agg["unlinked_questions_extended"] += br["unlinked_questions_extended"]
        agg["invalid_source_ids"].extend(br["invalid_source_ids"])
        agg["missing_commentary_refs"].extend(br["missing_commentary_refs"])
        agg["commentary_attributed_count"] += br["commentary_attributed_count"]
        agg["leakage_hits"].extend(br["leakage_hits"])
        for k, v in br["evidence_counts"].items():
            agg["evidence_counts"][k] += v
        for sid in br["coords_list"]:
            prov_by_tractate[t].add(sid)
            owner_of_coord[(t, sid)].append(br["batch_id"])

    cross_branch_collisions = []
    for (t, sid), owners in owner_of_coord.items():
        if len(owners) > 1:
            cross_branch_collisions.append({"tractate": t, "source_id": sid, "owners": owners})

    canon_ids_map = {t: census[t]["canonical_ids"] for t in assignments}
    local_scan = scan_local_uncommitted(canon_ids_map, prov_by_tractate)

    # Check spot check status per branch
    spec_by_ticket = {s["ticket"]: s for s in BRANCH_SPECS}
    tractate_rows: list[dict[str, Any]] = []
    totals = {
        "tractates": 37,
        "source_total": 0,
        "canonical_per_pass": 0,
        "canonical_gap": 0,
        "git_provisional_coords": 0,
        "git_provisional_units": 0,
        "git_provisional_records": 0,
        "canonical_overlap": 0,
        "combined_git_coverage": 0,
        "remaining_after_git": 0,
        "local_only_coords": 0,
        "remaining_after_local": 0,
        "fully_covered_in_git": 0,
        "partially_covered_in_git": 0,
        "zero_provisional_in_git": 0,
    }

    for t in sorted(assignments.keys()):
        row = assignments[t]
        c_ids = canon_ids_map[t]
        p_ids = prov_by_tractate.get(t, set())
        canon_ov = len(c_ids & p_ids)
        net_prov = len(p_ids - c_ids)
        combined = row["canonical_per_pass"] + net_prov
        rem_git = row["source_total"] - combined
        loc = local_scan["local_tractates"].get(t, {})
        loc_new = loc.get("net_new_ids", 0)
        rem_loc = rem_git - loc_new
        agg = tractate_agg.get(t)

        if rem_git == 0:
            git_status = "complete_provisional" if net_prov > 0 else "canonical_complete_hold"
            totals["fully_covered_in_git"] += 1
        elif net_prov > 0:
            git_status = "partial_provisional"
            totals["partially_covered_in_git"] += 1
        else:
            git_status = "held" if "hold" in row["hold_note"].lower() or "parked" in row["hold_note"].lower() else "unstarted_in_git"
            totals["zero_provisional_in_git"] += 1

        t_branches = sorted(agg["branches"]) if agg else []
        t_prs = [spec_by_ticket[tk]["pr_number"] for tk in sorted(agg["tickets"])] if agg else []
        t_shas = {br: branch_heads.get(br) for br in t_branches}

        totals["source_total"] += row["source_total"]
        totals["canonical_per_pass"] += row["canonical_per_pass"]
        totals["canonical_gap"] += row["canonical_gap"]
        totals["git_provisional_coords"] += net_prov
        totals["git_provisional_units"] += agg["units"] if agg else 0
        totals["git_provisional_records"] += agg["records"] if agg else 0
        totals["canonical_overlap"] += canon_ov
        totals["combined_git_coverage"] += combined
        totals["remaining_after_git"] += rem_git
        totals["local_only_coords"] += loc_new
        totals["remaining_after_local"] += rem_loc

        tractate_rows.append({
            "tractate": t,
            "ticket": row["ticket"],
            "lane": row["lane"],
            "preferred_platform": row["preferred_platform"],
            "source_total": row["source_total"],
            "canonical_per_pass": row["canonical_per_pass"],
            "canonical_gap": row["canonical_gap"],
            "git_provisional_coords": net_prov,
            "git_provisional_units": agg["units"] if agg else 0,
            "git_provisional_records": agg["records"] if agg else 0,
            "git_batches": agg["batches"] if agg else 0,
            "canonical_overlap": canon_ov,
            "combined_git_coverage": combined,
            "remaining_after_git": rem_git,
            "local_only_coords": loc_new,
            "local_only_source": loc.get("source_dir"),
            "remaining_after_local": rem_loc,
            "git_status": git_status,
            "active_branches": t_branches,
            "branch_heads": t_shas,
            "pr_numbers": t_prs,
            "hold_note": row["hold_note"],
        })

    # Validation summary
    total_schema_errors = sum(len(a["schema_errors"]) for a in tractate_agg.values())
    total_unc_drift = sum(a["uncertainties_description_drift"] for a in tractate_agg.values())
    total_dangling = sum(len(a["dangling_relations"]) for a in tractate_agg.values())
    total_unlinked_q = sum(a["unlinked_questions"] for a in tractate_agg.values())
    total_unlinked_q_ext = sum(a["unlinked_questions_extended"] for a in tractate_agg.values())
    total_invalid_sids = sum(len(a["invalid_source_ids"]) for a in tractate_agg.values())
    total_missing_crefs = sum(len(a["missing_commentary_refs"]) for a in tractate_agg.values())
    total_leakage = sum(len(a["leakage_hits"]) for a in tractate_agg.values())
    total_ev = {"unique": 0, "ambiguous": 0, "absent": 0, "unknown_source_id": 0, "empty_quote": 0}
    for a in tractate_agg.values():
        for k, v in a["evidence_counts"].items():
            total_ev[k] += v

    wall_s = round(time.perf_counter() - t0_wall, 4)
    cpu_s = round(time.process_time() - t0_cpu, 4)

    ledger_out = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ledger_baseline": "ledger52 (dataset/bavli-coordination-v1 @ f6d358264ceb8cf15ee4a59162f79f52613e139d)",
        "admitted_tractates": 0,
        "independent_review_note": "All provisional records are ml_eligible=false, admitted=false until independent full-tractate admission.",
        "totals": totals,
        "branch_heads": branch_heads,
        "tractates": tractate_rows,
        "local_uncommitted_summary": local_scan,
    }

    validation_out = {
        "validator_version": VALIDATOR_VERSION,
        "generated_utc": ledger_out["generated_utc"],
        "timing": {"wall_seconds": wall_s, "cpu_seconds": cpu_s, "cache_hits": cache_hits, "cache_misses": cache_misses},
        "census_consistency_mismatches": census_mismatches,
        "batches_validated": len(batch_results),
        "tractates_with_git_provisional": len(tractate_agg),
        "cross_branch_collisions_count": len(cross_branch_collisions),
        "cross_branch_collisions_sample": cross_branch_collisions[:20],
        "canonical_overlap_total": totals["canonical_overlap"],
        "aggregate_checks": {
            "schema_errors": total_schema_errors,
            "uncertainties_description_schema_drift": total_unc_drift,
            "dangling_relations": total_dangling,
            "unlinked_non_open_questions_strict": total_unlinked_q,
            "unlinked_non_open_questions_extended": total_unlinked_q_ext,
            "invalid_source_ids": total_invalid_sids,
            "missing_commentary_refs": total_missing_crefs,
            "steinsaltz_prose_leakage_hits": total_leakage,
            "evidence_quote_grounding": total_ev,
        },
        "per_tractate_validation": {
            t: {
                "batches": a["batches"],
                "units": a["units"],
                "records": a["records"],
                "families": sorted(a["families"]),
                "duplicate_coords_in_batch": a["duplicate_coords_in_batch"],
                "schema_errors_count": len(a["schema_errors"]),
                "uncertainties_description_drift": a["uncertainties_description_drift"],
                "dangling_relations_count": len(a["dangling_relations"]),
                "unlinked_questions_count": a["unlinked_questions"],
                "unlinked_questions_extended_count": a["unlinked_questions_extended"],
                "invalid_source_ids_count": len(a["invalid_source_ids"]),
                "missing_commentary_refs_count": len(a["missing_commentary_refs"]),
                "commentary_attributed_count": a["commentary_attributed_count"],
                "leakage_hits_count": len(a["leakage_hits"]),
                "leakage_hits_sample": a["leakage_hits"][:5],
                "dangling_sample": a["dangling_relations"][:5],
                "schema_errors_sample": a["schema_errors"][:5],
                "evidence_counts": a["evidence_counts"],
            }
            for t, a in sorted(tractate_agg.items())
        },
    }

    if write_outputs and out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "UNIFIED_37_LEDGER.json").write_text(json.dumps(ledger_out, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "SCHEMA_VALIDATION_REPORT.json").write_text(json.dumps(validation_out, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"ledger": ledger_out, "validation": validation_out}


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent
    res = run_validation(out_dir=out_dir, cache_path=None, write_outputs=True)
    v = res["validation"]
    t = res["ledger"]["totals"]
    print(json.dumps({
        "totals": t,
        "batches_validated": v["batches_validated"],
        "cross_branch_collisions": v["cross_branch_collisions_count"],
        "aggregate_checks": v["aggregate_checks"],
        "timing": v["timing"],
        "unaccepted_inbox": res["ledger"]["local_uncommitted_summary"]["unaccepted_inbox"],
    }, ensure_ascii=False, indent=2))
