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

### 2. Nazir (`1189 / 1189` remaining coordinates — COMPLETE)
- **Canonical already covered:** `110` (`1299` total in tractate; `0` remaining gap coordinates)
- **New provisional span:** `Nazir 5b:7–66b:5` (`1189` coordinates across `21` batches / `96` sugyot)
- **Output path:** `research/provisional_g1/nazir/nazir_provisional.jsonl`
  - Repaired JSONL SHA-256: `4327755e066609150a3a80227db5cd2c18406f661c379f17999f3b94d430842d`
  - Pre-repair v1 snapshot (`nazir_provisional_v1.jsonl`) SHA-256: `2723174e7036529e32ade2f6d9eb63ae690dc831e356683406f175c9585b0e20`
- **Graph & grounding counts:** `96` sugyot, `300` questions, `375` claims, `258` positions, `557` relations, `23` uncertainties, `3` `commentary_attributed` items, `956` unique exact Bavli quotes (`0` absent, `0` ambiguous).
- **Verification:**
  - `check_g1.py --expect-prefix 1189`: `passed: true` (`1189/1189` exact coverage)
  - `validate_candidate.py producer`: `0` errors (`1189/1189` core coverage, `0` dangling endpoints, `0` absent/ambiguous quotes)
  - Blind source-first spot check (`15` coordinates: `10` spread + `5` marker-difficult; report in `research/provisional_g1/nazir/SPOT_CHECK_REPORT.json`): additive v2 repair applied cleanly across `7` units (`nz_u037` `24a:10`, `nz_u041` `26b:5`, `nz_u045` `29b:4`, `nz_u050` `32b:6`, `nz_u053` `34b:4`, `nz_u082` `59a:1`, `nz_u092` `65b:2`) and re-validated.
- **Manifest & checkpoint:**
  - `research/provisional_g1/nazir/MANIFEST.json`
  - `research/provisional_g1/nazir/CHECKPOINT.json`

### 3. Eruvin (`3456 / 3456` remaining coordinates — COMPLETE)
- **Canonical already covered:** `190` (`3646` total in tractate; `0` remaining gap coordinates)
- **New provisional span:** `Eruvin 8a:4–105a:12` (`3456` coordinates across `56` batches / `251` sugyot)
- **Output path:** `research/provisional_g1/eruvin/eruvin_provisional.jsonl`
  - Repaired JSONL SHA-256: `7e39e2c8a00c65dfdd6713db70129b5caa33983d4bb2d3831b35b4a5469c6d04`
  - Pre-repair v1 snapshot (`eruvin_provisional_v1.jsonl`) SHA-256: `dfff19aeb78999f14e2034010cd69ecc5ecfb13a342d8c48e400e045bf31845a`
- **Graph & grounding counts:** `251` sugyot, `743` questions, `994` claims, `1015` positions, `1555` relations, `84` uncertainties, `12` `commentary_attributed` items, `2838` unique exact Bavli quotes (`0` absent, `0` ambiguous).
- **Verification:**
  - `check_g1.py --expect-prefix 3456`: `passed: true` (`3456/3456` exact coverage)
  - `validate_candidate.py producer`: `0` errors (`3456/3456` core coverage, `0` dangling endpoints, `0` absent/ambiguous quotes)
  - Blind source-first spot check (`15` coordinates: `10` spread + `5` marker-difficult; report in `research/provisional_g1/eruvin/SPOT_CHECK_REPORT.json`): additive v2 repair applied cleanly across `8` sampled units (`ev_u010` `10b:16`, `ev_u070` `27b:10`, `ev_u097` `37b:3`, `ev_u159` `61a:19`, `ev_u174` `68b:12`, `ev_u195` `79b:14`, `ev_u217` `89b:7`, `ev_u219` `92a:7`) plus cleanup of `15` legacy Batches `01–12` unlinked-question items (`unlinked: 0`, `bad_holders: 0`), and re-validated.
- **Manifest & checkpoint:**
  - `research/provisional_g1/eruvin/MANIFEST.json`
  - `research/provisional_g1/eruvin/CHECKPOINT.json`

## Queue & Next Reference
- **Ticket G1 COMPLETE (`5328 / 5328` new provisional coordinates, `0` gaps):**
  - `Rosh Hashanah`: `683` (`1025` total with `342` canonical)
  - `Nazir`: `1189` (`1299` total with `110` canonical)
  - `Eruvin`: `3456` (`3646` total with `190` canonical)
- **Next queue ticket (separate branch `provisional/masechtot-g2`):**
  - `G2` (`Moed Katan`, `Makkot`, `Pesachim`)
- **Manual PR link (if `gh` CLI TLS fails in environment):**
  `https://github.com/shulm/AI-Talmudic-Study/compare/dataset/bavli-coordination-v1...provisional/masechtot-g1`
