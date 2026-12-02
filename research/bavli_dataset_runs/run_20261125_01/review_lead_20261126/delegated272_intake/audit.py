import json,hashlib,re
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated265_comparison';pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(D/'HASH_MANIFEST.json','a9e11b81a727b2fa6b285c85d70ff71caad2645a8f188ca1d3dda03670541e9d');m=rd(D/'HASH_MANIFEST.json')
for p,h in m['files'].items():pin(D/p,h)
i=rd(D/'presemantic_validation.json')
for p,h in i['pins'].items():pin(p,h)
reader=rd(R/'delegated252_source/reading.json');rr={x['id']:x for x in reader['records']};proposal=rd(next(p for p in i['pins'] if p.endswith('candidate_epoch4.json')));snap=rd(next(p for p in i['pins'] if p.endswith('predicted_snapshot.json')));pr={x['id']:x for x in snap['records']};pp={x['id']:x for x in proposal['records']}
for k,r in pp.items():assert all(pr[k].get(f)==v for f,v in r.items())
j=rd(R/'jobs/bavli_sotah_next252.json');pin(j['source']['path'],j['source']['sha256']);raw=rd(j['source']['path'])['text'];rows=rd(D/'comparison_inputs.json');assert len(rows)==20 and [x['ref'] for x in rows]==j['core_refs'];byid={x['source']['id']:x['source']['ref'] for x in rows}
# Producer context evidence may refer to earlier source IDs; source inventory from pinned neutral coordinates is derived through source hashes only.
def textref(ref):
 ma=re.fullmatch(r'Sotah (\d+)([ab]):(\d+)',ref);assert ma,ref;return raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1]
for x in rows:
 s=x['source'];assert raw[s['source_index'][0]][s['source_index'][1]]==textref(x['ref'])==s['text'] and hh(s['text'].encode())==s['text_sha256']
 for r in x['reader_records']:assert r==rr[r['id']]
 for r in x['producer_records']:assert all(pr[r['id']].get(k)==v for k,v in r.items())
inventory=rd(next(p for p in i['pins'] if p.endswith('source_inventory.json')))
for z in inventory:
 assert raw[z['source_index'][0]][z['source_index'][1]]==z['text'] and hh(z['text'].encode())==z['text_sha256'];byid[z['id']]=z['ref']
quotes=0;context_unmapped=[]
for r in reader['records']+proposal['records']:
 for e in r['evidence']:
  ref=byid.get(e['segment_id'],e['segment_id'])
  if ref.startswith('seg_'):
   context_unmapped.append(e);continue
  assert textref(ref)[e['start_char']:e['end_char']]==e['quote'];quotes+=1
cells=rd(D/'CELL_REVIEW.json');layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(cells)==160 and {(x['ref'],x['layer']) for x in cells}=={(r,l) for r in j['core_refs'] for l in layers};zeros=[]
for c in cells:
 row=next(x for x in rows if x['ref']==c['ref']);assert c['semantic_assessment']
 for side,records,coverage in [('reader',rr,reader['coverage']),('producer',pr,snap['coverage'])]:
  cov=next(x for x in row[side+'_coverage'] if x['layer']==c['layer']);assert any(all(z.get(k)==v for k,v in cov.items()) for z in coverage)
  expected={r['id'] for r in row[side+'_records'] if r['layer']==c['layer']};assert set(c[side+'_ids'])==expected
  assert all(k in records for k in cov['record_ids'])
  if not cov['record_ids']:zeros.append({'ref':c['ref'],'layer':c['layer'],'side':side,'rationale':cov['rationale'],'assessment':c['semantic_assessment']});assert cov['rationale']
inv=rd(D/'READER_RECORD_INVENTORY.json');coreids={k for k,r in rr.items() if any(e['segment_id'] in j['core_refs'] for e in r['evidence'])};assert len(inv)==163 and {x['id'] for x in inv}==coreids
for x in inv:
 assert x['layer']==rr[x['id']]['layer'] and x['evidence']==rr[x['id']]['evidence']
 for cell in x['correspondence_cells']:assert set(cell['producer_ids'])==set(next(c['producer_ids'] for c in cells if c['ref']==cell['ref'] and c['layer']==x['layer']))
cm=rd(D/'CLAIM_MAPPING.json');assert {x['reader_id'] for x in cm}=={k for k in coreids if rr[k]['layer']=='claims'}
for x in cm:assert all(pr[k]['layer'] in {'claims','questions'} for k in x['producer_ids']) and x['assessment']
verdict=rd(D/'VERDICT.json');assert verdict['verdict']=='REWORK_TARGETED'
for f in verdict['findings']:
 e=f.get('evidence')
 if isinstance(e,dict) and 'quote' in e:assert textref(e['ref'])[e['start_char']:e['end_char']]==e['quote']
old=rd(R/'delegated199/audit.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']};a246=rd(R/'delegated246_intake/audit.json');a250=rd(R/'delegated250_intake/audit.json');a268=rd(R/'delegated268_intake/audit.json')
for entry in a246['prior_ledger']:
 dat=rd(R/entry['path']);rs=dat if isinstance(dat,list) else dat.get('reviews',dat.get('core_comparisons'))
 for row in rs:ledger.add((next(t['source_pin']['sha256'] for t in old['tractates'] if row['ref'].startswith(t['tractate']+' ')),row['ref']))
for refs in [a246['exact_new_comparison_refs'],a250['new_comparison_coordinates'],a268['new_comparison_coordinates']]:
 for ref in refs:ledger.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
assert len(ledger)==1481;overlap=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in overlap];plan=next(t for t in old['tractates'] if t['tractate']=='Sotah');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);assert not set(j['core_refs'])&{x['ref'] for x in plan['plan_coordinates']}
out={'kind':'delegated272_technical_intake_frozen265','status':'PASS_WITH_DECLARED_SCOPE_LIMITS','core_refs':j['core_refs'],'cells':160,'reader_core_inventory':163,'reader_context_only_ids':sorted(set(rr)-coreids),'claim_maps':len(cm),'quote_offsets_checked':quotes,'unmapped_context_quote_occurrences':context_unmapped,'zero_dispositions':zeros,'prior_mapped_union':1481,'duplicate_comparison_coordinates':overlap,'new_comparison_coordinates':new,'recommended_comparison_increment':len(new),'recommended_mapped_union':1481+len(new),'recommended_reported_total':1487+len(new),'source_union_unchanged':2616,'source_credit':0,'probability_membership_refs':[],'endpoint_membership_refs':[],'outside_original_plan_refs':j['core_refs'],'verdict_preserved':verdict,'limits':['No semantic reread or runner replay executed; comparison effort is not candidate acceptance.','Cell inventories are many-to-many; semantic mapping and omission judgments remain comparator265 claims.','All core source offsets checked. Unmapped context evidence, if listed, requires additional source-ID binding before claiming all producer quotation offsets verified.','No admission, promotion, eligibility or scholarly certification; frozen prior268 and all other inputs unchanged.']}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({'new':len(new),'context_unmapped':len(context_unmapped),'quotes':quotes,'claims':len(cm),'pins':len(pins)}))
