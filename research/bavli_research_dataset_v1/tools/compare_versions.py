"""Check that an extended release keeps the older release's identities: python tools/compare_versions.py OLD NEW

Fails when a record, revision or occurrence disappears or a frozen split changes sides.
"""
import json
import sys
from pathlib import Path


def load(p, table, key, val=None):
    with open(Path(p) / "jsonl" / f"{table}.jsonl", encoding="utf-8") as f:
        rows = map(json.loads, f)
        if table == "group_memberships":
            rows = (r for r in rows if r["group_type"] == "leakage")
        return {r[key]: r[val] if val else None for r in rows}


old, new = sys.argv[1:3]
out, bad = {}, 0
for table, key in (("occurrences", "occurrence_id"), ("records", "revision_id")):
    a, b = load(old, table, key), load(new, table, key)
    out[table] = dict(old=len(a), new=len(b), kept=len(a.keys() & b.keys()), lost=len(a.keys() - b.keys()), added=len(b.keys() - a.keys()))
    bad += out[table]["lost"]
a, b = (load(p, "group_memberships", "occurrence_id", "split") for p in (old, new))
out["splits"] = dict(unchanged=sum(b.get(k) == v for k, v in a.items()), set_aside_as_conflict=sum(b.get(k) == "conflict_excluded" for k in a), changed_side=sum(b.get(k) not in (v, "conflict_excluded") for k, v in a.items()))
bad += out["splits"]["changed_side"]
print(json.dumps(dict(stable=not bad, **out), indent=1))
sys.exit(1 if bad else 0)
