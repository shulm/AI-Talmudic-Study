from pathlib import Path
import json,hashlib,subprocess,datetime
O=Path(__file__).parent
W=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study')
B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
rel='research/bavli_dataset_runs/run_20261125_01/lanes/L06/wave_20261206_block02_actual'
p=W/rel;c='c878e4f244785befd6afd4edab2faa2c8e2978e3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(n,x):(O/n).write_text(json.dumps(x,indent=2)+'\n')
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
save('START_ACK.json',dict(actual_utc=start,scope='Independent local Git publication bytes only; remote pending'))
m=p/'PACKAGE_MANIFEST.json';assert sha(m)=='719368a1e8dd40aa10e8255655d9127c711104f3a4c8fd471ad9d67afbf5006f'
f=read(m)['files'];assert len(f)==201
allfiles={x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
assert set(allfiles)==set(f)|{'PACKAGE_MANIFEST.json'}
for n,h in f.items():assert allfiles[n]==h
for n,h in allfiles.items():
 blob=subprocess.check_output(['git','show',c+':'+rel+'/'+n],cwd=W)
 assert hashlib.sha256(blob).hexdigest()==h
r=read(B/'wave_20261206_block02_promotion/receipt_manifest.json')['files']
for n,h in r.items():assert sha(p/n)==h
failure=B/'wave_20261206_block02_lead/PUSH_FAILURE.json'
assert failure.exists()
save('LOCAL_PUBLICATION_VERDICT.json',dict(status='PASS_LOCAL_GIT_BYTES_REMOTE_PUBLICATION_PENDING',actual_start_utc=start,actual_completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),commit=c,package_manifest_sha256=sha(m),verified_git_blobs=allfiles,actual_receipt_members_matched=len(r),push_failure_sha256=sha(failure),push_failure=read(failure),remote_verified=False,global_acceptance=False,prior_actual_verdict_sha256=sha(O.parent/'TECHNICAL_VERDICT.json'),canonical_writes=0,fresh_source_credit=0,qualification='Additive local technical verification only. All earlier authority restrictions, original failures and exposure limitations remain.'))
save('MANIFEST.json',dict(files={x.name:sha(x) for x in O.iterdir() if x.is_file() and x.name!='MANIFEST.json'},actual_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
print(sha(O/'LOCAL_PUBLICATION_VERDICT.json'),sha(O/'MANIFEST.json'))
