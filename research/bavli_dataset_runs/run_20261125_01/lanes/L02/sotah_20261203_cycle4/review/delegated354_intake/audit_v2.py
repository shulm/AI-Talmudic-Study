import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated351_comparison';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
for n,h in [('HASH_MANIFEST.json','d0c8b8c6532ac54b75ff1c4aa1f35169428ea7e00c55e52a14ac662921f588fe'),('VERDICT.json','29e02fcb4b37f38938417f04ef70ffabaa9bf5729e91bc570332caaf178b4fc8'),('TARGETED_REPAIR_REQUESTS.json','82efe4f324fda848bf20691faaf270658ef203d366c7a491e7db53cb2b97f9c7')]:pin(D/n,h)
for f,h in rd(D/'HASH_MANIFEST.json')['files'].items():pin(D/f,h)
pre=rd(D/'presemantic_validation.json')
mutable_lock=[]
for f,h in pre['pins'].items():
 if Path(f).name=='.lock':mutable_lock.append({'path':f,'historical_sha256':h,'current_sha256':H(Path(f).read_bytes()),'classification':'mutable runtime lock; not frozen semantic artifact'})
 else:pin(f,h)
v=rd(D/'VERDICT.json');safe=rd(D/'TARGETED_REPAIR_REQUESTS.json');assert safe['findings']==v['findings'];reader=rd(R/'delegated327_source/initial_reading.json');rr={x['id']:x for x in reader['records']};proposal=rd(next(p for p in pre['pins'] if p.endswith('candidate_epoch4.json')));candidate=rd(next(p for p in pre['pins'] if p.endswith('predicted_snapshot.json')));base=rd(next(p for p in pre['pins'] if p.endswith('dd0882d98b12fd664931943d42991dd71a64ebd6c4627e428356cf514b39f32a.json')));pr={x['id']:x for x in candidate['records']};new={x['id'] for x in proposal['records']};assert len(new)==228 and len(rr)==259 and len(base['records'])==1627
for x in base['records']:assert pr[x['id']]==x
src=rd(next(p for p in pre['pins'] if 'Wikisource Talmud Bavli.json' in p));inventory=rd(next(p for p in pre['pins'] if p.endswith('source_inventory.json')));ss={x['id']:x for x in inventory};quotes=0
for sid,x in ss.items():
 pi,si=x['source_index'];assert src['text'][pi][si]==x['text'];assert x['text_sha256']==H(x['text'].encode());assert sid=='seg_'+H(f"Sotah|{src['versionTitle']}|{pi}|{si}".encode())[:20]
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'segment_id','quote','start_char','end_char'}<=x.keys():assert ss[x['segment_id']]['text'][x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
rm=rd(D/'ALL_READER_RECORD_MAPPING.json');pm=rd(D/'ALL_PRODUCER_RECORD_MAPPING.json');cm=rd(D/'CLAIM_MAPPING.json');cells=rd(D/'ALL160_CELL_REVIEW.json');inputs=rd(D/'comparison_inputs.json');obs=rd(next(p for p in pre['pins'] if p.endswith('exact_cell_observations.json')))
for x in [rm,pm,cm,cells,inputs,obs,v]:walk(x)
assert {x['reader_id'] for x in rm}==set(rr) and len(rm)==259
for x in rm:
 assert x['layer']==rr[x['reader_id']]['layer'] and x['evidence']==rr[x['reader_id']]['evidence'] and x['disposition']
 for k in x['producer_ids']:assert k in pr
assert len(pm)==236 and {x['id'] for x in pm if x['new_record']}==new
for x in pm:
 assert x['content']==pr[x['id']]['content'] and x['evidence']==pr[x['id']]['evidence'] and x['layer']==pr[x['id']]['layer']
 for k in x['reader_correspondences']:assert k in rr
assert {x['reader_id'] for x in cm}=={k for k,r in rr.items() if r['layer']=='claims'}
for x in cm:
 assert x['evidence']==rr[x['reader_id']]['evidence'] and x['disposition']
 for k in x['producer_ids']:assert k in pr
pc={(x['segment_id'],x['layer']):x for x in proposal['coverage']};rc={(x['segment_id'],x['layer']):x for x in reader['coverage']};assert len(cells)==160 and len(pc)==160;seen=set();zero=[]
for x in cells:
 key=(x['segment_id'],x['layer']);assert key not in seen;seen.add(key);c=pc[key];assert set(x['producer_record_ids'])==set(c['record_ids']);assert set(x['new_record_ids'])==set(c['record_ids'])&new;assert set(x['reused_record_ids'])==set(c['record_ids'])-new;assert x['zero_records']==(not c['record_ids']);assert x['disposition'] and x['verdict'];assert set(x['reader_record_ids'])==set(rc[key]['record_ids'])
 if x['zero_records']:zero.append(x);assert c['rationale']
assert len(zero)==16
for x in inputs:
 assert x['source']==ss[x['source']['id']]
 for z in x['reader_records']:assert z==rr[z['id']]
 for z in x['producer_records']:assert z==pr[z['id']]
assert len(obs['cells'])==160
assert {(x['segment_id'],x['layer']) for x in obs['cells']}==set(pc)
for x in obs['cells']:
 c=pc[x['segment_id'],x['layer']];assert set(x['produced_record_ids'])==set(c['record_ids']) and x['observed_result']==c['extraction_result'] and x['observation'];assert x['source_text_sha256']==ss[x['segment_id']]['text_sha256']
 for f in x['findings']:assert f['content']==pr[f['record_id']]['content'] and f['evidence']==[e for e in pr[f['record_id']]['evidence'] if e['segment_id']==x['segment_id']]
erratum=rd(R/'SOURCE_CREDIT_AND_READ_COUNT_ERRATUM_337.json')
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']};assert len(union)==1461
for n in [268,272,290,293,306,314,324,332,339,344]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[ref.split(' ')[0]],ref))
assert len(union)==1661;core=v['scope_refs'];dups=[ref for ref in core if (sh['Sotah'],ref) in union];fresh=[ref for ref in core if ref not in dups];plan=next(t for t in ledger['tractates'] if t['tractate']=='Sotah');root=rd(R/'BOUNDED_COMPARISON_CREDIT_348.json');assert root['comparison_mapped_after']==len(union)
a={'mutable_runtime_lock':mutable_lock,'kind':'delegated354_nonblind_comparison_technical_intake','status':'PASS_BOUNDED_COMPARISON_EFFORT_REWORK_PRESERVED','core_refs':core,'new_comparison_coordinates':fresh,'duplicate_comparison_coordinates':dups,'recommended_comparison_effort_credit':len(fresh),'baseline_mapped_comparison_union':1661,'recommended_mapped':1661+len(fresh),'recommended_reported':1667+len(fresh),'source_credit':0,'source_union_unchanged':2786,'reader_mappings':259,'producer_new':228,'producer_reused':8,'unchanged_base_records':1627,'cells':160,'explicit_zero_cells':zero,'quote_occurrences_checked':quotes,'original_verdict':v,'read_count_erratum':erratum,'observation_bindings':160,'producer_safe_request':safe,'probability_membership_refs':sorted(set(core)&set(plan['probability_refs'])),'endpoint_membership_refs':sorted(set(core)&set(plan['endpoint_refs'])),'outside_plan_refs':sorted(set(core)-set(plan['probability_refs'])-set(plan['endpoint_refs'])),'limits':['Mechanical mapping/quote/inventory checks are not fresh semantic reread or native replay; replay attributed to351 comparator.','259 record mappings are same-layer source-cell correspondences, not individually established semantic identities;62 claims separately mapped.','Source read-count erratum46=20core+26context preserves original47/27 reporting error; no new reading.','Prior301/310 qualifications and1627base records preserved.','Keep anonymous narrative voice distinct from reported Sheshet authority/Amram reporter for c18/c19 rationale and introduced c20-c24 Mishnah proof.','No admission, promotion, eligibility expansion or credit awarded here.']}
(O/'audit_v2.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES_v2.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(len(fresh),dups,quotes)
