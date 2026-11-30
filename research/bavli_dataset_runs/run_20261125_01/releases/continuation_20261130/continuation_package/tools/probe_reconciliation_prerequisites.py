#!/usr/bin/env python3
"""Probe a trusted production runner with one synthetic in-memory proposal.

Imports the explicitly selected runner and its sibling schema.json. No source
corpus is needed. Calls only empty() and validate_apply(); never calls submit(),
export(), or any checkpoint operation. Bytecode writes are disabled. Acceptance
shows a missing prerequisite check, not a violation in the actual corpus.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True


def probe(runner_path):
    runner_path = Path(runner_path).resolve(strict=True)
    schema_path = runner_path.with_name("schema.json")
    schema_bytes = schema_path.read_bytes()
    result = {
        "diagnostic_version": "1.0",
        "runner_sha256": hashlib.sha256(runner_path.read_bytes()).hexdigest(),
        "schema_sha256": hashlib.sha256(schema_bytes).hexdigest(),
        "source_corpus_access_required": False,
        "scope": "SYNTHETIC_IN_MEMORY_VALIDATOR_PROBE",
        "actual_corpus_violation_established": False,
        "prerequisite_coverage_cells": 0,
    }
    spec = importlib.util.spec_from_file_location("audited_production_runner", runner_path)
    if spec is None or spec.loader is None:
        raise ValueError("Cannot load the selected runner")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    job = {
        "tractate": "Synthetic",
        "source_sha256": "0" * 64,
        "schema_sha256": result["schema_sha256"],
        "protocol_sha256": "1" * 64,
    }
    proposal = {
        "schema_version": "2.0.0-production",
        **job,
        "owner": "synthetic-test",
        "epoch": 1,
        "execution": {"route": "interactive_agent", "agent_id": "synthetic-test", "model_id": None},
        "records": [],
        "coverage": [{
            "segment_id": "synthetic_segment_1", "layer": "reconciliation",
            "extraction_state": "completed", "extraction_result": "none_found_after_pass",
            "record_ids": [], "rationale": "Synthetic reconciliation before prerequisite passes",
        }],
        "open_tails": [],
    }
    try:
        state = runner.validate_apply(
            runner.empty(), proposal,
            {"synthetic_segment_1": {"text": "abc"}}, job,
        )
        result.update(
            result="ACCEPTED_WITHOUT_PREREQUISITES",
            reconciliation_without_prerequisites_accepted=True,
            returned_completed_layers=[cell["layer"] for cell in state["coverage"]
                                       if cell["extraction_state"] == "completed"],
            returned_record_count=len(state["records"]),
        )
    except (ValueError, getattr(runner, "jsonschema").ValidationError) as exc:
        result.update(
            result="REJECTED_INSPECT_REASON",
            reconciliation_without_prerequisites_accepted=False,
            rejection_type=type(exc).__name__,
            rejection_reason=str(exc),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", required=True, type=Path,
                        help="Trusted local production runner.py to probe")
    args = parser.parse_args()
    try:
        result = probe(args.runner)
    except (OSError, ImportError, ValueError, AttributeError) as exc:
        print(f"PROBE_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
