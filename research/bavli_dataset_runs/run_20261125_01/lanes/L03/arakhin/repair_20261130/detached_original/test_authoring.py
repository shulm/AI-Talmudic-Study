import unittest
from stage_aware_authoring import position_content

class AuthoringTests(unittest.TestCase):
    def args(self):
        return dict(claim_id='c',holder_candidates=['anonymous Gemara'],question_id=None,
            conditions=[],source_stage='initial hypothesis',voice='anonymous argument',
            initial_refs=['Arakhin3b:11'],disposition_refs=['Arakhin3b:12'],continuation_limit='',
            assertion_mode='rejected',local_status='Proposed exemption rejected by independent obligations in3b:12')
    def test_generic_and_enum_copy_fail(self):
        for status in ('asserted locally','source assertion; not independently reviewed','rejected'):
            values=self.args();values['local_status']=status
            with self.assertRaises(ValueError): position_content(**values)
    def test_disposition_or_honest_limit_required(self):
        values=self.args();values['disposition_refs']=[]
        with self.assertRaises(ValueError): position_content(**values)
        values['continuation_limit']='Continuation not yet reviewed; no final outcome claimed'
        _, decision=position_content(**values)
        self.assertTrue(decision['independent_review_required'])

if __name__=='__main__':unittest.main()
