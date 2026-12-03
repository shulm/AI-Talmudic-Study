import json,hashlib,importlib.util,copy,sys
from pathlib import Path
from jsonschema import Draft202012Validator
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_avodah_zarah_next20_20261203');J=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/AZ_NEXT20_CAPACITY_20261203_014/NEUTRAL_JOB.json');pins={}
sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(Path(p).read_bytes())
def rd(p):pins[str(p)]=h(p);return json.loads(Path(p).read_text('utf-8-sig'))
def pin(p,v):assert h(p)==v,str(p);pins[str(p)]=v
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
receipt=rd(D/'COMPLETION_RECEIPT.json')
for n,v in receipt['files'].items():pin(D/n,v)
assert receipt['files']['initial_reading.json']=='b81a9844a41e2d7d14486595421d0d62753f5db18b21bf929a47af73e3ac88be' and receipt['files']['self_audit_reading.json']=='63c843e66eb59cf62b0f11347901e4b0ce5fba206b1e68ac03f743322175a069'
for n in ['FREEZE.json','SELF_AUDIT_FREEZE.json']:
 for f,v in rd(D/n)['files'].items():pin(D/f,v)
pin(J,'42883b8f989444a8ba6162d3d581caf10013f6fc03968e5de937209253822571');j=rd(J)
for x in [*j['common_documents'],j['source'],j['original_source_schema'],j['native_validator']]:pin(x['path'],x['sha256'])
src=rd(j['source']['path']);schema=rd(j['common_documents'][1]['path']);segs={};byref={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+sha('|'.join(['Avodah Zarah',src['versionTitle'],str(i),str(k)]).encode())[:20];ref=f'Avodah Zarah {i//2+1}{"a" if i%2==0 else "b"}:{k+1}';z=dict(id=sid,ref=ref,text=t,source_index=[i,k]);segs[sid]=z;byref[ref]=z
assert len(segs)==2131
for z in j['source_coordinate_manifest']:
 s=byref[z['ref']];assert z['id']==s['id'] and z['source_index']==s['source_index'] and z['text_sha256']==sha(s['text'].encode())
core={byref[r]['id'] for r in j['core_refs']};assert len(core)==20
spec=importlib.util.spec_from_file_location('isolated_native414',j['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
initial=rd(D/'initial_reading.json');final=rd(D/'self_audit_reading.json');layers=set(j['required_layers'])
def validate(p,reported):
 Draft202012Validator(schema).validate(p);idx={r['id']:r for r in p['records']};assert len(idx)==len(p['records']);assert p['source_sha256']==j['source']['sha256'];cells={(c['segment_id'],c['layer']):c for c in p['coverage']};assert len(cells)==len(p['coverage'])==160 and set(cells)=={(sid,l) for sid in core for l in layers};spans=0
 for r in idx.values():
  for e in r['evidence']:
   t=segs[e['segment_id']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote'];spans+=1
  assert set(r['links'])<=set(idx);c=r['content'];fk=[]
  if r['layer']=='attributions':assert c['scope'] in idx and idx[c['scope']]['layer'] in ['utterances','claims','questions','positions'];fk=[c['scope']]
  if r['layer']=='positions':fk=[c['claim_id']]+([c['question_id']] if c['question_id'] else []);assert idx[c['claim_id']]['layer']=='claims'
  if r['layer']=='edges':fk=[c['source_id'],c['target_id']]
  assert set(fk)<=set(r['links'])
 for key,c in cells.items():
  assert c['rationale']
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in idx.values() if r['layer']==c['layer'] and any(e['segment_id']==key[0] for e in r['evidence'])}
 state=native.validate_apply(native.empty(),p,segs,p);statehash=sha(native.encoded(state));assert statehash==reported['state_sha256'];assert set(p['open_tails'])=={r['id'] for r in idx.values() if r['layer']=='structure' and r['content']['boundary']!='closed'}
 return dict(records=len(idx),core_records=sum(any(e['segment_id'] in core for e in r['evidence']) for r in idx.values()),context_only_records=sum(not any(e['segment_id'] in core for e in r['evidence']) for r in idx.values()),exact_evidence_spans=spans,coverage_cells=160,zero_dispositions=[dict(cell=c,disposition='EXPLICIT_SOURCE_READER_RATIONALE_PRESENT_TECHNICAL_ONLY_NOT_SEMANTIC_CERTIFICATION') for c in cells.values() if not c['record_ids']],native_state_sha256=statehash,native='PASS empty isolated reader state; no production job loaded')
v0=validate(initial,rd(D/'native_validation.json'));v1=validate(final,rd(D/'self_audit_validation.json'));mapping=rd(D/'self_audit_mapping.json');ren=mapping['original_to_additive_version'];im={r['id']:r for r in initial['records']};fm={r['id']:r for r in final['records']};assert set(mapping['initial_ids'])==set(im) and set(ren.values())==set(fm);assert set(ren)-set(im)==set(mapping['added_source_records'])
diffs=[]
for old,r in im.items():
 z=copy.deepcopy(r);z['id']=ren[old];z['links']=[ren[x] for x in z['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if z['content'].get(k):z['content'][k]=ren[z['content'][k]]
 if z['layer']=='attributions':z['content']['scope']=ren[z['content']['scope']]
 if z!=fm[ren[old]]:diffs.append(dict(original=r,expected_renamed_original=z,additive=fm[ren[old]]))
inv=rd(D/'source_context_inventory.json');exp=rd(D/'exposure.json');assert inv['core_refs']==j['core_refs'] and inv['core_cells']==160 and inv['context_credit']==0
assert not(set(inv['fully_reviewed_context'])&set(j['core_refs']));assert all(x in byref for x in inv['fully_reviewed_context'])
# Source-only ledger fields; no comparison fields inspected or displayed.
pin(R/'delegated395_intake/MANIFEST.json','e2d0fb198df2652c82648023c30020b38b6c76137687b04828f935edbeee6507');pin(R/'delegated395_intake/audit.json','9dcb8042b95eebe473ba1424be7b45b85da4e50756477c780ea33f0d6235d38a')
raw=rd(R/'delegated267_progress/progress.json');tracts=[{k:t[k] for k in ['tractate','source_pin','source_refs','probability_refs','endpoint_refs','frozen_plan_pin']} for t in raw['tractates']];del raw
ledger={(t['source_pin']['sha256'],ref) for t in tracts for ref in t['source_refs']};sourcepins={t['tractate']:t['source_pin']['sha256'] for t in tracts}
for n in [278,284,291,304,317,318,324,326,335,356,359,384,388,389,395]:
 x=rd(R/f'delegated{n}_intake/audit.json')
 for row in x.get('readings',[x]):
  for ref in row['new_source_refs']:ledger.add((sourcepins[next(t for t in sourcepins if ref.startswith(t+' '))],ref))
planrefs={(t['source_pin']['sha256'],ref) for t in tracts for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger)==2906 and len(ledger&planrefs)==2412 and len(ledger-planrefs)==494
plan=next(t for t in tracts if t['tractate']=='Avodah Zarah');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);assert plan['source_pin']['sha256']==j['source']['sha256'];ov=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in ov];prob=[r for r in new if r in plan['probability_refs']];end=[r for r in new if r in plan['endpoint_refs']];outside=sorted(set(new)-set(prob)-set(end))
save('SOURCE_DELTA.json',dict(original_to_additive_mapping=mapping,added_records=[fm[ren[x]] for x in mapping['added_source_records']],changed_existing_records_after_id_normalization=diffs,original_bytes_unchanged=True,production_revision=False,limits='Full separate isolated reader versions. Combined original claims remain alongside finer records; counts are not unique propositions. Native validation is not semantic agreement.'))
save('audit.json',dict(kind='delegated414_source_only_technical_intake',status='PASS_TECHNICAL_ONLY',initial_checks=v0,additive_checks=v1,source_sha256=j['source']['sha256'],core_refs=j['core_refs'],actual_read_count=20+len(inv['fully_reviewed_context']),context_refs=inv['fully_reviewed_context'],incidental_display=inv['incidental_display'],exposure_declaration=exp,completion_receipt=receipt,provenance='Intaker is not a fresh reader and claims no blindness. Reader self-declaration and supplied completion chronology preserved; no platform telemetry inference. Neutral job says not authorized yet; separate notice SHA is self-reported and its contents were not inspected. No retroactive authorization inferred.',baseline_source_union=2906,baseline_source_plan=2412,baseline_source_outside_plan=494,prior_source_overlap_refs=ov,new_source_refs=new,new_probability_refs=prob,new_endpoint_refs=end,new_outside_plan_refs=outside,recommended_unique_source_credit=len(new),recommended_source_union=2906+len(new),recommended_source_plan=2412+len(set(prob)|set(end)),recommended_source_outside_plan=494+len(outside),credit_awarded_here=0,comparison_credit=0,context_credit=0,canonical_writes=0,admission=False,eligibility_change=False,missing_pins=[],limits=['Source-only mechanical intake: schema, exact quote coordinates, native empty-state constraints, all160cells/zero rationales, graph dependencies, reverse coverage, partitions and tails.','No producer/comparator/repair/authority content inspected; no production job access or accepted-chain claim.','Reader initial errors and additive changes preserved. No new semantic or scholarly certification; root alone decides source credit.']))
for f,v in pins.items():assert h(f)==v
save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(kind='immutable_delegated414_source_intake',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}));print('PASS',h(O/'MANIFEST.json'),h(O/'audit.json'),v0['records'],v1['records'],len(new),len(prob),len(end),len(outside),len(diffs))
