"""Execute coordinator032 exact ordered promotion, with resumable receipts."""
from pathlib import Path
import sys,json
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
O=Path(__file__).parent
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah')
A=O/'PROMOTION_AUTHORIZATION_032.json'
assert r.sha(A.read_bytes())=='7f96567d02a2ecf64ea1da4c8ccc9bfe40cd618483958188c3cd268b900306aa'
a=r.read(A);assert a['promotion_authorized'] is True
assert r.read(J/'OWNER.json')==a['owner']
j,ss=r.load(J);assert j['source_sha256']==a['source_sha256']
allowed=[a['base_snapshot_sha256']]+[x['expected_snapshot_sha256'] for x in a['steps']]
assert r.read(J/'CURRENT.json')['snapshot_sha256'] in allowed
for i,step in enumerate(a['steps']):
 p=Path(step['proposal']['path']);assert r.sha(p.read_bytes())==step['proposal']['sha256']
 current=r.read(J/'CURRENT.json')['snapshot_sha256']
 if current==allowed[i]:
  result=r.submit(J,p,a['owner']['owner'],a['owner']['epoch'])
  r.immutable(O/f'ACTUAL032_STEP{i+1}.json',r.encoded(result))
  assert r.read(J/'CURRENT.json')['snapshot_sha256']==step['expected_snapshot_sha256']
 else:assert current in allowed[i+1:]
final=a['expected_final_snapshot_sha256'];assert r.read(J/'CURRENT.json')['snapshot_sha256']==final
for i,step in enumerate(a['steps']):
 result=r.submit(J,Path(step['proposal']['path']),a['owner']['owner'],a['owner']['epoch'])
 assert result['idempotent'] is True
 assert r.read(J/'CURRENT.json')['snapshot_sha256']==final
 r.immutable(O/f'ACTUAL032_IDEMPOTENT{i+1}.json',r.encoded(result))
print('ORDERED_PROMOTION_AND_IDEMPOTENCY_PASS',final,flush=True)
replay=r.replay(J);r.immutable(O/'ACTUAL032_FULL_REPLAY.json',r.encoded(replay))
state=r.current(J);assert len(state['proposals'])==21
assert set(r.report(state,ss)['completed_by_layer'].values())=={215}
assert r.sha(r.encoded(state))==final
exports=[]
for suffix in ['a','b']:
 path=J/'exports'/('promotion032_'+final+'_'+suffix)
 report=r.export(J,path);exports.append(report)
assert exports[0]==exports[1]
r.immutable(O/'ACTUAL032_EXPORT_MANIFEST.json',r.encoded(exports[0]))
receipt=dict(status='ACTUAL_ORDERED_PROMOTION_REPLAY_IDEMPOTENCY_TWO_EXPORTS_PASS',authorization_sha256=r.sha(A.read_bytes()),snapshot_sha256=final,accepted_proposals=21,completed_each_pass=215,source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],exports_identical=True,export_files=len(exports[0]['files']),export_manifest_sha256=r.sha(r.encoded(exports[0])),canonical_owner=r.read(J/'OWNER.json'),next_ref='Avodah Zarah 8b:7',admission=False,ml_eligible=False,independent_actual_successor_review='pending',publication='pending')
r.immutable(O/'ACTUAL032_RECEIPT.json',r.encoded(receipt));print(json.dumps(receipt),flush=True)
