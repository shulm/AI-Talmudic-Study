import json,hashlib,pathlib,subprocess,importlib.util,contextlib
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l03-production/AI Talmudic Study');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');P=Path('F:/Sefaria_QA/readiness_20261202/L03_arakhin/cycle3_candidate_v3');A=Path('F:/Sefaria_QA/readiness_20261202/L03_arakhin/cycle3_promoted_v3');D=Path('F:/Sefaria_QA/arakhin_cycle3_independent_comparison_20261202');B=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L03/arakhin/bounded_010_20261202';C='8e635a828f0eee9da7e81d1ebccdfe42124eb86a';pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf8'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
authrel='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/ARAKHIN_CYCLE3_PROMOTION_AUTHORIZATION_012.json';ah='bd285e36caaeb5c2dfa7a43c70bc7215a83e6f238470326fa8d8a5feb3507680';pin(G/authrel,ah);auth=rd(G/authrel);assert hashlib.sha256(subprocess.check_output(['git','show','fc7d1b5f:'+authrel],cwd=G)).hexdigest()==ah
pin(A/'AUTHORIZATION.json',ah);receipt=rd(A/'PROMOTION_RECEIPT.json');sh=auth['expected_snapshot_sha256'];ph=auth['proposal_sha256'];pin(P/'INITIAL_PROPOSAL.json',ph);pin(P/'CANDIDATE.json',sh)
owner=rd(J/'OWNER.json');current=rd(J/'CURRENT.json');assert owner=={'owner':'L03/arakhin','epoch':3} and current['snapshot_sha256']==sh;pin(J/'snapshots'/f'{sh}.json',sh);actual=rd(J/'snapshots'/f'{sh}.json');assert len(actual['proposals'])==13 and actual['proposals'][-1]==ph
pin(D/'v3_recheck/MANIFEST.json',auth['review_manifest_sha256']);reviewmanifest=rd(D/'v3_recheck/MANIFEST.json')
for f in reviewmanifest['files']:pin(D/'v3_recheck'/f['path'],f['sha256'])
rv=rd(D/'v3_recheck/VERDICT.json');assert rv==auth['independent_review'];assert rv['candidate_sha256']==sh and rv['proposal_sha256']==ph
pin(D/'MANIFEST.json',rv['prior_rework_manifest_sha256']);original=rd(D/'MANIFEST.json')
for f in original['files']:pin(D/f['path'],f['sha256'])
pin(R/'delegated344_intake/audit.json',rv['intake344_sha256']);intake=rd(R/'delegated344_intake/audit.json');assert intake['original_verdict']['verdict']=='REWORK_TARGETED';pin(D/'READER_RECONCILIATION.json',rv['prior_reader_reconciliation_sha256']);quals=rd(D/'QUALIFICATIONS.json');prior=rd(R/'delegated297_recheck/verdict.json')
for pkg in [P]:
 man=rd(pkg/'MANIFEST.json')
 for n,h in man['files'].items():pin(pkg/n,h)
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');spec=importlib.util.spec_from_file_location('native353',runner);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
job,segments=m.load(J);assert job['source_sha256']==auth['source_sha256'];state=m.empty()
for h in actual['proposals']:
 p=J/'proposals'/f'{h}.json';pin(p,h);old=state['proposals'];state=m.validate_apply(state,rd(p),segments,job);state['proposals']=old+[h]
assert m.encoded(state)==(J/'snapshots'/f'{sh}.json').read_bytes()==(P/'CANDIDATE.json').read_bytes();report=m.report(state,segments);assert set(report['completed_by_layer'].values())=={190}
# Prevent every canonical write, including lock-file writes, while exercising native idempotent early return.
original_immutable=m.immutable;m.lock=lambda _:contextlib.nullcontext()
def readonly_immutable(path,data):assert Path(path).is_file() and Path(path).read_bytes()==data
def forbidden(*args,**kwargs):raise AssertionError('Canonical mutation attempted')
m.immutable=readonly_immutable;m.atomic=forbidden
idempotency=m.submit(J,P/'INITIAL_PROPOSAL.json','L03/arakhin',3);assert idempotency==receipt['idempotency']
# Generate one native export only under this new intake directory, never under canonical job.
exportdir=O/'native_export'
def local_immutable(path,data):
 path=Path(path);assert path.resolve().is_relative_to(exportdir.resolve());return original_immutable(path,data)
m.immutable=local_immutable;export=m.export(J,exportdir);pin(exportdir/'manifest.json','e1280cc67f4c41afe83e2d70bb8518b3c861b12f3f034344bc41748ea7eb5fc3')
for root in [A/'export_a',A/'export_b',B/'export']:
 files={p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()};ours={p.relative_to(exportdir).as_posix():sha(p) for p in exportdir.rglob('*') if p.is_file()};assert files==ours
base=rd(J/'snapshots'/f"{auth['base_snapshot_sha256']}.json");bi={x['id']:x for x in base['records']};si={x['id']:x for x in state['records']}
for rid in receipt['preserved_repair_ids']:assert si[rid]==bi[rid]
assert len(receipt['preserved_repair_ids'])==15
pin(B/'PUBLICATION_MANIFEST.json','b98ee9f9f564e7f25ecb211c212fd653a5b1da0b6cbed3eba242b1e935a8affd');pub=rd(B/'PUBLICATION_MANIFEST.json');assert len(pub['files'])==432
# Read exact Git blobs in one process, without printing files or opening NEXT20 readiness semantically.
paths=list(pub['files'])+['PUBLICATION_MANIFEST.json'];proc=subprocess.Popen(['git','cat-file','--batch'],cwd=W,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for n in paths:
 h=pub['files'].get(n,sha(B/n));pin(B/n,h);rel=(B/n).relative_to(W).as_posix();proc.stdin.write((C+':'+rel+'\n').encode());proc.stdin.flush();header=proc.stdout.readline().decode().split();assert len(header)==3 and header[1]=='blob';data=proc.stdout.read(int(header[2]));assert proc.stdout.read(1)==b'\n' and hashlib.sha256(data).hexdigest()==h
proc.stdin.close();assert proc.wait()==0
remote=subprocess.check_output(['git','ls-remote','origin','refs/pull/22/head'],cwd=W).decode().strip();assert remote.split()[0]==C
published_original=rd(B/'independent_comparison/MANIFEST.json');assert published_original==original
for f in original['files']:assert sha(B/'independent_comparison'/f['path'])==f['sha256']
# Ensure all prior/candidate review qualifications and technical limits are literally present in publication.
published_auth=rd(B/'AUTHORIZATION.json');assert published_auth==auth;assert published_auth['independent_review']['granular_limit']==intake['mapping_scope_limit']
assert sha(B/'independent_comparison/READER_RECONCILIATION.json')==rv['prior_reader_reconciliation_sha256'];assert rd(B/'independent_comparison/QUALIFICATIONS.json')==quals
for p,h in pins.items():assert sha(p)==h
out={'kind':'delegated353_actual_successor_publication_verification','status':'PASS_EXACT_ACTUAL_AND_PUBLICATION_WITH_QUALIFICATIONS','snapshot_sha256':sh,'proposal_sha256':ph,'owner':owner,'authority_sha256':ah,'authority_git_commit':'fc7d1b5f','native_proposals_replayed':13,'completed_each_pass':190,'native_idempotent_guarded_readonly_result':idempotency,'canonical_writes':0,'native_export_manifest_sha256':sha(exportdir/'manifest.json'),'native_export_files':len(ours),'two_existing_exports_and_published_export_equal_native':True,'publication_manifest_sha256':sha(B/'PUBLICATION_MANIFEST.json'),'publication_member_hashes_and_git_blobs':432,'publication_commit':C,'remote_pr22_head':remote,'preserved_prior_repair_ids':receipt['preserved_repair_ids'],'original_rework_manifest_sha256':sha(D/'MANIFEST.json'),'repaired_comparison_manifest_sha256':sha(D/'v3_recheck/MANIFEST.json'),'repaired_comparison':rv,'qualifications':quals,'prior297_qualifications':prior,'shared_reader_omission':rd(D/'READER_RECONCILIATION.json'),'original344_mapping_limit':intake['mapping_scope_limit'],'original344_reconciliation_id_limit':intake['supplemental_reconciliation_id_limit'],'limits':['Technical actual/replay/publication verification; no new semantic adjudication.','Same coordinator comparator repair recheck retained with52claim correspondence scope, not all369individual semantic mapping.','Source loader parses full pinned corpus for replay; no new6b17–7a18source reading or next-scope credit. NEXT20_READINESS publication member hashed only.','Original failedv1 and v2REWORK remain external drafts, not extra accepted proposals.','Native submit exercised only idempotent early return with lock replaced by no-op and all canonical writes blocked; existing proposal bytes verified rather than rewritten.'],'new_source_credit':0,'new_comparison_credit':0,'new_context_credit':0,'admission':False,'ml_eligible':False,'human_certification':False,'publication_only_no_merge':True}
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
man={'kind':'immutable353_actual_verification','files':{p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(man,f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'audit':sha(O/'audit.json'),'exports':len(ours),'publication_files':432,'snapshot':sh}))
