"""Agent D: Global Scholar Registry & Decision-Modeling Feasibility across all committed provisional branches."""
from __future__ import annotations

import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from corpus_loader import (
    BRANCH_SPECS,
    build_tractate_name_lookup,
    get_git_head,
    iter_branch_batches,
    load_assignments,
    load_batch_units,
)

# Exact safe alias table (AGENTS.md: never conflate רב with רב אסי/יהודה, רבה with רבא, or רבי יוחנן with הסנדלר)
EXACT_ALIASES: dict[str, str] = {
    "ריש לקיש": "רבי שמעון בן לקיש (ריש לקיש)",
    "רשב״ל": "רבי שמעון בן לקיש (ריש לקיש)",
    'רשב"ל': "רבי שמעון בן לקיש (ריש לקיש)",
    "רבי שמעון בן לקיש": "רבי שמעון בן לקיש (ריש לקיש)",
    "ר׳ שמעון בן לקיש": "רבי שמעון בן לקיש (ריש לקיש)",
    "ר' שמעון בן לקיש": "רבי שמעון בן לקיש (ריש לקיש)",
    "בר לקיש": "רבי שמעון בן לקיש (ריש לקיש)",
    "ר״ל": "ר״ל (לא-חד-משמעי)",
    'ר"ל': "ר״ל (לא-חד-משמעי)",
    "רבה בר בר חנה": "רבה בר בר חנה",
    "רבן גמליאל": "רבן גמליאל",
    "ר״ג": "רבן גמליאל",
    'ר"ג': "רבן גמליאל",
    "רשב״ג": "רבן שמעון בן גמליאל",
    'רשב"ג': "רבן שמעון בן גמליאל",
    "רבן שמעון בן גמליאל": "רבן שמעון בן גמליאל",
    "רבי עקיבא": "רבי עקיבא",
    "ר״ע": "רבי עקיבא",
    'ר"ע': "רבי עקיבא",
    "רבי יהושע": "רבי יהושע",
    "רבי אליעזר": "רבי אליעזר",
    "ר״א": "ר״א (לא-חד-משמעי: ר׳ אליעזר / ר׳ אלעזר)",
    'ר"א': "ר״א (לא-חד-משמעי: ר׳ אליעזר / ר׳ אלעזר)",
    "רבי יהודה הנשיא": "רבי יהודה הנשיא (רבי)",
    "רבי": "רבי יהודה הנשיא (רבי)",
    "תנא דבי רבי ישמעאל": "תנא דבי רבי ישמעאל",
}

STAM_EXACT = {
    "",
    "סתם",
    "סתמא",
    "סתם גמרא",
    "סתמא דגמרא",
    "סתם משנה",
    "סתם משנה מצוטטת",
    "גמרא",
    "תלמודא",
    "אנונימי",
    "anonymous",
    "stam",
    "narrator",
    "none",
    "null",
    "לא ידוע",
    "מתניתין",
    "מתני",
    "מתני׳",
    "מתני'",
    "משנה",
    "משנה מצוטטת",
    "תנא דמתניתין",
    "תנא דמתני",
    "תנא דמתני׳",
    "תנא קמא",
    "תנא ברא",
    "תנא דברייתא",
    "ברייתא",
    "תנא",
    "ת״ק",
    'ת"ק',
    "תנו רבנן",
    "ת״ר",
    'ת"ר',
    "תניא",
    "חד אמר",
    "איכא דאמרי",
    "אמרי לה",
    "אמרו",
    "מקשה",
    "משיב",
    "מתרץ",
    "שואל",
    "עונה",
    "עורך",
    "חכמים",
    "רבנן",
    "דברי חכמים",
    "כולי עלמא",
    "כ״ע",
    'כ"ע',
    "מקרא",
    "כתוב",
    "פסוק",
    "תורה",
    "הגמרא",
    "המשנה",
    "הברייתא",
    "התנא",
    "הסוגיה",
    "תלמוד",
}

COLLECTIVE_SCHOOLS = {"בית שמאי", "בית הלל", "ב״ש", 'ב"ש', "ב״ה", 'ב"ה'}
SCHOOL_CANON = {"ב״ש": "בית שמאי", 'ב"ש': "בית שמאי", "בית שמאי": "בית שמאי", "ב״ה": "בית הלל", 'ב"ה': "בית הלל", "בית הלל": "בית הלל"}

STAM_PREFIXES = (
    "סתם ",
    "סתמא ",
    "משנת ",
    "ברייתא ",
    "תנא ד",
    "תנא קמא",
    "מתניתין ",
    "המקשה",
    "המשיב",
    "המתרץ",
    "השואל",
    "העונה",
    "אנונימי",
    "דעת ",
    "איכא דאמרי",
    "חד אמר",
    "חדא מן",
    "הגמרא ",
    "המשנה ",
    "הברייתא ",
)

DISPUTE_REL_TYPES = {"disputes", "rejects", "refutes", "attacks", "challenges", "contradicts", "counters"}
SUPPORT_REL_TYPES = {"supports", "grounds", "answers", "resolves", "explains", "confirms", "distinguishes", "resolves_by_distinction"}


def clean_surface(raw: str) -> str:
    s = re.sub(r"\s+", " ", str(raw or "")).strip()
    # Strip balanced parenthetical glosses before outer punctuation stripping
    s = re.sub(r"\s*\([^)]*\)", "", s).strip()
    s = s.strip(".,:;()[]{}\"'״׳")
    return s.strip()


def normalize_orthography(s: str) -> str:
    s = clean_surface(s)
    # Normalize ר' / ר׳ prefix at word start to רבי
    s = re.sub(r"^(?:ר'|ר׳)\s+", "רבי ", s)
    # Normalize gershayim/geresh variants
    s = s.replace('"', "״").replace("'", "׳")
    return re.sub(r"\s+", " ", s).strip()


def classify_attribution(raw: str | None) -> dict[str, str]:
    """Classify a single speaker/holder string into stam | collective | ambiguous | named."""
    if not raw or not str(raw).strip():
        return {"category": "unattributed", "canonical": "", "raw": ""}
    raw_s = str(raw).strip()
    norm = normalize_orthography(raw_s)
    norm_ascii = norm.replace("״", '"').replace("׳", "'")

    if norm in STAM_EXACT or norm_ascii in STAM_EXACT or any(norm.startswith(p) for p in STAM_PREFIXES):
        return {"category": "anonymous_stam", "canonical": norm or "סתם", "raw": raw_s}

    if norm in SCHOOL_CANON or norm_ascii in SCHOOL_CANON:
        return {"category": "collective_school", "canonical": SCHOOL_CANON.get(norm, SCHOOL_CANON.get(norm_ascii, norm)), "raw": raw_s}

    if norm in EXACT_ALIASES:
        canon = EXACT_ALIASES[norm]
        cat = "ambiguous_abbreviation" if "לא-חד-משמעי" in canon else "named_scholar"
        return {"category": cat, "canonical": canon, "raw": raw_s}
    if norm_ascii in EXACT_ALIASES:
        canon = EXACT_ALIASES[norm_ascii]
        cat = "ambiguous_abbreviation" if "לא-חד-משמעי" in canon else "named_scholar"
        return {"category": cat, "canonical": canon, "raw": raw_s}

    # Check compound / multi-speaker strings (e.g., "אביי ורבא", "רב ושמואל", "X או Y", comma/slash separated)
    if re.search(r"[,;/]|\sאו\s|\sנגד\s|\sו(?:רבי|רב|רבא|רבה|אביי|שמואל|עולא|רמי|ריש|חכמים|רבנן)", norm):
        return {"category": "compound_or_multi", "canonical": norm, "raw": raw_s}

    # Reject long descriptive sentences (> 5 words) masquerading as speaker names
    words = norm.split()
    if len(words) > 6:
        return {"category": "descriptive_or_ambiguous", "canonical": norm, "raw": raw_s}

    # Canonicalize single named scholar while strictly preserving patronymics / Rabba vs Rava / Rav vs Rav X
    return {"category": "named_scholar", "canonical": norm, "raw": raw_s}


def extract_item_attributions(item: dict[str, Any], family: str) -> dict[str, Any]:
    raw = item["raw"]
    kind = item["kind"]
    holders: list[str] = []
    transmitters: list[str] = []
    reporting: list[str] = []
    had_explicit_stam_role = False

    if family == "jsonl_v1":
        if raw.get("holder"):
            holders.append(str(raw["holder"]))
        if raw.get("transmitter"):
            transmitters.append(str(raw["transmitter"]))
        if raw.get("reporting_speaker"):
            reporting.append(str(raw["reporting_speaker"]))
    else:
        for r in raw.get("roles", []):
            if not isinstance(r, dict):
                continue
            role = str(r.get("role", "")).lower()
            surf = r.get("resolution") if r.get("resolution") and r.get("resolution") != "anonymous" else r.get("surface")
            if r.get("resolution") == "anonymous" or role in ("stam", "anonymous", "anonymous_alternative", "narrator"):
                had_explicit_stam_role = True
            if role == "transmitter":
                if surf:
                    transmitters.append(str(surf))
            elif role in ("holder", "holder_or_speaker", "speaker", "answerer", "questioner", "quoted_authority", "holder_or_quoted_speaker", "tanna"):
                if surf:
                    holders.append(str(surf))
            elif role == "addressee":
                pass
            else:
                if surf:
                    reporting.append(str(surf))

    return {
        "kind": kind,
        "holders": holders,
        "transmitters": transmitters,
        "reporting": reporting,
        "had_explicit_stam_role": had_explicit_stam_role,
    }


def build_registry(out_dir: Path | None = None, write_outputs: bool = True) -> dict[str, Any]:
    t0 = time.perf_counter()
    assignments = load_assignments()
    lookup = build_tractate_name_lookup(list(assignments.keys()))

    scholars: dict[str, dict[str, Any]] = defaultdict(lambda: {
        "canonical_name": "",
        "own_position_direct": 0,
        "own_position_transmitted": 0,
        "transmitted_for_others": 0,
        "questions_asked": 0,
        "total_mentions": 0,
        "tractates": set(),
        "units_own_position": set(),
        "units_all": set(),
        "observed_variants": Counter(),
        "co_occurring_scholars": Counter(),
    })

    record_breakdown = Counter()
    tractate_breakdown: dict[str, Counter] = defaultdict(Counter)
    anomalies: dict[str, list[dict[str, Any]]] = {
        "raba_vs_rabba_near_same_unit": [],
        "ambiguous_abbreviations": [],
        "compound_attributions": [],
        "rav_with_patronymics_observed": set(),
    }

    total_units = 0
    multi_scholar_dispute_units = 0
    multi_scholar_units = 0
    units_with_relations = 0

    for spec in BRANCH_SPECS:
        head_sha = get_git_head(spec["root"])
        for batch in iter_branch_batches(spec, lookup):
            t = batch["tractate"]
            units = load_batch_units(batch, head_sha=head_sha)
            for u in units:
                total_units += 1
                uid = u["unit_id"]
                unit_scholars_pos: set[str] = set()
                unit_has_dispute_rel = False
                unit_has_any_rel = False

                for item in u["items"]:
                    raw = item["raw"]
                    kind = item["kind"]
                    if kind == "edge":
                        unit_has_any_rel = True
                        rtype = str(raw.get("type") or raw.get("relation") or "").lower()
                        if rtype in DISPUTE_REL_TYPES:
                            unit_has_dispute_rel = True
                        continue
                    for r in raw.get("relations", []):
                        unit_has_any_rel = True
                        if str(r.get("type", "")).lower() in DISPUTE_REL_TYPES:
                            unit_has_dispute_rel = True
                    if kind in ("boundary", "uncertainty"):
                        continue

                    att = extract_item_attributions(item, batch["family"])
                    holder_infos = [classify_attribution(h) for h in att["holders"]]
                    trans_infos = [classify_attribution(tr) for tr in att["transmitters"]]

                    named_holders = [x for x in holder_infos if x["category"] == "named_scholar"]
                    named_trans = [x for x in trans_infos if x["category"] == "named_scholar"]

                    # Record anomalies for audit
                    for x in holder_infos + trans_infos:
                        if x["category"] == "ambiguous_abbreviation" and len(anomalies["ambiguous_abbreviations"]) < 200:
                            anomalies["ambiguous_abbreviations"].append({"tractate": t, "unit": uid, "raw": x["raw"], "canonical": x["canonical"]})
                        if x["category"] == "compound_or_multi" and len(anomalies["compound_attributions"]) < 200:
                            anomalies["compound_attributions"].append({"tractate": t, "unit": uid, "raw": x["raw"]})
                        if x["category"] == "named_scholar" and x["canonical"].startswith("רב "):
                            anomalies["rav_with_patronymics_observed"].add(x["canonical"])

                    # Classify item record into modeling buckets
                    has_distinct_transmitter = any(
                        nt["canonical"] not in {nh["canonical"] for nh in named_holders}
                        for nt in named_trans
                    )

                    if named_holders and not has_distinct_transmitter:
                        bucket = "named_own_position_direct"
                    elif named_holders and has_distinct_transmitter:
                        bucket = "named_position_transmitted"
                    elif named_trans and not named_holders:
                        bucket = "transmitted_only_no_named_holder"
                    elif any(x["category"] == "collective_school" for x in holder_infos):
                        bucket = "collective_school"
                    elif att["had_explicit_stam_role"] or any(x["category"] == "anonymous_stam" for x in holder_infos):
                        bucket = "anonymous_stam"
                    elif holder_infos:
                        bucket = "ambiguous_or_compound"
                    else:
                        bucket = "unattributed"

                    record_breakdown[bucket] += 1
                    tractate_breakdown[t][bucket] += 1

                    for nh in named_holders:
                        cn = nh["canonical"]
                        sc = scholars[cn]
                        sc["canonical_name"] = cn
                        sc["total_mentions"] += 1
                        sc["tractates"].add(t)
                        sc["units_all"].add(uid)
                        sc["observed_variants"][nh["raw"]] += 1
                        if kind == "question":
                            sc["questions_asked"] += 1
                        elif kind in ("position", "claim", "utterance", "attribution"):
                            if has_distinct_transmitter:
                                sc["own_position_transmitted"] += 1
                            else:
                                sc["own_position_direct"] += 1
                            sc["units_own_position"].add(uid)
                            unit_scholars_pos.add(cn)

                    for nt in named_trans:
                        cn = nt["canonical"]
                        sc = scholars[cn]
                        sc["canonical_name"] = cn
                        sc["total_mentions"] += 1
                        sc["tractates"].add(t)
                        sc["units_all"].add(uid)
                        sc["observed_variants"][nt["raw"]] += 1
                        if cn not in {nh["canonical"] for nh in named_holders}:
                            sc["transmitted_for_others"] += 1

                if unit_has_any_rel:
                    units_with_relations += 1
                if len(unit_scholars_pos) >= 2:
                    multi_scholar_units += 1
                    if unit_has_dispute_rel:
                        multi_scholar_dispute_units += 1
                    s_list = sorted(unit_scholars_pos)
                    for i, s1 in enumerate(s_list):
                        for s2 in s_list[i + 1 :]:
                            scholars[s1]["co_occurring_scholars"][s2] += 1
                            scholars[s2]["co_occurring_scholars"][s1] += 1
                if "רבה" in unit_scholars_pos and "רבא" in unit_scholars_pos and len(anomalies["raba_vs_rabba_near_same_unit"]) < 100:
                    anomalies["raba_vs_rabba_near_same_unit"].append({"tractate": t, "unit": uid})

    # Rank scholars and compute modeling feasibility thresholds
    ranked = sorted(
        scholars.values(),
        key=lambda x: (len(x["units_own_position"]), x["own_position_direct"], x["total_mentions"]),
        reverse=True,
    )

    thresholds = {}
    for k in (16, 32, 64, 128, 256):
        eligible_k = [s for s in ranked if len(s["units_own_position"]) >= k]
        eligible_k_2t = [s for s in eligible_k if len(s["tractates"]) >= 2]
        eligible_k_direct = [s for s in ranked if s["own_position_direct"] >= k and len(s["tractates"]) >= 2]
        thresholds[f"ge_{k}_own_pos_units"] = {
            "scholars_total": len(eligible_k),
            "scholars_ge_2_tractates": len(eligible_k_2t),
            "scholars_direct_only_ge_2_tractates": len(eligible_k_direct),
        }

    top_scholars = []
    for s in ranked[:200]:
        top_scholars.append({
            "canonical_name": s["canonical_name"],
            "own_position_units": len(s["units_own_position"]),
            "own_position_direct": s["own_position_direct"],
            "own_position_transmitted": s["own_position_transmitted"],
            "transmitted_for_others": s["transmitted_for_others"],
            "questions_asked": s["questions_asked"],
            "total_mentions": s["total_mentions"],
            "tractate_count": len(s["tractates"]),
            "tractates": sorted(s["tractates"]),
            "top_co_occurring": s["co_occurring_scholars"].most_common(8),
            "observed_variants": s["observed_variants"].most_common(10),
        })

    wall_s = round(time.perf_counter() - t0, 4)

    registry_out = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "scope_note": "Derived strictly from 24 committed GitHub provisional tractates (ml_eligible=false, unverified).",
        "wall_seconds": wall_s,
        "total_canonical_scholars": len(ranked),
        "total_units_scanned": total_units,
        "record_attribution_breakdown": dict(record_breakdown),
        "anomalies_summary": {
            "raba_and_rabba_same_unit_count": len(anomalies["raba_vs_rabba_near_same_unit"]),
            "ambiguous_abbreviation_occurrences_sampled": len(anomalies["ambiguous_abbreviations"]),
            "compound_attributions_sampled": len(anomalies["compound_attributions"]),
            "distinct_rav_patronymics_kept_separate": len(anomalies["rav_with_patronymics_observed"]),
            "rav_patronymic_examples": sorted(anomalies["rav_with_patronymics_observed"])[:25],
            "raba_vs_rabba_samples": anomalies["raba_vs_rabba_near_same_unit"][:15],
            "ambiguous_abbreviations_samples": anomalies["ambiguous_abbreviations"][:15],
        },
        "top_200_scholars": top_scholars,
    }

    feasibility_out = {
        "generated_utc": registry_out["generated_utc"],
        "scope_note": "Provisional inventory only; independent admission is required before model training.",
        "total_units": total_units,
        "units_with_relations": units_with_relations,
        "multi_scholar_units_ge2_positions": multi_scholar_units,
        "multi_scholar_dispute_units": multi_scholar_dispute_units,
        "record_attribution_breakdown": dict(record_breakdown),
        "scholar_history_thresholds": thresholds,
        "per_tractate_attribution": {t: dict(c) for t, c in sorted(tractate_breakdown.items())},
        "top_25_scholars_by_own_position_units": [
            {
                "name": s["canonical_name"],
                "own_units": s["own_position_units"],
                "direct": s["own_position_direct"],
                "transmitted": s["own_position_transmitted"],
                "tractates": s["tractate_count"],
            }
            for s in top_scholars[:25]
        ],
    }

    if write_outputs and out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "GLOBAL_SCHOLAR_REGISTRY.json").write_text(json.dumps(registry_out, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "DECISION_EXTRACTION_FEASIBILITY.json").write_text(json.dumps(feasibility_out, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"registry": registry_out, "feasibility": feasibility_out}


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent
    res = build_registry(out_dir=out_dir, write_outputs=True)
    f = res["feasibility"]
    r = res["registry"]
    print(json.dumps({
        "wall_seconds": r["wall_seconds"],
        "total_canonical_scholars": r["total_canonical_scholars"],
        "total_units": f["total_units"],
        "multi_scholar_units": f["multi_scholar_units_ge2_positions"],
        "multi_scholar_dispute_units": f["multi_scholar_dispute_units"],
        "record_breakdown": f["record_attribution_breakdown"],
        "thresholds": f["scholar_history_thresholds"],
        "top_15_scholars": f["top_25_scholars_by_own_position_units"][:15],
    }, ensure_ascii=False, indent=2))
