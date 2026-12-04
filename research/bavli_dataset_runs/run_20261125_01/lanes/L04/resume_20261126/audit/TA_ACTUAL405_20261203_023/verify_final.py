from pathlib import Path
import json,hashlib,subprocess
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';P=L/'packages/taanit/4c9cce30eaac35e3d9c1c0e185f7f43823b955b289934edb34efb2ca3984d678';D=L/'taanit/detached_20261203_058';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit');H=lambda b:hashlib.sha256(b).hexdigest();commit='2b72f6d8547a3cb395bbafd0d5d8dc2cf3eb641b';pins={}
def rd(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def gitbind(p):
 p=Path(p);rel=p.relative_to(W).as_posix();b=p.read_bytes();assert subprocess.check_output(['git','-C',str(W),'show',commit+':'+rel])==b; pins[rel]=H(b)
pre=rd(O/'PRELIMINARY_MANIFEST.json')
for f,h in pre.items():assert H((O/f).read_bytes())==h
m=rd(P/'PACKAGE.json');assert H((P/'PACKAGE.json').read_bytes())=='4143b7b150e661bae4ce106a40e3bc06c49ef38bfae08a9e727c00bccafd4c3a';gitbind(P/'PACKAGE.json')
for f,h in m['files'].items():
 p=P/f;assert H(p.read_bytes())==h;gitbind(p)
 if f.startswith('job/'):assert p.read_bytes()==(J/f[4:]).read_bytes()
 if f.startswith('export/'):assert p.read_bytes()==(J/'exports'/('promotion022_'+m['snapshot_sha256']+'_a')/f[7:]).read_bytes()
# Bind original/repaired proposals, actual receipts, authority and failure history to the same publication.
for p in D.iterdir():
 if p.is_file():gitbind(p)
A=L/'audit/TA_RECHECK059_20261203_011'
for p in A.iterdir():
 if p.is_file():gitbind(p)
assert m['snapshot_sha256']==rd(O/'PRELIMINARY_CHECKS.json')['snapshot_sha256'];assert not m['human_certified'] and not m['ml_eligible'] and not m['tractate_delivered']
pr=json.loads(subprocess.check_output(['gh','pr','view','29','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,state,isDraft,mergedAt,body,url']));assert pr['headRefOid']==commit and pr['state']=='OPEN' and pr['isDraft'] and pr['mergedAt'] is None
remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/'+pr['headRefName']]).decode().strip();assert remote.split()[0]==commit;assert 'DETACHED_UNPROMOTED' in pr['body']
result={'status':'PASS_ACTUAL_SUCCESSOR_AND_DRAFT_PUBLICATION_BOUNDED','preliminary_manifest_sha256':H((O/'PRELIMINARY_MANIFEST.json').read_bytes()),'preliminary_members_unchanged':True,'commit':commit,'package_manifest_sha256':H((P/'PACKAGE.json').read_bytes()),'package_member_count':len(m['files']),'package_git_blobs_including_manifest':len(m['files'])+1,'all_checked_git_blobs':len(pins),'package_exact_canonical_and_export_bytes':True,'pull_request':pr,'remote_branch':remote,'qualifications':'Exact committed authority022 and recheck059/original failures preserve reader S01/R01-R03/G01/G02 and392 nonexhaustive pairwise mapping.398 no separate observation ledger and bounded replay limits unchanged;405 adds full61 replay only. No fresh semantic rerun. BB037/AZ publication is DETACHED_UNPROMOTED; no promotion or credit inferred.','source_credit':0,'comparison_credit':0,'admission':False,'canonical_writes':0}
for name,obj in [('FINAL_CHECKS.json',result),('FINAL_GIT_BINDINGS.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
print(result['status'],len(m['files']),len(pins))
