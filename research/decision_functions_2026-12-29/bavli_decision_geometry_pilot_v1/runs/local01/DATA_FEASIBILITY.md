# Where the observations disappear

Reused the verified PR 53 release. integrity.json binds the PR 51 and PR 53 commits, normalized manifest digest, sorted table-name and JSONL digest procedure, separate SQLite byte digest and 37 source file pins. All 41 table counts matched read-only SQLite. The source index loaded all 81,793 segments from verified files and the release raw text matched. No rebuild. The PR 51 comparison uses published counts (217,795 effective records, 5,029 candidates) versus 218,596 and 5,063 in the refresh. Neither snapshot has training-eligible examples. The decisions and evaluator code is unchanged across those pins.

|Unit|Count|
|---|---:|
|Candidate rows|5,063|
|Distinct problem identifiers|2,478|
|Rows without one leakage group|17|
|Provisional person–problem pairs with a group|4,496|
|Provisional person–family pairs|3,310|
|Families with multiple problems for the same person, counted per person|318|
|Exact-name holder role rows with a group|3,653|
|Distinct exact holder–problem pairs|3,455|
|Distinct exact holder–family pairs|2,416|
|Exact holder families / people / people with degree ≥8|837 / 292 / 54|
|Same three counts in nine-tractate screen after prior exclusions|194 / 112 / 16|
|Same three counts within the 87 sampled components|67 / 58 / 2|
|Paired reviewed families / names / names with degree ≥8|11 / 21 / 0|

Graph.json (lowercase filename) includes uncertain identities and speakers. Exact-name roles are still producer metadata. The 5,063 rows include 347 missing questions, 356 menus larger than four, 4,520 unknown empty conditions and 219 unextracted, 232 ambiguous or unresolved identities, 1,036 holder-or-speaker rows, 2,412 unknown transmissions, 379 present, 208 rejected and 13 retracted. These overlap. See funnel.json for complete stage and role distributions. Distinct wording never verifies competing conclusions. A recoverable reformulated problem with two named sides emerged in only a subset of the independent readings.

## Sampling limitations

The restrictions table and held Megillah scope were avoided by limiting to nine tractates and components containing only those tractates. Sanhedrin, Megillah, Avodah Zarah, Bava Batra, Chagigah, Tamid, Chullin, Menachot unit notes and other restriction-bearing tracts stayed outside scored work. No repair replay, admission, producer changes or evaluation override. The diagnostic audit includes aggregate metadata from all tracts.

The 43 old assessment references and 60 old review foci were mapped via source coordinates, expanded with context and direct occurrence neighbors. exposure.json records these and J1 including direct links. priority.json records every new context. A supplementary check of QUERY_EXAMPLES.md found three possible overlaps (5, 10, 25), none retained, and no J1 query overlap. The challenged proposal in 10 would also fail independently. review.json adds those public groups. This conservative screen does not guarantee detection of all semantic parallels or pretraining exposure.

87 is the exhausted **selected frame**, not a bound on the entire Bavli. The compact-window and named candidate filters plus nonoverlapping context substantially constrain yield. We chose them before source reading to permit two independent contextual readings. They made the five-block design impossible even with perfect acceptance. Do not infer impossibility for a larger or differently selected frame. The 320 limit was a ceiling. No post-reading expansion or model-guided replacement.

## Infeasibility certificate

Even allowing perfect sharing within blocks, 40 + 4 + 4 + 4 + 40 = 92 source families and 100 + 20 + 20 + 40 + 40 = 220 distinct observations are necessary. The reviewed graph falls short by at least 81 families and 195 observations. All 15 required personal scholars are missing at degree eight. Even assigning every observation to background leaves it 75 observations and 29 families short. A split optimizer cannot change those inequalities. No partitions or optional cohorts were created. This is a coverage result, with no estimate of history gain.
