import sys,json,hashlib,pathlib,copy
root=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');code=root/'research/bavli_integration_release_v2_1_1';sys.path.insert(0,str(code));import test_abstention as ta;import admission211 as g;import successor as s
out=pathlib.Path('F:/Sefaria_QA/gate_audit_20261201/independent');tests=[]
def run(name,change=None,expected=False):
 t=ta.AbstentionTests();f=t.fixture(uncertain=True)
 try:
  if change:change(f)
  r=f.result();assert r['core_admitted']==expected,(name,r)
  tests.append(dict(name=name,result=r))
 finally:t.doCleanups()
def restriction(f,field,value):
 f.ctx['restrictions'][0][field]=value
 f.receipt['restrictions']=f.save('ind_restr',dict(kind='applicable_restrictions',snapshot_sha256=f.ctx['snapshot_sha256'],entries=f.ctx['restrictions']))
 f.ctx['restrictions_sha256']=f.receipt['restrictions']['sha256']
 f.receipt['comparisons']=[f.mutate(ref,findings_sha256=f.ctx['restrictions_sha256']) for ref in f.receipt['comparisons']]
 if field=='disposition':
  policy=json.loads((f.root/f.receipt['policy']['path']).read_bytes());policy['permitted_restrictions']['uncertain_claim']['disposition']=value;f.receipt['policy']=f.save('ind_policy',policy);f.ctx['policy_sha256']=f.receipt['policy']['sha256']
run('qualified_producer_observation_with_independent_sample',expected=True)
run('wrong_layer_uncertainty',lambda f:restriction(f,'source_cells',[dict(segment_id='s2',layer='positions')]))
run('missing_source_cells',lambda f:restriction(f,'source_cells',[]))
run('restriction_disposition_not_retained',lambda f:restriction(f,'disposition','other_qualification'))
run('stale_restriction_snapshot',lambda f:restriction(f,'snapshot_sha256','stale'))
run('missing_independent_reading',lambda f:f.receipt.update(readings=[]))
run('missing_independent_comparison',lambda f:f.receipt.update(comparisons=[]))
run('unapproved_restriction_origin',lambda f:restriction(f,'origin_sha256','unapproved'))
(out/'ADVERSARIAL.json').write_text(json.dumps(tests,indent=2)+'\n',encoding='utf8')
smoke=json.loads(pathlib.Path('F:/Sefaria_QA/gate_audit_20261201/REAL_SMOKE.json').read_text(encoding='utf-8-sig'));base=pathlib.Path(smoke['base']);mraw=(base/'OUTPUT_MANIFEST.json').read_bytes();m=json.loads(mraw);m,mraw,files=s.verified_files(base);a,p,counts=s.accounting(files);jobs={x['job_id']:x for x in json.loads(files['coverage_matrix.json'])};coords=s.rows(files['source_coordinates.jsonl']);admissions,bh=s.admission_bundle(None,None,m,hashlib.sha256(mraw).hexdigest(),jobs,coords,a,p,[],{})
assert admissions==[] and bh is None;assert counts==smoke['counts'];assert len(jobs)==37
result=dict(status='PASS_INDEPENDENT_REAL_ADAPTER_NO_BUNDLE',base_manifest_sha256=hashlib.sha256(mraw).hexdigest(),physical_listed_files=len(m['files']),jobs=len(jobs),counts=counts,actual_admissions=0,scope='Hash verified listed frozen artifacts, actual accounting and no-bundle adapter path; not a full successor build or actual positive admission.')
(out/'REAL_ADAPTER.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));print('8 independent cases passed')

