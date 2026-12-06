from pathlib import Path
import json,hashlib,sys
O=Path(__file__).parent; R=O.parent; D=Path('F:/Sefaria_QA/readiness_20261202_cycle3/L02_sotah/detached'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah'); pins={}; checks=[]
def sha(p):
 p=Path(p); h=hashlib.sha256(p.read_bytes()).hexdigest(); pins[str(p)]=h; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b): checks.append({'check':n,'passed':bool(b)}); assert b,n
ck('parentfreeze',sha(D.parent/'PARENT_FREEZE_RECEIPT.json')=='440e3c0a3d88194652221f3c562349254b24a8bb8e8b6987c33ea96340cb75ca')
ck('readerfreeze',sha(R/'delegated285_source/immutable_manifest.json')=='7fc6786e4b8dcbb4bf389d1e33dd7cb0a22d528943b014a694fd72f0a272ce1b')
ck('intake261',sha(R/'delegated291_intake/immutable_manifest.json')=='b97943459d1678ea1e046eb9c651924904804e689ae8b6ee7e050784493247f7')
for f,h in read(R/'delegated291_intake/immutable_manifest.json')['files'].items(): ck('291 '+f,sha(Path(f) if Path(f).is_absolute() else R/'delegated291_intake'/f)==h['sha256'])
for f in read(R/'delegated285_source/immutable_manifest.json')['files']: ck('reader '+f['path'],sha(f['path'])==f['sha256'])
receipt=read(D/'DRAFT_RECEIPT.json')
for f,h in receipt['files'].items(): ck('draft '+f,sha(D/f)==h)
ck('candidate exact',sha(D/'candidate_epoch4.json')=='d24ecefc3c62c2aa192fc6aec319f458cffa6bec4539cb1892850e1a4f4a2535')
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1'); sys.path.insert(0,str(rd)); import runner as run
for n in ['runner.py','schema.json','PROTOCOL.md']: sha(rd/n)
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()}; j,segs=run.load(J); p=read(D/'candidate_epoch4.json'); reader=read(R/'delegated285_source/initial_reading.json'); base=read(J/'snapshots'/(receipt['base_snapshot_sha256']+'.json'))
ck('current121base owner',read(J/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']=='b357bcab4904703d5b35d52803d8557e2a5873acbad9bc3ece7965a9c7e861e9' and read(J/'OWNER.json')=={'epoch':4,'owner':'/root/sanhedrin'})
state=run.empty()
for h in base['proposals']:
 q=read(J/'proposals'/(h+'.json')); ck('chain '+h,sha(J/'proposals'/(h+'.json'))==h); prev=state['proposals']; state=run.validate_apply(state,q,segs,j); state['proposals']=prev+[h]
ck('base replay',run.encoded(state)==run.encoded(base)); state=run.validate_apply(state,p,segs,j); state['proposals']=base['proposals']+[sha(D/'candidate_epoch4.json')]; ck('predicted exact bytes',run.encoded(state)==(D/'predicted_snapshot.json').read_bytes())
cores={segs[c['segment_id']]['ref'] for c in p['coverage']}; ck('20 cores160cells',len(cores)==20 and len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160); ck('reader same cores',cores=={segs[c['segment_id']]['ref'] for c in reader['coverage'] if c['extraction_state']=='completed'})
sourceinfo=next(t for t in read(J/'source_manifest.json')['tractates'] if t['title']=='Sotah'); sourcepath=Path(j['source_root'])/sourceinfo['source_path']; ck('original source',sha(sourcepath)==p['source_sha256']==reader['source_sha256'])
inputs=[]
for s in segs.values():
 if s['ref'] in cores: inputs.append({'ref':s['ref'],'source':s,'reader_records':[r for r in reader['records'] if any(e['segment_id']==s['id'] for e in r['evidence'])],'producer_records':[r for r in state['records'] if any(e['segment_id']==s['id'] for e in r['evidence'])],'reader_coverage':[c for c in reader['coverage'] if c['segment_id']==s['id']],'producer_coverage':[c for c in state['coverage'] if c['segment_id']==s['id']]})
ck('canonical unchanged',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()})
(O/'comparison_inputs.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(O/'presemantic_validation.json').write_text(json.dumps({'status':'PASS','checks':checks,'pins':pins,'base_chain':base['proposals'],'canonical_unchanged':True,'candidate_records':len(p['records']),'reader_records':len(reader['records']),'source_scope':list(cores),'new_credit':0},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASS pinned base chain + candidate replay; counts recorded dynamically in receipt')
