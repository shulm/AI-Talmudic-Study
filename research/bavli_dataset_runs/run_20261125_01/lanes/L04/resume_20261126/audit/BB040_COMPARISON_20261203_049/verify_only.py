"""Read-only verification of frozen comparison, exact inputs and native histories."""
from pathlib import Path
import json,hashlib,subprocess,sys,collections
D=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
freeze=read(D/'COMPARISON_FREEZE.json')
for n,h in freeze['files'].items():assert sha(D/n)==h,('artifact_hash',n)
pins=read(D/'PINS.json')
for x in pins:assert sha(Path(x['path']))==x['sha256'],('input_pin',x['path'])
report=read(D/'FINAL_REPORT.json');matrix=read(D/'FINAL_CELL_MATRIX.json');cm=read(D/'CLAIM_MAP.json'); inv=read(D/'RECORD_INVENTORIES.json')
p={r['id']:r for r in inv['producer_records']};r={r['id']:r for r in inv['reader_active_records']}
assert len(matrix)==160 and len({(c['segment_id'],c['layer']) for c in matrix})==160
core={c['segment_id'] for c in matrix};assert len(core)==20
assert len(p)==379 and len(r)==511
assert sum(any(e['segment_id'] in core for e in x['evidence']) for x in r.values())==472
mappedp={x['producer_id'] for x in cm['rows'] if x['producer_id']};mappedr={i for x in cm['rows'] for i in x['reader_ids']}
assert mappedp=={i for i,x in p.items() if x['layer']=='claims'} and len(mappedp)==63
assert mappedr=={i for i,x in r.items() if x['layer']=='claims' and any(e['segment_id'] in core for e in x['evidence'])} and len(mappedr)==86
for cell in matrix:
 for key,records in [('producer_cell',p),('reader_cell',r)]:
  c=cell[key];assert c['extraction_state']=='completed'
  ids={i for i,x in records.items() if (cell['layer']=='reconciliation' or x['layer']==cell['layer']) and any(e['segment_id']==cell['segment_id'] for e in x['evidence'])}
  assert set(c['record_ids'])==ids and len(ids)==len(c['record_ids'])
  if not ids:assert c['rationale'] and cell['zero_assessment']
edges=read(D/'RELATION_AUDIT.json');assert len(edges)==115
assert {(x['side'],x['id']) for x in edges}=={(s,i) for s,recs in [('producer',p),('reader',r)] for i,x in recs.items() if x['layer']=='edges'}
findings=read(D/'FINAL_FINDINGS.json')['findings'];assert collections.Counter(x['side'] for x in findings)==dict(producer=3,granularity=3,unresolved=1)
assert report['new_findings_by_class']==dict(producer=3,reader=0,shared=0,granularity=3,unresolved_source=1)
assert report['canonical_writes']==0 and not report['admission'] and not report['ml_eligible']
# Re-run only native pure-validation commands. -B suppresses bytecode caches.
commands=read(D/'NATIVE_REEXECUTION.json');native=[]
for x in commands:
 y=subprocess.run(x['command'],capture_output=True,text=True,encoding='utf-8')
 assert y.returncode==x['returncode'],x['label']
 if x['label']=='reader_initial_failure':assert "('scope_link', 'bb040.read.a10.double.c')" in y.stderr
 else:assert json.loads(y.stdout)==json.loads(x['stdout']),x['label']
 native.append(dict(label=x['label'],returncode=y.returncode))
print(json.dumps(dict(result='PASS',artifact_pins=len(freeze['files']),input_pins=len(pins),core_cells=160,producer_claims=63,reader_core_claims=86,edge_records=115,native=native,verdict='REWORK_TARGETED',semantic_judgments_not_recreated_by_validator=True,canonical_writes=0),indent=2))
