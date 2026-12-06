from pathlib import Path
import sys,subprocess,datetime
sys.path.insert(0,'research/bavli_production_v1');import runner as r
root=Path('F:/Sefaria_QA/readiness_20261206/L02_sotah/window_02');out=root/'promoted';out.mkdir(exist_ok=True)
c=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');rel='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/SOTAH_BLOCK02_PROMOTION_AUTHORIZATION.json';ap=c/rel
assert r.sha(ap.read_bytes())=='c2e17789103e0c2bce54a59d98f29e65b5ff42b7799dec58f0ad7f701c8fa76a'
assert subprocess.check_output(['git','show','42e8cceb:'+rel],cwd=c)==ap.read_bytes()
a=r.read(ap);step=a['ordered_steps'][0];job=Path(a['job_dir']);p=Path(step['proposal_path']);target=step['expected_snapshot_sha256'];basehash=a['base_snapshot_sha256'];ready=r.read(root.parent/'READINESS_001.json')
assert a['promotion_authorized'] and r.read(job/'OWNER.json')==a['owner']
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==a['source_sha256']
assert r.sha(p.read_bytes())==step['proposal_sha256'];assert r.sha(Path(a['review_handoff']['path']).read_bytes())==a['review_handoff']['sha256']
J,S=r.load(job);base=r.read(job/'snapshots'/(basehash+'.json'));current=r.read(job/'CURRENT.json')['snapshot_sha256'];assert current in [basehash,target]
pred=r.validate_apply(base,r.read(p),S,J);pred['proposals']=base['proposals']+[step['proposal_sha256']];assert r.sha(r.encoded(pred))==target
r.immutable(out/'AUTHORIZATION.json',ap.read_bytes())
r.immutable(out/'PRECHECK.json',r.encoded(dict(owner=a['owner'],source_sha256=J['source_sha256'],base_snapshot_sha256=basehash,target_snapshot_sha256=target,authority_sha256=r.sha(ap.read_bytes()),code_hashes=ready['actual_code_hashes'])))
res=r.submit(job,p,a['owner']['owner'],a['owner']['epoch']);assert res['snapshot_sha256']==target;r.immutable(out/'SUBMIT_RESULT.json',r.encoded(res))
idem=r.submit(job,p,a['owner']['owner'],a['owner']['epoch']);assert idem['idempotent'] and idem['snapshot_sha256']==target;r.immutable(out/'IDEMPOTENT_RESULT.json',r.encoded(idem))
rep=r.replay(job);assert rep['replay_pass'] and rep['snapshot_sha256']==target and all(v==241 for v in rep['completed_by_layer'].values());r.immutable(out/'REPLAY_RESULT.json',r.encoded(rep))
ex=[]
for name in ['export_a','export_b']:
 d=out/name/target;e=r.export(job,d);ex.append(dict(path=str(d),manifest_sha256=r.sha((d/'manifest.json').read_bytes()),files=e['files']))
assert ex[0]['manifest_sha256']==ex[1]['manifest_sha256'] and ex[0]['files']==ex[1]['files']
s=r.current(job);assert len(s['proposals'])==16;byid={x['id']:x for x in s['records']};assert all(byid[x['id']]==x for x in base['records'])
receipt=dict(status='EXACT_CANONICAL_PROMOTION_VERIFIED_TRACTATE_PARTIAL',recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),submitter='/root L02 lead',local_authority_commit='42e8cceb67cba2971aaa1c0cca4e753b82f33bcc',remote_authority_publication_pending=True,local_authority_ack_sha256='78782e0f71bf8dace3dc835ab8ba9ab0d5df651b9e20a024659fb765a6c3c642',owner=a['owner'],authority_sha256=r.sha(ap.read_bytes()),base_snapshot_sha256=basehash,proposal_sha256=step['proposal_sha256'],actual_snapshot_sha256=target,completed_by_layer=rep['completed_by_layer'],next_unprocessed_by_layer=rep['next_unprocessed_by_layer'],accepted_proposals=16,canonical_records=len(s['records']),prior_records_unchanged=len(base['records']),full_replay_pass=True,idempotent_resubmit_pass=True,two_exports_byte_matching=True,exports=ex,review_status='PASS_WITH_RESTRICTIONS',original_failure_and_repair_preserved=True,ml_eligible=False,tractate_delivered=False,publication_pending=True,independent_actual_audit_pending=True,successors_active=False,files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='ACTUAL_PROMOTION_RECEIPT.json'})
r.immutable(out/'ACTUAL_PROMOTION_RECEIPT.json',r.encoded(receipt));print('ACTUAL',target);print('RECEIPT',r.sha(r.encoded(receipt)));print('EXPORT',ex[0]['manifest_sha256']);print('RECORDS',len(s['records']))
