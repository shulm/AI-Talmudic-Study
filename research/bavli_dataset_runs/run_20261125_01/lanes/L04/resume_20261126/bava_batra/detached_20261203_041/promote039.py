"""Execute coordinator039 exact ordered promotion, with resumable receipts."""
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
O=Path(__file__).parent
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
A=O/'PROMOTION_AUTHORIZATION_039.json'
assert r.sha(A.read_bytes())=='ad6f5813ed6ccb683a729790fe93acd7dc5ae47dfa8b4b4ff400234ca5963103'
a=r.read(A);assert a['promotion_authorized'] is True
assert r.read(J/'OWNER.json')==a['owner']
j,ss=r.load(J);assert j['source_sha256']==a['source_sha256']
allowed=[a['base_sha256']]+[x['candidate_sha256'] for x in a['ordered_steps']]
assert r.read(J/'CURRENT.json')['snapshot_sha256'] in allowed
for i,step in enumerate(a['ordered_steps']):
 p=Path(step['path']);assert r.sha(p.read_bytes())==step['proposal_sha256']
 current=r.read(J/'CURRENT.json')['snapshot_sha256']
 if current==allowed[i]:
  result=r.submit(J,p,a['owner']['owner'],a['owner']['epoch'])
  r.immutable(O/f'ACTUAL039_STEP{i+1}.json',r.encoded(result))
  assert r.read(J/'CURRENT.json')['snapshot_sha256']==step['candidate_sha256']
 else:assert current in allowed[i+1:]
final=a['ordered_steps'][-1]['candidate_sha256'];assert r.read(J/'CURRENT.json')['snapshot_sha256']==final
for i,step in enumerate(a['ordered_steps']):
 result=r.submit(J,Path(step['path']),a['owner']['owner'],a['owner']['epoch'])
 assert result['idempotent'] is True
 assert r.read(J/'CURRENT.json')['snapshot_sha256']==final
 r.immutable(O/f'ACTUAL039_IDEMPOTENT{i+1}.json',r.encoded(result))
print('ORDERED_PROMOTION_AND_IDEMPOTENCY_PASS',final,flush=True)
replay=r.replay(J);r.immutable(O/'ACTUAL039_FULL_REPLAY.json',r.encoded(replay))
state=r.current(J);assert len(state['proposals'])==41
assert set(r.report(state,ss)['completed_by_layer'].values())=={357}
assert r.sha(r.encoded(state))==final
exports=[]
for suffix in ['a','b']:
 path=J/'exports'/('promotion039_'+final+'_'+suffix)
 report=r.export(J,path);exports.append(report)
assert exports[0]==exports[1]
r.immutable(O/'ACTUAL039_EXPORT_MANIFEST.json',r.encoded(exports[0]))
receipt=dict(status='ACTUAL_ORDERED_PROMOTION_REPLAY_IDEMPOTENCY_TWO_EXPORTS_PASS',authorization_sha256=r.sha(A.read_bytes()),snapshot_sha256=final,accepted_proposals=41,completed_each_pass=357,source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],exports_identical=True,export_files=len(exports[0]['files']),export_manifest_sha256=r.sha(r.encoded(exports[0])),canonical_owner=r.read(J/'OWNER.json'),next_ref='Bava Batra 14b:8',admission=False,ml_eligible=False,independent_actual_successor_review='pending',publication='pending')
r.immutable(O/'ACTUAL039_RECEIPT.json',r.encoded(receipt));print(json.dumps(receipt),flush=True)
