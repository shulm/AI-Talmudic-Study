import json,pathlib,hashlib
import jsonschema
D=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((D/n).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=load('horayot300_initial_reading.json');old=load('horayot300_initial_reading.json')
def find(layer,prefix):
 key={'claims':'proposition','questions':'formulation'}[layer]
 a=[r for r in p['records'] if r['layer']==layer and r['content'][key].startswith(prefix)];assert len(a)==1,(layer,prefix);return a[0]['id']
mapping=[('The verses combine','Which command combines'),('The earliest command','Which command was stated first'),('The shared guilt','What establishes both'),('The communal fixed','What establishes both'),('The proposed answer','Why not extend'),('Require both','Why not derive'),('The analogy requires','Why not match'),('Ulla proposes','What is R. Yose'),('Eligibility for','What is R. Yose'),('Alternative interpretation','Could the verse'),('Temporary displacement','For a nasi'),('Absolute exemption','For a nasi'),('The respondent says','For a nasi'),('Rava explains','What is R. Akiva'),('Exclusion only','Why not limit'),('The atonement verse','Why not limit'),('Placement at','Why does')]
changes=[]
for cp,qp in mapping:
 c=find('claims',cp);q=find('questions',qp)
 for r in p['records']:
  if r['layer']=='positions' and r['content']['claim_id']==c:
   prior=r['id'];r['id']=prior+'_q1';r['supersedes']=prior;r['content']['question_id']=q;r['links'].append(q);changes.append({'old_id':prior,'new_id':r['id'],'change':'Added explicitly related question FK; same original evidence, proposition and local status.'})
ren={x['old_id']:x['new_id'] for x in changes}
for r in p['records']:
 r['links']=[ren.get(k,k) for k in r['links']]
 if r['layer']=='edges':
  for k in ['source_id','target_id']:r['content'][k]=ren.get(r['content'][k],r['content'][k])
for c in p['coverage']:c['record_ids']=[ren.get(k,k) for k in c['record_ids']]
schema=json.loads((D.parent/'source_only_common/schema.json').read_text(encoding='utf-8-sig'));jsonschema.Draft202012Validator(schema).validate(p)
ids={r['id']:r for r in p['records']}
for r in p['records']:
 assert all(k in ids for k in r['links'])
 if r['layer']=='positions':
  assert ids[r['content']['claim_id']]['layer']=='claims'
  if r['content']['question_id']:assert ids[r['content']['question_id']]['layer']=='questions'
for c in p['coverage']:
 for k in c['record_ids']:assert k in ids
def write(n,x):
 with (D/n).open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
write('horayot300_reading_q1.json',p)
write('horayot300_additive_q1.json',dict(changes=changes,initial_preserved=True,comparison_performed=False,additional_exposure=['Own frozen initial reading','Own refinement script','Pinned common schema','Python jsonschema runtime'],validation={'schema':True,'active_links':True,'typed_position_foreign_keys':True,'coverage_ids':True,'source_evidence_unchanged':True},comparability='Question-linked positions retain differing conditions and local statuses. Interrogative/rejected alternatives are not maintained scholar choices. No edge is inferred merely from named co-occurrence.'))
write('horayot300_q1_manifest.json',dict(initial_manifest_sha256=sha(D/'horayot300_initial_manifest.json'),files=[dict(path=str(D/n),sha256=sha(D/n)) for n in ['refine_horayot_questions.py','horayot300_reading_q1.json','horayot300_additive_q1.json']],comparison_performed=False))
print(sha(D/'horayot300_q1_manifest.json'))
