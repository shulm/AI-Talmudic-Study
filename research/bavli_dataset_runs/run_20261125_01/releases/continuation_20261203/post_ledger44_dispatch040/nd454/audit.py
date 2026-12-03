import json,hashlib,importlib.util,sys,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/nedarim/detached_20261203_072';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim');FINAL='b6957f499debcf2b7cab2ed75f47e7881217a0b19fd5f89a9037ad885733a7a1';pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
pin(P/'PROMOTION_AUTHORIZATION_038.json','505e363a8c844d75431ba10732b15016c9f8a4e758e4997d04b71fc17335a185');a=rd(P/'PROMOTION_AUTHORIZATION_038.json')
relative='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/NEDARIM_PROMOTION_AUTHORIZATION_038.json';git=subprocess.run(['git','show','825ca6fe:'+relative],cwd=W,capture_output=True,check=True).stdout
assert hashlib.sha256(git).hexdigest()==pins[str(P/'PROMOTION_AUTHORIZATION_038.json')]
commit=subprocess.run(['git','rev-parse','825ca6fe'],cwd=W,capture_output=True,check=True,text=True).stdout.strip()
assert a['promotion_authorized'] and a['authority']=='GLOBAL_COORDINATOR /root' and a['authorized_executor']=='L04 root lead sole canonical submitter'
for p,h in a['frozen_bindings'].items():pin(p,h)
assert a['owner']=={'owner':'L04/nedarim_resume_20261126','epoch':3}
before={n:(sha(J/n),(J/n).stat().st_mtime_ns) for n in ['CURRENT.json','OWNER.json']};assert rd(J/'CURRENT.json')['snapshot_sha256']==FINAL and rd(J/'OWNER.json')==a['owner']
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0')
spec=importlib.util.spec_from_file_location('readonly454',runner);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
j,ss=r.load(J)
for n in ['JOB.json','source_manifest.json']:rd(J/n)
pin(W/'research/bavli_production_v1/schema.json',a['schema_sha256']);pin(W/'research/bavli_production_v1/PROTOCOL.md',a['protocol_sha256'])
statepath=J/'snapshots'/f'{FINAL}.json';pin(statepath,FINAL);accepted=rd(statepath);assert len(accepted['proposals'])==74
assert accepted['proposals'][-2:]==[x['proposal_sha256'] for x in a['ordered_steps']]
s=r.empty()
for i,h in enumerate(accepted['proposals']):
 path=J/'proposals'/f'{h}.json';pin(path,h);previous=s['proposals'];s=r.validate_apply(s,rd(path),ss,j);s['proposals']=previous+[h]
 if i==71:assert hashlib.sha256(enc(s)).hexdigest()==a['base_sha256']
 if i>=72:assert hashlib.sha256(enc(s)).hexdigest()==a['ordered_steps'][i-72]['candidate_sha256']
assert enc(s)==statepath.read_bytes();report=r.report(s,ss);assert set(report['completed_by_layer'].values())=={1125} and set(report['next_unprocessed_by_layer'].values())=={'Nedarim 65b:4'}
receipts={p.name:rd(p) for p in sorted(P.glob('ACTUAL038_*.json'))};recovered={str(P/n):sha(P/n) for n in receipts}
pin(P/'ACTUAL038_RECEIPT.json','a6553619d9b5fd0d4e4a3da854ccb77051666d44f17cfd84cabb46e92f180d36');pin(P/'ACTUAL038_FULL_REPLAY.json','a8293638ec70805cd43a0ea1b469a4bba528588c27bb3cc9372446ca68e957b1')
assert receipts['ACTUAL038_FULL_REPLAY.json']==dict(replay_pass=True,snapshot_sha256=FINAL,**report)
for i,step in enumerate(a['ordered_steps'],1):
 receipt=receipts[f'ACTUAL038_STEP{i}.json'];assert receipt['snapshot_sha256']==step['candidate_sha256']
 idem=receipts[f'ACTUAL038_IDEMPOTENT{i}.json'];assert idem['idempotent'] is True
pin(P/'ACTUAL038_EXPORT_MANIFEST.json','0a79d6dc370d9580013c63a5011f7ebd72d7f28a9f7290fba987e2aedb8f584a')
exports=receipts['ACTUAL038_EXPORT_MANIFEST.json'];assert len(exports['files'])==161 and exports['snapshot_sha256']==FINAL
for suffix in ['a','b']:
 E=J/'exports'/('promotion038_'+FINAL+'_'+suffix);assert rd(E/'manifest.json')==exports
 assert {x.relative_to(E).as_posix() for x in E.rglob('*') if x.is_file() and x.name!='manifest.json'}==set(exports['files'])
 for n,h in exports['files'].items():pin(E/n,h)
 for layer in r.LAYERS[:-1]:assert (E/(layer+'.jsonl')).read_bytes()==b''.join(enc(x) for x in s['records'] if x['layer']==layer)
 assert (E/'coverage.json').read_bytes()==enc(s['coverage'])
 assert rd(E/'qualification.json')==dict(snapshot_sha256=FINAL,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required')
 assert (E/'unresolved.json').read_bytes()==enc([dict(id=x['id'],uncertainty=x['uncertainty']) for x in s['records'] if x['uncertainty']])
 active=[x for x in s['records'] if x['release_state']=='valid']
 for sug in [x for x in active if x['layer']=='structure']:
  scope={e['segment_id'] for e in sug['evidence']};rows=[x for x in active if any(e['segment_id'] in scope for e in x['evidence'])];name=hashlib.sha256(sug['id'].encode()).hexdigest()+'.json';assert (E/'per_sugya'/name).read_bytes()==enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
provenance={}
for folder,expected in [('delegated437_source_intake','3329515814e16451f4dd94dd3f2b8216d2beb10072e853f0b48b0298f98ed946'),('delegated442_intake','d6a1c01fae60003dd2f49bdc8e486d2962746db642f36aaa7d08b9958d3bf5be'),('delegated450_intake','4fc2b8aaf80d8e13558e4feaa17bebf76ce7ea9ff9bc4f0ba20c6b32b4435f1e')]:
 F=R/folder;pin(F/'MANIFEST.json',expected)
 for n,h in rd(F/'MANIFEST.json')['files'].items():pin(F/n,h)
 provenance[folder]=rd(F/('AUDIT.json' if folder.endswith('source_intake') else 'audit.json'))
F=R/'delegated450_intake';pin(F/'COUNT_CLARIFICATION_MANIFEST.json','bc40f858e7d747f6b14f4c5ed4320683e3adf02a78961c7645566acf3fba65b6')
for n,h in rd(F/'COUNT_CLARIFICATION_MANIFEST.json')['files'].items():pin(F/n,h)
clarification=rd(F/'COUNT_CLARIFICATION.additive.json');assert clarification['quoted_source_occurrences']==4 and clarification['new_records']==12
policies={}
for p,h in provenance['delegated442_intake']['inherited_policies'].items():
 path=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit'/('ND121_ENGINEERING_POLICY/'+p if p.startswith('ANSWER') else p);policies[p]=rd(path);assert policies[p]==h
assert {n:(sha(J/n),(J/n).stat().st_mtime_ns) for n in before}==before
out={'kind':'delegated454_readonly_actual_preliminary','status':'PASS_OWN_FULL74_REPLAY_AND_TWO161_PAYLOAD_EXPORTS_PUBLICATION_PENDING','authority_git_commit':commit,'authority':a,'recovered_receipt_hashes':recovered,'receipt_pin_limit':'Computed recovered actual receipt hashes; lane reference receipt pins requested. Export manifest independently reference-bound by coordinator.','actual_receipts':receipts,'own_checks':['Read-only full74 chain without lock/submit/replay/export mutating entry points','Exact base72 then071b then072 intermediate and final snapshot bytes','Owner3 and CURRENT final unchanged across check','Both161-payload export directories hashes and bytes reconstructed from final state','Authorization bytes equal git825ca6fe blob; explicit root authority and sole L04 executor','437/442/450 and count clarification exact pins; inherited ND121 files dereferenced'],'idempotence_limit':'Both idempotence receipts inspected and pinned; no resubmission performed. Current final snapshot and ordered accepted chain establish current no-regression state; historical no-regression execution remains lane receipt evidence.','qualifications':{'source437_limits':provenance['delegated437_source_intake']['limits'],'comparison442_limits':provenance['delegated442_intake']['limits'],'original_findings':provenance['delegated442_intake']['original_findings'],'repair450_residuals':provenance['delegated450_intake']['residuals'],'repair450_limits':provenance['delegated450_intake']['limits'],'count_clarification':clarification,'dereferenced_ND121_policies':policies,'actual_transition':'Earlier UNPROMOTED labels remain historical. Own actual state check now verifies authorized canonical final; publication still pending separate exact audit.','P1_resolution':'Same-comparator bounded repair only; four quoted occurrences represented by12 records. Reader R1-R4, unresolved U1-U3 and granularity G1 retained; no fresh semantic reading or human certification.'},'publication':'pending; additive exact publication check required','source_total_unchanged':3016,'new_review_effort':0,'credit_awarded':0,'admission':False,'canonical_writes':0}
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump({'files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']},'publication':'pending'},f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'receipt_hashes':recovered,'snapshot':FINAL,'exports_payloads_each':161,'completed_each_layer':1125,'publication':'pending'}))
