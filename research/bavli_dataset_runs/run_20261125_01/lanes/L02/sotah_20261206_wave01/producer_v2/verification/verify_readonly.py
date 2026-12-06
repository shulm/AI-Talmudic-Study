from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1')
import runner as r
out=Path(__file__).parent.parent
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
receipt=r.read(out/'DRAFT_RECEIPT.json');ready=r.read(out.parent.parent/'READINESS_001.json')
p=r.read(out/'candidate_epoch4.json');obs=r.read(out/'exact_cell_observations.json');pred=r.read(out/'predicted_snapshot.json')
before={name:r.sha((job/name).read_bytes()) for name in ['CURRENT.json','OWNER.json']}
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
assert r.read(job/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']
for key,name in [('candidate_sha256','candidate_epoch4.json'),('predicted_snapshot_sha256','predicted_snapshot.json'),('observations_sha256','exact_cell_observations.json')]:assert r.sha((out/name).read_bytes())==receipt[key]
for name,h in receipt['files'].items():assert r.sha((out/name).read_bytes())==h
for name,h in ready['actual_code_hashes'].items():assert r.sha(Path(name).read_bytes())==h
J,S=r.load(job);base=r.read(job/'snapshots'/(receipt['base_snapshot_sha256']+'.json'));state=r.empty()
assert r.sha(r.encoded(base))==receipt['base_snapshot_sha256']
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h
 previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert r.encoded(state)==r.encoded(base)
state=r.validate_apply(base,p,S,J);state['proposals']=base['proposals']+[receipt['candidate_sha256']]
assert r.encoded(state)==r.encoded(pred)
scopepath=Path('F:/Sefaria_QA/readiness_20261206/L02_sotah/window_01/PROPOSED_SCOPE.json');assert r.sha(scopepath.read_bytes())==receipt['scope_sha256']
scope=r.read(scopepath);expected={(c['id'],l) for c in scope['cores'] for l in r.LAYERS}
assert len(expected)==160
cov={(c['segment_id'],c['layer']):c for c in p['coverage']};cells={(c['segment_id'],c['layer']):c for c in obs['cells']}
assert len(p['coverage'])==len(obs['cells'])==160 and set(cov)==set(cells)==expected
for key,c in cells.items():
 assert c['produced_record_ids']==cov[key]['record_ids'] and c['observation']==cov[key]['rationale']
 assert c['observed_result']==cov[key]['extraction_result'] and c['source_text_sha256']==S[key[0]]['text_sha256']
 assert c['independent_review'] is False and c['evidence']
 for e in c['evidence']:
  assert e['segment_id']==key[0] and S[key[0]]['text'][e['start_char']:e['end_char']]==e['quote']
 assert {x['record_id'] for x in c['findings']}==set(c['produced_record_ids'])
 for f in c['findings']:
  row=next(x for x in p['records']+base['records'] if x['id']==f['record_id']);assert f['content']==row['content']
  assert f['evidence']==[e for e in row['evidence'] if e['segment_id']==key[0]]
assert all(x==221 for x in r.report(pred,S)['completed_by_layer'].values())
lookup={x['id']:x for x in pred['records']}
assert all(r.encoded(x)==r.encoded(lookup[x['id']]) for x in base['records'])
assert pred['ml_eligible'] is False and obs['independent_review'] is False
assert before=={name:r.sha((job/name).read_bytes()) for name in before}
print('PASS read-only full-base replay, direct-base candidate, full-chain snapshot, 160 source-evidence cells, unchanged 2053 base records, owner4 and canonical pointer unchanged; no admission.')

inv=r.read(out/"dependency_inventory.json")
assert r.sha(r.encoded(inv))==receipt["dependency_inventory_sha256"]
assert len(inv["reused_context_records"])==0 and inv["prior_completed_cells_for_reused_cores"]==0
lookup={x["id"]:x for x in base["records"]}
for entry in inv["reused_context_records"]:assert r.sha(r.encoded(lookup[entry["id"]]))==entry["record_sha256"]
newids={x["id"] for x in p["records"]}
for entry in inv["dependencies"]:
 assert entry["record_id"] in newids and set(entry["new_dependencies"])<=newids and set(entry["accepted_base_dependencies"])<=set(lookup)
print("PASS dependency inventory and0 accepted context-record reuse, no duplicate production or prior core credit")

lineage=r.read(out/'DRAFT_LINEAGE.json');old=out.parent/'producer';prior=r.read(old/'candidate_epoch4.json')
assert p['records'][:209]==prior['records'] and len(p['records'])==213
assert p['open_tails']==prior['open_tails'] and lineage['changed_draft_records']==[] and lineage['native_supersessions']==[]
assert r.sha(r.encoded(lineage))==receipt['lineage_sha256']
for name,h in lineage['original_files_sha256'].items():assert r.sha((old/name).read_bytes())==h
oldcells={(c['segment_id'],c['layer']):c for c in r.read(old/'exact_cell_observations.json')['cells']}
changes={(e['ref'],e['layer']) for e in lineage['changed_cells']}
assert len(changes)==9
for c in obs['cells']:
 if (c['ref'],c['layer']) not in changes:assert c==oldcells[(c['segment_id'],c['layer'])]
q=next(x for x in p['records'] if x['id']=='sot.r1v2.q18')
assert q['content']['question_origin']=='explicit'
assert q['evidence'][0]['quote']=='לא אם אמרת בנדה שכן יש לה היתר תאמר בסוטה שאין לה היתר'
print('PASS D01 addition, D02 exact zero rationales, unchanged209 draft records, unchanged151 observations, unchanged D03/D04, immutable v1 lineage.')
