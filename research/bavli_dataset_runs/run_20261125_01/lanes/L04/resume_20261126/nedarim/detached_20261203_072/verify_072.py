"""Read-only by default. Replays full72 +071b +072; --freeze writes immutable receipts."""
from repair_072 import HERE,OLD,ROOT,JOB,BASE,PARENT,SPECS,inputs,dependencies,r
import verify_071
import sys,json,collections
def verify():
 prior=verify_071.verify()
 assert prior['candidate_snapshot_sha256']==PARENT
 j,ss,parent=inputs();p=r.read(HERE/'proposal_072.json');ph=r.sha((HERE/'proposal_072.json').read_bytes())
 candidate=r.validate_apply(parent,p,ss,j);candidate['proposals']=parent['proposals']+[ph]
 old={x['id']:x for x in parent['records']};active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
 disposition=r.read(HERE/'DISPOSITIONS_072.json');mapping=disposition['replacement_map']
 assert len(mapping)==21 and len(p['records'])==33 and len(p['coverage'])==24
 assert len(parent['proposals'])==73 and len(candidate['proposals'])==74
 for row in p['records']:
  assert all(dep in active for dep in dependencies(row))
  if row['layer']=='attributions':
   assert active[row['content']['scope']]['layer'] in ['utterances','claims']
   assert row['content']['scope'] in row['links']
   assert {e['segment_id'] for e in active[row['content']['scope']]['evidence']} <= {e['segment_id'] for e in row['evidence']}
  if row.get('supersedes'):
   orig=old[row['supersedes']]
   assert row['evidence']==orig['evidence'] and row['origin']==orig['origin'] and row['uncertainty']==orig['uncertainty']
   if row['layer']=='utterances':assert row['content']['textual_voice']=='anonymous discussion' and row['content']['composition']=='composite'
   else:
    expect={k:mapping.get(v,v) if isinstance(v,str) else v for k,v in orig['content'].items()}
    assert row['content']==expect
 for rid,row in old.items():
  if rid not in mapping:assert next(x for x in candidate['records'] if x['id']==rid)==row
 for occurrence in disposition['occurrences']:
  u=active[occurrence['utterance_id']];assert len(u['evidence'])==1
  es=u['evidence'][0];assert es['quote']==occurrence['quote'] and ss[es['segment_id']]['ref']==occurrence['ref']
  outer=active[occurrence['outer_utterance_id']]
  assert u['id'] in outer['links'] and outer['content']['textual_voice']=='anonymous discussion'
  assert outer['evidence'][0]['start_char']<=es['start_char']<es['end_char']<=outer['evidence'][0]['end_char']
  a=active[u['id'][:-2]+'.a'];assert a['content']['role']=='quoted_authority' and a['content']['candidates']==[occurrence['quoted_authority']]
  e=active[u['id'][:-2]+'.quotation'];assert e['content']['target_id']==occurrence['original_claim_id'] and e['content']['relation']=='quotation'
 cells={(x['segment_id'],x['layer']):x for x in candidate['coverage']}
 for row in p['records']:
  for evidence in row['evidence']:assert row['id'] in cells[(evidence['segment_id'],row['layer'])]['record_ids']
 for cell in candidate['coverage']:assert all(rid in active for rid in cell['record_ids'])
 assert candidate['open_tails']==parent['open_tails']==[]
 report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={1125}
 assert set(report['next_unprocessed_by_layer'].values())=={'Nedarim 65b:4'}
 assert all(not row['ml_eligible'] for row in candidate['records'])
 return dict(status='PASS_BOUNDED_P1_REPAIR_PENDING_RECHECK',base_snapshot_sha256=BASE,parent_candidate_sha256=PARENT,proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),native_historical_proposals=72,native_ordered_detached_proposals=2,new_occurrence_records=12,superseding_dependency_records=21,affected_core_segments=3,updated_layer_cells=24,new_core_credit=0,unique_topic_increment=0,source_quotes_and_offsets=True,quoted_scope_and_anonymous_outer_separation=True,typed_FKs_and_scope_closure=True,reverse_coverage=True,partition_and_tails=True,unrelated_records_exactly_preserved=True,unchanged_policy_hashes=prior['preserved_policy_hashes'],report=report,admission=False,ml_eligible=False)
if __name__=='__main__':
 assert sys.argv[1:] in [[],['--verify-only'],['--freeze']]
 result=verify()
 if '--freeze' in sys.argv:
  r.immutable(HERE/'VALIDATION_072.json',r.encoded(result))
  files={x.name:r.sha(x.read_bytes()) for x in sorted(HERE.iterdir()) if x.is_file() and x.name!='FREEZE_072.json'}
  r.immutable(HERE/'FREEZE_072.json',r.encoded(dict(status='FROZEN_BOUNDED_PRODUCER_P1_REPAIR',files=files,proposal_file='proposal_072.json',proposal_sha256=result['proposal_sha256'],candidate_snapshot_sha256=result['candidate_snapshot_sha256'],parent_candidate_sha256=PARENT,ordered_after='detached071/proposal_071b.json',actual_start_utc='2026-12-03 20:37:20 UTC',writer='/root/nd071_writer',comparison_access='Authorized frozen ND071 comparison only; no reader edits',canonical_writes=False,admission=False,ml_eligible=False)))
 elif (HERE/'FREEZE_072.json').exists():
  freeze=r.read(HERE/'FREEZE_072.json');assert all(r.sha((HERE/n).read_bytes())==h for n,h in freeze['files'].items())
  assert r.encoded(result)==(HERE/'VALIDATION_072.json').read_bytes()
 print(json.dumps(result,ensure_ascii=False))
