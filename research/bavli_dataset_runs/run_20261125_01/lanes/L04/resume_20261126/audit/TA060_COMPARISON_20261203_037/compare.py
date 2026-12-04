from pathlib import Path
import json,hashlib,types,datetime,sys
OUT=Path(__file__).resolve().parent
P=Path("C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261203_060")
R=Path("F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20b_20261203")
JOB=Path("F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit")
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(n,d):
 data=json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
 if '--verify-only' in sys.argv:assert (OUT/n).read_text(encoding='utf-8')==data,n
 else:(OUT/n).write_text(data,encoding='utf-8')
a=read(P/"AUTHORIZATION_028.json");j=read(a["neutral_job"]["path"])
pins={}
for directory,manifest,key in [(P,"PACKAGE_MANIFEST.json","files"),(R,"RECEIPT.final.json","artifacts")]:
 for n,h in read(directory/manifest)[key].items():
  assert sha(directory/n)==h,(directory,n)
  pins[str(directory/n)]=h
for x in j['common_documents']+[j['native_validator'],j['source'],j['original_source_schema']]:
 assert sha(x['path'])==x['sha256'];pins[x['path']]=x['sha256']
m=types.ModuleType('native');m.__file__=j['native_validator']['path'];exec(compile(Path(m.__file__).read_bytes(),m.__file__,'exec'),m.__dict__)
m.HERE=Path(j['common_documents'][1]['path']).parent
source=read(j['source']['path']);ss={}
for i,page in enumerate(source['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20]
  ss[sid]=dict(id=sid,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest(),source_index=[i,k])
ix={s['ref']:s for s in ss.values()}
for c in j['source_coordinate_manifest']: assert all(ss[c['id']][k]==v for k,v in c.items())
base=read(JOB/'snapshots'/(a['base_snapshot_sha256']+'.json'))
job=read(JOB/'JOB.json')
assert read(JOB/'CURRENT.json')['snapshot_sha256']==a['base_snapshot_sha256']
assert read(JOB/'OWNER.json')==a['owner']
before=sha(JOB/'CURRENT.json');history=m.empty()
for h in base['proposals']:
 path=JOB/'proposals'/(h+'.json');assert sha(path)==h
 prior=history['proposals'];history=m.validate_apply(history,read(path),ss,job);history['proposals']=prior+[h]
assert len(base['proposals'])==61
assert m.encoded(history)==m.encoded(base)
pp=read(P/'proposal.json');candidate=m.validate_apply(base,pp,ss,job);candidate['proposals']=base['proposals']+[sha(P/'proposal.json')]
assert m.encoded(candidate)==(P/'detached_snapshot.json').read_bytes()
assert set(m.report(base,ss)['completed_by_layer'].values())=={741}
assert set(m.report(candidate,ss)['completed_by_layer'].values())=={761}
initial=read(R/'READING.initial.json');ri=m.validate_apply(m.empty(),initial,ss,initial)
r1=m.validate_apply(ri,read(R/'ERRATA.001.json'),ss,initial)
rf=m.validate_apply(r1,read(R/'ERRATA.002.json'),ss,initial)
assert hashlib.sha256(m.encoded(rf)).hexdigest()==read(R/'RECEIPT.final.json')['validation_state_sha256']
core={x['id'] for x in j['source_coordinate_manifest']};layers=j['required_layers']
def active(s):return {r['id']:r for r in s['records'] if r['release_state']=='valid'}
pa,ia,ra=active(candidate),active(ri),active(rf)
ba=active(base)
checks={}
scope_exceptions=[]
for name,state,recs,cov in [('producer',candidate,pa,pp['coverage']),('initial',ri,ia,ri['coverage']),('effective',rf,ra,rf['coverage'])]:
 assert {(c['segment_id'],c['layer']) for c in cov}=={(sid,l) for sid in core for l in layers}
 for c in cov:
  assert c['extraction_state']=='completed'
  expected={r['id'] for r in recs.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
  if c['layer']!='reconciliation':assert set(c['record_ids'])==expected,(name,c)
  assert c['rationale'].strip()
 for r in recs.values():
  c=r['content'];l=r['layer']
  if l=='attributions' and not (c['scope'] in recs and c['scope'] in r['links']): scope_exceptions.append(dict(side=name,id=r['id'],scope=c['scope'],in_active=c['scope'] in recs,in_links=c['scope'] in r['links'],inherited=r['id'] in ba))
  if l=='positions': assert c['claim_id'] in recs and recs[c['claim_id']]['layer']=='claims' and c['claim_id'] in r['links'];assert not c['question_id'] or recs[c['question_id']]['layer']=='questions' and c['question_id'] in r['links']
  if l=='edges': assert {c['source_id'],c['target_id']}<=set(r['links'])
 checks[name]=dict(native='PASS',reverse_coverage='PASS',typed_foreign_keys='PASS',full_history_linked_scope='EXCEPTIONS_ENUMERATED' if any(e['side']==name for e in scope_exceptions) else 'PASS',cells=len(cov),active_records=len(recs))
assert sha(JOB/'CURRENT.json')==before
# Exact current proposal plus inherited records named by core coverage, and their transitive links.
strict_ids={r['id'] for r in pp['records']}|{rid for c in pp['coverage'] for rid in c['record_ids']}
queue=list(strict_ids)
while queue:
 rid=queue.pop()
 for linked in pa[rid]['links']:
  if linked not in strict_ids:strict_ids.add(linked);queue.append(linked)
assert not [e for e in scope_exceptions if e['id'] in strict_ids]
for rid in strict_ids:
 rec=pa[rid];c=rec['content']
 if rec['layer']=='attributions':assert c['scope'] in pa and c['scope'] in rec['links']
 if rec['layer']=='edges' and c['relation']=='continuation':assert pa[c['source_id']]['layer']==pa[c['target_id']]['layer']=='structure'
checks['producer']['exact060_and_core_dependency_linked_scope']='PASS'
checks['producer']['strict_dependency_records']=len(strict_ids)
checks['producer']['inherited_outside_dependency_scope_exceptions']=len(scope_exceptions)
write('STRICT_SCOPE_IDS.json',sorted(strict_ids))
matrix=[]
for item in j['source_coordinate_manifest']:
 for l in layers:
  cell=dict(ref=item['ref'],segment_id=item['id'],layer=l)
  for name,recs,cov in [('producer',pa,pp['coverage']),('reader_initial',ia,ri['coverage']),('reader_effective',ra,rf['coverage'])]:
   c=next(c for c in cov if c['segment_id']==item['id'] and c['layer']==l)
   cell[name]=dict(record_ids=c['record_ids'],rationale=c['rationale'],extraction_result=c['extraction_result'],record_hashes={rid:hashlib.sha256(m.encoded(recs[rid])).hexdigest() for rid in c['record_ids']})
  cell['producer_reused_inherited_ids']=[rid for rid in cell['producer']['record_ids'] if rid in ba]
  matrix.append(cell)
write('MATRIX.bindings.json',matrix)
write('SCOPE_EXCEPTIONS.json',scope_exceptions)
write('INTEGRITY.json',dict(actual_utc=read(OUT/'INTEGRITY.json')['actual_utc'] if '--verify-only' in sys.argv else datetime.datetime.now(datetime.timezone.utc).isoformat(),pins=pins,checks=checks,base_proposals_replayed=61,candidate_sha256=sha(P/'detached_snapshot.json'),canonical_completed_each_pass=741,candidate_completed_each_pass=761,canonical_pointer_unchanged=before==sha(JOB/'CURRENT.json'),reader_initial_records=len(ia),reader_effective_records=len(ra),context_coverage=0,ml_eligible=False))
# Readable record views preserve exact evidence and all semantic content.
for name,recs in [('producer',pa),('initial',ia),('effective',ra)]:
 lines=[]
 for item in j['source_coordinate_manifest']:
  lines.append('\n### '+item['ref']+' '+ss[item['id']]['text'])
  for l in layers:
   lines.append('LAYER '+l)
   for r in recs.values():
    if r['layer']==l and any(e['segment_id']==item['id'] for e in r['evidence']): lines.append(r['id']+' '+json.dumps(r['content'],ensure_ascii=False)+' UNC '+json.dumps(r['uncertainty'],ensure_ascii=False))
 if '--verify-only' not in sys.argv:(OUT/(name+'.view.txt')).write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(checks))
