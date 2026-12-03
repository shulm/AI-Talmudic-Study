import json, hashlib, collections
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent; R=O.parent; D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20_20261203'); pins={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p); pins[str(p)]=sha(p); return json.loads(p.read_text('utf-8-sig'))
def pin(p,h): assert sha(p)==h,str(p); pins[str(p)]=h
import importlib.util,sys
sys.dont_write_bytecode=True
for n,h in [('FROZEN_MANIFEST.json','5e7b87c543a55fa624631b0eb8d19943c4a5f086d9ba3bfe4a5766b68c03c0b0'),('SELF_AUDIT_MANIFEST.json','3a4e5d0380f91fa694f204b3565ca1435f0949840c5613457fc4a1aea58bcf5c')]:
 pin(D/n,h)
 for f,h in rd(D/n)['artifacts'].items():pin(D/f,h)
jobpath=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_CAPACITY_20261203_005/NEUTRAL_JOB_V2.json');pin(jobpath,'322eda0d0ef3a53433f993fad04088b6e225e62f6493e23652cdcaf1447bd67b');j=rd(jobpath)
exp=rd(D/'EXPOSURE.json');err=rd(D/'ERRATA_001.json');qa=rd(D/'QA_REPORT.json');om=rd(D/'OMISSION_INVENTORY.json');claims=rd(D/'SOURCE_CLAIM_INVENTORY.json')
for x in exp['source_and_tool_inputs']:pin(x['path'],x['sha256'])
b=rd(D/'INITIAL_READING.json');v=rd(D/'EFFECTIVE_READING_V2.json')
src=rd(j['source']['path']);schema=rd(j['common_documents'][1]['path'])
texts={}; refs={}; byref={}
for i,page in enumerate(src['text']):
 for n,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Bava Batra',src['versionTitle'],str(i),str(n)]).encode()).hexdigest()[:20]
  ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'; texts[sid]=t;refs[sid]=ref;byref[ref]=(sid,t)
for x in j['source_coordinate_manifest']:
 i,n=x['source_index']; assert src['text'][i][n]==byref[x['ref']][1];assert hashlib.sha256(src['text'][i][n].encode()).hexdigest()==x['text_sha256']
core={byref[x][0] for x in j['core_refs']}; layers={'structure','utterances','claims','questions','attributions','positions','edges','reconciliation'}
def validate(o):
 Draft202012Validator(schema).validate(o); idx={x['id']:x for x in o['records']};assert len(idx)==len(o['records']); spans=0
 assert o['source_sha256']==j['source']['sha256'] and o['schema_sha256']==j['common_documents'][1]['sha256'] and o['protocol_sha256']==j['common_documents'][0]['sha256']
 for rec in idx.values():
  for e in rec['evidence']:
   assert 0<=e['start_char']<e['end_char']<=len(texts[e['segment_id']]);assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote'];spans+=1
  assert all(x in idx for x in rec['links'])
  c=rec['content']
  if rec['layer']=='positions':
   assert idx[c['claim_id']]['layer']=='claims'
   if c['question_id'] is not None:assert idx[c['question_id']]['layer']=='questions'
  if rec['layer']=='edges':
   allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
   assert all(idx[c[k]]['layer'] in allowed for k in ['source_id','target_id'])
 tails={x['id'] for x in idx.values() if x['layer']=='structure' and x['content']['boundary']!='closed'};assert len(o['open_tails'])==len(set(o['open_tails'])) and set(o['open_tails'])==tails
 cells={(x['segment_id'],x['layer']) for x in o['coverage']};assert len(cells)==len(o['coverage'])==160 and cells=={(s,l) for s in core for l in layers}
 for c in o['coverage']:
  assert c['extraction_state']=='completed'
  for rid in c['record_ids']:
   assert rid in idx and (c['layer']=='reconciliation' or idx[rid]['layer']==c['layer']);assert any(e['segment_id']==c['segment_id'] for e in idx[rid]['evidence'])
  assert bool(c['record_ids'])==(c['extraction_result']=='records_found')
 for sid in core:
  intervals=sorted((e['start_char'],e['end_char']) for rec in idx.values() if rec['layer']=='structure' and rec['content']['primary'] for e in rec['evidence'] if e['segment_id']==sid)
  cur=0
  for start,end in intervals:assert start==cur;cur=end
  assert cur==len(texts[sid])
 return {'records':len(idx),'exact_evidence_spans':spans,'coverage_cells':len(cells),'primary_core_partitions':len(core),'open_tails':sorted(tails),'zero_dispositions':[c for c in o['coverage'] if not c['record_ids']]}

vb=validate(b);vv=validate(v);assert vb['records']==372 and vv['records']==371
removed=err['removed_record'];assert removed=='bb_ind_alternative_report';assert v['records']==[r for r in b['records'] if r['id']!=removed]
expected=json.loads(json.dumps(b));expected['records']=[r for r in expected['records'] if r['id']!=removed]
for c in expected['coverage']:
 if removed in c['record_ids']:c['record_ids'].remove(removed)
assert expected==v
segments={sid:dict(id=sid,text=t,ref=refs[sid]) for sid,t in texts.items()}
spec=importlib.util.spec_from_file_location('isolated395',j['native_validator']['path']);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.HERE=Path(j['common_documents'][1]['path']).parent
native=[]
for prop in [b,v]:
 state=m.validate_apply(m.empty(),prop,segments,{k:prop[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']});native.append(hashlib.sha256(m.encoded(state)).hexdigest())
 idx={r['id']:r for r in prop['records']}
 for r in idx.values():
  c=r['content'];req=[]
  if r['layer']=='attributions':req=[c['scope']];assert c['scope'] in idx
  if r['layer']=='positions':req=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
  if r['layer']=='edges':req=[c['source_id'],c['target_id']]
  assert set(req)<=set(r['links'])
 for c in prop['coverage']:
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in idx.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
assert set(exp['fully_reviewed_core'])==set(j['core_refs']);assert len(exp['fully_reviewed_context'])==4 and not set(exp['fully_reviewed_context'])&set(j['core_refs'])
for ref in exp['fully_reviewed_context']:assert ref in byref
for x in claims:
 r=next(r for r in v['records'] if r['id']==x['claim_id']);assert x['source_evidence']==r['evidence'] and x['proposition']==r['content']['proposition']
assert len(claims)==67 and sum(x['ref'] in j['core_refs'] for x in claims)==61
for x in om:
 c=next(c for c in b['coverage'] if refs[c['segment_id']]==x['ref'] and c['layer']==x['layer']);assert x['record_ids']==c['record_ids'] and x['zero_record']==(not c['record_ids']) and x['source_based_reread']
assert len(om)==160
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};sourcepins={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake','delegated324_intake','delegated326_intake','delegated335_intake','delegated356_intake','delegated359_intake','delegated384_intake','delegated388_intake','delegated389_intake']:
 z=rd(R/name/'audit.json')
 for row in z.get('readings',[z]):
  for ref in row['new_source_refs']:ledger.add((sourcepins[next(t for t in sourcepins if ref.startswith(t+' '))],ref))
allplan={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger)==2886 and len(ledger&allplan)==2412 and len(ledger-allplan)==474
plan=next(t for t in old['tractates'] if t['tractate']=='Bava Batra');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);root=rd(R/'SOURCE_CREDIT_INTAKES_390.json');assert root['source_after']==len(ledger)
ov=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in ov];prob=[r for r in new if r in plan['probability_refs']];end=[r for r in new if r in plan['endpoint_refs']];outside=sorted(set(new)-set(prob)-set(end))
out=dict(kind='delegated395_technical_source_only_intake',status='PASS_TECHNICAL_ONLY',initial_checks=vb,effective_checks=vv,own_native_state_hashes=native,native_scope='Own exact pinned native validate_apply on empty isolated state for each frozen view; not a production-chain revision or accepted-state replay.',source_sha256=j['source']['sha256'],core_refs=j['core_refs'],actual_read_count=24,context_refs=exp['fully_reviewed_context'],incidental_display=exp['incidental_display'],core_claims=61,context_claims=6,original_errata=err,original_qa=qa,original_exposure=exp,delta='Exactly one overstrong correction edge removed from records and coverage; all other bytes as parsed objects unchanged. Original372record reading remains frozen.',provenance='Parent-reported fresh capacity and neutral dispatch attributed parent; reader selfreport is not full telemetry. Authorization notice hash only; authority contents not inspected.',baseline_source_union=2886,baseline_source_plan=2412,baseline_source_outside_plan=474,prior_source_overlap_refs=ov,new_source_refs=new,new_probability_refs=prob,new_endpoint_refs=end,new_outside_plan_refs=outside,recommended_unique_source_credit=len(new),recommended_source_union=2886+len(new),recommended_source_plan=2412+len(set(prob)|set(end)),recommended_source_outside_plan=474+len(outside),credit_awarded_here=0,comparison_credit=0,context_credit=0,admission=False,eligibility_change=False,limits=['Mechanical evidence/schema/native graph/FK/partitions/tails/160cells/reverse coverage only, no fresh semantic review or scholarly certification.','Initial overstrong13b10correction edge and its source-only correction remain preserved; native PASS does not erase semantic failure.','No producer/comparison content or production job accessed. No ownership/accepted-chain assertion.','Context and incidental displays confer zero credit; source recommendation needs root acceptance.'])
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(dict(files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}),f,indent=2);f.write('\n')
print(json.dumps(dict(manifest=sha(O/'MANIFEST.json'),audit=sha(O/'audit.json'),new=len(new),prob=len(prob),endpoint=len(end),outside=len(outside),spans=vv['exact_evidence_spans'],tails=len(vv['open_tails']),zeros=len(vv['zero_dispositions']))))
