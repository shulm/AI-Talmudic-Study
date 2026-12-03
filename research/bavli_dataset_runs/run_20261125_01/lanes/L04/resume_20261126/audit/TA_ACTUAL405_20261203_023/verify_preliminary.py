import json,hashlib,runpy,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261203_058';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
pin(P/'ACTUAL022_RECEIPT.json','24f54fc15cd5b437adf8cd431fe9396fc99912c1df763b24e3431d0fbdaecc4c');pin(P/'ACTUAL022_FULL_REPLAY.json','a8662d7e641ca10713a835aa8c7ef1b358f78a3af6707cfa4d1296b6d6481d29');pin(P/'ACTUAL022_EXPORT_MANIFEST.json','942f9f7b0935e2d4b3b1bb3d4454174dc186ec1298322ee85aba6f10bebd5a96');pin(P/'PROMOTION_AUTHORIZATION_022.json','71547d7d52b1d067e7046c609360bd2f86402dc45a79c25f174b64067679733d')
a=rd(P/'PROMOTION_AUTHORIZATION_022.json');receipt=rd(P/'ACTUAL022_RECEIPT.json');gitpath='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/TAANIT_PROMOTION_AUTHORIZATION_022.json';assert subprocess.check_output(['git','-C',str(G),'show','4466a48a:'+gitpath])==(P/'PROMOTION_AUTHORIZATION_022.json').read_bytes();commit=subprocess.check_output(['git','-C',str(G),'rev-parse','4466a48a']).decode().strip()
for d in ['delegated392_intake','delegated398_intake']:
 directory=O.parent/d
 for p in directory.iterdir():
  if p.is_file():pins[str(p)]=H(p.read_bytes())
prior=rd(O.parent/'delegated398_intake/audit.json');m=rd(O.parent/'delegated398_intake/MANIFEST.json')
for f,h in m['files'].items():pin(O.parent/'delegated398_intake'/f,h)
# Recheck immutable prior inputs, excluding canonical runtime files which changed by authorized submission.
for p,h in rd(O.parent/'delegated398_intake/INPUT_HASHES.json').items():
 if Path(p) not in [J/'CURRENT.json',J/'OWNER.json']:pin(p,h)
before={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};owner=rd(J/'OWNER.json');cur=rd(J/'CURRENT.json');assert owner==a['owner'];assert cur['snapshot_sha256']==a['expected_successor_sha256']==receipt['snapshot_sha256'];runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(runner),run_name='independent405');job,ss=ns['load'](J);state=ns['current'](J);s=ns['empty']();chain=[];assert len(state['proposals'])==61
for i,h in enumerate(state['proposals']):
 pp=J/'proposals'/f'{h}.json';pin(pp,h);proposal=rd(pp);hist=s['proposals'];s=ns['validate_apply'](s,proposal,ss,job);s['proposals']=hist+[h];sh=H(ns['encoded'](s));chain.append({'proposal_sha256':h,'snapshot_sha256':sh})
 if i==58:assert sh==a['base_snapshot_sha256']
 if i>=59:assert h==a['steps'][i-59]['proposal']['sha256'] and sh==a['steps'][i-59]['expected_snapshot_sha256']
 print('replayed',i+1,flush=True) if (i+1)%10==0 else None
assert ns['encoded'](s)==ns['encoded'](state);assert H(ns['encoded'](s))==cur['snapshot_sha256'];coverage=ns['report'](s,ss);assert set(coverage['completed_by_layer'].values())=={741}
steps=[];idems=[]
for i,step in enumerate(a['steps'],1):
 pin(step['proposal']['path'],step['proposal']['sha256']);r=rd(P/f'ACTUAL022_STEP{i}.json');assert r['proposal_sha256']==step['proposal']['sha256'] and r['snapshot_sha256']==step['expected_snapshot_sha256'];steps.append(r);z=rd(P/f'ACTUAL022_IDEMPOTENT{i}.json');assert z['idempotent'] and z['snapshot_sha256']==cur['snapshot_sha256'];idems.append(z)
enc=ns['encoded'];out={l+'.jsonl':b''.join(enc(r) for r in s['records'] if r['layer']==l) for l in ns['LAYERS'][:-1]};out['coverage.json']=enc(s['coverage']);out['qualification.json']=enc(dict(snapshot_sha256=cur['snapshot_sha256'],ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));out['unresolved.json']=enc([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];out['per_sugya/'+H(sug['id'].encode())+'.json']=enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
exp=dict(snapshot_sha256=cur['snapshot_sha256'],**coverage,files={f:H(b) for f,b in sorted(out.items())});assert enc(exp)==(P/'ACTUAL022_EXPORT_MANIFEST.json').read_bytes();out['manifest.json']=enc(exp)
for suffix in ['a','b']:
 E=J/'exports'/('promotion022_'+cur['snapshot_sha256']+'_'+suffix)
 assert {str(p.relative_to(E)).replace('\\','/') for p in E.rglob('*') if p.is_file()}==set(out)
 for f,b in out.items():assert (E/f).read_bytes()==b
assert before=={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()}
result={'status':'PASS_PRELIMINARY_ACTUAL_SUCCESSOR_PUBLICATION_PENDING','snapshot_sha256':cur['snapshot_sha256'],'owner':owner,'authority_git_commit':commit,'authority':a,'receipt':receipt,'native_full61_chain':chain,'coverage':coverage,'step_receipts':steps,'idempotence_receipts_attributed_not_resubmitted':idems,'local_full_replay_receipt':rd(P/'ACTUAL022_FULL_REPLAY.json'),'export_payload_files_each':len(out)-1,'export_total_files_each':len(out),'export_manifest_sha256':H(out['manifest.json']),'canonical_files_byte_unchanged':len(before),'prior398_qualifications':prior,'publication_verified':False,'source_credit':0,'comparison_credit':0,'canonical_writes':0,'admission':False,'limits':['Own full61 native read-only replay newly performed;398 historical statement remains bounded base+058+059 only.','Idempotent receipt hashes checked; no submission or canonical export invocation performed.','392 mapping is cell-level, not exhaustive pairwise correspondence. No separate repair observation ledger.','Reader S01/R01/R02/R03/G01/G02 and enum/supplemental legacy-scope failures remain unresolved/preserved as applicable.','No fresh semantic certification or new credit. Publication pending separate additive check.']}
for name,obj in [('PRELIMINARY_CHECKS.json',result),('PRELIMINARY_INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
print(result['status'],len(out),flush=True)
