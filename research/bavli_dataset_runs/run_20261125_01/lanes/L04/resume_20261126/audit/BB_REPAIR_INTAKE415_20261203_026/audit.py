from pathlib import Path
import json,hashlib,sys,copy,collections,datetime
O=Path(__file__).parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';D=L/'bava_batra/detached_20261203_037';C=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20_20261203/comparisons');J=C.parent.parent/'bavli_bava_batra';pins={};checks=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):pins[str(p)]=sha(p);return json.loads(p.read_text(encoding='utf-8-sig'))
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def pin(p,h):ck('pin '+str(p),sha(p)==h);pins[str(p)]=h
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
queue=rd(R/'BAVA_BATRA_REPAIR_QUEUE_415.json');request=L/'audit/BB_RECHECK039_20261203_022/PROMOTION_REQUEST.json';pin(request,queue['promotion_request_sha256']);req=rd(request)
for n in ['038','039']:
 pin(C/f'RECHECK_FREEZE_{n}.json',queue['recheck'+n]);m=rd(C/f'RECHECK_FREEZE_{n}.json')
 for f,h in m['files'].items():pin(C/f,h)
 for f,h in m['inputs'].items():pin(D/f,h)
for folder in ['delegated408_intake']:
 for f,h in rd(R/folder/'MANIFEST.json')['files'].items():pin(R/folder/f,h)
for n in ['037','038','039']:
 for f,h in rd(D/f'FREEZE_{n}.json')['files'].items():pin(D/f,h)
v38=rd(C/'RECHECK_038.json');v39=rd(C/'RECHECK_039.json');orig=rd(R/'delegated408_intake/audit.json');authority=rd(D/'AUTHORIZATION_021.json');neutral=rd(L/'audit/BB_NEXT20_CAPACITY_20261203_005/NEUTRAL_JOB_V2.json')
for x in neutral['common_documents']+[neutral['source'],neutral['original_source_schema'],neutral['native_validator']]:pin(Path(x['path']),x['sha256'])
before={str(p):sha(p) for p in J.rglob('*') if p.is_file()};basehash=authority['base_snapshot_sha256'];ck('actual base pointer',rd(J/'CURRENT.json')['snapshot_sha256']==basehash);owner=rd(J/'OWNER.json');ck('owner epoch3',owner['epoch']==3);basepath=J/'snapshots'/(basehash+'.json');pin(basepath,basehash);state=rd(basepath)
sys.dont_write_bytecode=True;sys.path.insert(0,str(W/'research/bavli_production_v1'));import runner
job,segs=runner.load(J);ck('base317',set(runner.report(state,segs)['completed_by_layer'].values())=={317});chain=[];states=[];props=[]
for n,name in [('037','PROPOSAL_037.json'),('038','REPAIR_PROPOSAL_038.json'),('039','REPAIR_PROPOSAL_039.json')]:
 p=rd(D/name);props.append(p);h=sha(D/name);prior=state['proposals'];state=runner.validate_apply(state,p,segs,job);state['proposals']=prior+[h];ck('native exact '+n,runner.encoded(state)==(D/f'DETACHED_SNAPSHOT_{n}.json').read_bytes());chain.append(h);states.append(copy.deepcopy(state))
ck('exact final target',sha(D/'DETACHED_SNAPSHOT_039.json')==queue['candidate']);ck('337 each8',len(runner.report(state,segs)['completed_by_layer'])==8 and set(runner.report(state,segs)['completed_by_layer'].values())=={337})
core={x['segment_id'] for x in props[0]['coverage']};ck('20 cores160',len(core)==20 and len(props[0]['coverage'])==160)
def deps(r):
 c=r['content'];d=set(r['links'])
 for k in {'attributions':['scope'],'positions':['claim_id','question_id'],'edges':['source_id','target_id']}.get(r['layer'],[]):
  if c.get(k):d.add(c[k])
 return d
delta=[]
for stage in [1,2]:
 p=props[stage];old={r['id']:r for r in states[stage-1]['records']};now={r['id']:r for r in states[stage]['records']};mapping={r['supersedes']:r['id'] for r in p['records'] if r.get('supersedes')};adds=[r['id'] for r in p['records'] if not r.get('supersedes')];receipt=rd(D/f'RECEIPT_0{37+stage}.json');ck('mapping exact '+str(stage),mapping==receipt['mapping']);ck('counts '+str(stage),(len(mapping),len(adds))==((40,4) if stage==1 else (29,0)))
 for rid,r in old.items():
  if rid not in mapping:ck('unchanged '+str(stage)+rid,now[rid]==r)
  else:ck('superseded history '+rid,now[rid]['release_state']!='valid' and now[rid]['content']==r['content'] and now[rid]['evidence']==r['evidence'])
 active={k:r for k,r in now.items() if r['release_state']=='valid'};effective={k:r for k,r in active.items() if any(e['segment_id'] in core for e in r['evidence'])}
 for rid,r in effective.items():
  ck('active dependencies '+str(stage)+rid,deps(r)<=active.keys() and not deps(r)&mapping.keys())
  for e in r['evidence']:ck('quote '+rid,segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'])
 for c in p['coverage']:
  wanted={rid for rid,r in active.items() if (c['layer']=='reconciliation' or r['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in r['evidence'])};ck('reverse coverage '+str(stage)+str((c['segment_id'],c['layer'])),set(c['record_ids'])==wanted)
 ck('same160 keys '+str(stage),len(p['coverage'])==160 and {(c['segment_id'],c['layer']) for c in p['coverage']}=={(c['segment_id'],c['layer']) for c in props[0]['coverage']})
 delta.append({'stage':38+stage-1,'mapping':mapping,'additions':adds,'active_core_records':len(effective)})
 if stage==2:
  nf=v38['new_findings'][0];ck('29 reverse closure',set(mapping)==set(nf['reverse_dependency_ids']));edits=[]
  for r in p['records']:
   a=old[r['supersedes']];expected=copy.deepcopy(a);expected['links']=[mapping.get(i,i) for i in expected['links']]
   for k in ['scope','claim_id','question_id','source_id','target_id']:
    if isinstance(expected['content'].get(k),str):expected['content'][k]=mapping.get(expected['content'][k],expected['content'][k])
   if r['layer']=='utterances':
    ck('old qualifier '+r['id'],a['content']['textual_voice']=='בית שמאי — quoted collective argument');expected['content']['textual_voice']='בית שמאי';expected['content']['discourse_role']+='; quoted collective argument';edits.append(r['id'])
   for k in ['layer','content','links','evidence','origin','uncertainty']:ck('039 exact allowed delta '+r['id']+k,r[k]==expected[k])
  ck('six identity edits',len(edits)==6);ck('039 tails unchanged',states[2]['open_tails']==states[1]['open_tails'])
ck('canonical unchanged entire invocation',before=={str(p):sha(p) for p in J.rglob('*') if p.is_file()})
save('audit.json',{'status':'PASS_BOUNDED_REPAIR_TECHNICAL_INTAKE','candidate_sha256':queue['candidate'],'ordered_proposals':chain,'native_own_scope':'Independent pinned actual317 snapshot plus ordered037/038/039 exact byte replay; earlier historical base chain not replayed.','canonical_base_sha256':basehash,'canonical_owner':owner,'candidate_completed_each_pass':337,'core_cells':160,'deltas':delta,'checks':checks,'original408_sha256':sha(R/'delegated408_intake/audit.json'),'original408_findings':orig['original_comparison'],'attributed_semantic_recheck038':v38,'attributed_semantic_recheck039':v39,'limitations':['Not fresh semantic review; repair semantic judgments attributed original independent comparator.','Original408 REWORK and038 N03801 six identity qualifiers retained, no retroactive PASS.','039 is exactly29 dependency replacements with six identity/discourse moves, no additions; other evidence/uncertainties preserved.','Reader R01-R04, S01, reader-side S02, G01/G02 and inherited historical prose attribution scope exception remain; no global typed-scope or whole-window semantic closure.','No source/comparison credit, promotion, admission, eligibility or canonical writes.'],'new_credit':0,'admission':False,'eligibility':False,'canonical_writes':0,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});save('INPUT_HASHES.json',pins);save('MANIFEST.json',{'files':{p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='MANIFEST.json'}});print('AUDIT',sha(O/'audit.json'));print('MANIFEST',sha(O/'MANIFEST.json'))
