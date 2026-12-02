import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;P=Path('F:/Sefaria_QA/horayot_next20_20261202');V=P/'v2';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def save(n,x):(O/n).write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
# Reuse only declarations and frozen pin values, never execute original writer.
code=(R/'delegated237_comparison/prepare.py').read_text(encoding='utf8'); env={'__file__':str(R/'delegated237_comparison/prepare.py')};exec(code[:code.index('for p,v in pins.items():')],env);pins=env['pins']
pins.update({V/'proposal.json':'3ce4076e33ce3fc1a50c4463394c3946567daa96b9027546dd06d34da35eeed6',V/'candidate_snapshot.json':'d2d415a9f0dd337904066409e5a27e19ae3eaefb224b2b87a5e867a3defa69e6',R/'delegated237_comparison/MANIFEST.json':'e8ca16a47ce00a77334f502b9d201fafc8ee824d63ca50af242bea323a82fed4'})
for p,v in pins.items():assert h(p)==v,(p,h(p))
for d in ['delegated229_source','delegated229_source_correction']:
 for f,v in rd(R/d/'immutable_manifest.json')['files'].items():assert h(R/d/f)==v
for f in rd(R/'delegated237_comparison/MANIFEST.json')['files']:assert h(R/'delegated237_comparison'/f['path'])==f['sha256']
for folder in [P,V]:
 for f,v in rd(folder/'PREPARATION_RECEIPT.json')['files'].items():assert h(folder/f)==v
job=rd(R/'jobs/bavli_horayot_next229.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
T=env['T'];spec=importlib.util.spec_from_file_location('runner248',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J)
bh='6198b17a128ec016a817f4db0584f5b4f25217e107d9a11d36a98a966e276fe7';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh
base=rd(J/'snapshots'/f'{bh}.json');assert h(J/'snapshots'/f'{bh}.json')==bh and len(base['proposals'])==12
s=m.empty()
for ph in base['proposals']:
 p=J/'proposals'/f'{ph}.json';assert h(p)==ph;old=s['proposals'];s=m.validate_apply(s,rd(p),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
a=rd(P/'proposal.json');b=rd(V/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=b['owner'],epoch=b['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
old=s['proposals'];s=m.validate_apply(s,b,segs,j);s['proposals']=old+[h(V/'proposal.json')];assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes()
mp=rd(V/'dependency_closure.json')['dependency_id_mapping'];am={r['id']:r for r in a['records']};bm={r['id']:r for r in b['records']};assert len(am)==len(bm)==331 and set(bm)=={mp.get(k,k) for k in am}
assert all(am[k]==bm[k] for k in am if k not in mp)
def remap(x):
 if isinstance(x,str):return mp.get(x,x)
 if isinstance(x,list):return [remap(y) for y in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
assert len(b['coverage'])==160
coverage_changes=[]
for x,y in zip(remap(a['coverage']),b['coverage']):
 assert {k:v for k,v in x.items() if k!='rationale'}=={k:v for k,v in y.items() if k!='rationale'}
 if x['rationale']!=y['rationale']:
  assert y['segment_id'] in ['seg_773b2a4a1656f3550d34','seg_56d6bfb36427a1aa6633'] and y['rationale'].startswith(x['rationale']+' תיקון v2: ')
  coverage_changes.append(dict(before=x,after=y))
assert len(coverage_changes)==16
assert [k for k in a if a[k]!=b[k]]==['coverage','records']
changes=[]
for old,new in mp.items():
 x=remap(am[old]);y=bm[new];changes.append(dict(old_id=old,new_id=new,old_sha256=m.sha(m.encoded(am[old])),new_sha256=m.sha(m.encoded(y)),changed_fields_after_id_remap=[k for k in x if x[k]!=y[k]],before=am[old],after=y))
assert sum(bool(x['changed_fields_after_id_remap']) for x in changes)==5
assert remap(am['hor20261202_6b_13_conclusion_rejects'])==bm[mp['hor20261202_6b_13_conclusion_rejects']]
byref={x['ref']:x for x in segs.values()};refs=['Horayot 6b:12','Horayot 6b:13','Horayot 6b:14']+['Horayot 7a:'+str(i) for i in range(1,11)]
source=[byref[x] for x in refs]
for r in b['records']:
 for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
assert rd(J/'CURRENT.json')['snapshot_sha256']==bh
save('EVIDENCE.json',dict(changes=changes,source_context=source,coverage_changes=coverage_changes,coverage_changes_only_id_remap_and_16_scoped_rationale_addenda=True,unchanged_records=325,unchanged_top_fields=[k for k in a if a[k]==b[k]],dependency_closure=mp))
save('VALIDATION.json',dict(status='PASS',pins={str(k):v for k,v in pins.items()},source_sha256=job['source']['sha256'],base_chain=base['proposals'],candidate_proposals=13,readonly_replay=True,canonical_mutations=0,owner=b['owner'],epoch=b['epoch'],records=331,coverage_cells=160,source_quotes_all_verified=True,completed_segments=len(set.intersection(*[{c['segment_id'] for c in s['coverage'] if c['layer']==l} for l in {c['layer'] for c in s['coverage']}]))))
print('Integrity, exact diff, source quotes and replay PASS')


