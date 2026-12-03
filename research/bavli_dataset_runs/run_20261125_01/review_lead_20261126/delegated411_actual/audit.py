import json,hashlib,importlib.util,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle7_20261203');P=V/'promoted027';C=P/'successor_chain';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');W=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126')
rd=lambda p:json.loads(p.read_text('utf8'));sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args])
sh='ceeb072cb2720d9245bc53fda74b830141533d576503c16eb65f7bb8c9acce43';ah='188cddbc1dd4286849f21a49fb72da99203435290acc3c085876aab0984f9ffa';ap='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/HORAYOT_CYCLE7_PROMOTION_AUTHORIZATION_027.json';ac=git(G,'rev-parse','77110045').decode().strip();authbytes=git(G,'show',ac+':'+ap);assert sha(authbytes)==ah and (P/'AUTHORIZATION.json').read_bytes()==authbytes and (G/ap).read_bytes()==authbytes
remote=git(G,'ls-remote','origin','refs/heads/dataset/bavli-coordination-v1').decode().strip();rh=remote.split()[0];subprocess.check_call(['git','-C',str(G),'merge-base','--is-ancestor',ac,rh]);assert git(G,'show',rh+':'+ap)==authbytes
auth=json.loads(authbytes);assert auth['expected_successor_sha256']==sh and auth['expected_completed_each_pass']==321;assert auth['authorized_executor']=='/root/horayot_repair_20261203 under preserved assignment owner, no transfer'
assert auth['bounded_recheck']==rd(R/'delegated400_recheck/VERDICT.json') and auth['mandatory_qualifications']==rd(R/'delegated400_recheck/QUALIFICATIONS.json')
for d,pin in [('delegated391_comparison','a7698c798c5f295ff98a95e101b8258ca6a8064bd00f2b46f732443e7bf100e8'),('delegated400_recheck','ea0334bccc5c52caf08fa4adad4846c0c602f6f8957eca7fe084aa84b3616e2d')]:
 assert h(R/d/'MANIFEST.json')==pin
 for n,v in rd(R/d/'MANIFEST.json').items():assert h(R/d/n)==v
actual=rd(P/'ACTUAL_RECEIPT.json');assert h(P/'ACTUAL_RECEIPT.json')=='8fd40be724687d6f759241d81e83bab5c6bbee0e01a5bfdd638778416d7a4da9';assert actual['authority_sha256']==ah and actual['executor']=='/root/horayot_repair_20261203' and actual['final_snapshot']==sh
assert actual['steps']==auth['steps']
before={n:h(J/n) for n in ['CURRENT.json','OWNER.json']};assert rd(J/'CURRENT.json')['snapshot_sha256']==rd(C/'CURRENT.json')['snapshot_sha256']==sh;assert rd(J/'OWNER.json')==rd(C/'OWNER.json')==auth['owner']==actual['owner'];assert auth['owner']['epoch']==3
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner411',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J)
snap=rd(J/'snapshots'/f'{sh}.json');assert len(snap['proposals'])==20 and snap['proposals'][-2:]==[x['proposal']['sha256'] for x in auth['steps']];assert (J/'snapshots'/f'{sh}.json').read_bytes()==(C/'snapshots'/f'{sh}.json').read_bytes()==(V/'repair391/candidate_snapshot.json').read_bytes();s=m.empty()
for ph in snap['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph and f.read_bytes()==(C/'proposals'/f'{ph}.json').read_bytes();old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
 if ph in snap['proposals'][-2:]:
  step=auth['steps'][snap['proposals'][-2:].index(ph)];assert sha(m.encoded(s))==step['expected_snapshot_sha256']
assert m.encoded(s)==(J/'snapshots'/f'{sh}.json').read_bytes();report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={321}
for i,step in enumerate(auth['steps'],1):
 assert h(Path(step['proposal']['path']))==step['proposal']['sha256'];r=rd(P/f'SUBMISSION_{i}.json');assert r['snapshot_sha256']==step['expected_snapshot_sha256'] and r['proposal_sha256']==step['proposal']['sha256'];assert rd(P/f'CHECKPOINT_{i}.json')['snapshot_sha256']==step['expected_snapshot_sha256']
assert rd(P/'IDEMPOTENCY.json')==[dict(idempotent=True,snapshot_sha256=sh)]*2 and rd(P/'REPLAY.json')['replay_pass'] is True
exec(compile((O/'export_check.inc').read_text('utf8'),'export_check.inc','exec'))
assert len(expected)==85
# Exact Git package and public head checks, all read-only.
commit='c4df80d5125426d765c188df6d0db16d964f2218';rel='research/bavli_dataset_runs/run_20261125_01/lanes/L05/horayot_cycle7_20261203_ceeb072c';Q=W/rel;receipt=rd(P/'PUBLICATION_RECEIPT.json');assert receipt['commit']==commit and receipt['package']==rel
assert h(Q/'PUBLICATION_MANIFEST.json')==receipt['manifest_sha256']=='3dd8f8925972785c587e49ced1e78ee89c5252f3209024512ec398694a3b7a0a';manifest=rd(Q/'PUBLICATION_MANIFEST.json');members=manifest.get('files',manifest);allfiles={f.relative_to(Q).as_posix() for f in Q.rglob('*') if f.is_file()};assert allfiles==set(members)|{'PUBLICATION_MANIFEST.json'};verified={}
for n in sorted(allfiles):
 b=(Q/n).read_bytes();assert git(W,'show',commit+':'+rel+'/'+n)==b
 if n in members:assert sha(b)==members[n]
 verified[n]=sha(b)
refs=git(W,'ls-remote','origin','refs/heads/dataset/bavli-l05-production-20261126','refs/pull/28/head').decode();assert len(refs.splitlines())==2 and all(l.split()[0]==commit for l in refs.splitlines())
pr=json.loads(subprocess.check_output(['gh','pr','view','28','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,isDraft,state,mergedAt,url']));assert pr['headRefOid']==commit and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
for d in ['delegated391_comparison','delegated400_recheck']:
 for f in (R/d).iterdir():
  if f.is_file():assert f.read_bytes()==(Q/'review'/d/f.name).read_bytes()
for folder,original in [('initial_freeze',V),('repair391',V/'repair391')]:
 for f in (Q/folder).rglob('*'):
  if f.is_file():assert f.read_bytes()==(original/f.relative_to(Q/folder)).read_bytes()
for f in (P/'export_1').rglob('*'):
 if f.is_file():assert f.read_bytes()==(Q/'export'/f.relative_to(P/'export_1')).read_bytes()
for n in ['AUTHORIZATION.json','ACTUAL_RECEIPT.json','CHECKPOINT_1.json','CHECKPOINT_2.json','IDEMPOTENCY.json','REPLAY.json','SUBMISSION_1.json','SUBMISSION_2.json']:assert (P/n).read_bytes()==(Q/n).read_bytes()
assert before=={n:h(J/n) for n in before}
for d in ['delegated391_comparison','delegated400_recheck']:
 for n,v in rd(R/d/'MANIFEST.json').items():assert h(R/d/n)==v
save('ACTUAL_CHECKS.json',dict(status='PASS',authority_commit=ac,authority_remote=remote,authority_sha256=ah,authority=auth,actual_receipt=actual,actual_receipt_sha256=h(P/'ACTUAL_RECEIPT.json'),owner=rd(J/'OWNER.json'),native_readonly_replay_proposals=20,ordered_proposals=snap['proposals'],report=report,exports_reconstructed_payload_files=85,two_export_file_count=86,export_manifest_sha256=h(P/'export_1/manifest.json'),idempotency='Both producer idempotency receipts verified; both proposal IDs occur once in final chain. Reviewer did not resubmit. Current pointer remained final during this read-only check; historical no-regression evidenced by receipts, not independently observed live.',canonical_pointer_owner_before_after=before,canonical_mutations=0,new_source_credit=0,new_comparison_credit=0))
save('PUBLICATION_CHECKS.json',dict(status='PASS',receipt=receipt,receipt_sha256=h(P/'PUBLICATION_RECEIPT.json'),commit=commit,remote_refs=refs,pr=pr,package_file_count=len(allfiles),manifested_count=len(members),verified_git_blobs=verified,original391_and400_exact=True,initial_failure_and_additive_repair_preserved=True,all_inherited_qualifications_exact_in_authority=True,canonical_mutations=0))
save('VERDICT.json',dict(status='ACTUAL_SUCCESSOR_AND_EXACT_QUALIFIED_PUBLICATION_VERIFIED',actual_snapshot=sh,completed_each_pass=321,owner=auth['owner'],authority_sha256=ah,publication_commit=commit,pr=pr,qualification_scope='Original391 REPAIR_REQUIRED remains historical;400 discharges only five specified omissions. All391-U1–U6 and inherited restrictions preserved exactly, including grouped claim/non-atomic restrictions, source self-correction and builder failure. No broad new semantic review.',new_source_credit=0,new_comparison_credit=0,canonical_mutations=0,admission=False,ml_eligible=False))
save('MANIFEST.json',{f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'})
print('PASS',h(O/'MANIFEST.json'),h(O/'VERDICT.json'),len(allfiles),len(members))
