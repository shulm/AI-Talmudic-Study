import copy
import json
from pathlib import Path
import tempfile
import unittest

import successor as s


class ExportTests(unittest.TestCase):
    def fixture(self):
        def record(key):
            return dict(corpus_key=key, job_id='j', snapshot_sha256='snap', record_sha256='hash',
                native_record_id=key, assembly_state='integrity_valid_partial_unqualified',
                record=dict(evidence=[dict(segment_id='seg')]))
        return {'tables/claims.jsonl': b''.join(s.encoded(record(k)) for k in ('a', 'b', 'c')),
                'source_coordinates.jsonl': s.encoded(dict(job_id='j', id='seg', ref='Ref 1')),
                'per_sugya/INDEX.json': s.encoded([dict(sugya_key=k, file=k+'.json') for k in ('x', 'y')]),
                'per_sugya/x.json': s.encoded(dict(sugya_key='x', job_id='j', contextual_record_keys=['a', 'b'])),
                'per_sugya/y.json': s.encoded(dict(sugya_key='y', job_id='j', contextual_record_keys=['a']))}

    def test_overlap_and_pending_do_not_add_coverage(self):
        active, pending, counts = s.accounting(self.fixture())
        self.assertEqual([x['corpus_key'] for x in pending], ['c'])
        self.assertEqual(counts['contextual_unique'], 2)
        self.assertEqual(counts['contextual_memberships'], 3)
        self.assertEqual(counts['coverage_credit_added'], 0)
        self.assertEqual(pending[0]['source_coordinates'][0]['ref'], 'Ref 1')

    def test_nonactive_context_rejected(self):
        files = self.fixture()
        files['per_sugya/x.json'] = s.encoded(dict(sugya_key='x', job_id='j', contextual_record_keys=['excluded']))
        with self.assertRaisesRegex(ValueError, 'Non-active'):
            s.accounting(files)

    def test_stale_closure_is_visible_not_inherited(self):
        record = dict(job_id='j', native_record_id='r', snapshot_sha256='new', record_sha256='newhash', assembly_state='integrity_valid_partial_unqualified')
        item = dict(restriction_id='f', finding_id='f', subject_type='producer_record', job_id='j', native_record_id='r',
            corpus_key='key', snapshot_sha256='old', record_sha256='oldhash', kind='bounded_correction_closure',
            blocks_core_admission=False, state='closed', rationale='bounded closure', evidence=[{}], scope={},
            chronology_exposure={}, adjudication_precedence={}, disposition='closed', task_consequence='none', originating_review_sha256='a')
        overlay = dict(format_version='2.0', base_output_manifest_sha256='base', scope='partial_evidence_only', restrictions=[item])
        result = s.restrictions(overlay, {'key': record}, 'base')[0]
        self.assertEqual(result['binding_state'], 'unmatched_or_stale')
        self.assertTrue(result['affected_admission_blocked'])

    def test_manifest_corruption_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'x').write_bytes(b'corrupt')
            (root/'OUTPUT_MANIFEST.json').write_bytes(s.encoded(dict(files=[dict(path='x', bytes=1, sha256=s.sha(b'x'))])))
            with self.assertRaisesRegex(ValueError, 'Artifact mismatch'):
                s.verified_files(root)

    def test_reader_subject_binds_evidence_without_becoming_producer_defect(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            node = dict(id='reader1', job_id='j', interpretation='preserved reader error')
            raw = s.encoded(dict(records=[node]))
            (root/'reading.json').write_bytes(raw)
            ref = dict(path='reading.json', sha256=s.sha(raw))
            entry = dict(subject_id='reader-subject', subject_type='reader_record', job_id='j', evidence=ref,
                         json_pointer='/records/0', subject_sha256=s.sha(s.encoded(node)))
            item = dict(restriction_id='R1', finding_id='R1', subject_type='reader_record', job_id='j', native_record_id='reader1',
                subject_id='reader-subject', subject_sha256=entry['subject_sha256'], kind='reader_error',
                blocks_core_admission=False, state='retained', rationale='Reader error, no producer defect inferred', evidence=[ref], scope={},
                chronology_exposure={}, adjudication_precedence={}, disposition='reader_restriction', task_consequence='Do not use erroneous reader label',
                originating_review_sha256=ref['sha256'])
            overlay = dict(format_version='2.0', base_output_manifest_sha256='base', scope='partial_evidence_only', restrictions=[item], subject_registry=[entry])
            registry = s.subject_registry(overlay, root, {'reading.json': ref['sha256']})
            result = s.restrictions(overlay, {}, 'base', registry)[0]
            self.assertEqual(result['binding_state'], 'exact')
            self.assertFalse(result['affected_admission_blocked'])
            self.assertEqual(result['kind'], 'reader_error')
            entry['subject_sha256'] = 'invented'
            with self.assertRaisesRegex(ValueError, 'content hash mismatch'):
                s.subject_registry(overlay, root, {'reading.json': ref['sha256']})

    def test_reader_registry_unbound_evidence_rejected(self):
        overlay = dict(subject_registry=[dict(subject_id='x', subject_type='reader_record', evidence=dict(path='x', sha256='fake'))])
        with self.assertRaisesRegex(ValueError, 'Unbound registered'):
            s.subject_registry(overlay, Path('.'), {})

    def test_frozen_577_omission(self):
        root = Path(__file__).resolve().parents[2] / 'research/bavli_dataset_runs/run_20261125_01/releases/assembled_20261129_01'
        if not root.exists():
            self.skipTest('Historical frozen release unavailable')
        manifest, raw, files = s.verified_files(root)
        self.assertEqual(s.sha(raw), '9596e1d8482586ab5c80bc37652954f3abcf503ecece222dd648ec451689a875')
        active, pending, counts = s.accounting(files)
        self.assertEqual(len(active), 98010)
        self.assertEqual(len(pending), 577)
        self.assertEqual(counts['contextual_unique'], 97433)


if __name__ == '__main__':
    unittest.main()
