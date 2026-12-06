"""Capture read-only validation receipts; no production operations."""
from pathlib import Path
import sys,json,hashlib,subprocess,datetime,collections
O=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def read(n):return json.loads((O/n).read_text(encoding='utf-8'))
def freeze(n,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode();p=O/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
 return sha(b)
base=[sys.executable,'-B','-X','utf8',str(O/'verify_only.py')]
failure=subprocess.run(base+['--initial-only'],capture_output=True,encoding='utf-8')
assert failure.returncode==1 and "('scope_link', 'bb040.read.a10.double.c')" in failure.stderr
freeze('INITIAL_VALIDATION_FAILURE_REPRODUCTION.json',dict(command=base+['--initial-only'],exit_code=failure.returncode,stdout=failure.stdout,stderr=failure.stderr,purpose='Reproduction of preserved initial extended-check failure; native initial validate_apply passes before the scope-link assertion. Original failed invocation preceded additive audit.',captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
result=subprocess.run(base,capture_output=True,encoding='utf-8')
assert result.returncode==0,result.stderr
v=json.loads(result.stdout);assert v['result']=='PASS'
freeze('NATIVE_VALIDATION_RESULT.json',v)
freeze('VALIDATION_EXECUTION_RECEIPT.json',dict(command=base,exit_code=result.returncode,stderr=result.stderr,captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),result_sha256=sha((O/'NATIVE_VALIDATION_RESULT.json').read_bytes()),native_runner_called='validate_apply(empty, initial, bounded_original_segments, contract), then validate_apply(state, additive, ...)',schema_lookup='Permitted common schema, hash identical to neutral pin; runner.HERE redirected solely for schema lookup.',production_init_load_submit_replay_calls=False,read_only=True,python_bytecode_disabled=True))
p=read('self_audit_addendum.json');packet=read('bounded_source_packet.json');core={r['id'] for r in packet['core']}
cr=[r for r in p['records'] if any(e['segment_id'] in core for e in r['evidence'])]
context_only=[r for r in p['records'] if not any(e['segment_id'] in core for e in r['evidence'])]
rows=[]
for s in packet['core']:
 row=dict(ref=s['ref'],segment_id=s['id'],layers={})
 for c in p['coverage']:
  if c['segment_id']==s['id']:row['layers'][c['layer']]=dict(state=c['extraction_state'],result=c['extraction_result'],records=len(c['record_ids']))
 rows.append(row)
freeze('SOURCE_ONLY_QA_REPORT.json',dict(scope='Bava Batra 14a:3–14b:7',verdict='SOURCE_ONLY_READING_COMPLETE_AI_PROVISIONAL',not_a_production_admission=True,not_human_certification=True,not_probability_sample=True,blindness='No producer or prior review contents received; neutral pinned original source only.',core_segments=20,core_cells=160,fully_reviewed_context_refs=['Bava Batra 13b:12','Bava Batra 14a:1','Bava Batra 14a:2'],boundary_only_context=['Bava Batra 14b:8'],context_extra_credit=0,active_records_total=len(p['records']),core_overlapping_unique_records=len(cr),context_only_unique_records=len(context_only),core_overlapping_by_layer=dict(collections.Counter(r['layer'] for r in cr)),context_only_by_layer=dict(collections.Counter(r['layer'] for r in context_only)),layer_cell_matrix=rows,zero_cells=v['zero_cells'],structural_boundaries=[dict(id=r['id'],title=r['content']['title'],boundary=r['content']['boundary'],refs=[next(x['ref'] for x in packet['core']+packet['fully_reviewed_context'] if x['id']==e['segment_id']) for e in r['evidence']]) for r in p['records'] if r['layer']=='structure'],open_tails=[],continuation_findings=['Left-core opening resolves 14a:2; context13b:12–14a:2 included without review credit.','14a:15 לרבות is completed by14b:1 שברי לוחות; one full cross-segment claim and answer relation are present.','14a:8 objection is developed after the baraita at14b:1 and answered at14b:2.','Rabbi Meir attribution closes at14a:11; Rabbi Yehuda account begins14a:12 and ends at14b:1 before ואי ס"ד.','14b:5 ואידך=Rabbi Yehuda;14b:6 reciprocal voice=Rabbi Meir;14b:7 ואידך=Rabbi Yehuda, determined from continuation.','14b:6 replaces the proposed Rav Huna proof for Rabbi Meir with the teaching recited by Rav Yosef; it does not retract Rav Huna’s teaching.','14b:8 opens a new baraita about book order, confirming the closed right boundary.'],limits=['No production comparison, admission or publication performed.','Native schema validation does not establish scholarly correctness.','Uncertainty retained in exact records; no practical halakhic conclusion or synthetic binary answer set asserted.','The number of primary structural units is an editorial segmentation count, not a unique-topic statistic for a corpus.','Initial scope-link failure, quotation omissions and semantic edge corrections remain preserved in immutable originals and additive ledger.'],mechanical_checks=v['checks'],validated_state_sha256=v['state_sha256'],source_attribution='Wikisource Talmud Bavli via Sefaria Export; CC-BY-SA, no numeric version asserted.',ml_eligible=False))
freeze('FINAL_SOURCE_ONLY_RECEIPT.json',dict(completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),actual_start_utc='2026-12-03 20:38:36 UTC',initial_freeze=read('INITIAL_FREEZE_RECEIPT.json')['frozen_utc'],additive_freeze=read('ADDITIVE_FREEZE_RECEIPT.json')['frozen_utc'],core_segments=20,core_cells=160,context_extra_credit=0,active_records=511,initial_records_preserved=477,comparison_exposure=False,production_job_access=False,production_submission=False,commits_or_publication=False,files={f.name:sha(f.read_bytes()) for f in sorted(O.iterdir()) if f.is_file() and f.name!='FINAL_SOURCE_ONLY_RECEIPT.json'},verified_state_sha256=v['state_sha256'],reproduce='python -B -X utf8 "'+str(O/'verify_only.py')+'"',status='Complete independent source-only reading with additive self-audit, ready for separately authorized comparison; not admitted.'))
print(json.dumps(dict(final_receipt_sha256=sha((O/'FINAL_SOURCE_ONLY_RECEIPT.json').read_bytes()),qa_report_sha256=sha((O/'SOURCE_ONLY_QA_REPORT.json').read_bytes()),validation_result_sha256=sha((O/'NATIVE_VALIDATION_RESULT.json').read_bytes()),core_records=len(cr),context_only_records=len(context_only),completed_utc=read('FINAL_SOURCE_ONLY_RECEIPT.json')['completed_utc']),indent=2))
