import pathlib,json,hashlib,shutil,datetime
O=pathlib.Path(__file__).parent
P=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_cycle2_detached_20261202/promotion_20261203')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'RESULT.json')=='3377206c74176c3b25cf69af040b94a162b95207a801ad3813ffaa8997891374'
assert sha(P/'receipt_manifest.json')=='c55c9cdb73c260aebfb93e779bed87c0151e4b01bfee1c71e30ae82334ae39c0'
receipt=json.loads((P/'receipt_manifest.json').read_text())
for n,h in receipt['files'].items():assert sha(P/n)==h
for p in P.rglob('*'):
 if not p.is_file():continue
 assert p.suffix in ['.json','.jsonl'] and not p.is_symlink()
 dest=O/'promotion'/p.relative_to(P);dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,dest);assert sha(p)==sha(dest)
for p in (O/'promotion/export_v1').rglob('*'):
 if p.is_file():assert p.read_bytes()==(O/'promotion/export_v2'/p.relative_to(O/'promotion/export_v1')).read_bytes()
assert sha(O/'producer/candidate_snapshot.json')=='1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5'
# Keep the preparation inventory valid in its own archived namespace before updating the current resume.
prep=O/'preparation_stage';prep.mkdir(exist_ok=True)
shutil.copyfile(O/'RESUME.md',prep/'RESUME.md')
old=(O/'RESUME.md').read_text(encoding='utf-8')
start='''# Megillah cycle2 promoted evidence package

Owner receipts report exact authorized canonical promotion complete: final snapshot 1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5, 31 proposals, 360 segments completed in all eight passes. Full31 native replay, idempotent resubmission and two byte-identical exports pass. Frozen promotion receipts and both exports are included under promotion/. This assembler verified receipt hashes and export byte identity; independent actual-canonical confirmation remains pending. producer/candidate_snapshot.json already contains the exact final snapshot bytes named by the submit receipt; no redundant snapshot is needed.

L06 total reported by the coordinator is2347/13641 per pass. No tractate is complete. Next unprocessed Megillah core is10b:25; this package authorizes no new extraction. Publication, remote exact-byte verification and independent actual-successor confirmation remain pending for the parent. No git commit or push was performed here.

The preparation-stage resume is preserved at preparation_stage/RESUME.md. PREPARATION_MANIFEST.json remains historical: its RESUME.md hash resolves to that archived file; all other original entries remain at their recorded paths. PACKAGE_MANIFEST.json describes the current complete package before publication.

'''
begin=old.index('The authoritative proposal')
end=old.index('Pending for the parent:')
(O/'RESUME.md').write_text(start+old[begin:end],encoding='utf-8')
pm=json.loads((O/'PREPARATION_MANIFEST.json').read_text())
for e in pm['files']:
 p=prep/'RESUME.md' if e['path']=='RESUME.md' else O/e['path']
 assert sha(p)==e['sha256']
files=[dict(path=p.relative_to(O).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='PACKAGE_MANIFEST.json']
manifest=dict(status='PROMOTED_EVIDENCE_PACKAGED_PUBLICATION_AND_INDEPENDENT_ACTUAL_CONFIRMATION_PENDING',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,file_count_excluding_manifest=len(files),preparation_resume_archive='preparation_stage/RESUME.md',owner_result_sha256=sha(O/'promotion/RESULT.json'),canonical_snapshot_bytes='producer/candidate_snapshot.json',no_source_corpus_copies=True,assembler_canonical_writes=0,assembler_commits=0,assembler_pushes=0)
(O/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(path=str(O),file_count=len(files)+1,bytes=sum(f['bytes'] for f in files),manifest_sha256=sha(O/'PACKAGE_MANIFEST.json'),resume_sha256=sha(O/'RESUME.md')),indent=2))
