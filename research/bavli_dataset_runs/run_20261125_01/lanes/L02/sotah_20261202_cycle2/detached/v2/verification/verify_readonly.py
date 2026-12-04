from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent.parent;root=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
receipt=r.read(out/'V2_RECEIPT.json');p=r.read(out/'candidate_epoch4_v2.json');obs=r.read(out/'exact_cell_observations_v2.json');pred=r.read(out/'predicted_snapshot_v2.json');lineage=r.read(out/'draft_lineage.json')
before={n:r.sha((job/n).read_bytes()) for n in ['OWNER.json','CURRENT.json']}
assert r.read(job/'OWNER.json')==receipt['owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']
for name,h in receipt['files'].items():assert r.sha((out/name).read_bytes())==h
J,S=r.load(job);base=r.read(job/'snapshots'/(receipt['base_snapshot_sha256']+'.json'));state=r.empty()
assert r.sha(r.encoded(base))==receipt['base_snapshot_sha256']
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert state==base
state=r.validate_apply(base,p,S,J);state['proposals']=base['proposals']+[receipt['candidate_sha256']]
assert state==pred and r.sha(r.encoded(pred))==receipt['predicted_snapshot_sha256']
scope=r.read('F:/Sefaria_QA/readiness_20261202_cycle2/bavli_sotah_SCOPE.json');expected={(c['id'],l) for c in scope['cores'] for l in r.LAYERS}
cov={(c['segment_id'],c['layer']):c for c in p['coverage']};cells={(c['segment_id'],c['layer']):c for c in obs['cells']}
assert len(p['coverage'])==len(obs['cells'])==160 and set(cov)==set(cells)==expected
rows={x['id']:x for x in p['records']}
for key,c in cells.items():
 assert c['produced_record_ids']==cov[key]['record_ids'] and c['observation']==cov[key]['rationale'] and c['source_text_sha256']==S[key[0]]['text_sha256']
 assert c['observed_result']==cov[key]['extraction_result'] and c['independent_review'] is False
 for e in c['evidence']:assert e['segment_id']==key[0] and S[key[0]]['text'][e['start_char']:e['end_char']]==e['quote']
 assert {f['record_id'] for f in c['findings']}==set(c['produced_record_ids'])
 for f in c['findings']:
  row=rows[f['record_id']];assert f['content']==row['content'];assert f['evidence']==[e for e in row['evidence'] if e['segment_id']==key[0]]
old=r.read(root/'candidate_epoch4.json');oldrows={x['id']:x for x in old['records']}
assert r.sha(r.encoded(old))==lineage['original_draft_sha256']
for k in lineage['unchanged_draft_ids']:assert rows[k]==oldrows[k]
for delta in lineage['exact_record_deltas']:assert delta['before']==oldrows[delta['old_id']] and delta['after']==rows[delta['new_id']]
assert len(lineage['unchanged_draft_ids'])==213 and len(lineage['changed_draft_ids'])==7 and len(rows)==221
for k,q in [('p22.v2','q22'),('p23.v2','q22'),('p25.v2','q25')]:assert rows['sot.c2.'+k]['content']['question_id']=='sot.c2.'+q
assert rows['sot.c2.c25.v2']['content']['conditions']==rows['sot.c2.p25.v2']['content']['conditions'] and rows['sot.c2.c25.v2']['content']['conditions']
edge=rows['sot.c2.v2.support24_22']['content'];assert edge==dict(source_id='sot.c2.c24',target_id='sot.c2.c22',relation='support',explicitness='source_explicit')
newrows={x['id']:x for x in pred['records']};assert all(newrows[x['id']]==x for x in base['records'])
assert before=={n:r.sha((job/n).read_bytes()) for n in before}
assert all(v==141 for v in r.report(pred,S)['completed_by_layer'].values()) and pred['ml_eligible'] is False
print('PASS full-base replay/direct-base v2/full-chain predicted snapshot/160 source-bound cells/exact 213 unchanged +7 revised +1 added draft delta/1168 canonical rows unchanged/owner4. No admission or canonical writes.')
