import json,hashlib,re
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent; D=R/'delegated237_comparison'
pins={}; counts={}
def hh(b):return hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p); pins[str(p)]=hh(p.read_bytes()); return json.loads(p.read_text(encoding='utf8'))
def canon(x):return hh((json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode())
def pin(p,h):
 p=Path(p); v=hh(p.read_bytes()); assert v==h,(str(p),v,h);pins[str(p)]=v
m=rd(D/'MANIFEST.json');assert pins[str(D/'MANIFEST.json')]=='e8ca16a47ce00a77334f502b9d201fafc8ee824d63ca50af242bea323a82fed4'
for x in m['files']:pin(D/x['path'],x['sha256']);assert (D/x['path']).stat().st_size==x['bytes']
c=rd(D/'COMPARISON.json');assert pins[str(D/'COMPARISON.json')]=='a12b3b00213dc3ab0c2273fa12b5891af8aff2ddd7345d0623a340f7a1d29e94'
i=rd(D/'INTEGRITY.json')
for p,h in i['pins'].items():pin(p,h)
for folder in ['delegated229_source','delegated229_source_correction']:
 mm=rd(R/folder/'immutable_manifest.json')
 for p,h in mm['files'].items():pin(R/folder/p,h)
 for p,h in mm.get('original_files_unchanged',{}).items():pin(R/'delegated229_source'/p,h)
a=rd(R/'delegated229_source/reading.json');b=rd(R/'delegated229_source_correction/reading.v2.json');assert [k for k in a if a[k]!=b[k]]==['open_tails']
assert c['original_prose_uncertainty']==rd(R/'delegated229_source_correction/uncertainty_metadata.json')
p=rd(Path('F:/Sefaria_QA/horayot_next20_20261202/proposal.json')); snap=rd(Path('F:/Sefaria_QA/horayot_next20_20261202/candidate_snapshot.json'))
rr={x['id']:x for x in b['records']};pr={x['id']:x for x in snap['records']}
job=rd(R/'jobs/bavli_horayot_next229.json');pin(job['source']['path'],job['source']['sha256']);raw=rd(job['source']['path'])['text']
s=rd(D/'SOURCE_SCOPE.json');texts={};ids={}
for group in s.values():
 if not isinstance(group,list):continue
 for x in group:
  if not isinstance(x,dict) or 'source_index' not in x:continue
  z=raw[x['source_index'][0]][x['source_index'][1]];assert z==x['text'] and hh(z.encode())==x['text_sha256'];texts[x['ref']]=z;ids[x['id']]=x['ref']
def textref(ref):
 if ref in ids:ref=ids[ref]
 if ref in texts:return texts[ref]
 ma=re.fullmatch(r'Horayot (\d+)([ab]):(\d+)',ref);assert ma,ref
 return raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1]
def evidence(e):
 ref=e.get('segment_id',e.get('ref'));assert textref(ref)[e['start_char']:e['end_char']]==e['quote'];counts['quote_offsets']=counts.get('quote_offsets',0)+1
for r in b['records']:
 for e in r['evidence']:evidence(e)
for r in p['records']:
 for e in r['evidence']:evidence(e)
core=c['core_comparisons'];assert len(core)==20 and [x['ref'] for x in core]==i['core_refs'];assert len(set(i['core_refs']))==20
layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'}; zeros={'reader':[],'producer':[]}
for row in core:
 e=dict(row['source_evidence'],ref=row['ref']);evidence(e);assert hh(e['quote'].encode())==e['sha256_utf8'];assert len(row['cells'])==8 and {x['layer'] for x in row['cells']}==layers
 for cell in row['cells']:
  for side,records,coverage in [('reader',rr,b['coverage']),('producer',pr,snap['coverage'])]:
   cv=cell[side+'_coverage'];assert cv in coverage and cv['layer']==cell['layer'];assert cv['segment_id']==(row['ref'] if side=='reader' else row['segment_id'])
   inv=cell[side+'_record_inventory'];assert [x['id'] for x in inv]==cv['record_ids']
   for x in inv:assert canon(records[x['id']])==x['sha256']
   if cv['extraction_result']!='records_found':assert cell[side+'_zero_disposition'];zeros[side].append([row['ref'],cell['layer'],cv['extraction_result'],cell[side+'_zero_disposition']])
  assert canon(cell['producer_coverage'])==cell['producer_cell_sha256'];assert cell['producer_proposal_sha256']==c['producer_proposal_sha256']
assert len(c['reader_claim_maps'])==48
for n,x in enumerate(c['reader_claim_maps'],1):
 r=x['reader_record'];assert r==rr[f'h229.claims.{n:03d}'] and canon(r)==x['reader_sha256']
 if n<=45:
  assert x['producer_ids'] and any(e['segment_id'] in i['core_refs'] for e in r['evidence'])
  for target in x['producer_ids']:assert pr[target]['layer']=='claims' and canon(pr[target])==x['producer_record_sha256'][target]
 else:assert not x['producer_ids'] and x['disposition']=='context_only_outside20core_production_scope'
assert len(c['reader_all_record_inventory'])==len(rr)==218
for x in c['reader_all_record_inventory']:assert x['sha256']==canon(rr[x['id']])
for f in c['findings']:
 for x in f.get('producer_records',[]):assert x['record']==pr[x['record']['id']] and canon(x['record'])==x['record_sha256']
v=rd(D/'VERDICT.json');assert v['verdict']=='REWORK_TARGETED' and v['unresolved_interpretations']==['237-U1','237-U2']
audit=rd(R/'delegated199/audit.json'); prior={}; ledger=[]
for t in audit['tractates']:
 for ref in t['comparison_refs']:prior[(t['source_pin']['sha256'],ref)]='delegated199'
assert len(prior)==1351
for file,key,expected in [('delegated184/per_ref_comparison.json','reviews',20),('delegated203/COMPARISON.json','core_comparisons',30),('delegated218/per_ref_comparison.json','reviews',20),('delegated233_comparison/per_ref_comparison.json',None,20)]:
 data=rd(R/file);rows=data[key] if key else data;assert len(rows)==expected; overlaps=[]; added=[]
 for row in rows:
  ref=row['ref'];tract=ref.split(' ')[0];sha=next(t['source_pin']['sha256'] for t in audit['tractates'] if t['tractate']==tract);coord=(sha,ref)
  if coord in prior:overlaps.append({'ref':ref,'prior':prior[coord]})
  else:prior[coord]=file;added.append(ref)
 ledger.append({'path':file,'count':len(rows),'duplicate_coordinates':overlaps,'new_refs':added})
actual_prior=len(prior)
root=rd(R/'SOTAH_COMPARISON_INTAKE_244.json')
duplicates=[{'ref':x['ref'],'prior':prior[(i['source_sha256'],x['ref'])]} for x in core if (i['source_sha256'],x['ref']) in prior]
new=[x['ref'] for x in core if (i['source_sha256'],x['ref']) not in prior]
result={'artifact_kind':'delegated246_nonblind_technical_intake','status':'PASS_MECHANICAL_PRESERVE_REWORK_TARGETED','scope':'Frozen delegated237 Horayot comparison only','checks':counts,'core_count':20,'cell_count':160,'core_claim_maps':45,'context_claim_dispositions':3,'reader_records':218,'reader_correction_changed_only':['open_tails'],'uncertainty_metadata_preserved':True,'zero_dispositions':zeros,'prior_ledger':ledger,'prior_mapped_union':actual_prior,'root244_claimed_mapped_union':1421,'prior_ledger_discrepancy':1421-actual_prior,'prior_reported_total':1427,'historical_unmapped_Berakhot':6,'duplicate_comparison_coordinates':duplicates,'exact_new_comparison_refs':new,'recommended_comparison_credit':len(new),'recommended_mapped_union':actual_prior+len(new),'arithmetic_reported_total_if_prior_doublecounts_corrected':actual_prior+6+len(new),'source_reading_union_unchanged':2576,'source_credit':0,'verdict_preserved':v,'limits':['Technical binding and offset validation only; no independent semantic reread','No runner replay executed; replay claims remain attributed to delegated237','No admission, promotion, eligibility, or scholarly certification','Root decides comparison-credit acceptance; unresolved producer repairs and reader uncertainties remain'],'admission':False,'eligibility_change':False}
(O/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8')
print(json.dumps({'new':len(new),'duplicates':duplicates,'checks':counts,'pins':len(pins)}))
