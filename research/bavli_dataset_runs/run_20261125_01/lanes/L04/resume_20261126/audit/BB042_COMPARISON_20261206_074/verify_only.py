import sys
sys.dont_write_bytecode=True
import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent
P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/bava_batra/detached_20261206_042')
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20c_20261203')
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
N=P.parent.parent/'audit/BB_NEXT20_READINESS_20261203_060/NEUTRAL_JOB.json'
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def need(v,msg):
 if not v:raise AssertionError(msg)
def checkfiles(folder,name,expected):
 need(sha(folder/name)==expected,name)
 for f,h in read(folder/name)['files'].items():need(sha(folder/f)==h,f)
checkfiles(P,'DELIVERY_MANIFEST.json','74761c660f970c0322705019fffbfd2bf531d9a4db87d15d514611c70cb0fceb')
checkfiles(R,'terminal.manifest.json','8cc7d2ef6763010cc61248878186cfcc470f1cdcee66f8cbd3add48ba67fd6c5')
need(sha(N)=='09b62c152f40e7d40e349112e8f2514e874efcf326ee1e3e6e675fbbaabc7258','neutral manifest hash')
n=read(N)
for d in [n['source'],n['original_source_schema'],n['native_validator']]+n['common_documents']:need(sha(d['path'])==d['sha256'],d['path'])
spec=importlib.util.spec_from_file_location('native',n['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
def bound_read(p):
 need(Path(p)==native.HERE/'schema.json','unexpected native file access')
 return read(n['common_documents'][1]['path'])
native.read=bound_read
src=read(n['source']['path']);segs={}
for i,page in enumerate(src['text']):
 for j,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Bava Batra',src['versionTitle'],str(i),str(j)]).encode()).hexdigest()[:20]
  segs[sid]=dict(id=sid,ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{j+1}',source_index=[i,j],text=t)
for s in read(R/'source_scope.json')['segments']:
 need(segs[s['id']]['text']==s['text'],'source scope mismatch')
 need(hashlib.sha256(s['text'].encode()).hexdigest()==s['text_sha256'],'text hash')
p=read(P/'PROPOSAL_042.json');meta={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
need(meta['schema_sha256']==n['common_documents'][1]['sha256'],'schema binding')
need(meta['protocol_sha256']==n['common_documents'][0]['sha256'],'protocol binding')
need(meta['source_sha256']==n['source']['sha256'],'source binding')
auth=read(P/'AUTHORIZATION_042.json');bh=auth['base_snapshot_sha256'];basepath=J/'snapshots'/(bh+'.json');need(sha(basepath)==bh,'base hash');base=read(basepath)
need(len(base['proposals'])==41,'41 predecessor proposals');state=native.empty();prior=[]
for h in base['proposals']:
 path=J/'proposals'/(h+'.json');need(sha(path)==h,'prior proposal hash');state=native.validate_apply(state,read(path),segs,meta);prior.append(h);state['proposals']=prior.copy()
need(native.encoded(state)==basepath.read_bytes(),'full41 exact replay')
state=native.validate_apply(state,p,segs,meta);state['proposals']=prior+[sha(P/'PROPOSAL_042.json')]
need(native.encoded(state)==(P/'DETACHED_SNAPSHOT_042.json').read_bytes(),'candidate exact replay')
reader=native.empty()
for f in ['initial.native.json','selfaudit.additive.native.json','selfaudit.second.native.json']:reader=native.validate_apply(reader,read(R/f),segs,meta)
activeR=[x for x in reader['records'] if x['release_state']=='valid'];final=read(R/'final.standalone.native.json')
projected=[{k:v for k,v in x.items() if k not in ['review_state','release_state','ml_eligible','supersedes']} for x in activeR]
need(sorted(projected,key=lambda x:x['id'])==sorted(final['records'],key=lambda x:x['id']),'reader final projection')
native.validate_apply(native.empty(),final,segs,meta)
core={x['id'] for x in n['source_coordinate_manifest']};audits={}
for label,st,proposal in [('producer',state,p),('reader',reader,final)]:
 active={x['id']:x for x in st['records'] if x['release_state']=='valid'};prose=[];claimscope=[]
 for x in active.values():
  z=x['content'];deps=list(x['links'])
  if x['layer']=='attributions':
   scope=z['scope']
   if scope in active:
    need(active[scope]['layer'] in ['utterances','claims','positions'],'scope target type');deps.append(scope)
    if active[scope]['layer']=='claims':claimscope.append(x['id'])
   else:prose.append(x['id'])
  if x['layer']=='positions':
   need(active[z['claim_id']]['layer']=='claims','claim type');deps.append(z['claim_id'])
   if z['question_id']:need(active[z['question_id']]['layer']=='questions','question type');deps.append(z['question_id'])
  if x['layer']=='edges':deps += [z['source_id'],z['target_id']]
  need(all(y in active for y in deps),'active FK/link')
  if x['id'] in {v['id'] for v in proposal['records']}:need(set(deps)<=set(x['links']),'new typed links')
 cs=[c for c in proposal['coverage'] if c['segment_id'] in core];need(len(cs)==160,'160 cells')
 for c in cs:
  need(c['extraction_state']=='completed' and c['rationale'].strip(),'completed rationale')
  # Reconciliation uses two valid bookkeeping conventions; compare separately, not as semantic contradiction.
  if c['layer']=='reconciliation':
   expected={v['id'] for v in active.values() if any(e['segment_id']==c['segment_id'] for e in v['evidence'])} if label=='producer' else set()
  else:expected={v['id'] for v in active.values() if v['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in v['evidence'])}
  need(set(c['record_ids'])==expected,'bidirectional coverage closure '+label+str(c))
 audits[label]=dict(active_records=len(active),new_records=len(proposal['records']),core_cells=len(cs),zero_cells=[dict(ref=segs[c['segment_id']]['ref'],layer=c['layer']) for c in cs if not c['record_ids']],prose_scope_count=len(prose),claim_scope_ids=claimscope,open_tails=st['open_tails'],counts={l:sum(x['layer']==l for x in proposal['records']) for l in native.LAYERS})
need(audits['producer']['prose_scope_count']==419,'historical prose scope count');need(audits['producer']['claim_scope_ids']==['bb.r036.reopen_lemma.quoted_authority'],'schema-valid claim scope')
if (O/'CANONICAL_READONLY_GUARD.json').exists():
 for path,h in read(O/'CANONICAL_READONLY_GUARD.json').items():need(sha(path)==h,'canonical guard '+path)
if (O/'CELL_COMPARISON_160.json').exists():
 cells=read(O/'CELL_COMPARISON_160.json');need(len(cells)==160,'comparison matrix count');need({(c['segment_id'],c['layer']) for c in cells}=={(sid,l) for sid in core for l in native.LAYERS},'comparison matrix exact keys')
 pc={(c['segment_id'],c['layer']):c for c in p['coverage']};rc={(c['segment_id'],c['layer']):c for c in final['coverage']}
 for c in cells:
  key=(c['segment_id'],c['layer']);need(c['producer_record_ids']==pc[key]['record_ids'] and c['reader_record_ids']==rc[key]['record_ids'],'matrix record inventories')
  need(c['source_observation'] and c['layer_observation'],'matrix rationale')
if (O/'FREEZE.json').exists():
 for f,h in read(O/'FREEZE.json')['files'].items():need(sha(O/f)==h,'comparison freeze '+f)
 if (O/'CLAIM_CROSSWALK.json').exists():
  m=read(O/'CLAIM_CROSSWALK.json');need({x['id'] for x in p['records'] if x['layer']=='claims'}=={i for z in m for i in z['producer_claim_ids']},'all producer claims mapped');need({x['id'] for x in final['records'] if x['layer']=='claims'}=={i for z in m for i in z['reader_claim_ids']},'all reader claims mapped')
print(json.dumps(dict(status='PASS_READ_ONLY',producer_chain='41+candidate exact bytes',reader_chain='initial+two additives and standalone projection',audits=audits,canonical_writes=0,admission=False,ml_eligible=False),ensure_ascii=False,indent=2))
