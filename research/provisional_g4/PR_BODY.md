# Ticket G4 — Provisional Bavli Sugya Production (`provisional/masechtot-g4`)

- **Ticket:** `G4` (`Kiddushin`, `Yevamot`, `Arakhin`) — ALL 3 TRACTATES COMPLETED & BLIND SPOT-CHECKED
- **Base branch / commit:** `dataset/bavli-coordination-v1` (`f6d358264ceb8cf15ee4a59162f79f52613e139d`)
- **Head branch:** `provisional/masechtot-g4`
- **Status flag:** All new records are **provisional** (`ml_eligible: false`).
- **Source edition:** Pinned `Wikisource Talmud Bavli` (`CC-BY-SA`), read alongside Hebrew `Steinsaltz` (`CC-BY-NC`, kept strictly outside Git). Commentary-only inferences carry `"origin": "commentary_attributed"` and `"commentary_ref"`.

## Completed Queue Summary
1. **Kiddushin** — `completed_spot_checked` (`2,316` provisional `Kiddushin 5a:18-82b:6` + `90` canonical `Kiddushin 2a:1-5a:17` = `2,406` total, `0` held, `0` remaining gaps; `167` sugyot, `363` questions, `466` claims, `528` positions, `927` relations, `60` uncertainties, `0` commentary-attributed items)
   - `provisional_jsonl`: `research/provisional_g4/kiddushin/kiddushin_provisional.jsonl` (`sha256: a515c5ede91d3eb1d8a88cef903cd3dfc2b851b17ecd488729e9c35d3758ba51`)
   - `pre_repair_v1_jsonl`: `research/provisional_g4/kiddushin/kiddushin_provisional_v1.jsonl` (`sha256: 1b8c1bcc6b94654b0ed1cf97814eca8918445ac5aade3c9503879679ea9fca0e`)
   - Validation: `check_g1.py` PASSED, `validate_candidate.py producer` PASSED, blind spot-check (`b5b7afa3`, 15 sampled coords, `0` unresolved errors after `v2` repair)
2. **Yevamot** — `completed_spot_checked` (`3,591` provisional `Yevamot 11b:16-122b:12` + `278` canonical `Yevamot 2a:1-11b:15` = `3,869` total, `0` held, `0` remaining gaps; `124` sugyot, `392` questions, `370` claims, `598` positions, `837` relations, `116` uncertainties, `0` commentary-attributed items)
   - Source hash: `e3f2ddea9c75119de9dd0332ca9cf91108d55c332ca8eeab4fb0997ed1eca5a07`; Steinsaltz hash: `829e141f06ea1b285464656a5836b7c2dfb8e388bed45f467d8832c5f5161546`; canonical snapshot: `9f5a6b7fa19bb9718a46ebd3fb59a084a5da406f4098c37512d6c2fce4c828e1`
   - `provisional_jsonl`: `research/provisional_g4/yevamot/yevamot_provisional.jsonl` (`sha256: 02c0cfcc6ee95c3c279ff52fc4805a3c2f3db572a7561ec40569ddfea68be2c8`)
   - `pre_repair_v1_jsonl`: `research/provisional_g4/yevamot/yevamot_provisional_v1.jsonl` (`sha256: dc1dabcd718ae2dbece2a1d5ac298b7af62ba7fb282dfd9df31e447f27fcc703`)
   - Validation: `check_g1.py` PASSED (`1476` unique evidence, `0` ambiguous/absent/leakage), `check_links.py` PASSED (`unlinked=0, bad_holders=0`), `validate_candidate.py producer` PASSED, blind spot-check (`9981dc64`, 15 sampled coords: 11 verified unchanged, 4 repaired in `v2`, `0` unresolved errors)
3. **Arakhin** — `completed_spot_checked` (`913` provisional `Arakhin 9a:3-34a:9` + `250` canonical `Arakhin 2a:1-8a:13` + `20` held `Arakhin 8a:14-9a:2` = `1,183` total, `0` remaining eligible gaps; `60` sugyot, `226` questions, `302` claims, `154` positions, `368` relations, `24` uncertainties, `5` commentary-attributed items)
   - Source hash: `1a25d9524ec1d35eee64749794e158a24bfa10177bc9c6db56b4fca6adbc9ed4`; Steinsaltz hash: `8f87cd0f4670475264fc713bbfd50f6aa77032ff51b30324f21bba489980cd2`; canonical snapshot: `7607607f704dc713fa5659a27b336d0c35d9551a1cfd046bd249b59fe4ca9273`
   - Held Block 3 (`Arakhin 8a:14-9a:2`, 20 coords) preserved untouched under `EXACT_PROMOTION_REQUEST_COMPARATOR_PASS_WITH_RETAINED_SOURCE_UNCERTAINTIES`.
   - `provisional_jsonl`: `research/provisional_g4/arakhin/arakhin_provisional.jsonl` (`sha256: 3f74abeb4ab5f6691daf99e651f7f285fdbefc3cf5ec4ccf2759024ced0d2129`)
   - `pre_repair_v1_jsonl`: `research/provisional_g4/arakhin/arakhin_provisional_v1.jsonl` (`sha256: d496dd5342b1e0ef72ba373a442f13baa596b90f2ea3acfa996cd68df66c9022`)
   - Validation: `check_g1.py` PASSED (`706` unique evidence, `0` ambiguous/absent/leakage), `check_links.py` PASSED (`unlinked=0, bad_holders=0`), `validate_candidate.py producer` PASSED, blind spot-check (`e2339291`, 15 sampled coords: 7 verified unchanged, 8 across 7 units repaired in `v2`, `0` unresolved errors)

## Aggregate G4 Totals
- **New provisional coordinates:** `6,820` (`2,316 + 3,591 + 913`)
- **Existing canonical coordinates excluded:** `618` (`90 + 278 + 250`)
- **Held coordinates excluded:** `20` (`Arakhin 8a:14-9a:2`)
- **Total combined tractate denominator:** `7,458` (`0` remaining eligible gaps; `next_ref: null` across all 3 tractates)
- **Total provisional sugyot:** `351` (`167 + 124 + 60`)
