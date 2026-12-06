import json,hashlib,subprocess,importlib.util,sys,datetime
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';P=L/'taanit/detached_20261203_062';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def manifest(d,n='MANIFEST.json'):
 m=rd(d/n)
 for k,h in m['files'].items():pin(d/k,h)
 return m
for n,h in {'ACTUAL041_RECEIPT.json':'a21116212bf9570bc0fbc14ad8395e653fe76d83bb13a06332dd1743c63ae3e8','ACTUAL041_FULL_REPLAY.json':'436fdbb2cc9dfc2dd5b174257cb132faf68d0caa79f322f78f013dc0deb8bce8','ACTUAL041_EXPORT_MANIFEST.json':'630e4947efd4e71cc4ede41d348113f8a86c27b153addee1070106d1abbc62ee','PROMOTION_AUTHORIZATION_041.json':'e9b2156ead8edffcef8057debe7a3ae7222660970edb13a407110ed2d68f38d8'}.items():pin(P/n,h)
a=rd(P/'PROMOTION_AUTHORIZATION_041.json');b=subprocess.check_output(['git','show','42d330e4:research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/TAANIT_PROMOTION_AUTHORIZATION_041.json']);assert hashlib.sha256(b).hexdigest()==sha(P/'PROMOTION_AUTHORIZATION_041.json')
assert a['authorized_executor']=='L04 root lead sole canonical submitter'
for d in ['delegated457_source_intake','delegated463_intake']:manifest(R/d)
qdir=R/'delegated449_actual/qualification_correction';m=manifest(qdir)
for n,h in m['original_files'].items():pin(qdir.parent/n,h)
correction=rd(qdir/'CORRECTION.json');dep=rd(qdir/'EXACT_DEPENDENCY_BINDINGS.json')
for p,h in dep['pins'].items():pin(p,h)
for e in correction['rashi_evidence']:
 pin(e['path'],e['sha256']);v=rd(e['path'])['text']
 for i in e['source_index']:v=v[i]
 assert v[e['start_char']:e['end_char']]==e['quote']
qual=rd(P/'INHERITED_QUALIFICATIONS.json');inherited=[]
for x in qual['records']:
 pin(x['path'],x['sha256']);inherited.append(rd(x['path']))
owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');S=a['ordered_steps'][0]['candidate_sha256'];assert owner==a['owner'] and owner['epoch']==3 and current['snapshot_sha256']==S
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');spec=importlib.util.spec_from_file_location('native466',runner);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
meta,segments=r.load(J);accepted=r.current(J);assert len(accepted['proposals'])==64 and accepted['proposals'][-1]==a['ordered_steps'][0]['proposal_sha256']
state=r.empty();checkpoints=[]
for i,h in enumerate(accepted['proposals'],1):
 p=J/'proposals'/(h+'.json');pin(p,h);proposal=rd(p);old=state['proposals'];state=r.validate_apply(state,proposal,segments,meta);state['proposals']=old+[h]
 if i>=63:checkpoints.append({'count':i,'snapshot_sha256':r.sha(r.encoded(state))})
assert checkpoints[0]['snapshot_sha256']==a['base_snapshot_sha256'] and checkpoints[1]['snapshot_sha256']==S and r.encoded(state)==r.encoded(accepted)
rep=r.report(state,segments);assert set(rep['completed_by_layer'].values())=={781} and set(rep['next_unprocessed_by_layer'].values())=={'Taanit 27b:5'}
assert rd(P/'ACTUAL041_FULL_REPLAY.json')==dict(replay_pass=True,snapshot_sha256=S,**rep)
idem=rd(P/'ACTUAL041_IDEMPOTENT1.json');assert idem==dict(idempotent=True,snapshot_sha256=S);step=rd(P/'ACTUAL041_STEP1.json')
em=rd(P/'ACTUAL041_EXPORT_MANIFEST.json');assert len(em['files'])==183
exports=[]
for suffix in ['a','b']:
 e=J/'exports'/('promotion041_'+S+'_'+suffix);assert rd(e/'manifest.json')==em
 for n,h in em['files'].items():pin(e/n,h)
 assert {p.relative_to(e).as_posix() for p in e.rglob('*') if p.is_file()}==set(em['files'])|{'manifest.json'}
 exports.append(str(e))
pack=L/'packages/taanit'/S/'PACKAGE.json';package=rd(pack)
for n,h in package['files'].items():pin(pack.parent/n,h)
rel=pack.relative_to(W).as_posix();pub=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--',rel],text=True).strip();status=subprocess.check_output(['git','-C',str(W),'status','--short','--',rel],text=True).strip()
assert rd(J/'CURRENT.json')==current and rd(J/'OWNER.json')==owner
for p,h in pins.items():assert sha(p)==h,p
out=dict(status='PASS_ACTUAL_TECHNICAL_PUBLICATION_PENDING',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),role='Distinct nonblind technical verifier; no fresh semantic reading',prior_interruption='Parent reports prior agent usage limit before delegated466_actual creation; no prior directory found. Runtime telemetry not independently available.',own_readonly_full64_replay=True,checkpoints=checkpoints,owner=owner,report=rep,authority_commit='42d330e4',idempotency_receipt_checked_not_reexecuted=idem,ordered_single_step_receipt=step,paired_exports=exports,export_payload_files_each=183,source457=rd(R/'delegated457_source_intake/audit.json'),comparison463=rd(R/'delegated463_intake/audit.json'),inherited_qualifications=qual,correction449_binding=sha(qdir/'MANIFEST.json'),correction449_scope=correction['correct_qualification_scope'],original449_wrong_qualification_paragraphs='INVALIDATED, preserved; do not use as Taanit qualifications',rashi_source_quote_rechecked=True,restrictions=['G01-G05/U01-U03 retained; composite26b15 is not atomic claim certification.','Four inherited prose-scope exceptions retained; no whole-history typed-scope or semantic certification.','463 source semantics and full native replay remain comparator-attributed there; this audit independently performs native replay only.','TA105/Rashi nonblind commentary distinction and TA060/061 reader errors and uncertainties remain.','No fresh source/comparison credit or admission; no paid calls, merge, canonical writes, promotion helpers or resubmissions.'],publication=dict(status='PENDING_EXACT_COMMIT',local_package_sha256=sha(pack),local_package_members_verified=len(package['files']),git_log_for_package=pub,git_status_for_package=status),source_credit=0,comparison_credit=0,admission=False,eligibility_expansion=False,prefreeze_inspection_failure='Read-only CORRECTION.json inspection initially used default cp1252 and failed decoding; retried explicit utf-8-sig. No source/output mutation or audit assertion failure.')
save('AUDIT.json',out);save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(files={n:sha(O/n) for n in ['audit.py','AUDIT.json','INPUT_HASHES.json']}));print(json.dumps(dict(status=out['status'],manifest_sha256=sha(O/'MANIFEST.json'),publication=out['publication'])))
