"""Full native historical replay and detached candidate validation. Default is read-only.
--freeze writes immutable validation/freeze receipts once; --verify-only writes nothing.
"""
from author_075 import HERE,ROOT,JOB,BASE,r
from pathlib import Path
import sys,json,collections
def verify():
 contract=ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json'
 assert r.sha(contract.read_bytes())=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'
 rc=r.read(contract)
 pins={name:r.sha((ROOT/name).read_bytes()) for name in rc['production_files']}
 assert pins==rc['production_files']
 assert r.sha((HERE/'AUTHORIZATION_075.json').read_bytes())=='ec627dec03b319d723b52a44420c247130013c57c0fa4de497f3e400218ea59d'
 authority=r.read(HERE/'AUTHORIZATION_075.json')
 assert authority['dispatch_authorized'] and not authority['promotion_authorized']
 for name in ['capacity','neutral_job','verification']:
  entry=authority[name];assert r.sha(Path(entry['path']).read_bytes())==entry['sha256']
 j,ss=r.load(JOB); basebytes=(JOB/'snapshots'/f'{BASE}.json').read_bytes()
 assert r.sha(basebytes)==BASE
 base=json.loads(basebytes); assert len(base['proposals'])==76
 assert r.read(JOB/'OWNER.json')==dict(epoch=3,owner='L04/nedarim_resume_20261126')
 assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
 s=r.empty()
 for h in base['proposals']:
  raw=(JOB/'proposals'/f'{h}.json').read_bytes();assert r.sha(raw)==h
  prior=s['proposals'];s=r.validate_apply(s,json.loads(raw),ss,j);s['proposals']=prior+[h]
 assert r.encoded(s)==basebytes
 p=r.read(HERE/'proposal_075.json'); ph=r.sha((HERE/'proposal_075.json').read_bytes())
 candidate=r.validate_apply(s,p,ss,j);candidate['proposals']=base['proposals']+[ph]
 auth=r.read(HERE/'AUTHORIZATION_075.json');core={x['id'] for x in auth['core_coordinates']}
 for x in auth['core_coordinates']:
  assert all(ss[x['id']][k]==x[k] for k in ['ref','source_index','text_sha256'])
 assert len(p['coverage'])==160 and {(c['segment_id'],c['layer']) for c in p['coverage']}=={(sid,layer) for sid in core for layer in r.LAYERS}
 ids={x['id']:x for x in candidate['records']}; new={x['id']:x for x in p['records']}
 # All new records are scoped solely to the exact20; every evidence-bearing layer object is reverse-covered.
 assert all(e['segment_id'] in core for row in p['records'] for e in row['evidence'])
 cells={(c['segment_id'],c['layer']):c for c in p['coverage']}
 for row in p['records']:
  for ev in row['evidence']:assert row['id'] in cells[(ev['segment_id'],row['layer'])]['record_ids']
  if row['layer']=='attributions':
   scope=row['content']['scope'];assert scope in ids and ids[scope]['layer'] in ['utterances','claims']
   assert scope in row['links'] and ids[scope]['release_state']=='valid'
   assert {e['segment_id'] for e in ids[scope]['evidence']} <= {e['segment_id'] for e in row['evidence']}
   assert all(x.strip()==x and x and '\n' not in x and '<' not in x for x in row['content']['candidates'])
  if row['layer']=='positions':assert row['content']['claim_id'] in row['links']
  if row['layer']=='edges':assert all(row['content'][k] in row['links'] for k in ['source_id','target_id'])
 # No context reuse, supersession, or inherited modification in this exact new core.
 assert not any(x.get('supersedes') for x in p['records'])
 for old in base['records']:assert ids[old['id']]==old
 for cell in base['coverage']:assert next(x for x in candidate['coverage'] if (x['segment_id'],x['layer'])==(cell['segment_id'],cell['layer']))==cell
 assert candidate['open_tails']==['nd.r075.derivation.s']
 report=r.report(candidate,ss)
 assert set(report['completed_by_layer'].values())=={1165}
 assert set(report['next_unprocessed_by_layer'].values())=={'Nedarim 67b:6'}
 assert all(not x['ml_eligible'] for x in candidate['records'])
 policies=ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit'
 policyhash={str(x.relative_to(ROOT)):r.sha(x.read_bytes()) for x in [policies/'ND121_LOCAL_REVIEW_RESTRICTIONS.json',policies/'ND121_ENGINEERING_POLICY/ANSWER_SET_STATUS_001.json',policies/'ND121_ENGINEERING_POLICY/ANSWER_SET_STATUS_ND121_002.json']}
 active={rid:row for rid,row in ids.items() if row['release_state']=='valid'}
 for row in active.values():
  c=row['content'];deps=list(row['links'])
  if row['layer']=='attributions':
   assert c['scope'] in active and active[c['scope']]['layer'] in ['utterances','claims']
   deps.append(c['scope'])
  if row['layer']=='positions':deps += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
  if row['layer']=='edges':deps += [c['source_id'],c['target_id']]
  assert all(d in active for d in deps)
 for row in new.values():
  if row['layer']=='questions' and row['content']['answer_set_status']=='partial':
   assert any(x['layer']=='edges' and x['content']['relation']=='answer' and x['content']['target_id']==row['id'] for x in new.values())
 history={str(x.relative_to(ROOT)):r.sha(x.read_bytes()) for x in [HERE.parent/'detached_20261203_073/FREEZE_073.json',HERE.parent/'detached_20261203_073/FREEZE_074.json',HERE.parent/'detached_20261203_073/DISPOSITIONS_074.json',HERE.parent/'detached_20261203_073/ACTUALND074_RECEIPT.json']}
 result=dict(preserved_history_hashes=history,status='PASS_DETACHED_NOT_ADMITTED',base_snapshot_sha256=BASE,historical_native_replay_proposals=76,proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),new_records_by_layer=dict(collections.Counter(x['layer'] for x in p['records'])),core_segments=20,core_layer_cells=160,full_native_schema_replay_and_candidate=True,typed_foreign_keys=True,attribution_scope_closure=True,reverse_coverage=True,primary_partition=True,tail_exactness=True,unchanged_inherited_records_and_coverage=True,pinned_production_files=pins,preserved_policy_hashes=policyhash,report=report,limitations=['AI provisional source reading; no independent comparison or human certification.','Question inventory enum alone grants no choice-QA eligibility.','No canonical submission or publication authorized.'])
 return result
if __name__=='__main__':
 assert sys.argv[1:] in [[],['--verify-only'],['--freeze']]
 result=verify()
 if '--freeze' in sys.argv:
  from datetime import datetime,timezone
  r.immutable(HERE/'ORIGINAL_ATTEMPTS.json',r.encoded(dict(status='PRESERVED_INITIAL_ATTEMPT_HISTORY',proposal_file='proposal_075.json',initial_build_success=False,initial_native_validation_success=True,validation_failures=[],build_failures=[dict(file='author_075_initial_failed.py',failure="Quote uniqueness assertion at67a3: קיים אחד מהן למה לי occurs twice; explicit last-occurrence selection added. No proposal was emitted by failed build.")],semantic_revisions=[],note='Initial failed authoring script preserved. No source-reader or comparator output accessed. Pre-build editing is not independent review.',admission=False)))
  r.immutable(HERE/'VALIDATION_075.json',r.encoded(result))
  files={p.name:r.sha(p.read_bytes()) for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='FREEZE_075.json'}
  r.immutable(HERE/'FREEZE_075.json',r.encoded(dict(status='FROZEN_DETACHED_PRODUCER_READING',agent='/root/nd075_writer',actual_start_utc='2026-12-06 19:05:19 UTC',frozen_at_utc=datetime.now(timezone.utc).isoformat(),base_snapshot_sha256=BASE,proposal_file='proposal_075.json',proposal_sha256=result['proposal_sha256'],candidate_snapshot_sha256=result['candidate_snapshot_sha256'],files=files,verification_command='python -X utf8 '+str((HERE/'verify_075.py').relative_to(ROOT))+' --verify-only',canonical_writes=False,admission=False,ml_eligible=False,reader_or_comparator_material_accessed=False)))
 else:
  if (HERE/'FREEZE_075.json').exists():
   frozen=r.read(HERE/'FREEZE_075.json')
   assert all(r.sha((HERE/n).read_bytes())==h for n,h in frozen['files'].items())
   assert r.encoded(result)==(HERE/'VALIDATION_075.json').read_bytes()
 print(json.dumps(result,ensure_ascii=False))
