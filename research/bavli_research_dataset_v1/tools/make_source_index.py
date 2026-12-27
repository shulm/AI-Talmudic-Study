"""One-off: derive the text-free source index from the pinned local export."""
import gzip, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bavli_dataset import ids

root, census, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text("utf-8")), Path(sys.argv[3])
tr = {}
for c in census:
    t = c["tractate"]
    (path,) = root.glob(f"Seder */{t}/Hebrew/Wikisource Talmud Bavli.json")
    blob = path.read_bytes()
    sha = ids.sha256_bytes(blob)
    text = json.loads(blob)["text"]
    rows = [len(a) for a in text]
    blank = {str(i): b for i, a in enumerate(text) if (b := [j for j, s in enumerate(a) if not str(s).strip()])}
    n = sum(rows) - sum(map(len, blank.values()))
    print(t, n, sha[:12], "census match", sha == c.get("source_sha256", sha))
    tr[t] = {"source_sha256": sha, "segments": n, "relative_path": path.relative_to(root).as_posix(), "rows": rows, "blank": blank}
print(sum(v["segments"] for v in tr.values()))
out.write_bytes(gzip.compress(json.dumps({"edition": ids.EDITION, "tractates": tr}, sort_keys=True).encode(), 9, mtime=0))
