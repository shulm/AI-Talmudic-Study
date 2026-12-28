# Reference pilot 52, frozen draw v1

Coordinator document. Do not send this document, the Git checkout, manifest or coordinator directory to reviewers. A case is a source window around **one focal coordinate**. It can contain zero, one or several problems. The focal coordinate defines the counting target. Read adjacent material to explain its boundaries, qualifications and continuations. Never interpret the five displayed coordinates as a complete sugya by default.

## Replay and separation

From the package directory in PowerShell, choose a fresh private path outside Git.

```powershell
$env:BAVLI_REFERENCE_DB = 'F:/Talmud_Workspace/releases/bavli_research_dataset_v1/bavli_v1.sqlite'
python reference/sample.py $env:BAVLI_REFERENCE_DB F:/Talmud_Workspace/ref52_new
python -m pytest -q tests/test_sampling52.py
```

The actual packet root is `F:/Talmud_Workspace/ref52`. The reader directories `A` and `B` are byte-identical at generation. Send only the assigned directory, using a separate input mount for each reader where available. File separation is logical, not an operating-system access control. Read only release `bavli_v1_eefbbe8b40e2` via SQLite URI mode=ro, check its full content identifier and compare every generated file digest against [the manifest](sample_manifest.json). The saved source file hashes are release pins. Each raw cell is checked against its stored text SHA-256. No source text or private packet belongs in Git.

- `cases.json` contains neutral IDs, focal refs, edition, source file SHA-256 and the five ordered plain source cells. The two preceding and two following cells respect tractate boundaries and cross amud boundaries. `source.json` maps refs to plain text out to ±30 cells per focus. `raw.json` preserves original markup and per-cell hashes. Request additional source-only context if necessary and record any limitation.
- `blank.json` contains empty string fields and template statement and relation rows. Replace templates with as many supported statements and links as necessary, or empty arrays. Statements have local IDs, verbatim evidence and distinct roles. Relations use local source and target IDs in the asserted direction. Preserve ambiguity. Do not infer a debate from proximity or identify an unnamed view from order.
- Private `coordinator/frame.json` contains every eligible row in each final frame. `map.json` adds selection probability, neutral IDs, core occurrences and every effective record directly citing each focus. `production.json` supplies their records, payloads, evidence, incident effective relations, roles, conditions, transmissions and relevant occurrence metadata, decision candidates, flags, queue entries and proposed corrections. Look up further endpoints or neighboring records in the frozen database when needed. An empty direct citation list does not establish omission.
- `coordinator/incident_weak.json` holds the lexical candidates for local follow-up. Keep all coordinator data concealed until both independent readings are locked.

## Conditional sampling design

Seed `issue52-source-windows-v1`. Before each draw, greedily retain nonoverlapping five-cell windows and disallow reuse of any leakage or strong text-reuse component among occurrences touching their core cells. Checks use every occurrence with a core span intersecting the window. Additional reader-requested or expanded context is not a new sampled case. It can overlap. Choose the first k rows by ascending SHA-256 of the UTF-8 string `seed/draw/stratum/segment_id`. Independently order displayed cases by `seed/blind/segment_id`. No replacements. Each probability below is k/N conditional on its exact frame, using hash ranking as the pseudo-random permutation. Windows pruned from that frame were not eligible. None of these numbers are corpus-wide inclusion probabilities.

1. Draw three per risk stratum in the listed order. Exclude only **selected** windows and clusters from subsequent risk frames. Boundary uses the open edge of occurrences queued for an edge pass without relations, preferring left if both edges open. Other risk strata target the queued effective record's first evidence segment. Argument status uses the constructed-view queue. Conditions and attribution/transmission split the transmission-marker queue according to whether conditions were recorded. These are reasons to inspect a case, without assuming error.
2. Draw six per family from represented primary occurrences with positive core size, using the first core coordinate. Exclude selected risk windows. Family frames are made mutually disjoint in the listed order, reserving all retained windows and components even if not drawn. This is a sample of eligible unit starts, not an estimate for the entirety of every unit.
3. Draw twelve controls from the source inventory. Exclude selected windows and components and any window with core overlap with a decision-candidate occurrence. Control ordering for pruning uses SHA-256 of `seed/prune/` plus the Python tuple representation of `(None, segment_id, None)`. A separate test checks all displayed control refs against candidate references. Three control foci lie outside current artifact coverage. None are presumed negative. The Sanhedrin control is reading-only and does not authorize expansion.

|Stratum in order|Conditional fraction|
|---|---:|
|Boundary|3/12|
|Argument status|3/11|
|Conditions|3/83|
|Attribution/transmission|3/400|
|Canonical|6/521|
|C1 compact|6/212|
|Gemini JSONL|6/289|
|Codex FV2|6/727|
|Recovered C4/C5|6/580|
|Recovered waves|6/398|
|Outside candidates|12/4557|

**Replay disclosure.** The first implementation's pruning order for SQL rows inadvertently depended on the process-specific representation of sqlite3.Row. The first attempted fresh replay changed the eligibility frames and was discarded. No sampled case was replaced. The archived original frame was retained, including its pre-draw order. The published manifest freezes its accepted SQL rows by queue ID plus occurrence ID, or occurrence ID for family frames. Replay gives those IDs priority, then deterministically checks remaining candidates for any additional eligible rows. The draw itself always used only stable segment IDs and seed. Replay verifies the complete original frame, selection map and original blank and plain-source packet bytes, then the added raw cells and private exports. The seed alone does not reconstruct the original frame.

## Exposure and interpretation

|Group|Cases|Tractates|Effective records citing focus|Foci without direct citation|
|---|---:|---:|---:|---:|
|Probability|36|17|146|3|
|Risk|12|6|71|0|
|Control|12|9|45|4|

The 262 records are distinct. Local citation density, selection for risk and unsampled neighboring statements all limit claims about detection or completeness. Do not pool group results as corpus precision or recall.

Of 203 weak lexical links incident on occurrences intersecting the sampled windows, 74 cross frozen splits. Seven have both endpoint occurrences touching the same sampled case. None connect two different sampled cases under this definition. A bounded source check of those seven found repeated wording in different contexts. In particular W054 compares two versions of a delayed divorce condition where the word מעכשיו changes the analysis (Avodah Zarah 37a:5 and 37a:8). W058 repeats a verse in distinct astronomical arguments (Berakhot 58b:15 and 59a:3). Both are cross-split candidates. W045 repeats a rule then qualifies it, W010 repeats a coercion clause in a challenge, W021 has a shared attribution formula for different Leviathan teachings, W034 reprises a claim on mistaken consecration, and W051 reuses an animal-birth clause in a different question. These observations do not certify parallel identity. Other incident links remain candidates for semantic assessment before benchmark use. No split, admission, exposure or training authorization changes here.
