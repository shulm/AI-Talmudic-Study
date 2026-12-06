"""Read-only frozen063 native candidate verifier; full64 replay is author receipt."""
from pathlib import Path
import sys,json
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
OUT=Path(__file__).resolve().parent
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
a=r.read(OUT/'AUTHORIZATION_063.json');f=r.read(OUT/'FREEZE.json');p=r.read(OUT/'proposal.json');state=r.read(OUT/'detached_snapshot.json')
assert r.sha((OUT/'author063.py').read_bytes())==f['author_sha256']
for n,h in f['artifacts'].items():assert r.sha((OUT/n).read_bytes())==h
j,ss=r.load(JOB);b=r.read(JOB/'snapshots'/(a['base_snapshot_sha256']+'.json'))
assert r.sha(r.encoded(b))==a['base_snapshot_sha256'];assert len(b['proposals'])==64
for h in b['proposals']:assert r.sha((JOB/'proposals'/(h+'.json')).read_bytes())==h
z=r.validate_apply(b,p,ss,j);z['proposals']=b['proposals']+[r.sha((OUT/'proposal.json').read_bytes())]
assert r.encoded(z)==r.encoded(state)
report=r.report(z,ss);assert set(report['completed_by_layer'].values())=={801};assert set(report['next_unprocessed_by_layer'].values())=={'Taanit 28a:10'}
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==a['base_snapshot_sha256'];assert r.read(JOB/'OWNER.json')==a['owner']
for entry in r.read(OUT/'INHERITED_QUALIFICATIONS.json')['records']:assert r.sha(Path(entry['path']).read_bytes())==entry['sha256']
A={x['id']:x for x in z['records'] if x['release_state']=='valid'}
for x in p['records']:
 c=x['content'];ds=list(x['links'])
 if x['layer']=='attributions':
  ds.append(c['scope']);assert A[c['scope']]['layer'] in ['claims','utterances','questions','positions']
 if x['layer']=='positions':
  ds.append(c['claim_id']);assert A[c['claim_id']]['layer']=='claims'
  if c['question_id']:ds.append(c['question_id']);assert A[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':ds += [c['source_id'],c['target_id']]
 assert all(d in A and d in x['links'] for d in ds)
assert len(p['coverage'])==160
print(json.dumps(dict(status='PASS_READ_ONLY_NATIVE_CANDIDATE_EXACT_BYTES',base_sha256=a['base_snapshot_sha256'],proposal_sha256=r.sha((OUT/'proposal.json').read_bytes()),candidate_sha256=r.sha(r.encoded(z)),accepted_proposal_bytes_rehashed=64,full64_replay='Bound author063 VALIDATION receipt; not repeated by this verifier',new_records=len(p['records']),core_cells=160,completed_each_pass=801,next_unprocessed='Taanit 28a:10',historical_bindings=len(r.read(OUT/'INHERITED_QUALIFICATIONS.json')['records']),canonical_writes=0,admission=False,ml_eligible=False)))
