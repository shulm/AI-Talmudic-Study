from pathlib import Path
import sys
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study/research/bavli_production_v1');import runner as r
out=Path(__file__).resolve().parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');rec=r.read(out/'V2_RECEIPT.json');J,S=r.load(job);owner=(job/'OWNER.json').read_bytes();current=(job/'CURRENT.json').read_bytes();assert r.read(job/'OWNER.json')==rec['owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==rec['base_snapshot_sha256']
for name,h in rec['files'].items():assert r.sha((out/name).read_bytes())==h
base=r.read(job/'snapshots'/(rec['base_snapshot_sha256']+'.json'));assert r.sha(r.encoded(base))==rec['base_snapshot_sha256'];s=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;prev=s['proposals'];s=r.validate_apply(s,r.read(path),S,J);s['proposals']=prev+[h]
assert r.encoded(s)==r.encoded(base);p=r.read(out/'candidate_epoch4_v2.json');assert r.sha(r.encoded(p))==rec['candidate_sha256'];pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[rec['candidate_sha256']];assert r.encoded(pred)==(out/'predicted_snapshot_v2.json').read_bytes();assert r.sha(r.encoded(pred))==rec['predicted_snapshot_sha256']
obs=r.read(out/'exact_cell_observations_v2.json');assert r.sha(r.encoded(obs))==rec['observations_sha256'];assert obs['candidate_sha256']==rec['candidate_sha256'];scope=r.read('F:/Sefaria_QA/readiness_20261202/bavli_sotah_SCOPE.json');expected={(c['id'],l) for c in scope['cores'] for l in r.LAYERS};assert len(expected)==160
for collection in [p['coverage'],obs['cells']]:assert len(collection)==160 and {(x['segment_id'],x['layer']) for x in collection}==expected
for cell in obs['cells']:
 assert cell['source_text_sha256']==S[cell['segment_id']]['text_sha256']
 for e in cell['core_evidence']:assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
lin=r.read(out/'draft_lineage.json');assert lin['findings_sha256']=='602e6a75bdf051c0b5335a7d101a253c960e5eb47a3dbda36a80d6fe369b3bfb';old={x['id']:x for x in r.read(out.parent/'candidate_epoch4.json')['records']};new={x['id']:x for x in p['records']}
assert len(lin['unchanged_draft_ids'])==226 and len(lin['changed_draft_ids'])==12 and len(lin['new_additions'])==12
for key in lin['unchanged_draft_ids']:assert r.encoded(old[key])==r.encoded(new[key])
for oldid,newid in lin['changed_draft_ids'].items():assert oldid not in new and newid in new
assert all(x.get('supersedes') is None for x in p['records']);assert owner==(job/'OWNER.json').read_bytes() and current==(job/'CURRENT.json').read_bytes()
print('PASS v2 direct base replay;250records/160cells;226unchanged/12revised/12added;source evidence;canonical unchanged;NO SUBMIT')
