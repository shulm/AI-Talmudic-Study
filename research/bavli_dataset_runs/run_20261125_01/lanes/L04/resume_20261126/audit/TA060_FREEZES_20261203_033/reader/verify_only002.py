import pathlib,json,hashlib,sys,types
OUT=pathlib.Path(__file__).resolve().parent
JP=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261203_018/NEUTRAL_JOB.json')
def h(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def verify():
 assert h(JP)=='9a6ef09be2896df3c5e8d41f2cd2e527c92869be47327faccc73e253408f7001'
 j=read(JP)
 for x in j['common_documents']+[j['native_validator'],j['source'],j['original_source_schema']]: assert h(x['path'])==x['sha256'],x['path']
 for n,v in read(OUT/'FREEZE.initial.json')['files'].items(): assert h(OUT/n)==v,n
 # Compile exact pinned native runner in memory, avoiding import bytecode or production job reads.
 m=types.ModuleType('neutral_native_runner');m.__file__=j['native_validator']['path']
 exec(compile(pathlib.Path(m.__file__).read_bytes(),m.__file__,'exec'),m.__dict__)
 # Native validate_apply consults HERE/schema.json: redirect only this path to the permitted pinned common schema.
 m.HERE=pathlib.Path(j['common_documents'][1]['path']).parent
 d=read(j['source']['path']);segments={}
 for i,page in enumerate(d['text']):
  for k,t in enumerate(page):
   sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20]
   segments[sid]=dict(id=sid,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest(),source_index=[i,k])
 for x in j['source_coordinate_manifest']:
  assert all(segments[x['id']][k]==v for k,v in x.items())
 p=read(OUT/'READING.initial.json');s=m.validate_apply(m.empty(),p,segments,p)
 out=dict(initial_native_validate_apply='PASS',initial_records=len(s['records']))
 if (OUT/'ERRATA.001.json').exists():
  for n,v in read(OUT/'FREEZE.final.json')['files'].items(): assert h(OUT/n)==v,n
  e=read(OUT/'ERRATA.001.json');s=m.validate_apply(s,e,segments,p);out['additive_native_validate_apply']='PASS'
 for n,v in read(OUT/'FREEZE.final002.json')['files'].items(): assert h(OUT/n)==v,n
 e2=read(OUT/'ERRATA.002.json');s=m.validate_apply(s,e2,segments,p);out['additive002_native_validate_apply']='PASS'
 active={r['id']:r for r in s['records'] if r['release_state']=='valid'}
 assert len(s['coverage'])==160
 core={r['id'] for r in j['source_coordinate_manifest']}
 assert {(c['segment_id'],c['layer']) for c in s['coverage']}=={(sid,l) for sid in core for l in j['required_layers']}
 for c in s['coverage']:
  assert c['extraction_state']=='completed'
  if c['layer']!='reconciliation':
   expected={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
   assert set(c['record_ids'])==expected,('coverage closure',c['segment_id'],c['layer'])
 for r in active.values():
  c=r['content']
  if r['layer']=='attributions':assert c['scope'] in active,('attribution scope',r['id'])
  if r['layer']=='positions':assert c['claim_id'] in r['links'];assert not c['question_id'] or c['question_id'] in r['links']
  if r['layer']=='edges':assert {c['source_id'],c['target_id']}<=set(r['links'])
  if r['layer']=='claims':assert c['scope'] in [segments[e['segment_id']]['ref'] for e in r['evidence']]
 out.update(core_segments=20,core_cells=160,active_records=len(active),active_by_layer={l:sum(r['layer']==l for r in active.values()) for l in j['required_layers']},completed_core_by_layer={l:sum(c['layer']==l for c in s['coverage']) for l in j['required_layers']},core_claims=sum(r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence']) for r in active.values()),state_sha256=hashlib.sha256(m.encoded(s)).hexdigest(),verify_only=True,canonical_writes=False,ml_eligible=False)
 return out
if __name__=='__main__': print(json.dumps(verify(),sort_keys=True,indent=2))
