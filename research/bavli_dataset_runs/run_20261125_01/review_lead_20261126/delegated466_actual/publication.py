import json,hashlib,subprocess,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L='research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';H='fc2adf2bb34fe1130cb4dade1cf3a48fa4455b49';S='3101fe2df53f5a684e02e8d043fb1967ed3d465cb6fbc2591fdf8be8c9cc5797';P=L+'/packages/taanit/'+S;bindings={}
def sha(b):return hashlib.sha256(b).hexdigest()
def rd(p):return json.loads(Path(p).read_text('utf-8-sig'))
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def blob(p):
 b=git('show',H+':'+p);bindings[p]=sha(b);return b
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
assert sha((O/'MANIFEST.json').read_bytes())=='ae591c3d595ee6583df4013be76d0392fb12b1d9c128bbd3726094b242f13d5d'
for n,h in rd(O/'MANIFEST.json')['files'].items():assert sha((O/n).read_bytes())==h
pr=rd(O/'REMOTE_PR29.json');assert pr['head_sha']==H and pr['draft'] and pr['state']=='open' and pr['merged'] is False
b=blob(P+'/PACKAGE.json');assert sha(b)=='55cdbfbfe0c3007704636cc1cb1f614ae6c5acd45f7c3ba3642a69c3ea2a6a33';pk=json.loads(b)
assert pk['snapshot_sha256']==S and pk['owner']==dict(epoch=3,owner='L04/taanit_resume_20261126') and not pk['ml_eligible'] and not pk['tractate_delivered'] and not pk['human_certified']
for n,h in pk['files'].items():assert sha(blob(P+'/'+n))==h
assert set(git('ls-tree','-r','--name-only',H,'--',P).decode().splitlines())=={P+'/'+n for n in pk['files']}|{P+'/PACKAGE.json'}
cpb=blob(L+'/LANE_CHECKPOINT_020.json');assert sha(cpb)=='feb0dbaae8e35896d14e0aed9c7c007fa06fb2f8da35052122e3038e77e8e63a';cp=json.loads(cpb);assert cp['completed_unique_segments']==3479 and cp['complete_tractates']==cp['eligible_tractates']==0
changed=git('diff-tree','--no-commit-id','--name-only','-r',H).decode().splitlines();assert len(changed)==343
assert not any('/packages/' in x and not x.startswith(P+'/') for x in changed)
assert not any('/nedarim/detached_20261203_073/' in x or '/bava_batra/detached_20261203_042/' in x for x in changed)
for path,h in rd(O/'INPUT_HASHES.json').items():
 q=Path(path)
 try:rel=q.relative_to(W).as_posix()
 except ValueError:continue
 if '/taanit/' in rel or '/audit/TA' in rel:assert sha(blob(rel))==h,rel
for folder,copy in [('delegated457_source_intake','TA062_SOURCE_INTAKE457_20261203_052'),('delegated463_intake','TA062_COMPARISON_INTAKE463_20261203_062')]:
 # Git filename case is preserved; use the directory listing to resolve manifest casing.
 base=L+'/audit/'+copy
 files=git('ls-tree','-r','--name-only',H,'--',base).decode().splitlines()
 if not files:continue
 mf=rd(O.parent/folder/'MANIFEST.json')
 for n,h in mf['files'].items():assert sha(blob(base+'/'+n))==h
ws=L+'/audit/TA062_COMPARISON_20261203_059/WHITESPACE_EXCEPTION.json';wx=json.loads(blob(ws))
for n,h in wx['files'].items():assert sha(blob(str(Path(ws).parent.as_posix())+'/'+n))==h
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
for n,h in pk['files'].items():
 if n.startswith('job/'):assert sha((job/n[4:]).read_bytes())==h
assert set(pk['replay']['completed_by_layer'].values())=={781}
actual=rd(O/'AUDIT.json')
out=dict(status='PASS_ACTUAL_AND_EXACT_PUBLICATION_WITH_TA_QUALIFICATIONS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=H,pr=dict(url=pr['url'],draft=True,state='open',merged=False),preliminary_manifest_sha256=sha((O/'MANIFEST.json').read_bytes()),package_sha256=sha(b),package_payload_members=len(pk['files']),package_total_members=len(pk['files'])+1,checkpoint_sha256=sha(cpb),commit_changed_files=len(changed),scope='Exact TA041 package and related frozen Taanit artifacts only; other packages not independently certified.',actual='Own readonly full64 replay, owner3,781 each pass, paired183 payload exports verified in preliminary audit.',qualifications=actual['restrictions'],inherited_qualification_binding=actual['inherited_qualifications'],correction449_binding=actual['correction449_binding'],correction449_scope=actual['correction449_scope'],original449_wrong_paragraphs_invalid=True,source457_and_comparison463_preserved=True,whitespace_exception=wx,ND073_BB042_production_excluded=True,pr_body_pending466_label='Historical at verified capture; additive audit does not rewrite it.',source_credit=0,comparison_credit=0,admission=False,eligibility_expansion=False,canonical_writes=0,publication_writes=0,semantic_certification=False)
save('PUBLICATION.json',out);save('GIT_BINDINGS.json',bindings);save('PUBLICATION_MANIFEST.json',dict(preliminary_manifest_sha256=sha((O/'MANIFEST.json').read_bytes()),files={n:sha((O/n).read_bytes()) for n in ['publication.py','PUBLICATION.json','GIT_BINDINGS.json','REMOTE_PR29.json']}));print(json.dumps(dict(status=out['status'],manifest_sha256=sha((O/'PUBLICATION_MANIFEST.json').read_bytes()),git_bindings=len(bindings))))
