# Parallel Production & Verification Dispatch Plan (Non-Overlapping)

Baseline: `UNIFIED_37_LEDGER.json` (`2026-12-17`).  
Total Bavli segments: **81,793** | Canonical (ledger52): **12,756** | Git Provisional: **34,532** | Local-Only Uncommitted: **7,095** | Remaining Unproduced: **27,410** (`4,133` Sanhedrin HELD + **23,277** eligible).

## 1. Strict Non-Overlapping Ownership Rules

- **NEVER touch active Codex C3** (`codex/bavli-provisional-c3`, PR #40: `Yoma` / `Chullin`) or local `C4_luna`/`C5_luna` directories while their owning writer is active.
- **NEVER touch `HELD` tractate**: `Sanhedrin` (`4,133` remaining) stays parked until explicit owner clearance.
- **One writer per tractate, isolated worktree per role**: Producers (`Agent A`) never edit verification/audit artifacts; Verifiers (`Agent B/E`) never edit producer batches.
- **Freeze `FAST V2` compact IR (`c1_chunks` / `codex_fv2`)** as the sole new-production format (use strict `c_check.py` closed relation vocabulary so `unlinked_non_open_questions` stays `0`).

## 2. Five-Role Parallel Architecture

| Role | Scope / Assignment | Worktree / Output Target | Model Tier |
|---|---|---|---|
| **Agent A1 (Producer — C1)** | Finish `Bava Kamma` (`1,698` remaining; accept `c070`, `c072` first) | `provisional/masechtot-c1` (PR #36) | Standard/Sonnet |
| **Agent A2 (Producer — C2)** | Finish `Berakhot` (`1,527` remaining; accept `Berakhot_017`), then `Zevachim` (`3,023`) | `codex/bavli-provisional-c2` (PR #38) | Standard/Sonnet |
| **Agent A3 (Producer — G2)** | Finish `Pesachim` (`2,880` remaining; accept `Pesachim_015..017`) | `codex/bavli-provisional-g2` (PR #39) | Standard/Sonnet |
| **Agent A4 (Producer — X1)** | Finish `Shabbat` (`3,333` remaining; accept `Shabbat_019`), reconcile `Horayot` (`110`) | `codex/bavli-provisional-x1` (PR #35) | Standard/Sonnet |
| **Agent A5 (Producer — X2)** | Finish `Menachot` (`1,057` remaining; accept `Menachot_074..075`), then `Niddah` (`2,450`) & `Megillah` (`793`) | `codex/bavli-provisional-x2` (PR #37) | Standard/Sonnet |
| **Agent A6 (Active Codex — C3)** | *Already active externally*: `Yoma` (`2,081` remaining) + `Chullin` (`4,225`) | `codex/bavli-provisional-c3` (PR #40) | External Codex |
| **Agent A7 (C4/C5 Publisher)** | Package & push verified `C4_luna` (`5,661` coords: `Bava Batra`, `Avodah Zarah`, `Nedarim`, `Taanit` + `60` FAST V2 Taanit pilot) & `C5_luna` (`Sotah` `1,374`) into a clean `provisional/masechtot-c4-c5` branch (only after owner confirms `C4_luna`/`C5_luna` idle) | New isolated branch from `f6d358264c` | Light/Scripted |
| **Agent B (Source Verifier)** | Independent source-first verification of the **11 eligible-complete Gemini tractates** (PRs #41–#44: `G1`, `G3`, `G4`, `G5`) + `Beitzah`, `Meilah`, `Sukkah`, `Makkot`, `Moed Katan`, `Shevuot`, `Temurah` (18 complete provisional tractates total) | Isolated `review/` branch (never producer branch) | High Reasoning |
| **Agent C (Schema & Gatekeeper)** | Run `fast_incremental_validator.py` on every PR update; enforce `0` canonical overlap, `0` cross-branch collisions, `0` Steinsaltz prose leakage, `0` unlinked questions | `research/bavli_unified_audit_v1` | Deterministic Python (zero LLM cost) |
| **Agent D (Scholar Registry)** | Re-run `build_scholar_registry.py` after each wave; curate orthographic synonym table (`2,977` raw strings → reviewed canonical scholar IDs) & cross-tractate parallel sugya clustering | `research/bavli_unified_audit_v1` | Python + targeted LLM review |
| **Agent E (Quality Auditor)** | Stratified blind source-first audits (`30–60` coords per wave, targeting `רבה/רבא`, `איפוך`, `לא פליגי`, `חד אמר`, transmission chains) | `INDEPENDENT_QUALITY_AUDIT.*` | High Reasoning (read-only) |

## 3. Immediate Low-Cost Cleanups Before Next Wave

1. Run `acc.sh` / `hx.py accept` on the **9 finished inbox batches** sitting locally (`c070`, `c072`, `Berakhot_017`, `Pesachim_015..017`, `Shabbat_019`, `Menachot_074..075`) — **zero LLM API cost**.
2. Refresh PR #35–#39 titles/descriptions so GitHub reflects actual branch coverage (`Bava Kamma` `2,212`, `Menachot` `2,186`, `Pesachim` `403`, `Berakhot` `364`, `Shabbat` `326`).
3. Reconcile the four `20`-coordinate held blocks (`Arakhin` `8a:14–9a:2`, `Bekhorot` `18a:11–18b:15`, `Avodah Zarah` `8b:7–9a:7`, `Sotah` `8a:7–8b:12`) and `Taanit` `28a:10–28b:11` / `Horayot` `11a:20–12b:1` with their ledger52 owners before opening any final gap batches.
