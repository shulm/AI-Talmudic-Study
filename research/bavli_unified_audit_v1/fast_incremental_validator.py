"""Incremental hash-cached validator wrapper + cold/warm benchmark."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from unified_validator import run_validation


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", action="store_true", help="Run cold then warm cached validation and print speedup")
    ap.add_argument("--cache-dir", default=str(Path(__file__).resolve().parent / ".cache"))
    args = ap.parse_args()

    cache_dir = Path(args.cache_dir)
    cache_file = cache_dir / "batch_validation_cache.json"

    if args.benchmark:
        if cache_file.exists():
            cache_file.unlink()
        cold = run_validation(out_dir=None, cache_path=cache_file, write_outputs=False)
        warm = run_validation(out_dir=None, cache_path=cache_file, write_outputs=False)
        t_cold = cold["validation"]["timing"]["wall_seconds"]
        t_warm = warm["validation"]["timing"]["wall_seconds"]
        speedup = round(t_cold / t_warm, 2) if t_warm > 0 else None
        out = {
            "cold": cold["validation"]["timing"],
            "warm": warm["validation"]["timing"],
            "speedup_x": speedup,
            "batches_validated": warm["validation"]["batches_validated"],
            "identical_totals": cold["ledger"]["totals"] == warm["ledger"]["totals"],
            "identical_checks": cold["validation"]["aggregate_checks"] == warm["validation"]["aggregate_checks"],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        res = run_validation(out_dir=Path(__file__).resolve().parent, cache_path=cache_file, write_outputs=True)
        print(json.dumps(res["validation"]["timing"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
