import hashlib
import json
from pathlib import Path

# STRICT SOURCE-ONLY SCRIPT: Reads ONLY F:/Sefaria-Export-master and source_manifest.json.
# Does NOT touch F:/Sefaria_QA or any producer/release/review directory.
SOURCE_ROOT = Path("F:/Sefaria-Export-master")
MANIFEST = Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_sugya_corpus_v1/source_manifest.json")
OUT_DIR = Path("C:/Users/David/.gemini/antigravity/brain/8da01dbb-d76f-4e26-8615-c23b8671c673/audit_20261201")

manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
by_title = {t["title"]: t for t in manifest["tractates"]}

# Unexposed tractates (0 producer records ever viewed in Nov 30 or Dec 1 sessions) with safe completed prefix ceilings:
targets = [
    ("L01", "Zevachim", 180),   # well inside 794 completed
    ("L02", "Sotah", 95),       # inside 101 completed
    ("L03", "Yevamot", 240),    # inside 278 completed
    ("L04", "Pesachim", 210),   # inside 236 completed
    ("L05", "Yoma", 165),       # inside 180 completed
    ("L06", "Menachot", 300),   # inside 540 completed
]

risk_markers = [
    "חד אמר", "איפכא", "איפוך", "תסתיים", "לא פליגי",
    "איכא דאמרי", "תיובתא", "תיקו", "הדר ביה", "משמיה דרב", "אמר רב יהודה אמר",
]

selected = []
for lane, title, max_idx in targets:
    m = by_title[title]
    d = json.loads((SOURCE_ROOT / m["source_path"]).read_text(encoding="utf-8"))
    rows = []
    for i, page in enumerate(d["text"]):
        for j, t in enumerate(page):
            sid = "seg_" + hashlib.sha256("|".join([title, d["versionTitle"], str(i), str(j)]).encode()).hexdigest()[:20]
            rows.append({
                "ord": len(rows),
                "id": sid,
                "ref": f"{title} {i//2+1}{'a' if i%2==0 else 'b'}:{j+1}",
                "text": t,
            })
    # Deterministically score segments in [5 .. max_idx-6] that contain risk markers, tie-broken by SHA-256(seed + sid)
    cands = []
    for idx in range(5, min(max_idx - 6, len(rows) - 6)):
        txt = rows[idx]["text"]
        hits = [mk for mk in risk_markers if mk in txt]
        if hits:
            tie = hashlib.sha256(f"audit_20261201_blind_sample_v1:{rows[idx]['id']}".encode()).hexdigest()
            cands.append((-len(hits), tie, idx, hits))
    cands.sort()
    _, tie, anchor_idx, hits = cands[0]
    # Include [anchor_idx - 1 .. anchor_idx + 5] (7-segment window for full local context & continuation)
    win = rows[max(0, anchor_idx - 1) : min(len(rows), anchor_idx + 6)]
    selected.append({
        "lane": lane,
        "tractate": title,
        "anchor_ref": rows[anchor_idx]["ref"],
        "anchor_segment_id": rows[anchor_idx]["id"],
        "matched_risk_markers": hits,
        "deterministic_tie_hash": tie,
        "window": win,
    })

(OUT_DIR / "blind_sample_source_packets.json").write_text(json.dumps(selected, indent=2, ensure_ascii=False), encoding="utf-8")
for item in selected:
    print(f"=== {item['lane']} | {item['tractate']} | Anchor: {item['anchor_ref']} ({item['matched_risk_markers']}) ===")
    for w in item["window"]:
        print(f"  [{w['ref']} | {w['id']}] {w['text']}")
