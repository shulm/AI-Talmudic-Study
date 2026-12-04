from pathlib import Path
import json,hashlib,sys
O=Path(__file__).parent;R=O.parent;D=Path('F:/Sefaria_QA/readiness_20261202_cycle4/L02_sotah/detached');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');pins={};checks=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):pins[str(p)]=sha(p);return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def write(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
receipt=read(D/'v2/V2_RECEIPT.json');parent=read(D.parent/'PARENT_V2_REPAIR_RECEIPT.json');ck('parent receipt binding',parent['receipt_sha256']==sha(D/'v2/V2_RECEIPT.json'))
for f,v in receipt['files'].items():ck('v2 '+f,sha(D/'v2'/f)==v);pins[str(D/'v2'/f)]=v
ck('proposal pin',receipt['candidate_sha256']=='62a13c68ad39c410584c2dde92b3d8cc647fc35c560e08d93d9ffcdc7d480f72');ck('snapshot pin',receipt['predicted_snapshot_sha256']=='2d3f66f86db4c2414ef8e97aabb8e64a5795161c1193698e9d0c8cc4a1804134')
for folder,mname in [('delegated351_comparison','HASH_MANIFEST.json'),('delegated354_intake','ADDITIVE_MANIFEST.json'),('delegated327_source','freeze_manifest.json')]:
 m=read(R/folder/mname);files=m.get('files',m);entries=files.items() if isinstance(files,dict) else [(x['path'],x['sha256']) for x in files]
 for f,v in entries:
  if isinstance(v,dict):v=v['sha256']
  ck('preserved '+folder+'/'+f,sha(Path(f) if Path(f).is_absolute() else R/folder/f)==v)
ck('351freeze exact',sha(R/'delegated351_comparison/HASH_MANIFEST.json')=='d0c8b8c6532ac54b75ff1c4aa1f35169428ea7e00c55e52a14ac662921f588fe')
a=read(D/'candidate_epoch4.json');b=read(D/'v2/candidate_epoch4_v2.json');aa={r['id']:r for r in a['records']};bb={r['id']:r for r in b['records']};revised={'sot.c4.'+s for s in ['t17','report17','p18','p19']};added={'sot.c4.v2.'+role+str(n) for role in ['authority','reporter'] for n in range(18,25)}
ck('exact4revised14added',set(aa)-set(bb)==revised and set(bb)-set(aa)=={k+'.v2' for k in revised}|added);ck('224unchanged',len(set(aa)&set(bb))==224 and all(aa[k]==bb[k] for k in set(aa)&set(bb)));ck('uncertainty preserved',all(set(aa[k]['uncertainty'])<=set(bb[k+'.v2']['uncertainty']) for k in revised))
for n in range(18,25):
 for role,candidate,typ in [('authority','רב ששת','quoted_authority'),('reporter','רב עמרם','transmitter')]:
  rr=bb['sot.c4.v2.'+role+str(n)];ck('qualified provenance '+rr['id'],rr['content']['candidates']==[candidate] and rr['content']['role']==typ and 'sot.c4.c'+str(n) in rr['links'] and any('not represented as a new verbatim' in u for u in rr['uncertainty']))
 for prefix in ['c','u','a']:ck('anonymous/formulation unchanged '+prefix+str(n),aa['sot.c4.'+prefix+str(n)]==bb['sot.c4.'+prefix+str(n)])
write('EXACT_DELTA.json',{'revised':[{'old':aa[k],'new':bb[k+'.v2']} for k in sorted(revised)],'added':[bb[k] for k in sorted(added)]})
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()};sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1');import runner
j,segs=runner.load(J);ck('current base',read(J/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']=='dd0882d98b12fd664931943d42991dd71a64ebd6c4627e428356cf514b39f32a');ck('owner4',read(J/'OWNER.json')=={'epoch':4,'owner':'/root/sanhedrin'});base=read(J/'snapshots'/(receipt['base_snapshot_sha256']+'.json'));state=runner.empty()
for ph in base['proposals']:
 pp=read(J/'proposals'/(ph+'.json'));ck('proposal '+ph,sha(J/'proposals'/(ph+'.json'))==ph);prior=state['proposals'];state=runner.validate_apply(state,pp,segs,j);state['proposals']=prior+[ph]
ck('12historical replay',len(base['proposals'])==12 and runner.encoded(state)==runner.encoded(base));state=runner.validate_apply(state,b,segs,j);state['proposals']=base['proposals']+[receipt['candidate_sha256']];ck('v2exact snapshot',runner.encoded(state)==(D/'v2/predicted_snapshot_v2.json').read_bytes());sr={r['id']:r for r in state['records']};ck('1627prior unchanged',len(base['records'])==1627 and all(sr[r['id']]==r for r in base['records']))
ck('same160cells',len(b['coverage'])==160 and {(c['segment_id'],c['layer']) for c in a['coverage']}=={(c['segment_id'],c['layer']) for c in b['coverage']});oldcells={(c['segment_id'],c['layer']):c for c in a['coverage']};changed=[(c['segment_id'],c['layer']) for c in b['coverage'] if oldcells[(c['segment_id'],c['layer'])]!=c];ck('changedcells exact',set(changed)=={tuple(x) for x in receipt['changed_cells']})
for r in b['records']:
 for e in r['evidence']:ck('quote '+r['id'],segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'])
obs=read(D/'v2/exact_cell_observations_v2.json');ck('160observations',len(obs['cells'])==160)
for cell in obs['cells']:
 ck('obs source',cell['source_text_sha256']==segs[cell['segment_id']]['text_sha256'])
 for f in cell['findings']:ck('obs binding '+f['record_id'],f['content']==sr[f['record_id']]['content'] and all(e in sr[f['record_id']]['evidence'] for e in f['evidence']))
dep=read(D/'v2/dependency_inventory_v2.json')
for item in dep['dependencies']:
 r=bb[item['record_id']];targets=set(r['links'])|{v for k,v in r['content'].items() if k in ['claim_id','question_id','source_id','target_id'] and v};ck('dependency exact '+r['id'],set(item['new_dependencies'])==targets&set(bb) and set(item['accepted_base_dependencies'])==targets-set(bb))
for item in dep['reused_context_records']:ck('8reused context hash '+item['id'],hashlib.sha256(runner.encoded(sr[item['id']])).hexdigest()==item['record_sha256'])
ck('canonical unchanged',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()});old=read(R/'delegated351_comparison/VERDICT.json')
write('CHECKS.json',{'checks':checks,'pins':pins,'base_chain':base['proposals'],'changed_cells':changed})
write('VERDICT.json',{'status':'PASS_BOUNDED_CANDIDATE_REPAIR','mode':'Same351 comparator independent NONBLIND narrow recheck','proposal_sha256':receipt['candidate_sha256'],'snapshot_sha256':receipt['predicted_snapshot_sha256'],'receipt_sha256':sha(D/'v2/V2_RECEIPT.json'),'parent_receipt_sha256':sha(D.parent/'PARENT_V2_REPAIR_RECEIPT.json'),'finding':'S351-01 resolved','semantic_assessment':'Four revised records and fourteen added authority/reporter records restore contextual Sheshet/Amram provenance for c18-c24. Anonymous utterance/attribution wording and original claims remain unchanged; explicit uncertainty prevents construing each dialectical sentence as new verbatim named speech. p18/p19 holders qualified as reported authority. Later6b14 supports result, not original reason; no new core credit.','source_evidence':[s for s in segs.values() if s['ref'] in ['Sotah 6a:10','Sotah 6a:11','Sotah 6a:12','Sotah 6b:14']],'delta':{'unchanged':224,'revised':4,'added':14,'new_records':242,'reused':8,'inherited_unchanged':1627,'cells':160},'independently_checked':'Exact input/manifest hashes; original351/354/327 artifacts; exact delta/uncertainty; quote offsets; affectedcell observations/dependency inventories; full12historical base replay and base+v2 exact snapshot; canonical unchanged.','preserved_qualifications':old['reader_disagreements'],'prior_qualifications':old['preserved_prior_qualifications'],'original_status':'351 v1 REWORK_TARGETED retained; only exactv2 repair passes','new_credits':0,'promotion':False,'admission':False,'eligibility':False,'qualification':'Candidate-only scoped repair PASS, no actual successor or publication claim.'})
write('MANIFEST.json',{'files':{f.name:sha(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}});print('VERDICT',sha(O/'VERDICT.json'));print('MANIFEST',sha(O/'MANIFEST.json'))
