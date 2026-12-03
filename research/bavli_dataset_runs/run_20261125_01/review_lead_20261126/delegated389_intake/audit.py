import json, hashlib, collections
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent; R=O.parent; D=R/'delegated380_source'; pins={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p); pins[str(p)]=sha(p); return json.loads(p.read_text('utf-8-sig'))
def pin(p,h): assert sha(p)==h,str(p); pins[str(p)]=h
import subprocess
for name,h in [('FREEZE.json','cefb8e2095ce7ebaa9a31e998cdcf0ef66fc160d4c8188dd8127823915ccbbaf'),('FREEZE_ADDENDUM_01.json','cbe4fc6caf50604109bba96e211fa83e06f1bef3cf6d61133d34fb858ecfeb83')]:
 pin(D/name,h)
 for x in rd(D/name)['artifacts']:pin(D/x['path'],x['sha256'])
j=rd(R/'jobs/bavli_horayot_next380.json');pin(R/'jobs/bavli_horayot_next380.json','6289c2de19b68ec155c6aa6f1ecbe45acf630d295cc2fe698460e8bcbf2e8f81')
exp=rd(D/'exposure_declaration.json');inv=rd(D/'inventory.json');notes=rd(D/'reading_notes.json')
for f in j['common_documents']+[j['source']]:pin(f['path'],f['sha256'])
b=rd(D/'initial_reading.json');v=rd(D/'reading_addendum_01.json')
src=rd(j['source']['path']);schema=rd(j['common_documents'][1]['path'])
texts={}; refs={}; byref={}
for i,page in enumerate(src['text']):
 for n,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Horayot',src['versionTitle'],str(i),str(n)]).encode()).hexdigest()[:20]
  ref=f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'; texts[sid]=t;refs[sid]=ref;byref[ref]=(sid,t)
for x in j['source_coordinates']:
 i,n=x['source_index']; assert src['text'][i][n]==byref[x['ref']][1];assert hashlib.sha256(src['text'][i][n].encode()).hexdigest()==x['text_sha256']
core={byref[x][0] for x in j['core_refs']}; layers={'structure','utterances','claims','questions','attributions','positions','edges','reconciliation'}
def validate(o):
 Draft202012Validator(schema).validate(o); idx={x['id']:x for x in o['records']};assert len(idx)==len(o['records']); spans=0
 assert o['source_sha256']==j['source']['sha256'] and o['schema_sha256']==j['common_documents'][1]['sha256'] and o['protocol_sha256']==j['common_documents'][0]['sha256']
 for rec in idx.values():
  for e in rec['evidence']:
   assert 0<=e['start_char']<e['end_char']<=len(texts[e['segment_id']]);assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote'];spans+=1
  assert all(x in idx for x in rec['links'])
  c=rec['content']
  if rec['layer']=='positions':
   assert idx[c['claim_id']]['layer']=='claims'
   if c['question_id'] is not None:assert idx[c['question_id']]['layer']=='questions'
  if rec['layer']=='edges':
   allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
   assert all(idx[c[k]]['layer'] in allowed for k in ['source_id','target_id'])
 tails={x['id'] for x in idx.values() if x['layer']=='structure' and x['content']['boundary']!='closed'};assert len(o['open_tails'])==len(set(o['open_tails'])) and set(o['open_tails'])==tails
 cells={(x['segment_id'],x['layer']) for x in o['coverage']};assert len(cells)==len(o['coverage'])==160 and cells=={(s,l) for s in core for l in layers}
 for c in o['coverage']:
  assert c['extraction_state']=='completed'
  for rid in c['record_ids']:
   assert rid in idx and (c['layer']=='reconciliation' or idx[rid]['layer']==c['layer']);assert any(e['segment_id']==c['segment_id'] for e in idx[rid]['evidence'])
  assert bool(c['record_ids'])==(c['extraction_result']=='records_found')
 for sid in core:
  intervals=sorted((e['start_char'],e['end_char']) for rec in idx.values() if rec['layer']=='structure' and rec['content']['primary'] for e in rec['evidence'] if e['segment_id']==sid)
  cur=0
  for start,end in intervals:assert start==cur;cur=end
  assert cur==len(texts[sid])
 return {'records':len(idx),'exact_evidence_spans':spans,'coverage_cells':len(cells),'primary_core_partitions':len(core),'open_tails':sorted(tails),'zero_dispositions':[c for c in o['coverage'] if not c['record_ids']]}

vb=validate(b);vv=validate(v);assert vb['records']==363 and vv['records']==364
assert v['records'][:-1]==b['records'];assert v['records'][-1]['id']=='h380.q.passover_still_eaten'
assert all(v[k]==b[k] for k in b if k not in ['records','coverage'])
delta=[dict(initial=x,final=y) for x,y in zip(b['coverage'],v['coverage']) if x!=y];assert len(delta)==2
assert {x['final']['layer'] for x in delta}=={'questions','reconciliation'}
assert all(refs[x['final']['segment_id']]=='Horayot 10b:8' for x in delta)
for prop in [b,v]:
 idx={r['id']:r for r in prop['records']}
 for r in idx.values():
  c=r['content'];req=[]
  # scope is a schema string, not a declared typed FK.

  if r['layer']=='positions':req=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
  if r['layer']=='edges':req=[c['source_id'],c['target_id']]
  assert set(req)<=set(r['links']),r['id']
 for c in prop['coverage']:
  assert c['rationale']
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in idx.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
readrefs={x['ref'] for x in inv['items']};assert len(readrefs)==len(inv['items'])==44 and set(j['minimum_context_refs'])==readrefs
for x in inv['items']:
 sid,t=byref[x['ref']];i,n=x['source_index'];assert sid==x['segment_id'] and src['text'][i][n]==t and len(t)==x['codepoint_length'];assert hashlib.sha256(t.encode()).hexdigest()==x['text_sha256'];assert x['is_core']==(x['ref'] in j['core_refs'])
g=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');rel='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/HORAYOT_CYCLE7_DETACHED_AUTHORIZATION_020.json';ah='3236bcd813d65c598869c9bf6252a7ad2d7e5fdfd0c3c6d7055fc042a6d90694';pin(g/rel,ah)
assert hashlib.sha256(subprocess.check_output(['git','-C',str(g),'show','4ed7932c:'+rel])).hexdigest()==ah
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};sourcepins={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake','delegated324_intake','delegated326_intake','delegated335_intake','delegated356_intake','delegated359_intake','delegated384_intake']:
 z=rd(R/name/'audit.json')
 for row in z.get('readings',[z]):
  for ref in row['new_source_refs']:ledger.add((sourcepins[ref.split(' ')[0]],ref))
allplan={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger)==2846 and len(ledger&allplan)==2401 and len(ledger-allplan)==445
plan=next(t for t in old['tractates'] if t['tractate']=='Horayot');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256'])
ov=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in ov];prob=[r for r in new if r in plan['probability_refs']];end=[r for r in new if r in plan['endpoint_refs']];outside=sorted(set(new)-set(prob)-set(end))
out=dict(kind='delegated389_technical_source_only_intake',status='PASS_TECHNICAL_ONLY',initial_checks=vb,final_checks=vv,source_sha256=j['source']['sha256'],core_refs=j['core_refs'],actual_read_refs=sorted(readrefs),actual_read_count=44,context_count=24,additive_delta=dict(prior363_records_unchanged=True,new_record=v['records'][-1],changed_coverage=delta),original_notes_and_uncertainties=notes,authority=dict(path=str(g/rel),sha256=ah,exact_git_blob_commit='4ed7932c',inspection='Hash-only; contents not opened'),provenance='Root-observed fresh fork_none380 capacity then prospective activation/dispatch382385 attributed root; reader self-declaration is not full platform telemetry. No event timestamps invented.',baseline_source_union=2846,baseline_source_plan=2401,baseline_source_outside_plan=445,prior_source_overlap_refs=ov,new_source_refs=new,new_probability_refs=prob,new_endpoint_refs=end,new_outside_plan_refs=outside,recommended_unique_source_credit=len(new),recommended_source_union=2846+len(new),recommended_source_plan=2401+len(set(prob)|set(end)),recommended_source_outside_plan=445+len(outside),credit_awarded_here=0,comparison_credit=0,context_credit=0,admission=False,eligibility_change=False,limits=['Own schema, exact evidence offsets, typed graph/FKs/dependency closure, reverse coverage, all160cells, partitions and tails checked for both readings; no semantic rerun.','Initial omission of embedded rhetorical question remains preserved; correction is additive, not retroactive perfection.','No current producer/comparator contents or production runner accessed. Owner and epoch are proposal-local placeholders; no production ownership or chain validation claimed.','Technical intaker has prior review exposure; original reader independence remains its separate declaration plus attributed root dispatch.','Recommendation only; root acceptance required.'])
for p,h in pins.items():assert sha(p)==h
for name,obj in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
manifest=dict(kind='immutable_delegated389_source_only_intake',files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']})
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps(dict(manifest=sha(O/'MANIFEST.json'),audit=sha(O/'audit.json'),new=len(new),prob=len(prob),endpoint=len(end),outside=len(outside),spans=vv['exact_evidence_spans'],tails=len(vv['open_tails']),zeros=len(vv['zero_dispositions']))))

