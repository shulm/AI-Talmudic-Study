import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_next20_20261202/v2');P=V/'promoted';W=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for folder,pin in [('delegated253_actual','a568981055de7c6e3dcf75823efb247c0f5250dac6352c07d904ab162d7f81ec'),('delegated248_recheck','dd8526beaf42e20f02cb0caa061cc115d2e9f0fb4479872185b74409593cd813')]:
 assert h(R/folder/'MANIFEST.json')==pin
 for f in rd(R/folder/'MANIFEST.json')['files']:assert h(R/folder/f['path'])==f['sha256']
a=rd(P/'PUBLICATION_RECEIPT.json');K=Path(a['package']);commit='f92ec7c5e67b4efd8bc2d393b9416434a7f141f8';assert a['commit']==commit
assert h(K/'PUBLICATION_MANIFEST.json')==a['publication_manifest_sha256']=='0c352651e43421b85950abaa3b4b6a6f349207bed2334597298ee9f5ec713169'
manifest=rd(K/'PUBLICATION_MANIFEST.json');assert manifest['snapshot_sha256']==rd(R/'delegated253_actual/RECEIPT.json')['snapshot_sha256']==a['snapshot_sha256']
files=dict(manifest['files']);files['PUBLICATION_MANIFEST.json']=h(K/'PUBLICATION_MANIFEST.json');assert set(files)=={p.relative_to(K).as_posix() for p in K.rglob('*') if p.is_file()}
for f,v in files.items():
 assert h(K/f)==v
 rel=(K/f).relative_to(W).as_posix();blob=subprocess.check_output(['git','-C',str(W),'show',commit+':'+rel]);assert blob==(K/f).read_bytes(),f
 if f.startswith('export/'):assert (K/f).read_bytes()==(P/'export_1'/f[len('export/'):]).read_bytes()
 elif f in ['AUTHORIZATION.json','EXPORT_CHECK.json','IDEMPOTENCY.json','REPLAY.json','SUBMISSION.json']:assert (K/f).read_bytes()==(P/f).read_bytes()
 elif f not in ['README.md','PUBLICATION_MANIFEST.json','historical_v1_preparation_receipt.json','historical_v1_proposal.json']:assert (K/f).read_bytes()==(V/f).read_bytes()
assert h(K/'historical_v1_proposal.json')==h(V.parent/'proposal.json')
assert h(K/'historical_v1_preparation_receipt.json')==h(V.parent/'PREPARATION_RECEIPT.json')
assert h(K/'SUBMISSION.json')==a['submission_receipt_sha256'];assert h(K/'export/manifest.json')==a['export_manifest_sha256']=='d80062792cf24159d912b5dabd44d17e72fdcb6910e81a9b4193c20f06c09b7a'
commit_meta=subprocess.check_output(['git','-C',str(W),'show','-s','--format=%H%n%P%n%s',commit]).decode().strip()
save('RECEIPT.json',dict(verdict='LOCAL_PUBLICATION_PACKAGE_AND_COMMIT_BINDING_CONFIRMED',publication_receipt_sha256=h(P/'PUBLICATION_RECEIPT.json'),publication_manifest_sha256=h(K/'PUBLICATION_MANIFEST.json'),commit=commit,commit_metadata=commit_meta,package=str(K),verified_local_and_committed_files=len(files),files=files,actual253_manifest_sha256=h(R/'delegated253_actual/MANIFEST.json'),review248_manifest_sha256=h(R/'delegated248_recheck/MANIFEST.json'),remote_claims=dict(pr=a['pr'],producer_remote_verified=a['remote_verified'],independently_checked=False),limitations=['No remote GitHub or branch/PR verification performed; remote publication is producer-reported.','Full snapshot intentionally absent from bounded Git package; external frozen successor was independently verified in253_actual.','Original237/248/253 remain frozen. U1/U2 uncertainty, native unreviewed/ML-ineligible export qualifications, no admission and no new credit persist.'],next_task='Available as NONBLIND comparator once parent supplies authorized source freeze and exact candidate. No guessed cores started.',canonical_mutations=0,new_credit=0,admission=False))
save('MANIFEST.json',dict(artifact_kind='delegated253_additive_local_publication_binding',files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print('RECEIPT '+h(O/'RECEIPT.json'));print('MANIFEST '+h(O/'MANIFEST.json'));print('FILES '+str(len(files)))
