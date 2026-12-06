import json,hashlib,runpy,contextlib,io
from pathlib import Path
O=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20c_20261203')
D=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated473_source_intake')
def read(p): return json.loads(p.read_bytes())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
with contextlib.redirect_stdout(io.StringIO()): v=runpy.run_path(str(O/'verify_only.py'))
n=v['n']; state=v['state']; scope=read(O/'source_scope.json'); segs=v['segs']; final=read(O/'final.standalone.native.json')
m=read(O/'terminal.manifest.json'); members=[{'file':k,'expected':h,'actual':sha(O/k),'match':sha(O/k)==h} for k,h in m['files'].items()]
assert len(members)==20 and all(x['match'] for x in members)
for c in n['source_coordinate_manifest']:
 s=segs[c['id']]; assert all(s[k]==c[k] for k in c)
assert n['core_refs']==scope['core_refs']
coreids={s['id'] for s in segs.values() if s['ref'] in n['core_refs']}
core=[c for c in state['coverage'] if c['segment_id'] in coreids]; context=[c for c in state['coverage'] if c['segment_id'] not in coreids]
assert len(core)==160 and len(context)==8
assert {segs[c['segment_id']]['ref'] for c in context}=={'Bava Batra 15a:16'}
assert all(c['extraction_state']=='completed' for c in core+context)
zero=[dict(ref=segs[c['segment_id']]['ref'],**c) for c in core+context if not c['record_ids']]
assert all(c['rationale'].strip() for c in zero)
events=read(O/'selfaudit.ledger.json')['events']+[read(O/'selfaudit.second.ledger.json')]
assert [e['id'] for e in events]==['SA'+str(i) for i in range(1,9)]
report=dict(status='TECHNICAL_SOURCE_ONLY_INTAKE_PASS_NOT_SEMANTIC_ADMISSION',manifest_sha256=sha(O/'terminal.manifest.json'),member_count_including_terminal=21,members=members,neutral_job=str(v['N']),neutral_sha256=sha(v['N']),pin_checks='Passed replay for source, original schema, native validator and all common documents',coordinates_verified=21,core_coordinate_manifest_entries_verified=20,core_cells=len(core),context_cells=len(context),context_refs=['Bava Batra 15a:16'],active_records=len(v['active']),initial_records=len(read(O/'initial.native.json')['records']),layer_counts={l:sum(r['layer']==l for r in v['active'].values()) for l in n['required_layers']},zero_cells=zero,open_tails=state['open_tails'],selfaudit_events=events,reported_failures=dict(qa=read(O/'QA_REPORT.json')['mechanical_failures'],first_ledger=read(O/'selfaudit.ledger.json')['mechanical_failure_attempts']),failure_note='No mechanical failures reported in supplied logs; SA1-SA8 preserved as reported defects, including SA8 introduced by first self-audit despite mechanical pass. No inference about unrecorded attempts.',historical_final_active_preserved=True,authoritative_final='final.standalone.native.json',final_sha256=sha(O/'final.standalone.native.json'),exposure_and_chronology='Reader exposure/chronology are self-reports, not telemetry. This intake is technical only, not another independent blind semantic reading.',exposure_selfreport=read(O/'exposure_log.json'),credits_added=0,canonical_writes=False,global_dedup='Reserved to parent; no local credits or acceptance',limits=['No semantic adjudication','No producer comparison','No canonical source writes','No probability or accuracy inference','Context does not increase core denominator'],inspection_scope='Only terminal-listed reader packet files, embedded neutral job, and neutral-referenced source/common annotations/native validator. Did not read handoff/history/producer/comparator/authority contents/mixed capture/current findings.')
(D/'intake.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'core_cells':len(core),'context_cells':len(context),'zero_core':sum(c['segment_id'] in coreids for c in zero),'zero_context':sum(c['segment_id'] not in coreids for c in zero),'open_tails':state['open_tails'],'events':len(events),'report_sha256':sha(D/'intake.json')},indent=2))
