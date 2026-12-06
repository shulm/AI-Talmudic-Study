"""Read-only full74+073+074 verification. --freeze creates new immutable receipts only."""
from repair_074 import HERE,ROOT,JOB,BASE,PARENT,START,PINS,SPECS,inputs,dependencies,r
import verify_073
import json,sys,collections
from datetime import datetime,timezone
def verify():
 previous=verify_073.verify();assert previous['candidate_snapshot_sha256']==PARENT
 original=r.read(HERE/'FREEZE_073.json');assert all(r.sha((HERE/n).read_bytes())==h for n,h in original['files'].items())
 j,ss,parent=inputs();p=r.read(HERE/'proposal_074.json');ph=r.sha((HERE/'proposal_074.json').read_bytes())
 candidate=r.validate_apply(parent,p,ss,j);candidate['proposals']=parent['proposals']+[ph]
 second=r.validate_apply(parent,p,ss,j);second['proposals']=parent['proposals']+[ph]
 assert r.encoded(second)==r.encoded(candidate)
 assert len(parent['proposals'])==75 and len(candidate['proposals'])==76
 assert len(p['records'])==9 and len(p['coverage'])==24
 old={x['id']:x for x in parent['records']};allrows={x['id']:x for x in candidate['records']};active={k:v for k,v in allrows.items() if v['release_state']=='valid'}
 d=r.read(HERE/'DISPOSITIONS_074.json');mapping=d['replacement_map']
 assert len(mapping)==4
 for rid,row in old.items():
  if rid in mapping:assert allrows[rid]==dict(row,release_state='superseded')
  else:assert allrows[rid]==row
 for row in active.values():
  assert all(dep in active for dep in dependencies(row))
  if row['layer']=='attributions':assert active[row['content']['scope']]['layer'] in ['utterances','claims']
 cells={(c['segment_id'],c['layer']):c for c in candidate['coverage']}
 for row in p['records']:
  for e in row['evidence']:
   assert row['id'] in cells[e['segment_id'],row['layer']]['record_ids']
   assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
  if row['layer']=='attributions':
   scope=active[row['content']['scope']]
   assert scope['id'] in row['links']
   assert {e['segment_id'] for e in scope['evidence']} <= {e['segment_id'] for e in row['evidence']}
 for o in d['occurrences']:
  a=active[o['attribution_id']];pos=active[o['position_id']]
  assert a['content']['role']=='position_holder' and a['content']['candidates']==[o['holder']]
  assert a['content']['scope']==pos['content']['claim_id']==o['claim_id']
  assert pos['content']['holder_candidates']==[o['holder']]
  assert pos['evidence']==a['evidence'] and pos['evidence'][0]['quote']==o['quote']
  assert active[o['narrator_utterance']]==old[o['narrator_utterance']]
  assert active[o['narrator_attribution']]==old[o['narrator_attribution']]
  assert active[o['narrator_attribution']]['content']['role']=='anonymous'
 assert active['nd.r074.case.ruling.c']['links']==['nd.r073.case.u','nd.r073.case.c']
 core={x['id'] for x in r.read(HERE/'AUTHORIZATION_040.json')['core_coordinates']}
 exactcells=[cells[sid,layer] for sid in core for layer in r.LAYERS]
 assert len(exactcells)==160 and all(x['extraction_state']=='completed' and x['rationale'].strip() for x in exactcells)
 for cell in exactcells:
  assert all(rid in active for rid in cell['record_ids'])
  if not cell['record_ids']:assert cell['extraction_result']=='none_found_after_pass'
 for row in active.values():
  for e in row['evidence']:
   if e['segment_id'] in core:assert row['id'] in cells[e['segment_id'],row['layer']]['record_ids']
 assert {x['id'] for x in d['dispositions']}=={'F0'+str(i) for i in range(1,10)}
 assert candidate['open_tails']==parent['open_tails']==[]
 report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={1145}
 assert set(report['next_unprocessed_by_layer'].values())=={'Nedarim 66b:2'}
 assert all(not row['ml_eligible'] for row in candidate['records'])
 assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
 return dict(status='PASS_F01_BOUNDED_REPAIR_PENDING_COMPARATOR_RECHECK',base_snapshot_sha256=BASE,parent_candidate_sha256=PARENT,proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),native_historical_proposals=74,native_ordered_detached_proposals=2,new_records_by_layer=dict(collections.Counter(x['layer'] for x in p['records'])),superseded_positions=4,narrator_records_unchanged=True,narrowed_case_ruling_preserves_original_composite=True,all160cells_checked=True,typed_active_dependencies_and_scope_closure=True,quote_offsets=True,reverse_coverage=True,partition_and_tails=True,repeated_detached_apply_identical=True,idempotency_scope='Repeated validation from same immutable parent; no submit or canonical idempotency claim.',original073_bytes_preserved=True,comparison_pins=PINS,preserved_policy_hashes=previous['preserved_policy_hashes'],F02_F09='Explicit unchanged qualifications in DISPOSITIONS_074.json',report=report,canonical_writes=False,admission=False,ml_eligible=False)
if __name__=='__main__':
 assert sys.argv[1:] in [[],['--verify-only'],['--freeze']]
 result=verify()
 if '--freeze' in sys.argv:
  r.immutable(HERE/'ORIGINAL_ATTEMPTS_074.json',r.encoded(dict(actual_start_utc=START,validation_failures=[],build_failures=[],note='Initial074 build and native validation succeeded. Confirmed original073 F01 defect and all F02–F09 qualifications remain preserved in frozen comparison and dispositions. No overwritten attempts.',frozen073_manifest_sha256=r.sha((HERE/'FREEZE_073.json').read_bytes()))))
  r.immutable(HERE/'VALIDATION_074.json',r.encoded(result))
  names=['repair_074.py','verify_074.py','proposal_074.json','DISPOSITIONS_074.json','ORIGINAL_ATTEMPTS_074.json','VALIDATION_074.json','FREEZE_073.json']
  files={n:r.sha((HERE/n).read_bytes()) for n in names}
  r.immutable(HERE/'FREEZE_074.json',r.encoded(dict(status='FROZEN_BOUNDED_F01_REPAIR_PENDING_RECHECK',actual_start_utc=START,frozen_at_utc=datetime.now(timezone.utc).isoformat(),files=files,base_snapshot_sha256=BASE,parent_candidate_sha256=PARENT,proposal_sha256=result['proposal_sha256'],candidate_snapshot_sha256=result['candidate_snapshot_sha256'],verification_command='python -X utf8 '+str((HERE/'verify_074.py').relative_to(ROOT))+' --verify-only',comparison_pins=PINS,canonical_writes=False,admission=False,ml_eligible=False)))
 elif (HERE/'FREEZE_074.json').exists():
  f=r.read(HERE/'FREEZE_074.json');assert all(r.sha((HERE/n).read_bytes())==h for n,h in f['files'].items())
  assert r.encoded(result)==(HERE/'VALIDATION_074.json').read_bytes()
 print(json.dumps(result,ensure_ascii=False))
