import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated287_comparison';pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
canon=lambda x:hh((json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode())
pin(D/'MANIFEST.json','f3a09e7df780486f39db690b53e06c2f469293f986523a8d7ac0b8609c1e0a4d');m=rd(D/'MANIFEST.json')
for x in m['files']:pin(D/x['path'],x['sha256']);assert (D/x['path']).stat().st_size==x['bytes']
i=rd(D/'INTEGRITY.json')
for p,h in i['pins'].items():pin(p,h)
reader=rd(R/'delegated279_source/initial_reading.json');rm=rd(R/'delegated279_source/immutable_manifest.json')
for x in rm['files']:pin(R/'delegated279_source'/x['path'],x['sha256'])
c=rd(D/'COMPARISON.json');snap=rd(Path('F:/Sefaria_QA/horayot_cycle3_20261202/candidate_snapshot.json'));proposal=rd(Path('F:/Sefaria_QA/horayot_cycle3_20261202/proposal.json'));rr={x['id']:x for x in reader['records']};pr={x['id']:x for x in snap['records']};assert pins[str(R/'delegated279_source/initial_reading.json')]==c['reader_sha256']==i['reader_sha256'];assert pins[str(Path('F:/Sefaria_QA/horayot_cycle3_20261202/candidate_snapshot.json'))]==c['candidate_sha256']
j=rd(R/'jobs/bavli_horayot_next279.json');pin(j['source']['path'],j['source']['sha256']);raw=rd(j['source']['path'])['text'];scope=rd(D/'SOURCE_SCOPE.json');byref={};byid={}
for group in scope.values():
 if not isinstance(group,list):continue
 for x in group:
  assert raw[x['source_index'][0]][x['source_index'][1]]==x['text'] and hh(x['text'].encode())==x['text_sha256'];byref[x['ref']]=x;byid[x['id']]=x
quotes=0
for record in reader['records']+proposal['records']:
 for e in record['evidence']:
  ref=e['segment_id'];text=(byref.get(ref) or byid.get(ref))['text'];assert text[e['start_char']:e['end_char']]==e['quote'];quotes+=1
layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(c['cells'])==160 and {(x['ref'],x['layer']) for x in c['cells']}=={(r,l) for r in j['core_refs'] for l in layers};zeros=[]
for x in c['cells']:
 assert x['source_text']==byref[x['ref']]['text'] and x['source_sha256']==byref[x['ref']]['text_sha256'];assert x['observation'] and x['disposition']
 for side,cov,records in [('reader',reader['coverage'],rr),('producer',snap['coverage'],pr)]:
  cv=x[side+'_coverage'];assert any(all(z.get(k)==v for k,v in cv.items()) for z in cov);assert cv['layer']==x['layer'];assert cv['segment_id']==byref[x['ref']]['id'];assert all(k in records for k in cv['record_ids'])
  if cv['extraction_result']!='records_found':zeros.append({'ref':x['ref'],'layer':x['layer'],'side':side,'result':cv['extraction_result'],'observation':x['observation'],'disposition':x['disposition']})
 assert {z['id'] for z in x['producer_records']}==set(x['producer_coverage']['record_ids'])
 for z in x['producer_records']:
  original=next(r for r in proposal['records'] if r['id']==z['id']);assert z['sha256']==canon(original);assert all(pr[z['id']].get(k)==value for k,value in original.items())
assert len(c['reader_item_maps'])==218 and {x['reader_id'] for x in c['reader_item_maps']}==set(rr)
for x in c['reader_item_maps']:
 r=rr[x['reader_id']];assert canon(r)==x['reader_sha256'] and r['layer']==x['layer'];assert x['refs']==sorted({byid[e['segment_id']]['ref'] for e in r['evidence']});assert all(k in pr for k in x['producer_ids']);assert x['disposition'] and (x['observation'] or x['disposition']=='CONTEXT_ONLY_NO_OMISSION_CHARGE')
verdict=rd(D/'VERDICT.json');assert verdict['verdict']=='ACCEPT_WITH_QUALIFICATIONS_CANDIDATE_ONLY';assert sum(z['side']=='producer' for z in zeros)==12 and sum(z['side']=='reader' for z in zeros)==16
assert len(c['reader_context_coverage'])==24
for cv in c['reader_context_coverage']:assert cv in reader['coverage'] and byid[cv['segment_id']]['ref'] not in j['core_refs']
assert len(verdict['qualifications'])==3
old=rd(R/'delegated199/audit.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']};a246=rd(R/'delegated246_intake/audit.json');a250=rd(R/'delegated250_intake/audit.json')
for entry in a246['prior_ledger']:
 dat=rd(R/entry['path']);rows=dat if isinstance(dat,list) else dat.get('reviews',dat.get('core_comparisons'))
 for row in rows:
  sha=next(t['source_pin']['sha256'] for t in old['tractates'] if row['ref'].startswith(t['tractate']+' '));ledger.add((sha,row['ref']))
for refs in [a246['exact_new_comparison_refs'],a250['new_comparison_coordinates']]:
 for ref in refs:
  sha=next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' '));ledger.add((sha,ref))
assert len(ledger)==1461
for name in ['delegated268_intake','delegated272_intake','delegated290_intake']:
 aa=rd(R/name/'audit.json')
 for ref in aa['new_comparison_coordinates']:ledger.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
assert len(ledger)==1521;duplicates=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in duplicates]
a261=rd(R/'delegated284_intake/audit.json');membership=next(x for x in a261['readings'] if x['reader']==279);assert membership['core_refs']==j['core_refs'];plan=next(t for t in old['tractates'] if t['tractate']=='Horayot');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);roles={x['ref']:x['roles'] for x in plan['plan_coordinates']};assert sum('probability_sample' in roles.get(r,[]) for r in new)==19 and all('endpoint' not in roles.get(r,[]) for r in new)
out={'kind':'delegated293_frozen287_technical_intake','status':'PASS_MECHANICAL_QUALIFIED_VERDICT_PRESERVED','core_refs':j['core_refs'],'cells':160,'reader_item_maps':218,'reader_core_items':190,'reader_context_items':28,'reader_context_cells':24,'reader_claim_maps':sum(x['layer']=='claims' for x in c['reader_item_maps']),'quote_offsets_verified':quotes,'zero_cell_dispositions':zeros,'duplicate_comparison_coordinates':duplicates,'new_comparison_coordinates':new,'baseline_mapped_comparison_union':1521,'recommended_comparison_increment':len(new),'recommended_mapped_comparison_union':1521+len(new),'recommended_reported_total':1527+len(new),'historical_unmapped_Berakhot':6,'source_credit':0,'source_union_unchanged':2656,'probability_membership_refs':[r for r in new if 'probability_sample' in roles.get(r,[])],'outside_original_plan_refs':['Horayot 8a:20'],'endpoint_membership_refs':[],'selection':'Targeted continuation; original probability membership is not a new draw','verdict_preserved':verdict,'reader_disagreements_preserved':c['reader_disagreements'],'producer_qualifications_preserved':c['producer_qualifications'],'limits':['Mechanical bindings/offsets and comparison effort only; no semantic reread or runner replay executed.','Reader maps use explicit cell-inventory reconciliation rather than one-to-one semantic equivalence; omission conclusion remains comparator287 judgment.','Zero cells have nonempty per-cell observations/dispositions; observations may share segment-level explanations.','No candidate acceptance, admission, promotion, eligibility or scholarly certification.','No active291/nextSotahproducer inspection; prior frozen files unchanged.']}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({'new':len(new),'duplicates':duplicates,'quotes':quotes,'claims':out['reader_claim_maps'],'pins':len(pins)}))
