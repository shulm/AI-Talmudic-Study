import pathlib,sys,json,runpy,io,contextlib,copy
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent;args=list(sys.argv);sys.argv=[str(O/'recheck_038.py'),'--verify-only']
with contextlib.redirect_stdout(io.StringIO()):g=runpy.run_path(str(O/'recheck_038.py'))
sys.argv=args
D=g['D'];m=g['m'];S=g['S'];meta=g['meta'];prior=g['new'];sha=g['sha'];read=g['read'];save=g['save'];core=g['core'];deps=g['deps']
pins={'REPAIR_PROPOSAL_039.json':'cebf7312b6f0850170c05336afae19b1e6e685f2a866dd307aefd84451c9c606','DETACHED_SNAPSHOT_039.json':'e1262fdd4b215400f81d6c4771118d1ebfe72851c1e58d07b5eb6c6a0579327e','RECEIPT_039.json':'3910bd9f2b2efcdfd06f6592e4be2922391d56aba8085c23ac857c52d2888495','FREEZE_039.json':'b269fc0272fb907473afec902abba09d9d4dfdd6c8a6229f09d58e7a86a2e938'}
for n,h in pins.items():assert sha((D/n).read_bytes())==h,n
for n,h in read(D/'FREEZE_039.json')['files'].items():assert sha((D/n).read_bytes())==h,n
p=read(D/'REPAIR_PROPOSAL_039.json');receipt=read(D/'RECEIPT_039.json');new=m.validate_apply(prior,p,S,meta);new['proposals']=prior['proposals']+[sha(m.encoded(p))]
assert m.encoded(new)==(D/'DETACHED_SNAPSHOT_039.json').read_bytes()
old={r['id']:r for r in prior['records']};allnew={r['id']:r for r in new['records']};active={i:r for i,r in allnew.items() if r['release_state']=='valid'}
mapping={r['supersedes']:r['id'] for r in p['records']};assert len(mapping)==29 and len(p['records'])==29 and mapping==receipt['mapping']
assert set(mapping)==set(g['nf']['reverse_dependency_ids'])
changes=[]
for r in p['records']:
 before=old[r['supersedes']];expected=copy.deepcopy(before)
 expected['links']=[mapping.get(i,i) for i in expected['links']]
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  if isinstance(expected['content'].get(k),str):expected['content'][k]=mapping.get(expected['content'][k],expected['content'][k])
 if r['layer']=='utterances':
  assert before['content']['textual_voice']=='בית שמאי — quoted collective argument'
  expected['content']['textual_voice']='בית שמאי';expected['content']['discourse_role']+='; quoted collective argument'
  changes.append(dict(old_id=before['id'],new_id=r['id'],old_content=before['content'],new_content=r['content'],evidence=r['evidence']))
 for k in ['layer','content','links','evidence','origin','uncertainty']:assert r[k]==expected[k],(r['id'],k)
assert len(changes)==6
for i,r in old.items():
 if i not in mapping:assert allnew[i]==r,i
 else:assert allnew[i]['release_state']!='valid' and allnew[i]['content']==r['content'] and allnew[i]['evidence']==r['evidence']
effective={i:r for i,r in active.items() if any(e['segment_id'] in core for e in r['evidence'])}
for i,r in effective.items():
 assert deps(r)<=active.keys() and not deps(r)&mapping.keys(),i
 c=r['content']
 if r['layer']=='attributions':assert c['scope'] in r['links'] and active[c['scope']]['layer']=='utterances'
 if r['layer']=='positions':assert c['claim_id'] in r['links'] and active[c['claim_id']]['layer']=='claims'
 if r['layer']=='edges':assert {c['source_id'],c['target_id']}<=set(r['links'])
 for e in r['evidence']:assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
assert len(p['coverage'])==160 and {(c['segment_id'],c['layer']) for c in p['coverage']}=={(c['segment_id'],c['layer']) for c in g['p']['coverage']}
for c in p['coverage']:
 wanted={i for i,r in active.items() if (c['layer']=='reconciliation' or r['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in r['evidence'])};assert set(c['record_ids'])==wanted
assert m.report(new,S)['completed_by_layer']==m.report(prior,S)['completed_by_layer']
assert new['open_tails']==prior['open_tails']
baseg=g['g'];canonical=m.current(baseg['J']);assert sha(m.encoded(canonical))==baseg['A']['base_snapshot_sha256']
result=dict(status='N03801_CLOSED_EXACT_VERSION_BOUNDED_RECHECK',mechanical_status='PASS',semantic_scope='Six identity fields and exact29-record reverse dependency closure only; no whole-window re-admission',agent='/root/bb_capacity_comparator_20261203',identity_changes=changes,mapping=mapping,replacements=29,additions=0,source_sha256=meta['source_sha256'],input_hashes=pins,prior_recheck_freeze_sha256=sha((O/'RECHECK_FREEZE_038.json').read_bytes()),judgment='All six textual_voice fields are now exactly בית שמאי. Editorial description is in discourse_role; the supported collective candidates and inherited speaker scope remain. N03801 is closed for these exact039 bytes. All other fields change only by necessary identifier remapping.',native_replay='Actual317base+037+038+039 reproduces exact039snapshot bytes; earlier038 failure and original comparison remain immutable.',candidate_sha256=sha(m.encoded(new)),candidate_completed_each_layer=337,canonical_completed_each_layer=317,core_count=20,core_cells=160,new_coverage_credit=0,checks=['Pinnedfreeze members','Exact29record reverseclosure no additions','Six intended identity/discourse edits only','Unchanged evidence conditions uncertainties and relation endpoints','Effective20core typed scopes and links','Bidirectional160cell coverage','Native quote/partition/open-tail checks','Canonical317base unchanged'],preserved_findings=['R01','R02','R03','R04','S01','S02 reader side','G01','G02'],preserved_producer_dispositions=g['judgments'],limitations=['No exhaustive semantic re-review or admission.','Inherited historical prose attribution scope outside bounded window unchanged.','Source uncertainty, reader errors and nested case-voice interpretation preserved.','P01 substantive repair now also satisfies identity-string requirement in039.'],admission=False,ml_eligible=False,promotion_authorized=False)
files={'RECHECK_039.json':save('RECHECK_039.json',result),'recheck_039.py':sha(pathlib.Path(__file__).read_bytes())}
save('RECHECK_FREEZE_039.json',dict(files=files,inputs=pins,prior_recheck_freeze_sha256=result['prior_recheck_freeze_sha256'],status=result['status'],verify_only_command='python -B -X utf8 "'+str(O/'recheck_039.py')+'" --verify-only',admission=False,ml_eligible=False))
print(json.dumps(dict(status=result['status'],files=files,freeze_sha256=sha((O/'RECHECK_FREEZE_039.json').read_bytes())),indent=2))
