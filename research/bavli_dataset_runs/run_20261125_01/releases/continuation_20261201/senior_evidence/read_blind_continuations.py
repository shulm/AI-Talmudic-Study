import json
from pathlib import Path

ROOT = Path("F:/Sefaria-Export-master")
M = json.loads(Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_sugya_corpus_v1/source_manifest.json").read_text(encoding="utf-8"))
by_t = {x["title"]: x for x in M["tractates"]}

def show(title, start_ref, end_ref):
    d = json.loads((ROOT / by_t[title]["source_path"]).read_text(encoding="utf-8"))
    rows = []
    for i, p in enumerate(d["text"]):
        amud = "a" if i % 2 == 0 else "b"
        for j, t in enumerate(p):
            rows.append((f"{title} {i//2+1}{amud}:{j+1}", t))
    s = next(k for k, (r, _) in enumerate(rows) if r == start_ref)
    e = next(k for k, (r, _) in enumerate(rows) if r == end_ref)
    print(f"*** {title} {start_ref}..{end_ref} ***")
    for r, t in rows[s : e + 1]:
        print(f"  [{r}] {t}")

show("Zevachim", "Zevachim 3a:6", "Zevachim 3a:17")
show("Sotah", "Sotah 2a:8", "Sotah 2b:5")
show("Yevamot", "Yevamot 8a:16", "Yevamot 8b:7")
show("Pesachim", "Pesachim 7a:16", "Pesachim 7b:13")
show("Yoma", "Yoma 6b:4", "Yoma 7a:5")
show("Menachot", "Menachot 4b:18", "Menachot 5a:12")
