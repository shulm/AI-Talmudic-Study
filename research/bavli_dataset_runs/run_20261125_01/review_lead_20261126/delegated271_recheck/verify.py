import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;P=Path('F:/Sefaria_QA/horayot_cycle2_20261202');V=P/'v2';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins=rd(R/'delegated263_comparison/INTEGRITY.json')['pins'];pins.update({str(R/'delegated263_comparison/MANIFEST.json'):'7d215b8d376fd026d26f6360c829d485fd331b9225c4b32bb1e932814203c07a',str(V/'proposal.json'):'72545e49792ff760d5b196130e498eb8a604f9f0b797e33167252948606b7d39',str(V/'candidate_snapshot.json'):'180aa9ec8483bc2e3a828d9b6c71bbcf55ae9dcf0a2d4a5337481434d69e33df',str(V/'EXACT_DIFF.json'):'f6055a34fe47967ce784d100c1672345ed921bfd6ef9f94ae2b4331284c6c6b0',str(V/'source_pass_observations.json'):'ee9b5d1d84243806cb52e8c91861d01c9ecb686170b9bd18591c12bd522d02ec'})
for p,v in pins.items():assert h(Path(p))==v
for folder,mf in [('delegated263_comparison','MANIFEST.json'),('delegated256_source','immutable_manifest.initial.json'),('delegated261_intake','MANIFEST.json')]:
 for f in rd(R/folder/mf)['files']:assert h(R/folder/f['path'])==f['sha256']
for f,v in rd(V/'PREPARATION_RECEIPT.json')['files'].items():assert h(V/f)==v
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');spec=importlib.util.spec_from_file_location('runner271',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()}
bh='d2d415a9f0dd337904066409e5a27e19ae3eaefb224b2b87a5e867a3defa69e6';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh;assert h(J/'snapshots'/f'{bh}.json')==bh;base=rd(J/'snapshots'/f'{bh}.json');assert len(base['proposals'])==13;s=m.empty()
for ph in base['proposals']:
 p=J/'proposals'/f'{ph}.json';assert h(p)==ph;old=s['proposals'];s=m.validate_apply(s,rd(p),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
a=rd(P/'proposal.json');b=rd(V/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=b['owner'],epoch=b['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
old=s['proposals'];s=m.validate_apply(s,b,segs,j);s['proposals']=old+[h(V/'proposal.json')];assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes()
mp=rd(V/'dependency_closure.json')['dependency_id_mapping'];am={r['id']:r for r in a['records']};bm={r['id']:r for r in b['records']};assert len(am)==len(bm)==337 and len(mp)==9;assert set(bm)=={mp.get(k,k) for k in am};assert all(am[k]==bm[k] for k in am if k not in mp)
def remap(x):
 if isinstance(x,str):return mp.get(x,x)
 if isinstance(x,list):return [remap(y) for y in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
changes=[dict(old_id=k,new_id=v,old_sha256=m.sha(m.encoded(am[k])),new_sha256=m.sha(m.encoded(bm[v])),changed_fields_after_id_remap=[f for f in am[k] if remap(am[k])[f]!=bm[v][f]],before=am[k],after=bm[v]) for k,v in mp.items()]
assert sum(bool(c['changed_fields_after_id_remap']) for c in changes)==2
for c in rd(V/'EXACT_DIFF.json'):assert c['before']==am[c['v1_id']] and c['after']==bm[c['v2_id']]
assert len(rd(V/'EXACT_DIFF.json'))==9
assert [k for k in a if a[k]!=b[k]]==['coverage','records']
cd=[]
for x,y in zip(remap(a['coverage']),b['coverage']):
 assert {k:v for k,v in x.items() if k!='rationale'}=={k:v for k,v in y.items() if k!='rationale'}
 if x['rationale']!=y['rationale']:cd.append(dict(before=x,after=y));assert y['segment_id']==byref['Horayot 7b:2']['id'] and y['rationale'].startswith(x['rationale'])
obs1=remap(rd(P/'source_pass_observations.json'));obs2=rd(V/'source_pass_observations.json');print('OBS KEYS',obs2[0].keys());print('COVERAGE ADDENDA',len(cd));print('OBS CHANGED',[(i,[k for k in x if x[k]!=y[k]]) for i,(x,y) in enumerate(zip(obs1,obs2)) if x!=y])
for r in b['records']:
 for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
save('EVIDENCE.json',dict(changes=changes,coverage_changes=cd,source_context=[byref[r] for r in ['Horayot 7a:15','Horayot 7b:1','Horayot 7b:2','Horayot 7b:3','Horayot 7b:4','Horayot 7b:5']],observations_before=obs1,observations_after=obs2))
save('VALIDATION.json',dict(status='PASS',pins=pins,base_chain=base['proposals'],candidate_proposals=14,readonly_replay=True,unchanged_records=328,semantic_changes=2,dependency_remaps=7,coverage_cells=160,coverage_rationale_addenda=len(cd),report=m.report(s,segs),canonical_mutations=0))
