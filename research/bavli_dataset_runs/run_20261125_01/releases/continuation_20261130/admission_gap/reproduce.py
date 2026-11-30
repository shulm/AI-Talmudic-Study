"""Synthetic-only old-pass/new-reject admission regression. No production writes."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    root = next(p for p in Path(__file__).resolve().parents if (p / 'research/bavli_integration_release_v2/admission.py').exists())
    old_path = root / 'research/bavli_integration_release_v2/admission.py'
    new_dir = root / 'research/bavli_integration_release_v2_1'
    sys.path.insert(0, str(new_dir))
    old = load('historical_admission20', old_path)
    fixture_module = load('new_admission21_fixture', new_dir / 'test_admission.py')
    fixture = fixture_module.AdmissionTests()
    fixture.records_found_tail = True
    fixture.setUp()
    try:
        positive = fixture.result()
        assert positive['core_admitted'] and positive['review']['planned'] == 1
        omission_ref = fixture.receipt['omission_evidence']
        ledger = json.loads((fixture.root / omission_ref['path']).read_bytes())
        removed = [r for r in ledger['cells'] if r['segment_id'] == 's2' and r['layer'] == 'reconciliation']
        assert len(removed) == 1
        ledger['cells'] = [r for r in ledger['cells'] if r not in removed]
        fixture.receipt['omission_evidence'] = fixture.save('omissions_missing_reconciliation', ledger)
        # Ensure the missing observation is not merely an unreferenced available file.
        for row in removed:
            ref = row['source_pass_evidence']
            (fixture.root / ref['path']).unlink()
            fixture.ctx['approved_evidence_sha256'].remove(ref['sha256'])
        new_result = fixture.result()
        assert not new_result['core_admitted']
        assert 'source omission-pass evidence incomplete' in str(new_result['errors'])

        # Express the same deficient candidate under the historical authority/version.
        # This is not reuse of an old adoption receipt for a new gateway.
        old_receipt = copy.deepcopy(fixture.receipt)
        old_receipt['version'] = old.VERSION
        old_receipt['compatibility'] = fixture.mutate(old_receipt['compatibility'], gateway_version=old.VERSION)
        old_context = copy.deepcopy(fixture.ctx)
        old_context['compatibility_sha256'] = old_receipt['compatibility']['sha256']
        old_result = old.validate_admission(old_receipt, old_context, fixture.root)
        assert old_result['core_admitted']
        result = dict(synthetic_only=True, actual_admissions_created=0,
                      source_coordinates=['s1', 's2'], sampled_review_coordinates=['s1'],
                      removed_source_observation=dict(segment_id='s2', layer='reconciliation', outcome='records_found'),
                      old_gateway_sha256=hashlib.sha256(old_path.read_bytes()).hexdigest(),
                      new_gateway_sha256=hashlib.sha256((new_dir / 'admission21.py').read_bytes()).hexdigest(),
                      reproducer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      old_pass=old_result, new_reject=new_result, new_positive_with_observation=positive,
                      limitation='Gateway fixture, not an actual production chain or scholarly admission; all evidence is explicitly synthetic.')
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    finally:
        fixture.doCleanups()


if __name__ == '__main__':
    main()
