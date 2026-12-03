import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');B=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';sh='e1262fdd4b215400f81d6c4771118d1ebfe72851c1e58d07b5eb6c6a0579327e';Q=B/'packages/bava_batra'/sh;P=B/'bava_batra/detached_20261203_037';commit='4594a7da98a744c6073e2dd06f6e890449fb871b';rd=lambda p:json.loads(p.read_text('utf8'));sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
assert h(O/'MANIFEST_PRELIMINARY.json')=='9ba85126ba6ec7951c9ce228be2c44637d02e1dd1134c0733fa5f80ac185ca71'
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
assert h(Q/'PACKAGE.json')=='f2f10eef73bd0c88c2b517e7972b7f74e40eaf6eb3cf378ac9f27c26ed2bdee8';assert h(B/'LANE_CHECKPOINT_016.json')=='3f4c0c577e5485cad09392aef6540a64faa8b9661cee06cfd2b82a528f04fe7b';pkg=rd(Q/'PACKAGE.json');allfiles={f.relative_to(Q).as_posix() for f in Q.rglob('*') if f.is_file() and f.name!='.lock'};assert allfiles==set(pkg['files'])|{'PACKAGE.json'};verified={}
def blob(p):
 rel=p.relative_to(W).as_posix();b=p.read_bytes();assert git('show',commit+':'+rel)==b;verified[rel]=sha(b)
for n in allfiles:
 f=Q/n;blob(f)
 if n in pkg['files']:assert h(f)==pkg['files'][n]
assert pkg['snapshot_sha256']==sh and pkg['owner']==rd(O/'VERDICT_PRELIMINARY.json')['owner'];blob(B/'LANE_CHECKPOINT_016.json');cp=next(x for x in rd(B/'LANE_CHECKPOINT_016.json')['packages'] if x['tractate']=='bava_batra');assert cp['snapshot_sha256']==sh and cp['package_sha256']==h(Q/'PACKAGE.json');assert set(cp['completed_by_layer'].values())=={337}
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra');before={n:h(J/n) for n in ['CURRENT.json','OWNER.json']};assert rd(J/'CURRENT.json')['snapshot_sha256']==sh
for f in (Q/'job').rglob('*'):
 if f.is_file() and f.name!='.lock':assert f.read_bytes()==(J/f.relative_to(Q/'job')).read_bytes()
E=J/'exports'/('promotion031_'+sh+'_a')
for f in (Q/'export').rglob('*'):
 if f.is_file():assert f.read_bytes()==(E/f.relative_to(Q/'export')).read_bytes()
assert h(Q/'export/manifest.json')=='71b4c9c60539f39b605931c319fa73b902d85a3423ca57a4e48c68ca4c40f9ad'
# Verify BB evidence beside the portable package; no other tractate package claim.
for f in P.iterdir():
 if f.is_file() and not f.name.endswith('.pyc'):blob(f)
captured=[]
for dirname in ['BB_NEXT20_COMPARISON_20261203_016','BB_NEXT20_FREEZES_20261203_009','BB_RECHECK038_20261203_021','BB_RECHECK039_20261203_022']:
 for f in (B/'audit'/dirname).rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts:blob(f);captured.append(f)
# Match original frozen review/source artifacts by exact bytes, even when captured in a different directory.
original_bindings={}
for d in ['delegated408_intake','delegated415_intake']:
 for f,v in rd(R/d/'INPUT_HASHES.json').items():
  path=Path(f)
  if path.name in ['CURRENT.json','OWNER.json'] or 'bavli_production_run_20261125_01/L04/bavli_bava_batra' in path.as_posix():continue
  matches=[z for z in captured if z.name==path.name and h(z)==v]
  if matches:original_bindings[f]=[z.relative_to(W).as_posix() for z in matches]
auth=rd(P/'PROMOTION_AUTHORIZATION_031.json');assert auth['independent_repair_intake']['audit_record']==rd(R/'delegated415_intake/audit.json');assert auth['independent_repair_intake']['audit_record']['original408_sha256']==h(R/'delegated408_intake/audit.json')
assert rd(B/'audit/BB_RECHECK038_20261203_021/RECHECK_038.json')==rd(R/'delegated415_intake/audit.json')['attributed_semantic_recheck038'];assert rd(B/'audit/BB_RECHECK039_20261203_022/RECHECK_039.json')==rd(R/'delegated415_intake/audit.json')['attributed_semantic_recheck039']
refs=git('ls-remote','origin','refs/heads/dataset/bavli-l04-production','refs/pull/29/head').decode();assert any(x.split()[0]==commit and x.split()[1]=='refs/pull/29/head' for x in refs.splitlines());assert all(x.split()[0]==commit for x in refs.splitlines())
pr=json.loads(subprocess.check_output(['gh','pr','view','29','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,isDraft,state,mergedAt,url']));assert pr['headRefOid']==commit and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
branch=git('ls-remote','origin','refs/heads/'+pr['headRefName']).decode().strip();assert branch.split()[0]==commit
assert before=={n:h(J/n) for n in before}
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
save('PUBLICATION_CHECKS_FINAL.json',dict(status='PASS_BB_EXACT_PUBLICATION_ONLY',commit=commit,pr=pr,remote_refs=refs,remote_branch=branch,package_sha256=h(Q/'PACKAGE.json'),checkpoint_sha256=h(B/'LANE_CHECKPOINT_016.json'),bb_checkpoint_entry=cp,package_total_files=len(allfiles),manifested_files=len(pkg['files']),all_verified_git_blobs=verified,original_capture_bindings=original_bindings,qualification_scope=auth['retained'],review415_exact_embedded=True,original038_and_corrected039_exact=True,actual_receipts_committed=True,preliminary_unchanged=True,other_tractate_packages_verified=False,canonical_writes=0,new_source_credit=0,new_comparison_credit=0))
save('VERDICT_FINAL.json',dict(status='BB_ACTUAL_SUCCESSOR_AND_EXACT_QUALIFIED_PUBLICATION_VERIFIED',snapshot_sha256=sh,completed_each_pass=337,publication_commit=commit,pr=pr,preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),qualifications='Original408,415,038 N03801 and039 correction preserved; reader R01–R04,shared S01,granularity G01/G02,prose-scope and incomplete pairwise/full-snapshot semantic limits remain. BB package only; no verification of other lane packages inferred.',canonical_writes=0,new_source_credit=0,new_comparison_credit=0,admission=False,ml_eligible=False))
save('MANIFEST_FINAL.json',dict(kind='immutable_delegated423_additive_publication_final',preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),files={n:h(O/n) for n in ['audit_publication.py','PUBLICATION_CHECKS_FINAL.json','VERDICT_FINAL.json']}));print('PASS',h(O/'MANIFEST_FINAL.json'),h(O/'VERDICT_FINAL.json'),len(allfiles),len(verified))
