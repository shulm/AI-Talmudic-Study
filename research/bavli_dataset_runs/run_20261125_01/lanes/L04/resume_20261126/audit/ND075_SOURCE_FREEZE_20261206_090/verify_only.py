import json,hashlib,importlib.util,sys
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
JP=Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
j=read(JP);assert sha(JP)=='24af75b6ce71ff0c5fa24507040899b0eff14b89427b195f0a81598735fc1735'
for x in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]:assert sha(x['path'])==x['sha256']
for n,h in read(D/'INITIAL_FREEZE.json')['sha256'].items():assert sha(D/n)==h
if (D/'FINAL_MANIFEST.json').exists():
 for n,h in read(D/'FINAL_MANIFEST.json')['files'].items():assert sha(D/n)==h
s=read(j['source']['path']);segments={}
for i,pg in enumerate(s['text']):
 for k,t in enumerate(pg):
  sid='seg_'+hashlib.sha256('|'.join(['Nedarim',s['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]
  segments[sid]=dict(id=sid,text=t)
sp=importlib.util.spec_from_file_location('pinned_validator',j['native_validator']['path']);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
m.HERE=Path(j['common_documents'][1]['path']).parent
p=read(D/'initial.native.json');contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
state=m.validate_apply(m.empty(),p,segments,contract)
initial_count=len(state['records'])
if (D/'additive.native.json').exists():state=m.validate_apply(state,read(D/'additive.native.json'),segments,contract)
active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
expected={(r['id'],l) for r in j['source_coordinate_manifest'] for l in j['required_layers']}
assert {(x['segment_id'],x['layer']) for x in state['coverage']}==expected
assert len(state['coverage'])==160
for r in active.values():
 c=r['content']
 if r['layer']=='attributions':assert c['scope'] in active and c['scope'] in r['links']
 if r['layer']=='positions':assert c['claim_id'] in r['links'] and (not c['question_id'] or c['question_id'] in r['links'])
 if r['layer']=='edges':assert c['source_id'] in r['links'] and c['target_id'] in r['links']
for c in state['coverage']:
 expected_ids={r['id'] for r in active.values() if (r['layer']==c['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 assert set(c['record_ids'])==expected_ids,(c['segment_id'],c['layer'])
print(json.dumps(dict(ok=True,mode='read-only validation; no init/submit/replay/canonical writes',initial_records=initial_count,total_records=len(state['records']),active_records=len(active),completed_core_cells=len(state['coverage']),core_segments=20,open_tails=state['open_tails'],checks=['pinned hashes','initial immutable hashes','native schema','typed FKs','exact original codepoint quotes','complete nonoverlapping primary partitions','coverage closure','scope closure','links closure','revision lineage','continuation endpoint types','open-tail equality'],qualification='Mechanical checks only, not scholarly certification'),indent=2))
