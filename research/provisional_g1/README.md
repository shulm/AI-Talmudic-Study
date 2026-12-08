# Ticket G1 — Provisional Bavli Production (`Rosh Hashanah` → `Nazir` → `Eruvin`)

- **Ticket:** `G1` (`F:\Talmud_Workspace\Bavli_Whole_Masechtot_Dispatch\Assignments_37.csv`)
- **Base:** Coordinator ledger revision 52 (`f6d358264ceb8cf15ee4a59162f79f52613e139d`, branch `dataset/bavli-coordination-v1`)
- **Working Branch:** `provisional/masechtot-g1` (provisional, uncertified, `ml_eligible=false`; zero canonical or ledger admission claims)
- **Source Edition (Pinned):** `Wikisource Talmud Bavli` (`CC-BY-SA`, `http://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99`)
  - `Rosh Hashanah` SHA-256: `9e7dafc69d032964e3004ba417a9020306b0bb6d94b098165d891066ec27942f`
  - Starting scope (`starting_scopes/G1.json`): `683` remaining coordinates (`Rosh Hashanah 14b:9` – `Rosh Hashanah 35a:13`), preserving `342` canonical coordinates (`2a:1–14b:8`, snapshot `6feb53957c9784820f923333f6bf0db5c7ca6e1ed28f346be08b849ab4ea6241`).
- **Commentary Reference (Metadata Attribution Only):** `Steinsaltz on Rosh Hashanah` (`William Davidson Edition - Hebrew`, `CC-BY-NC`, `https://korenpub.co.il/collections/koren-talmud-bavli-1`)
  - `Rosh Hashanah` SHA-256: `6bb45aeffbe2380c94a11c951233ea9536ccae04acc0c38e4cb9d25541cd8f19`
  - Full Bavli packets and full Steinsaltz commentary remain outside Git. Claims/glosses informed only by Steinsaltz carry `"origin": "commentary_attributed"` and `"commentary_ref"`.
- **Format & Validation:** Compact Taanit-compatible UTF-8 JSONL (`validate_candidate.py` compatible), checked at every batch by `scripts/check_g1.py` and at tractate completion by `validate_candidate.py` + a fresh source-first spot check.
