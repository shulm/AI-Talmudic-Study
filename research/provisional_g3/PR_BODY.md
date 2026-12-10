# Ticket G3 — Provisional Bavli Sugya Production (`provisional/masechtot-g3`)

- **Ticket:** `G3` (`Keritot`, `Bava Metzia`, `Gittin`) — skipped `G2` (claimed on `codex/bavli-provisional-g2`, PR #39)
- **Base branch / commit:** `dataset/bavli-coordination-v1` (`f6d358264ceb8cf15ee4a59162f79f52613e139d`)
- **Head branch:** `provisional/masechtot-g3`
- **Status flag:** All new records are **provisional** (`ml_eligible: false`).
- **Source edition:** Pinned `Wikisource Talmud Bavli` (`CC-BY-SA`), read alongside Hebrew `Steinsaltz` (`CC-BY-NC`, kept strictly outside Git). Commentary-only inferences carry `"origin": "commentary_attributed"` and `"commentary_ref"`.

## Queue & Progress
1. **Keritot** — `1111 / 1111` remaining coordinates COMPLETE (`100` canonical / `1211` total; `Keritot 4a:2–28b:9`, `101` sugyot, `0` gaps; `check_g1.py`, `validate_candidate.py producer`, and 15-coord blind spot check + additive v2 repair all passed)
2. **Bava Metzia** — IN PROGRESS (`0 / 3576` remaining coords; `84` canonical excluded in L02 snapshot `6ae7d3ff...` at `2a:1–4a:18` [76] and `22b:11–23a:2` [8]; `research/bavli_sugya_corpus_v1/` `21a–22b` `schema_v1` interior pilot preserved untouched)
3. **Gittin** — `2882` gap coordinates (`110` canonical / `2992` total)
