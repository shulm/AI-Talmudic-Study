# Read-only release diagnostics

These tools inspect the existing derived release format. They do not change
production files, repair judgments, admit tractates, or require original source
access. The synthetic fixture contains no real corpus records.

## 1. Inspect a frozen release

From a checkout or this package directory, replace the release path below with
the exact directory containing `tables/`, `per_sugya/`, and the three auxiliary
JSONL ledgers:

```sh
python tools/audit_release_views.py --release-root "PATH/TO/assembled_20261129_01"
```

The JSON result reports both differences between table keys and the contextual
sugya union, all missing keys, legitimate overlapping memberships, active versus
historical auxiliary counts, and missing active-table parents. Every inspected
input file has a SHA-256 and byte count. Output excludes quotations, titles,
propositions and raw records.

The original position query is deliberately fixed to claims classified as
`hypothetical`, `rejected`, or `challenged`, joined through `(job_id, claim_id)`,
and the exact position status strings `asserted locally` or
`source assertion; not independently reviewed`. An `unresolved` expansion is
reported separately. Candidates require source review; a query match is not an
automatic scholarly error judgment. No expected count such as 45 or 577 is
hardcoded, and those real-release counts were not reproduced in this workspace.

Exit 0 means the diagnostic completed, including when it reports omissions or
historical rows. It is not a passing admission verdict. Malformed or unsupported
input, duplicate object keys or corpus identities, inconsistent view inventory,
and unsafe index paths fail explicitly with exit 2. The supported table format
uses nested `wrapper["record"]["content"]` and canonical JSON-tuple corpus keys.

## 2. Probe the production validator

```sh
python tools/probe_reconciliation_prerequisites.py --runner "PATH/TO/research/bavli_production_v1/runner.py"
```

The selected runner is executable local code and must be the trusted version
being audited. The probe imports it with bytecode writes disabled and calls only
`empty()` and `validate_apply()` with synthetic data. Its sibling `schema.json`
and the runner's installed dependencies must be available. The output binds the
runner and schema hashes separately.

`ACCEPTED_WITHOUT_PREREQUISITES` means that this validator accepted completed
reconciliation without any prerequisite coverage. It does not establish a real
corpus violation. `REJECTED_INSPECT_REASON` requires checking the rejection
reason; rejection for an unrelated schema incompatibility is not evidence that
the prerequisite invariant was fixed. Import or setup errors exit 2.

## 3. Run the small synthetic check

```sh
python tools/check_synthetic_release_fixture.py
```

Four checks cover nested records and same claim IDs in different jobs, both
export set differences, legitimate overlap, separate unresolved counts,
historical auxiliary rows, unchanged input bytes, deterministic output,
duplicate-key/identity rejection, and unsafe index-path rejection. Temporary
fixture files are removed when the checks finish.

All outputs are diagnostic evidence. Original source review, exact-version
restriction handling and the release admission policy remain separate gates.
