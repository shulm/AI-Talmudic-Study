import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'research/bavli_integration_release_v2')
from test_admission import AdmissionTests
from admission import digest
results=[]
def probe(name,fn):
 f=AdmissionTests();f.setUp()
 try:
  fn(f);r=f.result();assert not r['core_admitted'] and not r['ml_eligible'] and not r['human_certified'];results.append({'name':name,'outcome':'REJECTED','errors':r['errors']})
 finally:f.doCleanups()
probe('wrong_source_pin',lambda f:f.receipt.update(source_sha256='wrong'))
probe('stale_snapshot',lambda f:f.receipt.update(snapshot_sha256='stale'))
probe('pending_context_not_policy_qualified',lambda f:f.ctx.update(pending_context_keys=['a']))
probe('claim_only_receipt',lambda f:setattr(f,'receipt',{'version':f.receipt['version'],'all_checks_passed':True}))
probe('unchecked_existing_source_record',lambda f:f.ctx.update(record_hashes={'record':'hash'},record_source_ids={'record':['s1']}))
def foreign(f):
 c=json.loads((f.root/f.receipt['comparisons'][0]['path']).read_bytes());c['record_checks']=[{'record_key':'foreign','record_sha256':'hash','finding_ids':[]}];f.receipt['comparisons'][0]=f.save('foreign',c)
probe('foreign_comparison_record',foreign)
def prereq(f):
 f.ctx['coverage']=[r for r in f.ctx['coverage'] if r['layer']=='reconciliation'];f.receipt['coverage_sha256']=digest(f.ctx['coverage'])
probe('reconciliation_without_prior_passes',prereq)
def wrongquote(f):
 b=f.receipt['comparisons'][0];c=json.loads((f.root/b['path']).read_bytes());c['omission_checks'][0]['source_spans'][0]['quote']='WRONG';f.receipt['comparisons'][0]=f.save('wrongquote',c)
probe('source_evidence_wrong_quote',wrongquote)
result={'scope':'Synthetic adversarial checks using implementer fixture, independently selected mutations; not real admission evidence','checks':results,'admission_code_sha256':hashlib.sha256(Path('research/bavli_integration_release_v2/admission.py').read_bytes()).hexdigest()}
Path('F:/Sefaria_QA/independent_admission_adversarial_20261130.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
