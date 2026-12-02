import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle4_20261202');P=V/'promoted';C=P/'successor_chain';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins=rd(R/'delegated305_comparison/INTEGRITY.json')['pins'];pins[str(R/'delegated305_comparison/MANIFEST.json')]='608e6bd390556d5bfb343e60ae4a84093478f52e9f685ee614bc6d9b385db131';pins[str(P/'AUTHORIZATION.json')]='a394180be6e6238a1a0125667452f0d0c62b337d81f78cf9d6cb57cad0ddd4e3'
for p,v in pins.items():assert h(Path(p))==v,(p,h(Path(p)))
for folder in ['delegated305_comparison']:
 for f,v in rd(R/folder/'MANIFEST.json')['files'].items():assert h(R/folder/f)==v
for folder in []:
 for f,v in rd(R/folder/'immutable_manifest.json')['files'].items():assert h(R/folder/f)==v
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');spec=importlib.util.spec_from_file_location('runner253',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sh='17f4da252a28ff3d9f9499d320f5032fa1c16ddc1a91cea6f81f0f38e68e30b1';ph='14c2cee6712cfcff6ab82947a9bdcf3b6d3a1d4e82d1c6484d853a9eef487cbb';auth=rd(P/'AUTHORIZATION.json')
assert auth['authority']=='GLOBAL_COORDINATOR /root' and auth['decision']=='AUTHORIZE_EXACT_CANONICAL_SUBMIT_AND_VERSIONED_PUBLICATION'
assert auth['proposal_sha256']==ph and auth['expected_snapshot_sha256']==sh and auth['review_verdict_sha256']==h(R/'delegated305_comparison/VERDICT.json')
for f in ['CURRENT.json','OWNER.json','JOB.json','source_manifest.json']:assert (J/f).read_bytes()==(C/f).read_bytes()
assert rd(J/'CURRENT.json')['snapshot_sha256']==sh;assert rd(J/'OWNER.json')==dict(owner=auth['owner'],epoch=auth['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
assert (J/'snapshots'/f'{sh}.json').read_bytes()==(C/'snapshots'/f'{sh}.json').read_bytes()==(V/'candidate_snapshot.json').read_bytes();assert h(V/'candidate_snapshot.json')==sh
j,segs=m.load(J);jc,sc=m.load(C);assert j==jc and segs==sc;snap=rd(V/'candidate_snapshot.json');assert len(snap['proposals'])==16 and snap['proposals'][-1]==ph
s=m.empty()
for qh in snap['proposals']:
 p=C/'proposals'/f'{qh}.json';assert h(p)==qh and p.read_bytes()==(J/'proposals'/f'{qh}.json').read_bytes();old=s['proposals'];s=m.validate_apply(s,rd(p),segs,j);s['proposals']=old+[qh]
assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes();assert (C/'proposals'/f'{ph}.json').read_bytes()==(V/'proposal.json').read_bytes()
report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={261} and report['independent_review_completed']==False and report['tractate_delivered']==False
assert rd(P/'SUBMISSION.json')==dict(proposal_sha256=ph,snapshot_sha256=sh,coverage=report)
assert rd(P/'REPLAY.json')==dict(snapshot_sha256=sh,replay_pass=True,**report)
assert rd(P/'IDEMPOTENCY.json')==dict(idempotent=True,snapshot_sha256=sh)
# Independently reconstruct each export byte sequence in memory; no native export/lock writes.
expected={}
for l in m.LAYERS[:-1]:expected[l+'.jsonl']=b''.join(m.encoded(r) for r in s['records'] if r['layer']==l)
expected['coverage.json']=m.encoded(s['coverage']);expected['qualification.json']=m.encoded(dict(snapshot_sha256=sh,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'))
expected['unresolved.json']=m.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']])
active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];expected['per_sugya/'+m.sha(sug['id'].encode())+'.json']=m.encoded(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
expected['manifest.json']=m.encoded(dict(snapshot_sha256=sh,**report,files={f:m.sha(b) for f,b in sorted(expected.items())}))
for name in ['export_1','export_2']:
 e=P/name;assert {p.relative_to(e).as_posix() for p in e.rglob('*') if p.is_file()}==set(expected)
 for f,b in expected.items():assert (e/f).read_bytes()==b,(name,f)
 assert h(e/'manifest.json')=='a55b8a8b4d46e62801e5163227e669937837860779558f47441612d3a34dbbe5'
assert rd(J/'CURRENT.json')['snapshot_sha256']==sh
receipt=dict(verdict='ACTUAL_SUCCESSOR_CONFIRMED',snapshot_sha256=sh,proposal_sha256=ph,owner=auth['owner'],epoch=3,authorization_sha256=h(P/'AUTHORIZATION.json'),authorization_basis='Exact coordinator-authorized hash supplied by parent and observed package authorization contents; no independent human certification.',review305_manifest_sha256=h(R/'delegated305_comparison/MANIFEST.json'),review237_manifest_sha256=h(R/'delegated237_comparison/MANIFEST.json'),full_readonly_replay_proposals=s['proposals'],canonical_and_packaged_bytes_identical=True,reviewed_candidate_exactly_identical=True,completed_by_layer=report['completed_by_layer'],exports=dict(manifest_sha256=h(P/'export_1/manifest.json'),independently_reconstructed_files_each=len(expected),both_exports_identical=True),qualifications=rd(P/'export_1/qualification.json'),preserved_limitations=rd(R/'delegated305_comparison/VERDICT.json')['qualifications'],publication='PENDING_SEPARATE_RECEIPT_NOT_VERIFIED',scope='Actual authority, identity, chain and export binding only; no new semantic reread or credit. Producer idempotency receipt inspected; no mutating resubmit performed.',canonical_mutations=0,new_credit=0,admission=False,eligibility=False)
W=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');ar='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/HORAYOT_CYCLE4_PROMOTION_AUTHORIZATION_009.json'
import subprocess
ac=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--',ar]).decode().strip()
assert (W/ar).read_bytes()==(P/'AUTHORIZATION.json').read_bytes()==subprocess.check_output(['git','-C',str(W),'show',ac+':'+ar])
qual=P/'REVIEW305_QUALIFICATIONS.json';assert h(qual)=='60ce3682a0c3df609929ca1a525327f7bca85b37450fcb6c2a9110523e6e8527';assert qual.read_bytes()==(R/'delegated305_comparison/REPAIR_REQUESTS.json').read_bytes()
assert auth['mandatory_qualifications']==rd(qual)
assert rd(qual)['mandatory_qualifications']==rd(R/'delegated305_comparison/VERDICT.json')['qualifications']
inherited=V/'INHERITED_REVIEW287_QUALIFICATIONS.json';assert h(inherited)=='80269e874b39f7becbfbbb664f3d64f93c0b1771d405333d5d2b6d61ea1c6922';assert inherited.read_bytes()==(R/'delegated287_comparison/REPAIR_REQUESTS.json').read_bytes()
assert ac.startswith('1e4a92ee')
receipt['inherited_qualification_artifact_sha256']=h(inherited)
receipt['inherited_qualifications']=rd(inherited)['producer_safe_qualifications']
receipt['all_six_qualification_ids']=[q['id'] for q in rd(qual)['mandatory_qualifications']+rd(inherited)['producer_safe_qualifications']]
receipt['qualification_packet_location_note']='305 artifact in promoted folder; inherited287 artifact in parent preparation packet. Publication copy/binding pending separate verification.'
receipt.update(authorization_coordinator_commit=ac,authorization_original_path=str(W/ar),mandatory_qualification_artifact_sha256=h(qual),mandatory_qualifications=rd(qual)['mandatory_qualifications'],qualified_acceptance_only=True)
save('RECEIPT.json',receipt);save('VALIDATION.json',dict(status='PASS',pins=pins,packet_files={p.relative_to(P).as_posix():h(p) for p in sorted(P.rglob('*')) if p.is_file()},canonical_pointer=rd(J/'CURRENT.json'),canonical_owner=rd(J/'OWNER.json'),report=report))
save('MANIFEST.json',dict(artifact_kind='delegated305_actual_successor_confirmation',files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print('RECEIPT '+h(O/'RECEIPT.json'));print('MANIFEST '+h(O/'MANIFEST.json'))

