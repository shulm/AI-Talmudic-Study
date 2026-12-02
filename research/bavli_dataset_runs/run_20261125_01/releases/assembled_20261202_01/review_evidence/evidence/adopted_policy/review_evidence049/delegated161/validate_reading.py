import json,hashlib,pathlib,sys,collections
import jsonschema
B=pathlib.Path(__file__).parent
readname=sys.argv[1] if len(sys.argv)>1 else 'reading.json'
receiptname=sys.argv[2] if len(sys.argv)>2 else 'validation_receipt.json'
J=B.parent/'jobs/bavli_tamid_census161.json';job=json.loads(J.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
R=B/readname;r=json.loads(R.read_text(encoding='utf8'));s=json.loads(pathlib.Path(job['source']['path']).read_text(encoding='utf8'))
schema=json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text(encoding='utf-8-sig'))
errors=[]
for e in jsonschema.Draft202012Validator(schema).iter_errors(r):errors.append(str(e))
for d in [job['source'],job['original_source_schema']]+job['common_documents']:
 if sha(d['path'])!=d['sha256']:errors.append('Hash mismatch '+d['path'])
def text(ref):
 p,n=ref.replace('Tamid ','').split(':');return s['text'][(int(p[:-1])-1)*2+(p[-1]=='b')][int(n)-1]
ids={x['id']:x for x in r['records']}
if len(ids)!=len(r['records']):errors.append('duplicate record IDs')
for x in r['records']:
 for e in x['evidence']:
  t=text(e['segment_id']);a=e['start_char'];b=e['end_char']
  if not 0<=a<b<=len(t) or t[a:b]!=e['quote']:errors.append('quote/offset '+x['id'])
 for link in x['links']:
  if link not in ids:errors.append('dangling link '+x['id'])
 c=x['content']
 if x['layer']=='positions':
  if c['claim_id'] not in ids or ids[c['claim_id']]['layer']!='claims':errors.append('position claim '+x['id'])
  if c['question_id'] is not None and (c['question_id'] not in ids or ids[c['question_id']]['layer']!='questions'):errors.append('position question '+x['id'])
 if x['layer']=='edges':
  ends=[c['source_id'],c['target_id']]
  if any(z not in ids for z in ends):errors.append('dangling edge '+x['id']);continue
  required={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  if any(ids[z]['layer'] not in required for z in ends):errors.append('edge endpoint types '+x['id'])
for block in job['selected_blocks']:
 for sp in block['spans']:
  t=s['text'][sp['page_index']][sp['segment_index']];a,b=sp['offsets_codepoints']
  if text(sp['ref'])!=t or hashlib.sha256(t[a:b].encode()).hexdigest()!=sp['span_sha256_utf8']:errors.append('core index/hash '+sp['ref'])
refs={e['segment_id'] for x in r['records'] for e in x['evidence']}
for ref in refs:
 intervals=sorted((e['start_char'],e['end_char']) for x in r['records'] if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==ref)
 pos=0
 for a,b in intervals:
  if a!=pos:errors.append('partition gap/overlap '+ref)
  pos=b
 if pos!=len(text(ref)):errors.append('partition tail '+ref)
 cs=[c for c in r['coverage'] if c['segment_id']==ref]
 if len(cs)!=8 or len({c['layer'] for c in cs})!=8:errors.append('coverage layers '+ref)
 for c in cs:
  if c['extraction_state']=='completed' and not c['record_ids'] and not c['rationale']:errors.append('missing zero rationale '+ref)
  for z in c['record_ids']:
   if z not in ids or ids[z]['layer']!=c['layer'] or not any(e['segment_id']==ref for e in ids[z]['evidence']):errors.append('coverage link mismatch '+ref)
if not set(job['core_refs'])<=refs:errors.append('missing cores')
receipt=dict(artifact_kind='source_only_mechanical_validation_not_production_replay',reading_file=readname,reading_sha256=sha(R),job_sha256=sha(J),source_sha256=sha(job['source']['path']),schema_sha256=sha(job['common_documents'][1]['path']),protocol_sha256=sha(job['common_documents'][0]['path']),passed=not errors,errors=errors,record_count=len(r['records']),layer_counts=dict(collections.Counter(x['layer'] for x in r['records'])),core_refs_checked=70,total_annotated_refs=len(refs),context_annotated_refs=len(refs-set(job['core_refs'])),checks=['JSON Schema Draft 2020-12','dependency hashes','job core index and exact span hashes','Unicode codepoint half-open offsets including markup','unique IDs and link existence','positions point to claims and optional questions','continuation structure-to-structure and other argument endpoints semantic','complete nonoverlapping primary structure partitions','eight coverage rows per annotated segment; typed coverage links; zero rationale','all 70 core refs represented'],not_checked=['Scholarly correctness not certified by mechanical checks','Full-context completeness','Producer annotations or agreement','Production adapters/ownership/replay','Human certification','ML eligibility'])
p=B/receiptname;assert not p.exists();p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(receipt,ensure_ascii=True))
sys.exit(bool(errors))
