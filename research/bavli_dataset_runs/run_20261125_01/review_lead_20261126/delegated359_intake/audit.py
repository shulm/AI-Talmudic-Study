import json,hashlib,subprocess
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated349_source';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
for n,h in [('IMMUTABLE_MANIFEST_INITIAL.json','1f6fde90f8f4eb90d16d21c3b92882b0404a9b17100e60e4daeabd21a12d0f9f'),('IMMUTABLE_MANIFEST_V2.json','39093bb305aa1619600d2601b3b34691f99aa5d5f72ab99a96830ac09ad2b85c')]:
 pin(D/n,h)
 for x in rd(D/n)['files']:pin(D/x['file'],x['sha256'])
authpath='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/HORAYOT_CYCLE6_DETACHED_AUTHORIZATION_20261202.json';authbytes=subprocess.check_output(['git','show','fc7d1b5f:'+authpath]);assert H(authbytes)=='1a857b7572cc2f313b41fd9c2e81934053eb923787167c6aa3e367aa2b254ef9'
job=rd(R/'jobs/bavli_horayot_next349.json');pin(job['source']['path'],job['source']['sha256']);src=rd(job['source']['path']);schema=rd(R/'source_only_common/schema.json');rd(R/'source_only_common/GRAPH_RULES_20261202.json');rd(R/'source_only_common/PROTOCOL.md') if False else None
inv=rd(D/'READ_INVENTORY.json');exposure=rd(D/'EXPOSURE_INITIAL.json');initial=rd(D/'INITIAL_READING.json');v2=rd(D/'ACTIVE_READING_V2.json');delta=rd(D/'SOURCE_QC_CORRECTIONS_V2.json');core=job['core_refs'];assert core==inv['core_refs'];coords={}
for x in inv['source_segments']:
 pi,si=x['source_index'];t=src['text'][pi][si];assert x['text_sha256']==H(t.encode());assert x['segment_id']=='seg_'+H(f"Horayot|{src['versionTitle']}|{pi}|{si}".encode())[:20];coords[x['segment_id']]={'ref':x['ref'],'text':t}
assert len(coords)==43 and len(inv['context_only_refs'])==23
results=[]
for reading in [initial,v2]:
 Draft202012Validator(schema).validate(reading);records={x['id']:x for x in reading['records']};assert len(records)==len(reading['records']);tails=[];quotes=0;parts={r:[] for r in core};edges=0
 for k,r in records.items():
  for t in r['links']:assert t in records
  for e in r['evidence']:
   t=coords[e['segment_id']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote'];quotes+=1;ref=coords[e['segment_id']]['ref']
   if r['layer']=='structure' and r['content']['primary'] and ref in parts:parts[ref].append((e['start_char'],e['end_char']))
  c=r['content']
  if r['layer']=='structure' and c['boundary']!='closed':tails.append(k)
  if r['layer']=='positions':
   assert records[c['claim_id']]['layer']=='claims'
   if c.get('question_id'):assert records[c['question_id']]['layer']=='questions'
  if r['layer']=='edges':
   edges+=1;allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
   for key in ['source_id','target_id']:assert records[c[key]]['layer'] in allowed
 assert sorted(reading['open_tails'])==sorted(tails) and len(set(tails))==len(tails)
 for ref,spans in parts.items():
  end=0
  for start,stop in sorted(spans):assert start==end;end=stop
  assert end==len(next(x['text'] for x in coords.values() if x['ref']==ref))
 layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(reading['coverage'])==160 and {(coords[c['segment_id']]['ref'],c['layer']) for c in reading['coverage']}=={(r,l) for r in core for l in layers};zero=[]
 for c in reading['coverage']:
  assert c['rationale'] and c['extraction_state']=='completed' and bool(c['record_ids'])==(c['extraction_result']=='records_found')
  for k in c['record_ids']:assert k in records and (c['layer']=='reconciliation' or records[k]['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in records[k]['evidence'])
  if not c['record_ids']:zero.append(c)
 results.append({'records':len(records),'quote_occurrences':quotes,'edges':edges,'open_tails':tails,'zeroes':zero})
assert len(initial['records'])==262 and len(v2['records'])==270
old={r['id']:r for r in initial['records']};new={r['id']:r for r in v2['records']};replacements={r['id']:r for r in delta['new_or_replacement_records']};removed=set(old)-set(new);sup={r['supersedes'] for r in replacements.values() if r.get('supersedes')};assert removed<=sup
for k in set(old)&set(new):assert old[k]==new[k]
assert set(new)-set(old)==set(replacements)
for k,r in replacements.items():assert new[k]==r
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['source_refs']};assert len(union)==2616
for n in [278,284,291,304,317,318,324,326,335]:
 # Read only historical coordinate fields from accepted intake ledgers.
 z=rd(R/f'delegated{n}_intake/audit.json');rows=z['readings'] if 'readings' in z else [z]
 for row in rows:
  for ref in row['new_source_refs']:union.add((sh[ref.split(' ')[0]],ref))
plans={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(union)==2786 and len(union&plans)==2362 and len(union-plans)==424
ov=[r for r in core if (job['source']['sha256'],r) in union];fresh=[r for r in core if r not in ov];plan=next(t for t in ledger['tractates'] if t['tractate']=='Horayot');prob=sorted(set(fresh)&set(plan['probability_refs']));ends=sorted(set(fresh)&set(plan['endpoint_refs']));outside=sorted(set(fresh)-set(prob)-set(ends));chronology={n:rd(R/n) for n in ['SOURCE_DISPATCH_AUTHORITY_ERRATUM_352.json','CAPACITY_AND_PROSPECTIVE_RESUME_355.json']};chronology.update({n:rd(D/n) for n in ['PAUSE_CHECKPOINT_INITIAL.json','RESUME_CHECKPOINT.json']})
a={'status':'PASS_BOUNDED_SOURCE_TECHNICAL_WITH_PREMATURE_READ_CHRONOLOGY','source_sha256':job['source']['sha256'],'core_refs':core,'new_source_refs':fresh,'prior_source_overlap_refs':ov,'recommended_unique_source_credit':len(fresh),'baseline_source_union':2786,'recommended_source_union':2786+len(fresh),'new_probability_refs':prob,'new_endpoint_refs':ends,'new_outside_plan_refs':outside,'recommended_source_plan':2362+len(set(prob)|set(ends)),'recommended_source_outside_plan':424+len(outside),'initial_and_v2_checks':results,'corrections_preserved':delta,'removed_initial_ids':sorted(removed),'read_refs':sorted(x['ref'] for x in coords.values()),'chronology':chronology,'exposure_declaration':exposure,'authority_commit':'fc7d1b5f','authority_sha256':H(authbytes),'limits':['43 premature reads followed pause with zero annotations; prospective authorization/resume does not backdate those reads.','Fresh fork_none is root-observed evidence attributed to root; self-declarations are not full platform telemetry.','Technical quote/schema/graph/coverage checks, not semantic certification or native runner replay.','No producer material inspected; historical intake ledgers used only for source coordinate fields.','Local owner/model placeholders are not production authority. No authority contents transmitted to reader.'],'comparison_credit':0,'context_credit':0,'credit_awarded_here':0,'admission':False,'eligibility_change':False}
(O/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(len(fresh),ov,results[1]['quote_occurrences'])
