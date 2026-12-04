import json,hashlib,runpy
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_cycle3_20261203');pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(D/'MANIFEST.json','99092b857fd88dc8441f8b8f1dd2088e19680c3d9461da99c242c45686336aea');m=rd(D/'MANIFEST.json');assert len(m['files'])==9
for x in m['files']:pin(D/x['path'],x['sha256'])
pin(D/'TYPED_RECORDS.json','fc11aa91ad1e5a05af1413fb782a4ca5c3520428060a5b13f6cfcd675f758e0a');ex=rd(D/'EXPOSURE.json')
for x in ex['accessed_inputs']:pin(x['path'],x['sha256'])
job=rd(ex['accessed_inputs'][0]['path']);src=rd(job['source']['path']);reading=rd(D/'TYPED_RECORDS.json');inv=rd(D/'SOURCE_INVENTORY.json');deps=rd(D/'DEPENDENCIES.json');obs=rd(D/'OBSERVATIONS.json');history=rd(D/'EXECUTION_HISTORY.json');first=rd(D/'FIRST_READING.json');core=job['core_refs'];schema=rd(next(x['path'] for x in job['common_format_inputs'] if x['path'].endswith('schema.json')));Draft202012Validator(schema).validate(reading)
authoritypath=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/MEGILLAH_CYCLE3_DETACHED_AUTHORIZATION_019.json');pin(authoritypath,'483feb7e523beaaac2325d468aa8d50751e8a27f545d166efeec4755df3c7827');authority=json.loads(authoritypath.read_text());assert authority['core_coordinates']==job['core_coordinates'] and authority['source_sha256']==job['source']['sha256'] and authority['neutral_job_sha256']==m['neutral_job_sha256']
segments={}
for pi,page in enumerate(src['text']):
 for si,t in enumerate(page):
  sid='seg_'+H(f"Megillah|{src['versionTitle']}|{pi}|{si}".encode())[:20];ref=f"Megillah {pi//2+1}{'b' if pi%2 else 'a'}:{si+1}";segments[sid]={'id':sid,'ref':ref,'source_index':[pi,si],'text':t,'text_sha256':H(t.encode())}
assert len(inv['segments'])==len(inv['read_extent'])==88;readrefs={'Megillah '+ref for ref in inv['read_extent']};assert len(readrefs-set(core))==68
for x in inv['segments']:
 expected=segments[x['id']]
 for key in expected:assert x[key]==expected[key]
records={x['id']:x for x in reading['records']};assert len(records)==225;quotes=0;parts={r:[] for r in core};fk=[]
for k,x in records.items():
 for t in x['links']:assert t in records;fk.append((k,t))
 for e in x['evidence']:
  seg=segments[e['segment_id']];assert seg['ref'] in readrefs and 0<=e['start_char']<e['end_char']<=len(seg['text']) and seg['text'][e['start_char']:e['end_char']]==e['quote'];quotes+=1
  if x['layer']=='structure' and x['content']['primary'] and seg['ref'] in parts:parts[seg['ref']].append((e['start_char'],e['end_char']))
 c=x['content']
 if x['layer']=='positions':
  assert records[c['claim_id']]['layer']=='claims'
  if c.get('question_id'):assert records[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  for key in ['source_id','target_id']:assert records[c[key]]['layer'] in allowed
for ref,spans in parts.items():
 end=0
 for start,stop in sorted(spans):assert start==end;end=stop
 assert end==len(next(x['text'] for x in segments.values() if x['ref']==ref))
tails=sorted(k for k,x in records.items() if x['layer']=='structure' and x['content']['boundary']!='closed');assert sorted(reading['open_tails'])==tails==deps['open_tails']==[]
layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(reading['coverage'])==160 and {(segments[c['segment_id']]['ref'],c['layer']) for c in reading['coverage']}=={(ref,l) for ref in core for l in layers};zeros=[]
for c in reading['coverage']:
 assert c['rationale'] and c['extraction_state']=='completed' and bool(c['record_ids'])==(c['extraction_result']=='records_found')
 for k in c['record_ids']:assert k in records and (c['layer']=='reconciliation' or records[k]['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in records[k]['evidence'])
 if not c['record_ids']:zeros.append(c)
assert len(obs['segment_observations'])==20 and {x['ref'] for x in obs['segment_observations']}==set(core)
for x in deps['context_only_typed']+deps['cross_core']:
 for k in x['record_ids']:assert k in records
# Independently execute only native validator on own reader state; never load canonical jobs.
runner=next(x['path'] for x in job['common_format_inputs'] if x['path'].endswith('runner.py'));ns=runpy.run_path(runner,run_name='source_only_synthetic388');contract={k:reading[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']};synthetic=ns['validate_apply'](ns['empty'](),reading,segments,contract);assert len(synthetic['records'])==225 and len(synthetic['coverage'])==160
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['source_refs']}
for n in [278,284,291,304,317,318,324,326,335,356,359,384]:
 z=rd(R/f'delegated{n}_intake/audit.json');rows=z['readings'] if 'readings' in z else [z]
 for row in rows:
  for ref in row['new_source_refs']:union.add((sh[ref.split(' ')[0]],ref))
plans={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(union)==2846 and len(union&plans)==2401 and len(union-plans)==445
ov=[ref for ref in core if (job['source']['sha256'],ref) in union];fresh=[ref for ref in core if ref not in ov];plan=next(t for t in ledger['tractates'] if t['tractate']=='Megillah');prob=sorted(set(fresh)&set(plan['probability_refs']));endpoint=sorted(set(fresh)&set(plan['endpoint_refs']));outside=sorted(set(fresh)-set(prob)-set(endpoint))
a={'status':'PASS_SOURCE_ONLY_TECHNICAL_WITH_PRESERVED_EXECUTION_AND_EXPOSURE_LIMITS','core_refs':core,'new_source_refs':fresh,'prior_source_overlap_refs':ov,'recommended_unique_source_credit':len(fresh),'baseline_source_union':2846,'recommended_source_union':2846+len(fresh),'new_probability_refs':prob,'new_endpoint_refs':endpoint,'new_outside_plan_refs':outside,'recommended_source_plan':2401+len(set(prob)|set(endpoint)),'recommended_source_outside_plan':445+len(outside),'source_sha256':reading['source_sha256'],'records':225,'core_cells':160,'quotes':quotes,'zero_dispositions':zeros,'primary_partitions':20,'open_tails':tails,'native_own_synthetic_validation':'PASS independent intake execution; no canonical job load','read_refs':sorted(readrefs),'context_refs':sorted(readrefs-set(core)),'observations_preserved':obs,'execution_history_preserved':history,'reader_exposure_declaration':ex,'authority_check':{'sha256':pins[str(authoritypath)],'exact_scope':True,'intaker_access':'Parsed full JSON in memory but inspected/emitted only keys and source/scope/neutral-job bindings; did not inspect prior-annotation fields. Reader received hash-only activation per declaration.'},'limits':['Parent-reported fork_none plus reader self-report are not authenticated telemetry; prior handoff exposure including8b13 preserved.','Windows write-length failure before execution preserved; no invented successful first write.','No producer/comparator material inspected; prior ledgers accessed only for source-coordinate accounting.','Mechanical schema/FK/graph/offset/partition/tail checks and own-state validation are not semantic certification.','No production-owner authority from neutral reader placeholders; context earns0corecredit.'],'source_credit_awarded':0,'comparison_credit':0,'context_credit':0,'admission':False,'eligibility_change':False}
(O/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(len(fresh),ov,quotes,len(zeros),len(prob),len(endpoint),len(outside))
