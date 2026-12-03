import json,hashlib,subprocess,runpy
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study');B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');E=B/'megillah_cycle2_detached_20261202/promotion_20261203';J=B/'bavli_megillah';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(E/'RESULT.json','3377206c74176c3b25cf69af040b94a162b95207a801ad3813ffaa8997891374');pin(E/'receipt_manifest.json','c55c9cdb73c260aebfb93e779bed87c0151e4b01bfee1c71e30ae82334ae39c0')
for f,h in rd(E/'receipt_manifest.json')['files'].items():pin(E/f,h)
a=rd(E/'authorization.json');pin(E/'authorization.json','0b8078b832d9e63ca7b89b590e418059c737cce31cae0c51fd55bd3e6f00c0db');assert subprocess.check_output(['git','show','ba44d859:research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/MEGILLAH_CYCLE2_PROMOTION_AUTHORIZATION_013.json'])==(E/'authorization.json').read_bytes();pin(a['verification_path'],a['verification_sha256']);verification=rd(a['verification_path']);res=rd(E/'RESULT.json');pre=rd(E/'preflight.json')
for f,h in pre['original_artifact_hashes'].items():pin(f,h)
assert res['mandatory_bounded_verdict']==a['mandatory_bounded_verdict'];assert a['canonical_promotion_authorized'] and not a['admission'] and not a['ml_eligible'];pin(a['proposal_path'],a['proposal_sha256'])
intakes={}
for n in [356,360]:
 q=R/f'delegated{n}_intake';m=rd(q/'MANIFEST.json');intakes[str(n)]=pins[str(q/'MANIFEST.json')];entries=m.get('files',m)
 if isinstance(entries,list):entries={x.get('path',x.get('file')):x['sha256'] for x in entries}
 for f,h in entries.items():pin(q/f,h)
owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');assert owner==a['owner'];assert current['snapshot_sha256']==a['expected_final_snapshot_sha256']==res['final_snapshot_sha256'];state=rd(J/'snapshots'/f"{current['snapshot_sha256']}.json");assert len(state['proposals'])==31 and state['proposals'][-1]==a['proposal_sha256'];runner=W/'research/bavli_production_v1/runner.py';pin(runner,pre['runner_sha256']);ns=runpy.run_path(str(runner),run_name='independent_readonly_371');job,segments=ns['load'](J);s=ns['empty']();chain=[]
for h in state['proposals']:
 pin(J/'proposals'/f'{h}.json',h);proposal=rd(J/'proposals'/f'{h}.json');previous=s['proposals'];s=ns['validate_apply'](s,proposal,segments,job);s['proposals']=previous+[h];chain.append({'proposal_sha256':h,'snapshot_sha256':H(ns['encoded'](s))})
assert ns['encoded'](s)==ns['encoded'](state);assert chain[-2]['snapshot_sha256']==a['base_snapshot_sha256'];assert H(ns['encoded'](s))==current['snapshot_sha256'];coverage=ns['report'](s,segments);assert set(coverage['completed_by_layer'].values())=={360};assert set(coverage['next_unprocessed_by_layer'].values())=={'Megillah 10b:25'}
enc=ns['encoded'];out={l+'.jsonl':b''.join(enc(r) for r in s['records'] if r['layer']==l) for l in ns['LAYERS'][:-1]};out['coverage.json']=enc(s['coverage']);out['qualification.json']=enc(dict(snapshot_sha256=current['snapshot_sha256'],ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));out['unresolved.json']=enc([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];out['per_sugya/'+H(sug['id'].encode())+'.json']=enc(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
exp=dict(snapshot_sha256=current['snapshot_sha256'],**coverage,files={f:H(b) for f,b in sorted(out.items())});out['manifest.json']=enc(exp)
for f,b in out.items():
 assert (E/'export_v1'/f).read_bytes()==b==(E/'export_v2'/f).read_bytes()
assert H(out['manifest.json'])=='550644975a1418930a5de53c0ca8ced0c9e7bf0ebed74ec8066390e8e3144f27'
idem=rd(E/'idempotent_resubmit.json');assert idem['idempotent'] and idem['snapshot_sha256']==current['snapshot_sha256'];submit=rd(E/'submit.json');assert submit['snapshot_sha256']==current['snapshot_sha256'] and submit['proposal_sha256']==a['proposal_sha256'];assert rd(J/'CURRENT.json')==current and rd(J/'OWNER.json')==owner
result={'status':'PASS_ACTUAL_SUCCESSOR_PRELIMINARY_PUBLICATION_PENDING','authority':a,'authority_commit':'ba44d859','actual_owner':owner,'actual_snapshot_sha256':current['snapshot_sha256'],'native_readonly_replay':chain,'coverage':coverage,'export_reconstructed_files':len(out),'export_manifest_sha256':H(out['manifest.json']),'source356_comparison360_manifests':intakes,'mandatory_bounded_verdict':res['mandatory_bounded_verdict'],'inherited_qualifications':res['inherited_qualifications'],'coordinator_verification_bound':verification,'idempotence_receipt_attributed_not_resubmitted':idem,'publication_verified':False,'source_credit':0,'comparison_credit':0,'admission':False,'canonical_writes':False,'limits':['Native load/validate_apply replay and export reconstruction occurred in memory; no canonical locks/submits/export writes.','Publication pending; no PR head/package verification claimed.','C2_R1, inherited R1-R3/D1-D7, original duplicate David IDs, source errors, zero/boundary/occurrence qualifications preserved.','No semantic reread, scholarly certification, admission, eligibility expansion or new credit.']}
(O/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(result['status'],len(out))
