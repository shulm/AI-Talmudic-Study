import json,hashlib,importlib.util,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle6_20261202/v2');P=V/'promoted';C=P/'successor_chain';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study')
def rd(p):return json.loads(p.read_text('utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sh='865dcf793fef013072c5d21c0aa11ab2d5f9f3f06e797193a7163c29bdbd8316';ph='fa304e9b73604d07c972c6dec741083af2f78d65ec7a0fcc6753c24a8ed866a6';ah='80e1826cca3ffddb9e60c491a06915667cdcb8793fd48fd3731198d242bd437f';commit='00a8a62ec35413efab7a44cbd758f112e636976a';ap='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/HORAYOT_CYCLE6_PROMOTION_AUTHORIZATION_015.json'
authbytes=subprocess.check_output(['git','-C',str(G),'show',commit+':'+ap]);assert sha(authbytes)==ah and (P/'AUTHORIZATION.json').read_bytes()==authbytes and (G/ap).read_bytes()==authbytes
remote=subprocess.check_output(['git','-C',str(G),'ls-remote','origin','refs/heads/dataset/bavli-coordination-v1']).decode().strip();remote_head=remote.split()[0];subprocess.check_call(['git','-C',str(G),'merge-base','--is-ancestor',commit,remote_head]);assert subprocess.check_output(['git','-C',str(G),'show',remote_head+':'+ap])==authbytes
auth=json.loads(authbytes);assert auth['proposal_sha256']==ph and auth['expected_snapshot_sha256']==sh and auth['owner']['epoch']==3
assert auth['bounded_recheck']==rd(R/'delegated365_recheck/VERDICT.json')
assert auth['original_review_to_preserve']['qualifications']==rd(R/'delegated362_comparison/VERDICT.json')['qualifications']
assert auth['authorized_executor']=='/root/horayot_repair_20261203 acting under preserved assignment owner; no ownership transfer'
actual=rd(P/'ACTUAL_RECEIPT.json');assert h(P/'ACTUAL_RECEIPT.json')=='2ea8d17558db894e6127bfaaf1c1dbc8546c42643cebb18a14563a4f1761e4b3';assert actual['qualification_authority']==auth;assert actual['executor']=='/root/horayot_repair_20261203'
for d in ['delegated331_comparison','delegated338_recheck','delegated345_zero_addendum','delegated362_comparison','delegated365_recheck']:
 for n,v in rd(R/d/'MANIFEST.json')['files'].items():assert h(R/d/n)==v
assert h(V/'proposal.json')==ph and h(V/'candidate_snapshot.json')==sh
before={str(p):h(p) for p in [J/'CURRENT.json',J/'OWNER.json']}
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner374',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J)
assert rd(J/'CURRENT.json')['snapshot_sha256']==sh and rd(C/'CURRENT.json')['snapshot_sha256']==sh
assert rd(J/'OWNER.json')==rd(C/'OWNER.json')==auth['owner']
assert (J/'snapshots'/f'{sh}.json').read_bytes()==(C/'snapshots'/f'{sh}.json').read_bytes()==(V/'candidate_snapshot.json').read_bytes()
snap=rd(J/'snapshots'/f'{sh}.json');assert len(snap['proposals'])==18 and snap['proposals'][-1]==ph
s=m.empty()
for x in snap['proposals']:
 f=J/'proposals'/f'{x}.json';assert h(f)==x and f.read_bytes()==(C/'proposals'/f'{x}.json').read_bytes();old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[x]
assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes();report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={301}
assert rd(P/'SUBMISSION.json')['snapshot_sha256']==sh and rd(P/'SUBMISSION.json')['proposal_sha256']==ph;assert rd(P/'IDEMPOTENCY.json')==dict(idempotent=True,snapshot_sha256=sh);assert rd(P/'REPLAY.json')['replay_pass'] is True
# Reconstruct pinned native export bytes in memory; no locks or canonical writes.
expected={}
for layer in m.LAYERS[:-1]:expected[layer+'.jsonl']=b''.join(m.encoded(r) for r in s['records'] if r['layer']==layer)
expected['coverage.json']=m.encoded(s['coverage']);expected['qualification.json']=m.encoded(dict(snapshot_sha256=sh,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));expected['unresolved.json']=m.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];expected['per_sugya/'+sha(sug['id'].encode())+'.json']=m.encoded(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
for name in ['export_1','export_2']:
 E=P/name;assert h(E/'manifest.json')=='8ea0c50799550a73d673ee89729a72f30d6a65eefedda871de559470e5318d9f';manifest=rd(E/'manifest.json');assert set(manifest['files'])==set(expected)
 for f,b in expected.items():assert (E/f).read_bytes()==b and manifest['files'][f]==sha(b)
 assert {f.relative_to(E).as_posix() for f in E.rglob('*') if f.is_file()}==set(expected)|{'manifest.json'}
assert all(h(Path(f))==v for f,v in before.items())
receipts={f.name:h(f) for f in P.iterdir() if f.is_file()}
save('ACTUAL_PRELIMINARY_CHECKS.json',dict(status='ACTUAL_AUTHORITY_CHAIN_EXPORT_PASS_PUBLICATION_PENDING',auth_git_commit=commit,auth_git_remote=remote,auth_sha256=ah,actual_snapshot_sha256=sh,actual_proposal_sha256=ph,actual_owner=rd(J/'OWNER.json'),native_readonly_replay_proposals=18,report=report,export_reconstructed_files=len(expected),export_manifest_sha256=h(P/'export_1/manifest.json'),receipt_hashes=receipts,idempotency='Producer receipt checked and proposal unique in actual chain; no resubmit by reviewer.',qualification_binding='Exact365 bounded verdict and362 qualifications, all inherited287/305/331/345 restrictions, grouped narrative claim non-atomic and349chronology preserved in Git-bound authority; explicit executor delegation under unchanged owner/epoch verified. Export unreviewed/ML-ineligible; publication pending.',five_reader_zero_omissions_preserved=True,canonical_mutations=0,new_source_credit=0,publication_verified=False))
save('VERDICT_PRELIMINARY.json',dict(verdict='ACTUAL_SUCCESSOR_VERIFIED_PUBLICATION_PENDING',snapshot_sha256=sh,proposal_sha256=ph,all_layer_intersection=301,publication_verified=False,all_prior_qualifications_mandatory=True,new_source_credit=0,canonical_mutations=0,ml_eligible=False,admission=False))
save('MANIFEST_PRELIMINARY.json',dict(kind='immutable_delegated374_actual_preliminary',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST_PRELIMINARY.json'}))
print('PRELIMINARY',h(O/'MANIFEST_PRELIMINARY.json'))
