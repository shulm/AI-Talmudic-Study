import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent; P=Path('F:/Sefaria_QA/horayot_next20_20261202'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot'); T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
def rd(p): return json.loads(p.read_text(encoding='utf8'))
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins={R/'delegated229_source/reading.json':'d052dcc21254c7b2a941693d92d191d5f6892240912acae18b32b89e29217c40',R/'delegated229_source/immutable_manifest.json':'5b3f3bf5e6efe880f876375542a9ff8a6d5555396bd592fff643e54b8379d989',R/'delegated229_source_correction/reading.v2.json':'7ee3d4ff12848ac7839b19c53c59d0476f75a540611770cdb61af1f2a25dc073',R/'delegated229_source_correction/immutable_manifest.json':'cc04711c1995b8564d7d32fb95fe5b052ae8833da2655b4200c2fd37674d7f52',P/'proposal.json':'ec5fe3f3d8a1d79c9311d09bdae8d474ac5411bab3578c4d92c9b2bbff3143b4',P/'candidate_snapshot.json':'e354ae8be05c17d06d4b4eb11442d28346211d7539d1b3aceaec870785b1f070',T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0',T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json':'6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'}
for p,v in pins.items(): assert h(p)==v,(str(p),h(p))
for d in ['delegated229_source','delegated229_source_correction']:
 for f,v in rd(R/d/'immutable_manifest.json')['files'].items(): assert h(R/d/f)==v
for f,v in rd(P/'PREPARATION_RECEIPT.json')['files'].items(): assert h(P/f)==v
a=rd(R/'delegated229_source/reading.json'); ar=rd(R/'delegated229_source_correction/reading.v2.json'); assert a.keys()==ar.keys() and [k for k in a if a[k]!=ar[k]]==['open_tails']
job=rd(R/'jobs/bavli_horayot_next229.json'); assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']: assert h(Path(f['path']))==f['sha256']
spec=importlib.util.spec_from_file_location('pinned_runner',T); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
j,segs=m.load(J); byref={x['ref']:x for x in segs.values()}; basehash='6198b17a128ec016a817f4db0584f5b4f25217e107d9a11d36a98a966e276fe7'
assert rd(J/'CURRENT.json')['snapshot_sha256']==basehash; base=rd(J/'snapshots'/f'{basehash}.json'); assert h(J/'snapshots'/f'{basehash}.json')==basehash and len(base['proposals'])==12
s=m.empty()
for ph in base['proposals']:
 p=J/'proposals'/f'{ph}.json'; assert h(p)==ph
 old=s['proposals']; s=m.validate_apply(s,rd(p),segs,j); s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
p=rd(P/'proposal.json'); assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
old=s['proposals']; s=m.validate_apply(s,p,segs,j); s['proposals']=old+[h(P/'proposal.json')]
assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes()
q=0
for r in ar['records']:
 for e in r['evidence']:
  t=byref[e['segment_id']]['text']; assert t[e['start_char']:e['end_char']]==e['quote']; q+=1
assert len(ar['coverage'])==160 and {c['segment_id'] for c in ar['coverage']}==set(job['core_refs'])
assert len(p['coverage'])==160 and {c['segment_id'] for c in p['coverage']}=={byref[x]['id'] for x in job['core_refs']}
for x in job['source_coordinates']: assert byref[x['ref']]['text_sha256']==x['text_sha256'] and byref[x['ref']]['source_index']==x['source_index']
save('INTEGRITY.json',dict(status='PASS',pins={str(p):v for p,v in pins.items()},source_sha256=job['source']['sha256'],source_quote_occurrences=q,base_proposals=12,candidate_proposals=13,core_refs=job['core_refs'],candidate_snapshot_sha256=m.sha(m.encoded(s)),readonly_replay=True,canonical_mutations=0,reading_correction_changed_only=['open_tails'],blind_comparator=False,new_credit=0))
save('SOURCE_SCOPE.json',dict(core=[byref[x] for x in job['core_refs']],context=[byref[x] for x in job['minimum_context_refs'] if x not in job['core_refs']]))
lines=[]
for ref in job['core_refs']:
 seg=byref[ref]; lines += ['\n### '+ref,seg['text']]
 for label,rs,key in [('READER',ar['records'],ref),('PRODUCER',[r for r in s['records'] if r['release_state']=='valid'],seg['id'])]:
  lines.append(label)
  for r in rs:
   if any(e['segment_id']==key for e in r['evidence']): lines.append(json.dumps(dict(id=r['id'],layer=r['layer'],content=r['content'],uncertainty=r['uncertainty']),ensure_ascii=False))
(O/'inspection.txt').write_text('\n'.join(lines),encoding='utf8')
print(json.dumps(rd(O/'INTEGRITY.json'),ensure_ascii=False))
