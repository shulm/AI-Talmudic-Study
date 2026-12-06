import json,hashlib,subprocess,importlib.util,sys,datetime
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';P=L/'nedarim/detached_20261203_073';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim');pins={}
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
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
reservation=rd(R/'NEDARIM_ACTUAL_RESERVATION_477.json')
for n,h in {'ACTUALND074_RECEIPT.json':'f8244a8d5c5d4ea5ea88d638fe57e6490c44c878e01b06e08026a7887fe9b9d1','ACTUALND074_FULL_REPLAY.json':'dcacf3d09ff382941f14d73a1191ac6bc5566ea60c6c753108082799ea4bf3ec','ACTUALND074_EXPORT_MANIFEST.json':'2cd66aaad18117b536aef0ac273462936613defb406da9ef945db1f11411f439','PROMOTION_AUTHORIZATION_ND074.json':'f7372759aad4769614ec486c38e753e1893328f1ee9bbac16d1afe3e73a8868a'}.items():pin(P/n,h)
a=rd(P/'PROMOTION_AUTHORIZATION_ND074.json');b=subprocess.check_output(['git','show','6a28d951:research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/NEDARIM073_074_PROMOTION_AUTHORIZATION.json']);assert hashlib.sha256(b).hexdigest()==sha(P/'PROMOTION_AUTHORIZATION_ND074.json')
assert a['authorized_executor']=='L04 root lead sole canonical submitter' and a['promotion_authorized'] and not a['admission']
for key in ['verification','nested_freeze_verification']:pin(a[key]['path'],a[key]['sha256'])
provenance={}
for d,n in [('delegated467_source_intake','TECHNICAL_INTAKE.json'),('delegated471_intake','audit.json'),('delegated475_intake','audit.json')]:
 manifest(R/d);provenance[d]=rd(R/d/n)
 if (R/d/'INPUT_HASHES.json').exists():
  for p,h in rd(R/d/'INPUT_HASHES.json').items():pin(p,h)
pin(R/'delegated471_intake/MANIFEST.json',a['original_comparison_technical471']);pin(R/'delegated475_intake/MANIFEST.json',a['technical475_manifest_sha256'])
manifest(R/'delegated454_actual');prior=rd(R/'delegated454_actual/audit.json');policies={}
for name,x in prior['qualifications']['dereferenced_ND121_policies'].items():
 path=L/'audit'/('ND121_ENGINEERING_POLICY/'+name if name.startswith('ANSWER') else name);policies[name]=rd(path);assert policies[name]==x
# Original 454 inputs tied to inherited ND121 policy are re-pinned, without requiring its obsolete CURRENT state.
for path,h in rd(R/'delegated454_actual/INPUT_HASHES.json').items():
 if 'ND121' in path:pin(path,h)
dispositions=rd(P/'DISPOSITIONS_074.json');assert {x['id'] for x in dispositions['dispositions']}=={'F%02d'%i for i in range(1,10)}
owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');S=a['expected_final_snapshot_sha256'];assert owner==a['owner'] and owner['epoch']==3 and current['snapshot_sha256']==S
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');spec=importlib.util.spec_from_file_location('native477',runner);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
meta,segments=r.load(J);accepted=r.current(J);assert len(accepted['proposals'])==76 and accepted['proposals'][-2:]==[x['proposal_sha256'] for x in a['ordered_steps']]
state=r.empty();checkpoints=[]
for i,h in enumerate(accepted['proposals'],1):
 p=J/'proposals'/(h+'.json');pin(p,h);proposal=rd(p);old=state['proposals'];state=r.validate_apply(state,proposal,segments,meta);state['proposals']=old+[h]
 if i>=74:checkpoints.append({'count':i,'snapshot_sha256':r.sha(r.encoded(state))})
assert [x['snapshot_sha256'] for x in checkpoints]==[a['base_snapshot_sha256']]+[x['expected_snapshot_sha256'] for x in a['ordered_steps']]
assert r.encoded(state)==r.encoded(accepted) and r.sha(r.encoded(state))==S
rep=r.report(state,segments);assert set(rep['completed_by_layer'].values())=={1145} and set(rep['next_unprocessed_by_layer'].values())=={'Nedarim 66b:2'}
assert rd(P/'ACTUALND074_FULL_REPLAY.json')==dict(replay_pass=True,snapshot_sha256=S,**rep)
receipts={p.name:rd(p) for p in P.glob('ACTUALND074_*.json')}
for i,step in enumerate(a['ordered_steps'],1):
 assert receipts[f'ACTUALND074_STEP{i}.json']['snapshot_sha256']==step['expected_snapshot_sha256']
 pin(P/f'ACTUALND074_IDEMPOTENT{i}.json','ef80663192b75dce9b8db3d0948d7b637086925d8f9575fd5d31d10c5f50da42')
 assert receipts[f'ACTUALND074_IDEMPOTENT{i}.json']==dict(idempotent=True,snapshot_sha256=S)
em=receipts['ACTUALND074_EXPORT_MANIFEST.json'];assert len(em['files'])==165 and em['snapshot_sha256']==S
exports=[]
for suffix in ['a','b']:
 e=J/'exports'/('promotionND074_'+S+'_'+suffix);assert rd(e/'manifest.json')==em
 for n,h in em['files'].items():pin(e/n,h)
 assert {p.relative_to(e).as_posix() for p in e.rglob('*') if p.is_file()}==set(em['files'])|{'manifest.json'}
 for layer in r.LAYERS[:-1]:assert (e/(layer+'.jsonl')).read_bytes()==b''.join(enc(x) for x in state['records'] if x['layer']==layer)
 assert (e/'coverage.json').read_bytes()==enc(state['coverage'])
 assert (e/'unresolved.json').read_bytes()==enc([dict(id=x['id'],uncertainty=x['uncertainty']) for x in state['records'] if x['uncertainty']])
 assert rd(e/'qualification.json')==dict(snapshot_sha256=S,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required')
 active=[x for x in state['records'] if x['release_state']=='valid']
 for sug in [x for x in active if x['layer']=='structure']:
  scope={x['segment_id'] for x in sug['evidence']};rows=[x for x in active if any(v['segment_id'] in scope for v in x['evidence'])];name=hashlib.sha256(sug['id'].encode()).hexdigest()+'.json';assert (e/'per_sugya'/name).read_bytes()==enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
 exports.append(str(e))
assert rd(J/'CURRENT.json')==current and rd(J/'OWNER.json')==owner
for p,h in pins.items():assert sha(p)==h,p
out=dict(status='PASS_ACTUAL_TECHNICAL_PUBLICATION_PENDING',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),role='Distinct nonblind technical verifier; not fresh source reader',own_readonly_full76_replay=True,checkpoints=checkpoints,owner=owner,report=rep,authority_commit='6a28d951',actual_receipts=receipts,paired_exports=exports,export_payload_files_each=165,export_payloads_reconstructed_from_actual_state=True,provenance467471475=provenance,original073_F01_and_F02_F09_dispositions_preserved=dispositions,dereferenced_ND121_policies=policies,inherited454_qualifications=prior['qualifications'],restrictions=['F01 four decision-holder rulings closure remains same-comparator judgment; own native replay is not independent semantic adjudication.','F02-F09 uncertainty/granularity preserved, including answer inventory, historical position status, outer and embedded voices, rhetorical questions and immediate-source liability scope.','ND121 restrictions prohibit manufactured alternatives, bulk relabeling and unsupported choice-QA eligibility.','Source467 initial/additive history, comparison471 original defect, repair475 and earlier ND qualifications remain distinct.','No fresh source/comparison credit, admission, eligibility expansion, human certification, canonical writes, promotion helpers or resubmissions.','Idempotency historical actions are pinned executor evidence; own checks establish current final coherence without resubmission.'],publication='PENDING_EXACT_PACKAGE_AND_COMMIT',source_credit=0,comparison_credit=0,admission=False,eligibility_expansion=False,canonical_writes=0)
save('AUDIT.json',out);save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(files={n:sha(O/n) for n in ['audit.py','AUDIT.json','INPUT_HASHES.json']}));print(json.dumps(dict(status=out['status'],manifest_sha256=sha(O/'MANIFEST.json'))))
