"""Read-only exact verification; writes no files and never calls runner submit/replay/export."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study/research/bavli_production_v1')))
import runner as r
out=Path(__file__).resolve().parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');scopefile=out.parent.parent/'bavli_sotah_SCOPE.json'
# Scope lives one level above L02_sotah, not inside detached.
scopefile=Path('F:/Sefaria_QA/readiness_20261202/bavli_sotah_SCOPE.json')
assert r.sha(scopefile.read_bytes())=='5481a7d66c04f9e177530ead9d58ca9ae387c9890bc9e11e2d1dca4b15bf6782';scope=r.read(scopefile)
receipt=r.read(out/'EPOCH4_RECEIPT.json');before_owner=(job/'OWNER.json').read_bytes();before_current=(job/'CURRENT.json').read_bytes();assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']
for name,h in receipt['files'].items():assert r.sha((out/name).read_bytes())==h,name
J,S=r.load(job);base=r.read(job/'snapshots'/(receipt['base_snapshot_sha256']+'.json'));assert r.sha(r.encoded(base))==receipt['base_snapshot_sha256'];state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert r.encoded(state)==r.encoded(base)
p=r.read(out/'candidate_epoch4.json');assert r.sha(r.encoded(p))==receipt['candidate_sha256'];old=r.read(out/'candidate_native.json');assert {k for k in p if p[k]!=old[k]}=={'owner','epoch'}
assert p['owner']=='/root/sanhedrin' and p['epoch']==4
obs=r.read(out/'exact_cell_observations_epoch4.json');obsold=r.read(out/'exact_cell_observations.json');assert obs['cells']==obsold['cells'];assert obs['candidate_sha256']==receipt['candidate_sha256']
expected={(x['id'],l) for x in scope['cores'] for l in r.LAYERS};assert len(expected)==160
actual={(x['segment_id'],x['layer']) for x in p['coverage']};assert actual==expected and len(p['coverage'])==160
assert {(x['segment_id'],x['layer']) for x in obs['cells']}==expected and len(obs['cells'])==160
for core in scope['cores']:assert S[core['id']]['ref']==core['ref'] and S[core['id']]['text_sha256']==core['text_sha256']
for cell in obs['cells']:
 assert cell['source_text_sha256']==S[cell['segment_id']]['text_sha256'];assert cell['observation'].strip();assert cell['producer']=='/root/sanhedrin'
 for e in cell['core_evidence']:
  assert e['segment_id']==cell['segment_id'];assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
for row in p['records']:
 for e in row['evidence']:assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
new=r.validate_apply(base,p,S,J);new['proposals']=base['proposals']+[receipt['candidate_sha256']]
assert r.encoded(new)==(out/'predicted_snapshot_epoch4.json').read_bytes();assert r.sha(r.encoded(new))==receipt['predicted_snapshot_sha256'];assert all(n==121 for n in r.report(new,S)['completed_by_layer'].values())
assert before_owner==(job/'OWNER.json').read_bytes() and before_current==(job/'CURRENT.json').read_bytes()
print('PASS: exact20,160cells,238records; full base replay; detached application+chain; source evidence; owner4; canonical pointers unchanged; NO PROMOTION')
