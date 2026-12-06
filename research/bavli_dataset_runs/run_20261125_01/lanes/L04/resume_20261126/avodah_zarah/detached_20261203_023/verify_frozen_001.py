"""Additive read-only verifier of frozen producer artifacts; never runs author main."""
import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=next(p for p in OUT.parents if (p/'research/bavli_production_v1/runner.py').exists())
spec=importlib.util.spec_from_file_location('pinned_runner_verify',ROOT/'research/bavli_production_v1/runner.py');R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
h=lambda p:R.sha(p.read_bytes())
freeze=R.read(OUT/'FREEZE.json');originals=dict(freeze['files']);originals['FREEZE.json']='1a6eee558f94f4c9f1b04c1d0c10405da21ebc6ae0af3abfc809f7ac45e3eb42';originals['VERIFY_ONLY.json']='652987591d55e212a9194d3d83e5d88fc73f3d674dbc80958a6158438834ef63'
for name,pin in originals.items(): assert h(OUT/name)==pin,name
receipt=R.read(OUT/'RECEIPT.json');auth=R.read(OUT/'AUTHORIZATION_025.json')
for name,pin in receipt['production_files'].items():assert h(ROOT/name)==pin,name
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah');j,ss=R.load(JOB)
basepath=JOB/'snapshots'/(auth['base_snapshot_sha256']+'.json');assert h(basepath)==auth['base_snapshot_sha256'];base=R.read(basepath)
assert R.read(JOB/'OWNER.json')==auth['owner'];assert R.read(JOB/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256']
state=R.empty()
for pin in base['proposals']:
 path=JOB/'proposals'/(pin+'.json');assert h(path)==pin;prior=state['proposals'];state=R.validate_apply(state,R.read(path),ss,j);state['proposals']=prior+[pin]
assert R.encoded(state)==basepath.read_bytes(),'native full history differs'
p=R.read(OUT/'proposal.json');ph=h(OUT/'proposal.json');assert ph==receipt['proposal_sha256']
state=R.validate_apply(state,p,ss,j);state['proposals']=base['proposals']+[ph]
assert R.encoded(state)==(OUT/'candidate.json').read_bytes();assert h(OUT/'candidate.json')==receipt['candidate_sha256']
assert len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160
assert {c['segment_id'] for c in p['coverage']}=={c['id'] for c in auth['core_coordinates']}
assert all(n==215 for n in R.report(state,ss)['completed_by_layer'].values())
# Author import reconstructs proposal without entering its creation-only __main__.
a_spec=importlib.util.spec_from_file_location('frozen_author_verify_only',OUT/'author.py');a=importlib.util.module_from_spec(a_spec);a_spec.loader.exec_module(a)
assert R.encoded(a.proposal)==(OUT/'proposal.json').read_bytes();checks=a.verify(p,state)
for name,pin in originals.items():assert h(OUT/name)==pin,'frozen bytes changed'
errorname='3dfcc7d128a194936369f6be55ba9840a1d800495b172033a92ee30600e0d681.json';assert h(OUT/'errors'/errorname)==errorname[:-5]
result=dict(status='PASS_DETERMINISTIC_ADDITIVE_REPRODUCIBILITY',helper_sha256=h(Path(__file__)),frozen_original_files=originals,parent_rerun_failure={'path':'errors/'+errorname,'sha256':h(OUT/'errors'/errorname),'observed_utc':R.read(OUT/'errors'/errorname)['utc'],'author_copy_sha256':h(OUT/'errors'/('author_'+receipt['author_sha256']+'.py'))},cause={'unsupported_flag':'author.py does not parse sys.argv; --verify-only has no effect. Its __main__ is the original artifact-creation path.','first_conflict':'Line 290 regenerates frozen_at_utc with datetime.now; line 291 attempts immutable write of different receipt bytes and correctly refuses.','subsequent_dynamic_field':'Later attempts also enumerate the now-expanded errors directory into prefreeze_execution_errors. This would additionally change receipt bytes and mislabel a postfreeze reproduction error if accepted.','scope':'Proposal and candidate bytes remain deterministic. Failure is creation-receipt rerun design, not a failed native semantic/schema replay. No claim that author.py --verify-only works.'},base_snapshot_sha256=auth['base_snapshot_sha256'],base_proposals_replayed=len(base['proposals']),detached_proposals_replayed=1,proposal_sha256=ph,candidate_sha256=h(OUT/'candidate.json'),frozen_author_reconstructs_identical_proposal=True,native_full_history_and_proposal_replay=True,checks=checks,canonical_writes=False,semantic_edits=False,reviewer_material_read=False,ml_eligible=False)
raw=R.encoded(result)
# Optional explicit creation of new additive receipt; default execution prints only.
if '--write-addendum' in sys.argv:R.immutable(OUT/'REPRODUCIBILITY_ADDENDUM_001.json',raw)
print(raw.decode(),end='')
