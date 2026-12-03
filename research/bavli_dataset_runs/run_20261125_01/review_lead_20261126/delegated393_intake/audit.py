import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/compare_megillah_cycle3_20261203');B=D.parent;pins={};H=lambda b:hashlib.sha256(b).hexdigest();rh=lambda r:H(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
for n,h in [('BOUNDED_VERDICT.json','8f5b7e7c615255040107727a5203261d203e9e0b57558aa46184376d001f1687'),('REPAIR_REQUEST.json','e5c8d8bbd55e5f8e62286ab5dde831441f447f5b9e0ec5f208aa2ba08de201cf'),('COMPARISON_FREEZE_MANIFEST.json','242b7dcb4a254569df13e8f8b59842a808fa7b7ec2afa3849f3a5261e88bb28d')]:pin(D/n,h)
m=rd(D/'COMPARISON_FREEZE_MANIFEST.json')
for k in ['inputs','outputs']:
 for f,h in m[k].items():pin(Path(f) if Path(f).is_absolute() else D/f,h)
v=rd(D/'BOUNDED_VERDICT.json');safe=rd(D/'REPAIR_REQUEST.json');maps=rd(D/'EXACT_MAPPINGS.json');reader=rd(B/'review_megillah_cycle3_20261203/TYPED_RECORDS.json');proposal=rd(B/'megillah_cycle3_detached_20261203/proposal.json');candidate=rd(B/'megillah_cycle3_detached_20261203/candidate_snapshot.json');source=rd('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');rr={x['id']:x for x in reader['records']};pr={x['id']:x for x in proposal['records']};allpr={x['id']:x for x in candidate['records']};assert len(rr)==225 and len(pr)==216;assert safe['findings']==v['producer_required_findings']
segments={}
for pi,page in enumerate(source['text']):
 for si,t in enumerate(page):
  sid='seg_'+H(f"Megillah|{source['versionTitle']}|{pi}|{si}".encode())[:20];segments[sid]={'text':t,'ref':f"Megillah {pi//2+1}{'b' if pi%2 else 'a'}:{si+1}"}
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'segment_id','quote','start_char','end_char'}<=x.keys():
   seg=segments[x['segment_id']];assert seg['text'][x['start_char']:x['end_char']]==x['quote'];assert x.get('ref',seg['ref'])==seg['ref'];quotes+=1
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
walk(maps);walk(v)
reverse={k:[] for k in pr};assert len(maps['reader_to_producer'])==225
for x in maps['reader_to_producer']:
 assert x['reader_record']==rr[x['reader_id']] and x['reader_record_sha256']==rh(rr[x['reader_id']]);assert x['semantic_disposition'] and x['mapping_kind']
 for k in x['producer_ids']:
  assert k in allpr
  if k in reverse:reverse[k].append(x['reader_id'])
 for z in x['producer_records']:
  expected=allpr[z['id']];assert all(expected[k]==val for k,val in z.items())
assert {k:sorted(v) for k,v in reverse.items()}=={k:sorted(v) for k,v in maps['producer_to_reader'].items()};assert {x['producer_id'] for x in maps['unpaired_producer']}=={k for k,v in reverse.items() if not v}
for x in maps['unpaired_producer']:assert x['record']==pr[x['producer_id']] and x['disposition']
pc={(segments[x['segment_id']]['ref'],x['layer']):x for x in proposal['coverage']};rc={(segments[x['segment_id']]['ref'],x['layer']):x for x in reader['coverage']};assert len(maps['cells'])==len(pc)==len(rc)==160;zeros=[]
for c in maps['cells']:
 key=c['ref'],c['layer'];assert c['producer']==pc[key] and c['reader']==rc[key];assert c['source_assessment']
 if not c['producer']['record_ids'] or not c['reader']['record_ids']:assert c['zero_disposition'];zeros.append(c)
for g in maps['graph']:
 records=allpr if g['side']=='producer' else rr;r=records[g['id']];assert r['content']==g['content'];c=r['content'];assert records[c['source_id']]['layer']==g['source_layer'] and records[c['target_id']]['layer']==g['target_layer'];allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'};assert g['source_layer'] in allowed and g['target_layer'] in allowed
for x in maps['producer_observations']:
 pin(x['path'],x['sha256'])
 for ob in x['observations']:
  for k,h in ob.get('record_hashes',{}).items():assert rh(allpr[k])==h
core=sorted({c['ref'] for c in maps['cells']});assert len(core)==20;ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368]:
 filename='audit_v2.json' if n==354 else 'audit.json'
 for ref in rd(R/f'delegated{n}_intake'/filename)['new_comparison_coordinates']:union.add((sh[ref.split(' ')[0]],ref))
assert len(union)==1721;duplicates=[ref for ref in core if (sh['Megillah'],ref) in union];fresh=[ref for ref in core if ref not in duplicates];plan=next(t for t in ledger['tractates'] if t['tractate']=='Megillah');source388=rd(R/'delegated388_intake/audit.json');assert set(core)==set(source388['core_refs'])
a={'status':'PASS_BOUNDED_COMPARISON_EFFORT_REWORK_C3_P1_PRESERVED','core_refs':core,'new_comparison_coordinates':fresh,'duplicate_comparison_coordinates':duplicates,'recommended_comparison_effort_credit':len(fresh),'baseline_mapped':1721,'recommended_mapped':1721+len(fresh),'recommended_reported':1727+len(fresh),'source_credit':0,'source_union_unchanged':2886,'reader_mappings':225,'producer_inverse_inventory':216,'unpaired_producer_dispositions':maps['unpaired_producer'],'core_cells':160,'zero_dispositions':zeros,'quote_occurrences':quotes,'graph_entries':len(maps['graph']),'producer_observation_files':len(maps['producer_observations']),'original_verdict':v,'original_repair_request':safe,'probability_membership_refs':sorted(set(core)&set(plan['probability_refs'])),'endpoint_membership_refs':sorted(set(core)&set(plan['endpoint_refs'])),'outside_plan_refs':sorted(set(core)-set(plan['probability_refs'])-set(plan['endpoint_refs'])),'freeze_timestamp':m['frozen_utc'],'source_only_provenance':source388['reader_exposure_declaration'],'limits':['Original comparison only; ongoing repair and later comparator recheck not inspected.','225explicit mappings preserve composite/granularity and disposition conventions; not independent semantic equivalence certification.','C3_P1 seven exclusive anonymous prooftext holders and unmarked10b27voice need qualification; do not silently normalize to named speakers.','All reader qualifications, inherited C2_R1/R1-R3/D1-D7, zero/boundary/direction/repeated-occurrence differences retained.','Native replay and semantic reading attributed comparator, not repeated by intake.','Source388 already credited; concurrent Taanit392 not included in1721baseline and tractate-disjoint.','No credit awarded, promotion, admission, eligibility change or canonical writes.']}
(O/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(len(fresh),duplicates,quotes)
