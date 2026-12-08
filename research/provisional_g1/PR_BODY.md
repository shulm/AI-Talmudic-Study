# Ticket G1 — Provisional Bavli Sugya Production (`provisional/masechtot-g1`)

- **Ticket:** `G1` (`Rosh Hashanah`, `Nazir`, `Eruvin`)
- **Base branch / commit:** `dataset/bavli-coordination-v1` (`f6d358264ceb8cf15ee4a59162f79f52613e139d`)
- **Head branch:** `provisional/masechtot-g1`
- **Status flag:** All new records are **provisional** (`ml_eligible: false`).
- **Source edition:** Pinned `Wikisource Talmud Bavli` (`CC-BY-SA`), read alongside Hebrew `Steinsaltz` (`CC-BY-NC`, kept strictly outside Git). Commentary-only inferences carry `"origin": "commentary_attributed"` and `"commentary_ref"`.

## Completed Tractates

### 1. Rosh Hashanah (`683 / 683` remaining coordinates — COMPLETE)
- **Canonical already covered:** `342` (`1025` total in tractate; `0` remaining gap coordinates)
- **New provisional span:** `Rosh Hashanah 14b:9–35a:13` (`683` coordinates across `12` batches / `79` sugyot)
- **Output path:** `research/provisional_g1/rosh_hashanah/rosh_hashanah_provisional.jsonl`
  - Repaired JSONL SHA-256: `981c10d8797288b49dee1b7c4bef49d075b493bf3a53c15663fdb8dfce76f198`
  - Pre-repair v1 snapshot (`rosh_hashanah_provisional_v1.jsonl`) SHA-256: `88c50bbf7f691de8e10996eb26a1b4225c8d47a1b1f252a4cb5f6baca0afe15f`
- **Graph & grounding counts:** `79` sugyot, `214` questions, `245` claims, `287` positions, `527` relations, `24` uncertainties, `22` `commentary_attributed` items, `823` unique exact Bavli quotes (`0` absent, `0` ambiguous).
- **Verification:**
  - `check_g1.py --expect-prefix 683`: `passed: true` (`683/683` exact coverage)
  - `validate_candidate.py producer`: `0` errors (`683/683` core coverage, `0` dangling endpoints, `0` absent/ambiguous quotes)
  - Blind source-first spot check (`15` coordinates: `10` spread + `5` marker-difficult; report in `research/provisional_g1/rosh_hashanah/SPOT_CHECK_REPORT.json`): additive v2 repair applied cleanly (clause-level speaker/Stam splits on `15a:13`, `18a:1`, `35a:6`; `ואידך` referent correction on `34a:12-13`; explicit grounded items added on `29b:9` and `31b:10`) and re-validated.
- **Manifest & checkpoint:**
  - `research/provisional_g1/rosh_hashanah/MANIFEST.json`
  - `research/provisional_g1/rosh_hashanah/CHECKPOINT.json`

## Queue & Next Reference
- **Remaining in Ticket G1:**
  - `Nazir`: `1189` gap coordinates (`110` canonical / `1299` total) — next in queue
  - `Eruvin`: `3456` gap coordinates (`190` canonical / `3646` total)
- **Manual PR link (if `gh` CLI TLS fails in environment):**
  `https://github.com/shulm/AI-Talmudic-Study/compare/dataset/bavli-coordination-v1...provisional/masechtot-g1`
