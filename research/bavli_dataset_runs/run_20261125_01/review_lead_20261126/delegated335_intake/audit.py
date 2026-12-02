import json, hashlib, collections
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent; R=O.parent; D=R/'delegated327_source'; pins={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p); pins[str(p)]=sha(p); return json.loads(p.read_text('utf-8-sig'))
def pin(p,h): assert sha(p)==h,str(p); pins[str(p)]=h
m=rd(D/'freeze_manifest.json');pin(D/'freeze_manifest.json','c267cdf3cf2649d95aa9869c8cd032b664edd674af9268b25b18347d939af086')
for f in m['files']:pin(D/f['path'],f['sha256'])
j=rd(R/'jobs/bavli_sotah_next327.json');exp=rd(D/'exposure_declaration.json');inv=rd(D/'read_inventory.json')
for f in j['common_documents']+[j['source']]:pin(f['path'],f['sha256'])
b=rd(D/'initial_reading.json');pin(D/'initial_reading.json','2a305e1261d6cca8f2c5a04fdaaae09d049be8e07236cf399b964cf45ac53376')
src=rd(j['source']['path']);schema=rd(j['common_documents'][1]['path'])
texts={}; refs={}; byref={}
for i,page in enumerate(src['text']):
 for n,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Sotah',src['versionTitle'],str(i),str(n)]).encode()).hexdigest()[:20]
  ref=f'Sotah {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'; texts[sid]=t;refs[sid]=ref;byref[ref]=(sid,t)
for x in j['source_coordinates']:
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
vb=validate(b);assert vb['records']==259
actual=inv['actual_read'];readrefs={x['ref'] for x in actual};assert len(readrefs)==len(actual)
for x in actual:
 sid,t=byref[x['ref']];i,n=x['source_index'];assert sid==x['segment_id'] and src['text'][i][n]==t;assert hashlib.sha256(t.encode()).hexdigest()==x['text_sha256']
 assert x['core_credit']==(1 if x['ref'] in j['core_refs'] else 0)
assert set(j['minimum_context_refs'])<=readrefs and set(exp['scope'])==set(j['core_refs'])
context=readrefs-set(j['core_refs']);assert len(context)==inv['context_only_count']
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};assert len(ledger)==2616
sourcepins={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake','delegated324_intake','delegated326_intake']:
 z=rd(R/name/'audit.json');rows=z['readings'] if 'readings' in z else [z]
 for row in rows:
  for ref in row['new_source_refs']:
   tractate=next(t for t in sourcepins if ref.startswith(t+' '));ledger.add((sourcepins[tractate],ref))
root=rd(R/'SOURCE_AND_COMPARISON_CREDIT_329.json');assert len(ledger)==root['source_after']==2775
plan=next(t for t in old['tractates'] if t['tractate']=='Sotah');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256'])
allplan={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger&allplan)==2362 and len(ledger-allplan)==413
ov=[x for x in j['core_refs'] if (j['source']['sha256'],x) in ledger];new=[x for x in j['core_refs'] if x not in ov];prob=[x for x in new if x in plan['probability_refs']];end=[x for x in new if x in plan['endpoint_refs']];pl=set(prob)|set(end);outset=set(new)-pl
out={'kind':'delegated335_technical_source_only_intake','status':'PASS_TECHNICAL_WITH_READ_COUNT_ERRATUM','checks':vb,'source_sha256':j['source']['sha256'],'reading_sha256':sha(D/'initial_reading.json'),'core_refs':j['core_refs'],'read_inventory_refs':sorted(readrefs),'minimum_context_refs':j['minimum_context_refs'],'actual_read_count':len(readrefs),'context_only_refs':sorted(context),'read_count_erratum':'Delegated task communication reported47read/27context; immutable inventory and validation actually contain46read/26context, equal to46neutral minimum refs. No extra coordinate inferred from communication. Original artifacts unchanged.','source_uncertainties':inv['source_uncertainties'],'baseline_source_union':2775,'baseline_source_plan':2362,'baseline_source_outside_plan':413,'prior_source_overlap_refs':ov,'new_source_refs':new,'new_probability_refs':prob,'new_endpoint_refs':end,'new_outside_plan_refs':sorted(outset),'recommended_unique_source_credit':len(new),'recommended_source_union':2775+len(new),'recommended_source_plan':2362+len(pl),'recommended_source_outside_plan':413+len(outset),'credit_awarded_here':0,'comparison_credit':0,'context_credit':0,'provenance':'Root-observed fresh fork_turns=none neutral dispatch is attributed root evidence. Reader self-declaration is not full platform telemetry.','limits':['Technical validation only; no scholarly certification or semantic omissions audit.','No producer data or source/producer comparison accessed; accepted intake324 new_source_refs only used for coordinate accounting, no comparison overlap used.','Exact original Unicode offsets and schema/graph/160cells/partitions/tails checked; runner not executed.','Core credit recommendation only, requires root acceptance; context earns zero credit.','Initial reading and all frozen errors/uncertainties remain unchanged.'],'admission':False,'eligibility_change':False,'human_certification':False}
for path,h in pins.items():assert sha(path)==h
for name,obj in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
manifest={'kind':'immutable_delegated335_technical_source_intake','files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'audit':sha(O/'audit.json'),'read':len(readrefs),'context':len(context),'new':len(new),'overlap':ov,'prob':len(prob),'endpoint':len(end),'outside':len(outset),'union':2775+len(new),'spans':vb['exact_evidence_spans'],'tails':len(vb['open_tails'])}))
