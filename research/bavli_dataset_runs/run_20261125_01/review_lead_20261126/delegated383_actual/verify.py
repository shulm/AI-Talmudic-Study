import json,hashlib,runpy,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/l01-production-20261125/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L01';P=L/'promotion014_20261203';Q=L/'promotion014_checks_20261203';B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01');E=B/'promotion014_20261203';J=B/'bavli_bekhorot';H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(P/'ACTUAL_SUBMIT_RECEIPT.json','ef03a47a027cfa32be636c4f3b736b9cbf2d974e26e86c8b07fb027ea11fe1d2');receipt=rd(P/'ACTUAL_SUBMIT_RECEIPT.json');a=rd(P/'BEKHOROT_R2_PROMOTION_AUTHORIZATION_014.json');pin(P/'BEKHOROT_R2_PROMOTION_AUTHORIZATION_014.json','fabbb3494fa6cc49f580d948ec680b0de74f6951ed52583c563ec1534c6372c2');assert subprocess.check_output(['git','show','489cfebb:research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/BEKHOROT_R2_PROMOTION_AUTHORIZATION_014.json'])==(P/'BEKHOROT_R2_PROMOTION_AUTHORIZATION_014.json').read_bytes()
for directory,name in [(P,'PACKAGE_HASHES.json'),(Q,'MANIFEST.json')]:
 for f,h in rd(directory/name).items():pin(directory/f,h)
for n in [366,373]:
 directory=R/('delegated366_intake' if n==366 else 'delegated373_recheck')
 for f,h in rd(directory/'MANIFEST.json').items():pin(directory/f,h)
prior=rd(R/'delegated366_intake/audit.json');correction=rd(R/'delegated373_recheck/audit.json');before={str(p.relative_to(J)):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');assert owner=={'owner':'/root/l01_bekhorot','epoch':2};assert current['snapshot_sha256']==receipt['actual']['snapshot_sha256']==correction['expected_native_post_submit_sha256'];runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(runner),run_name='independent_readonly383');job,segments=ns['load'](J);state=ns['current'](J);s=ns['empty']();chain=[];assert len(state['proposals'])==38
for h in state['proposals']:
 pin(J/'proposals'/f'{h}.json',h);proposal=rd(J/'proposals'/f'{h}.json');history=s['proposals'];s=ns['validate_apply'](s,proposal,segments,job);s['proposals']=history+[h];chain.append({'proposal_sha256':h,'snapshot_sha256':H(ns['encoded'](s))})
assert ns['encoded'](s)==ns['encoded'](state);assert state['proposals'][-1]==receipt['actual']['proposal_sha256']=='cd5ea9eadb0bca213edf424c5a1230b065c199c61e51da99746f513b0f64867a';coverage=ns['report'](s,segments);assert set(coverage['completed_by_layer'].values())=={561};assert coverage==receipt['actual']['coverage'];idem=rd(P/'IDEMPOTENCY.json');assert idem['idempotent'] and idem['snapshot_sha256']==current['snapshot_sha256']
enc=ns['encoded'];out={l+'.jsonl':b''.join(enc(r) for r in s['records'] if r['layer']==l) for l in ns['LAYERS'][:-1]};out['coverage.json']=enc(s['coverage']);out['qualification.json']=enc(dict(snapshot_sha256=current['snapshot_sha256'],ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));out['unresolved.json']=enc([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];out['per_sugya/'+H(sug['id'].encode())+'.json']=enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
exp=dict(snapshot_sha256=current['snapshot_sha256'],**coverage,files={f:H(b) for f,b in sorted(out.items())});out['manifest.json']=enc(exp)
for f,b in out.items():
 assert (E/'export_a'/f).read_bytes()==b==(E/'export_b'/f).read_bytes()
assert H(out['manifest.json'])=='6687e10ab72e9581b044e75c82afa75c73fcc72d1e9282e14c9d0f96fd2c94f9'
commits=[subprocess.check_output(['git','-C',str(W),'rev-parse',c]).decode().strip() for c in ['c74eef7b','cf2a3668']];subprocess.check_call(['git','-C',str(W),'merge-base','--is-ancestor',commits[0],commits[1]]);blob_counts={}
for commit,dirs in [(commits[0],[P]),(commits[1],[P,Q])]:
 count=0
 for directory in dirs:
  files=subprocess.check_output(['git','-C',str(W),'ls-tree','-r','--name-only',commit,'--',directory.relative_to(W).as_posix()]).decode().splitlines()
  for f in files:assert subprocess.check_output(['git','-C',str(W),'show',commit+':'+f])==(W/f).read_bytes();count+=1
 blob_counts[commit]=count
pr=json.loads(subprocess.check_output(['gh','pr','view','23','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,state,isDraft,mergedAt,body,url']));assert pr['headRefOid']==commits[-1] and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None;remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/'+pr['headRefName']]).decode().strip();assert remote.split()[0]==commits[-1]
after={str(p.relative_to(J)):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};assert before==after
result={'status':'PASS_ACTUAL_SUCCESSOR_AND_TWO_STAGE_DRAFT_PUBLICATION_BOUNDED','actual_snapshot_sha256':current['snapshot_sha256'],'owner':owner,'authority':a,'actual_receipt':receipt,'native38_chain':chain,'coverage':coverage,'idempotence_receipt_attributed_not_resubmitted':idem,'exports_each':len(out),'export_manifest_sha256':H(out['manifest.json']),'canonical_files_unchanged':len(before),'publication_chronology_git_blob_counts':blob_counts,'remote_branch':remote,'pull_request':pr,'prior366_source_format_limits':prior['source_format_limits'],'prior366_r2_qualifications':prior['r2_verdict'],'prior373_correction':correction,'lane_supporting_actual':rd(Q/'INDEPENDENT_ACTUAL_CHECK.json'),'lane_supporting_publication':rd(Q/'INDEPENDENT_PUBLICATION_CHECK.json'),'source_credit':0,'comparison_credit':0,'admission':False,'canonical_writes':False,'limits':['Own native38chain and in-memory export reconstruction; no lock/submit/export writes.','Initial36bc preappend mislabel/root failed assertion and373 correction remain frozen;366 no-native claim remains historical.','Custom reader format is not production schema/tail certification; all prior reader and producer exceptions remain.','Two publication stages preserved, not overwritten; draft unmerged. No semantic reread, new credit, admission or eligibility change.']}
(O/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(result['status'],len(out),blob_counts)
