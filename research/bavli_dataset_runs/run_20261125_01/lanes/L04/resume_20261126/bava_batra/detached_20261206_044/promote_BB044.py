"""Execute coordinatorBB044 exact ordered promotion, with resumable receipts."""
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
O=Path(__file__).parent
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
A=O/'PROMOTION_AUTHORIZATION_BB044.json'
assert r.sha(A.read_bytes())=='6925ff68b153c1535f2719104c6d39b6807d2fe999b18f787ffb6dd8a0f3fe1b'
a=r.read(A);assert a['promotion_authorized'] is True
assert r.read(J/'OWNER.json')==a['owner']
j,ss=r.load(J);assert j['source_sha256']==a['source_sha256']
allowed=[a['base_snapshot_sha256']]+[x['expected_snapshot_sha256'] for x in a['ordered_steps']]
assert r.read(J/'CURRENT.json')['snapshot_sha256'] in allowed
for i,step in enumerate(a['ordered_steps']):
 p=Path(step['proposal_path']);assert r.sha(p.read_bytes())==step['proposal_sha256']
 current=r.read(J/'CURRENT.json')['snapshot_sha256']
 if current==allowed[i]:
  result=r.submit(J,p,a['owner']['owner'],a['owner']['epoch'])
  r.immutable(O/f'ACTUALBB044_STEP{i+1}.json',r.encoded(result))
  assert r.read(J/'CURRENT.json')['snapshot_sha256']==step['expected_snapshot_sha256']
 else:assert current in allowed[i+1:]
final=a['ordered_steps'][-1]['expected_snapshot_sha256'];assert r.read(J/'CURRENT.json')['snapshot_sha256']==final
for i,step in enumerate(a['ordered_steps']):
 result=r.submit(J,Path(step['proposal_path']),a['owner']['owner'],a['owner']['epoch'])
 assert result['idempotent'] is True
 assert r.read(J/'CURRENT.json')['snapshot_sha256']==final
 r.immutable(O/f'ACTUALBB044_IDEMPOTENT{i+1}.json',r.encoded(result))
print('ORDERED_PROMOTION_AND_IDEMPOTENCY_PASS',final,flush=True)
replay=r.replay(J);r.immutable(O/'ACTUALBB044_FULL_REPLAY.json',r.encoded(replay))
state=r.current(J);assert len(state['proposals'])==44
assert set(r.report(state,ss)['completed_by_layer'].values())=={397}
assert r.sha(r.encoded(state))==final
exports=[]
for suffix in ['a','b']:
 path=J/'exports'/('promotionBB044_'+final+'_'+suffix)
 report=r.export(J,path);exports.append(report)
assert exports[0]==exports[1]
r.immutable(O/'ACTUALBB044_EXPORT_MANIFEST.json',r.encoded(exports[0]))
receipt=dict(status='ACTUAL_ORDERED_PROMOTION_REPLAY_IDEMPOTENCY_TWO_EXPORTS_PASS',authorization_sha256=r.sha(A.read_bytes()),snapshot_sha256=final,accepted_proposals=44,completed_each_pass=397,source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],exports_identical=True,export_files=len(exports[0]['files']),export_manifest_sha256=r.sha(r.encoded(exports[0])),canonical_owner=r.read(J/'OWNER.json'),next_ref='Bava Batra 16a:2',admission=False,ml_eligible=False,independent_actual_successor_review='pending',publication='pending',historical_loss_qualification='BB044_HISTORICAL_PREFREEZE_TWO_ORIGINALS_UNAVAILABLE; no all-original preservation or nested historical PASS',correction490_sha256='f2f00f95cf3cdc28a0f4b027de27df91e27e4b3a4ee7cc490d6ac3fce6cd5541',qualification_ledger_sha256='c991243345efe5c178c0d5d2afa1e0c0f7ef8a6f57ec597962c7ed7ddbfb1a78')
r.immutable(O/'ACTUALBB044_RECEIPT.json',r.encoded(receipt));print(json.dumps(receipt),flush=True)
