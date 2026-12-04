import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated349_source';P=Path('F:/Sefaria_QA/horayot_cycle6_20261202');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text('utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins={D/'IMMUTABLE_MANIFEST_INITIAL.json':'1f6fde90f8f4eb90d16d21c3b92882b0404a9b17100e60e4daeabd21a12d0f9f',D/'IMMUTABLE_MANIFEST_V2.json':'39093bb305aa1619600d2601b3b34691f99aa5d5f72ab99a96830ac09ad2b85c',R/'delegated359_intake/MANIFEST.json':'e9ee3e0e0a62be120a7af2a8309b152ef37740dd32f5370ac0d4078faf565fb4',P/'hash_manifest.json':'d0022025fd0dce0356e24107709d1d098a584ce3a1e24eeb625ff90b1898e5a6',P/'proposal.json':'85dc3cb4a441ff6a08a0086e2f3410b8e23f9d0087dd5154b3cf44138c8570bf',P/'candidate_snapshot.json':'48ea541a2af9ed76661a3d85b10b602cc2fe3f6d48c7fb63b22ed887bc783219'}
for f,v in pins.items():assert h(f)==v
for name in ['IMMUTABLE_MANIFEST_INITIAL.json','IMMUTABLE_MANIFEST_V2.json']:
 for f in rd(D/name)['files']:assert h(D/f['file'])==f['sha256']
for n,v in rd(R/'delegated359_intake/MANIFEST.json').items():assert h(R/'delegated359_intake'/n)==v
for n,v in rd(P/'hash_manifest.json')['files'].items():assert h(P/n)==v['sha256']
job=rd(R/'jobs/bavli_horayot_next349.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner362',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()}
bh='56ff06916a963ebe9675d4e96df2e888b939a632bf4f87881115933deaded4f6';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh;base=rd(J/'snapshots'/f'{bh}.json');assert h(J/'snapshots'/f'{bh}.json')==bh;s=m.empty();assert len(base['proposals'])==17
for ph in base['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base);p=rd(P/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch']);old=s['proposals'];s=m.validate_apply(s,p,segs,j);s['proposals']=old+[h(P/'proposal.json')];assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes()
a0=rd(D/'INITIAL_READING.json');a=rd(D/'ACTIVE_READING_V2.json');assert len(a0['records'])==262 and len(a['records'])==270;pm={r['id']:r for r in p['records']};am={r['id']:r for r in a['records']};q=0
for ver in [a0,a]:
 for r in ver['records']:
  for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];q+=1
inherited=rd(P/'INHERITED_QUALIFICATION_INSTRUCTIONS.json');assert h(P/'INHERITED_QUALIFICATION_INSTRUCTIONS.json')=='042453f2d940a3d39e18e40abde43ff52e57b4e4ae9339bca67df63e5b4ddaaf'
save('INTEGRITY.json',dict(status='PASS',pins={str(f):v for f,v in pins.items()},native_replay='17 historical plus candidate exact bytes',source_quote_checks=q,report=m.report(s,segs),canonical_mutations=0,chronology='Premature43source reads before authorization, pause0annotations and prospective resume remain preserved; no retroactive authorization.',source_exposure=rd(D/'EXPOSURE_INITIAL.json'),pause=rd(D/'PAUSE_CHECKPOINT_INITIAL.json'),resume=rd(D/'RESUME_CHECKPOINT.json')))
save('SOURCE_SCOPE.json',dict(core=[byref[r] for r in job['core_refs']],context=[byref[r] for r in job['minimum_context_refs'] if r not in job['core_refs']]))
lines=[]
for ref in job['core_refs']:
 seg=byref[ref];lines+=['\n##'+ref,seg['text']]
 for label,rs in [('R',a['records']),('P',p['records'])]:
  lines.append(label)
  for r in rs:
   if any(e['segment_id']==seg['id'] for e in r['evidence']) and r['layer'] in ['claims','questions','edges']:lines.append(r['id']+' '+r['layer']+' '+json.dumps(r['content'],ensure_ascii=False)+' U='+json.dumps(r['uncertainty'],ensure_ascii=False))
(O/'compact.txt').write_text('\n'.join(lines),encoding='utf8');print('PASS',len(p['records']),len(a['records']))
