"""Layer A as one portable file: a Git bundle holding every pinned commit. Keep it outside the repository.

    python tools/bundle_archive.py /path/outside/git/bavli_v1_archive.bundle
"""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]).resolve()
if root.parents[1] in out.parents:
    sys.exit("write the bundle outside the checkout")
inputs = json.loads((root / "inputs.json").read_text("utf-8"))["inputs"]
top = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--show-toplevel"], text=True).strip()
git = lambda *a: subprocess.run(["git", "-C", top, *a], check=True)
refs = []
try:
    for i in inputs:
        ref = f"refs/bavli-v1-archive/{i['id']}"
        git("update-ref", ref, i["commit"])
        refs.append(ref)
    git("bundle", "create", str(out), *refs)
    git("bundle", "verify", str(out))
finally:
    for r in refs:
        git("update-ref", "-d", r)
