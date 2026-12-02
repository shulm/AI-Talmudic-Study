import json,hashlib,re
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated240_comparison';pins={};quotes=0
hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
m=rd(D/'hash_manifest.json');assert pins[str(D/'hash_manifest.json')]=='6a81b238cfc0e845aa5d206aa4e17e4780b1a08bb5958046bd9dea32d9bc2ecf'
for p,h in m['files'].items():pin(D/p,h)
v=rd(D/'presemantic_validation.json')
for x in v['pins']:pin(x['path'],x['sha256'])
a=rd(R/'delegated230_source/reading.json');b=rd(R/'delegated230_source_correction/reading.json');ar={x['id']:x for x in a['records']};br={x['id']:x for x in b['records']};assert len(ar)==256 and len(br)==254
patch=rd(R/'delegated230_source_correction/patch.json');assert set(ar)-set(br)=={x['id'] for x in patch['removed_records']};assert all(ar[k]==x for k,x in br.items())
for folder in ['delegated230_source','delegated230_source_correction']:
 mf=rd(R/folder/'immutable_manifest.json')
 for p,h in mf['artifacts'].items():pin(R/folder/p,h)
base=rd(next(x['path'] for x in v['pins'] if 'snapshots' in x['path']));candidate=rd(next(x['path'] for x in v['pins'] if x['path'].endswith('CANDIDATE.json')));pr={x['id']:x for x in candidate['records']};old={x['id']:x for x in base['records']}
for k in v['prior15repairs_preserved']:assert pr[k]==old[k]
assert len(v['prior15repairs_preserved'])==15
changed=[]
for k,x in old.items():
 if pr[k]!=x:
  changed.append(k);assert {q for q in set(x)|set(pr[k]) if x.get(q)!=pr[k].get(q)}=={'release_state'}
assert changed==['ar.e1.b007.altar_valuation']
raw=rd(next(x['path'] for x in v['pins'] if 'Sefaria-Export' in x['path']))['text'];inp=rd(D/'comparison_active_inputs.json');initial=rd(D/'comparison_inputs.json');context=rd(D/'context_evidence.json');source={x['source']['id']:x['source'] for x in inp};source.update({x['id']:x for x in context})
for x in source.values():assert raw[x['source_index'][0]][x['source_index'][1]]==x['text'] and hh(x['text'].encode())==x['text_sha256']
def ev(e):
 global quotes
 ref=e.get('segment_id',e.get('ref'))
 if ref in source:t=source[ref]['text']
 else:
  ma=re.fullmatch(r'Arakhin (\d+)([ab]):(\d+)',ref);assert ma,ref;t=raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1]
 assert t[e['start_char']:e['end_char']]==e['quote'];quotes+=1
for r in ar.values():
 for e in r['evidence']:ev(e)
for dataset in [initial,inp]:
 for row in dataset:
  for r in row['reader_records']:assert r==ar[r['id']]
  for r in row['producer_records']:
   assert all(pr[r['id']].get(k)==value for k,value in r.items())
   if dataset is inp:assert r==pr[r['id']]
  for r in row['producer_records']:
   for e in r['evidence']:ev(e)
rows=rd(D/'per_ref_comparison.json');assert len(rows)==20 and [x['ref'] for x in rows]==v['core_refs'];assert len(set(v['core_refs']))==20
layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};zeros=[]
for row in rows:
 ev(row['evidence']);assert len(row['cells'])==8 and {x['layer'] for x in row['cells']}==layers
 for c in row['cells']:
  for side,coverage,records,idkey in [('reader',a['coverage'],ar,'reader_ids'),('producer',candidate['coverage'],pr,'producer_active_ids')]:
   cv=c[side+'_coverage'];assert any(all(z.get(k)==value for k,value in cv.items()) for z in coverage) and cv['layer']==c['layer'];assert set(c[idkey])==set(cv['record_ids']) or (side=='producer' and c['layer']=='reconciliation' and not c[idkey]);assert all(k in records for k in cv['record_ids'])
   if cv['extraction_result']!='records_found':assert c['zero_dispositions_reviewed'] and c['assessment'];zeros.append([row['ref'],c['layer'],side,cv['extraction_result'],c['assessment']])
maps=rd(D/'all_reader_record_mappings.json');assert len(maps)==256 and {x['reader_record_id'] for x in maps}==set(ar)
for x in maps:assert x['layer']==ar[x['reader_record_id']]['layer'] and all(k in pr for k in x['producer_record_ids']) and x['disposition'] and x['note']
claims=[x for x in ar.values() if x['layer']=='claims'];coreclaims=[x for x in claims if any(e['segment_id'] in v['core_refs'] for e in x['evidence'])];assert len(claims)==58 and len(coreclaims)==50
boundary=rd(D/'boundary_receipt_binding.json');pin(boundary['path'],boundary['sha256']);assert rd(boundary['path'])==boundary['receipt'];assert boundary['receipt']['new_record']==pr['ar.e3.b008.altar_fixed_closed'];assert boundary['receipt']['old_record']==old['ar.e1.b007.altar_valuation'];assert boundary['receipt']['additional_completion_credit']==0
hist=rd(D/'preserved_history.json');assert hist['original_manifest']==rd(R/'delegated230_source/immutable_manifest.json') and hist['corrected_manifest']==rd(R/'delegated230_source_correction/immutable_manifest.json') and hist['correction']==patch
verdict=rd(D/'verdict.json');assert verdict['verdict']=='REWORK_TARGETED' and len(verdict['producer_findings'])==6
prior=rd(R/'delegated199/audit.json');ledger={ref for t in prior['tractates'] for ref in t['comparison_refs']};a246=rd(R/'delegated246_intake/audit.json');pin(R/'delegated246_intake/MANIFEST.json','3cf811404b21363ea5440c0e044b8f1217c3c2071b6935895dd838cc08bb794f')
for entry in a246['prior_ledger']:
 data=rd(R/entry['path']);data=data if isinstance(data,list) else data.get('reviews',data.get('core_comparisons'));ledger.update(x['ref'] for x in data)
ledger.update(a246['exact_new_comparison_refs']);assert len(ledger)==1441
refs=[x['ref'] for x in rows];duplicate=sorted(set(refs)&ledger);new=sorted(set(refs)-ledger)
out={'kind':'delegated250_nonblind_technical_intake','status':'PASS_MECHANICAL_REWORK_TARGETED_PRESERVED','core_refs':refs,'cells':160,'inherited_boundary_ref':'Arakhin 5a:13','inherited_boundary_core_credit':0,'original_reader_records_mapped':256,'active_corrected_records':254,'claims':58,'core_claims':50,'context_claims':8,'source_quote_offset_occurrences':quotes,'source_coordinates_checked':len(source),'zero_dispositions':zeros,'prior15repair_ids_verified':v['prior15repairs_preserved'],'only_prior_record_change':changed,'preserved_verdict':verdict,'prior_mapped_union':1441,'duplicate_comparison_coordinates':duplicate,'new_comparison_coordinates':new,'recommended_comparison_increment':len(new),'recommended_mapped_union':1441+len(new),'recommended_reported_total':1447+len(new),'historical_unmapped_Berakhot':6,'source_union_unchanged':2576,'new_source_credit':0,'limitations':['Technical bindings and quotation offsets checked; no semantic reread or runner replay executed','Semantic findings remain attributed240; six repair groups remain open','No admission, promotion, eligibility or scholarly certification','246dispatch-only erratum preserved unchanged'],'admission':False,'eligibility_change':False}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({'new':new,'duplicates':duplicate,'quotes':quotes,'pins':len(pins)}))
