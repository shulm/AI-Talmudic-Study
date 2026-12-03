"""Additive technical intake only. Never writes reader inputs or production state."""
import sys,json,hashlib,subprocess,importlib.util,datetime
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20b_20261203')
J=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261203_030/NEUTRAL_JOB.json')
inputs={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
 p=Path(p);inputs[str(p)]=sha(p);return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,x):
 p=OUT/n
 with p.open('x',encoding='utf-8') as f: json.dump(x,f,ensure_ascii=False,indent=2)
assert sha(J)=='5ecee537ab6d82b0435886a0a323af64a5b93e155e15a0dc8bb6cf74e926939c'
j=read(J);ex=read(R/'exposure_initial.json')
for f in ex['permitted_files']:
 assert sha(f['path'])==f['sha256'];inputs[f['path']]=f['sha256']
final=read(R/'FINAL_SOURCE_ONLY_RECEIPT.json')
assert sha(R/'FINAL_SOURCE_ONLY_RECEIPT.json')=='d245e2c787a54da233c9d754bba4dafc4cb9e51d35155d3e2e710d3cb8e1e00d'
for receipt in [final,read(R/'INITIAL_FREEZE_RECEIPT.json'),read(R/'ADDITIVE_FREEZE_RECEIPT.json')]:
 for n,h in receipt['files'].items(): assert sha(R/n)==h;inputs[str(R/n)]=h
assert final['initial_freeze']<final['additive_freeze']<final['completed_utc']
packet=read(R/'bounded_source_packet.json');source=read(j['source']['path'])
assert [{k:r[k] for k in ['id','ref','source_index','text_sha256']} for r in packet['core']]==j['source_coordinate_manifest']
assert hashlib.sha256((json.dumps(j['source_coordinate_manifest'],ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()==j['core_coordinate_manifest_sha256']
segments={r['id']:r for key in ['core','fully_reviewed_context','boundary_only_context'] for r in packet[key]}
for r in segments.values():
 i,k=r['source_index'];assert source['text'][i][k]==r['text'];assert hashlib.sha256(r['text'].encode()).hexdigest()==r['text_sha256']
spec=importlib.util.spec_from_file_location('intake_native',j['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
native.HERE=Path(j['common_documents'][1]['path']).parent
a=read(R/'independent_initial.json');b=read(R/'self_audit_addendum.json');contract={k:a[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
s0=native.validate_apply(native.empty(),a,segments,contract);s1=native.validate_apply(s0,b,segments,contract)
assert native.sha(native.encoded(s1))==final['verified_state_sha256']
executions=[]
for args in [['--initial-only'],[]]:
 p=subprocess.run([sys.executable,'-B','-X','utf8',str(R/'verify_only.py'),*args],capture_output=True,text=True,encoding='utf-8')
 executions.append(dict(args=args,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr))
assert executions[0]['returncode']==1 and "('scope_link', 'bb040.read.a10.double.c')" in executions[0]['stderr']
assert executions[1]['returncode']==0
verified=json.loads(executions[1]['stdout']);assert verified['state_sha256']==final['verified_state_sha256']
omissions=read(R/'omission_inventory_addendum.json');cells=[c for row in omissions for c in row['cell_inventory']]
assert len(cells)==160 and {(c['segment_id'],c['layer']) for c in cells}=={(r['id'],l) for r in packet['core'] for l in j['required_layers']}
for c in cells:
 actual=next(z for z in s1['coverage'] if (z['segment_id'],z['layer'])==(c['segment_id'],c['layer']))
 for k in c: assert c[k]==actual[k],(c['segment_id'],c['layer'],k)
qa=read(R/'SOURCE_ONLY_QA_REPORT.json');ledger=read(R/'SELF_AUDIT_LEDGER.json')
audit=dict(kind='TECHNICAL_SOURCE_ONLY_INTAKE_451_NOT_SEMANTIC_READING',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),agent='/root/source_bb451',dispatch_attribution='Parent dispatched with fork_none per parent task; this is self-report, not independent runtime telemetry.',scope=dict(core_refs=j['core_refs'],core_coordinates=j['source_coordinate_manifest'],fully_reviewed_context_refs=ex['fully_reviewed_context_refs'],boundary_only_context_refs=ex['boundary_only_context_refs'],incidental_display_refs=ex['incidental_display_refs'],review_extent='All 160 cells mechanically checked; no new semantic reading. Context review extent is reader self-report.',credit_awarded=0,global_dedup='deferred to root'),pins_verified=True,receipt_hashes_verified=True,freeze_chronology='Recorded timestamps ordered; historical isolation/chronology cannot be authenticated from receipts alone.',initial_native_pass=True,initial_extended_failure_preserved=executions[0],additive_native_and_extended_result=verified,omission_inventory_160_cells_matches=True,reader_events_preserved_without_semantic_endorsement=ledger,reader_limits_preserved=qa['limits'],reader_exposure_incident=ex['read_incident'],limitations=['No authority contents inspected; dispatch authorization not independently authenticated.','No producer/comparator/mixed capture/handoff contents accessed.','No semantic disputes resolved, certification, admission, production mutation, or new independent reading claimed.','Zero rationales and omission observations checked for exact-cell presence/consistency, not substantive scholarly sufficiency.'],intake_command_incident='Read-only inspection assumed omission inventory was a dictionary; AttributeError because it is a list. Corrected inspection, no input mutation.')
save('AUDIT.json',audit);save('INPUT_HASHES.json',inputs);save('VALIDATION_EXECUTIONS.json',executions)
save('MANIFEST.json',dict(artifact_kind='exclusive_additive_intake451',files={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},input_count=len(inputs),credit_awarded=0,global_dedup_deferred=True))
print(json.dumps(dict(result='PASS',core_cells=160,active_records=verified['active_records'],zero_cells=len(verified['zero_cells']),open_tails=verified['open_tails'],audit=str(OUT/'AUDIT.json'))))
