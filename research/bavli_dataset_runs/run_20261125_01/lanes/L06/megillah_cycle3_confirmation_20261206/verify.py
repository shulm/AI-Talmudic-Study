from pathlib import Path
import json,hashlib,sys,subprocess,collections,datetime
O=Path(__file__).parent;R=O.parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');J=B/'bavli_megillah';D=B/'megillah_cycle3_detached_20261203';P=D/'promotion_20261203';C=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');A=C/'research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/MEGILLAH_CYCLE3_PROMOTION_AUTHORIZATION_026.json';target='83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484';pins={};checks=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):pins[str(p)]=sha(p);return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def pin(p,h):ck('pin '+str(p),sha(p)==h);pins[str(p)]=h
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pin(A,'f8eb032dd5b728f7024f09ce81d8edce0ae30a2df35a980385f5cfe0cfb61666');a=rd(A);ck('authority committed blob',subprocess.check_output(['git','-C',str(C),'show','76e42967:'+A.relative_to(C).as_posix()])==A.read_bytes());ck('authority ancestor',subprocess.run(['git','-C',str(C),'merge-base','--is-ancestor','76e42967','HEAD']).returncode==0);ck('local authorization identity',(P/'authorization.json').read_bytes()==A.read_bytes())
pin(P/'RESULT.json','d040e28cf745c2ebedd6c12f471102742a07acebb4afcb485883740e8dd34823');pin(P/'receipt_manifest.json','1fc9f93d6862aba7ace0b6121be85ebaa8bd552554766542f056b15d38366950');result=rd(P/'RESULT.json')
for f,h in rd(P/'receipt_manifest.json')['files'].items():pin(Path(f) if Path(f).is_absolute() else P/f,h)
for folder in ['delegated393_intake','delegated401_intake']:
 m=rd(R/folder/'MANIFEST.json')
 for f,h in m.get('files',m).items():pin(R/folder/f,h)
review=rd(R/'delegated401_intake/audit.json');expected=review['ordered_detached_proposals'];ck('review exact target',review['candidate_sha256']==target);ck('authority target owner',a['expected_final_snapshot_sha256']==target and a['owner']=={'owner':'/root/bava_kamma_owner','epoch':2});ck('authority proposal identities',all(h in json.dumps(a['ordered_proposals']) for h in expected))
before={str(p):sha(p) for p in J.rglob('*') if p.is_file()};ck('current target',rd(J/'CURRENT.json')['snapshot_sha256']==target);ck('owner retained',rd(J/'OWNER.json')==a['owner']);snap=rd(J/'snapshots'/(target+'.json'));pin(J/'snapshots'/(target+'.json'),target);ck('reviewed candidate bytes',(J/'snapshots'/(target+'.json')).read_bytes()==(D/'repair_v2/candidate_snapshot.json').read_bytes())
runnerdir=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');pin(runnerdir/'runner.py','b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');sys.path.insert(0,str(runnerdir));import runner
job,segs=runner.load(J);state=runner.empty()
for h in snap['proposals']:
 p=J/'proposals'/(h+'.json');pin(p,h);q=rd(p);old=state['proposals'];state=runner.validate_apply(state,q,segs,job);state['proposals']=old+[h]
ck('34 actual native replay exact bytes',len(snap['proposals'])==34 and snap['proposals'][-3:]==expected and runner.encoded(state)==(J/'snapshots'/(target+'.json')).read_bytes());counts=collections.Counter(x['layer'] for x in state['coverage'] if x['extraction_state']=='completed');ck('380 each8',len(counts)==8 and set(counts.values())=={380})
receipts=[]
for i,h in enumerate(expected,1):
 s=rd(P/f'submit_{i}.json');idem=rd(P/f'idempotent_{i}.json');ck('idempotent final pointer '+str(i),idem=={'idempotent':True,'snapshot_sha256':target});receipts.append({'submit':s,'idempotent':idem})
 final=result['actual_intermediate_snapshots'][i-1] if i<3 else target;ck('submit exact successor '+str(i),final in json.dumps(s));pin(J/'snapshots'/(final+'.json'),final);ss=rd(J/'snapshots'/(final+'.json'));ck('intermediate chain '+str(i),ss['proposals']==snap['proposals'][:31+i])
for name in ['export_v1','export_v2']:
 e=P/name;pin(e/'manifest.json','b0c2d436d614c523d85cfec9a7d9b558b02aa0ac57feec05901e3ee583ba6c5d');m=rd(e/'manifest.json');ck(name+' target',m['snapshot_sha256']==target)
 for f,h in result['export_files'].items():pin(e/f,h)
 ck(name+' coverage replay',rd(e/'coverage.json')==state['coverage'])
 for layer in ['structure','utterances','claims','positions','attributions','questions','edges']:
  rows=[json.loads(t) for t in (e/(layer+'.jsonl')).read_text(encoding='utf8').splitlines()];ck(name+' '+layer,rows==[x for x in state['records'] if x['layer']==layer])
ck('canonical immutable during verification',before=={str(p):sha(p) for p in J.rglob('*') if p.is_file()})
save('PRELIMINARY_RECEIPT.json',{'status':'PASS_BOUNDED_ACTUAL_SUCCESSOR_PUBLICATION_PENDING','snapshot_sha256':target,'owner':a['owner'],'counts':counts,'chain':snap['proposals'],'authorization_sha256':sha(A),'independent_checks':checks,'submission_and_idempotence_receipts':receipts,'idempotence_limit':'Authenticated three existing receipts and current final pointer; no submit/resubmit performed by this reviewer.','review401_sha256':sha(R/'delegated401_intake/audit.json'),'semantic_recheck_attributed':review['attributed_semantic_recheck'],'retained_limits':review['limitations'],'chronology':result['chronology_qualification'],'publication':'PENDING exact PR24 commit/package/remote checks; preliminary actual only.','new_credits':0,'admission':False,'eligibility':False,'canonical_writes':0,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});save('INPUT_HASHES.json',pins);save('PRELIMINARY_MANIFEST.json',{'files':{p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='PRELIMINARY_MANIFEST.json'}});print('RECEIPT',sha(O/'PRELIMINARY_RECEIPT.json'));print('MANIFEST',sha(O/'PRELIMINARY_MANIFEST.json'))
