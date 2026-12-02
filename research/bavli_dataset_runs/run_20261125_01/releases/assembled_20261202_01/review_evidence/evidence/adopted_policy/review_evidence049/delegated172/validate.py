import sys,pathlib,json,hashlib
sys.dont_write_bytecode=True
OUT=pathlib.Path(__file__).parent
R=OUT.parent
P=pathlib.Path('F:/Sefaria_QA/sanhedrin_20261130_20')
PACK=P/'full_chain_packet'
ROOT=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner
sys.path.insert(0,str(ROOT/'research/bavli_integration_release_v2'))
import admission
def read(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
checks=[]
def check(name,ok):
 checks.append({'check':name,'pass':bool(ok)})
 if not ok: raise ValueError(name)
for rel,h in read(P/'packet_manifest.json').items(): check('packet '+rel,sha(PACK/rel)==h)
auth=read(P/'frozen/authorization.json');compat=read(P/'frozen/compatibility_receipt.json')
check('authorization hash',sha(P/'frozen/authorization.json')=='d36d9e6668712882d9971fb8772dcaa2c6a55e38fbdded70ff326988cce39ed0')
check('compatibility hash',sha(P/'frozen/compatibility_receipt.json')=='ce4ca4f2efd74c223a24f7f101c885ad61e2861a286643143e6fbaa6e10127a3')
check('runner pin',sha(pathlib.Path(runner.__file__))==compat['runner_sha256'])
check('gateway pin',sha(pathlib.Path(admission.__file__))==auth['gateway_code_sha256'])
check('reading pin',sha(R/'delegated167/reading.json')=='6b1000297351c2ec7dcffb6338e13ee28d655698b7ac00239c4215a19136e85c')
job=read(R/'jobs/bavli_sanhedrin_targeted167.json')
for pin in [job['source'],job['original_source_schema'],job['frozen_plan']]+job['common_documents']: check('input '+pin['path'],sha(pin['path'])==pin['sha256'])
check('scope',auth['core_refs']==job['core_refs'])
check('ownership',read(PACK/'OWNER.json')=={'owner':'/root/sanhedrin','epoch':2})
j,segs=runner.load(PACK)
target='a36e77f13437f5c466f508bf0c46bcbfff36ad06345d94a2c1e90c493e6f97a8'
accepted=read(PACK/'snapshots'/f'{target}.json')
state=runner.empty();chain=[]
for h in accepted['proposals']:
 p=read(PACK/'proposals'/f'{h}.json')
 owner=read(PACK/'OWNER.json') if p['epoch']==2 else read(PACK/'ownership_history'/f"{p['epoch']}.json")
 check('proposal owner '+h,owner=={'owner':p['owner'],'epoch':p['epoch']})
 previous=state['proposals'];state=runner.validate_apply(state,p,segs,j);state['proposals']=previous+[h]
 sh=runner.sha(runner.encoded(state));check('intermediate '+sh,sha(PACK/'snapshots'/f'{sh}.json')==sh)
 chain.append({'proposal_sha256':h,'snapshot_sha256':sh,'owner':p['owner'],'epoch':p['epoch']})
check('four proposals',len(chain)==4)
check('designated base',chain[-2]['snapshot_sha256']==auth['base_snapshot_sha256'])
check('actual final proposal',chain[-1]['proposal_sha256']=='536b5dc33af2852ebddd2578861db5c883548b4c37128ef2d6c85565bbd03338')
check('exact successor replay',runner.encoded(state)==runner.encoded(accepted) and runner.sha(runner.encoded(state))==target)
check('scope coverage',set(c['segment_id'] for c in p['coverage'])=={s['id'] for s in segs.values() if s['ref'] in auth['core_refs']})
gate=admission.check_prerequisites(state['coverage'],list(segs));check('coordinate prerequisites',gate['pass'])
prep=read(P/'frozen/preparation_receipt.json')
for name,h in prep['artifact_sha256'].items():check('frozen companion '+name,sha(P/'frozen'/name)==h)
check('frozen proposal binding',sha(P/'frozen/proposal.json')==chain[-1]['proposal_sha256'])
check('frozen candidate binding',sha(P/'frozen/candidate_snapshot.json')==target)
check('omission observations binding',sha(P/'frozen/omission_observations.json')==compat['omission_observations_sha256'])
for obs in read(P/'frozen/omission_observations.json'):
 e=obs['source_evidence'];check('omission span '+obs['ref'],segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'])
check('idempotency read-only predicate',chain[-1]['proposal_sha256'] in state['proposals'])
def files(path):return {f.relative_to(path).as_posix():sha(f) for f in path.rglob('*') if f.is_file()}
check('provided deterministic exports match',files(P/'export_a')==files(P/'export_b'))
expected={layer+'.jsonl':b''.join(runner.encoded(r) for r in state['records'] if r['layer']==layer) for layer in runner.LAYERS[:-1]}
expected['coverage.json']=runner.encoded(state['coverage'])
expected['qualification.json']=runner.encoded(dict(snapshot_sha256=target,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'))
expected['unresolved.json']=runner.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in state['records'] if r['uncertainty']])
active=[r for r in state['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])]
 expected['per_sugya/'+runner.sha(sug['id'].encode())+'.json']=runner.encoded(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
for folder in ['export_a','export_b']:
 actual={k:v for k,v in files(P/folder).items() if k!='manifest.json'}
 check(folder+' complete reconstructed export',actual=={k:runner.sha(v) for k,v in expected.items()})
for folder in ['export_a','export_b']:
 for layer in runner.LAYERS[:-1]:check(folder+' exact '+layer,(P/folder/(layer+'.jsonl')).read_bytes()==b''.join(runner.encoded(r) for r in state['records'] if r['layer']==layer))
 check(folder+' coverage',(P/folder/'coverage.json').read_bytes()==runner.encoded(state['coverage']))
 check(folder+' manifest target',read(P/folder/'manifest.json')['snapshot_sha256']==target)
 for rel,h in read(P/folder/'manifest.json')['files'].items():check(folder+' manifest '+rel,sha(P/folder/rel)==h)
reading=read(R/'delegated167/reading.json');refmap={s['ref']:s for s in segs.values()}
for rec in reading['records']:
 for e in rec['evidence']:check('reader span '+rec['id'],refmap[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'])
result={'status':'PASS','method':'Read-only exact designated snapshot replay using pinned validate_apply; no replay/submit/export lock or producer mutation. Idempotency predicate checked, submit not invoked. Provided export bytes checked against reconstructed state.','chain':chain,'report':runner.report(state,segs),'checks':checks,'full_admission':False,'eligibility_change':False,'human_certification':False}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','checks':len(checks),'chain':chain,'report':result['report']}))
