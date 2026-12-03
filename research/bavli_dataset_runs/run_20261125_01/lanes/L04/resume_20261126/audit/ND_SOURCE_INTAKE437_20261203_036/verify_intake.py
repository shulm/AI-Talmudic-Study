import json, hashlib, importlib.util, sys
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20_20261203')
J=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261203_027/NEUTRAL_JOB.json')
inputs={}
def sha(b): return hashlib.sha256(b).hexdigest()
def data(p):
 p=Path(p); b=p.read_bytes(); inputs[str(p)]=sha(b); return json.loads(b.decode('utf-8-sig'))
def pin(p,h):
 p=Path(p); inputs[str(p)]=sha(p.read_bytes()); assert inputs[str(p)]==h,str(p)
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def save(n,x):
 b=enc(x); p=O/n
 if p.exists(): assert p.read_bytes()==b,n
 else:
  with p.open('xb') as f:f.write(b)
pin(J,'60afe16dca685981309a8369b28faf576483270ceb3879f543318f4506c2bdde')
j=data(J)
for x in [j['source'],j['original_source_schema'],j['native_validator']]+j['common_documents']:pin(x['path'],x['sha256'])
for n,h in {'READING.initial.json':'74c9043d40b8d2546736d079dd883f27bceb4d4cd24f5296ad3b3a3ccbba7c0c','ERRATA.additive.json':'715e8eb9feb121062e584082654f9582323c43e74805c2b8b0469e74682fc25f','FINAL_RECEIPT.json':'2a97becd73f1cf03b60adf1bcc7c251756aa885d08eb444966a914ec63f64b6a'}.items():pin(R/n,h)
for n in ['FREEZE.initial.json','FINAL_RECEIPT.json']:
 for f,h in data(R/n)['files'].items():pin(R/f,h)
scope=data(R/'SOURCE_SCOPE.initial.json'); source=data(j['source']['path']); segments={x['id']:x for x in scope['core']}
assert len(segments)==20 and [x['ref'] for x in scope['core']]==j['core_refs']
assert sha(enc(j['source_coordinate_manifest']))==j['core_coordinate_manifest_sha256']
for x in j['source_coordinate_manifest']:
 s=segments[x['id']]; assert all(s[k]==v for k,v in x.items()); a,b=x['source_index']; assert s['text']==source['text'][a][b]; assert sha(s['text'].encode())==x['text_sha256']
assert sum(len(p) for p in source['text'])==j['source']['source_segments']
assert len(scope['context'])==1 and scope['context'][0]['ref']=='Nedarim 65b:4' and scope['context'][0]['text']==source['text'][129][3]
spec=importlib.util.spec_from_file_location('intake437_native',j['native_validator']['path']); native=importlib.util.module_from_spec(spec); spec.loader.exec_module(native)
native.HERE=Path(j['common_documents'][1]['path']).parent
p=data(R/'READING.initial.json'); e=data(R/'ERRATA.additive.json'); initial=native.validate_apply(native.empty(),p,segments,p); final=native.validate_apply(initial,e,segments,p)
assert enc(final)==(R/'STATE.final.json').read_bytes()
assert enc(final)==enc(native.validate_apply(native.validate_apply(native.empty(),p,segments,p),e,segments,p))
assert all(x in final['records'] for x in initial['records'])
assert not any(x.get('supersedes') for x in e['records'])
checks={}; summaries={}
for label,s in [('initial',initial),('final',final)]:
 rs={r['id']:r for r in s['records']}; cs={(c['segment_id'],c['layer']):c for c in s['coverage']}
 assert set(cs)=={(sid,l) for sid in segments for l in j['required_layers']}
 assert all(c['extraction_state']=='completed' and c['rationale'].strip() for c in cs.values())
 for rid,r in rs.items():
  assert r['review_state']=='unreviewed' and r['ml_eligible'] is False
  for ev in r['evidence']:assert rid in cs[(ev['segment_id'],r['layer'])]['record_ids']
  assert all(z in rs for z in r['links'])
  c=r['content']
  if r['layer']=='attributions':assert c['scope'] in r['links'] and rs[c['scope']]['layer'] in ['claims','questions','utterances','positions']
  if r['layer']=='claims':assert any(rs[z]['layer']=='utterances' for z in r['links'])
  if r['layer']=='positions':assert c['claim_id'] in r['links'] and (not c['question_id'] or c['question_id'] in r['links'])
  if r['layer']=='edges':assert all(c[k] in r['links'] for k in ['source_id','target_id'])
 summaries[label]={'records':len(rs),'records_by_layer':dict(Counter(r['layer'] for r in rs.values())),'coverage_cells':len(cs),'coverage_results':dict(Counter(c['extraction_result'] for c in cs.values())),'open_tails':s['open_tails'],'evidence_spans':sum(len(r['evidence']) for r in rs.values())}
omission=data(R/'OMISSION_REREAD.initial.json'); assert [x['ref'] for x in omission]==j['core_refs']; assert all(x['observation'] and x['source_omission_check'] and x['uncertainty'] for x in omission)
plan=data(R/'PLAN.initial.json'); selfaudit=data(R/'SELF_AUDIT.json')
changes=[]
old={(c['segment_id'],c['layer']):c for c in p['coverage']}
for c in e['coverage']:
 if c!=old[(c['segment_id'],c['layer'])]:changes.append({'before':old[(c['segment_id'],c['layer'])],'after':c})
save('PRESERVATION.json',{'initial_freeze':data(R/'FREEZE.initial.json'),'plan':plan,'self_audit':selfaudit,'omission_inventory':omission,'zero_cells_initial':[c for c in p['coverage'] if not c['record_ids']],'zero_cells_final':[c for c in final['coverage'] if not c['record_ids']],'coverage_changes':changes,'added_record_ids':[r['id'] for r in e['records']],'uncertainties':[{'id':r['id'],'uncertainty':r['uncertainty']} for r in final['records'] if r['uncertainty']]})
save('AUDIT.json',{'task':'intake437','verdict':'TECHNICAL_CHECKS_PASS_NO_SEMANTIC_OR_ADMISSION_CREDIT','summaries':summaries,'added_records':len(e['records']),'changed_coverage_cells':len(changes),'checks_passed':['all pinned input hashes','all initial/final receipt file hashes','original coordinates and all quote offsets through native validation','source coordinate manifest','initial records preserved without revision','native initial and additive validation','exact final state reproduction and deterministic replay','160 completed cells in each state','nonempty zero-cell rationale and omission inventory presence','typed FKs and links and reverse coverage','primary character partitions','continuation endpoint types and exact open-tail inventory','all annotations remain unreviewed and ML ineligible'],'context_reported':scope['context'],'context_credit':0,'authority':'Notice only: '+plan['authorization'],'provenance':{'role':'source-only technical intake; initial reader annotations inspected; not independent blind semantic reader','fork_none':'Parent assigned source-only fresh context; no prior conversation beyond AGENTS/environment and assignment visible. Self-report, not telemetry attestation.','content_inspected':['neutral job','common protocol/schema/prompt','reader initial/additive/final JSON and receipts','reader verify_only.py','native runner imports and validate_apply','pinned original source for technical coordinate/quote checks'],'hash_only':['original source schema','reader build_reading.py','reader additive_audit.py'],'excluded':['AGENT_HANDOFF.md','producer artifacts','comparator artifacts','authority contents','prior annotated conversations','unrelated comparisons']},'limits':['No new semantic reading, semantic resolution, scholarly completeness or human certification.','Zero-cell rationales and uncertainties preserved; their substantive adequacy is not certified.','All original qualifications remain in pinned artifacts and PRESERVATION.json.','Global dedup deferred to parent. No admission, qualification, or credited review count awarded.','Native validator imported only and HERE routed to common schema; no production job open/submit or original writes.']})
save('INPUT_HASHES.json',inputs)
save('MANIFEST.json',{'artifact_kind':'source_only_technical_intake437_freeze','files':{n:sha((O/n).read_bytes()) for n in ['verify_intake.py','AUDIT.json','PRESERVATION.json','INPUT_HASHES.json']}})
print(json.dumps({'audit':str(O/'AUDIT.json'),'manifest_sha256':sha((O/'MANIFEST.json').read_bytes()),'summaries':summaries,'added_records':len(e['records']),'changed_coverage_cells':len(changes)}))
