import unittest,copy
from compact import validate,LAYERS
class Checks(unittest.TestCase):
 def setUp(self):
  self.p={'source_sha256':'test','core':[{'id':'s','text':'abc abc xyz'}],'context':[]};a={'id':'a','kind':'claim','text':'test','origin':'source_explicit','status':'asserted','roles':[],'conditions':[],'evidence':[{'source_id':'s','quote':'xyz'}]};self.i={'source_sha256':'test','units':[{'id':'u','source_ids':['s'],'title_he':'כותרת','summary_he':'תקציר','source_read':True,'atoms':[a],'passes':{l:{'state':'completed','result':'none_found_after_pass','rationale':'Explicit author decision','atoms':[]} for l in LAYERS}}]}
 def test_ambiguous(self):
  self.i['units'][0]['atoms'][0]['evidence'][0]['quote']='abc'
  with self.assertRaisesRegex(ValueError,'ambiguous'):validate(self.i,self.p)
 def test_dangling(self):
  self.i['units'][0]['atoms'][0]['relations']=[{'type':'supports','target':'missing'}]
  with self.assertRaisesRegex(ValueError,'dangling'):validate(self.i,self.p)
 def test_empty_completed(self):
  self.i['units'][0]['passes']['claims']['result']='records_found'
  with self.assertRaisesRegex(ValueError,'empty declared'):validate(self.i,self.p)
 def test_success_and_unqualified(self):
  x=validate(self.i,self.p);self.assertFalse(x['C']['qualified']);self.assertEqual(x['B']['atoms'][0]['evidence'][0]['start_char'],8)
if __name__=='__main__':unittest.main()
