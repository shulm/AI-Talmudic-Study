import sys, json, pathlib, hashlib, importlib.util, datetime, collections
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent
J=pathlib.Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261203_053/NEUTRAL_JOB.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def need(x,m):
 if not x:raise AssertionError(m)
def run(files, return_state=False):
 j=read(J);need(sha(J.read_bytes())=='978b756034c57494125d8c8b64776636b140f000eec1e918a8a15b0bc994516d','neutral hash')
 for item in j['common_documents']+[j['native_validator'],j['source'],j['original_source_schema']]:need(sha(pathlib.Path(item['path']).read_bytes())==item['sha256'],'input hash '+item['path'])
 src=read(j['source']['path']);segments={}
 for row in j['source_coordinate_manifest']:
  text=src['text'][row['source_index'][0]][row['source_index'][1]];need(sha(text.encode())==row['text_sha256'],'segment hash');segments[row['id']]=dict(row,text=text)
 spec=importlib.util.spec_from_file_location('pinned_native',j['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
 # Native validate_apply reads only schema through HERE. Bind it to the byte-identical permitted common schema directory.
 native.HERE=pathlib.Path(j['common_documents'][1]['path']).parent
 state=native.empty();proposals=[]
 for name in files:
  p=read(O/name);contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
  state=native.validate_apply(state,p,segments,contract);proposals.append(dict(file=name,sha256=sha((O/name).read_bytes())))
 active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
 covered={(c['segment_id'],c['layer']):c for c in state['coverage']};need(len(covered)==160,'160 unique cells')
 need(set(covered)=={(sid,l) for sid in segments for l in native.LAYERS},'exact scope')
 for (sid,l),cell in covered.items():
  need(cell['extraction_state']=='completed','incomplete cell');need(len(cell['rationale'])>120,'insubstantial rationale')
  expected={r['id'] for r in active.values() if r['layer']==l and any(e['segment_id']==sid for e in r['evidence'])}
  need(set(cell['record_ids'])==expected,'reverse coverage closure '+sid+' '+l)
 for rid,r in active.items():
  c=r['content'];layer=r['layer'];scope={e['segment_id'] for e in r['evidence']}
  if layer=='attributions':
   need(c['scope'] in active,'attribution scoped FK');need(active[c['scope']]['layer'] in ['claims','utterances','questions','positions'],'attribution FK type');need(c['scope'] in r['links'],'attribution link closure');need(scope & {e['segment_id'] for e in active[c['scope']]['evidence']},'attribution evidence scope')
  if layer=='positions':
   need(c['claim_id'] in r['links'],'position claim link closure');need(scope & {e['segment_id'] for e in active[c['claim_id']]['evidence']},'position claim scope')
   if c['question_id']:need(c['question_id'] in r['links'],'position question link closure')
  if layer=='edges':
   need(set([c['source_id'],c['target_id']])<=set(r['links']),'edge link closure');need(scope & {e['segment_id'] for k in ['source_id','target_id'] for e in active[c[k]]['evidence']},'edge relation scope')
  need(all(x in active for x in r['links']),'active dependency closure')
  for e in r['evidence']:need(e['segment_id'] in segments,'context cannot count in graph')
 need(not state['open_tails'],'unexpected open structure tails')
 need(len(active)==len(set(active)),'unique IDs')
 if (O/'FINAL_GRAPH.json').exists() and files==['INITIAL_READING.json','ADDITIVE_SELF_AUDIT.json']:
  need(read(O/'FINAL_GRAPH.json')==state,'frozen final graph differs from read-only native replay')
 if return_state:return state
 if (O/'FINAL_MANIFEST.json').exists():
  manifest=read(O/'FINAL_MANIFEST.json')
  for n,h in manifest['files'].items():need(sha((O/n).read_bytes())==h,'frozen file changed '+n)
 return dict(status='PASS',verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),proposals=proposals,native_validate_apply=True,typed_attribution_scopes=True,position_and_edge_typed_FKs=True,link_dependency_and_reverse_coverage_closure=True,exact_original_evidence_and_structure_partition=True,core_segments=20,completed_core_cells=160,active_records=len(active),records_by_layer=dict(collections.Counter(r['layer'] for r in active.values())),zero_cells_by_layer=dict(collections.Counter(c['layer'] for c in state['coverage'] if not c['record_ids'])),context_credit=0,unreviewed=True,ml_eligible=False,production_access=False)
if __name__=='__main__':
 files=sys.argv[1:] or ['INITIAL_READING.json']+(['ADDITIVE_SELF_AUDIT.json'] if (O/'ADDITIVE_SELF_AUDIT.json').exists() else [])
 try:print(json.dumps(run(files),ensure_ascii=False,indent=2))
 except Exception as e:
  print(json.dumps(dict(status='FAIL',exception_type=type(e).__name__,message=str(e)),ensure_ascii=False));sys.exit(1)
