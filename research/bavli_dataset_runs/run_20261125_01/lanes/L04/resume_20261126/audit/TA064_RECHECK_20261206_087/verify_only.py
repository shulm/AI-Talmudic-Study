from pathlib import Path
import sys,json,hashlib,importlib.util
O=Path(__file__).parent;C=O.parent
spec=importlib.util.spec_from_file_location('previous_comparator',C/'verify_only.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
P=v.P;R=v.R;read=v.read;sha=v.sha;n=v.n

def run():
 for name,h in [('proposal064.json','dbe1e6544711492cdc4b6739f9fb9ef167b20a7e2ab8426f8d094a4d1449f1f3'),('detached_snapshot064.json','749edd7a728490928c63230907962bc0feee924ec478d3323c850832fe0f320b'),('FREEZE064.json','2408a3877d1c61b50ca6dc4785ddab5fce34f8b16864f2dd633b7f0cd4d146df'),('PACKAGE_MANIFEST064.json','883e8ea4975bce779724a3ba2f6b28a03cda9666f14d80af2c39e4163ce88a1a')]:assert sha(P/name)==h
 assert sha(C/'FREEZE.json')=='3e42c7beaa2d6aea7d4d9de1452a37866eb71d0e43df893e14bd5c7613817304'
 for name,h in read(C/'FREEZE.json')['files'].items():assert sha(C/name)==h
 for name,h in read(P/'PACKAGE_MANIFEST064.json')['artifacts'].items():assert sha(P/name)==h
 prior=v.run() # Own full64 raw native replay plus063 and reader initial/additive/final, never submission.
 j,ss=n.load(v.J);old=read(P/'detached_snapshot.json');p=read(P/'proposal064.json');new=n.validate_apply(old,p,ss,j);new['proposals']=old['proposals']+[sha(P/'proposal064.json')]
 assert n.encoded(new)==(P/'detached_snapshot064.json').read_bytes()
 assert len(p['records'])==4 and {x['layer'] for x in p['records']}=={'claims','attributions','positions','edges'}
 assert all('supersedes' not in x for x in p['records'])
 A={x['id']:x for x in new['records'] if x['release_state']=='valid'}
 for x in old['records']:assert x==next(z for z in new['records'] if z['id']==x['id'])
 assert len(new['records'])==len(old['records'])+4 and new['open_tails']==old['open_tails']
 auth=read(P/'AUTHORIZATION_063.json');expected={(x['id'],l) for x in auth['core_coordinates'] for l in n.LAYERS};assert len(p['coverage'])==160 and {(c['segment_id'],c['layer']) for c in p['coverage']}==expected
 previous={(c['segment_id'],c['layer']):c for c in read(P/'proposal.json')['coverage']};deltas=[]
 for c in p['coverage']:
  assert c['extraction_state']=='completed'
  added=set(c['record_ids'])-set(previous[(c['segment_id'],c['layer'])]['record_ids']);removed=set(previous[(c['segment_id'],c['layer'])]['record_ids'])-set(c['record_ids']);assert not removed
  if added:deltas.append(dict(segment_id=c['segment_id'],layer=c['layer'],added=sorted(added)))
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={x['id'] for x in A.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])}
 assert len(deltas)==4 and all(d['segment_id']=='seg_40c73a1b10ab03505520' for d in deltas)
 closed={x['id'] for x in p['records']}|{i for c in p['coverage'] for i in c['record_ids']};pending=list(closed)
 while pending:
  x=A[pending.pop()];c=x['content'];deps=list(x['links'])
  if x['layer']=='attributions':deps.append(c['scope']);assert A[c['scope']]['layer'] in ['claims','utterances','questions','positions']
  if x['layer']=='positions':
   deps.append(c['claim_id']);assert A[c['claim_id']]['layer']=='claims'
   if c['question_id']:deps.append(c['question_id']);assert A[c['question_id']]['layer']=='questions'
  if x['layer']=='edges':deps += [c['source_id'],c['target_id']]
  for dep in deps:
   assert dep in A and dep in x['links']
   if dep not in closed:closed.add(dep);pending.append(dep)
  for e in x['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
 for coord in auth['core_coordinates']:
  sid=coord['id'];counts=[0]*len(ss[sid]['text'])
  for x in A.values():
   if x['layer']=='structure' and x['content']['primary']:
    for e in x['evidence']:
     if e['segment_id']==sid:
      for k in range(e['start_char'],e['end_char']):counts[k]+=1
  assert all(k==1 for k in counts)
 report=n.report(new,ss);assert set(report['completed_by_layer'].values())=={801};assert set(report['next_unprocessed_by_layer'].values())=={'Taanit 28a:10'}
 findings=read(C/'FINDINGS.json');disposition=read(P/'DISPOSITION064.json')
 assert disposition['reader_findings_preserved']==findings['reader_findings'];assert disposition['granularity_preserved']==findings['granularity'];assert disposition['uncertainties_preserved']==findings['unresolved']
 assert read(v.J/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'];assert read(v.J/'OWNER.json')==auth['owner']
 return dict(status='PASS_TECHNICAL_FULL64_PLUS063_PLUS064',original_comparison_preserved=True,previous_validation=prior,new_records=4,core_cells=160,changed_cell_record_lists=deltas,scoped_dependency_closure=len(closed),unchanged_primary_partitions=True,unchanged_open_tails=True,projected_completed_each_pass=801,new_core_credit=0,canonical_writes=0,admission=False,ml_eligible=False)
if __name__=='__main__':
 result=run()
 if (O/'FREEZE.json').exists():
  for name,h in read(O/'FREEZE.json')['files'].items():assert sha(O/name)==h
 print(json.dumps(result,indent=2))
