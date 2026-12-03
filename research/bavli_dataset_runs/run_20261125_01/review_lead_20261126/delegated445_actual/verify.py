import json,hashlib,runpy,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/l01-production-20261125/AI Talmudic Study');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L01';P=L/'promotion034_20261203';Q=L/'promotion034_checks_20261203';B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01');E=B/'promotion034_20261203';J=B/'bavli_bekhorot';H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
pin(P/'ACTUAL_SUBMIT_RECEIPT.json','b87e732769753245f73d5fadd3c2643476bae69ddc2a5f64711bdc70401005fe');pin(P/'BEKHOROT_PROMOTION_AUTHORIZATION_034.json','995225a0a38a92b8a05f1c2e94a6adfd008da985f925cdc9c572c36563bca968');receipt=rd(P/'ACTUAL_SUBMIT_RECEIPT.json');auth=rd(P/'BEKHOROT_PROMOTION_AUTHORIZATION_034.json');ap='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/BEKHOROT_PROMOTION_AUTHORIZATION_034.json';assert subprocess.check_output(['git','-C',str(G),'show','a4a7beaf:'+ap])==(P/'BEKHOROT_PROMOTION_AUTHORIZATION_034.json').read_bytes()
for directory,name in [(P,'PACKAGE_HASHES.json'),(Q,'MANIFEST.json')]:
 for f,h in rd(directory/name).items():pin(directory/f,h)
priorpath=O.parent/'delegated434_intake';pin(priorpath/'MANIFEST.json','29a5fb068c13105ce1a8ce69441edd998284229e2cb89c6c24f959493542230e')
for f,h in rd(priorpath/'MANIFEST.json')['files'].items():pin(priorpath/f,h)
prior=rd(priorpath/'audit.json')
for p,h in rd(priorpath/'INPUT_HASHES.json').items():
 if Path(p) not in [J/'CURRENT.json',J/'OWNER.json']:pin(p,h)
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(runner),run_name='independent445');before={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};owner=rd(J/'OWNER.json');cur=rd(J/'CURRENT.json');assert owner==receipt['owner']=={'owner':'/root/l01_bekhorot','epoch':2};assert cur['snapshot_sha256']==receipt['actual']['snapshot_sha256']==prior['candidate_sha256'];job,segments=ns['load'](J);actual=ns['current'](J);assert len(actual['proposals'])==39 and 'a9196408f52136a6399464b071371b469a3f55035224f7c5ad06e54eaa847f9b' not in actual['proposals'];s=ns['empty']();chain=[]
for h in actual['proposals']:
 p=J/'proposals'/f'{h}.json';pin(p,h);hist=s['proposals'];s=ns['validate_apply'](s,rd(p),segments,job);s['proposals']=hist+[h];chain.append({'proposal_sha256':h,'snapshot_sha256':H(ns['encoded'](s))})
assert ns['encoded'](s)==ns['encoded'](actual);assert chain[-2]['snapshot_sha256']=='7c1177a70785e137fc37f6d0ebaf407ec725642247ba1c8369202858ebffeb64';assert chain[-1]['proposal_sha256']==receipt['actual']['proposal_sha256']=='aaaaabf0ab273ca3040433667f10601b23c7af582540f0bb1d31838aef723365';coverage=ns['report'](s,segments);assert coverage==receipt['actual']['coverage'] and set(coverage['completed_by_layer'].values())=={581};idem=rd(P/'IDEMPOTENCY.json');assert idem['idempotent'] and idem['snapshot_sha256']==cur['snapshot_sha256']
enc=ns['encoded'];out={l+'.jsonl':b''.join(enc(r) for r in s['records'] if r['layer']==l) for l in ns['LAYERS'][:-1]};out['coverage.json']=enc(s['coverage']);out['qualification.json']=enc(dict(snapshot_sha256=cur['snapshot_sha256'],ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));out['unresolved.json']=enc([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];out['per_sugya/'+H(sug['id'].encode())+'.json']=enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
exp=dict(snapshot_sha256=cur['snapshot_sha256'],**coverage,files={f:H(b) for f,b in sorted(out.items())});out['manifest.json']=enc(exp);assert H(out['manifest.json'])=='a0938155e2810e29007e3f3a61c87199bef856c4c2a72d7e9e6d899b6fa5f4a4'
for directory in [E/'export_a',E/'export_b',P/'export']:
 assert {p.relative_to(directory).as_posix() for p in directory.rglob('*') if p.is_file()}==set(out)
 for f,b in out.items():assert (directory/f).read_bytes()==b
commits=[subprocess.check_output(['git','-C',str(W),'rev-parse',c]).decode().strip() for c in ['775c5439','14bc2437']];subprocess.check_call(['git','-C',str(W),'merge-base','--is-ancestor',*commits]);counts={}
for commit,dirs in [(commits[0],[P]),(commits[1],[P,Q])]:
 count=0
 for directory in dirs:
  files=subprocess.check_output(['git','-C',str(W),'ls-tree','-r','--name-only',commit,'--',directory.relative_to(W).as_posix()]).decode().splitlines()
  for f in files:assert subprocess.check_output(['git','-C',str(W),'show',commit+':'+f])==(W/f).read_bytes();count+=1
 counts[commit]=count
pr=json.loads(subprocess.check_output(['gh','pr','view','23','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,state,isDraft,mergedAt,body,url']));assert pr['headRefOid']==commits[-1] and pr['state']=='OPEN' and pr['isDraft'] and pr['mergedAt'] is None;remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/'+pr['headRefName']]).decode().strip();assert remote.split()[0]==commits[-1]
assert before=={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()}
result={'status':'PASS_ACTUAL_R1_ONLY_AND_TWO_STAGE_DRAFT_PUBLICATION_BOUNDED','actual_snapshot_sha256':cur['snapshot_sha256'],'owner':owner,'authority':auth,'receipt':receipt,'own_full39_native_chain':chain,'original_candidate_absent':True,'coverage':coverage,'idempotence_receipt_not_resubmitted':idem,'export_payload_files':len(out)-1,'export_total_files':len(out),'export_manifest_sha256':H(out['manifest.json']),'publication_chronology_git_blob_counts':counts,'pull_request':pr,'remote_branch':remote,'canonical_files_unchanged':len(before),'prior434_unchanged':prior,'lane_supporting_checks':{'actual':rd(Q/'INDEPENDENT_ACTUAL_CHECK.json'),'publication':rd(Q/'INDEPENDENT_PUBLICATION_CHECK.json')},'source_credit':0,'comparison_credit':0,'canonical_writes':0,'admission':False,'limits':['Own39 native actual replay newly performed;434 remains historically base+candidate only.','Original unsubmitted candidate absent; revisedR1 follows exact38base561 only.','Idempotence receipt verified without resubmission; exports rebuilt in memory without canonical export invocation.','ACCEPT_PARTIAL_WITH_EXCEPTIONS; D06 lead postcomparison overlay, original reader deficiency, local context aliases, prior producer exposure, open continuation and chronology limits all retained.','No semantic reread/certification or new source/comparison credit.']}
for name,x in [('checks.json',result),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
print(result['status'],len(out),counts,flush=True)
