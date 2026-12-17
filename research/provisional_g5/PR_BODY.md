# Ticket G5 — Provisional Bavli Sugya Production (`provisional/masechtot-g5`)

- **Ticket:** `G5` (`Ketubot`, `Bekhorot`) — BOTH TRACTATES COMPLETED & BLIND SPOT-CHECKED
- **Base branch / commit:** `dataset/bavli-coordination-v1` (`f6d358264ceb8cf15ee4a59162f79f52613e139d`)
- **Head branch:** `provisional/masechtot-g5`
- **Status flag:** All new records are **provisional** (`ml_eligible: false`).
- **Source edition:** Pinned `Wikisource Talmud Bavli` (`CC-BY-SA`), read alongside Hebrew `Steinsaltz` (`CC-BY-NC`, kept strictly outside Git). Commentary-only inferences carry `"origin": "commentary_attributed"` and `"commentary_ref"`.

## Completed Queue Summary
1. **Ketubot** — `completed_spot_checked` (`2,726` provisional `Ketubot 13b:17-112b:4` + `312` canonical `Ketubot 2a:1-13b:16` = `3,038` total, `0` held, `0` remaining gaps; `288` sugyot, `574` questions, `587` claims, `678` positions, `892` relations, `81` uncertainties, `5` commentary-attributed items)
   - Source hash: `f736ba10fa498bbe884bd4243f334fec4b8ccd2161b6a29cbe8cc58649451d4a`; Steinsaltz hash: `07bec712eabc201f5de1fee590b1a83a4403b0cd5ebcbc471aec050f4fbb7b53`; canonical snapshot: `4ef122106254c66d352db5e5bfc34266578c943df669d3a0f1ec59d6b1392095`
   - `provisional_jsonl`: `research/provisional_g5/ketubot/ketubot_provisional.jsonl` (`sha256: bdf197600a3342bce26f4e9b86e7ac2300256f0129c5fd1d528be36de4eb0842`)
   - `pre_repair_v1_jsonl`: `research/provisional_g5/ketubot/ketubot_provisional_v1.jsonl` (`sha256: 8b640b3dab11f95e6778bc919c5244515e50a5eda2744fea827be1e2fe048ec2`)
   - Validation: `check_g1.py` PASSED (`1920` unique evidence, `0` ambiguous/absent/leakage), `check_links.py` PASSED (`unlinked=0, bad_holders=0`), `validate_candidate.py producer` PASSED, blind spot-check (`b147adf3`, 15 sampled coords: 8 verified unchanged, 7 repaired in `v2`, `0` unresolved errors)
2. **Bekhorot** — `completed_spot_checked` (`1,316` provisional `Bekhorot 18b:16-61a:14` + `621` canonical `Bekhorot 2a:1-18a:10` + `20` held `Bekhorot 18a:11-18b:15` = `1,957` total, `0` remaining eligible gaps; `80` sugyot, `174` questions, `213` claims, `283` positions, `342` relations, `30` uncertainties, `7` commentary-attributed items)
   - Source hash: `ed3f5e0c8646acca75ba0ba78526afe3f455d9e1bc293628bd067d991bba7bc8`; Steinsaltz hash: `6112c33cb66518e8446a993cafdeeecffe22cd1767b0b3408f56f2d401a6620f`; canonical snapshot: `436e202b82f9643ab36551536fe9444fc87ca25951068faa5311548c7e3ed34d`
   - Held Block 3 (`Bekhorot 18a:11-18b:15`, 20 coords) preserved untouched under `INITIAL_COMPARISON_FROZEN_REPAIRS_REQUIRED`.
   - `provisional_jsonl`: `research/provisional_g5/bekhorot/bekhorot_provisional.jsonl` (`sha256: 33b3d93ddf3f6c121c18fe62d22195bbf9d45830872ded5b9ed7915b4e194eae`)
   - `pre_repair_v1_jsonl`: `research/provisional_g5/bekhorot/bekhorot_provisional_v1.jsonl` (`sha256: f414453fbc6755d43f0972d6fe0b892e475d3cf97d5899b0e6dd0a37fedc893f`)
   - Validation: `check_g1.py` PASSED (`700` unique evidence, `0` ambiguous/absent/leakage), `check_links.py` PASSED (`unlinked=0, bad_holders=0`), `validate_candidate.py producer` PASSED, blind spot-check (`3b5a31a5`, 15 sampled coords: 8 verified unchanged, 7 across 6 units repaired in `v2`, `0` unresolved errors)

## Aggregate G5 Totals
- **New provisional coordinates:** `4,042` (`2,726 + 1,316`)
- **Existing canonical coordinates excluded:** `933` (`312 + 621`)
- **Held coordinates excluded:** `20` (`Bekhorot 18a:11-18b:15`)
- **Total combined tractate denominator:** `4,995` (`0` remaining eligible gaps; `next_ref: null` across both tractates)
- **Total provisional sugyot:** `368` (`288 + 80`)
