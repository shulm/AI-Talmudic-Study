import json,hashlib,subprocess,importlib.util,sys
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261203_061');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');rd=lambda p:json.loads(p.read_text('utf8'));sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(*args):return subprocess.check_output(['git','-C',str(G),*args])
ah='8f384a9fb488029a4fb065ffb9cba4ae99dc53459a0c40139992d3bc9ca47527';sh='a875a14cc869e309ce2e80412affe3ec5fc99c68c068f2eb28cfebe13ab8f811';ap='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/TAANIT_PROMOTION_AUTHORIZATION_036.json';commit=git('rev-parse','9e212329').decode().strip();b=git('show',commit+':'+ap);assert sha(b)==ah and (P/'PROMOTION_AUTHORIZATION_036.json').read_bytes()==b and (G/ap).read_bytes()==b
remote=git('ls-remote','origin','refs/heads/dataset/bavli-coordination-v1').decode().strip();rh=remote.split()[0];subprocess.check_call(['git','-C',str(G),'merge-base','--is-ancestor',commit,rh]);assert git('show',rh+':'+ap)==b
a=rd(P/'PROMOTION_AUTHORIZATION_036.json');assert a['expected_final_snapshot_sha256']==sh and a['promotion_authorized'] and a['owner']['epoch']==3
pins={P/'ACTUAL036_RECEIPT.json':'3f3c24acf1c31b2ecd5ad0116c1f30d65b1088b0a9d292e77232d893fab7866e',P/'ACTUAL036_FULL_REPLAY.json':'e1b3faf2940c1dcf79bb63218c169449b3540a36c727dfb706ca292dcb4fe540',P/'ACTUAL036_EXPORT_MANIFEST.json':'39adb558280375d5c7bc0a515ea2f55a099330dcda5321fa9c55ec49f205fd0e'}
for f,v in pins.items():assert h(f)==v
for d,man in [('delegated439_intake','MANIFEST.json'),('delegated439_intake','MANIFEST_ADDENDUM.json'),('delegated444_intake','MANIFEST.json')]:
 for n,v in rd(R/d/man)['files'].items():assert h(R/d/n)==v
before={n:h(J/n) for n in ['CURRENT.json','OWNER.json']};assert rd(J/'CURRENT.json')['snapshot_sha256']==sh and rd(J/'OWNER.json')==a['owner'];T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner449',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);snap=rd(J/'snapshots'/f'{sh}.json');assert len(snap['proposals'])==63 and snap['proposals'][-2:]==[x['proposal']['sha256'] for x in a['steps']];s=m.empty();checkpoints=[]
for ph in snap['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;prev=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=prev+[ph]
 if ph in snap['proposals'][-2:]:
  step=a['steps'][snap['proposals'][-2:].index(ph)];assert sha(m.encoded(s))==step['expected_snapshot_sha256'];assert (J/'snapshots'/f"{step['expected_snapshot_sha256']}.json").read_bytes()==m.encoded(s);checkpoints.append(step['expected_snapshot_sha256'])
assert m.encoded(s)==(P/'detached061_snapshot.json').read_bytes()==(J/'snapshots'/f'{sh}.json').read_bytes();report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={761}
for i,step in enumerate(a['steps'],1):
 assert h(Path(step['proposal']['path']))==step['proposal']['sha256'];z=rd(P/f'ACTUAL036_STEP{i}.json');assert z['snapshot_sha256']==step['expected_snapshot_sha256'] and z['proposal_sha256']==step['proposal']['sha256'];assert rd(P/f'ACTUAL036_IDEMPOTENT{i}.json')==dict(idempotent=True,snapshot_sha256=sh)
assert rd(P/'ACTUAL036_FULL_REPLAY.json')['replay_pass'] is True
expected={}
for layer in m.LAYERS[:-1]:expected[layer+'.jsonl']=b''.join(m.encoded(r) for r in s['records'] if r['layer']==layer)
expected['coverage.json']=m.encoded(s['coverage']);expected['qualification.json']=m.encoded(dict(snapshot_sha256=sh,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));expected['unresolved.json']=m.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];expected['per_sugya/'+sha(sug['id'].encode())+'.json']=m.encoded(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
assert len(expected)==175;man=rd(P/'ACTUAL036_EXPORT_MANIFEST.json')
for suffix in ['a','b']:
 E=J/'exports'/('promotion036_'+sh+'_'+suffix);assert (E/'manifest.json').read_bytes()==(P/'ACTUAL036_EXPORT_MANIFEST.json').read_bytes();assert set(man['files'])==set(expected)
 for n,b in expected.items():assert (E/n).read_bytes()==b and man['files'][n]==sha(b)
 assert {f.relative_to(E).as_posix() for f in E.rglob('*') if f.is_file()}==set(expected)|{'manifest.json'}
assert before=={n:h(J/n) for n in before}
save('ACTUAL_PRELIMINARY_CHECKS.json',dict(status='PASS_ACTUAL_PUBLICATION_PENDING',authority_commit=commit,authority_remote=remote,authority_sha256=ah,authority=a,receipt=rd(P/'ACTUAL036_RECEIPT.json'),pinned_receipts={str(f):v for f,v in pins.items()},full_readonly_native_proposals=63,ordered_last_two=a['steps'],verified_checkpoints=checkpoints,actual_owner=rd(J/'OWNER.json'),report=report,export_payload_files_each=175,export_total_files_including_manifest_each=176,export_manifest_sha256=h(P/'ACTUAL036_EXPORT_MANIFEST.json'),original439_countclarification_and444_preserved=True,retained_limits=a['retained_qualifications'],idempotency_scope='Both final idempotency receipts verified; each proposal appears once in actual chain. Reviewer did not resubmit. Historical no-pointer-regression supported by receipts and executor assertions, not live independent observation; pointer and owner unchanged throughout this audit.',canonical_pointer_owner_before_after=before,canonical_writes=0,new_source_credit=0,new_comparison_credit=0,publication_verified=False))
save('VERDICT_PRELIMINARY.json',dict(status='ACTUAL_SUCCESSOR_VERIFIED_PUBLICATION_PENDING',snapshot_sha256=sh,completed_each_pass=761,owner=a['owner'],qualification_scope='415 and original408 findings preserved, including original038 N03801 and correction039, all reader R01â€“R04/shared S01/granularity G01G02/prose-scope limitations. No exhaustive all-layer pairwise or full-snapshot semantic certification.',publication_verified=False,admission=False,ml_eligible=False,new_source_credit=0,new_comparison_credit=0,canonical_writes=0))
save('MANIFEST_PRELIMINARY.json',dict(kind='immutable_delegated449_actual_preliminary',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST_PRELIMINARY.json'}));print('PASS',h(O/'MANIFEST_PRELIMINARY.json'),h(O/'VERDICT_PRELIMINARY.json'))
