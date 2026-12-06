import json,hashlib,subprocess,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L='research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';H='32c2dd8e7ec278e0f1b534ca0e5a58c9e05fd504';S='7dcdaf06ec41f73bd06b6fea9c9e742057b5573d9e28839bc6ddddf7e765154b';P=L+'/packages/nedarim/'+S;bindings={}
def sha(b):return hashlib.sha256(b).hexdigest()
def rd(p):return json.loads(Path(p).read_text('utf-8-sig'))
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def blob(p):
 b=git('show',H+':'+p);bindings[p]=sha(b);return b
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
for mf in ['MANIFEST.json','PACKAGE_MANIFEST.json']:
 for n,h in rd(O/mf)['files'].items():assert sha((O/n).read_bytes())==h
pr=rd(O/'REMOTE_PR29.json');assert pr['head_sha']==H and pr['draft'] and pr['state']=='open' and not pr['merged']
b=blob(P+'/PACKAGE.json');assert sha(b)=='0c8b41136d01b7b15ac44c697df89238fe88c0e8245ed0ac935658d4df1537c4';pk=json.loads(b)
for n,h in pk['files'].items():assert sha(blob(P+'/'+n))==h
assert set(git('ls-tree','-r','--name-only',H,'--',P).decode().splitlines())=={P+'/'+n for n in pk['files']}|{P+'/PACKAGE.json'}
cpb=blob(L+'/LANE_CHECKPOINT_021.json');assert sha(cpb)=='509cd9a0e03a701179b376439ebe44281c95923a07ad2f741a93da4745c1f2c2';cp=json.loads(cpb);assert cp['completed_unique_segments']==3499 and cp['complete_tractates']==cp['eligible_tractates']==0
changed=git('diff-tree','--no-commit-id','--name-only','-r',H).decode().splitlines();assert len(changed)==344
assert not any('/packages/' in x and not x.startswith(P+'/') for x in changed)
assert not any('/taanit/detached_20261203_063/' in x or '/bava_batra/detached_20261203_042/' in x for x in changed)
for path,h in rd(O/'INPUT_HASHES.json').items():
 q=Path(path)
 try:rel=q.relative_to(W).as_posix()
 except ValueError:continue
 if '/nedarim/detached_20261203_073/' in rel or '/audit/ND121' in rel:assert sha(blob(rel))==h,rel
# All current ND evidence copies in this commit match the inspected working-tree bytes.
nd=[]
for path in changed:
 if '/audit/ND' in path or '/nedarim/detached_20261203_073/' in path:
  assert blob(path)==(W/path).read_bytes(),path;nd.append(path)
actual=rd(O/'AUDIT.json');out=dict(status='PASS_ACTUAL_AND_EXACT_PUBLICATION_WITH_ND_QUALIFICATIONS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=H,remote=dict(url=pr['url'],draft=True,state='open',merged=False),preliminary_manifest_sha256=sha((O/'MANIFEST.json').read_bytes()),package_manifest_sha256=sha((O/'PACKAGE_MANIFEST.json').read_bytes()),package_sha256=sha(b),published_package_members=248,changed_files=344,reported_changed_files=343,reporting_count_discrepancy_preserved=True,ND_evidence_files_compared=len(nd),checkpoint_sha256=sha(cpb),scope='Exact Nedarim073/074 successor and related frozen evidence only; no other package certification.',actual='Own full76 readonly replay/1145owner3 and paired165 payload exports reconstructed from actual state.',qualifications=actual['restrictions'],original073_F01_and_F02_F09_retained=True,source467_comparison471_repair475_distinct=True,ND121_dereferenced=True,local_unlisted_runtime_lock='Package job/.lock observed locally and excluded from immutable payload; exact Git tree excludes it. Original failed local-inventory checker and corrected qualification retained.',TA063_BB042_production_excluded=True,publication_pending_label='Historical captured metadata retained; this additive audit does not rewrite it.',source_credit=0,comparison_credit=0,admission=False,eligibility_expansion=False,canonical_writes=0,publication_writes=0)
save('PUBLICATION.json',out);save('GIT_BINDINGS.json',bindings);save('PUBLICATION_MANIFEST.json',dict(preliminary_manifest_sha256=sha((O/'MANIFEST.json').read_bytes()),package_manifest_sha256=sha((O/'PACKAGE_MANIFEST.json').read_bytes()),files={n:sha((O/n).read_bytes()) for n in ['publication.py','publication_v2.py','PUBLICATION.json','GIT_BINDINGS.json','REMOTE_PR29.json']}));print(json.dumps(dict(status=out['status'],manifest_sha256=sha((O/'PUBLICATION_MANIFEST.json').read_bytes()),git_bindings=len(bindings))))
