import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated319_source';P=Path('F:/Sefaria_QA/horayot_cycle5_20261202');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
pins={D/'immutable_manifest.json':'0f6fa837e3af092ce489aafb35d0fb1ff4e254311a8b7e4bb795f19c60adafbf',D/'immutable_manifest_v2.json':'935f23029c29a88d87c7d00d059fa200a96a841721028cd6a8401558e3afea01',D/'source_only_reading_v2.json':'186fa309548b79b01f1713af1948265daa6476683c376311d412691df9752e19',T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0',P/'proposal.json':'16b831c871b849588ce2688209cfbe0ae5b32d385f4411d2f9aecfd986a5d6f3',P/'candidate_snapshot.json':'024a6855e2a471b07cf0409bb51139e74d2831dc096747afa80a7afafacc652e',P/'source_pass_observations.json':'4ee94d5ac2c55a4b126d196afa98870a63a4dc903a2f7f9fb54fb42f21560b8c',P/'INHERITED_REVIEW305_QUALIFICATIONS.json':'60ce3682a0c3df609929ca1a525327f7bca85b37450fcb6c2a9110523e6e8527',P/'INHERITED_REVIEW287_QUALIFICATIONS.json':'80269e874b39f7becbfbbb664f3d64f93c0b1771d405333d5d2b6d61ea1c6922',R/'delegated326_intake/MANIFEST.json':'86433aa44e5c52427a58e0ebee672d956647dac62c01dc4bcdd9d2536c5d3bcc'}
for f,v in pins.items():assert h(f)==v,(f,h(f),v)
for name in ['immutable_manifest.json','immutable_manifest_v2.json']:
 for f in rd(D/name)['files']:assert h(Path(f['path']))==f['sha256']
for f,v in rd(P/'PREPARATION_RECEIPT.json')['files'].items():assert h(P/f)==v
job=rd(R/'jobs/bavli_horayot_next319.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
spec=importlib.util.spec_from_file_location('runner331',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()}
bh=rd(P/'PREPARATION_RECEIPT.json')['base'];assert rd(J/'CURRENT.json')['snapshot_sha256']==bh;assert h(J/'snapshots'/f'{bh}.json')==bh;base=rd(J/'snapshots'/f'{bh}.json');assert len(base['proposals'])==16;s=m.empty()
for ph in base['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
p=rd(P/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch']);old=s['proposals'];s=m.validate_apply(s,p,segs,j);s['proposals']=old+[h(P/'proposal.json')];assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes();sm={r['id']:r for r in s['records']};assert all(sm[r['id']]==r for r in base['records']);sc={(c['segment_id'],c['layer']):c for c in s['coverage']};assert all(sc[(c['segment_id'],c['layer'])]==c for c in base['coverage'])
a0=rd(D/'initial_reading.json');a=rd(D/'source_only_reading_v2.json');q=0
for version in [a0,a]:
 for r in version['records']:
  for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];q+=1
assert len(a0['records'])==216 and len(a['records'])==220
save('INTEGRITY.json',dict(status='PASS',pins={str(k):v for k,v in pins.items()},source_quotes_checked=q,base_chain=base['proposals'],candidate_proposals=17,inherited_records_identical=len(base['records']),inherited_coverage_identical=True,canonical_mutations=0,report=m.report(s,segs)))
save('SOURCE_SCOPE.json',dict(core=[byref[r] for r in job['core_refs']],context=[byref[r] for r in job['minimum_context_refs'] if r not in job['core_refs']]))
lines=[]
for ref in job['core_refs']:
 seg=byref[ref];lines+=['\n##'+ref,seg['text']]
 for label,rs in [('R',a['records']),('P',p['records'])]:
  lines.append(label)
  for r in rs:
   if any(e['segment_id']==seg['id'] for e in r['evidence']) and r['layer'] not in ['structure','utterances']:lines.append(r['id']+' '+r['layer']+' '+json.dumps(r['content'],ensure_ascii=False)+' U='+json.dumps(r['uncertainty'],ensure_ascii=False))
(O/'compact.txt').write_text('\n'.join(lines),encoding='utf8');print('FREEZES AND REPLAY PASS',len(a['records']),len(p['records']))

