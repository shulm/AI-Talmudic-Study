import pathlib,json,hashlib,shutil,datetime
OUT=pathlib.Path(__file__).parent;B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
ROOT=pathlib.Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126')
A=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/MEGILLAH_CYCLE3_PROMOTION_AUTHORIZATION_026.json');V=pathlib.Path('F:/Sefaria_QA/resume_20261203/megillah_promotion026/VERIFICATION_001.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert sha(A)=='f8eb032dd5b728f7024f09ce81d8edce0ae30a2df35a980385f5cfe0cfb61666'
assert sha(V)=='455e4d44f94d92cd9217bec5c073dfbadf812417964460dced13bfb183fc3d67'
entries=[]
def cp(src,rel):
 assert src.suffix in ['.json','.jsonl','.py','.md'] and not src.is_symlink(),str(src)
 before=sha(src);dst=OUT/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==before,str(dst)
 else:shutil.copyfile(src,dst)
 assert sha(src)==sha(dst)==before
 entries.append(dict(path=pathlib.Path(rel).as_posix(),source_path=str(src),sha256=before,bytes=dst.stat().st_size))
def tree(src,label,producer=False):
 for p in sorted(src.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(src)
  if any(part.startswith('promotion') or part in ['__pycache__','.git','.cache'] for part in rel.parts):continue
  if producer and len(rel.parts)>1:assert rel.parts[0] in ['detached_export','observations','repair_v1','repair_v2'],str(rel)
  cp(p,pathlib.Path(label)/rel)
for src,label in [('megillah_cycle3_detached_20261203','producer'),('review_megillah_cycle3_20261203','source_only'),('compare_megillah_cycle3_20261203','comparison'),('megillah_cycle3_lead_20261203','lead_receipts'),('megillah_cycle3_readiness_20261203','readiness'),('compare_megillah_next20_20261202','historical_cycle1_comparison'),('compare_megillah_cycle2_20261202','historical_cycle2_comparison')]:tree(B/src,label,src=='megillah_cycle3_detached_20261203')
for n in [388,393,401]:
 src=ROOT/f'delegated{n}_intake';m=read(src/'MANIFEST.json');m=m.get('files',m)
 for name,digest in m.items():assert sha(src/name)==digest
 tree(src,f'global_intakes/delegated{n}_intake')
cp(A,pathlib.Path('authorization')/A.name);cp(V,pathlib.Path('root_verification')/V.name)
for d in [OUT/'producer',OUT/'producer/repair_v1/final',OUT/'producer/repair_v2']:
 for n,digest in read(d/'ARTIFACT_MANIFEST.json')['files'].items():assert sha(d/n)==digest
for e in read(OUT/'source_only/MANIFEST.json')['files']:assert sha(OUT/'source_only'/e['path'])==e['sha256']
resume='''# Megillah cycle3 preparation-stage evidence package

Frozen evidence is prepared for root authorization026. Canonical promotion is executing separately; its growing output has not been copied or assessed here. Promotion receipts, independent actual-successor confirmation, publication and remote exact-byte verification remain pending in this package. No canonical writes, commits, pushes or next-scope work were performed by this packaging agent.

The authorized order is original proposal2127335c, typed qualification repair a25ef5f5, coverage propagation repair f7924edd, from base1f9256cc to expected final83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484. Expected380 completed per pass and34 proposals are authorization targets at this preparation stage, not independently observed current canonical state. Exact source scope remains20 cores:10b:25–30/11a:1–14. No next scope is authorized by this package.

Preserve the complete C3_P1 sequence: original comparison requires qualification of seven exclusive anonymous prooftext holders and10b27 inference voice; repair_v1 drafts and final preserve alternatives in14 superseded records; first comparator recheck supports that typed repair but finds four active cell rationales and a question observation still exclusive; repair_v2 changes only four rationales and rebinds observations; final bounded comparator recheck supports typed and active propagation repairs. No retroactive PASS. Claims, edges, source occurrences and source evidence remain preserved. All160 cells and46 observations are included. Named-prologue continuation and anonymous editorial voice remain alternatives, not forced historical speaker assignments.

Original source-only files, first reading, corrections, exposure and Windows write-length/split-write execution history are preserved. The original reader MANIFEST declares frozen-before-comparison but has no freeze timestamp. Global393/401 retain that limitation: chronology rests on attributed parent/declaration evidence; the initial parent freeze-order statement is not authenticated telemetry. Do not strengthen exposure or ordering claims from this package. Global388/393/401 are bounded technical intakes, not new independent semantic agreement.

C2_R1 remains the reader Amos/Amoz naming correction, not silently repaired. Historical R1–R3 and D1–D7, direction/granularity distinctions, first readings, repeated occurrences, exact zero dispositions and source-specific uncertainties remain in historical comparison files and current verdicts. Context earns no core credit. Comparator direct prior overlap4, conservative artifact exposure20, fresh-source-only credit0. Source-only reader identity and parent fork declaration are attributed evidence rather than platform telemetry. No admission, ML eligibility, human certification or full-tractate completion is claimed.

Parent resume: wait for owner frozen promotion receipt, then append exact ordered-submit/intermediate/final receipts,34-chain replay, idempotent resubmissions and two byte-identical exports. Add independent actual-successor confirmation and exact publication receipts when available. Finalize a new package manifest; preserve PREPARATION_MANIFEST and this preparation-stage resume as historical. Do not copy a still-growing directory or substitute detached success for actual canonical confirmation.
'''
(OUT/'RESUME.md').write_text(resume,encoding='utf-8')
for n in ['prepare_package.py','RESUME.md']:
 p=OUT/n;entries.append(dict(path=n,source_path=None,sha256=sha(p),bytes=p.stat().st_size))
manifest=dict(status='FROZEN_EVIDENCE_PREPARED_PROMOTION_PUBLICATION_INDEPENDENT_ACTUAL_CONFIRMATION_PENDING',prepared_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=entries,file_count_excluding_manifest=len(entries),total_bytes_excluding_manifest=sum(x['bytes'] for x in entries),excluded=['growing promotion output','full corpora','caches','credentials'],canonical_writes=0,commits=0,pushes=0)
(OUT/'PREPARATION_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');assert all(sha(OUT/e['path'])==e['sha256'] for e in entries)
print(json.dumps(dict(path=str(OUT),files=len(entries)+1,bytes=manifest['total_bytes_excluding_manifest'],manifest_sha256=sha(OUT/'PREPARATION_MANIFEST.json'),resume_sha256=sha(OUT/'RESUME.md')),indent=2))
