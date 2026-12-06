from pathlib import Path
import json,hashlib,sys
O=Path(__file__).parent; R=O.parent; D=Path('F:/Sefaria_QA/readiness_20261202_cycle3/L02_sotah/detached'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah'); pins={};checks=[]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): pins[str(p)]=sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b): checks.append({'check':n,'pass':bool(b)}); assert b,n
def write(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
expected={'V2_RECEIPT.json':'e8704c6ff757c4902f1a0dea2da65a28833dfb91ee27bc177cd2a1037c0b60ec','candidate_epoch4_v2.json':'5b82faf4d6fb9c319b3d87ff0109ec4453c3a344abf43e5d59e25ca901c25f0a','predicted_snapshot_v2.json':'dd0882d98b12fd664931943d42991dd71a64ebd6c4627e428356cf514b39f32a'}
for f,h in expected.items(): ck(f,sha(D/'v2'/f)==h)
ck('parent authority pin',sha(D.parent/'PARENT_V2_REPAIR_RECEIPT.json')=='8d93cf4886f83171a8d766a360473dc6d77428324e7df3d2fa0f055ee6ff202b');read(D.parent/'PARENT_V2_REPAIR_RECEIPT.json')
receipt=read(D/'v2/V2_RECEIPT.json')
for f,h in receipt['files'].items(): ck('file '+f,sha(D/'v2'/f)==h); pins[str(D/'v2'/f)]=h
prior=read(R/'delegated301_comparison/HASH_MANIFEST.json')
ck('265 manifest',sha(R/'delegated301_comparison/HASH_MANIFEST.json')=='e169ba108063ef013534adf08434a964af3ce53c79136155bfb8e3bf0e32e806')
for f,h in prior['files'].items(): ck('265 preserved '+f,sha(R/'delegated301_comparison'/f)==h)
oldcheck=read(R/'delegated301_comparison/presemantic_validation.json')
historical_lock_differences=[]
for p,h in oldcheck['pins'].items():
 if Path(p).name=='.lock':
  if sha(p)!=h: historical_lock_differences.append({'path':p,'prior_sha256':h,'current_sha256':sha(p),'qualification':'Operational lock bytes changed since 265; excluded from immutable-artifact equality. Current invocation before/after still checked.'})
 else: ck('original pinned '+p,sha(p)==h)
a=read(D/'candidate_epoch4.json'); b=read(D/'v2/candidate_epoch4_v2.json'); aa={r['id']:r for r in a['records']};bb={r['id']:r for r in b['records']}
revised=['sot.c3.'+s for s in ['uq42','aq42','u42','c42','a42','p42','e42','e42proof','p43']]
ck('exact revised IDs no additions',set(aa)-set(bb)==set(revised) and set(bb)-set(aa)=={s+'.v2' for s in revised})
ck('229 unchanged records',len(set(aa)&set(bb))==229 and all(aa[k]==bb[k] for k in set(aa)&set(bb)))
ck('prior uncertainty retained',all(all(u in bb[k+'.v2']['uncertainty'] for u in aa[k]['uncertainty']) for k in revised))
write('EXACT_RECORD_DELTA.json',{'revised':[{'old':aa[k],'new':bb[k+'.v2']} for k in revised],'added':[]})
ck('p43 shared question',bb['sot.c3.p43.v2']['content']['question_id']=='sot.c3.q38')
ck('c42 substantive content unchanged',aa['sot.c3.c42']['content']==bb['sot.c3.c42.v2']['content'])
for k in ['a42','aq42']:
 c=bb['sot.c3.'+k+'.v2'];ck('inferred candidate '+k,c['content']['candidates']==['רב יוסף'] and 'unnamed' in c['content']['surface'] and bool(c['uncertainty']) and len(c['evidence'])==3)
for k in ['u42','uq42','p42']:ck('inference qualification '+k,bool(bb['sot.c3.'+k+'.v2']['uncertainty']))
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1');sys.path.insert(0,str(rd));import runner as run
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()};j,segs=run.load(J); basehash=receipt['base_snapshot_sha256'];base=read(J/'snapshots'/(basehash+'.json'));ck('canonical pointer',read(J/'CURRENT.json')['snapshot_sha256']==basehash=='b357bcab4904703d5b35d52803d8557e2a5873acbad9bc3ece7965a9c7e861e9');ck('owner',read(J/'OWNER.json')=={'owner':'/root/sanhedrin','epoch':4})
state=run.empty()
for h in base['proposals']:
 q=read(J/'proposals'/(h+'.json'));ck('proposal hash '+h,sha(J/'proposals'/(h+'.json'))==h);prev=state['proposals'];state=run.validate_apply(state,q,segs,j);state['proposals']=prev+[h]
ck('11 chain base replay',len(base['proposals'])==11 and run.encoded(state)==run.encoded(base));state=run.validate_apply(state,b,segs,j);state['proposals']=base['proposals']+[expected['candidate_epoch4_v2.json']];ck('predicted bytes',run.encoded(state)==(D/'v2/predicted_snapshot_v2.json').read_bytes())
ck('160 exact coverage',len(b['coverage'])==160 and {(x['segment_id'],x['layer']) for x in a['coverage']}=={(x['segment_id'],x['layer']) for x in b['coverage']})
obs=read(D/'v2/exact_cell_observations_v2.json'); ck('160 observations',len(obs['cells'])==160)
for cell in obs['cells']:
 ck('observation source '+cell['ref']+cell['layer'],cell['source_text_sha256']==segs[cell['segment_id']]['text_sha256'])
 for f in cell['findings']:
  r=bb[f['record_id']];ck('observation binding '+r['id'],f['content']==r['content'] and all(e in r['evidence'] for e in f['evidence']))
for r in b['records']:
 for e in r['evidence']: ck('quote '+r['id'],segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'])
ck('canonical unchanged',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()})
write('MECHANICAL_CHECKS.json',{'status':'PASS','checks':checks,'pins':pins,'base_chain':base['proposals'],'historical_lock_differences':historical_lock_differences})
old=read(R/'delegated301_comparison/VERDICT.json')
write('VERDICT.json',{'status':'PASS_BOUNDED_CANDIDATE_REPAIR','mode':'Same comparator independent NONBLIND source recheck','proposal_sha256':expected['candidate_epoch4_v2.json'],'predicted_snapshot_sha256':expected['predicted_snapshot_v2.json'],'requests':[{'id':'S301-01','verdict':'PASS','record':'sot.c3.p43.v2','reason':'Second report remains an alternative, now position-bound to existing q38. Claim and distinction unchanged.'},{'id':'S301-02','verdict':'PASS','records':[s+'.v2' for s in revised if s!='sot.c3.p43'],'reason':'Unnamed reply surface separated from contextual Rav Yosef candidate. Evidence binds named Yosef at5b8, Abaye challenge and actual unnamed reply marker at5b9; linked utterances/position qualify inference. Get/chalitzah content and conditional force unchanged.'}],'source_bindings':[segs[x] for x in ['seg_e1e214bb88e4ba12d9e1','seg_5c44d23ddb3e58b6feb8','seg_e554f4a95c7d391109e3']],'delta':{'unchanged':229,'revised':9,'added':0,'core_cells':160,'dependent_cells':receipt['changed_cells']},'semantic_delta_assessment':'All nine replacements independently reviewed: requested position question/inferred-speaker changes and necessary c42/u42 dependency renaming only. Prior uncertainties retained. New source spans at5b8 attribution cell are evidence context, not new core credit. No new propositions or forced identity resolution.','preserved_limitations':old['preserved_disagreements_and_limitations'],'preserved_uncertainty':old['preserved_uncertainty'],'original_301_verdict_preserved':'v1 REWORK_TARGETED retained; v2 resolves only its two requests','independently_checked':'Exact pins, original artifacts, record delta, every quoted source offset, observation findings, native typed application, full11historical chain and exact base+v2 snapshot bytes, unchanged canonical tree during invocation. Producer PASS claims not substituted for checks.','credits':{'source':0,'comparison':0,'repair':0},'admission':False,'eligibility':False,'promotion':False,'qualification':'Candidate-only bounded repair PASS; no actual successor or publication claim. Source285 initial and reader limitations preserved.'})
write('HASH_MANIFEST.json',{'files':{f.name:sha(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='HASH_MANIFEST.json'}})
print('VERDICT',sha(O/'VERDICT.json'));print('MANIFEST',sha(O/'HASH_MANIFEST.json'))
