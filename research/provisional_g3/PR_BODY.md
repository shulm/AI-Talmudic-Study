# Ticket G3 — Provisional Bavli Sugya Production (`provisional/masechtot-g3`)

- **Ticket:** `G3` (`Keritot`, `Bava Metzia`, `Gittin`) — skipped `G2` (claimed on `codex/bavli-provisional-g2`, PR #39)
- **Base branch / commit:** `dataset/bavli-coordination-v1` (`f6d358264ceb8cf15ee4a59162f79f52613e139d`)
- **Head branch:** `provisional/masechtot-g3`
- **Status flag:** All new records are **provisional** (`ml_eligible: false`).
- **Source edition:** Pinned `Wikisource Talmud Bavli` (`CC-BY-SA`), read alongside Hebrew `Steinsaltz` (`CC-BY-NC`, kept strictly outside Git). Commentary-only inferences carry `"origin": "commentary_attributed"` and `"commentary_ref"`.

## Queue & Progress
1. **Keritot** — `1111 / 1111` remaining coordinates COMPLETE (`100` canonical / `1211` total; `Keritot 4a:2–28b:9`, `101` sugyot, `0` gaps; `check_g1.py`, `validate_candidate.py producer`, and 15-coord blind spot check + additive v2 repair all passed)
2. **Bava Metzia** — `3576 / 3576` remaining coordinates COMPLETE (`84` canonical / `3660` total; `Bava Metzia 4a:19–22b:10` & `23a:3–119a:6`, `315` sugyot, `0` gaps; `check_g1.py`, `validate_candidate.py producer`, and 15-coord blind spot check + additive v2 repair all passed; `research/bavli_sugya_corpus_v1/` `21a–22b` `schema_v1` interior pilot preserved untouched)
3. **Gittin** — `2882 / 2882` remaining coordinates COMPLETE (`110` canonical / `2992` total; `Gittin 6a:6–90b:8`, `188` sugyot, `0` gaps; `check_g1.py`, `validate_candidate.py producer`, and 15-coord blind spot check + additive v2 repair all passed)

## Summary Totals (`G3`)
- **Total new provisional coordinates authored & verified:** `7569` (`1111` Keritot + `3576` Bava Metzia + `2882` Gittin)
- **Canonical already-complete coordinates preserved untouched:** `294` (`100` Keritot + `84` Bava Metzia + `110` Gittin)
- **Total tractate coverage across `G3` queue:** `7863 / 7863` (`100%`, `0` gaps)
- **Output paths:**
  - `research/provisional_g3/keritot/keritot_provisional.jsonl` (`101` sugyot, `MANIFEST.json`, `SPOT_CHECK_REPORT.json`)
  - `research/provisional_g3/bava_metzia/bava_metzia_provisional.jsonl` (`315` sugyot, `MANIFEST.json`, `SPOT_CHECK_REPORT.json`)
  - `research/provisional_g3/gittin/gittin_provisional.jsonl` (`188` sugyot, `MANIFEST.json`, `SPOT_CHECK_REPORT.json`)
