import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle3_20261202');P=V/'promoted';W=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for folder,pin in [('delegated287_actual','9aff48a742bbd4d8dec1ac1f4bb581658c528c7abca5e1d13350697955421334'),('delegated287_comparison','f3a09e7df780486f39db690b53e06c2f469293f986523a8d7ac0b8609c1e0a4d')]:
 assert h(R/folder/'MANIFEST.json')==pin
 for f in rd(R/folder/'MANIFEST.json')['files']:assert h(R/folder/f['path'])==f['sha256']
a=rd(P/'PUBLICATION_RECEIPT.json');K=Path(a['package']);commit='552b45f67fd48ed42149d7f9a1084aab9cdaadbf';assert a['commit']==commit
assert h(K/'PUBLICATION_MANIFEST.json')==a['publication_manifest_sha256']=='e5e33b91a570ded5a6f4bea81a1ac051742e13ec5b82f9147ee62a92927464c2'
manifest=rd(K/'PUBLICATION_MANIFEST.json');assert manifest['snapshot_sha256']==rd(R/'delegated287_actual/RECEIPT.json')['snapshot_sha256']==a['snapshot_sha256']
files=dict(manifest['files']);assert len(files)==85;files['PUBLICATION_MANIFEST.json']=h(K/'PUBLICATION_MANIFEST.json');assert set(files)=={p.relative_to(K).as_posix() for p in K.rglob('*') if p.is_file()}
for f,v in files.items():
 assert h(K/f)==v
 rel=(K/f).relative_to(W).as_posix();blob=subprocess.check_output(['git','-C',str(W),'show',commit+':'+rel]);assert blob==(K/f).read_bytes(),f
 if f.startswith('export/'):assert (K/f).read_bytes()==(P/'export_1'/f[len('export/'):]).read_bytes()
 elif f in ['AUTHORIZATION.json','EXPORT_CHECK.json','IDEMPOTENCY.json','REPLAY.json','SUBMISSION.json','REVIEW287_QUALIFICATIONS.json']:assert (K/f).read_bytes()==(P/f).read_bytes()
 elif f not in ['README.md','PUBLICATION_MANIFEST.json','QUALIFICATION_INSTRUCTIONS.json','PUBLICATION_RECOVERY.json']:assert (K/f).read_bytes()==(V/f).read_bytes()
assert h(K/'SUBMISSION.json')==a['submission_receipt_sha256']=='93e088076cc1a087d6065655370a383a58f9b7f4c8ef874e157d0957e32a5781';assert h(K/'export/manifest.json')==a['export_manifest_sha256']=='d1b537d751638b5973d93f93680bf832a6baf8948e88742658031cf5b0bb0d05'
qual=rd(K/'QUALIFICATION_INSTRUCTIONS.json');qp=K/qual['mandatory_artifact'];assert h(qp)==qual['mandatory_artifact_sha256']=='80269e874b39f7becbfbbb664f3d64f93c0b1771d405333d5d2b6d61ea1c6922'
assert qual['restrictions']==rd(qp)['producer_safe_qualifications']==rd(R/'delegated287_comparison/VERDICT.json')['qualifications'];assert all(qual[k]==False for k in ['attribution_gold','human_certification','ml_eligible','tractate_admission']) and qual['prior_uncertainties_preserved']
initial='88fb673449ff6b57d223052f83a68f1a71d81883';prefix=K.relative_to(W).as_posix();oldfiles=subprocess.check_output(['git','-C',str(W),'ls-tree','-r','--name-only',initial,'--',prefix]).decode().splitlines();assert len(oldfiles)==82
for f in oldfiles:assert subprocess.check_output(['git','-C',str(W),'show',initial+':'+f])==(W/f).read_bytes()
added=set(files)-{f[len(prefix)+1:] for f in oldfiles};assert added=={'PUBLICATION_MANIFEST.json','PUBLICATION_RECOVERY.json','QUALIFICATION_INSTRUCTIONS.json','README.md'}
assert prefix+'/REVIEW287_QUALIFICATIONS.json' in oldfiles
remote=subprocess.check_output(['git','-C',str(W),'remote','get-url','origin']).decode().strip();head=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/pull/28/head']).decode().strip();assert head.split()[0]==commit and head.split()[1]=='refs/pull/28/head'
save('RECEIPT.json',dict(verdict='FINAL_PUBLICATION_CONFIRMED_WITH_DISCLOSED_INITIAL_FAILURE',publication_receipt_sha256=h(P/'PUBLICATION_RECEIPT.json'),publication_manifest_sha256=h(K/'PUBLICATION_MANIFEST.json'),commit=commit,verified_local_and_committed_files=86,files=files,actual_manifest_sha256=h(R/'delegated287_actual/MANIFEST.json'),mandatory_qualification_sha256=h(qp),qualification_instructions_sha256=h(K/'QUALIFICATION_INSTRUCTIONS.json'),all_U1_U2_U3_exactly_preserved=True,remote_origin=remote,independently_observed_remote_pr_head=head,pr=a['pr'],initial_failure=dict(commit=initial,observed_files=82,all82_bytes_unchanged_in_final=True,exact_qualification_artifact_present=True,missing_companions_observed=sorted(added),producer_reported_cause=rd(K/'PUBLICATION_RECOVERY.json'),cause_not_independently_reexecuted=True),limitations=['Final completeness does not retroactively make initial82-file publication complete. Git trees establish partial/final state; cp1252 execution failure and prior push chronology are disclosed producer reports, not reexecuted telemetry.','Remote PR head verified at check time; no claim of merge, approval or admission.','All qualified acceptance restrictions and original frozen287 artifacts remain. No attribution gold or forced identity; native export remains ML-ineligible.'],next_task='Reserved NONBLIND comparator for next authorized Horayot8a21–9a5 exact20 after future fresh source and producer freezes. No next-scope inspection performed.',new_credit=0,admission=False,eligibility=False,canonical_mutations=0))
save('MANIFEST.json',dict(artifact_kind='delegated287_additive_publication_binding',files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print('RECEIPT '+h(O/'RECEIPT.json'));print('MANIFEST '+h(O/'MANIFEST.json'))
