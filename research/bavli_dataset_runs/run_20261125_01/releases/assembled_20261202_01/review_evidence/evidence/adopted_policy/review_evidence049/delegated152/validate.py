import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
B=Path(__file__).parent; P=Path('F:/Sefaria_QA/tamid_continuation_20261129'); W=Path('F:/Sefaria_QA/worktrees/bavli-l04-production')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
assert sha(P/'MANIFEST_FINAL.json')=='6a3f4561e6b7421d0ecc27341f557ed4ae8cd63bdc02a5f4ebe06f377ef74045'
m=read(P/'MANIFEST_FINAL.json');assert len(m['files'])==157
for f in m['files']:assert sha(P/f['path'])==f['sha256'] and (P/f['path']).stat().st_size==f['bytes']
contract=W/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json';assert sha(contract)=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'
for p,h in read(contract)['production_files'].items():assert sha(W/p)==h
sys.path.insert(0,str(W/'research/bavli_production_v1'));import runner
j,src=runner.load(Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid'))
s=runner.empty();chain=read(P/'ORDERED_PROPOSAL_CHAIN.json')
for f in chain:
 p=Path(f['path']);assert sha(p)==f['sha256'];prev=s['proposals'];s=runner.validate_apply(s,read(p),src,j);s['proposals']=prev+[f['sha256']]
assert runner.encoded(s)==(P/'FINAL_SNAPSHOT.json').read_bytes()
rp=B.parent/'delegated145/reading_r2.json';assert sha(rp)=='bf97b75dfe1192239f32a93c1bf62c0c25d5a713dbb82b5568447be6ae2c07d4'
r=read(rp);refs={v['ref']:v for v in src.values()};n=0
for rec in r['records']:
 for e in rec['evidence']:assert refs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];n+=1
v=dict(status='PASS',manifest_files=157,contract_files=len(read(contract)['production_files']),chain_proposals=len(chain),snapshot_sha256=sha(P/'FINAL_SNAPSHOT.json'),proposal_sha256=sha(P/'PROPOSAL.json'),reader_sha256=sha(rp),reader_records=len(r['records']),reader_spans=n,sequence='Initial metadata and first few records inspected before validation; full in-memory read-only chain replay completed before detailed semantic comparison.',method='Pinned load, empty, validate_apply, encoded only. Did not invoke replay (it writes lock), submit, export or producer helpers. Python bytecode disabled.',full_admission=False)
(B/'validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
lines=[]
for ref in read(B.parent/'jobs/bavli_tamid_continuation145.json')['core_refs']:
 sid=refs[ref]['id'];lines += ['\n### '+ref,refs[ref]['text']]
 for name,records in [('READER',r['records']),('PRODUCER',s['records'])]:
  lines.append(name)
  for x in records:
   if x['layer'] not in ['structure','utterances','positions'] and any(e['segment_id'] in [sid,ref] for e in x['evidence']) and x.get('release_state','valid')=='valid':lines.append(x['id']+' '+x['layer']+' '+json.dumps(x['content'],ensure_ascii=False)+' UNC '+json.dumps(x['uncertainty'],ensure_ascii=False))
(B/'comparison_view.txt').write_text('\n'.join(lines),encoding='utf8')
print(json.dumps(v))
