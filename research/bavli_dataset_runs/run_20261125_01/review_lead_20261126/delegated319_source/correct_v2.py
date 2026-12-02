import json,hashlib
from pathlib import Path
import jsonschema
O=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
j=json.loads((O.parent/'jobs/bavli_horayot_next319.json').read_text())
s=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig'))
p=json.loads((O/'initial_reading.json').read_text(encoding='utf-8'))
def ev(r,quote):
 d,n=r.split(':');i=2*int(d[:-1])-2+(d[-1]=='b');k=int(n)-1;t=s['text'][i][k];a=t.index(quote);return dict(segment_id='seg_'+sha('|'.join(['Horayot',s['versionTitle'],str(i),str(k)]).encode())[:20],start_char=a,end_char=a+len(quote),quote=quote)
mapping={id:id+'.v2' for id in ['h319.c10d','h319.c10d.p','h319.c12d','h319.c12d.p','h319.c11d.p','h319.cB8b.p']}
for x in p['records']:
 old=x['id']
 if old in mapping:x['id']=mapping[old];x['supersedes']=old
 x['links']=[mapping.get(a,a) for a in x['links']]
 for field in ['claim_id','question_id','source_id','target_id']:
  if field in x['content']:x['content'][field]=mapping.get(x['content'][field],x['content'][field])
 if old in ['h319.c10d','h319.c10d.p']:x['evidence']=[ev('9a:10','אשם ודאי היחיד והנשיא והמשיח חייבין וב"ד פטורין')]
 if old in ['h319.c12d','h319.c12d.p']:x['evidence']=[ev('9a:12','וכל שהוא באשם ודאי נשיא ומשיח כיוצא בהן וב"ד פטורין')]
 if old=='h319.c11d.p':x['content']['question_id']='h319.q11.v2';x['links'].append('h319.q11.v2')
 if old=='h319.cB8b.p':x['content']['question_id']='h319.qB8r.v2';x['links']=[a for a in x['links'] if a!='h319.qB8'];x['links'].append('h319.qB8r.v2')
def add(id,layer,e,c,links=[]):p['records'].append(dict(id=id,layer=layer,evidence=[e],content=c,origin='source_paraphrase',uncertainty=[],links=links))
add('h319.q11.v2','questions',ev('9a:11','ומה הן מביאין'),dict(formulation='Which offering do those liable bring?',question_origin='explicit',conditions=['Those liable under preceding clauses and exceptions.'],answer_set_status='partial'))
add('h319.e11q.v2','edges',ev('9a:11','ומה הן מביאין קרבן עולה ויורד'),dict(source_id='h319.c11d',target_id='h319.q11.v2',relation='answer',explicitness='source_explicit'),['h319.c11d','h319.q11.v2'])
add('h319.qB8r.v2','questions',ev('9b:8','ור"ע מי פטר ליה מפר'),dict(formulation='Did Akiva exempt the anointed priest from a bull?',question_origin='explicit',conditions=['Counterargument to proposed application of Eliezer across all three offenses.'],answer_set_status='partial'))
add('h319.eB8r.v2','edges',ev('9b:8','א"ל ור"ע מי פטר ליה מפר'),dict(source_id='h319.qB8r.v2',target_id='h319.cB8a',relation='objection',explicitness='source_explicit'),['h319.qB8r.v2','h319.cB8a'])
for c in p['coverage']:
 c['record_ids']=[x['id'] for x in p['records'] if (x['layer']==c['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 if c['record_ids']:c['extraction_result']='records_found'
 if c['layer']=='reconciliation':c['rationale']+=' Additive source-only reread corrects two repeated court-exemption anchors and separately inventories two explicit questions.'
 if c['layer']=='questions' and c['record_ids']:c['rationale']='Explicit source questions inventoried, including rhetorical forms; no invented question required for purely declarative rules.'
schema=json.loads(Path(j['common_documents'][1]['path']).read_text());jsonschema.Draft202012Validator(schema).validate(p)
byid={x['id']:x for x in p['records']};assert len(byid)==len(p['records'])
alltext={}
for i,row in enumerate(s['text']):
 for k,t in enumerate(row):alltext['seg_'+sha('|'.join(['Horayot',s['versionTitle'],str(i),str(k)]).encode())[:20]]=t
for x in p['records']:
 for e in x['evidence']:assert alltext[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for a in x['links']:assert a in byid
 if x['layer']=='positions':
  assert byid[x['content']['claim_id']]['layer']=='claims'
  if x['content']['question_id']:assert byid[x['content']['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  allowed={'structure'} if x['content']['relation']=='continuation' else {'utterances','claims','questions','positions'}
  assert all(byid[x['content'][f]]['layer'] in allowed for f in ['source_id','target_id'])
assert p['open_tails']==[x['id'] for x in p['records'] if x['layer']=='structure' and x['content']['boundary']!='closed']
for c in p['coverage']:
 for id in c['record_ids']:
  x=byid[id];assert x['layer']==c['layer'] or c['layer']=='reconciliation';assert any(e['segment_id']==c['segment_id'] for e in x['evidence'])
 if c['layer']=='structure':
  spans=sorted((e['start_char'],e['end_char']) for x in p['records'] if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==c['segment_id']);n=0
  for a,b in spans:assert a==n;n=b
  assert n==len(alltext[c['segment_id']])
assert len(p['coverage'])==160
def write(name,data):
 with (O/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
write('source_only_reading_v2.json',p)
write('corrections_v2.json',dict(reason='Source-only reread before any producer comparison',initial_reading_sha256=sha((O/'initial_reading.json').read_bytes()),corrections=[{'records':['h319.c10d','h319.c12d'],'change':'Repeated short court-exemption anchor selected the earlier conditional-offering clause; full definite-offering clause now anchors the intended proposition. Dependent positions superseded too.'},{'records':['h319.q11.v2','h319.qB8r.v2'],'change':'Added explicit offering-type question and rhetorical Akiva/bull question, their relations and updated position FKs.'}],preservation='All initial bytes retained; v2 is a separate active-record snapshot with explicit supersedes on revised records.',exposure='No additional research inputs; only own frozen reading, pinned job/schema/original source. No producer or history accessed. Whole-source coordinate map used for quote checks only.'))
write('validation_v2.json',dict(passed=True,checks=['Schema','Unique active IDs','Exact Unicode evidence','Active links and typed FKs','Edge endpoint types','Exact open_tails','Core partitions','Same-layer evidence coverage'],core_count=20,coverage_cells=160,records=len(p['records']),limitations=['Mechanical validation is not scholarly certification.','No producer comparison or production validator execution.']))
files=['source_only_reading_v2.json','corrections_v2.json','validation_v2.json','correct_v2.py']
m=dict(artifact_kind='additive_source_only_freeze_v2',parent_manifest_sha256=sha((O/'immutable_manifest.json').read_bytes()),files=[dict(path=str((O/f).resolve()),sha256=sha((O/f).read_bytes())) for f in files])
write('immutable_manifest_v2.json',m);print(json.dumps(m,indent=2));print('manifest_v2_sha256',sha((O/'immutable_manifest_v2.json').read_bytes()))
