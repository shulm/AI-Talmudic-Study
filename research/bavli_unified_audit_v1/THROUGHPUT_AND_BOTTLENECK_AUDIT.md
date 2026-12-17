# Throughput & Bottleneck Audit (2026-12-17)

## 1. Root-Cause Bottlenecks Observed in Production

Inspection of the 27 local worktrees, 45 remote branches, `bavli_c_work/`, `C4_luna/`, `C5_luna/`, and `unified_validator.py` timings identifies **seven concrete throughput bottlenecks**:

1. **Four Incompatible Provisional Schemas (`4x` adapter & QA tax)**:
   - `G1/G3/G4/G5` use flat `jsonl_v1` (`questions/claims/positions/relations/uncertainties`, where 651 `uncertainties` use `description` instead of `text`).
   - `C1` uses `chunks/*.json` (`c_check.py`).
   - `C2/C3/G2/X1/X2` use `Tractate_NNN/output/{compact_ir.json,atoms.json,manifest.json}` (`compact.py` + `hx.py`), producing `120` strict (`89` extended) `unlinked_non_open_questions` because Codex producers used custom verb prefixes (`answers_initially`, `answers_finally`, `proposed_answer`).
   - `C4_luna`/`C5_luna` use `NNN.json` lists (`['first', 'last', 'title', 'summary', 'atoms']`) completely detached from GitHub.
   - **Impact**: Every cross-tractate tool or auditor had to re-learn or rewrite per-lane parsing, delaying GitHub PR creation (`G1/G3/G4/G5` sat unlinked without PRs for days) and stalling `C4/C5` (`7,035` local coords unpublished).

2. **Cold Full-Tractate Source Re-Parsing & Re-Validation**:
   - Builders and validators (`hx.py`, `publish_checkpoint.py`, `unified_validator.py` v1.0) repeatedly read and SHA-256 hashed entire `Wikisource Talmud Bavli.json` + `Steinsaltz` JSONs on every batch acceptance and full-tractate check.
   - **Measured benchmark (`fast_incremental_validator.py --benchmark` across all 438 batches / 50,646 records)**:
     - **Cold uncached run**: `17.7606s` wall / `15.0938s` CPU (`438` cache misses).
     - **Warm hash-cached run (with lazy source/Steinsaltz loading on cache miss only)**: `9.6299s` wall / `4.7031s` CPU (`438` cache hits, `0` misses) — a **3.21x CPU speedup** and **1.84x wall speedup**.
     - Remaining warm cost (`~4.7s` CPU) comes from re-scanning `1,690` uncommitted `C4_luna`/`C5_luna` files and spawning `10` `git rev-parse HEAD` subprocesses. Skipping uncommitted directory scans during routine batch validation reduces warm check latency below ~2s.

3. **Unaccepted Inbox Backlog & Fragmented Handoffs**:
   - **9 finished batches** sit unaccepted in `F:/Talmud_Workspace/bavli_c_work/*/inbox`: `C1-BAVA-KAMMA` (`c070`, `c072`), `HC2B` (`Berakhot_017`), `HG2P` (`Pesachim_015`, `Pesachim_016`, `Pesachim_017`), `HX1S` (`Shabbat_019`), `HX2` (`Menachot_074`, `Menachot_075`).
   - Meanwhile, PRs #35–#39 titles/bodies lag behind actual branch heads (e.g., PR #36 body states Bava Kamma has `0` coords while the branch holds `2,212` coords).

4. **Context & Prompt Bloat vs. Compact Source Packets**:
   - While `bavli_c_work/*/prompt_*.txt` control files are concise (`2.1–2.5 KB`), producers repeatedly load multi-megabyte full-tractate `library.sqlite` or full commentary context rather than pre-sliced per-amud source+commentary windows (`~3,200` chars/batch), burning model quota (`Claude` usage limits hit Dec 8, 10, 13; `Codex` quota exhausted Dec 9–13).

5. **Over-Heavy Canonical Admission Ceremony Before Provisional Completion**:
   - Ledger52 (`12,756` coords, `0/37` admitted) required 8 independent pass files + multi-cycle preflight/comparison wrappers per 20-coordinate block (`~110` directories in `F:/Sefaria_QA`), producing `<16%` coverage in weeks, whereas the `FAST V2` compact provisional wave produced **34,532 Git coords + 7,095 local coords = 41,627 coords** in ~10 days. Separating **fast provisional extraction** from **independent multi-tractate audit & admission** resolved the primary throughput bottleneck, provided provisional status (`ml_eligible=false`) is strictly enforced.

6. **Redundant Full-Repo / Multi-Worktree Scans**:
   - `27` active worktrees + `2` separate repo clones (`C:/Users/David/...` and `F:/Talmud_Workspace/repos/...`) exist simultaneously on disk, causing agents to re-discover paths or risk colliding on shared files.

7. **Inefficient Model Allocation**:
   - Running frontier reasoning models on routine mechanical tasks (JSON schema checking, `hx.py accept`, hash manifest verification, PR table generation) wastes reasoning quota that should be reserved exclusively for ambiguous sugyot, `איפוך`/retraction judgment, and independent quality auditing.

## 2. Implemented Improvements in This PR

1. **Unified Cross-Branch Schema Adapter (`corpus_loader.py`)**: Single read-only interface normalizing `jsonl_v1`, `c1_chunks`, and `codex_fv2` without touching producer branches.
2. **Incremental Hash-Cached Validator (`fast_incremental_validator.py`)**: Skips unchanged batches AND lazy-loads Sefaria/Steinsaltz source indices only on cache misses (**3.21x CPU speedup** verified).
3. **Shingled Steinsaltz Anti-Leakage Index (`unified_validator.py`)**: Replaces `O(atoms × Steinsaltz_segments)` nested scans with an `O(1)` 50-char shingle lookup after stripping `<b>`/`<strong>` Bavli lemma tags, eliminating false positives on Gemara quotes while catching any copied CC-BY-NC prose.
4. **Centralized 37-Tractate Ledger (`UNIFIED_37_LEDGER.json`)**: Single source of truth reconciling ledger52 canonical counts, Git provisional counts, local-only counts, and active PRs.
