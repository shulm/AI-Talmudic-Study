"""Run python check_delta.py [base head] in the repo. Structural checks only.

Requires both commits locally. Reads only new Chullin output triples and two
checkpoints. Uniqueness checks are internal to this delta, excluding prior IDs.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = "research/bavli_provisional/C3/"
CHECKPOINT = ROOT + "CHULLIN_CHECKPOINT.json"
LAYERS = set("attributions claims edges positions questions reconciliation structure utterances".split())
BASE = "6e8ca3d26d7db69dd1dc1479f116250c371600f4"
HEAD = "5ae3ddb1bae1e448979878cd96b92f51a8e74164"


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data, cwd=Path(__file__).resolve().parents[2])


def require(ok, context):
    if not ok:
        raise ValueError(context)


def audit(base=BASE, head=HEAD, check_atom=None):
    git("merge-base", "--is-ancestor", base, head)
    changes = git("diff", "--no-renames", "--name-status", base, head, "--", ROOT).decode().splitlines()
    paths = set()
    for change in changes:
        action, path = change.split("\t")
        if path != CHECKPOINT:
            require(action == "A" and re.fullmatch(ROOT + r"Chullin_\d+/.*", path), change)
            paths.add(path)
    dirs = sorted({p.rsplit("/", 1)[0] + "/output/" for p in paths if p.endswith("/proposal.json")})
    files = ["manifest.json", "atoms.json", "coverage.json"]
    require(dirs and {p.split("/")[3] for p in paths} == {d.split("/")[3] for d in dirs}, "unexpected batch layout")
    refs = [base + ":" + CHECKPOINT, head + ":" + CHECKPOINT]
    refs.extend(head + ":" + d + f for d in dirs for f in files)
    raw = git("cat-file", "--batch", data=("\n".join(refs) + "\n").encode())
    blobs = {}
    offset = 0
    for ref in refs:
        end = raw.index(b"\n", offset)
        _, kind, size = raw[offset:end].split()
        require(kind == b"blob", ref)
        offset = end + 1 + int(size)
        blobs[ref.split(":", 1)[1] if not ref.endswith(CHECKPOINT) else ref] = raw[end+1:offset]
        offset += 1
    old, new = (json.loads(blobs[r]) for r in refs[:2])
    require(old["source_sha256"] == new["source_sha256"] and new["admitted"] is False
            and new["independent_review"] is False, "checkpoint")
    seen, cited, ids = set(), set(), set()
    edges = rows = anchors = 0
    for d in dirs:
        manifest = json.loads(blobs[d + files[0]])["files"]
        for name in files[1:]:
            require(hashlib.sha256(blobs[d + name]).hexdigest() == manifest[name], d + name)
        atoms, coverage = (json.loads(blobs[d + f]) for f in files[1:])
        local = {a["id"] for a in atoms}
        require(local and len(local) == len(atoms) and local.isdisjoint(ids), d)
        ids.update(local)
        units = {a["id"]: a["unit_id"] for a in atoms}
        coords = {r["source_id"] for r in coverage}
        pairs = {(r["source_id"], r["layer"]) for r in coverage}
        require(coords and seen.isdisjoint(coords) and len(pairs) == len(coverage)
                and pairs == {(s, layer) for s in coords for layer in LAYERS}, d)
        seen.update(coords)
        rows += len(coverage)
        for r in coverage:
            require(r["independent_qualification"] is False
                    and all(units[i] == r["unit_id"] for i in r["atom_ids"]), d)
        for a in atoms:
            require(a["ml_eligible"] is False and a["review_state"] == "unreviewed"
                    and a["evidence"], a["id"])
            for e in a["evidence"]:
                require(e["source_id"] in coords and 0 <= e["start_char"] < e["end_char"]
                        and e["end_char"] - e["start_char"] == len(e["quote"]), a["id"])
                cited.add(e["source_id"])
                anchors += 1
            if check_atom:
                check_atom(a)
            for rel in a["relations"]:
                require(rel["target"] in local and rel["type"], a["id"])
                edges += 1
    require(new["new_provisional"] - old["new_provisional"] == len(seen)
            == old["remaining"] - new["remaining"], "checkpoint delta")
    return dict(batches=len(dirs), coordinates=len(seen), cited=len(cited), atoms=len(ids),
                edges=edges, evidence=anchors, coverage_rows=rows)


if __name__ == "__main__":
    print(json.dumps(audit(*sys.argv[1:])))
