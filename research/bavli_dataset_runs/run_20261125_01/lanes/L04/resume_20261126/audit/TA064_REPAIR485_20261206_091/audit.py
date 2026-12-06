import json,hashlib,sys,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).parent
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/taanit_next20d_20261206/recheck064')
W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126')
inputs={}
def read(p):
 p=Path(p);b=p.read_bytes();inputs[str(p)]=hashlib.sha256(b).hexdigest();return json.loads(b)
def pin(p,h):
 p=Path(p);actual=hashlib.sha256(p.read_bytes()).hexdigest();inputs[str(p)]=actual;assert actual==h,(str(p),actual)
def write(n,x):
 with (O/n).open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
for folder,h in [('delegated479_source_intake','5048bedaa9d5c6c75b7df3865feca4b2c4ba8e38a85ecfd8bafae39247b11d33'),('delegated482_comparison_intake','89cf89a21a3b0f64e6a24fb414e46c636b2ae0a73053f5a17b799be2d4a491b1')]:
 d=O.parent/folder;pin(d/'MANIFEST.json',h)
 for n,hh in read(d/'MANIFEST.json')['files'].items():pin(d/n,hh)
pin(R/'PACKAGE_MANIFEST.json','2637bfef55522347c494c1bb1871dbe41b9abbe96485f63169d2381540ae283a')
pin(R/'FREEZE.json','f062f63b1bb9add4a912dda701a9534a84abc96cea9bd58723444ef8b2b2388f')
manifest=read(R/'PACKAGE_MANIFEST.json');captures=list((W/'audit').glob('*087*'));assert len(captures)==1;C=captures[0]
for n,h in dict(manifest['files'],**{'PACKAGE_MANIFEST.json':inputs[str(R/'PACKAGE_MANIFEST.json')]}).items():pin(R/n,h);pin(C/n,h)
spec=importlib.util.spec_from_file_location('recheck',R/'verify_only.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
pin(v.P/'PACKAGE_MANIFEST064.json','883e8ea4975bce779724a3ba2f6b28a03cda9666f14d80af2c39e4163ce88a1a')
prod=read(v.P/'PACKAGE_MANIFEST064.json');assert len(prod['artifacts'])==10
for n,h in prod['artifacts'].items():pin(v.P/n,h)
result=v.run()
assert result['scoped_dependency_closure']==381 and result['previous_validation']['scoped_closures']['producer']==399
old=read(v.P/'detached_snapshot.json');new=read(v.P/'detached_snapshot064.json');proposal=read(v.P/'proposal064.json')
oldids={r['id']:r for r in old['records']};newids={r['id']:r for r in new['records']}
assert all(newids[k]==r for k,r in oldids.items())
added=[r for r in new['records'] if r['id'] not in oldids];assert len(added)==4
for r in proposal['records']:assert all(newids[r['id']][k]==val for k,val in r.items())
findings=read(R/'FINDINGS.json');original=read(R.parent/'FINDINGS.json')
for key in ['reader_findings','granularity','unresolved']:assert findings[key]==original[key]
assert findings['P01']['new_records']==proposal['records']
write('NATIVE_RECEIPT.json',result)
write('ATTRIBUTED_FINDINGS.json',findings)
write('EXACT_DELTA.json',dict(records=proposal['records'],changed_cell_record_lists=result['changed_cell_record_lists'],original_records_unchanged=True,old_open_tails=old['open_tails'],new_open_tails=new['open_tails']))
write('INPUT_HASHES.json',inputs)
write('AUDIT.json',dict(status='TECHNICAL_REPAIR_INTAKE_PASS_ONLY',own_checks=['479/482 manifests and members unchanged','all9 external/capture files match','producer064 manifest and10members match','inspected read-only full64+063+064 native verification executed','exact4record additive delta,160cells,4changed record lists; unchanged prior records/partitions/tails','R01/G01-G03/U01-U02 exact preservation'],scope_distinction=dict(original063_broader_closure=399,repair064_core_closure=381,interpretation='Different seed sets; no regression inference.'),attributed_semantics='Same comparator reports bounded P01 repair with morning scope at26a9; not independently adjudicated here.',prior_failures_and_exposure='479/482 frozen originals and all their failures/exposure sequencing retained unchanged; this agent is nonblind from482 onward.',limitations=['No fresh semantic adjudication, new credit, admission, eligibility, publication or canonical writes.','Four inherited malformed scopes persist; no whole-history scope PASS.','No source-only independence claimed for this repair intake.'],new_credit=0,canonical_writes=0))
write('MANIFEST.json',dict(status='FROZEN_485_TECHNICAL_ONLY',files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file()}))
print(json.dumps(dict(status='PASS',manifest_sha256=hashlib.sha256((O/'MANIFEST.json').read_bytes()).hexdigest(),closure064=381,closure063=399)))
