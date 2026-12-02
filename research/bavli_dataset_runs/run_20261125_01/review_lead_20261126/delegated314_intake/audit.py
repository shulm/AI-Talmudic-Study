import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated305_comparison';P=Path('F:/Sefaria_QA/horayot_cycle4_20261202');pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
canon=lambda r:hh((json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode())
pin(D/'MANIFEST.json','608e6bd390556d5bfb343e60ae4a84093478f52e9f685ee614bc6d9b385db131');m=rd(D/'MANIFEST.json')
for p,h in m['files'].items():pin(D/p,h)
i=rd(D/'INTEGRITY.json')
for p,h in i['pins'].items():pin(p,h)
S=R/'delegated300_source'
for name in ['horayot300_initial_manifest.json','horayot300_q1_manifest.json']:
 for x in rd(S/name)['files']:pin(x['path'],x['sha256'])
pin(R/'delegated304_intake/immutable_manifest.json','21cdf08dc1773660085da1164a36016c84486e74f9bfec23f7c8ccd38d0238cc')
initial=rd(S/'horayot300_initial_reading.json');q=rd(S/'horayot300_reading_q1.json');patch=rd(S/'horayot300_additive_q1.json');rr={x['id']:x for x in q['records']};orig={x['id']:x for x in initial['records']};repl=[x for x in q['records'] if x.get('supersedes')];assert len(repl)==17
prop=rd(P/'proposal.json');cand=rd(P/'candidate_snapshot.json');pp={x['id']:x for x in prop['records']};pr={x['id']:x for x in cand['records']};assert len(pp)==330
for k,r in pp.items():assert all(pr[k].get(f)==v for f,v in r.items())
j=rd(R/'jobs/bavli_horayot_next300.json');pin(j['source']['path'],j['source']['sha256']);src=rd(j['source']['path']);raw=src['text'];sid={}
for pi,page in enumerate(raw):
 for si,text in enumerate(page):sid['seg_'+hh('|'.join(['Horayot',src['versionTitle'],str(pi),str(si)]).encode())[:20]]=(f'Horayot {pi//2+1}{"a" if pi%2==0 else "b"}:{si+1}',text)
quotes=0
for r in initial['records']+q['records']+prop['records']:
 for e in r['evidence']:assert sid[e['segment_id']][1][e['start_char']:e['end_char']]==e['quote'];quotes+=1
cells=rd(D/'CELL_COMPARISON.json')['cells'];layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(cells)==160 and {(x['ref'],x['layer']) for x in cells}=={(r,l) for r in j['core_refs'] for l in layers};zeros=[]
for c in cells:
 for side,key,coverage,records in [('reader','reader_active_coverage',q['coverage'],rr),('producer','producer_coverage',cand['coverage'],pr)]:
  cv=c[key];assert any(all(z.get(f)==v for f,v in cv.items()) for z in coverage);assert sid[cv['segment_id']][0]==c['ref'];assert all(k in records for k in cv['record_ids'])
  if not cv['record_ids']:assert cv['rationale'] and c['comparison_observation'] and c['disposition'];zeros.append([c['ref'],c['layer'],side,cv['rationale'],c['comparison_observation']])
 assert hh(c['source_text'].encode())==c['source_sha256'] and c['source_text']==sid[c['producer_coverage']['segment_id']][1]
 assert set(c['producer_record_hashes'])==set(c['producer_coverage']['record_ids'])
 for k,h in c['producer_record_hashes'].items():assert canon(pp[k])==h
recon=rd(D/'READER_RECONCILIATION.json');assert len(recon['items'])==264 and {x['reader_id'] for x in recon['items']}==set(rr)
for x in recon['items']:assert x['reader_record']==rr[x['reader_id']] and all(k in pr for k in x['producer_same_cell_inventory']) and x['disposition']
assert len(recon['superseded_initial_records'])==17 and all(z==orig[z['id']] for z in recon['superseded_initial_records'])
assert recon['q1_changes']==patch
for r in repl:assert r['supersedes'] in orig
assert recon['initial_reading_sha256']==pins[str(S/'horayot300_initial_reading.json')] and recon['q1_reading_sha256']==pins[str(S/'horayot300_reading_q1.json')]
v=rd(D/'VERDICT.json');assert v['verdict']=='ACCEPT_WITH_QUALIFICATIONS_CANDIDATE_ONLY'
inherited=rd(P/'INHERITED_REVIEW287_QUALIFICATIONS.json');assert {x['id'] for x in inherited['producer_safe_qualifications']}=={'287-U1','287-U2','287-U3'};assert {x['id'] for x in v['qualifications']}=={'305-U1','305-U2','305-U3'}
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],r) for t in old['tractates'] for r in t['comparison_refs']};assert len(ledger)==1461
for name in ['delegated268_intake','delegated272_intake','delegated290_intake','delegated293_intake','delegated306_intake']:
 a=rd(R/name/'audit.json')
 for ref in a['new_comparison_coordinates']:ledger.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
assert len(ledger)==1561;overlap=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in overlap];plan=next(t for t in old['tractates'] if t['tractate']=='Horayot');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);prob=[r for r in j['core_refs'] if r in plan['probability_refs']];end=[r for r in j['core_refs'] if r in plan['endpoint_refs']]
out={'kind':'delegated314_frozen305_technical_intake','status':'PASS_MECHANICAL_QUALIFICATIONS_PRESERVED','core_refs':j['core_refs'],'cells':160,'reader_items':264,'q1_replacements':17,'producer_records':330,'quote_offsets_checked':quotes,'zero_dispositions':zeros,'duplicate_comparison_coordinates':overlap,'new_comparison_coordinates':new,'baseline_mapped_union':1561,'recommended_comparison_increment':len(new),'recommended_mapped_union':1561+len(new),'recommended_reported_total':1567+len(new),'source_credit':0,'source_union_unchanged':2695,'context_credit':0,'probability_membership_refs':prob,'endpoint_membership_refs':end,'outside_original_plan_refs':sorted(set(j['core_refs'])-set(plan['probability_refs'])-set(plan['endpoint_refs'])),'verdict_preserved':v,'inherited287_qualifications_preserved':inherited,'limits':['No semantic reread or runner replay executed; omission claims remain comparator305judgments.','Candidate-only qualification is not unrestricted gold, admission, eligibility or scholarly certification.','Context0credit; targeted selection is not a new probability draw.','No active311inspection; frozen originals preserved.']}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print('new',len(new),'quotes',quotes,'prob',len(prob),'end',len(end))
