import json,hashlib,subprocess,runpy
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L06/megillah_promotion_20261202';B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');E=B/'megillah_next20_detached_20261202/promotion_20261202';J=B/'bavli_megillah';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(P/'ARTIFACT_HASHES.json','fd166826f07914da36ecb68e6556ce287da2de63cabfb37abf67be8570231e8d');files=rd(P/'ARTIFACT_HASHES.json')['files'];assert len(files)==145
for f,h in files.items():pin(P/f,h)
pin(E/'RESULT.json','bbab97e2b9394910f3b48306a9bc36ffc88bde6b33ec45271dc463f2c16a2d8d');pin(E/'receipt_manifest.json','a2514f457fac87e20a5205d90725bd4091a4bbc85e6dbc18d92a44a4befe4f7a')
for f,h in rd(E/'receipt_manifest.json')['files'].items():pin(E/f,h)
a=rd(P/'MEGILLAH_PROMOTION_AUTHORIZATION_010.json');pin(P/'MEGILLAH_PROMOTION_AUTHORIZATION_010.json','0bbf32a1f94d9c22f41750df147b89502de56708fdbc5593313091eba975a17c');res=rd(E/'RESULT.json');pre=rd(E/'preflight.json')
for f,h in pre['original_artifacts'].items():pin(f,h)
owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');assert owner=={'owner':'/root/bava_kamma_owner','epoch':2};assert current['snapshot_sha256']==a['final_snapshot_sha256']==res['final_snapshot_sha256'];pin(J/'snapshots'/f"{current['snapshot_sha256']}.json",current['snapshot_sha256']);state=rd(J/'snapshots'/f"{current['snapshot_sha256']}.json");assert len(state['proposals'])==30
assert state['proposals'][-2:]==[x['proposal_sha256'] for x in a['ordered_proposals']]
for x in a['ordered_proposals']:pin(x['proposal_path'],x['proposal_sha256'])
assert res['reader_findings']==a['mandatory_reader_findings'] and res['differences']==a['mandatory_differences'] and res['qualifications']==a['mandatory_qualifications']
for n in [330,332,336]:
 manifest=rd(P/f'global_review/delegated{n}_intake/MANIFEST.json');entries={x['path']:x['sha256'] for x in manifest['files']} if 'files' in manifest else manifest
 for f,h in entries.items():pin(P/f'global_review/delegated{n}_intake'/f,h);pin(R/f'delegated{n}_intake'/f,h)
runner=W/'research/bavli_production_v1/runner.py';pin(runner,pre['runner_sha256']);ns=runpy.run_path(str(runner),run_name='independent_readonly_346');job,segments=ns['load'](J);s=ns['empty']();chain=[]
for h in state['proposals']:
 pin(J/'proposals'/f'{h}.json',h);proposal=rd(J/'proposals'/f'{h}.json');previous=s['proposals'];s=ns['validate_apply'](s,proposal,segments,job);s['proposals']=previous+[h];chain.append({'proposal_sha256':h,'snapshot_sha256':H(ns['encoded'](s))})
assert ns['encoded'](s)==ns['encoded'](state);assert chain[-3]['snapshot_sha256']==a['base_snapshot_sha256']
for c,x in zip(chain[-2:],a['ordered_proposals']):assert c['snapshot_sha256']==x['expected_snapshot_sha256']
coverage=ns['report'](s,segments);assert set(coverage['completed_by_layer'].values())=={340};assert set(coverage['next_unprocessed_by_layer'].values())=={'Megillah 10b:5'}
# Reconstruct native export bytes in memory, never invoking export/lock on canonical job.
enc=ns['encoded'];out={l+'.jsonl':b''.join(enc(r) for r in s['records'] if r['layer']==l) for l in ns['LAYERS'][:-1]};out['coverage.json']=enc(s['coverage']);out['qualification.json']=enc(dict(snapshot_sha256=current['snapshot_sha256'],ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));out['unresolved.json']=enc([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];out['per_sugya/'+H(sug['id'].encode())+'.json']=enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
exp=dict(snapshot_sha256=current['snapshot_sha256'],**coverage,files={f:H(b) for f,b in sorted(out.items())});out['manifest.json']=enc(exp)
for f,b in out.items():
 assert (E/'export_v1'/f).read_bytes()==b==(E/'export_v2'/f).read_bytes()
assert H(out['manifest.json'])=='baff536f79373474f700e17d5e06012c8709095350b8ba3add59f66db1ce5166'
head=subprocess.check_output(['git','-C',str(W),'rev-parse','284eca37']).decode().strip();assert head=='284eca37ca5c86f411b6051744b60503b7a3c104';gitfiles={**files,'ARTIFACT_HASHES.json':pins[str(P/'ARTIFACT_HASHES.json')]}
for f,h in gitfiles.items():assert H(subprocess.check_output(['git','-C',str(W),'show',head+':'+(P/f).relative_to(W).as_posix()]))==h
remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/codex/bavli-l06-production-20261126']).decode().strip();assert remote.split()[0]==head
pr=json.loads(subprocess.check_output(['gh','pr','view','24','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,isDraft,state,mergedAt,url']));assert pr['headRefOid']==head and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
assert rd(J/'CURRENT.json')==current and rd(J/'OWNER.json')==owner
result={'status':'PASS_ACTUAL_SUCCESSOR_AND_DRAFT_PUBLICATION_BOUNDED','authority':a,'actual_owner':owner,'actual_snapshot_sha256':current['snapshot_sha256'],'native_readonly_replay':chain,'coverage':coverage,'native_export_reconstructed_files':len(out),'package_listed_files':len(files),'git_blobs_verified':len(gitfiles),'remote_branch':remote,'pull_request':pr,'preserved_reader_findings':res['reader_findings'],'preserved_differences':res['differences'],'preserved_qualifications':res['qualifications'],'root342':rd(P/'global_review/REPAIR_DISPOSITIONS_342.json'),'limits':['Replay used native load/validate_apply in memory without invoking canonical lock, submit or export. No canonical writes.','Prior idempotent resubmission receipts hash-verified, not resubmitted here.','330 original graph/tail failures, narrative typed-matrix gap, comparator missed checks,332 and336 distinctions remain frozen.','No semantic certification, admission, eligibility change or new credit. Next10b5–24 readiness only; no review start.'],'source_credit':0,'comparison_credit':0,'admission':False,'canonical_writes':False}
(O/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(result['status'],len(out),len(files))

