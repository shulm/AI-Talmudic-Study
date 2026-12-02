import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle2_20261202/v2');P=V/'promoted';W=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for folder,pin in [('delegated271_actual','c94ee48654c1c75275b17e30f86df76f2787779df7c4069aeb96657d82c34178'),('delegated271_actual_authority','84a7d6d07158357bdd2e4d472ed6264af2e5b74611f6b0f9e01875390d81e41d'),('delegated271_recheck','1c0ee482a5399f9ac77f955a4bf298784021aa327462c75eb94e5ee22660bef6')]:
 assert h(R/folder/'MANIFEST.json')==pin
 for f in rd(R/folder/'MANIFEST.json')['files']:assert h(R/folder/f['path'])==f['sha256']
a=rd(P/'PUBLICATION_RECEIPT.json');K=Path(a['package']);commit='9b49688c2399304dbf467a518af018159069b10e';assert a['commit']==commit
assert h(K/'PUBLICATION_MANIFEST.json')==a['publication_manifest_sha256']=='7383b23da36c4cddebd6a408218c1bee04e0d5cc5d730898afa4af195da9d575'
manifest=rd(K/'PUBLICATION_MANIFEST.json');assert manifest['snapshot_sha256']==rd(R/'delegated271_actual/RECEIPT.json')['snapshot_sha256']==a['snapshot_sha256']
files=dict(manifest['files']);assert len(files)==83;files['PUBLICATION_MANIFEST.json']=h(K/'PUBLICATION_MANIFEST.json');assert set(files)=={p.relative_to(K).as_posix() for p in K.rglob('*') if p.is_file()}
for f,v in files.items():
 assert h(K/f)==v
 rel=(K/f).relative_to(W).as_posix();blob=subprocess.check_output(['git','-C',str(W),'show',commit+':'+rel]);assert blob==(K/f).read_bytes(),f
 if f.startswith('export/'):assert (K/f).read_bytes()==(P/'export_1'/f[len('export/'):]).read_bytes()
 elif f in ['AUTHORIZATION.json','EXPORT_CHECK.json','IDEMPOTENCY.json','REPLAY.json','SUBMISSION.json']:assert (K/f).read_bytes()==(P/f).read_bytes()
 elif f.startswith('historical_v1_'):assert (K/f).read_bytes()==(V.parent/f[len('historical_v1_'):]).read_bytes()
 elif f not in ['README.md','PUBLICATION_MANIFEST.json']:assert (K/f).read_bytes()==(V/f).read_bytes()
assert h(K/'SUBMISSION.json')==a['submission_receipt_sha256']=='3df86fa207413936f5bc27962265b8777cc342a939215c969c002429cdc30c6b';assert h(K/'export/manifest.json')==a['export_manifest_sha256']=='06c853a0cb43db572632fd4fb2cbe3b701425cda8a00da9c2a15ce98eb58c0ed'
remote=subprocess.check_output(['git','-C',str(W),'remote','get-url','origin']).decode().strip();head=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/pull/28/head']).decode().strip();assert head.split()[0]==commit and head.split()[1]=='refs/pull/28/head'
save('RECEIPT.json',dict(verdict='PUBLICATION_PACKAGE_COMMIT_AND_REMOTE_PR_HEAD_CONFIRMED',publication_receipt_sha256=h(P/'PUBLICATION_RECEIPT.json'),publication_manifest_sha256=h(K/'PUBLICATION_MANIFEST.json'),commit=commit,package=str(K),verified_local_and_committed_files=len(files),files=files,actual_manifest_sha256=h(R/'delegated271_actual/MANIFEST.json'),authority_manifest_sha256=h(R/'delegated271_actual_authority/MANIFEST.json'),remote_origin=remote,independently_observed_remote_pr_head=head,pr=a['pr'],limitations=['Remote PR head verified by read-only git ls-remote at check time; no claim about later changes, merge state, approval or admission.','Full snapshot remains external; exact identity,14chain replay and exports were independently verified in271_actual and authorization origin in its additive authority receipt.','All263/271 historical findings, uncertainty, native unreviewed/ML-ineligible qualification and no-credit restrictions preserved.'],next_task='Reserved NONBLIND comparator capacity for Horayot8a1–8a20 only after future authorized fresh source and producer freezes. No next-source inspection performed.',new_credit=0,admission=False,eligibility=False,canonical_mutations=0))
save('MANIFEST.json',dict(artifact_kind='delegated271_additive_publication_binding',files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print('RECEIPT '+h(O/'RECEIPT.json'));print('MANIFEST '+h(O/'MANIFEST.json'))
