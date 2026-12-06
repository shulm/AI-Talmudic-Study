from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;root=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ap=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/SOTAH_CYCLE5_PROMOTION_AUTHORIZATION_029.json')
assert r.sha(ap.read_bytes())=="c83bbc579391116d9cc7c822de98755c7b37972d54527bb5e0e9866c88cdea35"
a=r.read(ap);a['proposal_path']=a['proposal']['path'];a['proposal_sha256']=a['proposal']['sha256'];a['expected_snapshot_sha256']=a['expected_successor_sha256'];a['epoch']=a['owner']['epoch'];a['owner']=a['owner']['owner'];ready=r.read(root/'READINESS_001.json');v2=root/'detached';draft=r.read(v2/'DRAFT_RECEIPT.json')
assert a['promotion_authorized'] is True and a['status']=='ROOT_AUTHORIZED_EXACT_QUALIFIED_PROMOTION'
assert a['proposal_sha256']==draft['candidate_sha256']=='3692c56e23dc69037cbc1cd80487bf4ef529f2faeb90694e8a75af70b952892e'
assert a['expected_snapshot_sha256']==draft['predicted_snapshot_sha256']=='643b00c3f2c0e405457e10b91c0fd46f642705788c2b2ac3e3d0cab48fe37d1b'
assert a['base_snapshot_sha256']=='2d3f66f86db4c2414ef8e97aabb8e64a5795161c1193698e9d0c8cc4a1804134'
assert r.read(job/'OWNER.json')==dict(owner=a['owner'],epoch=a['epoch'])==dict(owner='/root/sanhedrin',epoch=4)
assert r.read(job/'CURRENT.json')['snapshot_sha256']==a['base_snapshot_sha256']
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==ready['source_sha256']
proposal=Path(a['proposal_path']);assert r.sha(proposal.read_bytes())==a['proposal_sha256']
assert r.sha((v2/'predicted_snapshot.json').read_bytes())==a['expected_snapshot_sha256']
J,S=r.load(job);base=r.current(job);pre=r.replay(job);assert pre['replay_pass']
pred=r.validate_apply(base,r.read(proposal),S,J);pred['proposals']=base['proposals']+[a['proposal_sha256']];assert r.sha(r.encoded(pred))==a['expected_snapshot_sha256']
r.immutable(out/'AUTHORIZATION_029.json',ap.read_bytes())
r.immutable(out/'PRECHECK.json',r.encoded(dict(base_replay=pre,actual_code_hashes=ready['actual_code_hashes'],source_sha256=J['source_sha256'],owner=r.read(job/'OWNER.json'),authorization_sha256=r.sha(ap.read_bytes()),proposal_sha256=a['proposal_sha256'],expected_snapshot_sha256=a['expected_snapshot_sha256'])))
result=r.submit(job,proposal,a['owner'],a['epoch']);assert result['snapshot_sha256']==a['expected_snapshot_sha256'];r.immutable(out/'SUBMIT_RESULT.json',r.encoded(result))
idem=r.submit(job,proposal,a['owner'],a['epoch']);assert idem['idempotent'] and idem['snapshot_sha256']==a['expected_snapshot_sha256'];r.immutable(out/'IDEMPOTENT_RESULT.json',r.encoded(idem))
replay=r.replay(job);assert replay['replay_pass'] and replay['snapshot_sha256']==a['expected_snapshot_sha256'];assert all(n==201 for n in replay['completed_by_layer'].values());r.immutable(out/'REPLAY_RESULT.json',r.encoded(replay))
exports=[]
for n in ['export_a','export_b']:
 d=out/n/a['expected_snapshot_sha256'];result=r.export(job,d);assert result['snapshot_sha256']==a['expected_snapshot_sha256'];exports.append((d,result))
assert exports[0][1]==exports[1][1]
assert r.sha((exports[0][0]/'manifest.json').read_bytes())==r.sha((exports[1][0]/'manifest.json').read_bytes())
actual=r.current(job);assert len(actual['proposals'])==14;new={x['id']:x for x in actual['records']};assert all(new[x['id']]==x for x in base['records'])
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
receipt=dict(full_authorization_record=r.read(ap),mandatory_qualifications=a['mandatory_findings_and_qualifications'],exposure_note='Only required authorization029 opened; it embeds intake reader-side assessments, displayed after producer freeze. No independent source-reader artifact opened. Pinned candidate unchanged.',status='EXACT_CANONICAL_PROMOTION_COMPLETE_TRACTATE_PARTIAL',owner=r.read(job/'OWNER.json'),base_snapshot_sha256=a['base_snapshot_sha256'],proposal_sha256=a['proposal_sha256'],actual_snapshot_sha256=a['expected_snapshot_sha256'],authorization_sha256=r.sha(ap.read_bytes()),full_replay_pass=True,idempotent_resubmit_pass=True,two_exports_byte_matching=True,canonical_prior_records_unchanged=len(base['records']),canonical_records=len(actual['records']),completed_by_layer=replay['completed_by_layer'],next_unprocessed_by_layer=replay['next_unprocessed_by_layer'],exports=[dict(path=str(d),manifest_sha256=r.sha((d/'manifest.json').read_bytes()),files=x['files']) for d,x in exports],semantic_advancement_after_scope=False,ml_eligible=False,tractate_delivered=False,publication_pending=True,actual_successor_check_pending=True,qualification='Bounded external review exists; native unreviewed and false eligibility preserved. No human certification or whole-tractate admission.',files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='ACTUAL_PROMOTION_RECEIPT.json'})
r.immutable(out/'ACTUAL_PROMOTION_RECEIPT.json',r.encoded(receipt));print('RECEIPT',r.sha((out/'ACTUAL_PROMOTION_RECEIPT.json').read_bytes()));print('AUTH',receipt['authorization_sha256']);print('EXPORT',receipt['exports'][0]['manifest_sha256']);print('ACTUAL',receipt['actual_snapshot_sha256'],receipt['canonical_records'],receipt['completed_by_layer'])
