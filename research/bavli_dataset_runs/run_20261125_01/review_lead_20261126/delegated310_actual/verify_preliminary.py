from pathlib import Path
import json,hashlib,sys,subprocess,collections
O=Path(__file__).parent;R=O.parent;D=Path('F:/Sefaria_QA/readiness_20261202_cycle3/L02_sotah');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');W=Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L02/sotah_20261202_cycle3';C=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');auth=C/'research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/SOTAH_CYCLE3_PROMOTION_AUTHORIZATION_008.json';commit='06a1c07fba86e877a66152acbb4ac67ff5ffe92f';target='dd0882d98b12fd664931943d42991dd71a64ebd6c4627e428356cf514b39f32a';proposal='5b82faf4d6fb9c319b3d87ff0109ec4453c3a344abf43e5d59e25ca901c25f0a';checks=[];pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):pins[str(p)]=sha(p);return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def write(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(w,*args):return subprocess.check_output(['git','-C',str(w),*args])
a=read(auth);ck('authority pin',sha(auth)=='336fb9093cb9b40d67ac16f8cf6ac7ffab4a8ffc44bc18240dd8820b2f2f6445');ck('authority exact',a['proposal_sha256']==proposal and a['expected_snapshot_sha256']==target and a['owner']=='/root/sanhedrin' and a['epoch']==4)
ck('coordinator committed authorization',git(C,'show','1e4a92ee:'+auth.relative_to(C).as_posix())==auth.read_bytes())
actual=read(D/'promoted/ACTUAL_PROMOTION_RECEIPT.json')
for f,h in actual['files'].items():ck('promoted '+f,sha(D/'promoted'/f)==h);pins[str(D/'promoted'/f)]=h
for folder,manifest in [('delegated301_comparison','HASH_MANIFEST.json'),('delegated310_recheck','HASH_MANIFEST.json'),('delegated285_source','immutable_manifest.json')]:
 m=read(R/folder/manifest)
 entries=m['files'].items() if isinstance(m['files'],dict) else [(x['path'],x['sha256']) for x in m['files']]
 for f,h in entries:ck('preserved '+folder+'/'+f,sha(Path(f) if Path(f).is_absolute() else R/folder/f)==h)
prior=read(R/'delegated310_recheck/VERDICT.json');mech=read(R/'delegated310_recheck/MECHANICAL_CHECKS.json')
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()};ck('current exact',read(J/'CURRENT.json')['snapshot_sha256']==target);ck('owner exact',read(J/'OWNER.json')=={'epoch':4,'owner':'/root/sanhedrin'});snap=read(J/'snapshots'/(target+'.json'));ck('snapshot identity',sha(J/'snapshots'/(target+'.json'))==target==sha(D/'detached/v2/predicted_snapshot_v2.json'));ck('proposal identity',sha(J/'proposals'/(proposal+'.json'))==proposal==sha(D/'detached/v2/candidate_epoch4_v2.json'))
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1');sys.path.insert(0,str(rd));import runner as run
j,segs=run.load(J);state=run.empty()
for h in snap['proposals']:
 q=read(J/'proposals'/(h+'.json'));ck('chain hash '+h,sha(J/'proposals'/(h+'.json'))==h);prev=state['proposals'];state=run.validate_apply(state,q,segs,j);state['proposals']=prev+[h]
ck('12 chain exact replay',len(snap['proposals'])==12 and snap['proposals'][-1]==proposal and run.encoded(state)==(J/'snapshots'/(target+'.json')).read_bytes())
counts=collections.Counter(c['layer'] for c in state['coverage'] if c['extraction_state']=='completed');ck('161 each layer',len(counts)==8 and set(counts.values())=={161})
for ex in actual['exports']:
 ep=Path(ex['path']);m=read(ep/'manifest.json');ck('export manifest',sha(ep/'manifest.json')==ex['manifest_sha256']);ck('export snapshot',m['snapshot_sha256']==target)
 for f,h in ex['files'].items():ck('export '+str(ep/f),sha(ep/f)==h)
 ck('export coverage equals replay',read(ep/'coverage.json')==state['coverage'])
 for layer in ['structure','utterances','claims','positions','attributions','questions','edges']:
  rows=[json.loads(t) for t in (ep/(layer+'.jsonl')).read_text(encoding='utf8').splitlines()];ck('export records '+layer,rows==[r for r in state['records'] if r['layer']==layer])
ck('two exports same inventory',actual['exports'][0]['files']==actual['exports'][1]['files'])
ck('canonical unchanged during check',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()})
write('PRELIMINARY_CHECKS.json',{'checks':checks,'pins':pins,'chain':snap['proposals'],'completed':counts})
write('PRELIMINARY_RECEIPT.json',{'verdict':'PASS_ACTUAL_SUCCESSOR_PUBLICATION_PENDING','actual_snapshot_sha256':target,'proposal_sha256':proposal,'authorization_sha256':sha(auth),'actual_promotion_receipt_sha256':sha(D/'promoted/ACTUAL_PROMOTION_RECEIPT.json'),'independent_checks':'Exact authority and coordinator committed blob at1e4a92ee; current/owner; full12proposal readonly native replay; reviewed predicted snapshot identity; both export manifests/files/coverage/layer records; canonical unchanged during invocation.','producer_report_only':'Idempotent resubmit receipt authenticated, not rerun; export generation not rerun. Existing exports independently compared with replay.','publication':'Pending: publication receipt absent at initial inventory; no package/Git/remote publication verdict in this preliminary receipt.','preserved_qualifications':prior['preserved_limitations'],'preserved_uncertainty':prior['preserved_uncertainty'],'historical_lock_exception':mech['historical_lock_differences'],'scope':'Same reviewed20 Sotah5a14-5b12; source6a1 context completion no new core. Original301/285 and310 retained; no new semantic or next-scope inspection.','new_credits':0,'admission':False,'eligibility':False,'canonical_mutations':False})
write('PRELIMINARY_HASH_MANIFEST.json',{'files':{f.name:sha(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='PRELIMINARY_HASH_MANIFEST.json'}})
print('PRELIMINARY',sha(O/'PRELIMINARY_RECEIPT.json'));print('MANIFEST',sha(O/'PRELIMINARY_HASH_MANIFEST.json'))
