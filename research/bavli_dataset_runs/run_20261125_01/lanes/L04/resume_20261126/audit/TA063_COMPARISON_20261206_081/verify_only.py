from pathlib import Path
import json,sys,hashlib
P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261206_063')
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20d_20261206')
O=Path(__file__).parent
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
sys.path.insert(0,str(P.parents[6]/'bavli_production_v1'))
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_production_v1')
import runner as n
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 pins=[(P/'PACKAGE_MANIFEST.json','3e3158fef3dd067fff87e59753507750d7bcd21b8a33daf7d2598adad29bbead'),(P/'FREEZE.json','6a98746d0bdf6b28e00b96fe0b830a7bf4e4eea761f9e0946f9d68319d6d1b03'),(P/'proposal.json','e1c851791fbe5173975d63cd3078e69976ade652a5d301890a633212a0aeb7cc'),(P/'detached_snapshot.json','3fa059f1a7e66362e7e952792baddefb65b6be2b45e7bfaf71db9fa4222e7f3f'),(R/'FINAL_MANIFEST.json','5a556e2fbc664342454a15412ebb39084669a6457cc99ff57dcb87f6d05aecc1'),(R/'INITIAL_READING.json','99b72245f463dec5fcf27b3e46e0b3c52ebb94348e4d2e4ceb92591c9c152e18'),(R/'FINAL_READING.json','7e47d9641d5232e47aaac045f7008e0fecdd5e802ea53d71e4358a56a7eb1f4e')]
 for path,h in pins:assert sha(path)==h,(path,sha(path))
 for directory,manifest,key in [(P,'PACKAGE_MANIFEST.json','artifacts'),(R,'FINAL_MANIFEST.json','files'),(R,'INITIAL_FREEZE.json','files')]:
  for name,h in read(directory/manifest)[key].items():assert sha(directory/name)==h,name
 auth=read(P/'AUTHORIZATION_063.json');neutral=read(Path(auth['neutral_job']['path']))
 for entry in neutral['common_documents']+[neutral['source'],neutral['original_source_schema'],neutral['native_validator']]:assert sha(Path(entry['path']))==entry['sha256']
 qualifications=read(P/'INHERITED_QUALIFICATIONS.json')
 for e in qualifications['records']:assert sha(Path(e['path']))==e['sha256']
 job,ss=n.load(J);base=read(J/'snapshots'/(auth['base_snapshot_sha256']+'.json'));assert len(base['proposals'])==64
 history=n.empty()
 for h in base['proposals']:
  path=J/'proposals'/(h+'.json');assert sha(path)==h
  old=history['proposals'];history=n.validate_apply(history,read(path),ss,job);history['proposals']=old+[h]
 assert n.encoded(history)==n.encoded(base)
 p=read(P/'proposal.json');candidate=n.validate_apply(history,p,ss,job);candidate['proposals']=history['proposals']+[sha(P/'proposal.json')]
 assert n.encoded(candidate)==(P/'detached_snapshot.json').read_bytes()
 report=n.report(candidate,ss);assert set(report['completed_by_layer'].values())=={801};assert set(report['next_unprocessed_by_layer'].values())=={'Taanit 28a:10'}
 initial=read(R/'INITIAL_READING.json');final=read(R/'FINAL_READING.json');adds=read(R/'ADDITIONS.json')
 assert final['records']==initial['records']+adds
 for packet in [initial,final]:n.validate_apply(n.empty(),packet,ss,packet)
 core={x['id'] for x in auth['core_coordinates']};active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
 expected={(s,l) for s in core for l in n.LAYERS}
 scopes=[];closures={}
 for label,packet,A in [('producer',p,active),('reader_initial',initial,{x['id']:x for x in initial['records']}),('reader_final',final,{x['id']:x for x in final['records']})]:
  assert {(c['segment_id'],c['layer']) for c in packet['coverage']}==expected and len(packet['coverage'])==160
  seeds={x['id'] for x in packet['records']}|{i for c in packet['coverage'] for i in c['record_ids']};pending=list(seeds);closed=set(seeds)
  while pending:
   x=A[pending.pop()];c=x['content'];deps=list(x['links'])
   if x['layer']=='attributions':deps.append(c['scope']);assert A[c['scope']]['layer'] in ['claims','questions','utterances','positions']
   if x['layer']=='positions':
    deps.append(c['claim_id']);assert A[c['claim_id']]['layer']=='claims'
    if c['question_id']:deps.append(c['question_id']);assert A[c['question_id']]['layer']=='questions'
   if x['layer']=='edges':deps += [c['source_id'],c['target_id']]
   for dep in deps:
    assert dep in A and dep in x['links'],(label,x['id'],dep)
    if dep not in closed:closed.add(dep);pending.append(dep)
   for e in x['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
  closures[label]=len(closed)
  for c in packet['coverage']:
   assert c['extraction_state']=='completed'
   if c['layer']!='reconciliation':assert set(c['record_ids'])=={x['id'] for x in A.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])},(label,c)
  for sid in core:
   counts=[0]*len(ss[sid]['text'])
   for x in A.values():
    if x['layer']=='structure' and x['content']['primary']:
     for e in x['evidence']:
      if e['segment_id']==sid:
       for i in range(e['start_char'],e['end_char']):counts[i]+=1
   assert all(v==1 for v in counts),(label,sid)
 for x in active.values():
  if x['layer']=='attributions' and (x['content']['scope'] not in active or x['content']['scope'] not in x['links']):scopes.append(x['id'])
 assert len(scopes)==4
 for x in base['records']:assert x==next(y for y in candidate['records'] if y['id']==x['id'])
 assert read(J/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'] and read(J/'OWNER.json')==auth['owner']
 return dict(status='PASS_TECHNICAL_ONLY',accepted_raw_proposals_replayed=64,candidate_sha256=sha(P/'detached_snapshot.json'),core_cells_each=160,reader_additive_records=len(adds),scoped_closures=closures,inherited_scope_exceptions=scopes,historical_bindings=len(qualifications['records']),canonical_writes=0,admission=False,ml_eligible=False,limitations='No semantic completeness follows from these checks. Findings remain separately frozen.')
if __name__=='__main__':
 result=run()
 if (O/'FREEZE.json').exists():
  for name,h in read(O/'FREEZE.json')['files'].items():assert sha(O/name)==h
 print(json.dumps(result,indent=2))
