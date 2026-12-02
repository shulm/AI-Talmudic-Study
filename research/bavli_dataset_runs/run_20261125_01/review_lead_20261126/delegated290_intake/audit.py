import json,hashlib,re
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated283_comparison';P=Path('F:/Sefaria_QA/readiness_20261202/L03_arakhin/cycle2_candidate_v2');pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(D/'hash_manifest.json','755bf411f57021f3f1ce3b3fedaf0531176efd18e8b490fbee826e3eca104f0f');m=rd(D/'hash_manifest.json')
for p,h in m['artifacts'].items():pin(D/p,h)
i=rd(D/'presemantic_validation.json')
for p,h in i['pins'].items():pin(P/p,h)
pm=rd(P/'MANIFEST.json');
for filename,h in pm['files'].items():pin(P/filename,h)
reader=rd(R/'delegated273_source/initial_reading.json');rm=rd(R/'delegated273_source/FREEZE_MANIFEST.json');pin(R/'delegated273_source/FREEZE_MANIFEST.json',i['source_freeze_sha256'])
for x in rm['files']:pin(x['path'],x['sha256'])
prop=rd(P/'INITIAL_PROPOSAL.json');cand=rd(P/'CANDIDATE.json');rr={x['id']:x for x in reader['records']};pr={x['id']:x for x in cand['records']};j=rd(R/'jobs/bavli_arakhin_next273.json');pin(j['source']['path'],j['source']['sha256']);src=rd(j['source']['path']);raw=src['text'];scope=rd(D/'source_evidence.json');byid={}
for x in scope:assert raw[x['source_index'][0]][x['source_index'][1]]==x['text'] and hh(x['text'].encode())==x['text_sha256'];byid[x['id']]=x['ref']
# Derive canonical IDs from pinned neutral source edition/indices without producer interpretation.
for pi,page in enumerate(raw):
 for si,t in enumerate(page):byid['seg_'+hh('|'.join(['Arakhin',src['versionTitle'],str(pi),str(si)]).encode())[:20]]=f'Arakhin {pi//2+1}{"a" if pi%2==0 else "b"}:{si+1}'
quotes=0
def ev(e):
 global quotes
 ref=byid.get(e['segment_id'],e['segment_id']);ma=re.fullmatch(r'Arakhin (\d+)([ab]):(\d+)',ref);assert ma;txt=raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1];assert txt[e['start_char']:e['end_char']]==e['quote'];quotes+=1
for r in reader['records']+prop['records']:
 for e in r['evidence']:ev(e)
 for k,v in r.items():
  if r['id'] in pr:assert pr[r['id']].get(k)==v
cells=rd(D/'per_ref_all8_comparison.json');layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(cells)==160 and {(c['ref'],c['layer']) for c in cells}=={(ref,l) for ref in j['core_refs'] for l in layers};zero=[]
for c in cells:
 for side,cover,records in [('reader',reader['coverage'],rr),('producer',cand['coverage'],pr)]:
  cv=c[side+'_cell'];assert any(all(z.get(k)==v for k,v in cv.items()) for z in cover);assert cv['layer']==c['layer'];assert all(k in records for k in cv['record_ids'])
  if not cv['record_ids']:assert c['zero_disposition'];zero.append([c['ref'],c['layer'],side,c['zero_disposition']])
 assert (set(c['reader_mapping_ids'])==set(c['reader_cell']['record_ids']) or (c['layer']=='reconciliation' and not c['reader_mapping_ids'])) and c['assessment']
maps=rd(D/'all_reader_record_mappings.json');assert len(maps)==300 and {x['reader_record_id'] for x in maps}==set(rr)
for x in maps:
 assert x['reader_original']==rr[x['reader_record_id']] and x['layer']==x['reader_original']['layer'];assert [z['id'] for z in x['producer_exact_records']]==x['producer_record_ids'];assert x['disposition'] and x['assessment']
 for z in x['producer_exact_records']:assert z==pr[z['id']]
dep=rd(D/'dependency_and_history_validation.json');updates=dep['inherited_cell_updates'];assert len(updates)==12 and dep['boundary_credit']==0
for x in updates:assert x['ref'] not in j['core_refs'] and x['layer'] in {'structure','reconciliation'} and x['after'] in cand['coverage']
# Bind unchanged old records and all inherited before cells against the actual declared base snapshot.
receipt=rd(P/'VERIFICATION_RECEIPT.json');auth=rd(P/'AUTHORIZATION.json');basepath=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin/snapshots')/(auth['base_snapshot_sha256']+'.json');pin(basepath,auth['base_snapshot_sha256']);base=rd(basepath);br={x['id']:x for x in base['records']};assert len(br)==dep['base_record_count'] and len(pr)-len(br)==dep['new_records']
changed=[]
for k,r in br.items():
 if r!=pr[k]:changed.append(k);assert {f for f in set(r)|set(pr[k]) if r.get(f)!=pr[k].get(f)}=={'release_state'}
assert changed==[dep['only_changed_prior_record']]
for k in dep['prior_repair_ids_unchanged']:assert br[k]==pr[k]
assert len(dep['prior_repair_ids_unchanged'])==15
for x in updates:assert x['before'] in base['coverage']

v=rd(D/'verdict.json');assert v['verdict']=='REWORK_TARGETED_TWO_GROUPS'
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']};assert len(ledger)==1461
for name in ['delegated268_intake','delegated272_intake']:
 a=rd(R/name/'audit.json')
 for ref in a['new_comparison_coordinates']:ledger.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
assert len(ledger)==1501;overlap=[ref for ref in j['core_refs'] if (j['source']['sha256'],ref) in ledger];new=[ref for ref in j['core_refs'] if ref not in overlap]
plan=next(t for t in old['tractates'] if t['tractate']=='Arakhin');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);assert not set(j['core_refs'])&(set(plan['probability_refs'])|set(plan['endpoint_refs']))
out={'kind':'delegated290_technical_intake_frozen283','status':'PASS_MECHANICAL_REWORK_TARGETED_PRESERVED','core_refs':j['core_refs'],'core_cells':160,'reader_maps':300,'reader_claim_maps':sum(x['layer']=='claims' for x in maps),'quote_offsets_checked':quotes,'zero_dispositions':zero,'inherited_updates':updates,'inherited_credit':0,'duplicate_comparison_coordinates':overlap,'new_comparison_coordinates':new,'prior_mapped_union':1501,'recommended_comparison_increment':len(new),'recommended_mapped_union':1501+len(new),'recommended_reported_total':1507+len(new),'source_credit':0,'source_union_unchanged':2656,'probability_membership_refs':[],'endpoint_membership_refs':[],'outside_original_plan_refs':j['core_refs'],'verdict_preserved':v,'preserved_qualifications':rd(D/'preserved_interpretations_and_qualifications.json'),'limits':['Mechanical verification only; no semantic reread or runner replay executed.','Comparison effort does not accept candidate, authorize promotion, confer admission/eligibility or scholarly certification.','Inherited applicability updates earn zero core credit.','No active287/285inspection; frozen artifacts untouched.']}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print('complete',len(new),quotes)
