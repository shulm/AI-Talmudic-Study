import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');rel='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/HORAYOT_CYCLE2_PROMOTION_AUTHORIZATION_004.json';A=W/rel;P=Path('F:/Sefaria_QA/horayot_cycle2_20261202/v2/promoted');commit='7e21b08580c2610b7d590cd967cb99816b6f65b6'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert h(A)=='4d181ffa21949d7cce92ee341ded81f6d6f77f44746d43f56b338153a9dcecc6';assert A.read_bytes()==(P/'AUTHORIZATION.json').read_bytes()==subprocess.check_output(['git','-C',str(W),'show',commit+':'+rel])
assert h(R/'delegated271_actual/MANIFEST.json')=='c94ee48654c1c75275b17e30f86df76f2787779df7c4069aeb96657d82c34178'
for f in rd(R/'delegated271_actual/MANIFEST.json')['files']:assert h(R/'delegated271_actual'/f['path'])==f['sha256']
save('RECEIPT.json',dict(verdict='ACTUAL_SUCCESSOR_CONFIRMED',additive_to_actual_manifest=h(R/'delegated271_actual/MANIFEST.json'),authority_origin_pending_resolved=True,authorization_path=str(A),authorization_sha256=h(A),local_coordinator_commit=commit,committed_bytes_equal_packet=True,snapshot_sha256=rd(P/'AUTHORIZATION.json')['expected_snapshot_sha256'],scope='Closes only authorization-origin limitation in frozen preliminary271_actual. Full14-chain replay, reviewed identity,221eachpass and independently reconstructed matching exports remain bound to original receipt.',publication='PENDING_SEPARATE_RECEIPT',remote_git_verification=False,new_credit=0,admission=False,eligibility=False,canonical_mutations=0))
save('MANIFEST.json',dict(files=[dict(path=f.name,sha256=h(f)) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json']))
print('RECEIPT '+h(O/'RECEIPT.json'));print('MANIFEST '+h(O/'MANIFEST.json'))
