AI TALMUDIC STUDY — CONTINUATION AFTER THE NOVEMBER 30 AUDIT

Purpose: give the existing lead a concrete repair-and-completion assignment while preserving the current Bavli run, its accepted work, and all frozen releases.

Start with 01_CONTINUATION_LEAD_AGENT.txt. It is a complete handoff for the existing global lead. The original six-lane allocation still applies; these instructions do not create a second coordinator.

EVIDENCE_SNAPSHOT.json separates facts checked against published artifacts, user-confirmed audit findings, and items that still require the source host. It includes immutable source links and file hashes.

tools/audit_release_views.py is a read-only diagnostic for the current frozen release format. It checks reverse per-sugya accounting, reports active/history status in auxiliary ledgers, and runs the corrected nested-record status query. Candidate matches are not scholarly verdicts.

tools/probe_reconciliation_prerequisites.py is a source-independent in-memory probe of the published runner. It demonstrates the missing prerequisite invariant without changing any job or corpus.

VALIDATION.json states which checks were run here. The complete 37-job production replay and the 577/45 actual-data queries were NOT run in this workspace. Original source files and the user's Windows job store are not included.

This package is a continuation specification and diagnostic aid. No production corrections, admissions, hold changes, PR updates, or new release were performed in preparing it.

Prepared 2026-11-30. Repository: https://github.com/shulm/AI-Talmudic-Study
