import json, hashlib, importlib.util
from pathlib import Path
R=Path(__file__).resolve().parent.parent
O=Path(__file__).resolve().parent
P=Path('F:/Sefaria_QA/tamid177_promoted_repair_20261130')
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pins={T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0', T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json':'6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174', P/'MANIFEST_FINAL.json':'a3ecc89c2aa1f510a1947235bfe05d972ab31ca1e3da572073fb2e994c26d7eb',P/'ACCEPTED_SNAPSHOT.json':'13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3',R/'readings/tamid_batch001.json':'6c18c9845856d5c04b2e57c0770d79e4a054137abd13eadcaec8264ad3bdc3db'}
for p,v in pins.items(): assert h(p)==v,(p,h(p))
a=read(R/'readings/tamid_batch001.json')
for k in ['source','original_source_schema','frozen_plan']:
 assert h(Path(a[k]['path']))==a[k]['sha256']
for x in a['common_documents']: assert h(Path(x['path']))==x['sha256']
v=next(x for x in read(R/'ALL37_READING_VALIDATION_007.json')['readings'] if x['tractate']=='Tamid')
assert v['sha256']==h(R/'readings/tamid_batch001.json') and v['core_segments']==30
assert (R/'readings/tamid_batch001.sha256').read_text().split()[0]==v['sha256']
spec=importlib.util.spec_from_file_location('pinned_runner',T); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
# load and validate_apply are read-only; do not invoke replay's lock writer.
j,segments=m.load(Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid'))
byref={x['ref']:x for x in segments.values()}
count=0
def walk(x):
 global count
 if isinstance(x,dict):
  if {'ref','start_char','end_char','quote'}<=x.keys():
   assert byref[x['ref']]['text'][x['start_char']:x['end_char']]==x['quote']; count+=1
  for y in x.values(): walk(y)
 elif isinstance(x,list):
  for y in x: walk(y)
walk(a)
assert count==105
spans=[s for b in a['selected_blocks'] for s in b['spans']]
assert [s['ref'] for s in spans]==a['core_refs'] and len(set(a['core_refs']))==30
for s in spans:
 t=byref[s['ref']]['text']; lo,hi=s['offsets_codepoints']; assert hashlib.sha256(t[lo:hi].encode()).hexdigest()==s['span_sha256_utf8']
for f in read(P/'MANIFEST_FINAL.json')['files']: assert h(P/f['path'])==f['sha256']
s=m.empty(); accepted=read(P/'ACCEPTED_SNAPSHOT.json'); chain=[]
assert len(accepted['proposals'])==18
for ph in accepted['proposals']:
 pp=P/'accepted_proposals'/f'{ph}.json'; assert h(pp)==ph
 previous=s['proposals']; s=m.validate_apply(s,read(pp),segments,j); s['proposals']=previous+[ph]; chain.append(ph)
assert m.encoded(s)==m.encoded(accepted)
save('INTEGRITY.json',dict(status='PASS',pins={str(p):v for p,v in pins.items()},reading_validation007=v,core_refs=a['core_refs'],context_refs=a['context_expansion_refs'],reading_quote_occurrences=count,proposal_chain=chain,read_only_replay=True,replay_snapshot_sha256=m.sha(m.encoded(s)),producer_mutated=False,blind_comparator=False,new_source_credit=0))
lines=[]
for ref in a['core_refs']:
 seg=byref[ref]; rows=[r for r in s['records'] if r['release_state']=='valid' and any(e['segment_id']==seg['id'] for e in r['evidence'])]
 lines += ['\n### '+ref,seg['text'],'READER '+json.dumps([{k:c[k] for k in ['id','proposition','holder_or_voice','local_status']} for c in a['atomic_claims'] if any(e['ref']==ref for e in c['evidence'])],ensure_ascii=False)]
 for r in rows: lines.append(json.dumps({'id':r['id'],'layer':r['layer'],'content':r['content'],'uncertainty':r['uncertainty']},ensure_ascii=False))
 lines.append('COVERAGE '+json.dumps([c for c in s['coverage'] if c['segment_id']==seg['id']],ensure_ascii=False))
(O/'inspection.txt').write_text('\n'.join(lines),encoding='utf-8')
save('scope.json',dict(core_refs=a['core_refs'],source_segments=[byref[x] for x in a['core_refs']],context_segments=[byref[x] for x in a['context_expansion_refs']]))
print(json.dumps(dict(integrity='PASS',core_refs=a['core_refs'],quotes=count,chain=len(chain)),ensure_ascii=False))
