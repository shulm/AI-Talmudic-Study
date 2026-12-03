import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');B=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';sh='a875a14cc869e309ce2e80412affe3ec5fc99c68c068f2eb28cfebe13ab8f811';Q=B/'packages/taanit'/sh;P=B/'taanit/detached_20261203_061';commit='420440070734fc30e16931643482cd995e9be9a3';rd=lambda p:json.loads(p.read_text('utf8'));sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
assert h(O/'MANIFEST_PRELIMINARY.json')=='48584e1c9706e0263173370db799336b238abb1e5a844231d9660abab35499c3'
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
assert h(Q/'PACKAGE.json')=='1e4898c74655ddf752012e43829b70187649dbe012543c32249f4d559b9ea1a9';assert h(B/'LANE_CHECKPOINT_017.json')=='4f8c8f97d82f4db5d21891fdf7d17f022deb9a0fa206558a619d0521f238f778';pkg=rd(Q/'PACKAGE.json');allfiles={f.relative_to(Q).as_posix() for f in Q.rglob('*') if f.is_file() and f.name!='.lock'};assert allfiles==set(pkg['files'])|{'PACKAGE.json'};verified={}
def blob(p):
 rel=p.relative_to(W).as_posix();b=p.read_bytes();assert git('show',commit+':'+rel)==b;verified[rel]=sha(b)
for n in allfiles:
 f=Q/n;blob(f)
 if n in pkg['files']:assert h(f)==pkg['files'][n]
assert pkg['snapshot_sha256']==sh and pkg['owner']==rd(O/'VERDICT_PRELIMINARY.json')['owner'];blob(B/'LANE_CHECKPOINT_017.json');cp=next(x for x in rd(B/'LANE_CHECKPOINT_017.json')['packages'] if x['tractate']=='taanit');assert cp['snapshot_sha256']==sh and cp['package_sha256']==h(Q/'PACKAGE.json');assert set(cp['completed_by_layer'].values())=={761}
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit');before={n:h(J/n) for n in ['CURRENT.json','OWNER.json']};assert rd(J/'CURRENT.json')['snapshot_sha256']==sh
for f in (Q/'job').rglob('*'):
 if f.is_file() and f.name!='.lock':assert f.read_bytes()==(J/f.relative_to(Q/'job')).read_bytes()
E=J/'exports'/('promotion036_'+sh+'_a')
for f in (Q/'export').rglob('*'):
 if f.is_file():assert f.read_bytes()==(E/f.relative_to(Q/'export')).read_bytes()
assert h(Q/'export/manifest.json')=='39adb558280375d5c7bc0a515ea2f55a099330dcda5321fa9c55ec49f205fd0e'
# Verify BB evidence beside the portable package; no other tractate package claim.
for f in P.iterdir():
 if f.is_file() and not f.name.endswith('.pyc'):blob(f)
captured=[]
for dirname in ['TA060_COMPARISON_20261203_037','TA060_COMPARISON_INTAKE439_20261203_040','TA060_FREEZES_20261203_033','TA060_SOURCE_INTAKE433_20261203_034','TA061_RECHECK_20261203_039','TA061_REPAIR_INTAKE444_20261203_041']:
 for f in (B/'audit'/dirname).rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts:blob(f);captured.append(f)
# Match original frozen review/source artifacts by exact bytes, even when captured in a different directory.
original_bindings={}
for d in ['delegated439_intake','delegated444_intake']:
 for f,v in rd(R/d/'INPUT_HASHES.json').items():
  path=Path(f)
  if path.name in ['CURRENT.json','OWNER.json'] or 'bavli_production_run_20261125_01/L04/bavli_taanit' in path.as_posix():continue
  matches=[z for z in captured if z.name==path.name and h(z)==v]
  if matches:original_bindings[f]=[z.relative_to(W).as_posix() for z in matches]
auth=rd(P/'PROMOTION_AUTHORIZATION_036.json');assert auth['technical444']['sha256']==h(R/'delegated444_intake/MANIFEST.json')
for d in ['delegated439_intake','delegated444_intake']:
 for f in (R/d).iterdir():
  if f.is_file():assert any(z.name==f.name and h(z)==h(f) for z in captured),(d,f.name)
# Exact Git tree inventory excludes any undeclared committed member.
rel=Q.relative_to(W).as_posix();tree=git('ls-tree','-r','--name-only',commit,'--',rel).decode().splitlines();assert {n[len(rel)+1:] for n in tree}==allfiles
refs=git('ls-remote','origin','refs/heads/dataset/bavli-l04-production','refs/pull/29/head').decode();assert any(x.split()[0]==commit and x.split()[1]=='refs/pull/29/head' for x in refs.splitlines());assert all(x.split()[0]==commit for x in refs.splitlines())
pr=json.loads(subprocess.check_output(['gh','pr','view','29','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,isDraft,state,mergedAt,url']));assert pr['headRefOid']==commit and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
branch=git('ls-remote','origin','refs/heads/'+pr['headRefName']).decode().strip();assert branch.split()[0]==commit
assert before=={n:h(J/n) for n in before}
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
save('PUBLICATION_CHECKS_FINAL.json',dict(status='PASS_TA_EXACT_PUBLICATION_ONLY',commit=commit,pr=pr,remote_refs=refs,remote_branch=branch,package_sha256=h(Q/'PACKAGE.json'),checkpoint_sha256=h(B/'LANE_CHECKPOINT_017.json'),ta_checkpoint_entry=cp,package_total_files=len(allfiles),manifested_files=len(pkg['files']),all_verified_git_blobs=verified,original_capture_bindings=original_bindings,qualification_scope=auth['retained_qualifications'],review439_and444_exact_captured=True,actual_receipts_committed=True,preliminary_unchanged=True,other_tractate_packages_verified=False,canonical_writes=0,new_source_credit=0,new_comparison_credit=0))
save('VERDICT_FINAL.json',dict(status='TA_ACTUAL_SUCCESSOR_AND_EXACT_QUALIFIED_PUBLICATION_VERIFIED',snapshot_sha256=sh,completed_each_pass=761,publication_commit=commit,pr=pr,preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),qualifications='Original408,415,038 N03801 and039 correction preserved; reader R01â€“R04,shared S01,granularity G01/G02,prose-scope and incomplete pairwise/full-snapshot semantic limits remain. BB package only; no verification of other lane packages inferred.',canonical_writes=0,new_source_credit=0,new_comparison_credit=0,admission=False,ml_eligible=False))
save('MANIFEST_FINAL.json',dict(kind='immutable_delegated449_additive_publication_final',preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),files={n:h(O/n) for n in ['audit_publication.py','PUBLICATION_CHECKS_FINAL.json','VERDICT_FINAL.json']}));print('PASS',h(O/'MANIFEST_FINAL.json'),h(O/'VERDICT_FINAL.json'),len(allfiles),len(verified))
