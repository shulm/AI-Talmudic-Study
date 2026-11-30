#!/usr/bin/env python3
"""Read-only diagnostics for the published Bavli release-view format.

Reads derived release files only; original source access is not needed.
Reports mechanical accounting and status-query candidates, not scholarly
judgments or admission.  Exit 0 means the diagnostic completed, even when it
reports defects; malformed or unsupported inputs exit 2.  Output contains no
source quotations, propositions, titles, or raw records.  No files are written.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys


LAYERS = ("structure", "utterances", "claims", "attributions", "questions", "positions", "edges")
ACTIVE = "integrity_valid_partial_unqualified"
STATES = (ACTIVE, "excluded", "superseded")
ORIGINAL_MODES = {"hypothetical", "rejected", "challenged"}
GENERIC_STATUSES = {"asserted locally", "source assertion; not independently reviewed"}
SHA256 = re.compile(r"^[0-9a-f]{64}$")


class InputError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InputError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON object key")
        result[key] = value
    return result


def parse(raw, location):
    try:
        def reject_constant(_value):
            raise InputError("Non-finite numeric constant is not JSON")
        return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except (ValueError, UnicodeError) as exc:
        raise InputError(f"{location}: invalid JSON ({type(exc).__name__})") from exc


def text_field(obj, name, location):
    value = obj.get(name)
    require(isinstance(value, str) and bool(value), f"{location}: missing/non-string {name}")
    return value


def tuple_key(value, location):
    require(isinstance(value, str), f"{location}: corpus key must be a JSON tuple string")
    pair = parse(value, location)
    require(isinstance(pair, list) and len(pair) == 2 and
            all(isinstance(x, str) and x for x in pair),
            f"{location}: invalid corpus key tuple")
    require(value == json.dumps(pair, ensure_ascii=False, separators=(",", ":")),
            f"{location}: noncanonical corpus key encoding")
    return tuple(pair)


def audit(release_root):
    root = Path(release_root).resolve()
    require(root.is_dir(), "Release root is not a directory")
    inputs = {}

    def path(relative):
        candidate = (root / relative).resolve()
        require(candidate.is_relative_to(root), f"Unsafe input path: {relative}")
        require(candidate.is_file(), f"Missing input file: {relative}")
        return candidate

    def read_json(relative):
        raw = path(relative).read_bytes()
        inputs[relative] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
        return parse(raw, relative)

    def rows(relative):
        digest = hashlib.sha256()
        size = count = 0
        with path(relative).open("rb") as stream:
            for count, raw in enumerate(stream, 1):
                digest.update(raw)
                size += len(raw)
                require(bool(raw.strip()), f"{relative}:{count}: blank JSONL row")
                row = parse(raw, f"{relative}:{count}")
                require(isinstance(row, dict), f"{relative}:{count}: expected object")
                yield row
        inputs[relative] = {"sha256": digest.hexdigest(), "bytes": size, "rows": count}

    table_files = {p.name for p in (root / "tables").glob("*.jsonl")}
    require(table_files == {x + ".jsonl" for x in LAYERS},
            "Expected exactly the seven production table JSONLs")
    records, by_tuple, claims, positions = {}, {}, {}, []
    counts, table_states = Counter(), Counter()
    table_state_exceptions = []
    for layer in LAYERS:
        location = f"tables/{layer}.jsonl"
        for row in rows(location):
            key = text_field(row, "corpus_key", location)
            jid = text_field(row, "job_id", location)
            rid = text_field(row, "native_record_id", location)
            digest = text_field(row, "record_sha256", location)
            require(SHA256.fullmatch(digest) is not None, f"{location}: invalid record hash")
            require(tuple_key(key, location) == (jid, rid), f"{location}: corpus key/identity mismatch")
            require(key not in records and (jid, rid) not in by_tuple,
                    f"{location}: duplicate corpus identity")
            record = row.get("record")
            require(isinstance(record, dict), f"{location}: missing nested record")
            require(record.get("id") == rid and record.get("layer") == layer,
                    f"{location}: nested record identity/layer mismatch")
            content = record.get("content")
            require(isinstance(content, dict), f"{location}: missing nested record.content")
            state = text_field(row, "assembly_state", location)
            require(state in STATES, f"{location}: unsupported assembly_state")
            info = {"corpus_key": key, "job_id": jid, "native_record_id": rid,
                    "record_sha256": digest, "layer": layer, "assembly_state": state}
            records[key] = info
            by_tuple[(jid, rid)] = key
            counts[layer] += 1
            table_states[state] += 1
            if state != ACTIVE:
                table_state_exceptions.append(info)
            if layer == "claims":
                mode = text_field(content, "assertion_mode", location)
                claims[(jid, rid)] = (info, mode)
            if layer == "positions":
                claim_id = text_field(content, "claim_id", location)
                local_status = text_field(content, "local_status", location)
                positions.append((info, claim_id, local_status))

    table_keys = set(records)
    active_keys = {key for key, info in records.items() if info["assembly_state"] == ACTIVE}
    index = read_json("per_sugya/INDEX.json")
    require(isinstance(index, list), "per_sugya/INDEX.json: expected array")
    seen_files, seen_sugyot = set(), set()
    memberships = defaultdict(list)
    for entry in index:
        require(isinstance(entry, dict), "per_sugya index entry must be an object")
        filename = text_field(entry, "file", "per_sugya index")
        require(not Path(filename).is_absolute() and ".." not in Path(filename).parts,
                "Unsafe per_sugya index path")
        relative = "per_sugya/" + filename
        sugya_key = text_field(entry, "sugya_key", "per_sugya index")
        tuple_key(sugya_key, "per_sugya index")
        require(relative not in seen_files and sugya_key not in seen_sugyot,
                "Duplicate per_sugya index file or identity")
        seen_files.add(relative)
        seen_sugyot.add(sugya_key)
        data = read_json(relative)
        require(isinstance(data, dict) and data.get("sugya_key") == sugya_key,
                f"{relative}: sugya identity mismatch")
        keys = data.get("contextual_record_keys")
        require(isinstance(keys, list) and all(isinstance(key, str) for key in keys),
                f"{relative}: invalid contextual_record_keys")
        require(len(keys) == len(set(keys)), f"{relative}: duplicate membership inside one view")
        for key in keys:
            tuple_key(key, relative)
            memberships[key].append(sugya_key)
    actual_files = {p.relative_to(root).as_posix() for p in (root / "per_sugya").rglob("*.json")
                    if p.relative_to(root).as_posix() != "per_sugya/INDEX.json"}
    require(actual_files == seen_files, "Per-sugya index/file inventory mismatch")

    view_keys = set(memberships)
    missing = sorted(table_keys - view_keys)
    foreign = sorted(view_keys - table_keys)
    overlap = [{"corpus_key": key, "sugya_keys": sorted(memberships[key]),
                "membership_count": len(memberships[key])}
               for key in sorted(table_keys & view_keys) if len(memberships[key]) > 1]
    uncovered_by_job = Counter(records[key]["job_id"] for key in missing)

    original, unresolved, dangling = [], [], []
    for info, claim_id, local_status in positions:
        target = claims.get((info["job_id"], claim_id))
        if target is None:
            dangling.append({**info, "claim_id": claim_id})
            continue
        claim_info, mode = target
        if info["assembly_state"] != ACTIVE or claim_info["assembly_state"] != ACTIVE:
            continue
        if local_status not in GENERIC_STATUSES:
            continue
        item = {**info, "claim_id": claim_id,
                "claim_record_sha256": claim_info["record_sha256"], "assertion_mode": mode}
        if mode in ORIGINAL_MODES:
            original.append(item)
        elif mode == "unresolved":
            unresolved.append(item)

    auxiliary = {}
    for stem, key_field in (("entity_mentions", "record_key"),
                            ("cross_link_proposals", "record_key"),
                            ("unresolved_ledger", "corpus_key")):
        relative = stem + ".jsonl"
        states, unique_by_state, missing_parents = Counter(), defaultdict(set), Counter()
        row_count = open_tails = 0
        for row in rows(relative):
            row_count += 1
            if stem == "unresolved_ledger" and row.get("kind") == "open_tail":
                text_field(row, "job_id", relative)
                text_field(row, "value", relative)
                require(key_field not in row, f"{relative}: ambiguous open-tail/record row")
                open_tails += 1
                continue
            key = text_field(row, key_field, relative)
            tuple_key(key, relative)
            state = text_field(row, "assembly_state", relative)
            require(state in STATES, f"{relative}: unsupported assembly_state")
            states[state] += 1
            unique_by_state[state].add(key)
            if state == ACTIVE and key not in active_keys:
                missing_parents[key] += 1
        auxiliary[stem] = {
            "rows": row_count,
            "record_rows_by_state": {state: states[state] for state in STATES},
            "unique_record_keys_by_state": {state: len(unique_by_state[state]) for state in STATES},
            "open_tail_rows": open_tails,
            "non_active_record_rows": states["excluded"] + states["superseded"],
            "active_rows_missing_active_table_parent": [
                {"corpus_key": key, "rows": count} for key, count in sorted(missing_parents.items())],
        }

    def candidate_summary(items):
        ordered = sorted(items, key=lambda item: item["corpus_key"])
        return {"count": len(ordered),
                "by_job": dict(sorted(Counter(item["job_id"] for item in ordered).items())),
                "by_assertion_mode": dict(sorted(Counter(item["assertion_mode"] for item in ordered).items())),
                "records": ordered}

    return {
        "diagnostic_version": "1.0",
        "status": "DIAGNOSTIC_COMPLETE_NOT_ADMISSION",
        "source_corpus_access_required": False,
        "scholarly_correctness_evaluated": False,
        "original_query_candidates_are_not_automatic_error_judgments": True,
        "per_sugya_membership_is_contextual_and_may_overlap": True,
        "tables": {"records": len(records), "active_records": len(active_keys),
                   "by_layer": {layer: counts[layer] for layer in LAYERS},
                   "by_state": {state: table_states[state] for state in STATES},
                   "non_active_rows": sorted(table_state_exceptions, key=lambda x: x["corpus_key"])},
        "per_sugya": {"views": len(index), "union_keys": len(view_keys),
                      "table_keys_missing_from_views_count": len(missing),
                      "table_keys_missing_from_views": [records[key] for key in missing],
                      "missing_by_job": dict(sorted(uncovered_by_job.items())),
                      "view_keys_missing_from_tables_count": len(foreign),
                      "view_keys_missing_from_tables": foreign,
                      "active_table_keys_missing_from_views_count": len(active_keys - view_keys),
                      "view_keys_not_in_active_tables_count": len(view_keys - active_keys),
                      "records_with_multiple_memberships": len(overlap),
                      "membership_count_histogram": dict(sorted(Counter(str(len(memberships[key])) for key in table_keys).items())),
                      "multiple_membership_records": overlap},
        "status_query": {
            "original_modes": sorted(ORIGINAL_MODES),
            "generic_status_template_count": len(GENERIC_STATUSES),
            "original_cohort": candidate_summary(original),
            "unresolved_expansion_separate": candidate_summary(unresolved),
            "positions_with_missing_claims": sorted(dangling, key=lambda x: x["corpus_key"]),
        },
        "auxiliary_ledgers": auxiliary,
        "inspected_files": [{"path": name, **value} for name, value in sorted(inputs.items())],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.release_root)
    except (InputError, OSError) as exc:
        print(f"INPUT_ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
