import json,pathlib,hashlib,datetime,collections,jsonschema
O=pathlib.Path(__file__).parent; B=O.parent
J=B/'jobs/bavli_tamid_census162.json'; j=json.loads(J.read_text()); R=O/'reading.json'; E=O/'exposure.json'; r=json.loads(R.read_text(encoding='utf-8')); e=json.loads(E.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
source=pathlib.Path(j['source']['path']);assert sha(source)==j['source']['sha256'];src=json.loads(source.read_bytes())
for d in j['common_documents']+[j['original_source_schema']]:assert sha(d['path'])==d['sha256']
jsonschema.Draft202012Validator(json.loads(pathlib.Path(j['common_documents'][1]['path']).read_text())).validate(r)
records=r['records']; ids={x['id']:x for x in records};assert len(ids)==len(records)
def original(ref):
 p,n=ref.split()[1].split(':');return src['text'][2*int(p[:-1])-2+(p[-1]=='b')][int(n)-1]
quote_count=0
for x in records:
 for ev in x['evidence']:
  t=original(ev['segment_id']);a=ev['start_char'];b=ev['end_char'];assert 0<=a<b<=len(t);assert t[a:b]==ev['quote'];quote_count+=1
 for link in x['links']: assert link in ids
 if x.get('supersedes'):assert x['supersedes'] in ids
 c=x['content']
 if x['layer']=='positions':
  assert ids[c['claim_id']]['layer']=='claims'
  if c['question_id']:assert ids[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  aa=ids[c['source_id']]['layer'];bb=ids[c['target_id']]['layer']
  if c['relation']=='continuation':assert aa==bb=='structure'
  else:assert aa in ['claims','questions','utterances','positions'] and bb in ['claims','questions','utterances','positions']
for full in j['core_refs']:
 t=original(full);intervals=sorted((ev['start_char'],ev['end_char']) for x in records if x['layer']=='structure' and x['content']['primary'] for ev in x['evidence'] if ev['segment_id']==full)
 cursor=0
 for a,b in intervals:assert a==cursor;cursor=b
 assert cursor==len(t)
 cov=[c for c in r['coverage'] if c['segment_id']==full];assert len(cov)==8;assert len({c['layer'] for c in cov})==8
 for c in cov:
  for id in c['record_ids']: assert id in ids and ids[id]['layer']==c['layer'] and any(ev['segment_id']==full for ev in ids[id]['evidence'])
  assert c['extraction_state']=='completed' and c['rationale']
for s in [s for b in j['selected_blocks'] for s in b['spans']]:assert hashlib.sha256(original(s['ref']).encode()).hexdigest()==s['span_sha256_utf8']
receipt=dict(status='PASS',validation_scope='Common JSON schema; exact original Unicode offsets/quotes; unique IDs, links and typed edge endpoints; core span hashes and primary exact partitions; 70 cores x 8 bounded layer pass entries. Does not validate scholarly truth, production replay, ownership or eligibility.',core_ref_count=len(j['core_refs']),context_refs_read_count=len(e['context_refs_read']),record_counts=dict(collections.Counter(x['layer'] for x in records)),record_count=len(records),evidence_count=quote_count,coverage_entries=len(r['coverage']),reading_sha256=sha(R),exposure_sha256=sha(E),job_sha256=sha(J),source_sha256=sha(source),schema_sha256=sha(j['common_documents'][1]['path']),protocol_sha256=sha(j['common_documents'][0]['path']),original_schema_sha256=sha(j['original_source_schema']['path']),frozen_plan_hash_from_job_not_independently_read=j['frozen_plan']['sha256'],neutral_plan_sha256_from_job=j['plan_sha256'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),failures_retained=e['initial_failures'])
P=O/'validation_receipt.json'; assert not P.exists();P.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
bindings={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='freeze.json'}
f=dict(status='frozen_source_only_before_production_comparison',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=bindings,scope='Tamid 70 original probability core refs 29b:5–32b:1; separately declared context; provisional bounded passes only',no_production_access=True,no_human_certification=True)
F=O/'freeze.json';assert not F.exists();F.write_text(json.dumps(f,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
print('FREEZE_SHA256',sha(F))
