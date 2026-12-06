import json,hashlib,sys,importlib.util,collections
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/nedarim/detached_20261206_075')
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20c_20261206')
ROOT=next(x for x in P.parents if (x/'research/bavli_production_v1/runner.py').exists())
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(n,x): (D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run():
 bindings={}
 for folder,file,h in [(P,'FREEZE_075.json','00fdbc999e7d5774d48760bc4d5b42cfbec01a771cfe0d99fab8c6e42c320249'),(R,'FINAL_MANIFEST.json','cbd3f78463b0977d8b8fd2a8c14df5585b12492c1c91ff64a78c95225b0feae8')]:
  assert sha(folder/file)==h;bindings[str(folder/file)]=h
  for n,v in read(folder/file)['files'].items(): assert sha(folder/n)==v;bindings[str(folder/n)]=v
 for n,h in read(R/'INITIAL_FREEZE.json')['sha256'].items():assert sha(R/n)==h
 job=read(ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json')
 for x in job['common_documents']+[job['source'],job['original_source_schema'],job['native_validator']]:assert sha(x['path'])==x['sha256'];bindings[x['path']]=x['sha256']
 spec=importlib.util.spec_from_file_location('native',job['native_validator']['path']);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 contract=read(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')
 for n,h in contract['production_files'].items():assert sha(ROOT/n)==h;bindings[str(ROOT/n)]=h
 j,ss=m.load(J)
 baseh=read(P/'FREEZE_075.json')['base_snapshot_sha256'];base=read(J/'snapshots'/f'{baseh}.json');assert sha(J/'snapshots'/f'{baseh}.json')==baseh
 assert len(base['proposals'])==76
 s=m.empty()
 for h in base['proposals']:
  f=J/'proposals'/f'{h}.json';assert sha(f)==h
  prev=s['proposals'];s=m.validate_apply(s,read(f),ss,j);s['proposals']=prev+[h]
 assert m.encoded(s)==(J/'snapshots'/f'{baseh}.json').read_bytes()
 pp=read(P/'proposal_075.json');cand=m.validate_apply(s,pp,ss,j);cand['proposals']=base['proposals']+[sha(P/'proposal_075.json')]
 assert m.sha(m.encoded(cand))=='48c4ca81e3f8e96b71f0c32946ccbe5e61fa6e39b1fe25332fb3433d5d9e09a4'
 m.HERE=Path(job['common_documents'][1]['path']).parent
 ip=read(R/'initial.native.json');aj={k:ip[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
 rs=m.validate_apply(m.empty(),ip,ss,aj);rs=m.validate_apply(rs,read(R/'additive.native.json'),ss,aj)
 core={x['id'] for x in job['source_coordinate_manifest']}; cells={(x,l) for x in core for l in job['required_layers']}
 checks={}
 for name,state in [('producer',cand),('reader',rs)]:
  active={x['id']:x for x in state['records'] if x['release_state']=='valid'}
  for x in active.values():
   c=x['content'];deps=list(x['links'])
   for e in x['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
   if x['layer']=='attributions':assert active[c['scope']]['layer'] in ['utterances','claims'];deps+=[c['scope']]
   if x['layer']=='positions':assert active[c['claim_id']]['layer']=='claims';deps+=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
   if x['layer']=='edges':deps+=[c['source_id'],c['target_id']]
   assert all(d in active and d in x['links'] for d in deps)
   assert not x['ml_eligible']
  cc=[x for x in state['coverage'] if x['segment_id'] in core];assert len(cc)==160 and {(x['segment_id'],x['layer']) for x in cc}==cells
  for c in cc:
   expected={x['id'] for x in active.values() if (x['layer']==c['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in x['evidence'])}
   assert (c['layer']=='reconciliation' and not c['record_ids'] and c['rationale'].strip()) or set(c['record_ids'])==expected,(name,c['layer'],c['segment_id'])
  checks[name]={'active_records':len(active),'core_cells':len(cc),'tails':state['open_tails'],'new_or_reader_records_by_layer':dict(collections.Counter(x['layer'] for x in (pp['records'] if name=='producer' else active.values())))}
 assert cand['open_tails']==['nd.r075.derivation.s']
 assert set(m.report(cand,ss)['completed_by_layer'].values())=={1165}
 assert set(m.report(cand,ss)['next_unprocessed_by_layer'].values())=={'Nedarim 67b:6'}
 ci={x['id']:x for x in cand['records']};assert all(ci[old['id']]==old for old in base['records'])
 return dict(status='PASS',actual_start_utc='2026-12-06 19:16:36 UTC',bindings=bindings,full76_replay=True,candidate_sha256=m.sha(m.encoded(cand)),checks=checks),pp,rs,job,ss
if __name__=='__main__':
 result,*_=run()
 if '--write' in sys.argv:dump('MECHANICAL_CHECKS.json',result)
 else:
  assert read(D/'MECHANICAL_CHECKS.json')==result
  if (D/'MANIFEST.json').exists():
   for n,h in read(D/'MANIFEST.json')['files'].items():assert sha(D/n)==h
 print(json.dumps(result['checks'],ensure_ascii=False))
