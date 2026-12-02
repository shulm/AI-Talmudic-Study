import json, hashlib, importlib.util
from pathlib import Path
R=Path(__file__).resolve().parent.parent
O=R/'delegated203'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def objsha(x): return hashlib.sha256(enc(x)).hexdigest()
assert sha(O/'MANIFEST.json')=='617a5969cdacc008af2ca9ce7ba4c80e05ec640c082ffa1eae5b3e1ec08a22fa'
manifest=read(O/'MANIFEST.json')
for f in manifest['files']:
 p=O/f['path']; assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes']
i=read(O/'INTEGRITY.json')
for p,h in i['pins'].items(): assert sha(Path(p))==h
a=read(R/'readings/tamid_batch001.json')
for x in [a[k] for k in ['source','original_source_schema','frozen_plan']]+a['common_documents']: assert sha(Path(x['path']))==x['sha256']
assert (R/'readings/tamid_batch001.sha256').read_text().split()[0]==sha(R/'readings/tamid_batch001.json')
runner=Path(next(p for p in i['pins'] if p.endswith('runner.py')))
spec=importlib.util.spec_from_file_location('intake215_runner',runner); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
j,segments=m.load(Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid'))
byref={s['ref']:s for s in segments.values()}
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'ref','start_char','end_char','quote'}<=x.keys():
   assert byref[x['ref']]['text'][x['start_char']:x['end_char']]==x['quote']; quotes+=1
  for v in x.values(): walk(v)
 elif isinstance(x,list):
  for v in x: walk(v)
walk(a); assert quotes==105
for b in a['selected_blocks']:
 for s in b['spans']:
  lo,hi=s['offsets_codepoints']; assert hashlib.sha256(byref[s['ref']]['text'][lo:hi].encode()).hexdigest()==s['span_sha256_utf8']
c=read(O/'COMPARISON.json'); refs=[r['ref'] for r in c['core_comparisons']]
assert refs==a['core_refs']==read(R/'delegated202/remaining30.json')['refs']
cores=read(R/'delegated202/core_refs.json')
assert len(set(refs))==30 and set(refs)<=set(cores['census']) and len(cores['census'])==207
assert len(set(cores['old177']))==177 and not set(refs)&set(cores['old177']) and set(refs)|set(cores['old177'])==set(cores['census'])
P=Path('F:/Sefaria_QA/tamid177_promoted_repair_20261130'); s=read(P/'ACCEPTED_SNAPSHOT.json'); records={r['id']:r for r in s['records']}
assert c['snapshot_sha256']==sha(P/'ACCEPTED_SNAPSHOT.json')
last={}; rp={}
for ph in s['proposals']:
 p=P/'accepted_proposals'/f'{ph}.json'; assert sha(p)==ph
 for cell in read(p)['coverage']: last[(cell['segment_id'],cell['layer'])]=ph
 for rec in read(p)['records']: rp[rec['id']]=ph
coverage={(x['segment_id'],x['layer']):x for x in s['coverage']}
cells=zero=0
for r in c['core_comparisons']:
 seg=byref[r['ref']]; assert r['segment_id']==seg['id']
 e=r['source_evidence']; assert e['quote']==seg['text'] and e['start_char']==0 and e['end_char']==len(seg['text']) and e['text_sha256']==hashlib.sha256(seg['text'].encode()).hexdigest()
 assert len(r['cells'])==7
 for cell in r['cells']+[r['reconciliation']]:
  cv=cell['coverage_cell']; key=(seg['id'],cv['layer']); assert cv==coverage[key] and objsha(cv)==cell['coverage_cell_sha256'] and last[key]==cell['coverage_proposal_sha256']; cells+=1
  assert [x['id'] for x in cell['record_inventory']]==cv['record_ids']
  for rec in cell['record_inventory']: assert objsha(records[rec['id']])==rec['record_sha256'] and rp[rec['id']]==rec['proposal_sha256']
  if cv['layer']!='reconciliation':
   assert cell['source_feature_observation'].strip()
   if cv['extraction_result']!='records_found': assert cell['zero_or_abstained_disposition']; zero+=1
assert cells==240 and zero==28
assert len(c['claim_correspondence'])==len(a['atomic_claims'])==63
for cm,ac in zip(c['claim_correspondence'],a['atomic_claims']):
 assert cm['reader_claim']==ac
 for rid,h in cm['record_sha256'].items(): assert objsha(records[rid])==h and records[rid]['release_state']=='valid'
assert c['original_reader_uncertainties']==a['uncertainties']
print(json.dumps({'manifest_files':len(manifest['files']),'source_quotes':quotes,'cells':cells,'zero_dispositions':zero,'mapped_items':63,'core_keys':list(cores),'discrepancies':c['discrepancies']},ensure_ascii=False))
