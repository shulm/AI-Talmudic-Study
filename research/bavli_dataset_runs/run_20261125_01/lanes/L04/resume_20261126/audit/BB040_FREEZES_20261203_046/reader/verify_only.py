"""Read-only reproducible native validate_apply plus strengthened closure checks.
No production job is initialized, loaded or submitted. No output is written.
"""
from pathlib import Path
import sys,json,hashlib,importlib.util,collections
OUT=Path(__file__).parent
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
ex=read(OUT/'exposure_initial.json')
for f in ex['permitted_files']: assert sha(Path(f['path']).read_bytes())==f['sha256'],f['path']
j=read(ex['permitted_files'][0]['path'])
source=read(j['source']['path'])
packet=read(OUT/'bounded_source_packet.json')
segments={r['id']:r for r in packet['core']+packet['fully_reviewed_context']+packet['boundary_only_context']}
for row in segments.values():
 i,k=row['source_index']; assert source['text'][i][k]==row['text']; assert sha(row['text'].encode())==row['text_sha256']
spec=importlib.util.spec_from_file_location('pinned_native_runner',j['native_validator']['path'])
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
# Redirect only schema lookup to the already permitted identical common schema.
runner.HERE=Path(j['common_documents'][1]['path']).parent
initial=read(OUT/'independent_initial.json')
contract={k:initial[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
state=runner.validate_apply(runner.empty(),initial,segments,contract)
stages=[dict(name='independent_initial.json',native_validate_apply=True,sha256=sha((OUT/'independent_initial.json').read_bytes()),records=len(state['records']))]
if '--initial-only' not in sys.argv:
 delta=read(OUT/'self_audit_addendum.json')
 state=runner.validate_apply(state,delta,segments,contract)
 stages.append(dict(name='self_audit_addendum.json',native_validate_apply=True,sha256=sha((OUT/'self_audit_addendum.json').read_bytes()),records=len(state['records'])))
active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
core={r['id'] for r in packet['core']}
coverage={(c['segment_id'],c['layer']):c for c in state['coverage']}
assert len(coverage)==160
assert set(coverage)=={(sid,l) for sid in core for l in runner.LAYERS}
checks=collections.Counter()
for rid,r in active.items():
 for e in r['evidence']:
  if e['segment_id'] in core:
   assert rid in coverage[e['segment_id'],r['layer']]['record_ids'],('reverse_coverage',rid)
  checks['evidence_quotes_checked']+=1
 c=r['content']; scope=c.get('scope')
 if r['layer'] in ['claims','attributions']:
  assert scope in active,('scope',rid)
  assert scope in r['links'],('scope_link',rid)
  if r['layer']=='claims': assert active[scope]['layer']=='structure'
  else: assert active[scope]['layer'] in ['utterances','claims','positions']
  checks['typed_scopes_checked']+=1
 if r['layer']=='positions':
  assert c['claim_id'] in r['links']
  if c['question_id']: assert c['question_id'] in r['links']
  checks['position_fks_checked']+=1
 if r['layer']=='edges':
  assert c['source_id'] in r['links'] and c['target_id'] in r['links']
  checks['edge_fks_checked']+=1
for (sid,layer),c in coverage.items():
 assert c['extraction_state']=='completed'
 assert len(c['record_ids'])==len(set(c['record_ids']))
 if layer!='reconciliation':
  expected={rid for rid,r in active.items() if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])}
  assert set(c['record_ids'])==expected,('exact_coverage',sid,layer)
 if not c['record_ids']: assert len(c['rationale'])>100
 checks['core_cells_checked']+=1
for name,h in read(OUT/'INITIAL_FREEZE_RECEIPT.json')['files'].items(): assert sha((OUT/name).read_bytes())==h,('initial_immutability',name)
print(json.dumps(dict(result='PASS',stages=stages,checks=dict(checks),core_segments=20,core_cells=160,context_extra_credit=0,active_records=len(active),superseded_records=len(state['records'])-len(active),active_by_layer=dict(collections.Counter(r['layer'] for r in active.values())),zero_cells=[dict(segment_id=sid,layer=l,rationale=c['rationale']) for (sid,l),c in coverage.items() if not c['record_ids']],open_tails=state['open_tails'],state_sha256=sha(runner.encoded(state)),production_job_access=False,production_submission=False,ml_eligible=False,scholarly_certification=False),ensure_ascii=False,indent=2))
