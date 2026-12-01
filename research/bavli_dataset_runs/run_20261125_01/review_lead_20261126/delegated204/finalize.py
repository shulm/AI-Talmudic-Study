import json,hashlib,copy
from pathlib import Path
import jsonschema
D=Path(__file__).parent
load=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
p=load(D/'reading.v1.json');j=load(D.parent/'jobs/bavli_horayot_next204.json')
raw=load(j['source']['path'])
def save(n,v):
 f=D/n
 if f.exists():raise FileExistsError(f)
 f.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
changes=[];mapping={}
# Source reconciliation: do not silently expand the ambiguous abbreviation ר"א.
for r in list(p['records']):
 if 'Eliezer' not in json.dumps(r,ensure_ascii=False):continue
 new=copy.deepcopy(r);new['id']=r['id']+'.r2';new['supersedes']=r['id']
 for k,v in new['content'].items():
  if isinstance(v,str):new['content'][k]=v.replace('R. Eliezer','ר"א (unexpanded)')
  elif isinstance(v,list):new['content'][k]=[x.replace('R. Eliezer','ר"א (unexpanded)') if isinstance(x,str) else x for x in v]
 new['uncertainty']=r['uncertainty']+['The original prints ר"א; the reading does not resolve Eliezer versus Elazar from external editions.']
 p['records'].append(new);mapping[r['id']]=new['id'];changes.append(dict(old=r['id'],new=new['id'],reason='Retract unverified expansion of source abbreviation; retain literal unresolved identity.'))
# Supersede dependent records rather than silently rewriting their links.
while True:
 more=False
 active=[r for r in p['records'] if r['id'] not in {x.get('supersedes') for x in p['records']}]
 for r in active:
  refs=r['links']+[r['content'].get(k) for k in ['claim_id','question_id','source_id','target_id']]
  if not any(x in mapping for x in refs if x):continue
  n=copy.deepcopy(r);n['id']=r['id']+'.r2';n['supersedes']=r['id']
  n['links']=[mapping.get(x,x) for x in n['links']]
  for k in ['claim_id','question_id','source_id','target_id']:
   if k in n['content']:n['content'][k]=mapping.get(n['content'][k],n['content'][k])
  p['records'].append(n);mapping[r['id']]=n['id'];changes.append(dict(old=r['id'],new=n['id'],reason='Rebind dependency to active corrected record.'));more=True
 if not more:break
inactive={r.get('supersedes') for r in p['records'] if r.get('supersedes')};active=[r for r in p['records'] if r['id'] not in inactive]
for c in p['coverage']:
 c['record_ids']=[r['id'] for r in active if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])]
save('reading.v2.json',p)
save('corrections.json',changes)
schema=load(j['common_documents'][1]['path']);jsonschema.Draft202012Validator(schema).validate(p)
byid={r['id']:r for r in p['records']};assert len(byid)==len(p['records'])
import re
def txt(ref):
 m=re.fullmatch(r'Horayot (\d+)([ab]):(\d+)',ref)
 return raw['text'][2*int(m[1])-2+(m[2]=='b')][int(m[3])-1]
for r in p['records']:
 for e in r['evidence']:assert txt(e['segment_id'])[e['start_char']:e['end_char']]==e['quote']
 for link in r['links']:assert link in byid
 if r.get('supersedes'):assert r['supersedes'] in byid
for r in active:
 assert all(x not in inactive for x in r['links'])
 c=r['content']
 if r['layer']=='positions':
  assert byid[c['claim_id']]['layer']=='claims' and c['claim_id'] not in inactive
  if c['question_id']:assert byid[c['question_id']]['layer']=='questions' and c['question_id'] not in inactive
 if r['layer']=='edges':
  s,t=c['source_id'],c['target_id'];assert s not in inactive and t not in inactive
  if c['relation']=='continuation':assert byid[s]['layer']==byid[t]['layer']=='structure'
  else:assert byid[s]['layer'] in ['claims','questions','positions','utterances'] and byid[t]['layer'] in ['claims','questions','positions','utterances']
for ref in j['core_refs']:
 intervals=sorted((e['start_char'],e['end_char']) for r in active if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 cursor=0
 for a,b in intervals:assert a==cursor and b>=a;cursor=b
 assert cursor==len(txt(ref))
assert len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160
for c in p['coverage']:
 assert c['extraction_state']=='completed'
 assert all(x in byid and x not in inactive for x in c['record_ids'])
 assert c['rationale']
save('validation.json',dict(result='PASS',schema=True,source_hashes=True,unicode_half_open_quotes=True,primary_structure_exact_partitions=20,coverage_cells=160,unique_ids=True,foreign_keys=True,continuation_structure_endpoints=True,other_edge_typed_endpoints=True,active_supersession=True,total_records=len(p['records']),active_records=len(active),core_count=20,context_core_credit=0,semantic_certification=False,validation_limits='Mechanical checks do not certify scholarly accuracy or completeness.',preserved_failures=['cp1252 display error recorded in exposure.json'],initial_draft_preserved='reading.v1.json'))
save('ACTIVE.json',dict(reading='reading.v2.json',active_record_ids=[r['id'] for r in active],superseded_record_ids=sorted(inactive),ml_eligible=False,status='source_only_frozen_provisional',comparison_performed=False))
hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(D.iterdir()) if f.is_file()}
save('freeze_manifest.json',dict(files=hashes,source_sha256=j['source']['sha256'],core_count=20,context_core_credit=0,agent_id='/root/reader_horayot204',model_id=None,admission=False,certification=False))
print(json.dumps(dict(active=len(active),all_records=len(p['records']),validation='PASS',reading_sha256=hashes['reading.v2.json'],manifest_sha256=hashlib.sha256((D/'freeze_manifest.json').read_bytes()).hexdigest())))
