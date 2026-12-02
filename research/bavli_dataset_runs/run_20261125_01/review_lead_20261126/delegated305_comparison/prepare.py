import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated300_source';P=Path('F:/Sefaria_QA/horayot_cycle4_20261202');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
pins={D/'horayot300_initial_manifest.json':'c8b3fdc5f09c1fbb0160b8eb5e56faab1ec8e7a9def0a15832e911e0c3d9cea0',D/'horayot300_initial_reading.json':'84fc710ce7884f1d0f96faa79c6377eb081402f81479ed7b7421a3ceaa185a6c',D/'horayot300_q1_manifest.json':'b516edaa0a4d00053ce6108d19ff5bc40f6a927b2af1dacd6a589d50b17dfd7d',T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0',T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json':'6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'}
for f,v in pins.items():assert h(f)==v
for manifest in ['horayot300_initial_manifest.json','horayot300_q1_manifest.json']:
 for f in rd(D/manifest)['files']:assert h(Path(f['path']))==f['sha256']
a0=rd(D/'horayot300_initial_reading.json');a=rd(D/'horayot300_reading_q1.json');mapping={c['old_id']:c['new_id'] for c in rd(D/'horayot300_additive_q1.json')['changes']};assert len(mapping)==17
am0={r['id']:r for r in a0['records']};am={r['id']:r for r in a['records']};assert set(am)=={mapping.get(k,k) for k in am0}
for k,r in am0.items():
 x=am[mapping.get(k,k)]
 if k not in mapping:assert x==r
 else:
  assert r['layer']=='positions';assert {f:v for f,v in x.items() if f not in ['id','content','links','supersedes']}=={f:v for f,v in r.items() if f not in ['id','content','links','supersedes']};assert {f:v for f,v in x['content'].items() if f!='question_id'}=={f:v for f,v in r['content'].items() if f!='question_id'};assert r['content']['question_id'] is None and am[x['content']['question_id']]['layer']=='questions'
ppins={P/'proposal.json':'14c2cee6712cfcff6ab82947a9bdcf3b6d3a1d4e82d1c6484d853a9eef487cbb',P/'candidate_snapshot.json':'17f4da252a28ff3d9f9499d320f5032fa1c16ddc1a91cea6f81f0f38e68e30b1',P/'INHERITED_REVIEW287_QUALIFICATIONS.json':'80269e874b39f7becbfbbb664f3d64f93c0b1771d405333d5d2b6d61ea1c6922'};pins.update(ppins)
for f,v in ppins.items():assert h(f)==v
for f,v in rd(P/'PREPARATION_RECEIPT.json')['files'].items():assert h(P/f)==v
job=rd(R/'jobs/bavli_horayot_next300.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for f in job['common_documents']:assert h(Path(f['path']))==f['sha256']
spec=importlib.util.spec_from_file_location('runner305',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);byref={x['ref']:x for x in segs.values()};bh='be7a41b7a58c36ff4e4cc62f2340c450845d09e5d36d145f27f467d4975b151a';assert rd(J/'CURRENT.json')['snapshot_sha256']==bh and h(J/'snapshots'/f'{bh}.json')==bh;base=rd(J/'snapshots'/f'{bh}.json');assert len(base['proposals'])==15;s=m.empty()
for ph in base['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
p=rd(P/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p['owner'],epoch=p['epoch'])==dict(owner='/root/horayot_prepare_20261130',epoch=3);old=s['proposals'];s=m.validate_apply(s,p,segs,j);s['proposals']=old+[h(P/'proposal.json')];assert m.encoded(s)==(P/'candidate_snapshot.json').read_bytes();sm={r['id']:r for r in s['records']};assert all(sm[r['id']]==r for r in base['records']);sc={(c['segment_id'],c['layer']):c for c in s['coverage']};assert all(sc[(c['segment_id'],c['layer'])]==c for c in base['coverage'])
q=0
for r in a['records']:
 for e in r['evidence']:assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];q+=1
coreids={byref[r]['id'] for r in job['core_refs']};assert len(p['coverage'])==160 and {c['segment_id'] for c in p['coverage']}==coreids;assert len([c for c in a['coverage'] if c['segment_id'] in coreids])==160
save('INTEGRITY.json',dict(status='PASS',pins={str(k):v for k,v in pins.items()},reader_initial_sha256=h(D/'horayot300_initial_reading.json'),reader_q1_sha256=h(D/'horayot300_reading_q1.json'),q1_position_links=17,reader_quotes=q,base_chain=base['proposals'],candidate_proposals=16,core_refs=job['core_refs'],inherited_records_identical=len(base['records']),inherited_coverage_identical=True,canonical_mutations=0,report=m.report(s,segs),technical_intake304='Not assumed; independent technical checks performed here.',provenance='NONBLIND comparator; exposure and source-only declarations are not telemetry.'))
save('SOURCE_SCOPE.json',dict(core=[byref[r] for r in job['core_refs']],context=[byref[r] for r in job['minimum_context_refs'] if r not in job['core_refs']]))
lines=[]
for ref in job['core_refs']:
 seg=byref[ref];lines+=['\n##'+ref,seg['text']]
 for label,rs in [('R',a['records']),('P',p['records'])]:
  lines.append(label)
  for r in rs:
   if any(e['segment_id']==seg['id'] for e in r['evidence']) and (r['layer'] in ['claims','questions','edges'] or (r['layer']=='attributions' and r['content'].get('surface') not in ['סתמא',''])):lines.append(r['id']+' '+r['layer']+' '+json.dumps(r['content'],ensure_ascii=False)+' U='+json.dumps(r['uncertainty'],ensure_ascii=False))
(O/'compact.txt').write_text('\n'.join(lines),encoding='utf8');print('PINS/Q1/16-PROPOSAL REPLAY PASS',len(a['records']),len(a['coverage']))


