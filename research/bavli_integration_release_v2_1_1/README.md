# Prospective admission 2.1.1

This additive, unadopted candidate hardens the 2.1 evidence gate. Earlier code,
production records, policies and frozen releases remain unchanged. A new
coordinator-pinned compatibility/adoption receipt is required before actual use.
No actual admission receipt or source observation is created here.

The [2.1 evidence contract](../bavli_integration_release_v2_1/README.md) applies
with receipt and compatibility version `prospective-admission-2.1.1` and these
additional requirements:

- Every completed `abstained_ambiguous` cell requires a source-pass observation,
  including unsampled cells outside the independent review plan.
- Every completed cell with empty or missing `record_ids` requires such evidence,
  regardless of its result label. This is fail-closed additional defense, not a
  replacement for schema validation and pinned-runner replay.
- An abstention requires a structured observation with disposition
  `retained_uncertainty`. At least one cited restriction must itself have
  disposition `retained_uncertainty` and `source_cells` containing the exact
  object `{"segment_id": "<id>", "layer": "<layer>"}`. The existing exact-snapshot,
  evidence-origin, authority-approved policy, consequence and restriction gates
  still apply. An arbitrary observation, unrelated uncertainty, or prose
  clearance cannot erase an unchanged native ambiguous result. If genuinely
  resolved, correct the production coverage through the native additive path.

The senior audit's producer-self-observer claim is not adopted as a defect.
A production reconciliation observer can be the producer. The established
contract explicitly separates full production evidence from independently
planned source-only reading and comparison. Approved evidence hashes are supplied
by the integrator, never copied from a claimant. This trust boundary still needs
real provenance verification; adding a self-asserted `observer_authority` string
would not establish independence. No new full independent census requirement is
introduced. Tests ensure producer observations cannot substitute for planned
independent comparison or bypass approved evidence inventory.

`admission211.py` is the gateway. `successor.py` imports it and emits format 2.1.1;
overlay and bundle formats remain 2.0. Write exports to a new output directory.
All prior limitations apply: mechanical validity does not prove scholarly truth,
and admission never grants ML eligibility or human certification.

Run:

```
python -X utf8 -m unittest discover -s research/bavli_integration_release_v2_1_1 -v
```

The synthetic regression suite isolates the senior report's combined probe.
Its original probe used census coverage, despite the report describing an
unsampled case. The new tests demonstrate the issue on an actual sampled plan
(one of two synthetic coordinates), test arbitrary and wrong-cell uncertainty,
and verify a valid policy-qualified producer-observation case with independent
planned review. Synthetic fixtures never count as real production or review.
