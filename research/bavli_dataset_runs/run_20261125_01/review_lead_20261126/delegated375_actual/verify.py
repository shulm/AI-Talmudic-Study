from pathlib import Path
import json,hashlib,sys,subprocess,collections
O=Path(__file__).parent;R=O.parent;D=Path('F:/Sefaria_QA/readiness_20261202_cycle4/L02_sotah');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');W=Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L02/sotah_20261203_cycle4';C=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');auth=C/'research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/SOTAH_CYCLE4_PROMOTION_AUTHORIZATION_016.json';commit='adbc27d8deb5f65c7887ee285c8ddca251ce6d9f';target='2d3f66f86db4c2414ef8e97aabb8e64a5795161c1193698e9d0c8cc4a1804134';proposal='62a13c68ad39c410584c2dde92b3d8cc647fc35c560e08d93d9ffcdc7d480f72';checks=[];pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):pins[str(p)]=sha(p);return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def write(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(w,*args):return subprocess.check_output(['git','-C',str(w),*args])
a=read(auth);ck('authority pin',sha(auth)=='f1677fa394fbc93b25451d4a9025fcad184d65a5f5c463f4a05f84adea8cd489');ck('authority exact',a['proposal_sha256']==proposal and a['expected_successor_sha256']==target and a['owner']=={'owner':'/root/sanhedrin','epoch':4})
ck('coordinator authority ancestor of current HEAD',subprocess.run(['git','-C',str(C),'merge-base','--is-ancestor','00a8a62e','HEAD']).returncode==0)
ck('coordinator committed authorization',git(C,'show','00a8a62e:'+auth.relative_to(C).as_posix())==auth.read_bytes())
pub=read(D/'PUBLICATION_RECEIPT.json');ck('publication pin',sha(D/'PUBLICATION_RECEIPT.json')=='b8bdc69410292d57cf3c830b826720c9277b6cddbdb2029efd9da2b77e93a164');actual=read(D/'promoted/ACTUAL_PROMOTION_RECEIPT.json');ck('actual receipt',sha(D/'promoted/ACTUAL_PROMOTION_RECEIPT.json')==pub['actual_promotion_receipt_sha256'])
for f,h in actual['files'].items():ck('promoted '+f,sha(D/'promoted'/f)==h);pins[str(D/'promoted'/f)]=h
for folder,manifest in [('delegated351_comparison','HASH_MANIFEST.json'),('delegated364_recheck','MANIFEST.json'),('delegated327_source','freeze_manifest.json'),('delegated354_intake','ADDITIVE_MANIFEST.json')]:
 m=read(R/folder/manifest)
 files=m.get('files',m);entries=files.items() if isinstance(files,dict) else [(x['path'],x['sha256']) for x in files]
 for f,h in entries:ck('preserved '+folder+'/'+f,sha(Path(f) if Path(f).is_absolute() else R/folder/f)==h)
idem=read(D/'promoted/IDEMPOTENT_RESULT.json');ck('authenticated idempotence result',idem=={'idempotent':True,'snapshot_sha256':target})
prior=read(R/'delegated364_recheck/VERDICT.json');mech=read(R/'delegated364_recheck/CHECKS.json')
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()};ck('current exact',read(J/'CURRENT.json')['snapshot_sha256']==target);ck('owner exact',read(J/'OWNER.json')=={'epoch':4,'owner':'/root/sanhedrin'});snap=read(J/'snapshots'/(target+'.json'));ck('snapshot identity',sha(J/'snapshots'/(target+'.json'))==target==sha(D/'detached/v2/predicted_snapshot_v2.json'));ck('proposal identity',sha(J/'proposals'/(proposal+'.json'))==proposal==sha(D/'detached/v2/candidate_epoch4_v2.json'))
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1');sys.path.insert(0,str(rd));import runner as run
j,segs=run.load(J);state=run.empty()
for h in snap['proposals']:
 q=read(J/'proposals'/(h+'.json'));ck('chain hash '+h,sha(J/'proposals'/(h+'.json'))==h);prev=state['proposals'];state=run.validate_apply(state,q,segs,j);state['proposals']=prev+[h]
ck('13 chain exact replay',len(snap['proposals'])==13 and snap['proposals'][-1]==proposal and run.encoded(state)==(J/'snapshots'/(target+'.json')).read_bytes())
counts=collections.Counter(c['layer'] for c in state['coverage'] if c['extraction_state']=='completed');ck('181 each layer',len(counts)==8 and set(counts.values())=={181})
for ex in actual['exports']:
 ep=Path(ex['path']);m=read(ep/'manifest.json');ck('export manifest',sha(ep/'manifest.json')==ex['manifest_sha256']);ck('export snapshot',m['snapshot_sha256']==target)
 for f,h in ex['files'].items():ck('export '+str(ep/f),sha(ep/f)==h)
 ck('export coverage equals replay',read(ep/'coverage.json')==state['coverage'])
 for layer in ['structure','utterances','claims','positions','attributions','questions','edges']:
  rows=[json.loads(t) for t in (ep/(layer+'.jsonl')).read_text(encoding='utf8').splitlines()];ck('export records '+layer,rows==[r for r in state['records'] if r['layer']==layer])
ck('two exports same inventory',actual['exports'][0]['files']==actual['exports'][1]['files'])
pm=read(P/'PACKAGE_MANIFEST.json');ck('131 package members',len(pm['files'])==131);ck('package manifest pin',sha(P/'PACKAGE_MANIFEST.json')==pub['package_manifest_sha256']);ck('package manifest committed',git(W,'show',commit+':'+(P/'PACKAGE_MANIFEST.json').relative_to(W).as_posix())==(P/'PACKAGE_MANIFEST.json').read_bytes())
for f,h in pm['files'].items():
 path=P/f;ck('package local '+f,sha(path)==h);ck('package Git blob '+f,hashlib.sha256(git(W,'show',commit+':'+path.relative_to(W).as_posix())).hexdigest()==h)
head=git(W,'rev-parse','HEAD').decode().strip();ck('local head',head==commit);remote=git(W,'ls-remote','origin','refs/heads/codex/bavli-l02-production').decode().strip();ck('remote branch',remote.split()[0]==commit)
pr=json.loads(subprocess.check_output(['gh','pr','view','21','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,isDraft,state,url']));ck('remote PR21',pr['headRefOid']==commit and pr['state']=='OPEN' and pr['isDraft'])
ck('canonical unchanged during check',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()})
write('CHECKS.json',{'checks':checks,'pins':pins,'chain':snap['proposals'],'completed':counts,'remote_ls_remote':remote,'remote_pr':pr})
write('FINAL_RECEIPT.json',{'verdict':'PASS_BOUNDED_ACTUAL_SUCCESSOR_AND_PUBLICATION','actual_snapshot_sha256':target,'proposal_sha256':proposal,'authorization_sha256':sha(auth),'publication_receipt_sha256':sha(D/'PUBLICATION_RECEIPT.json'),'commit':commit,'pr':pr,'independent_checks':'Exact authority and coordinator committed blob; current/owner; 13-proposal readonly native replay; reviewed predicted snapshot identity; both export manifests/files/coverage/layer records; all package local and Git blobs; remote branch and PR HEAD; canonical unchanged during invocation.','producer_report_only':'Idempotent resubmit receipt authenticated, not rerun; export generation not rerun. Independently checked existing export bytes and content.','preserved_qualifications':prior['preserved_qualifications'],'prior_qualifications':prior['prior_qualifications'],'historical_lock_exception':'Prior operational lock exceptions remain historical; current entire canonical tree before/after checked.','scope':'Same reviewed 20 Sotah 6a:1 through 6b:1; no new semantic review or next-scope inspection. Original351 REWORK_TARGETED and364 candidate PASS retained.','new_credits':0,'admission':False,'eligibility':False,'canonical_mutations':False,'publication':'Draft unmerged PR; no whole-tractate admission. All131package members checked. Original354failed audit and additive corrected audit preserved, plus351 and364 repair qualifications; prior301/310 binding inherited.', 'next_scope':'Readiness only; no next-scope source accessed.'})
write('HASH_MANIFEST.json',{'files':{f.name:sha(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='HASH_MANIFEST.json'}})
print('RECEIPT',sha(O/'FINAL_RECEIPT.json'));print('MANIFEST',sha(O/'HASH_MANIFEST.json'))
