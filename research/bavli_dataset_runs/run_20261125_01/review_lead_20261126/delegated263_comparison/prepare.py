import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;P=Path('F:/Sefaria_QA/horayot_cycle2_20261202');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
pins={T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0',T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json':'6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174',R/'delegated256_source/immutable_manifest.initial.json':'55e7f2d91afe06da705f880904ea73b9758d77e24b7010083e169c392f68829e',R/'delegated261_intake/MANIFEST.json':'64a788a1756634f455a04fc9e0594b121a8876b4b9d367f51d428c6ae8c8fa1f',P/'proposal.json':'25f6002169c82f2dd65f20d506b2164fd7a42befa38cac7954a6e6babf2780a2',P/'candidate_snapshot.json':'8b5ad2f27693835a43a953f9dd4859670a38a83a0a68f01d4d1b477eb011c798',P/'source_pass_observations.json':'2625afd6b28c73c3bd49e1a2c7600cb837fdcd9badd3f7c75bd13f8962826d11'}
for p,v in pins.items():assert h(p)==v,(p,h(p))
for f in rd(R/'delegated256_source/immutable_manifest.initial.json')['files']:assert h(R/'delegated256_source'/f['path'])==f['sha256']
for f,v in rd(P/'PREPARATION_RECEIPT.json')['files'].items():assert h(P/f)==v
job=rd(R/'jobs/bavli_horayot_next256.json');assert h(R/'jobs/bavli_horayot_next256.json')==rd(R/'delegated256_source/immutable_manifest.initial.json')['job_sha256'];assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
spec=importlib.util.spec_from_file_location('runner263',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()};bh='d2d415a9f0dd337904066409e5a27e19ae3eaefb224b2b87a5e867a3defa69e6';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh;assert h(J/'snapshots'/f'{bh}.json')==bh;base=rd(J/'snapshots'/f'{bh}.json');assert len(base['proposals'])==13
s=m.empty()
for ph in base['proposals']:
 p=J/'proposals'/f'{ph}.json';assert h(p)==ph;old=s['proposals'];s=m.validate_apply(s,rd(p),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
p=rd(P/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
old=s['proposals'];s=m.validate_apply(s,p,segs,j);s['proposals']=old+[h(P/'proposal.json')];assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes()
a=rd(R/'delegated256_source/reading.initial.json');q=0
for r in a['records']:
 for e in r['evidence']:assert byref[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];q+=1
assert len(a['coverage'])==len(p['coverage'])==160 and {c['segment_id'] for c in a['coverage']}==set(job['core_refs'])
assert {c['segment_id'] for c in p['coverage']}=={byref[r]['id'] for r in job['core_refs']}
for x in job['source_coordinates']:assert byref[x['ref']]['text_sha256']==x['text_sha256']
save('INTEGRITY.json',dict(status='PASS',pins={str(k):v for k,v in pins.items()},reader_sha256=h(R/'delegated256_source/reading.initial.json'),reader_quotes=q,base_chain=base['proposals'],candidate_proposals=14,core_refs=job['core_refs'],canonical_mutations=0,report=m.report(s,segs),provenance='NONBLIND comparator; producer declares freeze before256 access. Declarations and byte pins are verified, not independent proof of historical non-exposure.'))
save('SOURCE_SCOPE.json',dict(core=[byref[r] for r in job['core_refs']],context=[byref[r] for r in job['minimum_context_refs'] if r not in job['core_refs']]))
for i in range(4):
 lines=[]
 for ref in job['core_refs'][i*5:(i+1)*5]:
  seg=byref[ref];lines+=['\n### '+ref,seg['text']]
  for label,rs,key in [('READER',a['records'],ref),('PRODUCER',p['records'],seg['id'])]:
   lines.append(label)
   for r in rs:
    if any(e['segment_id']==key for e in r['evidence']):lines.append(json.dumps(dict(id=r['id'],layer=r['layer'],content=r['content'],uncertainty=r['uncertainty']),ensure_ascii=False))
  lines.append('ZERO '+json.dumps(dict(reader=[c for c in a['coverage'] if c['segment_id']==ref and not c['record_ids']],producer=[c for c in p['coverage'] if c['segment_id']==seg['id'] and not c['record_ids']]),ensure_ascii=False))
 (O/f'inspection{i}.txt').write_text('\n'.join(lines),encoding='utf8')
print('PINS AND14-PROPOSAL REPLAY PASS;162 reader records')
