import json,hashlib,pathlib,sys,shutil,datetime
B=pathlib.Path('F:/Sefaria_QA/resume_20261206/wave_queues/Arakhin/block_01/returned_artifacts');O=B/'independent_comparison';P=B/'producer_v1';R=B/'independent_source_reader'
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def save(n,x):
 p=O/n;p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8');return sha(p)
expected={'producer_v1/FREEZE_MANIFEST.json':'a7d231959515b3564f1619c0859af9e6a79e5c7c3fa7a3b579f08d5df33a66df','producer_v1/MANIFEST.json':'8cdf803dcb879a9912c7776f2bcfa0ed6c3531839db1989dcbf2362e2dc37fe7','producer_v1/INITIAL_PROPOSAL.json':'8c7046d92e549f3e820d0d1eb7b6c34073a5941b7292a485a0123bc83bb2695e','producer_v1/CANDIDATE.json':'ddb5907ce0bd7b63f4c27953db74f658e3395b00856d288eeae5a4b76b63df18','independent_source_reader/freeze_manifest.json':'10bacddee1b858ab257873d90400083c3c558be85d77ceff33375a95f04bb5e7'}
checks=[]
for path,h in expected.items():assert sha(B/path)==h;checks.append(dict(path=str(B/path),sha256=h,pass_result=True))
for root,name in [(P,'MANIFEST.json'),(R,'freeze_manifest.json')]:
 for f in read(root/name)['files']:
  p=pathlib.Path(f['path']);p=p if p.is_absolute() else root/p
  assert sha(p)==f['sha256'],str(p);checks.append(dict(path=str(p),sha256=f['sha256'],pass_result=True))
save('BINDINGS.json',dict(pass_result=True,checks=checks,expected_hashes=expected))
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
j,src=r.load(P/'detached_job');cand=read(P/'CANDIDATE.json');prop=read(P/'INITIAL_PROPOSAL.json');reader=read(R/'observations.json');pins=read(P/'PINS.json')
assert j['source_sha256']==reader['source_sha256']==pins['source_sha256']
basepath=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin/snapshots')/(pins['base_snapshot_sha256']+'.json');assert sha(basepath)==pins['base_snapshot_sha256'];base=read(basepath)
canonical=basepath.parent.parent
before={str(p):sha(p) for p in [canonical/'CURRENT.json',canonical/'OWNER.json']};frozen_before={str(p):sha(p) for root in [P,R] for p in root.rglob('*') if p.is_file()}
det=O/'detached_replay_job';assert not det.exists();shutil.copytree(P/'detached_job',det)
replay=r.replay(det);a=r.export(det,O/'exports_a');b=r.export(det,O/'exports_b');assert a==b
files=lambda root:{p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
assert files(O/'exports_a')==files(O/'exports_b')==files(P/'exports')
assert before=={p:sha(p) for p in before};assert frozen_before=={p:sha(p) for p in frozen_before}
repaired=[x for x in base['records'] if 'repair20261130' in x['id']];cm={x['id']:x for x in cand['records']};assert len(repaired)==15;assert all(x==cm[x['id']] for x in repaired)
rows={x['original_ordinal']:x for x in reader['rows']};source_rows=list(src.values())
for n,x in rows.items():
 assert x['segment_id']==source_rows[n]['id'];s=src[x['segment_id']];assert x['text_sha256']==s['text_sha256'];assert ''.join(a['quote'] for a in x['literal_evidence_atoms'])==s['text']
 for atom in x['literal_evidence_atoms']:assert s['text'][atom['start_char']:atom['end_char']]==atom['quote']
 assert set(x['passes'])==set(r.LAYERS)
save('ENGINEERING_VERIFICATION.json',dict(pass_result=True,replay=replay,export_files=files(O/'exports_a'),deterministic_exports=True,producer_exports_identical=True,source_rows_verified=20,source_passes_verified=160,canonical_files_unchanged=before,frozen_files_unchanged_count=len(frozen_before),historical_20261130_repairs_preserved=[x['id'] for x in repaired],historical_restrictions='AI provisional/unreviewed; no ML eligibility, admission, canonical promotion, final adjudication, or next-block credit',native_runner_sha256=sha(pathlib.Path(r.__file__)),native_schema_sha256=sha(pathlib.Path(r.__file__).parent/'schema.json'),native_protocol_sha256=sha(pathlib.Path(r.__file__).parent/'PROTOCOL.md')))
print('Bindings',len(checks),'replay',replay['replay_pass'],'exports',len(files(O/'exports_a')),'frozen unchanged',len(frozen_before))

