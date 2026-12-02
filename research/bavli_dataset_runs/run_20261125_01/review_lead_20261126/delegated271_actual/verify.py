import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle2_20261202/v2');P=V/'promoted';C=P/'successor_chain';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins=rd(R/'delegated271_recheck/VALIDATION.json')['pins'];pins[str(R/'delegated271_recheck/MANIFEST.json')]='1c0ee482a5399f9ac77f955a4bf298784021aa327462c75eb94e5ee22660bef6';pins[str(P/'AUTHORIZATION.json')]=h(P/'AUTHORIZATION.json')
for p,v in pins.items():assert h(Path(p))==v,(p,h(Path(p)))
for folder in ['delegated263_comparison','delegated271_recheck']:
 for x in rd(R/folder/'MANIFEST.json')['files']:assert h(R/folder/x['path'])==x['sha256']
for folder in []:
 for f,v in rd(R/folder/'immutable_manifest.json')['files'].items():assert h(R/folder/f)==v
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');spec=importlib.util.spec_from_file_location('runner253',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sh='180aa9ec8483bc2e3a828d9b6c71bbcf55ae9dcf0a2d4a5337481434d69e33df';ph='72545e49792ff760d5b196130e498eb8a604f9f0b797e33167252948606b7d39';auth=rd(P/'AUTHORIZATION.json')
assert auth['authority']=='GLOBAL_COORDINATOR /root' and auth['decision']=='AUTHORIZE_EXACT_CANONICAL_SUBMIT_AND_VERSIONED_PUBLICATION'
assert auth['proposal_sha256']==ph and auth['expected_snapshot_sha256']==sh and auth['review271_verdict_sha256']==h(R/'delegated271_recheck/VERDICT.json')
for f in ['CURRENT.json','OWNER.json','JOB.json','source_manifest.json']:assert (J/f).read_bytes()==(C/f).read_bytes()
assert rd(J/'CURRENT.json')['snapshot_sha256']==sh;assert rd(J/'OWNER.json')==dict(owner=auth['owner'],epoch=auth['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
assert (J/'snapshots'/f'{sh}.json').read_bytes()==(C/'snapshots'/f'{sh}.json').read_bytes()==(V/'candidate_snapshot.json').read_bytes();assert h(V/'candidate_snapshot.json')==sh
j,segs=m.load(J);jc,sc=m.load(C);assert j==jc and segs==sc;snap=rd(V/'candidate_snapshot.json');assert len(snap['proposals'])==14 and snap['proposals'][-1]==ph
s=m.empty()
for qh in snap['proposals']:
 p=C/'proposals'/f'{qh}.json';assert h(p)==qh and p.read_bytes()==(J/'proposals'/f'{qh}.json').read_bytes();old=s['proposals'];s=m.validate_apply(s,rd(p),segs,j);s['proposals']=old+[qh]
assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes();assert (C/'proposals'/f'{ph}.json').read_bytes()==(V/'proposal.json').read_bytes()
report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={221} and report['independent_review_completed']==False and report['tractate_delivered']==False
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
 assert h(e/'manifest.json')=='06c853a0cb43db572632fd4fb2cbe3b701425cda8a00da9c2a15ce98eb58c0ed'
assert rd(J/'CURRENT.json')['snapshot_sha256']==sh
receipt=dict(verdict='ACTUAL_IDENTITY_CHAIN_EXPORTS_CONFIRMED_AUTHORITY_ORIGIN_PENDING',snapshot_sha256=sh,proposal_sha256=ph,owner=auth['owner'],epoch=3,authorization_sha256=h(P/'AUTHORIZATION.json'),authorization_basis='Parent explicitly reports coordinator004 authorization; exact package contents and review bindings verified. Original coordinator file/hash confirmation pending.',review271_manifest_sha256=h(R/'delegated271_recheck/MANIFEST.json'),review263_manifest_sha256=h(R/'delegated263_comparison/MANIFEST.json'),full_readonly_replay_proposals=s['proposals'],canonical_and_packaged_bytes_identical=True,reviewed_candidate_exactly_identical=True,completed_by_layer=report['completed_by_layer'],exports=dict(manifest_sha256=h(P/'export_1/manifest.json'),independently_reconstructed_files_each=len(expected),both_exports_identical=True),qualifications=rd(P/'export_1/qualification.json'),preserved_limitations=rd(R/'delegated271_recheck/VERDICT.json')['preserved'],publication='PENDING_SEPARATE_RECEIPT_NOT_VERIFIED',scope='Actual authority, identity, chain and export binding only; no new semantic reread or credit. Producer idempotency receipt inspected; no mutating resubmit performed.',canonical_mutations=0,new_credit=0,admission=False,eligibility=False)
save('RECEIPT.json',receipt);save('VALIDATION.json',dict(status='PASS',pins=pins,packet_files={p.relative_to(P).as_posix():h(p) for p in sorted(P.rglob('*')) if p.is_file()},canonical_pointer=rd(J/'CURRENT.json'),canonical_owner=rd(J/'OWNER.json'),report=report))
save('MANIFEST.json',dict(artifact_kind='delegated271_actual_successor_confirmation',files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print('RECEIPT '+h(O/'RECEIPT.json'));print('MANIFEST '+h(O/'MANIFEST.json'))

