import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20_20261203');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(D/'MANIFEST.json','889954dfeeb96c4590b459a58859c077f7b437a4e0f4c1b540ab30fa7896c73c')
m=rd(D/'MANIFEST.json');assert len(m['files'])==11
for n,h in m['files'].items():pin(D/n,h)
for p,h in rd(D/'INPUT_PINS.json').items():pin(p,h)
pin(R/'delegated437_source_intake/MANIFEST.json','3329515814e16451f4dd94dd3f2b8216d2beb10072e853f0b48b0298f98ed946')
for n,h in rd(R/'delegated437_source_intake/MANIFEST.json')['files'].items():pin(R/'delegated437_source_intake'/n,h)
pp=next(Path(p) for p in pins if p.endswith('proposal_071b.json'));P=pp.parent;S=next(Path(p).parent for p in pins if p.endswith('FINAL_RECEIPT.json'));j=rd(next(p for p in pins if p.endswith('NEUTRAL_JOB.json')))
for n in ['FREEZE.initial.json','FINAL_RECEIPT.json']:
 for f,h in rd(S/n)['files'].items():pin(S/f,h)
for f,h in rd(P/'FREEZE_071.json')['files'].items():pin(P/f,h)
p=rd(pp);s=rd(S/'STATE.final.json');pi={x['id']:x for x in p['records']};ri={x['id']:x for x in s['records']};scope=rd(S/'SOURCE_SCOPE.initial.json');ss={x['id']:x for x in scope['core']};src=rd(j['source']['path'])
for x in ss.values():assert x['text']==src['text'][x['source_index'][0]][x['source_index'][1]]
quotes=collections.Counter()
def walk(x,n):
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():
   assert 0<=x['start_char']<x['end_char']<=len(ss[x['segment_id']]['text']);assert ss[x['segment_id']]['text'][x['start_char']:x['end_char']]==x['quote'];quotes[n]+=1
  for v in x.values():walk(v,n)
 elif isinstance(x,list):
  for v in x:walk(v,n)
cells=rd(D/'CELL_MATRIX.json');assert len(cells)==160 and {(x['segment_id'],x['layer']) for x in cells}=={(sid,l) for sid in ss for l in j['required_layers']}
zero=collections.Counter()
for c in cells:
 for side,data,idx in [('producer',p,pi),('reader',s,ri)]:
  cv=next(x for x in data['coverage'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer']);assert c[side+'_cell']==cv and c[side+'_records']==[idx[rid] for rid in cv['record_ids']]
  if not cv['record_ids']:zero[side]+=1;assert cv['rationale'].strip()
 assert c['source_based_assessment'] and c['zero_rationale_checked'] and c['bidirectional_review']
mapping=rd(D/'CLAIM_MAPPING.json');pc={r['id'] for r in pi.values() if r['layer']=='claims'};rc={r['id'] for r in ri.values() if r['layer']=='claims'}
assert len(pc)==59 and len(rc)==73 and pc<={x['producer_id'] for x in mapping['forward']} and rc=={x['reader_id'] for x in mapping['reverse']}
for x in mapping['forward']:assert x['producer_record']==pi[x['producer_id']] and x['reader_records']==[ri[z] for z in x['reader_ids']]
for x in mapping['reverse']:assert x['producer_ids']==[y['producer_id'] for y in mapping['forward'] if x['reader_id'] in y['reader_ids']]
findings=rd(D/'FINDINGS.json');assert {f['id'] for f in findings['findings']}=={'P1','R1','R2','R3','R4','U1','U2','U3','G1'}
dependencies={}
for f in findings['findings']:
 dependencies[f['id']]={}
 for side,idx in [('producer',pi),('reader',ri)]:
  ids=set(f[side+'_ids']);assert f[side+'_records']==[idx[z] for z in f[side+'_ids']]
  forward={z for rid in ids for z in idx[rid]['links']}; reverse={rid for rid,x in idx.items() if ids.intersection(x['links'])};assert forward<=set(idx)
  dependencies[f['id']][side]={'finding_ids':sorted(ids),'immediate_link_dependencies':sorted(forward),'immediate_reverse_dependents':sorted(reverse),'scope':'Mechanical immediate graph neighborhood, not semantic repair authorization or exhaustive transitive affected scope.'}
 assert f['required_repair'] and set(f['refs'])<=set(j['core_refs'])
assert findings['shared']==[] and not findings['admission'] and not findings['canonical_changes']
qa=rd(D/'QUESTION_STATUS_AUDIT.json')
for x in qa['questions']:
 idx=pi if x['side']=='producer' else ri;q=x['question'];assert q==idx[q['id']]
 assert x['incoming_relations']==[r for r in idx.values() if r['layer']=='edges' and r['content']['target_id']==q['id']]
assert {(x['side'],x['question']['id']) for x in qa['questions']}=={(side,r['id']) for side,idx in [('producer',pi),('reader',ri)] for r in idx.values() if r['layer']=='questions'}
boundary=rd(D/'SOURCE_BOUNDARIES.json');assert boundary['core']==scope['core'] and boundary['denominator']==20 and boundary['layer_cells']==160 and boundary['context_credit']==0
assert boundary['fully_reviewed_context'][0]['text']==src['text'][125][8] and boundary['fully_reviewed_context'][1]['text']==src['text'][129][3]
for n,x in [('producer',p),('reader',s),('cells',cells),('mapping',mapping),('findings',findings),('questions',qa)]:walk(x,n)
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408,412,413,416,434]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(union)==1881
overlap=[ref for ref in j['core_refs'] if (j['source']['sha256'],ref) in union];new=[ref for ref in j['core_refs'] if ref not in overlap]
times={k:p.stat().st_mtime for k,p in {'source_final_freeze':S/'FINAL_RECEIPT.json','producer_freeze':P/'FREEZE_071.json','comparison_builder':D/'build_comparison.py','comparison_manifest':D/'MANIFEST.json'}.items()};assert max(times['source_final_freeze'],times['producer_freeze'])<times['comparison_builder']<times['comparison_manifest']
policies={Path(p).name:rd(p) for p in list(pins) if Path(p).name in ['ANSWER_SET_STATUS_001.json','ANSWER_SET_STATUS_ND121_002.json','ND121_LOCAL_REVIEW_RESTRICTIONS.json']}
out={'kind':'delegated442_nonblind_original_comparison_technical_intake','status':'PASS_TECHNICAL_ORIGINAL_REPAIRS_REMAIN','role_transition':'Source437 frozen before this separately authorized NONBLIND comparison intake; source437 exact files verified unchanged. Not a new semantic reading.','core_refs':j['core_refs'],'cells':160,'producer_claims':59,'reader_claims':73,'zero_counts':dict(zero),'exact_quote_instances':dict(quotes),'original_findings':findings,'dependency_neighborhoods':dependencies,'question_status_audit':qa,'inherited_policies':policies,'producer_revision_lineage':rd(P/'REVISION_LINEAGE.json'),'source437_audit':rd(R/'delegated437_source_intake/AUDIT.json'),'attributed_native_comparison_receipt':rd(D/'VALIDATION.json'),'attributed_producer_native_receipt':rd(P/'VALIDATION_071.json'),'chronology_mtimes':times,'chronology_limit':'Reported freeze ordering and filesystem mtimes support source/producer-before-comparison ordering; not full access telemetry. Own source437-before-comparison role transition is self-report.','baseline_mapped_comparison_union':1881,'historical_unmapped':6,'baseline_reported':1887,'duplicate_comparison_coordinates':overlap,'new_comparison_coordinates':new,'recommended_comparison_effort_credit':len(new),'recommended_mapped_comparison_union':1881+len(new),'recommended_reported_comparison_union':1887+len(new),'source_total_unchanged':3016,'source_credit':0,'context_credit':0,'credit_awarded_here':0,'admission':False,'eligibility_change':False,'canonical_writes':0,'limits':['Own checks: exact pins, source437 preservation, source quotes, 160 matrix cells and exact records, 59/73 bidirectional map bindings, zero rationale presence, finding bindings and immediate dependency neighborhoods, question-edge inventories, chronology, coordinate-only dedup.','Native full72 base+candidate and reader initial+errata replay remain attributed frozen comparator evidence; not rerun in442. Source437 independently ran reader native validation earlier.','P1 four repeated embedded named explanations and quotation roles; R1-R4 question/repeated conclusion/quoted Mishnah lemma/hare-answer findings preserved without semantic adjudication.','U1-U3/G1 and ND121 qualifications retained. Zero shared confirmed findings is not an exhaustive defect-free guarantee.','Pending producer repairs not inspected. No semantic rerun, canonical mutation, credit award, admission or eligibility grant.','Other audit JSON files consumed only for source-pin/comparison-coordinate fields; no unrelated comparison conclusions inspected.']}
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump({'files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}},f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'new':len(new),'overlap':overlap,'zero_counts':dict(zero),'quotes':dict(quotes)}))
