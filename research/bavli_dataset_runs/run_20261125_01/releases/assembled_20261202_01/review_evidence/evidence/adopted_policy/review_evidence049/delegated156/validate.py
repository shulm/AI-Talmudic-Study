import json,sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
B=Path(__file__).parent;P=Path('F:/Sefaria_QA/tamid152_correction_20261129');W=Path('F:/Sefaria_QA/worktrees/bavli-l04-production')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
assert sha(P/'MANIFEST.json')=='bb8bc8f150ef08695c04b85792a08b5bd7ba9599e7bd01eeeed19cae9a6df944'
m=read(P/'MANIFEST.json')
for f in m['files']:assert sha(P/f['path'])==f['sha256'] and (P/f['path']).stat().st_size==f['bytes']
c=W/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json';assert sha(c)=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'
for p,h in read(c)['production_files'].items():assert sha(W/p)==h
sys.path.insert(0,str(W/'research/bavli_production_v1'));import runner
j,src=runner.load(Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid'))
s=runner.empty();chain=read(P/'CHAIN.json')
for f in chain:
 p=Path(f['path']);p=p if p.is_absolute() else P/p
 assert sha(p)==f['sha256'];prev=s['proposals'];s=runner.validate_apply(s,read(p),src,j);s['proposals']=prev+[f['sha256']]
assert runner.encoded(s)==(P/'FINAL_SNAPSHOT.json').read_bytes()
assert sha(P/'FINAL_SNAPSHOT.json')=='66c1f86a3685febbdbebe2cfea6c2803376c31ab65a2f0c5f1f202e00055d53d'
assert sha(P/'PROPOSAL.json')=='9e877ba94a5ad65d1100942a258c1067d2de0cdbbabc4b00472e8d4182a6791d'
assert sha(P/'BASE_SNAPSHOT.json')=='338f6684498137f192af50a15992e98860a3c3f3bdc854055e73cf9d9a9663f8'
base=read(P/'BASE_SNAPSHOT.json');proposal=read(P/'PROPOSAL.json');new={r['id'] for r in proposal['records']};sup={r['supersedes'] for r in proposal['records'] if r.get('supersedes')}
assert len(new)==6 and len(sup)==2
old={r['id']:r for r in base['records']}
for r in s['records']:
 if r['id'] in new:continue
 expected=dict(old[r['id']]);
 if r['id'] in sup:expected['release_state']='superseded'
 assert r==expected
assert {(x['segment_id'],x['layer'],x['extraction_state']) for x in base['coverage']}=={(x['segment_id'],x['layer'],x['extraction_state']) for x in s['coverage']}
preserved={}
for d in ['delegated145','delegated152']:
 for p in (B.parent/d).iterdir():
  if p.is_file():preserved[str(p)]=sha(p)
v=dict(status='PASS',manifest_files=len(m['files']),contract_files=len(read(c)['production_files']),full_chain_proposals=len(chain),snapshot_sha256=sha(P/'FINAL_SNAPSHOT.json'),proposal_sha256=sha(P/'PROPOSAL.json'),new_records=6,supersessions=sorted(sup),unchanged_old_records_except_release_state=True,coverage_state_unchanged=True,completed_by_layer=runner.report(s,src)['completed_by_layer'],sequence='Response metadata inspected first; mechanical full-chain replay completed before new-record semantic inspection.',read_only_method='load, empty, validate_apply, encoded; no lock/replay helper, submit/export/builder execution, no CURRENT reads; bytecode disabled.',preserved_review_reader_hashes=preserved,full_admission=False)
(B/'validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:v for k,v in v.items() if k!='preserved_review_reader_hashes'}))
