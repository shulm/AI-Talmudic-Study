import json,hashlib,collections,datetime,importlib.util,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20b_20261203/recheck041');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
pin(D/'MANIFEST.json','1f1e4e0fd58b6743a8176f6097db393f2fabc376fe81e950559fea88cb6d3ab5')
mf=rd(D/'MANIFEST.json');assert len(mf['files'])==12
for n,h in mf['files'].items():pin(D/n,h)
for folder in ['delegated451_source_intake','delegated453_intake']:
 for n,h in rd(R/folder/'MANIFEST.json')['files'].items():pin(R/folder/n,h)
report=rd(D/'REPORT.json');assert sha(D/'REPORT.json')=='fda2bb9592f829761538bc05e7411e1317c35a31a3d35b07f889008afb59218c'
spec=importlib.util.spec_from_file_location('frozen_recheck',D/'verify_only.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
mechanical=v.verify(run_native=False)
for x in mechanical['pins']:pin(x['path'],x['sha256'])
saved=rd(D/'MECHANICAL_RECHECK.json');assert {k:z for k,z in mechanical.items() if k!='native'}=={k:z for k,z in saved.items() if k!='native'}
P=v.B
pin(P/'DELIVERY_MANIFEST.json',report['producer_delivery_sha256']);pin(P/'REPAIR_PROPOSAL_041.json',report['producer_proposal_sha256']);pin(P/'DETACHED_SNAPSHOT_041.json',report['candidate_sha256'])
cmd=[sys.executable,'-B','-X','utf8',str(P/'repair_041.py'),'--verify-only']
run=subprocess.run(cmd,capture_output=True,text=True,encoding='utf8');assert run.returncode==0,run.stderr
native=json.loads(run.stdout);assert native['proposal_sha256']==report['producer_proposal_sha256'] and native['candidate_sha256']==report['candidate_sha256'] and native['full_native_replay']=='39+040+041'
prop=rd(P/'REPAIR_PROPOSAL_041.json');old=rd(v.A/'DETACHED_SNAPSHOT_040.json');new=rd(P/'DETACHED_SNAPSHOT_041.json');src=rd(next(p for p in pins if p.endswith('Wikisource Talmud Bavli.json')));ss={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):ss['seg_'+hashlib.sha256('|'.join(['Bava Batra',src['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]]=t
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():
   t=ss[x['segment_id']];assert 0<=x['start_char']<x['end_char']<=len(t) and t[x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for z in x.values():walk(z)
 elif isinstance(x,list):
  for z in x:walk(z)
walk(prop)
source=rd(R/'delegated451_source_intake/AUDIT.json');prior=rd(R/'delegated453_intake/audit.json')
assert {c['segment_id'] for c in prop['coverage']}=={c['id'] for c in source['scope']['core_coordinates']}
assert len(mechanical['cells'])==160 and len({(c['segment_id'],c['layer']) for c in mechanical['cells']})==160
out=dict(kind='delegated458_nonblind_bounded_BB041_technical_repair_intake',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS_TECHNICAL_LOCAL_SAME_COMPARATOR_RESOLUTION_ONLY',own_checks=['451 and453 immutable hashes','13 recheck members including manifest','exact producer freeze and delivery pins','34 replacements36additions70 delta records','15 seed edits19 pure ID dependent replacements','all160 cells exact preservation and coverage','all active dependencies and exact reverse dependency closure within stated typed-scope limits','delta original-source quotes and offsets','all untouched records exact and original claims preserved','read-only native full39+040+041 replay via inspected repair_041.py --verify-only'],own_native_execution=dict(command=cmd,returncode=run.returncode,stdout=run.stdout,stderr=run.stderr),delta_quote_instances=quotes,mechanical_result=mechanical,attributed_same_comparator_report=report,semantic_adjudications_attributed=rd(D/'SOURCE_ADJUDICATIONS.json'),preserved_original_history=rd(D/'PRESERVED_HISTORY.json'),preserved_checker_failures=[rd(D/'PREFREEZE_FAILURE001.json'),rd(D/'PREFREEZE_FAILURE002.json')],original453_limits=prior['limitations'],current_repair_limits=report['limits'],core_refs=prior['core_refs'],original_REWORK_TARGETED_retained=True,source_total_unchanged=3036,source_credit=0,comparison_credit=0,independent_review_credit=0,context_credit=0,canonical_writes=0,admission=False,publication=False,limitations=['P01/P02/P03 semantic resolution is the same nonblind comparator local judgment; this intake does not newly adjudicate it.','G01/G02/G03/U01 and historical prose claim-scope exception remain; no whole-history typed-scope PASS.','Original source451 and comparison453 remain unchanged. Technical replay is not scholarly certification or all-pairs graph completeness.','Self-reported agent role/access extent is not independent runtime telemetry.'])
for p,h in pins.items():assert sha(p)==h
save('audit.json',out);save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}))
print(json.dumps(dict(result='PASS',replacements=34,additions=36,cells=160,delta_quotes=quotes,native=native,manifest=sha(O/'MANIFEST.json'))))
