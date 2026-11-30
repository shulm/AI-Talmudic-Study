# Prospective admission 2.1

This additive version closes the admission 2.0 reconciliation-evidence gap.
All published v2 files and earlier releases remain unchanged. Adoption requires
a new authority-pinned compatibility receipt; no actual admission is supplied.
The v2 coordinate prerequisite check remains valid. This version changes the
evidence required for admission, not historical replay or production ownership.

`admission21.py` requires source-pass observations for **every completed
reconciliation cell**, regardless of outcome, plus every other completed
`none_found_after_pass` or `not_applicable` cell. It preserves the independently
declared sampled or census review plan; full production reconciliation evidence
does not imply or require full independent census review.

The prior [admission interface](../bavli_integration_release_v2/ADMISSION.md)
otherwise applies, with these additions:

- Receipt and compatibility gateway version: `prospective-admission-2.1`.
- Trusted context `proposal_refs`: ordered `{path, sha256}` references to all
  native proposals in the frozen snapshot. The adapter verifies this exact list
  against `snapshot.proposals`. The gate verifies hashes against approved
  evidence, reconstructs each latest coverage cell from proposal coverage plus
  proposal execution, and compares it to frozen coverage. It does not replace
  pinned-runner full replay; the integrator must still verify that chain.
- Every source-pass observation binds `source_sha256`, `snapshot_sha256`,
  `proposal_sha256` of the last proposal writing that cell, and
  `coverage_cell_sha256` using `admission21.digest` on the full frozen cell.
- `observations` is a nonempty structured finding list. Each entry has an
  observation ID, exact source spans, feature classification, assessment,
  disposition, and exact record hashes. Represented/corrected findings require
  records; retained uncertainty requires IDs in the restriction ledger. A free
  coverage rationale or `observed_features` string alone cannot substitute.
- `pass_disposition` must explicitly state completion without additional
  omission or completion with supported uncertainty. Outstanding omissions are
  not accepted as completed evidence.
- Reconciliation additionally lists all seven `checked_layers` and exact
  `checked_record_hashes` for all active records overlapping that coordinate.

The checker proves mechanical bindings and evidence shape, **not semantic truth**.
An authority still must verify that observations describe an actual source pass,
contain substantive findings, and preserve unresolved limitations. Merely placing
plausible prose in an approved artifact cannot establish scholarly correctness.
No production evidence was invented to satisfy this gate. Synthetic fixtures are
explicitly marked and must never be credited to real work.

`successor.py` is a new entry point importing this gateway and emitting format
2.1. It retains the existing overlay/bundle format 2.0, with new context proposal
bindings. Run it only into a new directory; never overwrite frozen releases.
Default admissions, ML eligibility and human certification remain zero/false.

```
python -X utf8 -m unittest discover -s research/bavli_integration_release_v2_1 -v
python -X utf8 research/bavli_integration_release_v2_1/successor.py --base <frozen-v1-release> --overlay <overlay> --output <new-directory>
```

The additive audit reproducer under the run's
`releases/continuation_20261130/admission_gap/` demonstrates that the same
synthetic sampled-review case with a missing records-found reconciliation
observation passes v2 but is rejected by v2.1. It also shows the repaired
real-shaped synthetic fixture can pass without expanding the sampled review.
