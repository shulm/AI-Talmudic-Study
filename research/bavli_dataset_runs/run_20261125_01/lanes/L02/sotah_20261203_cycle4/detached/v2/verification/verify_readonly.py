from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent.parent;root=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');receipt=r.read(out/'V2_RECEIPT.json')
before={n:r.sha((job/n).read_bytes()) for n in ['OWNER.json','CURRENT.json']};assert r.read(job/'OWNER.json')==receipt['owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']
for name,h in receipt['files'].items():assert r.sha((out/name).read_bytes())==h
p=r.read(out/'candidate_epoch4_v2.json');obs=r.read(out/'exact_cell_observations_v2.json');pred=r.read(out/'predicted_snapshot_v2.json');lineage=r.read(out/'draft_lineage.json');J,S=r.load(job);base=r.current(job);state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert state==base
state=r.validate_apply(base,p,S,J);state['proposals']=base['proposals']+[receipt['candidate_sha256']];assert state==pred and r.sha(r.encoded(pred))==receipt['predicted_snapshot_sha256']
scope=r.read(root.parent/'PROPOSED_SCOPE.json');expected={(c['id'],l) for c in scope['cores'] for l in r.LAYERS};cov={(c['segment_id'],c['layer']):c for c in p['coverage']};cells={(c['segment_id'],c['layer']):c for c in obs['cells']};rows={x['id']:x for x in p['records']+base['records']}
assert len(p['coverage'])==len(obs['cells'])==160 and set(cov)==set(cells)==expected
for key,c in cells.items():
 assert c['produced_record_ids']==cov[key]['record_ids'] and c['observation']==cov[key]['rationale'] and c['source_text_sha256']==S[key[0]]['text_sha256']
 assert c['observed_result']==cov[key]['extraction_result'] and c['independent_review'] is False
 for e in c['evidence']:assert e['segment_id']==key[0] and S[key[0]]['text'][e['start_char']:e['end_char']]==e['quote']
 assert {f['record_id'] for f in c['findings']}==set(c['produced_record_ids'])
 for f in c['findings']:assert f['content']==rows[f['record_id']]['content'] and f['evidence']==[e for e in rows[f['record_id']]['evidence'] if e['segment_id']==key[0]]
old=r.read(root/'candidate_epoch4.json');oldrows={x['id']:x for x in old['records']};assert r.sha(r.encoded(old))==lineage['original_draft_sha256']
for k in lineage['unchanged_draft_ids']:assert rows[k]==oldrows[k]
for d in lineage['exact_record_deltas']:assert d['before']==oldrows[d['old_id']] and d['after']==rows[d['new_id']]
assert len(lineage['unchanged_draft_ids'])==224 and len(lineage['changed_draft_ids'])==4 and len(p['records'])==242
assert all(rows[k]==v for k,v in oldrows.items() if v['layer']=='claims')
new={x['id']:x for x in pred['records']};assert all(new[x['id']]==x for x in base['records']) and len(base['records'])==1627
assert all(v==181 for v in r.report(pred,S)['completed_by_layer'].values()) and pred['ml_eligible'] is False
assert before=={n:r.sha((job/n).read_bytes()) for n in before}
print('PASS full-base replay, direct-base v2, full-chain snapshot,160 source-bound cells,224 unchanged/4 revised/14 added,1627 canonical rows unchanged,owner4; no admission.')

inv=r.read(out/"dependency_inventory_v2.json")
assert r.sha(r.encoded(inv))==receipt["dependency_inventory_sha256"]
assert len(inv["reused_context_records"])==8
lookup={x["id"]:x for x in base["records"]}
for item in inv["reused_context_records"]:assert r.sha(r.encoded(lookup[item["id"]]))==item["record_sha256"]
newids={x["id"] for x in p["records"]}
for item in inv["dependencies"]:assert item["record_id"] in newids and set(item["new_dependencies"])<=newids and set(item["accepted_base_dependencies"])<=set(lookup)
print("PASS exact dependency/reuse inventory; all substantive claims unchanged")
