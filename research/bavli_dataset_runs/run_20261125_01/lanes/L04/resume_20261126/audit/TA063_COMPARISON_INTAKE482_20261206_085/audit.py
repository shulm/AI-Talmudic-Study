import json,hashlib,sys
from pathlib import Path
O=Path(__file__).parent
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/taanit_next20d_20261206')
W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126')
P=W/'taanit/detached_20261206_063'; C=W/'audit/TA063_COMPARISON_20261206_081'
inputs={}
def read(p):
 p=Path(p);b=p.read_bytes();inputs[str(p)]=hashlib.sha256(b).hexdigest();return json.loads(b)
def pin(p,h):
 p=Path(p);actual=hashlib.sha256(p.read_bytes()).hexdigest();inputs[str(p)]=actual;assert actual==h,(str(p),actual)
old=O.parent/'delegated479_source_intake';pin(old/'MANIFEST.json','5048bedaa9d5c6c75b7df3865feca4b2c4ba8e38a85ecfd8bafae39247b11d33')
for n,h in read(old/'MANIFEST.json')['files'].items():pin(old/n,h)
pin(R/'FREEZE.json','3e42c7beaa2d6aea7d4d9de1452a37866eb71d0e43df893e14bd5c7613817304')
freeze=read(R/'FREEZE.json')
for n,h in dict(freeze['files'],**{'FREEZE.json':inputs[str(R/'FREEZE.json')]}).items():pin(R/n,h);pin(C/n,h)
auth=read(P/'AUTHORIZATION_063.json');neutral=read(auth['neutral_job']['path']);source=read(neutral['source']['path'])
rows={}
for i,page in enumerate(source['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20];rows[sid]=dict(id=sid,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',source_index=[i,k],text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest())
for c in neutral['source_coordinate_manifest']:assert all(rows[c['id']][k]==v for k,v in c.items())
core={c['id'] for c in neutral['source_coordinate_manifest']}
snap=read(P/'detached_snapshot.json');active={r['id']:r for r in snap['records'] if r['release_state']=='valid'}
reader=read(Path(neutral['output_directory'])/'FINAL_READING.json');ri={r['id']:r for r in reader['records']}
claims=read(R/'CLAIMS_BIDIRECTIONAL.json');pc={r['id'] for r in active.values() if r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence'])};rc={r['id'] for r in ri.values() if r['layer']=='claims'}
assert len(pc)==63 and len(rc)==52
assert len(claims['producer_to_reader'])==63 and {x['producer_id'] for x in claims['producer_to_reader']}==pc
assert len(claims['reader_to_producer'])==52 and {x['reader_id'] for x in claims['reader_to_producer']}==rc
for x in claims['producer_to_reader']:
 assert x['producer_record']==active[x['producer_id']] and x['reader_records']==[ri[r] for r in x['reader_ids']]
for x in claims['reader_to_producer']:
 assert x['reader_record']==ri[x['reader_id']] and x['producer_records']==[active[r] for r in x['producer_ids']]
cells=read(R/'CELL_MAP_160.json')['cells'];assert len(cells)==160 and {(x['segment_id'],x['layer']) for x in cells}=={(s,l) for s in core for l in neutral['required_layers']}
for x in cells:assert x['ref']==rows[x['segment_id']]['ref']
sr=read(R/'SOURCE_READING.json');byref={r['ref']:r for r in rows.values()}
for x in sr['core']+sr['context']:assert x['text']==byref[x['ref']]['text']
findings=read(R/'FINDINGS.json')
for x in findings['preservation']['producer_prefreeze_failures']:pin(x['path'],x['sha256'])
for x in findings['preservation']['inherited']['records']:pin(x['path'],x['sha256'])
coords=dict(core=[{k:v for k,v in byref[x['ref']].items() if k!='text'} for x in sr['core']],reported_reviewed_context=[{k:v for k,v in byref[x['ref']].items() if k!='text'} for x in sr['context']],new_credit_awarded=0,global_dedup='parent responsibility; original comparison only; TA064 excluded')
def write(n,x):
 with (O/n).open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
write('COORDINATE_ADDITIVE.json',coords)
write('ATTRIBUTED_FINDINGS.json',findings)
write('INPUT_HASHES.json',inputs)
write('AUDIT.json',dict(status='TECHNICAL_INVENTORY_PASS_ONLY',own_checks=['479 freeze unchanged','nine external/captured files match','63 producer and 52 reader claim inventory exhaustion and exact embedded records','160 unique core-layer coordinates','source core/context text and coordinate fidelity','192 inherited binding hashes and three producer prefreeze failures'],native_check='Separate inspected verify_only.py full64 replay run; see NATIVE_RECEIPT.json',reported_source_reading=sr,failures=[dict(type='intake482_encoding',detail='Read-only inventory probe used default cp1252 and failed decoding; rerun with explicit utf-8-sig passed. No mutation.'),dict(type='sequence_disclosure',detail='External FREEZE metadata read before explicit479 member verification; original comparison contents read only after479 verification.')],limitations=['No fresh semantic adjudication. Findings remain comparator-attributed.','Original TA063 only; TA064 excluded.','No canonical writes, semantic credit, admission, eligibility, publication or changes to original readings.','Scoped closure is not whole-history scope certification; inherited malformed scopes preserved.']))
print('Inventory PASS; artifacts written, pending native receipt and final freeze')
