"""Read-only verification; no native job loading, submit, filesystem mutation or production access."""
import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).parent
N=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261206_065/NEUTRAL_JOB.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(N)=='c901f63d7f796934374f890f4828b2245560fada28f77805c0ce8134e5caedb1'
J=json.loads(N.read_text())
for v in [J['source'],J['original_source_schema'],J['native_validator']]+J['common_documents']:assert sha(Path(v['path']))==v['sha256']
D=json.loads(Path(J['source']['path']).read_text(encoding='utf-8-sig'));rows={}
for i,page in enumerate(D['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20];rows[sid]=dict(id=sid,text=t)
spec=importlib.util.spec_from_file_location('native',J['native_validator']['path']);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.HERE=Path(J['common_documents'][1]['path']).parent
results={}
for name in ['INITIAL_READING.json','FINAL_READING.json']:
 p=json.loads((O/name).read_text(encoding='utf-8'));s=m.validate_apply(m.empty(),p,rows,p)
 assert len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160
 assert {c['segment_id'] for c in p['coverage']}=={r['id'] for r in J['source_coordinate_manifest']}
 assert all(c['extraction_state']=='completed' for c in p['coverage'])
 for r in p['records']:
  if r['layer']=='attributions':assert r['content']['scope'] in {x['id'] for x in p['records']}
  if r['layer']=='positions':assert r['content']['claim_id'] in r['links']
  if r['layer']=='edges':assert all(r['content'][k] in r['links'] for k in ['source_id','target_id'])
 results[name]=dict(sha256=sha(O/name),records=len(p['records']),cells=len(p['coverage']),native_validation='PASS')
f=json.loads((O/'INITIAL_FREEZE.json').read_text(encoding='utf-8'))
for n,h in f['files'].items():assert sha(O/n)==h
if (O/'FINAL_MANIFEST.json').exists():
 for n,h in json.loads((O/'FINAL_MANIFEST.json').read_text(encoding='utf-8'))['files'].items():assert sha(O/n)==h
print(json.dumps(dict(status='PASS',results=results,checks=['source/schema/protocol/runner pins','initial frozen bytes','native quote offsets','native typed FKs and links','attribution scope closure','160 exact core cells','primary ownership partitions','native exact open tails','no submit or canonical writes']),indent=2))
