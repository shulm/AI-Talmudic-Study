import json,hashlib,re,collections
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;pins={}
hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
ledger=rd(R/'delegated267_progress/progress.json'); lm=rd(R/'delegated267_progress/hash_manifest.json')
for p,h in lm['files'].items():pin(R/'delegated267_progress'/p,h['sha256'])
prior={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['source_refs']};assert len(prior)==2616
previous=rd(R/'delegated278_intake/audit.json'); acceptance=rd(R/'SOURCE_CREDIT_AND_RECHECK_INTAKE_280.json')
for row in previous['readings']:
 sha=next(t['source_pin']['sha256'] for t in ledger['tractates'] if t['tractate']=='Arakhin');prior.update((sha,ref) for ref in row['new_source_refs'])
assert len(prior)==2636
results=[]
for num,tract,mname,rname,ename,mhash,jhash in [(279,'horayot','immutable_manifest.json','initial_reading.json','exposure_declaration.json','7fed9b85172fd7cb5fb219d2682be3dc716ebfc2661eb72686f206f0f8273bda','d5377ddb524907f73c3a0a603f77b6896d2d5e1434d1ccd9cc027c05c7da9522')]:
 D=R/f'delegated{num}_source';pin(D/mname,mhash);m=rd(D/mname);files=m['files'].items() if isinstance(m['files'],dict) else [(x['path'],x['sha256']) for x in m['files']]
 for p,h in files:pin(D/p,h)
 jp=R/f'jobs/bavli_{tract}_next{num}.json';pin(jp,jhash);j=rd(jp);assert m['job_id']==j['job_id'];assert len(j['common_documents'])==4
 for x in j['common_documents']:pin(x['path'],x['sha256'])
 schema=rd(next(x['path'] for x in j['common_documents'] if x['path'].endswith('schema.json')));graph=rd(next(x['path'] for x in j['common_documents'] if 'GRAPH_RULES' in x['path']))
 b=rd(D/rname);e=rd(D/ename);Draft202012Validator(schema).validate(b);pin(j['source']['path'],j['source']['sha256']);raw=rd(j['source']['path'])['text'];assert b['source_sha256']==j['source']['sha256'];assert b['protocol_sha256']==next(x['sha256'] for x in j['common_documents'] if x['path'].endswith('PROTOCOL.md'));assert b['schema_sha256']==next(x['sha256'] for x in j['common_documents'] if x['path'].endswith('schema.json'))
 def txt(ref):
  ma=re.fullmatch(j['tractate']+r' (\d+)([ab]):(\d+)',ref);assert ma,ref;return raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1]
 for x in j['source_coordinates']:assert hh(raw[x['source_index'][0]][x['source_index'][1]].encode())==x['text_sha256'] and raw[x['source_index'][0]][x['source_index'][1]]==txt(x['ref'])
 sidrefs={}
 src=rd(j['source']['path'])
 for ref in e['source_refs_read']:
  ma=re.fullmatch(r'Horayot (\d+)([ab]):(\d+)',ref);pi=2*(int(ma[1])-1)+(ma[2]=='b');si=int(ma[3])-1;sid='seg_'+hh('|'.join(['Horayot',src['versionTitle'],str(pi),str(si)]).encode())[:20];sidrefs[sid]=ref
 for rec in b['records']:
  for ev in rec['evidence']:ev['segment_id']=sidrefs[ev['segment_id']]
 for cell in b['coverage']:cell['segment_id']=sidrefs[cell['segment_id']]
 core=set(j['core_refs']);assert len(core)==20;declared=set(e['source_refs_read']);assert set(j['minimum_context_refs'])<=declared and core<=declared
 records={x['id']:x for x in b['records']};assert len(records)==len(b['records']);sup={x['supersedes'] for x in records.values() if x.get('supersedes')};active={k:x for k,x in records.items() if k not in sup};qcount=0;noncore=set();annotated=set(e['source_refs_annotated']);assert annotated-core=={'Horayot 8a:21','Horayot 8a:22','Horayot 8b:1'};partitions={r:[] for r in annotated}
 for k,x in active.items():
  assert all(z in active for z in x['links'])
  for z in x['evidence']:
   ref=z['segment_id'];assert ref in declared and 0<=z['start_char']<z['end_char']<=len(txt(ref));assert txt(ref)[z['start_char']:z['end_char']]==z['quote'];qcount+=1
   if ref not in core:noncore.add(ref)
   if ref in annotated and x['layer']=='structure' and x['content']['primary']:partitions[ref].append((z['start_char'],z['end_char'],k))
  c=x['content']
  if x['layer']=='positions':
   assert c['claim_id'] in active and active[c['claim_id']]['layer']=='claims'
   if c.get('question_id') is not None:assert c['question_id'] in active and active[c['question_id']]['layer']=='questions'
  if x['layer']=='edges':
   allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
   for key in ['source_id','target_id']:assert c[key] in active and active[c[key]]['layer'] in allowed
 for ref,spans in partitions.items():
  end=0
  for start,stop,k in sorted(spans):assert start==end;(end:=stop)
  assert end==len(txt(ref))
 tails={k for k,x in active.items() if x['layer']=='structure' and x['content']['boundary']!='closed'};assert len(b['open_tails'])==len(set(b['open_tails'])) and set(b['open_tails'])==tails
 layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(b['coverage'])==184 and {(c['segment_id'],c['layer']) for c in b['coverage']}=={(ref,layer) for ref in annotated for layer in layers}
 zero=[]
 for c in b['coverage']:
  assert c['extraction_state']=='completed' and c['rationale'];assert len(c['record_ids'])==len(set(c['record_ids']))
  for k in c['record_ids']:assert k in active and (c['layer']=='reconciliation' or active[k]['layer']==c['layer']) and any(z['segment_id']==c['segment_id'] for z in active[k]['evidence'])
  assert bool(c['record_ids'])==(c['extraction_result']=='records_found')
  if not c['record_ids']:zero.append([c['segment_id'],c['layer'],c['extraction_result'],c['rationale']])
 priortract=next(t for t in ledger['tractates'] if t['tractate']==j['tractate']);assert priortract['source_pin']['sha256']==j['source']['sha256'];pin(priortract['frozen_plan_pin']['path'],priortract['frozen_plan_pin']['sha256']);plan={ref:([ 'probability_sample'] if ref in priortract['probability_refs'] else [])+(['endpoint'] if ref in priortract['endpoint_refs'] else []) for ref in set(priortract['probability_refs'])|set(priortract['endpoint_refs'])};overlap=sorted(ref for ref in core if (j['source']['sha256'],ref) in prior);new=sorted(core-set(overlap))
 results.append({'reader':num,'status':'PASS_INDEPENDENT_TECHNICAL_CHECKS','core_refs':j['core_refs'],'record_count':len(records),'active_record_count':len(active),'source_quote_offsets_checked':qcount,'core_primary_partitions':partitions,'coverage_count':184,'core_coverage_count':160,'context_coverage_count':24,'annotated_context_refs':sorted(annotated-core),'segment_id_normalization':'Canonical hash IDs mapped to refs from neutral source versionTitle and exact original indices; original reading unchanged','zero_cells':zero,'open_tails':sorted(tails),'declared_source_read_refs':sorted(declared),'context_only_refs':sorted(declared-core),'context_evidence_refs':sorted(noncore),'prior_source_overlap_refs':overlap,'new_source_refs':new,'recommended_unique_source_increment':len(new),'probability_membership_refs':sorted(ref for ref in core if 'probability_sample' in plan.get(ref,[])),'endpoint_membership_refs':sorted(ref for ref in core if 'endpoint' in plan.get(ref,[])),'original_plan_refs':sorted(core&set(plan)),'outside_original_plan_refs':sorted(core-set(plan)),'new_original_plan_refs':sorted(set(new)&set(plan)),'new_outside_original_plan_refs':sorted(set(new)-set(plan)),'owner_epoch_execution_placeholders':{k:b[k] for k in ['owner','epoch','execution']},'qualification':'Owner/epoch/model placeholders provide no production authority; exposure statements are reader self-declarations, not independently verified telemetry.'})
newcoords={(x['reader'],ref) for x in results for ref in x['new_source_refs']};assert len(newcoords)==sum(x['recommended_unique_source_increment'] for x in results)
out={'kind':'delegated284_source_only_technical_intake','status':'PASS','baseline_source_union_verified':2636,'readings':results,'recommended_source_increment':len(newcoords),'recommended_source_union':2636+len(newcoords),'comparison_increment':0,'admission':False,'eligibility_change':False,'limitations':['Independent schema, graph, offset, partition and exact-coordinate checks only; no semantic gold or completeness certification.','No producer inspected for this intake; no mutating reader builder or production runner executed.','Nonblind technical auditor; reader exposure declarations do not establish authoritative telemetry.','Targeted continuations are not a new probability draw; context receives zero core credit.','Prior frozen artifacts and earlier intake errata preserved unchanged.']}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps([(x['reader'],x['record_count'],x['recommended_unique_source_increment'],x['prior_source_overlap_refs'],x['original_plan_refs']) for x in results]))
