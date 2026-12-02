import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle4_20261202');P=V/'promoted';W=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for folder,pin in [('delegated305_actual','23c72197e5d2b3e0ec0aaf92f514742caa4818654a784fc77d6e6b8514f109c8'),('delegated305_comparison','608e6bd390556d5bfb343e60ae4a84093478f52e9f685ee614bc6d9b385db131')]:
 assert h(R/folder/'MANIFEST.json')==pin
 fs=rd(R/folder/'MANIFEST.json')['files']
 if isinstance(fs,dict):
  for f,v in fs.items():assert h(R/folder/f)==v
 else:
  for f in fs:assert h(R/folder/f['path'])==f['sha256']
a=rd(P/'PUBLICATION_RECEIPT.json');K=Path(a['package']);commit='e519b16664450175a08c564af13278159c8c1ec9';assert a['commit']==commit
assert h(K/'PUBLICATION_MANIFEST.json')==a['publication_manifest_sha256']=='01dfdb3e82f52b534bc43860de1670f66b0f06cc687c037ed5583a859827dc6d'
manifest=rd(K/'PUBLICATION_MANIFEST.json');assert manifest['snapshot_sha256']==rd(R/'delegated305_actual/RECEIPT.json')['snapshot_sha256']==a['snapshot_sha256']
files=dict(manifest['files']);assert len(files)==89;files['PUBLICATION_MANIFEST.json']=h(K/'PUBLICATION_MANIFEST.json');assert set(files)=={p.relative_to(K).as_posix() for p in K.rglob('*') if p.is_file()}
for f,v in files.items():
 assert h(K/f)==v
 rel=(K/f).relative_to(W).as_posix();blob=subprocess.check_output(['git','-C',str(W),'show',commit+':'+rel]);assert blob==(K/f).read_bytes(),f
 if f.startswith('export/'):assert (K/f).read_bytes()==(P/'export_1'/f[len('export/'):]).read_bytes()
 elif f in ['AUTHORIZATION.json','EXPORT_CHECK.json','IDEMPOTENCY.json','REPLAY.json','SUBMISSION.json','REVIEW305_QUALIFICATIONS.json']:assert (K/f).read_bytes()==(P/f).read_bytes()
 elif f not in ['README.md','PUBLICATION_MANIFEST.json','QUALIFICATION_INSTRUCTIONS.json','REVIEW_BINDING_RECEIPT.json']:assert (K/f).read_bytes()==(V/f).read_bytes()
assert h(K/'SUBMISSION.json')==a['submission_receipt_sha256']=='3bf324ea30bc55e48c1b5ec7b2d7b30bf220873c181d247eea43b3be317f06d1';assert h(K/'export/manifest.json')==a['export_manifest_sha256']=='a55b8a8b4d46e62801e5163227e669937837860779558f47441612d3a34dbbe5'
qual=rd(K/'QUALIFICATION_INSTRUCTIONS.json')
for f,v in qual['mandatory_artifacts'].items():assert h(K/f)==v
assert (K/'REVIEW305_QUALIFICATIONS.json').read_bytes()==(R/'delegated305_comparison/REPAIR_REQUESTS.json').read_bytes()
assert (K/'INHERITED_REVIEW287_QUALIFICATIONS.json').read_bytes()==(R/'delegated287_comparison/REPAIR_REQUESTS.json').read_bytes()
assert qual['restrictions']==rd(K/'REVIEW305_QUALIFICATIONS.json')['mandatory_qualifications']+rd(K/'INHERITED_REVIEW287_QUALIFICATIONS.json')['producer_safe_qualifications']
assert len(qual['restrictions'])==6 and all(qual[k]==False for k in ['attribution_gold','human_certification','ml_eligible','tractate_admission']) and qual['prior_uncertainties_preserved']
b=rd(K/'REVIEW_BINDING_RECEIPT.json');assert h(K/'REVIEW_BINDING_RECEIPT.json')=='dfe46a26df39441e5f731c493f0fa970d82e800d1139001846484eac29a9ea67'
assert b['correction_count_erratum']==17 and b['original_claim_preserved']==18 and b['supplement_standalone']==False and b['reader_content_included']==False
assert b['review_manifest_sha256']==h(R/'delegated305_comparison/MANIFEST.json') and b['review_verdict_sha256']==h(R/'delegated305_comparison/VERDICT.json') and b['authorization_sha256']==h(K/'AUTHORIZATION.json')
remote=subprocess.check_output(['git','-C',str(W),'remote','get-url','origin']).decode().strip();head=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/pull/28/head']).decode().strip();assert head.split()[0]==commit and head.split()[1]=='refs/pull/28/head'
save('RECEIPT.json',dict(verdict='PUBLICATION_BINDING_CONFIRMED',commit=commit,pr=a['pr'],publication_receipt_sha256=h(P/'PUBLICATION_RECEIPT.json'),publication_manifest_sha256=h(K/'PUBLICATION_MANIFEST.json'),verified_files_and_git_blobs=len(files),manifest_members=89,files=files,actual_manifest_sha256=h(R/'delegated305_actual/MANIFEST.json'),exports_exact_actual=True,mandatory_qualification_artifacts=qual['mandatory_artifacts'],all_six_restrictions=qual['restrictions'],qualification_instructions_sha256=h(K/'QUALIFICATION_INSTRUCTIONS.json'),reader_binding=b,reader_binding_sha256=h(K/'REVIEW_BINDING_RECEIPT.json'),remote_origin=remote,independently_observed_remote_head=head,limitations=['Remote PR head checked at observation time only; no claim of merge or human approval.','Original actual receipt remains frozen with publication pending then; this addendum supplies later publication evidence.','Both initial300 and Q1 combined ledger remain required; 17 correction erratum does not erase original18 claim. Reader contents intentionally absent from producer package.','Exposure declarations are not telemetry. No source reread or new credit.'],next_capacity='Reserved NONBLIND next Horayot9a6–9b11 only after both future freezes; no new scope inspection.',canonical_mutations=0,new_credit=0,admission=False,eligibility=False))
save('MANIFEST.json',dict(kind='delegated305_publication_addendum',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}))
print('RECEIPT',h(O/'RECEIPT.json'));print('MANIFEST',h(O/'MANIFEST.json'))
