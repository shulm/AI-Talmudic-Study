import json,hashlib,re
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_next20_20261202');pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
for n,h in [('SOURCE_ONLY_TYPED_ADDENDUM.json','4d6ad2e579617f187894f429757aa39e64e9f3cb37cb0123c59f7d7ef73b7383'),('SOURCE_ONLY_TYPED_DEPENDENCIES.json','9ede01c7fc74d01ae3ad35d04b7a05a99906181e24d401e3a9376dfa6c14650f'),('SOURCE_ONLY_TYPED_PROVENANCE.json','556e98df2764eef17cf470328834dba56bb69f836b93615d70cba48866617bbe'),('SOURCE_ONLY_TYPED_FREEZE_MANIFEST.json','e1a3dc9c9e3ee1f44eedf354884fe34bdcc25e97dd43ab05422fb1ced9cd6f03')]:pin(D/n,h)
m=rd(D/'SOURCE_ONLY_TYPED_FREEZE_MANIFEST.json')
for x in m['inputs']+m['outputs']:pin(x['path'],x['sha256'])
for n in ['SOURCE_ONLY_FREEZE_MANIFEST.json','SOURCE_ONLY_FREEZE_MANIFEST_CORRECTED.json']:
 for x in rd(D/n)['files']:pin(x['path'],x['sha256'])
b=rd(D/'SOURCE_ONLY_TYPED_ADDENDUM.json');dep=rd(D/'SOURCE_ONLY_TYPED_DEPENDENCIES.json');prov=rd(D/'SOURCE_ONLY_TYPED_PROVENANCE.json');original=rd(D/'SOURCE_ONLY_INVENTORY.json');corrected=rd(D/'SOURCE_ONLY_INVENTORY_CORRECTED.json');assert original['records']==corrected['records']
schema=rd(next(x['path'] for x in m['inputs'] if x['path'].endswith('schema.json')));Draft202012Validator(schema).validate(b);src=rd(next(x['path'] for x in m['inputs'] if 'Sefaria-Export' in x['path']));raw=src['text'];core={x['ref'] for x in original['records']};declared=set(corrected['context_read_refs']);coords={}
for ref in declared:
 ma=re.fullmatch(r'Megillah (\d+)([ab]):(\d+)',ref);assert ma;pi=2*(int(ma[1])-1)+(ma[2]=='b');si=int(ma[3])-1;t=raw[pi][si];coords[ref]={'ref':ref,'source_index':[pi,si],'canonical_segment_id':'seg_'+hh('|'.join(['Megillah',src['versionTitle'],str(pi),str(si)]).encode())[:20],'text_sha256':hh(t.encode()),'text':t}
records={r['id']:r for r in b['records']};assert len(records)==len(b['records'])==220;sup={r['supersedes'] for r in records.values() if r.get('supersedes')};active={k:r for k,r in records.items() if k not in sup};quotes=0;fk=set();graph_errors=[];partitions={r:[] for r in core}
for k,r in active.items():
 for target in r['links']:assert target in active;fk.add((k,target))
 for e in r['evidence']:
  assert e['segment_id'] in declared;t=coords[e['segment_id']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote'];quotes+=1
  if e['segment_id'] in core and r['layer']=='structure' and r['content']['primary']:partitions[e['segment_id']].append([e['start_char'],e['end_char'],k])
 c=r['content']
 if r['layer']=='positions':
  assert active[c['claim_id']]['layer']=='claims';fk.add((k,c['claim_id']))
  if c.get('question_id') is not None:assert active[c['question_id']]['layer']=='questions';fk.add((k,c['question_id']))
 if r['layer']=='edges':
  allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  for key in ['source_id','target_id']:
   if active[c[key]]['layer'] not in allowed:graph_errors.append({'record_id':k,'relation':c['relation'],'endpoint':key,'target_id':c[key],'actual_layer':active[c[key]]['layer'],'allowed_layers':sorted(allowed)})
   fk.add((k,c[key]))
for ref,spans in partitions.items():
 end=0
 for start,stop,k in sorted(spans):assert start==end;end=stop
 assert end==len(coords[ref]['text'])
expected_tails={k for k,r in active.items() if r['layer']=='structure' and r['content']['boundary']!='closed'};tail_error={'actual':b['open_tails'],'expected':sorted(expected_tails),'missing':sorted(expected_tails-set(b['open_tails'])),'unexpected':sorted(set(b['open_tails'])-expected_tails)}
layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(b['coverage'])==160 and {(c['segment_id'],c['layer']) for c in b['coverage']}=={(r,l) for r in core for l in layers};zero=[]
for c in b['coverage']:
 assert c['rationale'] and c['extraction_state']=='completed' and bool(c['record_ids'])==(c['extraction_result']=='records_found')
 for k in c['record_ids']:assert k in active and (c['layer']=='reconciliation' or active[k]['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in active[k]['evidence'])
 if not c['record_ids']:zero.append(c)
assert {n['id'] for n in dep['nodes']}==set(records)
for n in dep['nodes']:assert n['layer']==records[n['id']]['layer']
assert {(x['from'],x['to']) for x in dep['foreign_keys']}==fk
out={'kind':'delegated330_source_only_typed_addendum_intake','status':'REWORK_TARGETED_TYPED_CONTINUATION_ENDPOINTS','typed_graph_errors':graph_errors,'open_tail_error':tail_error,'records':220,'quote_offsets_verified':quotes,'core_refs':sorted(core),'core_cells':160,'zero_dispositions':zero,'primary_partitions':partitions,'open_tails':b['open_tails'],'dependency_nodes':len(dep['nodes']),'dependency_pairs':len(fk),'coordinate_map':[{k:v for k,v in x.items() if k!='text'} for x in coords.values()],'original_semantic_records_unchanged':True,'properties_now_supported':['Production-schema shape for isolated reader artifact','Exact original offsets and human-ref to canonical-coordinate mapping','Complete160core layer cells and explicit zero rationales','All referenced IDs resolve and dependency inventory is exact; typed continuation endpoint constraints FAIL for one edge','20exact primary partitions; open-tail equality FAILS: prose instead of five active structure IDs'],'not_retroactive':'Original narrative freezes remain limited as318documented; typed completeness is established only for this separate addendum. No semantic equivalence or full scholarly omission certification.','provenance_preserved':prov,'source_credit':0,'comparison_credit':0,'context_credit':0,'admission':False,'eligibility_change':False,'limits':['Reader source-only continuation/nonexposure is self-declared, not independently attested platform telemetry.','Parent dispatch observations remain attributed parent reports.','Owner/epoch are local reader namespace and confer no production authority.','No producer/comparator inspection or production replay; no semantic reread.','All original/corrected narrative and typed files preserved unchanged.']}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({'quotes':quotes,'zero':len(zero),'tails':len(b['open_tails']),'fk':len(fk)}))
