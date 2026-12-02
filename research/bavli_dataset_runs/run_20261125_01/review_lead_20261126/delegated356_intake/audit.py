import json, hashlib, collections
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent; R=O.parent; D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_cycle2_20261202'); pins={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p); pins[str(p)]=sha(p); return json.loads(p.read_text('utf-8-sig'))
def pin(p,h): assert sha(p)==h,str(p); pins[str(p)]=h
m=rd(D/'manifest.json');pin(D/'manifest.json','9630e5e9170814746d32a5257b0902cdb808244d2c1a1687702acf366386422a')
for n,h in m['files'].items():pin(D/n,h)
exp=rd(D/'exposure.json');jp=Path(exp['read_inputs'][0]);pin(jp,m['neutral_job_sha256']);j=rd(jp)
for f in j['common_format_inputs']+[j['source']]:pin(f['path'],f['sha256'])
b=rd(D/'typed_records.json');inv=rd(D/'source_inventory.json');dep=rd(D/'dependencies.json');obs=rd(D/'observations.json');claimed=rd(D/'validation.json');schema=rd(j['common_format_inputs'][0]['path']);raw=rd(j['source']['path']);texts={};refs={};byref={}
for x in inv:
 i,n=x['source_index'];t=raw['text'][i][n];ref=f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'
 assert x['text']==t and x['ref']==ref and hashlib.sha256(t.encode()).hexdigest()==x['text_sha256'];texts[x['id']]=t;refs[x['id']]=ref;byref[ref]=(x['id'],t)
assert len(texts)==len(inv)==79
for x in j['core_coordinates']:
 i,n=x['source_index'];assert raw['text'][i][n]==byref[x['ref']][1] and hashlib.sha256(raw['text'][i][n].encode()).hexdigest()==x['text_sha256']
core={byref[x][0] for x in j['core_refs']};layers={'structure','utterances','claims','questions','attributions','positions','edges','reconciliation'}
def validate(o):
 Draft202012Validator(schema).validate(o); idx={x['id']:x for x in o['records']};assert len(idx)==len(o['records']); spans=0
 assert o['source_sha256']==j['source']['sha256'] and o['schema_sha256']==j['common_format_inputs'][0]['sha256'] and o['protocol_sha256']==j['common_format_inputs'][1]['sha256']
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
vb=validate(b);assert vb['records']==402
idx={x['id']:x for x in b['records']};assert len(dep['dependencies'])==402 and {x['record_id'] for x in dep['dependencies']}==set(idx)
for x in dep['dependencies']:
 rec=idx[x['record_id']];assert x['links']==rec['links'];expect={k:rec['content'][k] for k in ['claim_id','question_id','source_id','target_id'] if k in rec['content']};assert x['typed_foreign_keys']==expect
readrefs=set(exp['source_refs_read']);assert len(readrefs)==79 and readrefs==set(byref) and set(j['minimum_context_refs'])<=readrefs
context=readrefs-set(j['core_refs']);assert set(dep['context_only_refs'])==context
bearing={refs[e['segment_id']] for rec in b['records'] for e in rec['evidence']}-set(j['core_refs']);assert bearing==set(dep['record_bearing_context_refs'])
assert set(obs['source_based_omission_notes'])=={str(i) for i in range(5,25)}
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};assert len(ledger)==2616
sourcepins={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake','delegated324_intake','delegated326_intake','delegated335_intake']:
 z=rd(R/name/'audit.json');rows=z['readings'] if 'readings' in z else [z]
 for row in rows:
  for ref in row['new_source_refs']:
   tractate=next(t for t in sourcepins if ref.startswith(t+' '));ledger.add((sourcepins[tractate],ref))
root=rd(R/'CAPACITY_AND_PROSPECTIVE_RESUME_355.json');assert len(ledger)==root['source_total']==2786
plan=next(t for t in old['tractates'] if t['tractate']=='Megillah');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256'])
allplan={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger&allplan)==2362 and len(ledger-allplan)==424
ov=[x for x in j['core_refs'] if (j['source']['sha256'],x) in ledger];new=[x for x in j['core_refs'] if x not in ov];prob=[x for x in new if x in plan['probability_refs']];end=[x for x in new if x in plan['endpoint_refs']];pl=set(prob)|set(end);outside=set(new)-pl
out={'kind':'delegated356_source_only_technical_intake','status':'PASS_TECHNICAL_AUTHORIZATION_REPORTED_NOT_EXACTLY_VERIFIED','checks':vb,'source_sha256':j['source']['sha256'],'neutral_job_sha256':sha(jp),'reading_sha256':sha(D/'typed_records.json'),'core_refs':j['core_refs'],'source_aliases_verified':79,'read_ref_count':79,'context_count':len(context),'context_only_refs':sorted(context),'record_bearing_context_refs':sorted(bearing),'dependencies_verified':402,'observations_preserved':obs,'native_claim_attributed_not_rerun':claimed,'baseline_source_union':2786,'baseline_source_plan':2362,'baseline_source_outside_plan':424,'prior_source_overlap_refs':ov,'new_source_refs':new,'new_probability_refs':prob,'new_endpoint_refs':end,'new_outside_plan_refs':sorted(outside),'recommended_unique_source_credit':len(new),'recommended_source_union':2786+len(new),'recommended_source_plan':2362+len(pl),'recommended_source_outside_plan':424+len(outside),'recommendation_condition':'Root to bind exact authorization before accepting credits; technical/source dedup recommendation only.','authorization_evidence':'Root355 reports coordinator commit ecd768e2; unavailable in current root/L06 git objects. Neutral job ff80f3aa exactly verified. Sibling readiness explicitly predates dispatch and is not reading authorization.','provenance':'L06parent-observed fork_none and neutral dispatch attributed parent. Reader no-exposure declaration is self-report, not full platform telemetry.','limits':['No producer or comparator data accessed.','No new semantic accuracy review or native runner execution; independent structural checks performed.','Prior comparator9context overlap is not source core credit and was not used for dedup.','Isolated reader2 segment IDs bound directly to raw indices/text hashes; no canonical ID claim.','First-reading corrections and uncertainties retained in observations; no original edits.'],'credit_awarded_here':0,'comparison_credit':0,'context_credit':0,'admission':False,'eligibility_change':False,'human_certification':False}
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
manifest={'kind':'immutable_delegated356_source_intake','files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'audit':sha(O/'audit.json'),'new':len(new),'overlap':ov,'prob':len(prob),'endpoint':len(end),'outside':len(outside),'union':2786+len(new),'spans':vb['exact_evidence_spans']}))
