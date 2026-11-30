import json,hashlib,sys
from pathlib import Path

def sha(x):return hashlib.sha256(x).hexdigest()
def load(p):return json.loads(p.read_bytes())
def lines(raw):return [json.loads(x) for x in raw.splitlines() if x]
def verify(base,out):
 b,o=Path(base),Path(out);bm=load(b/'OUTPUT_MANIFEST.json');om=load(o/'OUTPUT_MANIFEST.json'); raw={}; check=[]
 assert om['base_output_manifest_sha256']==sha((b/'OUTPUT_MANIFEST.json').read_bytes())
 names=[x['path'] for x in om['files']];assert len(names)==len(set(names))
 assert set(names)|{'OUTPUT_MANIFEST.json'}=={p.relative_to(o).as_posix() for p in o.rglob('*') if p.is_file()}
 for e in om['files']:
  p=(o/e['path']).resolve();assert p.is_relative_to(o.resolve());r=p.read_bytes();assert len(r)==e['bytes'] and sha(r)==e['sha256'];raw[e['path']]=r
 for e in bm['files']:assert raw[e['path']]==(b/e['path']).read_bytes()
 for st in json.loads(raw.get('JSONL_STREAMS.json',b'{"streams":[]}'))['streams']:
  r=b''.join(raw[p['path']] for p in st['parts']);assert len(r)==st['bytes'] and sha(r)==st['sha256'];raw[st['logical_path']]=r
 active={}
 for name,r in raw.items():
  if name.startswith('tables/') and name.endswith('.jsonl'):
   for x in lines(r):assert x['corpus_key'] not in active;active[x['corpus_key']]=x
 hist={x['corpus_key']:x for x in lines(raw['history/records.jsonl'])};exc={x.get('corpus_key',x.get('record_key')) for x in lines(raw['exclusion_ledger.jsonl'])}
 assert set(active)=={k for k,x in hist.items() if x['record']['release_state']=='valid'}-exc
 for k,x in active.items():assert x==hist[k] and set(x['dependency_keys'])<=active.keys()
 context=set()
 for ix in json.loads(raw['per_sugya/INDEX.json']):
  x=json.loads(raw['per_sugya/'+ix['file']]);assert ix['sugya_key']==x['sugya_key']
  for k in x['contextual_record_keys']:assert k in active and active[k]['job_id']==x['job_id'];context.add(k)
 pending=lines(raw['pending_context.jsonl']);pk={x['corpus_key'] for x in pending};assert len(pk)==len(pending);assert pk==set(active)-context and not pk&context
 coords={(x['job_id'],x['id']):x for x in lines(raw['source_coordinates.jsonl'])}
 for x in pending:
  rec=active[x['corpus_key']];assert x['snapshot_sha256']==rec['snapshot_sha256'] and x['record_sha256']==rec['record_sha256'];assert x['coverage_credit']==0
  assert x['source_coordinates']==[coords[(rec['job_id'],sid)] for sid in sorted({e['segment_id'] for e in rec['record']['evidence']})]
 aux={}
 for n in ('unresolved_ledger','entity_mentions','cross_link_proposals','qualification_ledger','exclusion_ledger'):
  orig=lines(raw[n+'.jsonl']);a=lines(raw['views/active/'+n+'.jsonl']);h=lines(raw['views/history/'+n+'.jsonl']);u=lines(raw['views/unlinked/'+n+'.jsonl']);assert len(orig)==len(a)+len(h)+len(u)
  for x in a:assert x.get('corpus_key',x.get('record_key')) in active
  for x in h:assert x.get('corpus_key',x.get('record_key')) in hist and x.get('corpus_key',x.get('record_key')) not in active
  def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False)
  aa=[{k:v for k,v in x.items() if k not in ('subject_type','review_restrictions')} for x in a]
  assert sorted(map(canonical,orig))==sorted(map(canonical,aa+h+[x['original'] for x in u]))
  aux[n]={'active':len(a),'historical':len(h),'unlinked':len(u)}
 rest=lines(raw['record_restrictions.jsonl']);rv=lines(raw['views/active/record_review_status.jsonl']);assert {x['corpus_key'] for x in rv}==set(active)
 for x in rv:
  expected=[r for r in rest if r.get('corpus_key')==x['corpus_key'] and r['binding_state']=='exact'];assert x['restrictions']==expected and x['task_eligible']==False
 overlay=json.loads(raw['RESTRICTION_OVERLAY.json']);registry={};evidence={}
 for x in overlay.get('evidence_files',[]):
  rr=raw['review_evidence/'+x['path']];assert len(rr)==x['bytes'] and sha(rr)==x['sha256'];evidence[x['path']]=(rr,x['sha256'])
 for x in overlay.get('subject_registry',[]):
  rr,hh=evidence[x['evidence']['path']];assert hh==x['evidence']['sha256'];node=json.loads(rr)
  for tok in x['json_pointer'].split('/')[1:] if x['json_pointer'] else []:
   tok=tok.replace('~1','/').replace('~0','~');node=node[int(tok)] if isinstance(node,list) else node[tok]
  assert sha((json.dumps(node,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode())==x['subject_sha256'];registry[x['subject_id']]=x
 for x in rest:
  for ref in x['evidence']:assert evidence[ref['path']][1]==ref['sha256']
  assert x['originating_review_sha256'] in {v[1] for v in evidence.values()}
  if x['subject_type']=='producer_record':
   rec=hist.get(x.get('corpus_key'));exact=rec is not None and x['snapshot_sha256']==rec['snapshot_sha256'] and x['record_sha256']==rec['record_sha256']
  else:
   rec=registry.get(x.get('subject_id'));exact=rec is not None and all(x.get(k)==rec[k] for k in ('subject_type','job_id','subject_sha256'));assert not x.get('corpus_key')
  assert (x['binding_state']=='exact')==exact
  assert x['affected_admission_blocked']==(not exact or (x['blocks_core_admission'] and x['state']!='closed'))
 if 'views/subject_restrictions.jsonl' in raw:assert lines(raw['views/subject_restrictions.jsonl'])==[x for x in rest if x['subject_type']!='producer_record']
 return {'status':'PASS_BOUNDED_MECHANICAL_EXPORT_AUDIT','base_manifest_sha256':sha((b/'OUTPUT_MANIFEST.json').read_bytes()),'output_manifest_sha256':sha((o/'OUTPUT_MANIFEST.json').read_bytes()),'physical_files':len(names)+1,'preserved_base_files':len(bm['files']),'active_records':len(active),'history_versions':len(hist),'contextual_union':len(context),'pending_records':len(pk),'restrictions':len(rest),'registered_nonproducer_subjects':len(registry),'exact_restriction_bindings':sum(x['binding_state']=='exact' for x in rest),'auxiliary_accounting':aux,'limitations':['No semantic certification','Does not establish complete review overlay or admission','Source-coordinate preservation checked against frozen base; original source hashes checked by separate capture']}
if __name__=='__main__':
 result=verify(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))

