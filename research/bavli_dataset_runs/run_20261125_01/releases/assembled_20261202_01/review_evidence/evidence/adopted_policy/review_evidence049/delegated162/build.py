import json, pathlib, hashlib
B=pathlib.Path('research/bavli_dataset_runs/run_20261125_01/review_lead_20261126')
J=B/'jobs/bavli_tamid_census162.json'; j=json.loads(J.read_text(encoding='utf-8-sig'))
source=pathlib.Path(j['source']['path']); raw=source.read_bytes(); src=json.loads(raw)
assert hashlib.sha256(raw).hexdigest()==j['source']['sha256']
for d in j['common_documents']+[j['original_source_schema']]:
 assert hashlib.sha256(pathlib.Path(d['path']).read_bytes()).hexdigest()==d['sha256']
for k,v in src.items():
 if k!='text': print(k, str(v)[:600])
print('schema extras',json.loads(pathlib.Path(j['common_documents'][1]['path']).read_text()).get('properties',{}).keys())
