import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated380_source';P=Path('F:/Sefaria_QA/horayot_cycle7_20261203');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text('utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins={D/'FREEZE.json':'cefb8e2095ce7ebaa9a31e998cdcf0ef66fc160d4c8188dd8127823915ccbbaf',D/'FREEZE_ADDENDUM_01.json':'cbe4fc6caf50604109bba96e211fa83e06f1bef3cf6d61133d34fb858ecfeb83',D/'initial_reading.json':'22fc80faac6424a4097787d01c201ebdd1a46f40542947ebe4fbb9b114383cec',D/'reading_addendum_01.json':'9d2a18e883c09467ce5e6acd8cec405bf8616b8621a257c707a439a03df35668',R/'delegated389_intake/MANIFEST.json':'6235ad0a9a55d0f7a0c296746c50c010e0b584384fb316f4b570d84e63d6913d',P/'hash_manifest.json':'30dda580711b4662e175a2e4b6d984c084adae8d0f588e1b0c6294abbde8b907',P/'proposal.json':'8f269622b7554372b6f593fa61860d9c9abde5326a396d84f4a1f44ab3e0a507',P/'candidate_snapshot.json':'21df92bccf2d18de729dae81596c4cbc2a0c769fc9b94a898deef0fe1feaf0c4'}
for f,v in pins.items():assert h(f)==v
for name in ['FREEZE.json','FREEZE_ADDENDUM_01.json']:
 for f in rd(D/name)['artifacts']:assert h(D/f['path'])==f['sha256']
for n,v in rd(R/'delegated389_intake/MANIFEST.json')['files'].items():assert h(R/'delegated389_intake'/n)==v
for n,v in rd(P/'hash_manifest.json').items():assert h(P/n)==v
job=rd(R/'jobs/bavli_horayot_next380.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner391',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()}
bh='865dcf793fef013072c5d21c0aa11ab2d5f9f3f06e797193a7163c29bdbd8316';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh;base=rd(J/'snapshots'/f'{bh}.json');assert h(J/'snapshots'/f'{bh}.json')==bh;s=m.empty();assert len(base['proposals'])==18
for ph in base['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base);p=rd(P/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch']);old=s['proposals'];s=m.validate_apply(s,p,segs,j);s['proposals']=old+[h(P/'proposal.json')];assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes()
a0=rd(D/'initial_reading.json');a=rd(D/'reading_addendum_01.json');assert len(a0['records'])==363 and len(a['records'])==364;pm={r['id']:r for r in p['records']};am={r['id']:r for r in a['records']};q=0
for ver in [a0,a]:
 for r in ver['records']:
  for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];q+=1
inherited=rd(P/'INHERITED_QUALIFICATIONS.json')
save('INTEGRITY.json',dict(status='PASS',pins={str(f):v for f,v in pins.items()},native_replay='18 historical plus candidate exact bytes',source_quote_checks=q,report=m.report(s,segs),canonical_mutations=0,chronology='Source original and additive correction preserved; producer duplicate-ID builder failure and prefreeze rename preserved; comparison NONBLIND after both freezes.',producer_build_failure=rd(P/'BUILD_FAILURE_001.json'),source_exposure=rd(D/'exposure_declaration.json')))
save('SOURCE_SCOPE.json',dict(core=[byref[r] for r in job['core_refs']],context=[byref[r] for r in job['minimum_context_refs'] if r not in job['core_refs']]))
lines=[]
for ref in job['core_refs']:
 seg=byref[ref];lines+=['\n##'+ref,seg['text']]
 for label,rs in [('R',a['records']),('P',p['records'])]:
  lines.append(label)
  for r in rs:
   if any(e['segment_id']==seg['id'] for e in r['evidence']) and r['layer'] in ['claims','questions','edges']:lines.append(r['id']+' '+r['layer']+' '+json.dumps(r['content'],ensure_ascii=False)+' U='+json.dumps(r['uncertainty'],ensure_ascii=False))
(O/'compact.txt').write_text('\n'.join(lines),encoding='utf8');print('PASS',len(p['records']),len(a['records']))

