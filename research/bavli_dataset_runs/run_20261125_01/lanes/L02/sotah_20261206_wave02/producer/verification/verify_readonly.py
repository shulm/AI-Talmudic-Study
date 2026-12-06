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
ap=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/SOTAH_BLOCK02_ACTIVATION.json');assert r.sha(ap.read_bytes())==receipt['authority_sha256'];auth=r.read(ap)
packetpath=Path(auth['neutral_packet']['path']);assert r.sha(packetpath.read_bytes())==receipt['neutral_packet_sha256'];packet=r.read(packetpath);expected={(sid,l) for sid in auth['core_ids'] for l in r.LAYERS}
for x in packet['core']+packet['read_only_context']:assert S[x['id']]['text']==x['text'] and S[x['id']]['text_sha256']==x['text_sha256']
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
assert all(x==241 for x in r.report(pred,S)['completed_by_layer'].values())
lookup={x['id']:x for x in pred['records']}
assert all(r.encoded(x)==r.encoded(lookup[x['id']]) for x in base['records'])
assert pred['ml_eligible'] is False and obs['independent_review'] is False
assert before=={name:r.sha((job/name).read_bytes()) for name in before}
print('PASS read-only full-base replay, direct-base candidate, full-chain snapshot, 160 source-evidence cells, unchanged 2266 base records, owner4 and canonical pointer unchanged; no admission.')

inv=r.read(out/"dependency_inventory.json")
assert r.sha(r.encoded(inv))==receipt["dependency_inventory_sha256"]
assert len(inv["reused_context_records"])==0 and inv["prior_completed_cells_for_reused_cores"]==0
lookup={x["id"]:x for x in base["records"]}
for entry in inv["reused_context_records"]:assert r.sha(r.encoded(lookup[entry["id"]]))==entry["record_sha256"]
newids={x["id"] for x in p["records"]}
for entry in inv["dependencies"]:
 assert entry["record_id"] in newids and set(entry["new_dependencies"])<=newids and set(entry["accepted_base_dependencies"])<=set(lookup)
print("PASS dependency inventory and0 accepted context-record reuse, no duplicate production or prior core credit")

assert len(base['records'])==2266 and len(base['proposals'])==15
assert len(p['records'])==372
for record in p['records']:
 for e in record['evidence']:assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
# Exact dependencies, not merely subset validity.
byid={x['id']:x for x in p['records']};allids=set(byid)|set(lookup)
for entry in inv['dependencies']:
 x=byid[entry['record_id']];d=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  val=x['content'].get(k)
  if isinstance(val,str) and val in allids:d.add(val)
 assert set(entry['new_dependencies'])==d&set(byid)
 assert set(entry['accepted_base_dependencies'])==d&set(lookup)
# Confirm preserved failed proposal differs only by two native enum repairs.
failed=list(out.glob('FAILED_CANDIDATE_*.json'));assert len(failed)==1
f=r.read(failed[0]);changes=[]
for x,y in zip(f['records'],p['records']):
 if x!=y:
  assert x['content']['assertion_mode']=='proposed' and y['content']['assertion_mode']=='hypothetical'
  x['content']['assertion_mode']='hypothetical';assert x==y;changes.append(x['id'])
assert changes==['sot.r2.c43','sot.r2.c55']
for c in f['coverage']:c['rationale']=c['rationale'].replace("'assertion_mode': 'proposed'","'assertion_mode': 'hypothetical'")
assert f==p
print('PASS exact dependencies, all record source spans,15 accepted proposals,372 rows, and preserved initial native failure with only two enum repairs.')
