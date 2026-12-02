from pathlib import Path
import sys,subprocess,json,copy
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path('F:/Sefaria_QA/readiness_20261202/L02_sotah/detached');job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');bh='91eb70119c85ce79a7db46b31fc6eea59519398cf0da6e6502dcfc959a4585b8'
raw=subprocess.check_output(['git','show','origin/dataset/bavli-coordination-v1:research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/SOTAH_HANDOFF_001.json']);handoff=json.loads(raw);assert handoff['base_snapshot_sha256']==bh and handoff['new_owner']==dict(owner='/root/sanhedrin',epoch=4) and handoff['promotion_authorized'] is False
r.immutable(out/'SOTAH_HANDOFF_001.json',raw)
supp=subprocess.check_output(['git','show','origin/dataset/bavli-coordination-v1:research/bavli_dataset_runs/run_20261125_01/PROSPECTIVE_ENGINEERING_CONTRACT_20261201_03.json']);assert r.sha(supp)=='6b8c0411e92d8f9500303e2762cfe4ab245366b402651fd1a5bda6c9524c33b0';r.immutable(out/'prospective_contract_supplement.json',supp)
J,S=r.load(job);assert r.read(job/'OWNER.json')==handoff['new_owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh;base=r.read(job/'snapshots'/(bh+'.json'));assert r.sha(r.encoded(base))==bh
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;p=r.read(path);prev=state['proposals'];state=r.validate_apply(state,p,S,J);state['proposals']=prev+[h]
assert r.encoded(state)==r.encoded(base)
original=r.read(out/'candidate_native.json');assert r.sha((out/'candidate_native.json').read_bytes())=='1f053e234e2fbd60a71bc54655e4f43b553687e3e7b9fe10b4c0d9bf190642ed';new=copy.deepcopy(original);new['owner']='/root/sanhedrin';new['epoch']=4
assert {k for k in new if new[k]!=original[k]}=={'owner','epoch'}
h=r.sha(r.encoded(new));pred=r.validate_apply(base,new,S,J);pred['proposals']=base['proposals']+[h];predh=r.sha(r.encoded(pred));r.immutable(out/'candidate_epoch4.json',r.encoded(new));r.immutable(out/'predicted_snapshot_epoch4.json',r.encoded(pred))
obs0=r.read(out/'exact_cell_observations.json');obs=copy.deepcopy(obs0);obs['candidate_sha256']=h;assert obs['cells']==obs0['cells'];r.immutable(out/'exact_cell_observations_epoch4.json',r.encoded(obs))
assert len(new['coverage'])==160;assert len({(c['segment_id'],c['layer']) for c in new['coverage']})==160
assert all(sum(c['layer']==l for c in new['coverage'])==20 for l in r.LAYERS)
assert all(r.report(pred,S)['completed_by_layer'][l]==121 for l in r.LAYERS)
assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh;assert r.read(job/'OWNER.json')==handoff['new_owner']
receipt=dict(status='EPOCH4_DETACHED_CANDIDATE_READY_FOR_EXACT_AUTHORIZATION_NOT_PROMOTED',producer='/root/sanhedrin',owner=handoff['new_owner'],base_snapshot_sha256=bh,base_full_accepted_chain_replay='PASS in memory',candidate_sha256=h,predicted_snapshot_sha256=predh,record_count=len(new['records']),core_count=20,exact_layer_cells=160,completed_after_hypothetical_application=r.report(pred,S)['completed_by_layer'],next_after_hypothetical_application=r.report(pred,S)['next_unprocessed_by_layer'],epoch3_draft_preserved=True,epoch3_candidate_sha256=r.sha((out/'candidate_native.json').read_bytes()),metadata_only_delta=['owner','epoch'],record_coverage_open_tail_execution_delta=False,observation_delta='Only candidate_sha256 binding changed; all160cells identical',source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],prospective_supplement_sha256=r.sha(supp),handoff_receipt_sha256=r.sha(raw),promotion_authorized=False,canonical_current_unchanged=True,canonical_writes=False,independent_review=False,eligibility_granted=False,files={f.name:r.sha(f.read_bytes()) for f in out.iterdir() if f.is_file() and f.name!='EPOCH4_RECEIPT.json'})
r.immutable(out/'EPOCH4_RECEIPT.json',r.encoded(receipt));print(json.dumps(dict(candidate=h,predicted=predh,receipt=r.sha((out/'EPOCH4_RECEIPT.json').read_bytes()),observations=r.sha((out/'exact_cell_observations_epoch4.json').read_bytes()),record_count=len(new['records'])),indent=2))

