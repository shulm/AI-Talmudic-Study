"""Read-only exact-byte064 replay against pinned063; full64 replay bound separately."""
from pathlib import Path
import sys,json
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
O=Path(__file__).resolve().parent;J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
a=r.read(O/'AUTHORIZATION_063.json');f=r.read(O/'FREEZE064.json');j,ss=r.load(J)
assert f['author_sha256']==r.sha((O/'author064.py').read_bytes())
for n,h in f['artifacts'].items():assert r.sha((O/n).read_bytes())==h
for n,h in r.read(O/'PACKAGE_MANIFEST.json')['artifacts'].items():assert r.sha((O/n).read_bytes())==h
b=r.read(J/'snapshots'/(a['base_snapshot_sha256']+'.json'));assert r.sha(r.encoded(b))==a['base_snapshot_sha256'];assert len(b['proposals'])==64
for h in b['proposals']:assert r.sha((J/'proposals'/(h+'.json')).read_bytes())==h
for proposal,snapshot in [('proposal.json','detached_snapshot.json'),('proposal064.json','detached_snapshot064.json')]:
 raw=(O/proposal).read_bytes();hs=b['proposals'];b=r.validate_apply(b,json.loads(raw),ss,j);b['proposals']=hs+[r.sha(raw)];assert r.encoded(b)==(O/snapshot).read_bytes()
assert set(r.report(b,ss)['completed_by_layer'].values())=={801}
assert r.read(J/'CURRENT.json')['snapshot_sha256']==a['base_snapshot_sha256'];assert r.read(J/'OWNER.json')==a['owner']
for x in r.read(O/'INHERITED_QUALIFICATIONS.json')['records']:assert r.sha(Path(x['path']).read_bytes())==x['sha256']
assert len(r.read(O/'proposal064.json')['coverage'])==160
print(json.dumps(dict(status='PASS_READ_ONLY063_PLUS064_NATIVE_EXACT_BYTES',proposal064_sha256=r.sha((O/'proposal064.json').read_bytes()),candidate064_sha256=r.sha(r.encoded(b)),full64_replay='Bound VALIDATION064 receipt;64raw proposal byte hashes rechecked here',core_cells=160,new_core_credit=0,completed_each_pass=801,canonical_writes=0,admission=False,ml_eligible=False)))
