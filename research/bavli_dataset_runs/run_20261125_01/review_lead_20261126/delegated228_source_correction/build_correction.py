import json, pathlib, hashlib, datetime
base=pathlib.Path(__file__).parent
old=base.parent/'delegated228_source'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
original_manifest=json.loads((old/'immutable_manifest.json').read_text('utf-8'))
for n,h in original_manifest['files'].items(): assert sha(old/n)==h
reading=json.loads((old/'reading.json').read_text('utf-8'))
job=json.loads((base.parent/'jobs/bavli_sotah_next228.json').read_text('utf-8-sig'))
assert sha(job['source']['path'])==job['source']['sha256']
source=json.loads(pathlib.Path(job['source']['path']).read_text('utf-8-sig'))['text']
byid={r['id']:r for r in reading['records']}
bad=byid['s228.edges.91']
assert bad['content']==dict(source_id='s228.questions.90',target_id='s228.questions.88',relation='continuation',explicitness='source_explicit')
for r in reading['records']:
 for e in r['evidence']:
  daf,seg=e['segment_id'].split()[1].split(':'); i=(int(daf[:-1])-1)*2+(daf[-1]=='b'); text=source[i][int(seg)-1]
  assert text[e['start_char']:e['end_char']]==e['quote']
reading['records']=[r for r in reading['records'] if r['id']!=bad['id']]
for c in reading['coverage']:
 if bad['id'] in c['record_ids']:
  c['record_ids'].remove(bad['id']); c['rationale']+=' Version 2 removes invalid question-to-question continuation edge; other source-backed records remain.'
ids={r['id'] for r in reading['records']}
for r in reading['records']: assert all(x in ids for x in r['links'])
import jsonschema
jsonschema.validate(reading,json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text('utf-8-sig')))
def write(n,o):
 with (base/n).open('x',encoding='utf-8') as f: json.dump(o,f,ensure_ascii=False,indent=2); f.write('\n')
reading['open_tails']=[r['id'] for r in reading['records'] if r['layer']=='structure' and r['content']['boundary']!='closed']
active={r['id']:r for r in reading['records']}
allowed={'claims','utterances','questions','positions'}
edge_checks=[]
for r in reading['records']:
 if r['layer']=='edges':
  c=r['content']; a=active[c['source_id']]['layer']; b=active[c['target_id']]['layer']
  assert (a==b=='structure') if c['relation']=='continuation' else (a in allowed and b in allowed)
  edge_checks.append(dict(id=r['id'],relation=c['relation'],source_layer=a,target_layer=b,valid=True))
 if r['layer']=='positions':
  assert active[r['content']['claim_id']]['layer']=='claims'
  if r['content']['question_id']: assert active[r['content']['question_id']]['layer']=='questions'
for c in reading['coverage']:
 for rid in c['record_ids']:
  r=active[rid]; assert c['layer']=='reconciliation' or r['layer']==c['layer']
  assert any(e['segment_id']==c['segment_id'] for e in r['evidence'])
assert len(reading['open_tails'])==len(set(reading['open_tails']))==2
write('reading.v2.json',reading)
write('correction.v2.json',dict(version=2,original_reading_sha256=sha(old/'reading.json'),original_manifest_sha256=sha(old/'immutable_manifest.json'),original_validation_sha256=sha(old/'validation.json'),changes=[dict(operation='remove',record_id=bad['id'],original_record=bad,rationale='The original text continues Rav Ashi’s loaf-condition inquiry across 4a:21 and 4b:1, but continuation is reserved for structure endpoints. Removing this typed edge preserves both questions and the unresolved outcome without inventing a replacement relation.'),dict(operation='replace_metadata',field='open_tails',original=[],replacement=reading['open_tails'],rationale='Exactly the two active open_both structure records must be inventoried; this is structural metadata, not unresolved semantic outcomes.')],erratum='Original validation reported schema/link/offset checks, but omitted endpoint typing and open-tail completeness. Its implied comprehensive validity was overbroad; original files and claims are preserved unchanged.',new_source_credit=0,producer_access=False,scope='Only relation removal, its coverage reference, and open_tails metadata; no other interpretation revised.',rules_provenance='Neutral common graph rules supplied by coordinator from validate_apply runner SHA256 b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0; no runner or producer read.'))
write('validation.v2.json',dict(schema_valid=True,source_sha256_valid=True,all_original_evidence_offsets_valid=True,all_links_active=True,all_position_foreign_keys_typed=True,all_edge_endpoints_typed=True,edge_checks=edge_checks,open_tails_exact=True,open_tails=reading['open_tails'],coverage_references_valid=True,original_files_unchanged=True,record_count=len(reading['records']),coverage_cells=len(reading['coverage']),new_source_credit=0,limits='Mechanical validation only. No additional scholarly re-review or production comparison.'))
write('exposure.v2.json',dict(blind=True,producer_access=False,accessed=['Original delegated228_source reading.json, validation.json and immutable_manifest.json; hashes of its listed files','Pinned neutral job and original source, rereading 4a:21 and 4b:1','Pinned common schema for validation','Coordinator-supplied neutral endpoint and graph rules'],new_source_credit=0))
for n,h in original_manifest['files'].items(): assert sha(old/n)==h
write('immutable_manifest.v2.json',dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='frozen_source_only_additive_correction',original_manifest_sha256=sha(old/'immutable_manifest.json'),files={n:sha(base/n) for n in ['reading.v2.json','correction.v2.json','validation.v2.json','exposure.v2.json','build_correction.py']}))
print(json.dumps(dict(manifest_sha256=sha(base/'immutable_manifest.v2.json'),files=json.loads((base/'immutable_manifest.v2.json').read_text('utf-8'))['files']),indent=2))
