import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;P=Path('F:/Sefaria_QA/horayot_cycle3_20261202');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
pins={T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0',T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json':'6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174',R/'delegated279_source/immutable_manifest.json':'7fed9b85172fd7cb5fb219d2682be3dc716ebfc2661eb72686f206f0f8273bda',R/'delegated284_intake/ADDENDUM_MANIFEST.json':'b2298c0f2762f2b96e69e4609d18d64dfee667c0f5d4b3d23e0be8ec6202186b',P/'proposal.json':'9b8687e7aed63643d972b5487d9e089260976825fc7a3b9645ee96938c26fcf7',P/'candidate_snapshot.json':'be7a41b7a58c36ff4e4cc62f2340c450845d09e5d36d145f27f467d4975b151a',P/'source_pass_observations.json':'1b957f82e46c7931a56b5a2ba588faa33dc7430472240a07976c3b8bbfa482f1'}
for p,v in pins.items():assert h(p)==v,(p,h(p))
for f in rd(R/'delegated279_source/immutable_manifest.json')['files']:assert h(R/'delegated279_source'/f['path'])==f['sha256']
for f,v in rd(P/'PREPARATION_RECEIPT.json')['files'].items():assert h(P/f)==v
job=rd(R/'jobs/bavli_horayot_next279.json');assert h(R/'jobs/bavli_horayot_next279.json')==rd(R/'delegated279_source/immutable_manifest.json')['job_sha256'];assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
spec=importlib.util.spec_from_file_location('runner263',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()};bh='180aa9ec8483bc2e3a828d9b6c71bbcf55ae9dcf0a2d4a5337481434d69e33df';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh;assert h(J/'snapshots'/f'{bh}.json')==bh;base=rd(J/'snapshots'/f'{bh}.json');assert len(base['proposals'])==14
s=m.empty()
for ph in base['proposals']:
 p=J/'proposals'/f'{ph}.json';assert h(p)==ph;old=s['proposals'];s=m.validate_apply(s,rd(p),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
p=rd(P/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3)
old=s['proposals'];s=m.validate_apply(s,p,segs,j);s['proposals']=old+[h(P/'proposal.json')];assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes()
a=rd(R/'delegated279_source/initial_reading.json');q=0
for r in a['records']:
 for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];q+=1
assert len(p['coverage'])==160 and len([c for c in a['coverage'] if c['segment_id'] in {byref[r]['id'] for r in job['core_refs']}])==160
assert {c['segment_id'] for c in p['coverage']}=={byref[r]['id'] for r in job['core_refs']}
for x in job['source_coordinates']:assert byref[x['ref']]['text_sha256']==x['text_sha256']
save('INTEGRITY.json',dict(status='PASS',pins={str(k):v for k,v in pins.items()},reader_sha256=h(R/'delegated279_source/initial_reading.json'),reader_quotes=q,base_chain=base['proposals'],candidate_proposals=15,core_refs=job['core_refs'],canonical_mutations=0,report=m.report(s,segs),provenance='NONBLIND comparator; producer declares freeze before279 access. Declarations and byte pins are verified, not independent proof of historical non-exposure.'))
save('SOURCE_SCOPE.json',dict(core=[byref[r] for r in job['core_refs']],context=[byref[r] for r in job['minimum_context_refs'] if r not in job['core_refs']]))
for i in range(4):
 lines=[]
 for ref in job['core_refs'][i*5:(i+1)*5]:
  seg=byref[ref];lines+=['\n### '+ref,seg['text']]
  for label,rs,key in [('READER',a['records'],seg['id']),('PRODUCER',p['records'],seg['id'])]:
   lines.append(label)
   for r in rs:
    if any(e['segment_id']==key for e in r['evidence']):lines.append(json.dumps(dict(id=r['id'],layer=r['layer'],content=r['content'],uncertainty=r['uncertainty']),ensure_ascii=False))
  lines.append('ZERO '+json.dumps(dict(reader=[c for c in a['coverage'] if c['segment_id']==seg['id'] and not c['record_ids']],producer=[c for c in p['coverage'] if c['segment_id']==seg['id'] and not c['record_ids']]),ensure_ascii=False))
 (O/f'inspection{i}.txt').write_text('\n'.join(lines),encoding='utf8')
print('PINS AND15-PROPOSAL REPLAY PASS',len(a['records']))



