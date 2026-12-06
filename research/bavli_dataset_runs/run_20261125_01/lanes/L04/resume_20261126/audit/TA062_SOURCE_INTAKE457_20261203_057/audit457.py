import pathlib,json,hashlib,sys,importlib.util,subprocess,collections,datetime
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent
R=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20c_20261203')
N=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261203_043/NEUTRAL_JOB.json')
H=lambda b:hashlib.sha256(b).hexdigest()
L=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
inputs=[]
def pin(p,h=None,prefix=None):
 p=pathlib.Path(p); actual=H(p.read_bytes()); assert h is None or h==actual,(str(p),h,actual); assert prefix is None or actual.startswith(prefix); inputs.append(dict(path=str(p),sha256=actual)); return actual
def save(n,x):
 with (O/n).open('x',encoding='utf-8') as f: json.dump(x,f,ensure_ascii=False,indent=2)
pin(N,prefix='88768e0d'); pin(R/'FINAL_MANIFEST.json','19650cefa0e8c358c9f210041d54ffbb48ac9845ba0e3218096f9704579fabce')
M=L(R/'FINAL_MANIFEST.json')
for n,h in M['files'].items(): pin(R/n,h)
J=L(N); assert J==L(R/'neutral_job.json')
for v in J['common_documents']+[J['source'],J['original_source_schema'],J['native_validator']]:pin(v['path'],v['sha256'])
D=L(J['source']['path']); rows=L(R/'source_excerpt.json'); segments={x['id']:x for x in rows}
assert len(rows)==len(segments)
for x in rows:
 a,b=x['source_index']; assert x['text']==D['text'][a][b]; assert H(x['text'].encode())==x['text_sha256']; assert x['ref']==f'Taanit {a//2+1}{"a" if a%2==0 else "b"}:{b+1}'; assert x['id']=='seg_'+H(f'Taanit|{D["versionTitle"]}|{a}|{b}'.encode())[:20]
for x in J['source_coordinate_manifest']:
 assert all(segments[x['id']][k]==v for k,v in x.items())
core={x['id'] for x in J['source_coordinate_manifest']}; assert len(core)==20
sp=importlib.util.spec_from_file_location('audited_native',R/'native/runner.py');r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
p=L(R/'initial/proposal.json'); e=L(R/'self_audit/errata.json'); contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
assert contract['source_sha256']==J['source']['sha256']; assert contract['schema_sha256']==J['common_documents'][1]['sha256']; assert contract['protocol_sha256']==J['common_documents'][0]['sha256']
initial=r.validate_apply(r.empty(),p,segments,contract); final=r.validate_apply(initial,e,segments,contract)
summaries=[]
for label,state in [('initial',initial),('initial_plus_errata',final)]:
 active={x['id']:x for x in state['records'] if x['release_state']=='valid'}
 assert len(state['coverage'])==160 and {(c['segment_id'],c['layer']) for c in state['coverage']}=={(s,l) for s in core for l in J['required_layers']}
 for x in active.values():
  c=x['content'];layer=x['layer']
  if layer in ['claims','attributions']:
   assert c['scope'] in x['links'] and c['scope'] in active
   assert active[c['scope']]['layer'] in (['utterances','structure'] if layer=='claims' else ['utterances','claims','positions','questions'])
  if layer=='positions':assert c['claim_id'] in x['links'] and (c['question_id'] is None or c['question_id'] in x['links'])
  if layer=='edges':assert c['source_id'] in x['links'] and c['target_id'] in x['links']
  assert all(d in active for d in x['links'])
 zeros=[]
 for c in state['coverage']:
  assert c['extraction_state']=='completed' and c['rationale'].strip()
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={x['id'] for x in active.values() if x['layer']==c['layer'] and any(v['segment_id']==c['segment_id'] for v in x['evidence'])}
  if not c['record_ids']: zeros.append(c)
 summaries.append(dict(stage=label,active_records=len(active),layers=dict(collections.Counter(x['layer'] for x in active.values())),cells=160,zero_cells=zeros,open_tails=state['open_tails'],context_only_records=sum(not any(v['segment_id'] in core for v in x['evidence']) for x in active.values())))
assert final==L(R/'final/replayed_state.json')
context=L(R/'initial/context_exposure.json');assert not set(context['fully_reviewed_context'])&set(J['core_refs'])
om=L(R/'self_audit/omission_reread.json');assert {x['ref'] for x in om}==set(J['core_refs']) and len(om)==20
for x in om: assert x['source_sha256']==next(v['text_sha256'] for v in J['source_coordinate_manifest'] if v['ref']==x['ref']) and x['observations'].strip()
run=subprocess.run([sys.executable,'-B',str(R/'verify_only.py')],capture_output=True,text=True);assert run.returncode==0
save('executions.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),command=[sys.executable,'-B',str(R/'verify_only.py')],returncode=run.returncode,stdout=run.stdout,stderr=run.stderr,in_memory_calls=['empty','validate_apply(initial)','validate_apply(errata)'],validator_inspected='verify_only.py and native runner imports/helpers/validate_apply; no init/submit/replay JOB invoked'))
save('inputhashes.json',inputs)
save('audit.json',dict(status='PASS_TECHNICAL_ONLY',scope='Taanit 26b:14–27b:4',neutral_parsed_equivalence=True,neutral_bytes_differ=True,stages=summaries,context_inventory=context,original_corrections_failures_limits=L(R/'self_audit/ledger.json'),original_qa_limits=L(R/'final/qa.json')['limitations'],initial_recorded_validation=L(R/'self_audit/initial_validation.json'),checks=['all frozen manifest pins','original source coordinates/ref/id/text/quotes','native schema and initial plus errata replay','all 160 cells and zero rationale presence','typed FKs and active dependencies','primary partitions and open tails','final replay equality','20 omission reread entries with source hashes'],isolation=dict(kind='self-report, not telemetry',dispatch='fork_none as attributed by parent dispatch; not independently verifiable',read_extent='Neutral/common/source and frozen reader-only artifacts including annotations for technical checks; no AGENT_HANDOFF, prior history, producer, comparator, authority contents or mixed captures opened.',semantic_reading=False),limitations=['Zero rationales and omission observations checked for presence and source pin, not scholarly sufficiency.','Source-only means isolation from producer/history; reader annotations were processed and selected audit observations displayed. This is not a fresh independent semantic reading.','No semantic adjudication, admission, credit, frontier movement, canonical writes, or global deduplication. Global deduplication belongs to parent.']))
save('manifest.json',dict(kind='ADDITIVE_TECHNICAL_INTAKE457',files={n:H((O/n).read_bytes()) for n in ['audit457.py','audit.json','executions.json','inputhashes.json']}))
print(json.dumps({'status':'PASS_TECHNICAL_ONLY','output':str(O),'initial_records':summaries[0]['active_records'],'final_records':summaries[1]['active_records']}))
