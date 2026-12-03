import json,hashlib,importlib.util,sys,subprocess,copy
from pathlib import Path
sys.dont_write_bytecode=True
O=Path('research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated384_intake').resolve();O.mkdir(exist_ok=True);R=O.parent
D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20_20261203')
pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
for f,h in [('initial_reading.json','bfe33116f250e5898c45f803fd369a6676dd99eb06114c2ec4192dadf8eaadf4'),('source_only_revision.json','1c0e718b6769487820b72cca49a5ca0145d25715838c06e035d6d60b917fcaaf'),('FINAL_FREEZE.json','b0463af92d9197bb99735ea8cc1e0356a0a8e1b5d05ecd20f8d56e9488015df9')]:pin(D/f,h)
for name in ['FREEZE.json','FINAL_FREEZE.json']:
 for f,h in rd(D/name)['sha256'].items():pin(D/f,h)
j=rd(D/'NEUTRAL_JOB.json');exp=rd(D/'exposure.json');inv=rd(D/'context_inventory.json');err=rd(D/'self_audit_errata.json');om=rd(D/'omission_inventory.json')
for x in [j['source'],j['original_source_schema'],j['native_validator']]+j['common_documents']+exp['allowed_inputs']:pin(x['path'],x['sha256'])
neutral=Path(exp['allowed_inputs'][0]['path']);pin(neutral,'a74977872ed0661e315acf5e0e089460c05c9fc3924170d7867b0f295f96f63a')
cap=rd(neutral.parent/'Capacity.json');pin(neutral.parent/'Capacity.json','b19f304132ec23648451e7ebaa22b62aaa53dd09c241d3a5ab5df6c4fcf0053a')
g=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');arel='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/TAANIT_NEXT20_DETACHED_AUTHORIZATION_017.json';a=rd(g/arel);ah='9fc2a26f5a2d5ac83149ca53c20c00679ed87e1f2e478d236061663ec2656bc4';pin(g/arel,ah)
blob=subprocess.check_output(['git','-C',str(g),'show','330a1446:'+arel]);assert hashlib.sha256(blob).hexdigest()==ah
assert a['core_scope']==j['core_refs']
src=rd(j['source']['path']);segments={};byref={}
for i,page in enumerate(src['text']):
 for n,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|{src["versionTitle"]}|{i}|{n}'.encode()).hexdigest()[:20];ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'
  x=dict(id=sid,ref=ref,source_index=[i,n],text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest());segments[sid]=x;byref[ref]=x
for x in j['source_coordinate_manifest']:
 assert all(byref[x['ref']][k]==v for k,v in x.items())
for x in inv['fully_reviewed_context']:assert x==byref[x['ref']]
spec=importlib.util.spec_from_file_location('source_only_native384',D/'native_runner.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
b=rd(D/'initial_reading.json');v=rd(D/'source_only_revision.json');contract={k:b[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
s0=m.validate_apply(m.empty(),b,segments,contract);s1=m.validate_apply(s0,v,segments,contract)
active=[r for r in s1['records'] if r['release_state']=='valid'];assert len(active)==622 and len(s1['records'])==1244
mapping=err['revision_mapping'];assert set(mapping)=={r['id'] for r in b['records']} and set(mapping.values())=={r['id'] for r in active}
checks=[]
for prop in [b,v]:
 idx={r['id']:r for r in prop['records']};spans=0
 for r in idx.values():
  c=r['content'];required=[]
  for e in r['evidence']:assert segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];spans+=1
  if r['layer']=='claims':required=[c['scope']];assert idx[c['scope']]['layer']=='structure'
  if r['layer']=='attributions':required=[c['scope']];assert idx[c['scope']]['layer'] in ['claims','questions','utterances','positions']
  if r['layer']=='positions':required=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
  if r['layer']=='edges':required=[c['source_id'],c['target_id']]
  assert set(required)<=set(r['links']) and set(r['links'])<=set(idx)
 for c in prop['coverage']:
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in idx.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 assert len(prop['coverage'])==160
 checks.append(dict(records=len(idx),spans=spans,cells=160,zero_cells=sum(not c['record_ids'] for c in prop['coverage']),tails=len(prop['open_tails'])))
assert rd(D/'final_active_claim_inventory.json')==[dict(id=r['id'],content=r['content'],evidence=r['evidence'],uncertainty=r['uncertainty']) for r in active if r['layer']=='claims']
assert {(c['ref'],c['layer']) for c in om['zero_cells']}=={(segments[c['segment_id']]['ref'],c['layer']) for c in v['coverage'] if not c['record_ids'] and c['layer']!='reconciliation'}
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};sourcepins={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake','delegated324_intake','delegated326_intake','delegated335_intake','delegated356_intake','delegated359_intake']:
 z=rd(R/name/'audit.json')
 for row in z.get('readings',[z]):
  for ref in row['new_source_refs']:ledger.add((sourcepins[ref.split(' ')[0]],ref))
allplan={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger)==2826 and len(ledger&allplan)==2391 and len(ledger-allplan)==435
plan=next(t for t in old['tractates'] if t['tractate']=='Taanit');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256'])
ov=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in ov];prob=[r for r in new if r in plan['probability_refs']];end=[r for r in new if r in plan['endpoint_refs']];outside=sorted(set(new)-set(prob)-set(end))
out=dict(kind='delegated384_technical_source_only_intake',status='PASS_TECHNICAL_ONLY',checks=checks,native_replay='Own in-memory exact pinned validate_apply empty -> initial -> additive revision; no production state or canonical writes',superseded_initial_records=622,active_records=622,source_sha256=j['source']['sha256'],core_refs=j['core_refs'],context_refs=[x['ref'] for x in inv['fully_reviewed_context']],incidental_display_refs=inv['incidental_display_refs'],read_count=len(set(j['core_refs'])|{x['ref'] for x in inv['fully_reviewed_context']}),context_count=len(inv['fully_reviewed_context']),display_correction=inv['display_correction'],initial_errors_and_corrections=err,omission_inventory=om,source_limits=inv['limits'],authority=dict(path=str(g/arel),sha256=ah,git_commit='330a1446',exact_git_blob=True,authorized_at_utc=a['authorized_at_utc'],neutral_job_historical_status=j['artifact_kind']),provenance='Parent-reported fresh fork_none and neutral dispatch; capacity receipt checked. Reader nonexposure is self-report, not complete platform telemetry. Technical intaker has prior review exposure; authority parsed only for hash/scope/time, no current producer/comparison/readiness annotations inspected or passed to reader.',baseline_source_union=2826,baseline_source_plan=2391,baseline_source_outside_plan=435,prior_source_overlap_refs=ov,new_source_refs=new,new_probability_refs=prob,new_endpoint_refs=end,new_outside_plan_refs=outside,recommended_unique_source_credit=len(new),recommended_source_union=2826+len(new),recommended_source_plan=2391+len(set(prob)|set(end)),recommended_source_outside_plan=435+len(outside),credit_awarded_here=0,comparison_credit=0,context_credit=0,admission=False,eligibility_change=False,limits=['Mechanical evidence/offsets, native schema/FKs/graph/partitions/tails and coverage checks are not a new semantic review or scholarly certification.','All original errors, additive correction reasons, and source uncertainties remain preserved.','Source credit is recommended only, subject to root acceptance; no comparison dedup substituted.'])
for p,h in pins.items():assert sha(p)==h
for name,obj in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(out,ensure_ascii=True)[:1500]);print('READY',len(new),len(prob),len(end),len(outside))

