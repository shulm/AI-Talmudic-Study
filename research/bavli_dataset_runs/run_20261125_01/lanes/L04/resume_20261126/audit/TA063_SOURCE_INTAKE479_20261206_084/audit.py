import json, hashlib, importlib.util, sys
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True
OUT=Path(__file__).parent
N=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261206_065/NEUTRAL_JOB.json')
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20d_20261206')
inputs={}
def read(p,expected=None):
 p=Path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); inputs[str(p)]=h
 if expected: assert h==expected,(str(p),h)
 return json.loads(b)
J=read(N,'c901f63d7f796934374f890f4828b2245560fada28f77805c0ce8134e5caedb1')
M=read(R/'FINAL_MANIFEST.json','5a556e2fbc664342454a15412ebb39084669a6457cc99ff57dcb87f6d05aecc1')
for name,h in M['files'].items():
 p=R/name; actual=hashlib.sha256(p.read_bytes()).hexdigest(); assert actual==h; inputs[str(p)]=actual
for v in [J['source'],J['original_source_schema'],J['native_validator']]+J['common_documents']:
 p=Path(v['path']); h=hashlib.sha256(p.read_bytes()).hexdigest(); assert h==v['sha256']; inputs[str(p)]=h
D=read(J['source']['path']); rows={}
assert D['title']=='Taanit' and D['versionTitle']=='Wikisource Talmud Bavli' and D['language']=='he'
for i,page in enumerate(D['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20]
  rows[sid]=dict(id=sid,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',source_index=[i,k],text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest())
assert len(rows)==895
for c in J['source_coordinate_manifest']: assert all(rows[c['id']][k]==v for k,v in c.items())
coord=hashlib.sha256((json.dumps(J['source_coordinate_manifest'],ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
assert coord==J['core_coordinate_manifest_sha256']
spec=importlib.util.spec_from_file_location('native',J['native_validator']['path']); native=importlib.util.module_from_spec(spec); spec.loader.exec_module(native); native.HERE=Path(J['common_documents'][1]['path']).parent
I=read(R/'INITIAL_READING.json'); F=read(R/'FINAL_READING.json'); A=read(R/'ADDITIONS.json'); E=read(R/'EXPOSURE_CONTEXT_LOG.json'); S=read(R/'SELF_AUDIT.json')
freeze=read(R/'INITIAL_FREEZE.json')
for name,h in freeze['files'].items(): assert inputs[str(R/name)]==h
assert I['records']+A==F['records'] and len(A)==26
results={}
for label,p in [('initial',I),('final',F)]:
 assert p['source_sha256']==J['source']['sha256'] and p['schema_sha256']==J['common_documents'][1]['sha256'] and p['protocol_sha256']==J['common_documents'][0]['sha256']
 state=native.validate_apply(native.empty(),p,rows,p)
 assert {(c['segment_id'],c['layer']) for c in p['coverage']}=={(r['id'],l) for r in J['source_coordinate_manifest'] for l in J['required_layers']}
 assert len(p['coverage'])==160 and all(c['extraction_state']=='completed' for c in p['coverage'])
 ids={r['id']:r for r in p['records']}
 for r in p['records']:
  if r['layer']=='attributions': assert r['content']['scope'] in ids
  if r['layer']=='positions': assert r['content']['claim_id'] in r['links']
  if r['layer']=='edges': assert all(r['content'][k] in r['links'] for k in ['source_id','target_id'])
 zeros=[dict(ref=rows[c['segment_id']]['ref'],**c) for c in p['coverage'] if not c['record_ids']]
 results[label]=dict(records=len(ids),cells=160,native='PASS',layers=dict(Counter(r['layer'] for r in p['records'])),zero_cells=zeros,open_tails=p['open_tails'])
delta=dict(F,records=A)
initial=native.validate_apply(native.empty(),I,rows,I)
incremental=native.validate_apply(initial,delta,rows,F)
final=native.validate_apply(native.empty(),F,rows,F)
assert incremental==final
evidence_refs=sorted({rows[e['segment_id']]['ref'] for r in F['records'] for e in r['evidence']})
audit=dict(status='TECHNICAL_PASS_ONLY',core_refs=J['core_refs'],reported_fully_reviewed_context=E['fully_reviewed_context'],reported_incidental_display=E['incidental_display'],evidence_refs=evidence_refs,results=results,additions=26,initial_records_preserved=True,native_initial_plus_additive_equals_final=True,reader_exposure_log=E,reader_self_audit=S,limitations=['No new semantic reading or adjudication; zero rationales checked for presence only, not scholarly adequacy.','Context and blindness are reader self-reports, not independent telemetry.','No producer/comparator/authority/handoff/history inspected.','No semantic credit, admission, publication, ML qualification or canonical writes.','Dispatch attribution fork_none is supplied by parent, not independently observable.'],input_hashes=inputs)
def write(name,obj):
 with (OUT/name).open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
write('AUDIT.json',audit)
write('INPUT_HASHES.json',inputs)
write('MANIFEST.json',dict(status='FROZEN_TECHNICAL_INTAKE_ONLY',files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}))
print(json.dumps(dict(status=audit['status'],records=318,cells=160,additions=26,zero_cells=len(results['final']['zero_cells']),manifest_sha256=hashlib.sha256((OUT/'MANIFEST.json').read_bytes()).hexdigest())))
