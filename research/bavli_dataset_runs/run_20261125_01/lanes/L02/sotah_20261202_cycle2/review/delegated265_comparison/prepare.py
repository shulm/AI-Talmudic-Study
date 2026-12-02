from pathlib import Path
import json,hashlib,sys
O=Path(__file__).parent; R=O.parent; D=Path('F:/Sefaria_QA/readiness_20261202_cycle2/L02_sotah/detached'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah'); pins={}; checks=[]
def sha(p):
 p=Path(p); h=hashlib.sha256(p.read_bytes()).hexdigest(); pins[str(p)]=h; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b): checks.append({'check':n,'passed':bool(b)}); assert b,n
ck('parentfreeze',sha(D.parent/'PARENT_FREEZE_RECEIPT.json')=='6e9d4b171dc7c77e0298441e1299d26b4e1748cfb6e91868968cb0b8fb434ffd')
ck('readerfreeze',sha(R/'delegated252_source/immutablemanifest.json')=='d3661fe1e8676690b6864051c4ba0197bdded091084274d581905b58e4a9a43d')
ck('intake261',sha(R/'delegated261_intake/MANIFEST.json')=='64a788a1756634f455a04fc9e0594b121a8876b4b9d367f51d428c6ae8c8fa1f')
for f in read(R/'delegated261_intake/MANIFEST.json')['files']: ck('261 '+f['path'],sha(R/'delegated261_intake'/f['path'])==f['sha256'])
for f,h in read(R/'delegated252_source/immutablemanifest.json')['files'].items(): ck('reader '+f,sha(R/'delegated252_source'/f)==h)
receipt=read(D/'DRAFT_RECEIPT.json')
for f,h in receipt['files'].items(): ck('draft '+f,sha(D/f)==h)
ck('candidate exact',sha(D/'candidate_epoch4.json')=='121615126653cc3e3f879700f04a7a183bbc5685b2dffb27082ea4b1630bfe7d')
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1'); sys.path.insert(0,str(rd)); import runner as run
for n in ['runner.py','schema.json','PROTOCOL.md']: sha(rd/n)
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()}; j,segs=run.load(J); p=read(D/'candidate_epoch4.json'); reader=read(R/'delegated252_source/reading.json'); base=read(J/'snapshots'/(receipt['base_snapshot_sha256']+'.json'))
ck('current121base owner',read(J/'CURRENT.json')['snapshot_sha256']==receipt['base_snapshot_sha256']=='36781cf8ec855d72533217ef3d2acb10468c855c84a3eb48ad4781d4f36cfd96' and read(J/'OWNER.json')=={'epoch':4,'owner':'/root/sanhedrin'})
state=run.empty()
for h in base['proposals']:
 q=read(J/'proposals'/(h+'.json')); ck('chain '+h,sha(J/'proposals'/(h+'.json'))==h); prev=state['proposals']; state=run.validate_apply(state,q,segs,j); state['proposals']=prev+[h]
ck('base replay',run.encoded(state)==run.encoded(base)); state=run.validate_apply(state,p,segs,j); state['proposals']=base['proposals']+[sha(D/'candidate_epoch4.json')]; ck('predicted exact bytes',run.encoded(state)==(D/'predicted_snapshot.json').read_bytes())
cores={segs[c['segment_id']]['ref'] for c in p['coverage']}; ck('20 cores160cells',len(cores)==20 and len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160); ck('reader same cores',cores=={c['segment_id'] for c in reader['coverage']})
sourceinfo=next(t for t in read(J/'source_manifest.json')['tractates'] if t['title']=='Sotah'); sourcepath=Path(j['source_root'])/sourceinfo['source_path']; ck('original source',sha(sourcepath)==p['source_sha256']==reader['source_sha256'])
inputs=[]
for s in segs.values():
 if s['ref'] in cores: inputs.append({'ref':s['ref'],'source':s,'reader_records':[r for r in reader['records'] if any(e['segment_id']==s['ref'] for e in r['evidence'])],'producer_records':[r for r in state['records'] if any(e['segment_id']==s['id'] for e in r['evidence'])],'reader_coverage':[c for c in reader['coverage'] if c['segment_id']==s['ref']],'producer_coverage':[c for c in state['coverage'] if c['segment_id']==s['id']]})
ck('canonical unchanged',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()})
(O/'comparison_inputs.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(O/'presemantic_validation.json').write_text(json.dumps({'status':'PASS','checks':checks,'pins':pins,'base_chain':base['proposals'],'canonical_unchanged':True,'candidate_records':len(p['records']),'reader_records':len(reader['records']),'source_scope':list(cores),'new_credit':0},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASS pins and full10base+candidate replay;220 producer164 reader records;20cores160cells')
