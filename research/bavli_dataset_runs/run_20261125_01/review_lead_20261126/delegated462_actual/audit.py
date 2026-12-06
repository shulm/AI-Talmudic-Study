import json,hashlib,importlib.util,subprocess,sys,datetime
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/bava_batra/detached_20261203_041';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
for n,h in {'ACTUAL039_RECEIPT.json':'fa1da78b970a09a86dd6d82ef9c97c2689919dee3bff8c2eaf4e554f65e84184','ACTUAL039_FULL_REPLAY.json':'927403f67e58cd31d843317622853db484e5e9ff85a341ecc36ac276b01642ec','ACTUAL039_EXPORT_MANIFEST.json':'b6f9b70f68873997e45dd878e52a61e0ab44e6ad1684cd747133cb80653a430a','PROMOTION_AUTHORIZATION_039.json':'ad6f5813ed6ccb683a729790fe93acd7dc5ae47dfa8b4b4ff400234ca5963103'}.items():pin(P/n,h)
a=rd(P/'PROMOTION_AUTHORIZATION_039.json');blob=subprocess.check_output(['git','show','c52b11a3:research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/BAVA_BATRA_PROMOTION_AUTHORIZATION_039.json']);assert hashlib.sha256(blob).hexdigest()==sha(P/'PROMOTION_AUTHORIZATION_039.json')
assert a['authorized_executor']=='L04 root lead sole canonical submitter'
for p,h in a['freeze_bindings'].items():pin(p,h)
for folder in ['delegated451_source_intake','delegated453_intake','delegated458_intake']:
 for n,h in rd(R/folder/'MANIFEST.json')['files'].items():pin(R/folder/n,h)
owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');final=a['ordered_steps'][-1]['candidate_sha256'];assert owner==a['owner'] and owner['epoch']==3 and current['snapshot_sha256']==final
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0')
spec=importlib.util.spec_from_file_location('native462',runner);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
# Pure native load/current/validate_apply only: no locking replay, submit, export or promotion helper.
meta,segments=r.load(J);accepted=r.current(J);assert len(accepted['proposals'])==41
assert accepted['proposals'][-2:]==[x['proposal_sha256'] for x in a['ordered_steps']]
state=r.empty();checkpoints=[]
for index,h in enumerate(accepted['proposals'],1):
 p=J/'proposals'/(h+'.json');pin(p,h);proposal=rd(p);old=state['proposals'];state=r.validate_apply(state,proposal,segments,meta);state['proposals']=old+[h]
 if index in [39,40,41]:checkpoints.append(dict(count=index,snapshot_sha256=r.sha(r.encoded(state))))
assert r.encoded(state)==r.encoded(accepted) and r.sha(r.encoded(state))==final
assert [x['snapshot_sha256'] for x in checkpoints]==[a['base_sha256']]+[x['candidate_sha256'] for x in a['ordered_steps']]
rep=r.report(state,segments);assert set(rep['completed_by_layer'].values())=={357} and set(rep['next_unprocessed_by_layer'].values())=={'Bava Batra 14b:8'}
assert dict(replay_pass=True,snapshot_sha256=final,**rep)==rd(P/'ACTUAL039_FULL_REPLAY.json')
idempotency=[rd(P/f'ACTUAL039_IDEMPOTENT{i}.json') for i in [1,2]]
assert all(x==dict(idempotent=True,snapshot_sha256=final) for x in idempotency)
steps=[rd(P/f'ACTUAL039_STEP{i}.json') for i in [1,2]]
em=rd(P/'ACTUAL039_EXPORT_MANIFEST.json');assert len(em['files'])==113
exports=[]
for suffix in ['a','b']:
 e=J/'exports'/('promotion039_'+final+'_'+suffix);assert rd(e/'manifest.json')==em
 for n,h in em['files'].items():pin(e/n,h)
 assert {p.relative_to(e).as_posix() for p in e.rglob('*') if p.is_file()}==set(em['files'])|{'manifest.json'}
 exports.append(dict(path=str(e),payload_files=113,manifest_files=1,total_files=114,manifest_sha256=sha(e/'manifest.json')))
qual=rd(P/'QUALIFICATIONS.json');inherited=[];seen=set()
def dereference(x):
 if isinstance(x,dict):
  if {'path','sha256'}<=x.keys() and isinstance(x['path'],str) and x['path'].endswith('.json'):
   p=x['path'];pin(p,x['sha256'])
   if p not in seen:
    seen.add(p);q=rd(p);inherited.append(dict(path=p,sha256=sha(p),qualification_fields={k:v for k,v in q.items() if any(s in k.lower() for s in ['qualif','limit','finding','verdict','status','preserv'])}))
    for key in ['bindings','inherited_qualifications']:
     if key in q:dereference(q[key])
  for v in x.values():dereference(v)
 elif isinstance(x,list):
  for v in x:dereference(v)
dereference(qual['inherited_qualifications'])
s451=rd(R/'delegated451_source_intake/AUDIT.json');s453=rd(R/'delegated453_intake/audit.json');s458=rd(R/'delegated458_intake/audit.json')
assert rd(J/'CURRENT.json')==current and rd(J/'OWNER.json')==owner
out=dict(kind='delegated462_distinct_BB039_actual_successor_technical_audit',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS_ACTUAL_TECHNICAL_PUBLICATION_PENDING',own_readonly_full41_replay=True,checkpoints=checkpoints,owner=owner,report=rep,authority_commit='c52b11a3',authority_sha256=sha(P/'PROMOTION_AUTHORIZATION_039.json'),delegation_in_authority=a['authorized_executor'],idempotency_receipts_attributed_not_resubmitted=idempotency,ordered_step_receipts=steps,export_checks=exports,source451_limits=s451['limitations'],source451_reader_limits=s451['reader_limits_preserved'],original453_limits=s453['limitations'],original_REWORK_TARGETED_preserved=True,repair458_limits=s458['limitations'],repair_current_limits=s458['current_repair_limits'],P01_P02_P03='Same nonblind comparator bounded local closure only, as verified in458; no new semantic adjudication.',preserved_G01_G02_G03_U01=qual['preserved_findings'],inherited_BB_qualification_artifacts_dereferenced=inherited,checker_failures=s458['preserved_checker_failures'],publication='PENDING_EXACT_PUBLICATION_PINS',source_credit=0,comparison_credit=0,context_credit=0,admission=False,canonical_writes=0,semantic_certification=False,limitations=['Own full41 native replay verifies exact accepted chain, evidence/schema and native constraints; not whole-history typed-scope or semantic certification.','Idempotency actions are historical executor receipts checked against stable final state; no resubmits performed.','Two preexisting export payload sets verified byte-for-byte including manifests; no exports generated.','No promotion helper executed. Publication requires separate additive exact-publication pin audit.'])
for p,h in pins.items():assert sha(p)==h
out['prefreeze_checker_failure']='First helper recursively followed unrelated nested artifact references beyond inherited qualification bindings and failed on unavailable relative SHAKEDOWN.json. Corrected to explicit bindings/inherited_qualifications only; direct BB inherited artifacts still dereferenced. Original helper retained. No canonical writes.'
save('audit.json',out);save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json','PREFREEZE_AUDIT001.py']}))
print(json.dumps(dict(result='PASS_ACTUAL_PUBLICATION_PENDING',full41=True,exports=exports,inherited_artifacts=len(inherited),manifest=sha(O/'MANIFEST.json'))))
