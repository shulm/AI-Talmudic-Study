import json,hashlib,pathlib,sys,importlib.util
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def freeze(name,x):
 b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();p=O/name
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb') as f:f.write(b)
 return sha(b)
initial=read(O/'INITIAL_READING.json');ex=read(O/'EXPOSURE.json');manifest=read(O/'FROZEN_MANIFEST.json')
for n,h in manifest['artifacts'].items():assert sha((O/n).read_bytes())==h
p=json.loads(json.dumps(initial));removed='bb_ind_alternative_report'
p['records']=[r for r in p['records'] if r['id']!=removed]
for c in p['coverage']:
 if removed in c['record_ids']:c['record_ids'].remove(removed)
assert all(removed not in r['links'] for r in p['records'])
inputs=ex['source_and_tool_inputs'];source=inputs[3];runner=inputs[5];schema=inputs[1]
for x in inputs:assert sha(pathlib.Path(x['path']).read_bytes())==x['sha256']
d=read(source['path']);segments={}
refs=set(ex['fully_reviewed_core']+['Bava Batra 14a:3','Bava Batra 14a:4'])
for i,page in enumerate(d['text']):
 for k,t in enumerate(page):
  ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
  if ref in refs:
   sid='seg_'+sha(f'Bava Batra|Wikisource Talmud Bavli|{i}|{k}'.encode())[:20];segments[sid]=dict(id=sid,ref=ref,text=t)
spec=importlib.util.spec_from_file_location('native',runner['path']);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.HERE=pathlib.Path(schema['path']).parent
if '--verify-only' in sys.argv:
 for n,h in read(O/'SELF_AUDIT_MANIFEST.json')['artifacts'].items():assert sha((O/n).read_bytes())==h
 p=read(O/'EFFECTIVE_READING_V2.json')
state=m.validate_apply(m.empty(),p,segments,{k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
ids={r['id']:r for r in p['records']}
assert len(p['coverage'])==160
assert len({(c['segment_id'],c['layer']) for c in p['coverage']})==160
for r in p['records']:
 if r['layer']=='attributions':assert r['content']['scope'] in ids
 if r['layer']=='positions':assert r['content']['claim_id'] in r['links']
result=dict(native_validate_apply='PASS',json_schema='PASS',typed_FK_scope_link_coverage_quote_partition_open_tails='PASS',records=len(p['records']),core_cells=160,core_segments=20,context_graph_segments=2,native_state_sha256=sha(m.encoded(state)),validator_sha256=runner['sha256'],producer_exposure=False,submitted=False)
if '--verify-only' in sys.argv:print(json.dumps(result));sys.exit()
art={}
art['EFFECTIVE_READING_V2.json']=freeze('EFFECTIVE_READING_V2.json',p)
art['ERRATA_001.json']=freeze('ERRATA_001.json',dict(initial_sha256=sha((O/'INITIAL_READING.json').read_bytes()),removed_record=removed,category='unsupported_relation_label',source_ref='Bava Batra 13b:10',reason='The anonymous alternative narrative does not explicitly correct or supersede Rabbi Yehuda’s narrative. Initial editorial correction edge was too strong; retain both separate narrative claims without a correction relation.',method='Additive effective view from empty isolated state; initial bytes untouched; no production revision/submission',source_claim_inventory_unchanged=True,omission_inventory_delta='Remove this edge ID wherever listed; underlying narrative claims remain.'))
art['EFFECTIVE_VALIDATION_V2.json']=freeze('EFFECTIVE_VALIDATION_V2.json',result)
art['QA_REPORT.json']=freeze('QA_REPORT.json',dict(status='SOURCE_ONLY_READING_COMPLETE_WITH_ADDITIVE_SELF_AUDIT_CORRECTION',cohort='prospective_exact_next20_not_probability_sample',source_total_segments=3804,core_segments=20,core_cells=160,completed_by_layer={l:20 for l in m.LAYERS},records_by_layer={l:sum(r['layer']==l for r in p['records']) for l in m.LAYERS[:-1]},source_claim_inventory_count=67,context_claim_inventory_count=6,source_claim_inventory_denominator_note='67 includes 6 claims in 14a:3–4; core claim denominator is 61.',zero_cells=[dict(segment_id=c['segment_id'],layer=c['layer'],rationale=c['rationale']) for c in p['coverage'] if not c['record_ids']],review_scope='All core text; source context 11a:8–9 and 14a:3–4. Incidental displays are excluded.',producer_comparison='Not performed; not authorized in this task',confirmed_producer_errors=None,self_audit_corrections=1,uncertainties=['Exact application of the terse bottom/top layout rule is not expanded beyond source.','Parenthetical 13b:8 wording retained without resolving editorial history.','Rabbi Elazar ben Azariah name expansion is conventional; original abbreviation retained.','No later practical halakhic conclusion inferred beyond local Ameimar ruling.','Native integrity PASS does not certify scholarly accuracy.'],qualification=dict(ml_eligible=False,human_review=False,production_acceptance=None,task_eligible_counts=0),structural_scope_note='22 graph segments include 2 continuation segments; exactly 20 completed core structure cells. Primary partition covers every character in each core. Open structural records exactly match open_tails and are linked by continuation edges.',validation=result))
art['self_audit.py']=sha(pathlib.Path(__file__).read_bytes())
freeze('SELF_AUDIT_MANIFEST.json',dict(initial_manifest_sha256=sha((O/'FROZEN_MANIFEST.json').read_bytes()),artifacts=art,verify_only_command='python "'+str(O/'self_audit.py')+'" --verify-only'))
print(json.dumps(result));print(json.dumps(art,indent=2))
