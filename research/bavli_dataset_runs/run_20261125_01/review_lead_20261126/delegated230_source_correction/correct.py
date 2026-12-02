import pathlib,json,hashlib,copy,re,datetime,msvcrt
import jsonschema
B=pathlib.Path(__file__).parent; O=B.parent/'delegated230_source'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobpath=B.parent/'jobs/bavli_arakhin_next230.json';job=json.loads(jobpath.read_text(encoding='utf-8-sig'))
original=json.loads((O/'reading.json').read_text(encoding='utf-8')); manifest=json.loads((O/'immutable_manifest.json').read_text(encoding='utf-8'))
for name,digest in manifest['artifacts'].items(): assert H(O/name)==digest
src=pathlib.Path(job['source']['path']);assert H(src)==job['source']['sha256']
source=json.loads(src.read_text(encoding='utf-8-sig'))
for d in job['common_documents']:assert H(pathlib.Path(d['path']))==d['sha256']
schema=json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text(encoding='utf-8-sig'))
def text(ref):
 m=re.search(r'(\d+)([ab]):(\d+)$',ref);return source['text'][2*int(m[1])-2+(m[2]=='b')][int(m[3])-1]
# Reassess the two original source passages, not another reader's interpretation.
for ref in ['Arakhin 5b:2','Arakhin 5b:5']:print(ref,text(ref))
removed={'blind230.e2b','blind230.e5c'}
new=copy.deepcopy(original);new['records']=[r for r in new['records'] if r['id'] not in removed]
for c in new['coverage']:c['record_ids']=[i for i in c['record_ids'] if i not in removed]
new['open_tails']=[r['id'] for r in new['records'] if r['layer']=='structure' and r['content']['boundary']!='closed']
assert len(new['open_tails'])==17
patch=dict(kind='additive_source_only_mechanical_correction',original_reading_sha256=H(O/'reading.json'),original_manifest_sha256=H(O/'immutable_manifest.json'),new_credit=0,removed_records=[r for r in original['records'] if r['id'] in removed],added_records=[],supersessions=[],reason_by_record={'blind230.e2b':'Original relation was rhetorical sequencing between two hypothetical claims in the same segment. The typed continuation relation requires structure endpoints. Remove this optional edge; preserve both initial claims, their statuses, and other supported relations. No new structure link inferred.','blind230.e5c':'Original relation was rhetorical sequencing between a proposed intention and its denial of monetary undertaking, both within one segment. The typed continuation relation requires structure endpoints. Remove the optional edge without changing either original claim or inventing structure endpoints.'},open_tails_before=original['open_tails'],open_tails_after=new['open_tails'],tail_reason='Exact active nonclosed structure IDs required; previously confused absence of unresolved reading context with absence of structural open boundaries.',preservation='Original directory and evidence remain unchanged. Removed records remain fully preserved here and in original reading; new reading is an active-record snapshot.',blindness='No producer, intake file, other reviews, history, or handoff accessed; neutral correction rules received from parent only.')
jsonschema.Draft202012Validator(schema).validate(new)
idx={r['id']:r for r in new['records']}; assert len(idx)==len(new['records'])
superseded={r['supersedes'] for r in new['records'] if r.get('supersedes')}
active=set(idx)-superseded
for r in new['records']:
 for e in r['evidence']: assert text(e['segment_id'])[e['start_char']:e['end_char']]==e['quote']
 assert set(r['links'])<=active
 if r['layer']=='edges':
  a,b=r['content']['source_id'],r['content']['target_id']; assert a in active and b in active
  allowed={'structure'} if r['content']['relation']=='continuation' else {'claims','utterances','questions','positions'}
  assert idx[a]['layer'] in allowed and idx[b]['layer'] in allowed
 if r['layer']=='positions':
  c=r['content']; assert c['claim_id'] in active and idx[c['claim_id']]['layer']=='claims'
  assert c['question_id'] is None or (c['question_id'] in active and idx[c['question_id']]['layer']=='questions')
for c in new['coverage']:assert set(c['record_ids'])<=active
assert len(new['open_tails'])==len(set(new['open_tails']))
assert set(new['open_tails'])=={i for i in active if idx[i]['layer']=='structure' and idx[i]['content']['boundary']!='closed'}
for ref in job['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in new['records'] if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 cursor=0
 for a,b in spans:assert a==cursor;cursor=b
 assert cursor==len(text(ref))
assert len(new['coverage'])==160
for r in new['records']:assert r==next(o for o in original['records'] if o['id']==r['id'])
validation=dict(schema_valid=True,exact_source_offsets_valid=True,source_and_common_hashes_valid=True,unique_ids_valid=True,typed_edge_endpoints_valid=True,active_dependencies_valid=True,positions_typed_targets_valid=True,coverage_refs_valid=True,primary_partitions_valid=True,open_tails_exact=True,open_tail_count=17,active_records=len(new['records']),removed_edge_count=2,core_count=20,coverage_rows=160,new_credit=0,producer_access=False)
erratum=dict(original_validation_sha256=H(O/'validation.json'),affected_assertion='links_and_typed_targets_valid',correction='Original validation checked target existence and position types, but not edge relation endpoint layer restrictions. Its general typed-target success claim was overbroad. Original omitted required structural tail IDs; it did not test open_tails completeness.',original_preserved=True,remedy='Two invalid continuation edges removed in additive active snapshot; 17 required structural tails enumerated; complete relation endpoint and active dependency checks now pass.',semantic_changes='None to claims, source evidence, attributions, positions, or their local statuses.',new_credit=0)
lock=B/'isolated_write.lock'
with lock.open('a+b') as f:
 f.seek(0);f.write(b'0');f.flush();f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
 try:
  hashes={}
  for name,obj in [('reading.json',new),('patch.json',patch),('validation.json',validation),('original_validation_erratum.json',erratum)]:
   data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
   with (B/name).open('xb') as out:out.write(data)
   hashes[name]=H(B/name)
  hashes['correct.py']=H(pathlib.Path(__file__))
  m=dict(kind='immutable_additive_correction_manifest',frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_manifest_sha256=H(O/'immutable_manifest.json'),artifacts=hashes,new_credit=0,comparison_started=False)
  with (B/'immutable_manifest.json').open('xb') as out:out.write((json.dumps(m,indent=2)+'\n').encode())
  for name,digest in manifest['artifacts'].items():assert H(O/name)==digest
  print(json.dumps(dict(hashes=hashes,manifest_sha256=H(B/'immutable_manifest.json'),validation=validation)))
 finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
