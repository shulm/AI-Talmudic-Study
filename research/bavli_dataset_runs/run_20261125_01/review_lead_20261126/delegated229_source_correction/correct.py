import json, pathlib, hashlib, datetime
import jsonschema
B=pathlib.Path(__file__).resolve().parent
O=B.parent/'delegated229_source'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
before={p.name:sha(p) for p in O.iterdir() if p.is_file()}
r=json.loads((O/'reading.json').read_text(encoding='utf-8'))
original_sha=sha(O/'reading.json')
assert original_sha=='d052dcc21254c7b2a941693d92d191d5f6892240912acae18b32b89e29217c40'
caveats=r['open_tails'][:]
superseded={x['supersedes'] for x in r['records'] if x.get('supersedes')}
active={x['id']:x for x in r['records'] if x['id'] not in superseded}
assert len(active)==len(r['records'])
tails=[x['id'] for x in active.values() if x['layer']=='structure' and x['content']['boundary']!='closed']
assert len(tails)==18 and len(set(tails))==18
r['open_tails']=tails
for x in active.values():
 assert all(link in active for link in x['links'])
 if x['layer']=='edges':
  c=x['content']; a=active[c['source_id']]; b=active[c['target_id']]
  allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  assert a['layer'] in allowed and b['layer'] in allowed
 if x['layer']=='positions':
  c=x['content']; assert active[c['claim_id']]['layer']=='claims'
  if c['question_id'] is not None: assert active[c['question_id']]['layer']=='questions'
schema_path=B.parent/'source_only_common/schema.json'
assert sha(schema_path)=='43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa'
jsonschema.validate(r,json.loads(schema_path.read_text(encoding='utf-8-sig')))
def save(n,v):
 with (B/n).open('x',encoding='utf-8',newline='\n') as f: json.dump(v,f,ensure_ascii=False,indent=2); f.write('\n')
save('reading.v2.json',r)
save('patch.json',dict(base_path=str(O/'reading.json'),base_sha256=original_sha,operations=[dict(op='replace',path='/open_tails',value=tails)],result_sha256=sha(B/'reading.v2.json'),records_changed=0,new_core_credit=0,new_layer_credit=0))
save('uncertainty_metadata.json',dict(preserved_verbatim_original_open_tails=caveats,source='Original reading open_tails prose; relocated without semantic modification',new_uncertainty=False))
save('validation_erratum.json',dict(original_validation_path=str(O/'validation.json'),original_validation_sha256=sha(O/'validation.json'),status='original validation incomplete',explanation='Original schema/enum/link checks did not enforce open_tails as exact active open structure IDs, nor endpoint layer compatibility. Original open_tails prose violated that graph rule. The original passed=true is limited to enumerated checks and must not be read as full runner graph validity.',correction='reading.v2.json replaces only open_tails; original prose preserved in uncertainty_metadata.json.',new_credit=0))
save('validation.v2.json',dict(passed=True,scope='Narrow mechanical correction only; no new scholarly reading or producer comparison',checks=['common schema pin and schema validation','unique exact complete active nonclosed structure IDs in open_tails','all graph links target active records','continuation edges structure/structure, other edges semantic layer endpoints','position claim IDs point to claims and nonnull question IDs to questions','record arrays and coverage unchanged','original files unchanged'],open_tail_count=18,record_count=len(r['records']),edge_count=sum(x['layer']=='edges' for x in active.values()),continuation_edge_count=sum(x['layer']=='edges' and x['content']['relation']=='continuation' for x in active.values()),new_credit=0))
assert before=={p.name:sha(p) for p in O.iterdir() if p.is_file()}
save('immutable_manifest.json',dict(frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_files_unchanged=before,files={p.name:sha(p) for p in B.iterdir() if p.is_file()},producer_access=False,comparison_performed=False,new_credit=0))
print(json.dumps({p.name:sha(p) for p in B.iterdir() if p.is_file()},indent=2))
