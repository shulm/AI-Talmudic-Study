"""Compare two releases table by table: python tools/compare_builds.py A B"""
import json
import sys
from pathlib import Path

a, b = (json.loads((Path(p) / "RELEASE.json").read_text("utf-8")) for p in sys.argv[1:3])
diff = [t for t in sorted(set(a["tables"]) | set(b["tables"])) if a["tables"].get(t, {}).get("sha256") != b["tables"].get(t, {}).get("sha256")]
same = not diff and a["content_sha256"] == b["content_sha256"] and all(a[k] == b[k] for k in ("counts", "parallels", "decision_candidates", "acceptance", "inputs"))
print(json.dumps(dict(identical=same, release_a=a["release_id"], release_b=b["release_id"], tables=len(a["tables"]), different_tables=diff), indent=1))
sys.exit(0 if same else 1)
