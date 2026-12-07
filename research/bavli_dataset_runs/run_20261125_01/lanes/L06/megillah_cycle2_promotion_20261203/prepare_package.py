import pathlib,json,hashlib,datetime,shutil
OUT=pathlib.Path(__file__).parent
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
A=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/MEGILLAH_CYCLE2_PROMOTION_AUTHORIZATION_013.json')
V=pathlib.Path('F:/Sefaria_QA/megillah_binding_20261203/VERIFICATION_001.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert sha(A)=='0b8078b832d9e63ca7b89b590e418059c737cce31cae0c51fd55bd3e6f00c0db'
assert sha(V)=='ee00378a71dd7f891ede27f85d5789dce16d079a46584179015d1d36a749f8a8'
entries=[]
def copy(src,rel,expected=None):
 assert src.suffix in ['.json','.jsonl','.py','.md'] and not src.is_symlink()
 digest=sha(src)
 if expected:assert digest==expected,(str(src),digest,expected)
 dst=OUT/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==digest,str(dst)
 else:shutil.copyfile(src,dst)
 assert sha(dst)==sha(src)==digest
 entries.append(dict(path=str(rel).replace('\\','/'),original_path=str(src),sha256=digest,bytes=dst.stat().st_size))
pd=B/'megillah_cycle2_detached_20261202'
for name,digest in read(pd/'ARTIFACT_MANIFEST.json')['files'].items():
 assert 'promotion' not in name
 copy(pd/name,pathlib.Path('producer')/name,digest)
copy(pd/'ARTIFACT_MANIFEST.json',pathlib.Path('producer/ARTIFACT_MANIFEST.json'))
for directory,label in [('review_megillah_cycle2_20261202','source_only'),('compare_megillah_cycle2_20261202','comparison'),('megillah_cycle2_lead_20261202','lead_receipts'),('compare_megillah_next20_20261202','historical_cycle1_comparison')]:
 root=B/directory
 for p in sorted(root.rglob('*')):
  if p.is_file():copy(p,pathlib.Path(label)/p.relative_to(root))
copy(A,pathlib.Path('authorization')/A.name)
copy(V,pathlib.Path('root_verification')/V.name)
for name,digest in read(OUT/'source_only/manifest.json')['files'].items():assert sha(OUT/'source_only'/name)==digest
resume='''# Megillah cycle2 frozen evidence package

Prepared frozen evidence for authorized versioned publication of exact Megillah 10b:5–24. This package assembly performs no canonical write, extraction, git commit or push. The separate owner is handling canonical promotion. Promotion output is deliberately absent from this preparation-stage inventory.

The authoritative proposal is producer/proposal_v2.json, SHA256 b8dffa210b45db200b98035fa027b7307a4b71ca9c1ad1f8b7246bd8c61488b4. The invalid original duplicate-David-ID proposal and failure receipt remain preserved. Expected successor is 1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5; authorization expects 360 completed segments per pass after promotion, not a preparation-stage observation of canonical state.

Read comparison/BOUNDED_VERDICT.json together with UNPAIRED_RECONCILIATION_ADDENDUM.json and both freeze manifests. All 160 cells and 235 producer/402 reader records were compared; 21 producer and 41 reader zero cells retain their dispositions. Reader C2_R1 remains uncorrected in its original bytes: English Amos for אמוץ must be understood as Amoz/Amotz, distinct from עמוס. Producer wording is correct. Preserve historical R1–R3 and D1–D7 in historical_cycle1_comparison, including the additive receipt disclosing the earlier missed native graph/tail checks; do not imply retroactive completeness.

Continuation arrows differ: producer later→earlier means continuation-of, reader earlier→later means continues-to. The native contract does not settle direction. Granularity, attribution roles, transitive argument compression and context dependency mappings are not automatic agreement or omission scores. Keep first readings, corrections, repetitions and both David occurrences. Context 10b:25–27 earns no core credit; safe semantic end is27, new topic28. Comparator's nine prior overlaps10b:5–13 earn no fresh-source-only credit. No admission, ML eligibility, human certification or full-tractate certification is claimed.

Pending for the parent: receive the owner's frozen canonical submit receipt, full31 replay, idempotency result and two byte-identical export receipts; append the actual frozen promotion artifacts and independent actual-successor check; finalize the package inventory and hashes; commit/publish and verify exact remote bytes. These steps are pending in this package, not asserted to be absent or failed elsewhere. Do not copy a growing promotion directory. PREPARATION_MANIFEST.json inventories only this preparation stage and should remain historical when a final publication manifest is added.
'''
(OUT/'RESUME.md').write_text(resume,encoding='utf-8')
for name in ['RESUME.md','prepare_package.py']:
 p=OUT/name;entries.append(dict(path=name,original_path=None,sha256=sha(p),bytes=p.stat().st_size))
manifest=dict(status='FROZEN_EVIDENCE_PREPARED_PENDING_ACTUAL_PROMOTION_RECEIPTS_AND_PUBLICATION',prepared_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=entries,file_count_excluding_this_manifest=len(entries),total_bytes_excluding_this_manifest=sum(e['bytes'] for e in entries),excluded=['original source corpus','growing promotion_20261203 subtree','caches','credentials'],canonical_writes=0,git_commits=0,git_pushes=0)
(OUT/'PREPARATION_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert all(sha(OUT/e['path'])==e['sha256'] for e in entries)
print(json.dumps(dict(path=str(OUT),files=len(entries)+1,manifest_sha256=sha(OUT/'PREPARATION_MANIFEST.json'),bytes=manifest['total_bytes_excluding_this_manifest']),indent=2))
