import pathlib,json,hashlib,shutil,datetime
O=pathlib.Path(__file__).parent;P=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_cycle3_detached_20261203/promotion_20261203')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert sha(P/'RESULT.json')=='d040e28cf745c2ebedd6c12f471102742a07acebb4afcb485883740e8dd34823'
assert sha(P/'receipt_manifest.json')=='1fc9f93d6862aba7ace0b6121be85ebaa8bd552554766542f056b15d38366950'
for n,digest in read(P/'receipt_manifest.json')['files'].items():assert sha(P/n)==digest
for p in P.rglob('*'):
 if not p.is_file():continue
 assert p.suffix in ['.json','.jsonl'] and not p.is_symlink()
 dest=O/'promotion'/p.relative_to(P);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);assert sha(p)==sha(dest)
exports=[]
for version in ['export_v1','export_v2']:
 d=O/'promotion'/version;assert sha(d/'manifest.json')=='b0c2d436d614c523d85cfec9a7d9b558b02aa0ac57feec05901e3ee583ba6c5d';exports.append({p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file()})
assert exports[0]==exports[1]
final='83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484'
assert sha(O/'producer/repair_v2/candidate_snapshot.json')==final
result=read(O/'promotion/RESULT.json');assert result['final_snapshot_sha256']==final and result['native_proposals']==34 and set(result['coverage']['completed_by_layer'].values())=={380}
archive=O/'preparation_stage';archive.mkdir(exist_ok=True);assert not (archive/'RESUME.md').exists();shutil.copyfile(O/'RESUME.md',archive/'RESUME.md')
old=(O/'RESUME.md').read_text(encoding='utf-8');keep=old[old.index('Preserve the complete C3_P1 sequence:'):old.index('Parent resume:')]
text='''# Megillah cycle3 promoted evidence package

Owner receipts report the exact authorized three-proposal promotion complete under preserved owner epoch2. Actual final snapshot83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484 has34 proposals and380 completed segments in all eight passes. Full34 native replay, all three idempotent resubmissions without final-pointer regression, and two identical exports pass in the frozen owner receipts. This assembler verified all receipt-manifest members, final snapshot bytes and byte-identical export sets; distinct actual-successor confirmation and publication verification remain pending. No duplicate submit is required.

Exact submit order remains original2127335c → typed repair a25ef5f5 → four-rationale repair f7924edd. The full producer/repair_v2/candidate_snapshot.json is the exact final snapshot named in the receipts. All actual submit/intermediate/idempotency/replay/export receipts are under promotion/. Coordinator reports L06 total2367/13641 per pass; no tractate is complete. No next-scope reading, comparison or production is authorized here. No canonical writes, git commit or push was performed by this packaging agent.

'''+keep+'''
Parent resume: append the distinct actual-successor confirmation when frozen, finalize publication, and verify exact remote bytes. PREPARATION_MANIFEST.json remains historical; its RESUME.md hash now resolves to preparation_stage/RESUME.md, while all other preparation entries remain unchanged at their original paths. PACKAGE_MANIFEST.json inventories this current package. Global401 supplied audit.json, audit.py, INPUT_HASHES.json and MANIFEST.json only; no REPORT.md was invented.
'''
(O/'RESUME.md').write_text(text,encoding='utf-8')
for e in read(O/'PREPARATION_MANIFEST.json')['files']:
 p=archive/'RESUME.md' if e['path']=='RESUME.md' else O/e['path'];assert sha(p)==e['sha256']
files=[dict(path=p.relative_to(O).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='PACKAGE_MANIFEST.json']
m=dict(status='PROMOTED_EVIDENCE_PACKAGED_DISTINCT_ACTUAL_CONFIRMATION_AND_PUBLICATION_PENDING',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,file_count_excluding_manifest=len(files),export_file_count_each=len(exports[0]),exports_byte_identical=True,owner_result_sha256=sha(O/'promotion/RESULT.json'),preparation_resume_archive='preparation_stage/RESUME.md',actual_final_snapshot_sha256=final,assembler_canonical_writes=0,commits=0,pushes=0)
(O/'PACKAGE_MANIFEST.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');assert all(sha(O/e['path'])==e['sha256'] for e in files)
print(json.dumps(dict(path=str(O),files=len(files)+1,bytes_excluding_manifest=sum(x['bytes'] for x in files),exports_each=len(exports[0]),manifest_sha256=sha(O/'PACKAGE_MANIFEST.json'),resume_sha256=sha(O/'RESUME.md')),indent=2))
