from pathlib import Path
import json,hashlib,sys
O=Path(__file__).parent; R=O.parent; D=Path('F:/Sefaria_QA/readiness_20261202_cycle2/L02_sotah/detached'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah'); pins={};checks=[]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): pins[str(p)]=sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b): checks.append({'check':n,'pass':bool(b)}); assert b,n
def write(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
expected={'V2_RECEIPT.json':'cb241d0988ac63690896ebae9077d041de89fcb86790fb8a4f431ea9b70d3f5c','candidate_epoch4_v2.json':'4801a93cd6e6f6e4e6e4838460d0374753d3cc97a1a0ab01f10216493ecbbc72','predicted_snapshot_v2.json':'b357bcab4904703d5b35d52803d8557e2a5873acbad9bc3ece7965a9c7e861e9'}
for f,h in expected.items(): ck(f,sha(D/'v2'/f)==h)
ck('parent authority pin',sha(D.parent/'PARENT_V2_REPAIR_RECEIPT.json')=='b845ee05f0606d6d11e6e5b9fd794867e0ecacc6d69867cc8879f63c18e5f2e3');read(D.parent/'PARENT_V2_REPAIR_RECEIPT.json')
receipt=read(D/'v2/V2_RECEIPT.json')
for f,h in receipt['files'].items(): ck('file '+f,sha(D/'v2'/f)==h); pins[str(D/'v2'/f)]=h
prior=read(R/'delegated265_comparison/HASH_MANIFEST.json')
ck('265 manifest',sha(R/'delegated265_comparison/HASH_MANIFEST.json')=='a9e11b81a727b2fa6b285c85d70ff71caad2645a8f188ca1d3dda03670541e9d')
for f,h in prior['files'].items(): ck('265 preserved '+f,sha(R/'delegated265_comparison'/f)==h)
oldcheck=read(R/'delegated265_comparison/presemantic_validation.json')
historical_lock_differences=[]
for p,h in oldcheck['pins'].items():
 if Path(p).name=='.lock':
  if sha(p)!=h: historical_lock_differences.append({'path':p,'prior_sha256':h,'current_sha256':sha(p),'qualification':'Operational lock bytes changed since 265; excluded from immutable-artifact equality. Current invocation before/after still checked.'})
 else: ck('original pinned '+p,sha(p)==h)
a=read(D/'candidate_epoch4.json'); b=read(D/'v2/candidate_epoch4_v2.json'); aa={r['id']:r for r in a['records']};bb={r['id']:r for r in b['records']}
revised=['sot.c2.'+s for s in ['p22','p23','c25','a25','p25','also25','e25']]; added='sot.c2.v2.support24_22'
ck('exact IDs',set(aa)-set(bb)==set(revised) and set(bb)-set(aa)=={s+'.v2' for s in revised}|{added})
ck('213 byte-value unchanged records',len(set(aa)&set(bb))==213 and all(aa[k]==bb[k] for k in set(aa)&set(bb)))
ck('uncertainty preserved',all(aa[k]['uncertainty']==bb[k+'.v2']['uncertainty'] for k in revised))
delta=[{'old':aa[k],'new':bb[k+'.v2']} for k in revised];write('EXACT_RECORD_DELTA.json',{'revised':delta,'added':bb[added]})
for k,q in [('p22','q22'),('p23','q22'),('p25','q25')]: ck(k+' question',bb['sot.c2.'+k+'.v2']['content']['question_id']=='sot.c2.'+q)
ck('conditional parity',bb['sot.c2.c25.v2']['content']['conditions']==bb['sot.c2.p25.v2']['content']['conditions'] and bool(bb['sot.c2.c25.v2']['content']['conditions']))
ck('support endpoints',bb[added]['content']=={'explicitness':'source_explicit','relation':'support','source_id':'sot.c2.c24','target_id':'sot.c2.c22'})
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1');sys.path.insert(0,str(rd));import runner as run
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()};j,segs=run.load(J); basehash=receipt['base_snapshot_sha256'];base=read(J/'snapshots'/(basehash+'.json'));ck('canonical pointer',read(J/'CURRENT.json')['snapshot_sha256']==basehash=='36781cf8ec855d72533217ef3d2acb10468c855c84a3eb48ad4781d4f36cfd96');ck('owner',read(J/'OWNER.json')=={'owner':'/root/sanhedrin','epoch':4})
state=run.empty()
for h in base['proposals']:
 q=read(J/'proposals'/(h+'.json'));ck('proposal hash '+h,sha(J/'proposals'/(h+'.json'))==h);prev=state['proposals'];state=run.validate_apply(state,q,segs,j);state['proposals']=prev+[h]
ck('10 chain base replay',len(base['proposals'])==10 and run.encoded(state)==run.encoded(base));state=run.validate_apply(state,b,segs,j);state['proposals']=base['proposals']+[expected['candidate_epoch4_v2.json']];ck('predicted bytes',run.encoded(state)==(D/'v2/predicted_snapshot_v2.json').read_bytes())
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
old=read(R/'delegated265_comparison/VERDICT.json'); source=segs['seg_d1589022ec0c8c4f4e92'];write('VERDICT.json',{'status':'PASS_BOUNDED_CANDIDATE_REPAIR','mode':'Same comparator NONBLIND independent source recheck, not new blind reading','proposal_sha256':expected['candidate_epoch4_v2.json'],'predicted_snapshot_sha256':expected['predicted_snapshot_v2.json'],'requests':[{'id':'S265-01','verdict':'PASS','record':added,'reason':'Explicit concession directly supports first sheaf interpretation; exact source quote 77:132, without naming its unresolved holder.'},{'id':'S265-02','verdict':'PASS','records':[s+'.v2' for s in revised],'reason':'Explicit q22/q25 position bindings and ear-itself limiting condition restored. Dependent attribution scopes and answer edge point to c25.v2. Source 133:257 provides question, Rav Asi/school attribution, and answer.'}],'source_full_segment':source,'delta':{'unchanged':213,'revised':7,'added':1,'coverage':160,'dependent_cells':receipt['changed_cells']},'semantic_delta_assessment':'Reviewed every changed record and dependent cell. Seven replacements contain requested question/condition changes or necessary renamed-claim references; added support edge is source-explicit. No additional substantive repair, holder resolution or uncertainty removal. Rav Asi attribution record retains its narrow analogy quote; full segment and collective attribution quote explicitly bind the speaker, not quote-alone identity evidence.','preserved_limitations':old['reader_and_interpretive_limitations'],'preserved_uncertainty':old['preserved_uncertainty'],'original_265_verdict_preserved':'REWORK_TARGETED for v1; v2 resolves only its two requested groups','independently_checked':'Input hashes, original bytes, exact delta, all quote offsets, observation findings, native typed application, full ten-proposal historical replay and exact base+v2 snapshot, unchanged canonical tree. Producer receipt PASS flags not used as independent evidence.','credits':{'source':0,'comparison':0,'repair':0},'admission':False,'eligibility':False,'promotion':False,'qualification':'Candidate-only bounded repair PASS; no actual successor or publication claim.'})
write('HASH_MANIFEST.json',{'files':{f.name:sha(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='HASH_MANIFEST.json'}})
print('VERDICT',sha(O/'VERDICT.json'));print('MANIFEST',sha(O/'HASH_MANIFEST.json'))
