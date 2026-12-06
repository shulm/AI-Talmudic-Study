import json, hashlib, importlib.util,sys,traceback
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).parent
J=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261203_027/NEUTRAL_JOB.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def rd(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def immutable(n,x):
 b=enc(x);p=O/n
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
j=rd(J)
for x in [j['source'],j['original_source_schema'],j['native_validator']]+j['common_documents']:assert sha(Path(x['path']).read_bytes())==x['sha256']
for n,h in rd(O/'FREEZE.initial.json')['files'].items():assert sha((O/n).read_bytes())==h
spec=importlib.util.spec_from_file_location('pinned_native_runner',j['native_validator']['path']);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
# validate_apply reads schema from HERE; route exclusively to authorized identical common schema.
r.HERE=Path(j['common_documents'][1]['path']).parent
scope=rd(O/'SOURCE_SCOPE.initial.json');segments={x['id']:x for x in scope['core']}
source=rd(j['source']['path'])
for x in segments.values():assert x['text']==source['text'][x['source_index'][0]][x['source_index'][1]]
p=rd(O/'READING.initial.json')
checks={}
try:
 s=r.validate_apply(r.empty(),p,segments,p)
 checks['native_validate_apply_initial']=True
 if (O/'ERRATA.additive.json').exists():s=r.validate_apply(s,rd(O/'ERRATA.additive.json'),segments,p)
 rs={x['id']:x for x in s['records'] if x['release_state']=='valid'}
 cs={(x['segment_id'],x['layer']):x for x in s['coverage']}
 assert len(cs)==160
 for rid,x in rs.items():
  for e in x['evidence']:
   assert rid in cs[(e['segment_id'],x['layer'])]['record_ids'],('reverse coverage',rid)
  for link in x['links']:assert link in rs
  c=x['content']
  if x['layer']=='attributions':
   assert c['scope'] in rs and rs[c['scope']]['layer'] in ['claims','questions','utterances','positions']
   assert c['scope'] in x['links']
  if x['layer']=='claims':assert any(rs[z]['layer']=='utterances' for z in x['links'])
  if x['layer']=='positions':
   assert rs[c['claim_id']]['layer']=='claims' and c['claim_id'] in x['links']
   if c['question_id']:assert rs[c['question_id']]['layer']=='questions' and c['question_id'] in x['links']
  if x['layer']=='edges':assert c['source_id'] in x['links'] and c['target_id'] in x['links']
 checks.update(typed_fk=True,scope_closure=True,link_closure=True,reverse_coverage=True,exact_core_matrix=True,partitions=True,open_tails=True,continuation_endpoint_types=True)
 s2=r.validate_apply(r.empty(),p,segments,p)
 if (O/'ERRATA.additive.json').exists():s2=r.validate_apply(s2,rd(O/'ERRATA.additive.json'),segments,p)
 assert enc(s)==enc(s2)
 checks['deterministic_rerun']=True
 receipt=dict(checks=checks,active_records=len(rs),all_records=len(s['records']),core_segments=20,core_cells=160,context_credit=0,state_sha256=sha(enc(s)),initial_sha256=sha((O/'READING.initial.json').read_bytes()),errata_sha256=sha((O/'ERRATA.additive.json').read_bytes()) if (O/'ERRATA.additive.json').exists() else None,native_runner_sha256=j['native_validator']['sha256'],limits=['Mechanical integrity is not scholarly completeness or human certification.','No producer comparison; no production job opened or submitted.'])
 immutable('VALIDATION.final.json' if receipt['errata_sha256'] else 'VALIDATION.initial.json',receipt)
 if receipt['errata_sha256']:immutable('STATE.final.json',s)
 print(json.dumps(receipt))
except Exception:
 error=traceback.format_exc();b=error.encode();(O/('FAILURE.'+sha(b)+'.txt')).write_bytes(b);raise
