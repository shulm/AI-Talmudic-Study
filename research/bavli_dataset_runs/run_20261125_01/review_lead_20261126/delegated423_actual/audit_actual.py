import json,hashlib,subprocess,importlib.util,sys
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/bava_batra/detached_20261203_037');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');rd=lambda p:json.loads(p.read_text('utf8'));sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(*args):return subprocess.check_output(['git','-C',str(G),*args])
ah='4cec3bbb38a94a492b757c55f02552ced7ba3e01314b6e1efd2423cd606877bf';sh='e1262fdd4b215400f81d6c4771118d1ebfe72851c1e58d07b5eb6c6a0579327e';ap='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/BAVA_BATRA_PROMOTION_AUTHORIZATION_031.json';commit=git('rev-parse','ea53d803').decode().strip();b=git('show',commit+':'+ap);assert sha(b)==ah and (P/'PROMOTION_AUTHORIZATION_031.json').read_bytes()==b and (G/ap).read_bytes()==b
remote=git('ls-remote','origin','refs/heads/dataset/bavli-coordination-v1').decode().strip();rh=remote.split()[0];subprocess.check_call(['git','-C',str(G),'merge-base','--is-ancestor',commit,rh]);assert git('show',rh+':'+ap)==b
a=rd(P/'PROMOTION_AUTHORIZATION_031.json');assert a['expected_successor_sha256']==sh and a['promotion_authorized'] and a['owner']['epoch']==3
pins={P/'ACTUAL031_RECEIPT.json':'b1fcf729384c9a0573fb02d94f39f1159dec36dfe38aa33eaa2beb7662d99da9',P/'ACTUAL031_FULL_REPLAY.json':'22eb5678d3f7979a306631658d7e9822374f2aa0af588161c006d70adcea8f2e',P/'ACTUAL031_EXPORT_MANIFEST.json':'71b4c9c60539f39b605931c319fa73b902d85a3423ca57a4e48c68ca4c40f9ad'}
for f,v in pins.items():assert h(f)==v
qa=a['independent_repair_intake'];assert qa['audit_record']==rd(R/'delegated415_intake/audit.json') and qa['audit_sha256']==h(R/'delegated415_intake/audit.json') and qa['manifest_sha256']==h(R/'delegated415_intake/MANIFEST.json')
for d in ['delegated408_intake','delegated415_intake']:
 for n,v in rd(R/d/'MANIFEST.json')['files'].items():assert h(R/d/n)==v
intake=rd(R/'delegated415_intake/audit.json');assert h(R/'delegated408_intake/audit.json')==intake['original408_sha256']
for f,v in rd(R/'delegated415_intake/INPUT_HASHES.json').items():
 if Path(f)!=J/'CURRENT.json':assert h(Path(f))==v
# Historical CURRENT pin belongs to prepromotion415; actual current is checked below against authorized successor.
before={n:h(J/n) for n in ['CURRENT.json','OWNER.json']};assert rd(J/'CURRENT.json')['snapshot_sha256']==sh and rd(J/'OWNER.json')==a['owner'];T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner423',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);snap=rd(J/'snapshots'/f'{sh}.json');assert len(snap['proposals'])==39 and snap['proposals'][-3:]==[x['proposal']['sha256'] for x in a['steps']];s=m.empty();checkpoints=[]
for ph in snap['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;prev=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=prev+[ph]
 if ph in snap['proposals'][-3:]:
  step=a['steps'][snap['proposals'][-3:].index(ph)];assert sha(m.encoded(s))==step['expected_snapshot_sha256'];assert (J/'snapshots'/f"{step['expected_snapshot_sha256']}.json").read_bytes()==m.encoded(s);checkpoints.append(step['expected_snapshot_sha256'])
assert m.encoded(s)==(P/'DETACHED_SNAPSHOT_039.json').read_bytes()==(J/'snapshots'/f'{sh}.json').read_bytes();report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={337}
for i,step in enumerate(a['steps'],1):
 assert h(Path(step['proposal']['path']))==step['proposal']['sha256'];z=rd(P/f'ACTUAL031_STEP{i}.json');assert z['snapshot_sha256']==step['expected_snapshot_sha256'] and z['proposal_sha256']==step['proposal']['sha256'];assert rd(P/f'ACTUAL031_IDEMPOTENT{i}.json')==dict(idempotent=True,snapshot_sha256=sh)
assert rd(P/'ACTUAL031_FULL_REPLAY.json')['replay_pass'] is True
expected={}
for layer in m.LAYERS[:-1]:expected[layer+'.jsonl']=b''.join(m.encoded(r) for r in s['records'] if r['layer']==layer)
expected['coverage.json']=m.encoded(s['coverage']);expected['qualification.json']=m.encoded(dict(snapshot_sha256=sh,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));expected['unresolved.json']=m.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];expected['per_sugya/'+sha(sug['id'].encode())+'.json']=m.encoded(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
assert len(expected)==109;man=rd(P/'ACTUAL031_EXPORT_MANIFEST.json')
for suffix in ['a','b']:
 E=J/'exports'/('promotion031_'+sh+'_'+suffix);assert (E/'manifest.json').read_bytes()==(P/'ACTUAL031_EXPORT_MANIFEST.json').read_bytes();assert set(man['files'])==set(expected)
 for n,b in expected.items():assert (E/n).read_bytes()==b and man['files'][n]==sha(b)
 assert {f.relative_to(E).as_posix() for f in E.rglob('*') if f.is_file()}==set(expected)|{'manifest.json'}
assert before=={n:h(J/n) for n in before}
save('ACTUAL_PRELIMINARY_CHECKS.json',dict(status='PASS_ACTUAL_PUBLICATION_PENDING',authority_commit=commit,authority_remote=remote,authority_sha256=ah,authority=a,receipt=rd(P/'ACTUAL031_RECEIPT.json'),pinned_receipts={str(f):v for f,v in pins.items()},full_readonly_native_proposals=39,ordered_last_three=a['steps'],verified_checkpoints=checkpoints,actual_owner=rd(J/'OWNER.json'),report=report,export_payload_files_each=109,export_total_files_including_manifest_each=110,export_manifest_sha256=h(P/'ACTUAL031_EXPORT_MANIFEST.json'),original408_and415_preserved=True,retained_limits=a['retained'],idempotency_scope='All three final idempotency receipts verified; each proposal appears once in actual chain. Reviewer did not resubmit. Historical no-pointer-regression supported by receipts and executor assertions, not live independent observation; pointer and owner unchanged throughout this audit.',canonical_pointer_owner_before_after=before,canonical_writes=0,new_source_credit=0,new_comparison_credit=0,publication_verified=False))
save('VERDICT_PRELIMINARY.json',dict(status='ACTUAL_SUCCESSOR_VERIFIED_PUBLICATION_PENDING',snapshot_sha256=sh,completed_each_pass=337,owner=a['owner'],qualification_scope='415 and original408 findings preserved, including original038 N03801 and correction039, all reader R01–R04/shared S01/granularity G01G02/prose-scope limitations. No exhaustive all-layer pairwise or full-snapshot semantic certification.',publication_verified=False,admission=False,ml_eligible=False,new_source_credit=0,new_comparison_credit=0,canonical_writes=0))
save('MANIFEST_PRELIMINARY.json',dict(kind='immutable_delegated423_actual_preliminary',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST_PRELIMINARY.json'}));print('PASS',h(O/'MANIFEST_PRELIMINARY.json'),h(O/'VERDICT_PRELIMINARY.json'))
