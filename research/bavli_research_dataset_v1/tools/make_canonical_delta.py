"""One-off: extract the canonical records that the newest published assembly lacks.

`assembled_20261202_01` covers 11,956 completed coordinates; the recorded census
of 12,756 is backed by newer hash-verified snapshots for nine tractates.  This
tool writes only the *new* records plus the per-tractate completed coordinates.
"""
import gzip, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bavli_dataset import ids
from bavli_dataset.gitio import GitStore

run, census_path, repo, commit, prefix, outdir = sys.argv[1:7]
census_bytes = Path(census_path).read_bytes()
store, outdir = GitStore(Path(repo)), Path(outdir)
files = [t for t in store.tree(commit, prefix) if "/history/records.parts/" in t[2]]
blobs = store.blobs([f[0] for f in files])
asm = {}
for sha, _, _ in files:
    for line in blobs[sha].decode().splitlines():
        r = json.loads(line)
        asm.setdefault(r["job_id"], {})[r["native_record_id"]] = r
delta, cov = [], {"census_sha256": ids.sha256_bytes(census_bytes), "tractates": {}}
for c in sorted(json.loads(census_bytes), key=lambda c: c["tractate"]):
    t, job = c["tractate"], "bavli_" + ids.slug(c["tractate"])
    h = c["checkpoint"]["snapshot_sha256"]
    (path,) = Path(run).glob(f"*/{job}/snapshots/{h}.json")
    blob = path.read_bytes()
    assert ids.sha256_bytes(blob) == h, t
    snap = json.loads(blob)
    base = asm.get(job, {})
    changed = [r["id"] for r in snap["records"] if r["id"] in base and ids.canon_json(base[r["id"]]["record"]) != ids.canon_json(r)]
    new = [r for r in snap["records"] if r["id"] not in base]
    for r in snap["records"]:
        if r["id"] in base and r["id"] not in set(changed):
            continue
        kind = "revised_since_assembly" if r["id"] in base else "new_since_assembly"
        delta.append({"job_id": job, "tractate": t, "snapshot_sha256": h, "delta_kind": kind,
                      "record": r, "record_sha256": ids.content_sha(r)})
    if changed:
        dk = {}
        for i in changed:
            o, n = base[i]["record"], next(r for r in snap["records"] if r["id"] == i)
            ks = tuple(sorted(k for k in set(o) | set(n) if o.get(k) != n.get(k)))
            dk[ks] = dk.get(ks, 0) + 1
        print(t, "changed", len(changed), dk, [(base[i]["record"]["release_state"], base[i]["assembly_state"]) for i in changed[:2]])
    sets = c["coordinate_sets"]
    full = set.intersection(*[set(v) for v in sets.values()])
    anyl = set.union(*[set(v) for v in sets.values()])
    cov["tractates"][t] = {"snapshot_sha256": h, "completed_all_layers": sorted(full),
                           "partial_layers": {s: sorted(k for k, v in sets.items() if s in v) for s in sorted(anyl - full)},
                           "delta_records": len(new), "open_tails": len(snap.get("open_tails") or [])}
    print(t, "new", len(new), "completed", len(full), "partial", len(anyl - full), "tails", len(snap.get("open_tails") or []), snap.get("review_state"))
print(len(delta), sum(len(v["completed_all_layers"]) for v in cov["tractates"].values()))
def gz(name, data):
    (outdir / name).write_bytes(gzip.compress(data, 9, mtime=0)); print(name, (outdir / name).stat().st_size)
gz("canonical_delta_records.jsonl.gz", ("\n".join(ids.canon_json(d) for d in delta) + "\n").encode())
gz("canonical_coverage_census.json.gz", ids.canon_json(cov).encode())
