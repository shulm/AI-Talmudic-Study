import json, hashlib, collections
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent; R=O.parent; D=R/'delegated319_source'; pins={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p); pins[str(p)]=sha(p); return json.loads(p.read_text('utf-8-sig'))
def pin(p,h): assert sha(p)==h,str(p); pins[str(p)]=h
m=rd(D/'immutable_manifest_v2.json'); pin(D/'immutable_manifest_v2.json','935f23029c29a88d87c7d00d059fa200a96a841721028cd6a8401558e3afea01')
pin(D/'immutable_manifest.json',m['parent_manifest_sha256'])
for man in [m,rd(D/'immutable_manifest.json')]:
 for f in man['files']: pin(f['path'],f['sha256'])
j=rd(R/'jobs/bavli_horayot_next319.json'); exp=rd(D/'exposure.json')
for f in j['common_documents']+[j['source']]+exp['read_inputs']: pin(f['path'],f['sha256'])
pin(R/'jobs/bavli_horayot_next319.json',exp['job_sha256'])
a=rd(D/'initial_reading.json'); b=rd(D/'source_only_reading_v2.json'); cor=rd(D/'corrections_v2.json'); src=rd(j['source']['path']); schema=rd(j['common_documents'][1]['path'])
pin(D/'source_only_reading_v2.json','186fa309548b79b01f1713af1948265daa6476683c376311d412691df9752e19')
texts={}; refs={}; byref={}
for i,page in enumerate(src['text']):
 for n,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Horayot',src['versionTitle'],str(i),str(n)]).encode()).hexdigest()[:20]
  ref=f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'; texts[sid]=t;refs[sid]=ref;byref[ref]=(sid,t)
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
va=validate(a); vb=validate(b); ai={x['id']:x for x in a['records']};bi={x['id']:x for x in b['records']}
removed=set(ai)-set(bi); added=set(bi)-set(ai);assert all(ai[k]==bi[k] for k in set(ai)&set(bi)); revisions={k:bi[k]['supersedes'] for k in added if bi[k].get('supersedes')};assert set(revisions.values())==removed and len(revisions)==6;assert len(added)==10
changes=[]
for new,old in sorted(revisions.items()): changes.append({'old_id':old,'new_id':new,'changed_fields':[k for k in set(ai[old])|set(bi[new]) if ai[old].get(k)!=bi[new].get(k)]})
readrefs=set(exp['minimum_context_refs'])|set(exp['additional_original_refs']);assert len(readrefs)==48 and set(j['minimum_context_refs'])<=readrefs;assert set(exp['core_refs'])==set(j['core_refs']);assert set(exp['context_only_refs'])==readrefs-set(j['core_refs']);assert all(ref in byref for ref in readrefs)
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};assert len(ledger)==2616
sourcepins={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake']:
 z=rd(R/name/'audit.json');rows=z['readings'] if 'readings' in z else [z]
 for row in rows:
  for ref in row['new_source_refs']:
   tractate=next(t for t in sourcepins if ref.startswith(t+' '));ledger.add((sourcepins[tractate],ref))
root=rd(R/'BOUNDED_SOURCE_CREDIT_INTAKE_323.json');rd(R/'SOURCE_CREDIT_PUBLICATION_CAPACITY_322.json');assert len(ledger)==root['source_union']==2735
plan=next(t for t in old['tractates'] if t['tractate']=='Horayot');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256'])
allplan={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger&allplan)==2333 and len(ledger-allplan)==402
overlap=[ref for ref in j['core_refs'] if (j['source']['sha256'],ref) in ledger];new=[ref for ref in j['core_refs'] if ref not in overlap];prob=[ref for ref in new if ref in plan['probability_refs']];end=[ref for ref in new if ref in plan['endpoint_refs']];inplan=set(prob)|set(end);outside=set(new)-inplan
out={'kind':'delegated326_technical_source_only_intake','status':'PASS_TECHNICAL_SOURCE_ONLY_RECOMMENDATION','original_validation':va,'corrected_validation':vb,'core_refs':j['core_refs'],'source_sha256':j['source']['sha256'],'reading_sha256':sha(D/'source_only_reading_v2.json'),'both_frozen_manifests_verified':True,'correction_record':cor,'six_explicit_revisions':changes,'new_question_and_relation_ids':sorted(added-set(revisions)),'unchanged_shared_records':len(set(ai)&set(bi)),'original_errors_preserved':'Initial mechanically valid quotation anchors selected the earlier conditional-offering clause for two definite-offering claims; corrected anchors and dependent positions are versioned. Initial omitted explicit questions and relations are preserved in original bytes. Mechanical validity does not certify intended meaning.','uncertainty_preservation':'All shared records unchanged; original interpretations and uncertainty remain available in immutable initial reading; no semantic clearance claimed.','read_refs':sorted(readrefs),'context_only_refs':exp['context_only_refs'],'declared_read_count':48,'baseline_source_union':2735,'baseline_source_plan':2333,'baseline_source_outside_plan':402,'prior_source_overlap_refs':overlap,'new_source_refs':new,'new_probability_refs':prob,'new_endpoint_refs':end,'new_outside_plan_refs':sorted(outside),'recommended_unique_source_credit':len(new),'recommended_source_union':2735+len(new),'recommended_source_plan':2333+len(inplan),'recommended_source_outside_plan':402+len(outside),'credit_awarded_here':0,'comparison_credit':0,'context_credit':0,'provenance':'Root observed fresh fork_turns=none neutral dispatch; attributed root observation, not independent full platform telemetry. Reader nonexposure declaration is not telemetry.','limits':['Technical intake only; no independent semantic review, producer access, production replay or comparison performed.','Exact source-coordinate overlap used; comparison overlap not used.','All20cores and160cells mechanically verified; context28refs gives0credit, including10a15–19.','Source-only recommendation requires root acceptance; no admission or eligibility authorization.'],'full_admission':False,'eligibility_change':False,'human_certification':False}
for path,h in list(pins.items()):assert sha(path)==h
for name,obj in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
manifest={'kind':'immutable_delegated326_technical_source_intake','files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({'manifest_sha256':sha(O/'MANIFEST.json'),'audit_sha256':sha(O/'audit.json'),'original':va['records'],'v2':vb['records'],'new':len(new),'overlap':overlap,'probability':len(prob),'endpoint':len(end),'outside':len(outside),'recommended_union':2735+len(new)}))
