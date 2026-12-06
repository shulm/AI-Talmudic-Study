from pathlib import Path
import copy,sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;root=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
findpath=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated265_comparison/TARGETED_REPAIR_REQUESTS.json')
assert r.sha(findpath.read_bytes())=='1b1cee1885cea86155ce3b74bf364cefc8f061328b4279bac8e2f301c2e1f9a0'
findings=r.read(findpath);orig=r.read(root/'candidate_epoch4.json');assert r.sha(r.encoded(orig))==findings['proposal_sha256']
bh='36781cf8ec855d72533217ef3d2acb10468c855c84a3eb48ad4781d4f36cfd96'
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh
J,S=r.load(job);base=r.read(job/'snapshots'/(bh+'.json'));assert r.sha(r.encoded(base))==bh
ready=r.read(root.parent/'READINESS_001.json')
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
sid='seg_d1589022ec0c8c4f4e92';source=S[sid]
assert source['text_sha256']=='f51df4d1593ff54fee4cd9f02018e5f2942b5cb534b9db877652f962da25ba5c'
for f in findings['findings']:
 e=f['evidence'];assert source['text'][e['start_char']:e['end_char']]==e['quote']
p=copy.deepcopy(orig);R=p['records'];old={x['id']:x for x in orig['records']};prefix='sot.c2.'
changes={prefix+k:prefix+k+'.v2' for k in ['p22','p23','p25','c25']}
while True:
 count=len(changes)
 for x in R:
  deps=x['links']+[x['content'].get(k) for k in ['source_id','target_id','claim_id','question_id','scope']]
  if x['id'] not in changes and any(d in changes for d in deps if isinstance(d,str)):changes[x['id']]=x['id']+'.v2'
 if count==len(changes):break
for x in R:
 if x['id'] in changes:
  x['id']=changes[x['id']];x['links']=[changes.get(k,k) for k in x['links']]
  for k in ['source_id','target_id','claim_id','question_id','scope']:
   if isinstance(x['content'].get(k),str):x['content'][k]=changes.get(x['content'][k],x['content'][k])
lookup={x['id']:x for x in R}
def ev(q):
 start=source['text'].index(q);return dict(segment_id=sid,start_char=start,end_char=start+len(q),quote=q)
for k,q in [('p22','q22'),('p23','q22'),('p25','q25')]:
 x=lookup[changes[prefix+k]];x['content']['question_id']=prefix+q;x['links'].append(prefix+q)
condition='לפי פירוש שיבולת עצמה — הסבר ראש באמצעות ליקוט הגבוהות תחילה'
for k in ['c25','p25']:
 x=lookup[changes[prefix+k]];x['content']['conditions']=[condition]
 x['evidence'].insert(0,ev('אלא למאן דאמר כי שובלתא עצמה מאי וכראש שבולת'))
support=dict(id='sot.c2.v2.support24_22',layer='edges',evidence=[ev('בשלמא למאן דאמר כי סאסא דשיבלתא היינו דכתיב וכראש שבולת')],content=dict(source_id=prefix+'c24',target_id=prefix+'c22',relation='support',explicitness='source_explicit'),origin='source_paraphrase',links=[prefix+'c24',prefix+'c22'],uncertainty=[]);R.append(support)
obs=r.read(root/'exact_cell_observations.json');oldobs=copy.deepcopy(obs);changedcells=[]
for c in p['coverage']:
 items=[x for x in R if (c['layer']=='reconciliation' or x['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 ids=[x['id'] for x in items]
 if ids!=c['record_ids']:
  changedcells.append([c['segment_id'],c['layer']]);c['record_ids']=ids
  c['rationale']+=' Targeted S265-01/02 repair: explicit concession supports c22; positions bind existing q22/q25; harvest answer restricted to whole-ear interpretation. Existing unresolved holders and collective parallel teaching retained. Draft dependency IDs updated; no canonical supersession.'
for c in obs['cells']:
 if [c['segment_id'],c['layer']] in changedcells:
  match=next(x for x in p['coverage'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer'])
  c['produced_record_ids']=match['record_ids'];c['observation']=match['rationale'];c['observed_result']=match['extraction_result']
  items=[x for x in R if x['id'] in c['produced_record_ids']]
  c['findings']=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==c['segment_id']]) for x in items]
  c['uncertainty']=[u for x in items for u in x['uncertainty']]
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert r.encoded(state)==r.encoded(base)
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph];obs['candidate_sha256']=ph
assert len(p['coverage'])==160 and len({(x['segment_id'],x['layer']) for x in p['coverage']})==160
assert all(v==141 for v in r.report(pred,S)['completed_by_layer'].values())
lookup={x['id']:x for x in pred['records']};assert all(r.encoded(x)==r.encoded(lookup[x['id']]) for x in base['records'])
new={x['id']:x for x in R};unchanged=[x for x in old if x not in changes];assert all(r.encoded(old[k])==r.encoded(new[k]) for k in unchanged)
assert len(R)==221 and len(changes)==7 and len(unchanged)==213
assert all(x.get('supersedes') is None for x in R)
lineage=dict(original_draft_sha256=findings['proposal_sha256'],candidate_sha256=ph,base_snapshot_sha256=bh,changed_draft_ids=changes,unchanged_draft_ids=unchanged,added_ids=[support['id']],changed_cells=changedcells,exact_record_deltas=[dict(old_id=k,new_id=v,before=old[k],after=new[v]) for k,v in changes.items()],policy='Unsubmitted v1 preserved externally. Direct same accepted base plus v2; changed draft IDs and dependency closure are not canonical supersessions.',producer_safe_findings_sha256=r.sha(findpath.read_bytes()),repairs=['S265-01','S265-02'])
exposure=dict(actual_preparer='/root/sanhedrin',read_only_bounded_findings=str(findpath),findings_sha256=r.sha(findpath.read_bytes()),independent_source_reading_opened=False,full_comparison_opened=False,prior_exposure_preserved=str(root/'review_exposure.json'),scope='Only Sotah5a6 targeted repair; no reviewer-only assertions imported.')
for name,obj in [('candidate_epoch4_v2.json',p),('predicted_snapshot_v2.json',pred),('exact_cell_observations_v2.json',obs),('draft_lineage.json',lineage),('review_exposure_v2.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh
receipt=dict(status='DETACHED_V2_TARGETED_REPAIR_NOT_PROMOTED',candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),lineage_sha256=r.sha(r.encoded(lineage)),base_snapshot_sha256=bh,owner=dict(owner='/root/sanhedrin',epoch=4),new_records=len(R),unchanged_v1_records=len(unchanged),revised_v1_records=len(changes),added_v1_records=1,exact_cells=160,core_count=20,changed_cells=changedcells,source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],base_replay_pass=True,native_apply_pass=True,old_canonical_records_unchanged=1168,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_recheck_pending=True,ml_eligible=False,files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='V2_RECEIPT.json'})
r.immutable(out/'V2_RECEIPT.json',r.encoded(receipt));print(ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],r.sha((out/'V2_RECEIPT.json').read_bytes()));print('DELTA',len(unchanged),len(changes),1,changedcells)
