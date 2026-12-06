"""Read-only verification. No production job, submit, write, cache or manifest discovery."""
import sys
sys.dont_write_bytecode=True
import json, hashlib, importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent
N=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261203_060/NEUTRAL_JOB.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
n=read(N);assert sha(N.read_bytes())=='09b62c152f40e7d40e349112e8f2514e874efcf326ee1e3e6e675fbbaabc7258'
for d in [n['source'],n['original_source_schema'],n['native_validator']]+n['common_documents']:assert sha(Path(d['path']).read_bytes())==d['sha256']
spec=importlib.util.spec_from_file_location('native_readonly',n['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
# Redirect only the native schema read to the identical pinned common schema, avoiding unlisted sibling files.
original_read=native.read
def bound_read(path):
 assert Path(path)==native.HERE/'schema.json', 'unexpected native read'
 return read(n['common_documents'][1]['path'])
native.read=bound_read
scope=read(O/'source_scope.json');src=read(n['source']['path']);segs={s['id']:s for s in scope['segments']}
for s in segs.values():
 i,j=s['source_index'];assert src['text'][i][j]==s['text'];assert sha(s['text'].encode())==s['text_sha256']
p=read(O/'initial.native.json');j={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
freeze=read(O/'initial.freeze.json');assert sha((O/'initial.native.json').read_bytes())==freeze['initial_sha256']
state=native.validate_apply(native.empty(),p,segs,j)
results=[dict(artifact='initial.native.json',sha256=sha((O/'initial.native.json').read_bytes()),native_pass=True)]
if (O/'selfaudit.additive.native.json').exists():
 a=read(O/'selfaudit.additive.native.json');state=native.validate_apply(state,a,segs,j)
 results.append(dict(artifact='selfaudit.additive.native.json',sha256=sha((O/'selfaudit.additive.native.json').read_bytes()),native_pass=True))
if (O/'selfaudit.second.native.json').exists():
 a=read(O/'selfaudit.second.native.json');state=native.validate_apply(state,a,segs,j)
 results.append(dict(artifact='selfaudit.second.native.json',sha256=sha((O/'selfaudit.second.native.json').read_bytes()),native_pass=True))
active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
for r in active.values():
 c=r['content']
 if r['layer']=='attributions':assert c['scope'] in active and active[c['scope']]['layer'] in ['utterances','claims','positions']
 if r['layer']=='positions':assert c['claim_id'] in r['links'];assert not c['question_id'] or c['question_id'] in r['links']
 if r['layer']=='edges':assert {c['source_id'],c['target_id']}<=set(r['links'])
cores={s['id'] for s in segs.values() if s['ref'] in n['core_refs']}
for layer in n['required_layers']:
 cs=[c for c in state['coverage'] if c['layer']==layer and c['segment_id'] in cores]
 assert len(cs)==20 and all(c['extraction_state']=='completed' and c['rationale'].strip() for c in cs)
for c in state['coverage']:
 if c['layer']=='reconciliation':continue
 expected={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 assert set(c['record_ids'])==expected, 'coverage closure'
if (O/'final.standalone.native.json').exists():
 final=read(O/'final.standalone.native.json');expected=[{k:v for k,v in r.items() if k not in ['review_state','release_state','ml_eligible','supersedes']} for r in active.values()]
 assert sorted(final['records'],key=lambda r:r['id'])==sorted(expected,key=lambda r:r['id'])
 native.validate_apply(native.empty(),final,segs,j)
if (O/'terminal.manifest.json').exists():
 for filename,h in read(O/'terminal.manifest.json')['files'].items():assert sha((O/filename).read_bytes())==h,filename
print(json.dumps(dict(pass_all=True,results=results,active_records=len(active),core_cells=160,context_cells=8,by_layer={l:sum(r['layer']==l for r in active.values()) for l in n['required_layers']},checks=['source/schema/tool hashes','native schema','exact Unicode quotes/offsets','unique immutable IDs and revision dependencies','typed FK/link closure','attribution scope closure','exact evidence-to-coverage closure','structure partitions','open-tail equality','160 core cells plus 8 context cells'],limitations=['No scholarly certification','No producer comparison','No statistical accuracy estimate','No canonical job accessed']),ensure_ascii=False,indent=2))
