"""Minimal additive identity-field repair; no canonical mutation."""
from helper_037 import *
import copy
CP=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20_20261203/comparisons')
f=CP/'RECHECK_FREEZE_038.json';assert r.sha(f.read_bytes())=='3c69f8974831c66d0702ec787b56b646f8def4dd69242e9bf79488dbaa86f9f4'
for name,h in r.read(f)['files'].items():assert r.sha((CP/name).read_bytes())==h
for name,h in r.read(D/'FREEZE_038.json')['files'].items():assert r.sha((D/name).read_bytes())==h
prior=r.read(D/'DETACHED_SNAPSHOT_038.json');assert r.sha(r.encoded(prior))=='d5d5706624d1b8178defb5b406e0334e31f66400965807aa59ef90569aca8ae8'
old={x['id']:x for x in prior['records'] if x['release_state']=='valid'}
targets={'bb.d038.'+k+'.u' for k in ['maid','free','idle','world','verse','debt']}
assert targets==set(r.read(CP/'RECHECK_038.json')['new_findings'][0]['ids'])
def deps(x):
 out=list(x['links']);c=x['content']
 if x['layer']=='attributions':out.append(c['scope'])
 if x['layer']=='positions':out.extend([c['claim_id']]+([c['question_id']] if c['question_id'] else []))
 if x['layer']=='edges':out.extend([c['source_id'],c['target_id']])
 return out
closure=set(targets)
while True:
 more={rid for rid,x in old.items() if rid not in closure and any(d in closure for d in deps(x))}
 if not more:break
 closure.update(more)
mapping={rid:rid.replace('bb.d038.','bb.d039.') for rid in sorted(closure)}
assert all(a!=b for a,b in mapping.items())
repair=[]
for rid in sorted(closure):
 x=copy.deepcopy(old[rid])
 for k in ['review_state','release_state','ml_eligible']:x.pop(k,None)
 x['id']=mapping[rid];x['supersedes']=rid
 if rid in targets:
  assert x['content']['textual_voice']=='בית שמאי — quoted collective argument'
  x['content']['textual_voice']='בית שמאי'
  x['content']['discourse_role']+='; quoted collective argument'
 x['links']=[mapping.get(i,i) for i in x['links']]
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  if k in x['content'] and isinstance(x['content'][k],str):x['content'][k]=mapping.get(x['content'][k],x['content'][k])
 repair.append(x)
prev=r.read(D/'REPAIR_PROPOSAL_038.json');p=copy.deepcopy(prev);p['records']=repair
for z in p['coverage']:
 z['record_ids']=[mapping.get(i,i) for i in z['record_ids']]
 for rid,nid in mapping.items():z['rationale']=z['rationale'].replace(rid,nid)
 if any(i in mapping.values() for i in z['record_ids']):z['rationale']+=' Repair039: six identity strings retain only בית שמאי; quoted-argument description resides in discourse_role. No new semantic coverage.'
candidate=r.validate_apply(prior,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=prior['proposals']+[ph]
# Replay only from read-only canonical base, without runner.submit or job writes.
s=base
for name in ['PROPOSAL_037.json','REPAIR_PROPOSAL_038.json']:
 pp=r.read(D/name);before=s['proposals'];s=r.validate_apply(s,pp,ss,meta);s['proposals']=before+[r.sha((D/name).read_bytes())]
assert r.encoded(s)==r.encoded(prior)
before=s['proposals'];s=r.validate_apply(s,p,ss,meta);s['proposals']=before+[ph];assert r.encoded(s)==r.encoded(candidate)
a={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
for x in a.values():
 if not x['id'].startswith(('bb.d037.','bb.d038.','bb.d039.')):continue
 assert all(d in a for d in deps(x))
 if x['layer']=='attributions':assert a[x['content']['scope']]['layer']=='utterances' and x['content']['scope'] in x['links']
for z in p['coverage']:
 expected={x['id'] for x in a.values() if (z['layer']=='reconciliation' or x['layer']==z['layer']) and any(e['segment_id']==z['segment_id'] for e in x['evidence'])};assert set(z['record_ids'])==expected
assert len(p['coverage'])==160 and {z['segment_id'] for z in p['coverage']}=={x['id'] for x in AUTH['core_coordinates']}
assert set(r.report(candidate,ss)['completed_by_layer'].values())=={337}
assert r.sha(r.encoded(r.current(JOB)))==AUTH['base_snapshot_sha256']
for rid,x in old.items():
 if rid not in closure:assert a[rid]==x
receipt=dict(status='DETACHED_REPAIR039_FROZEN_RECHECK_PENDING',finding='N03801',recheck_freeze_sha256=r.sha(f.read_bytes()),parent_snapshot_sha256=r.sha(r.encoded(prior)),proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),mapping=mapping,identity_changes=6,replacement_records=len(repair),new_nonreplacement_records=0,core_count=20,core_cells=160,new_coverage_credit=0,candidate_completed_each_layer=337,canonical_completed_each_layer=317,next_unprocessed='Bava Batra 14a:3',open_tails=candidate['open_tails'],validation='Native replay base+037+038+039 deterministic; native schema/exact quotes/partitions/open tails and effective20core typed scopes/closure/reverse coverage passed',limitations=['Independent comparator recheck pending; no semantic self-certification.','Inherited prose attribution scope outside bounded window remains unchanged.','All prior reader/shared findings and qualification restrictions retained.'],admission=False,ml_eligible=False,promotion_authorized=False)
payloads={'REPAIR_PROPOSAL_039.json':r.encoded(p),'DETACHED_SNAPSHOT_039.json':r.encoded(candidate),'RECEIPT_039.json':r.encoded(receipt)}
if '--verify-only' in sys.argv:
 for name,b in payloads.items():assert (D/name).read_bytes()==b,name
 for name,h in r.read(D/'FREEZE_039.json')['files'].items():assert r.sha((D/name).read_bytes())==h,name
 print('VERIFY_ONLY_PASS',json.dumps(receipt,ensure_ascii=False))
else:
 for name,b in payloads.items():r.immutable(D/name,b)
 r.immutable(D/'FREEZE_039.json',r.encoded(dict(files={name:r.sha((D/name).read_bytes()) for name in list(payloads)+['repair_039.py','helper_037.py','FREEZE_038.json','INHERITED_QUALIFICATIONS.json']},recheck_freeze_sha256=r.sha(f.read_bytes()),independent_recheck_pending=True)))
 print(json.dumps(receipt,ensure_ascii=False))
