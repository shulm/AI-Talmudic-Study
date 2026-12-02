import json, pathlib, hashlib,sys,importlib.util,collections
sys.dont_write_bytecode=True
R=pathlib.Path('research/bavli_dataset_runs/run_20261125_01/review_lead_20261126').resolve(); O=R/'delegated139'; P=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_makkot'); W=pathlib.Path('F:/Sefaria_QA/worktrees/bavli-l04-production')
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def bind(p):return dict(path=str(p),sha256=sha(p))
snap=P/'snapshots/e333dd7cc2439e0580d6bb28174c5fe73d28f413663b508fdfbdbf2b5d6345fd.json'; rd=R/'delegated136/reading.json'; job=read(R/'jobs/bavli_makkot_delegated132.json'); s=read(snap); x=read(rd)
assert sha(snap)==snap.stem;assert sha(rd)=='70a0e6cd1078033a7cfdadf2ecae72b3d5d4f688f14b8cce15c7797a9d79b060'
checks=[]
for b in [job['source'],job['original_source_schema'],job['frozen_plan']]+job['common_documents']:assert sha(b['path'])==b['sha256'];checks.append(b)
ct=W/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json'; contract=read(ct)
for rel,h in contract['production_files'].items():assert sha(W/rel)==h
runner=W/'research/bavli_production_v1/runner.py';sys.path.insert(0,str(runner.parent));spec=importlib.util.spec_from_file_location('runner139',runner);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
j,segs=m.load(P);state=m.empty()
for h in s['proposals']:
 pp=P/'proposals'/f'{h}.json';assert sha(pp)==h;prev=state['proposals'];state=m.validate_apply(state,read(pp),segs,j);state['proposals']=prev+[h]
assert m.encoded(state)==m.encoded(s)
import jsonschema
jsonschema.Draft202012Validator(read(job['common_documents'][1]['path'])).validate(x)
inv=read(P/'source_inventory.json'); src=read(job['source']['path']); bi={v['id']:v for v in inv};br={v['ref']:v for v in inv}
for v in inv:assert src['text'][v['source_index'][0]][v['source_index'][1]]==v['text']
counts={}
for name,obj in [('reader',x),('producer',s)]:
 n=0
 for v in obj['records']:
  for e in v['evidence']:
   t=(bi.get(e['segment_id']) or br[e['segment_id']])['text'];assert t[e['start_char']:e['end_char']]==e['quote'];n+=1
 counts[name]=n
core=set(job['core_refs']); cr=[v for v in x['records'] if any(e['segment_id'] in core for e in v['evidence'])]
receipt={'artifact_kind':'exact_version_validation_receipt','snapshot':bind(snap),'reading':bind(rd),'neutral_job':bind(R/'jobs/bavli_makkot_delegated132.json'),'root_intake':bind(R/'MA136_READING_INTAKE_138.json'),'source_common_plan_bindings':checks,'run_contract':bind(ct),'production_commit_declared':contract['production_git_commit'],'production_files_hashes_verified':contract['production_files'],'runner':bind(runner),'readonly_prefix_replay':{'pass':True,'proposal_count':len(s['proposals']),'used_CURRENT':False,'snapshot_bytes_equal':True,'report':m.report(state,segs)},'exact_span_counts':counts,'inventory_original_segments_verified':len(inv),'reader_schema':'PASS','core_record_counts':dict(collections.Counter(v['layer'] for v in cr)),'chronology_limits':['Source and snapshot inspected before this full contract/runner replay validation. Replay completed before freezing semantic verdict.','Contract files verified against local contract; no independent remote commit authentication performed.','Earlier delegated020 validation receipt/audit script read to locate replay mechanics; explicitly nonblind comparator. Interrupted MA132 helper never opened.'],'inputs_preserved':True}
(O/'validation_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:receipt[k] for k in ['readonly_prefix_replay','exact_span_counts','core_record_counts']},ensure_ascii=False))
