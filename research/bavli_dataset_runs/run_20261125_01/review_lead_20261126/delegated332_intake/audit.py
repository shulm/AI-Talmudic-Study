import json,hashlib,re
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');C=B/'compare_megillah_next20_20261202';D=C/'typed_addendum_comparison';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
for n,h in [('TYPED_COMPARISON_FREEZE_MANIFEST.json','dad75080e8c57be4330ecb4f32275d732a474aa37689b2c125293f459898e1e0'),('FINAL_BOUNDED_VERDICT.json','e6032d7d46dda7f795f5ca2f5a2e5a1de8534ae9534657a25a3d05c5018933b5'),('TYPED_EXACT_MAPPINGS.json','5e533e95c7bca1809b9daf0e9f856af70a38a29314b5d971a592abb3d9824014')]:pin(D/n,h)
for p in [C/'COMPARISON_FREEZE_MANIFEST.json',C/'repair_v2_recheck/CORRECTION_FREEZE_MANIFEST.json',D/'TYPED_COMPARISON_FREEZE_MANIFEST.json']:
 m=rd(p)
 for k in ['inputs','preserved_prior_artifacts','outputs']:
  for f,h in m.get(k,{}).items():pin(Path(f) if Path(f).is_absolute() else p.parent/f,h)
v=rd(D/'FINAL_BOUNDED_VERDICT.json');maps=rd(D/'TYPED_EXACT_MAPPINGS.json');reader=rd(B/'review_megillah_next20_20261202/SOURCE_ONLY_TYPED_ADDENDUM.json');candidate=rd(B/'megillah_next20_detached_20261202/repair_v2/candidate_snapshot.json');source=rd('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');prior330=rd(R/'delegated330_intake/audit.json')
rr={x['id']:x for x in reader['records']};sup={x['supersedes'] for x in candidate['records'] if x.get('supersedes')};pr={x['id']:x for x in candidate['records'] if x['id'] not in sup};aliases={x['ref']:x for x in maps['source_alias_map']};texts={};sid={}
for ref,a in aliases.items():
 m=re.fullmatch(r'Megillah (\d+)([ab]):(\d+)',ref);pi=2*(int(m[1])-1)+(m[2]=='b');si=int(m[3])-1;t=source['text'][pi][si];cid='seg_'+H(f"Megillah|{source['versionTitle']}|{pi}|{si}".encode())[:20];assert a['canonical_segment_id']==cid and a['segment_text_sha256']==H(t.encode());texts[ref]=t;sid[cid]=ref
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'quote','start_char','end_char'}<=x.keys():
   ref=x.get('ref') or sid.get(x.get('segment_id')) or x.get('segment_id');assert texts[ref][x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
walk(maps)
assert len(maps['record_mappings'])==len(rr)==220
reverse={k:[] for k in maps['reverse_producer_mapping']}
for m in maps['record_mappings']:
 r=rr[m['reader_id']];assert m['reader_record_sha256']==H((json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))).encode());assert m['reader_layer']==r['layer'] and m['reader_content']==r['content'];assert m['correspondence']
 for k in m['producer_ids']:assert k in pr;reverse[k].append(m['reader_id'])
assert {k:sorted(v) for k,v in reverse.items()}=={k:sorted(v) for k,v in maps['reverse_producer_mapping'].items()}
assert set(x['producer_id'] for x in maps['producer_records_without_direct_reader_equivalent'])=={k for k,v in reverse.items() if not v}
for x in maps['producer_records_without_direct_reader_equivalent']:assert x['content']==pr[x['producer_id']]['content'] and x['reason']
rc={(x['segment_id'],x['layer']):x for x in reader['coverage']};pc={(x['segment_id'],x['layer']):x for x in candidate['coverage']};cells=maps['cell_mappings'];assert len(cells)==160 and len({(x['ref'],x['layer']) for x in cells})==160
for c in cells:
 a=rc[c['ref'],c['layer']];b=pc[c['canonical_segment_id'],c['layer']];assert set(c['reader_ids'])==set(a['record_ids']);assert set(c['producer_ids'])==set(b['record_ids']);assert c['reader_zero']==(not a['record_ids']) and c['producer_zero']==(not b['record_ids']);assert c['reader_rationale']==a['rationale'] and c['assessment'];assert b['rationale']
core=sorted({c['ref'] for c in cells});assert len(core)==20
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']};assert len(union)==1461
for n in [268,272,290,293,306,314,324]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[ref.split(' ')[0]],ref))
assert len(union)==1601;dups=[ref for ref in core if (sh['Megillah'],ref) in union];new=[ref for ref in core if ref not in dups];plan=next(t for t in ledger['tractates'] if t['tractate']=='Megillah')
a={'kind':'delegated332_nonblind_comparison_intake','status':'PASS_BOUNDED_COMPARISON_EFFORT_WITH_READER_REWORK_PRESERVED','new_comparison_coordinates':new,'duplicate_comparison_coordinates':dups,'recommended_comparison_credit':len(new),'baseline_mapped_comparison_union':1601,'recommended_mapped_comparison_union':1601+len(new),'recommended_reported_comparison_total':1607+len(new),'source_credit':0,'source_union_unchanged':2775,'core_refs':core,'reader_records':220,'producer_records_mapped':len(reverse),'core_cells':160,'reader_zero_cells':sum(c['reader_zero'] for c in cells),'producer_zero_cells':sum(c['producer_zero'] for c in cells),'mapping_quote_occurrences':quotes,'source_aliases':len(aliases),'producer_only_dispositions':maps['producer_records_without_direct_reader_equivalent'],'verdict_preserved':v,'reader330_graph_errors':prior330['typed_graph_errors'],'reader330_open_tail_error':prior330['open_tail_error'],'probability_membership_refs':sorted(set(core)&set(plan['probability_refs'])),'endpoint_membership_refs':sorted(set(core)&set(plan['endpoint_refs'])),'limits':['Mapping/quote/inventory verification is not independent semantic reread or runner replay.','Source reader graph and open-tail failures remain; existing-target FKs are not typed graph validation.','R1/R2/R3 and seven differences preserved; no blind agreement.','Provenance statements are attributed declarations, not platform telemetry.','Targeted selection is distinct from original plan membership.','No promotion, admission, eligibility change or credit awarded here.']}
(O/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({k:a[k] for k in ['status','recommended_comparison_credit','duplicate_comparison_coordinates','mapping_quote_occurrences']}))
