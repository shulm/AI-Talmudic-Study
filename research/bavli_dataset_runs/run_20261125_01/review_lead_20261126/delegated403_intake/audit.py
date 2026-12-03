import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated391_comparison';P=Path('F:/Sefaria_QA/horayot_cycle7_20261203');S=R/'delegated380_source';pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(D/'MANIFEST.json','a7698c798c5f295ff98a95e101b8258ca6a8064bd00f2b46f732443e7bf100e8')
for n,h in rd(D/'MANIFEST.json').items():pin(D/n,h)
integ=rd(D/'INTEGRITY.json')
for p,h in integ['pins'].items():pin(p,h)
for n in ['FREEZE.json','FREEZE_ADDENDUM_01.json']:
 for x in rd(S/n)['artifacts']:pin(S/x['path'],x['sha256'])
for n,h in rd(R/'delegated389_intake/MANIFEST.json')['files'].items():pin(R/'delegated389_intake'/n,h)
for n,h in rd(P/'hash_manifest.json').items():pin(P/n,h if isinstance(h,str) else h['sha256'])
j=rd(R/'jobs/bavli_horayot_next380.json');pin(j['source']['path'],j['source']['sha256'])
for f in j['common_documents']:pin(f['path'],f['sha256'])
raw=rd(j['source']['path']);texts={};refs={}
for i,page in enumerate(raw['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Horayot|{raw["versionTitle"]}|{i}|{k}'.encode()).hexdigest()[:20];texts[sid]=t;refs[sid]=f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
b=rd(S/'initial_reading.json');a=rd(S/'reading_addendum_01.json');p=rd(P/'proposal.json');snap=rd(P/'candidate_snapshot.json');ri={x['id']:x for x in a['records']};pi={x['id']:x for x in p['records']};si={x['id']:x for x in snap['records']};assert len(ri)==364 and len(pi)==355
for rid,r in pi.items():assert all(si[rid][k]==v for k,v in r.items())
recon=rd(D/'READER_RECONCILIATION.json');inventory=rd(D/'PRODUCER_INVENTORY.json');cells=rd(D/'CELL_COMPARISON.json');history=rd(D/'SOURCE_HISTORY.json');scope=rd(D/'SOURCE_SCOPE.json');obs=rd(D/'OBSERVATION_REVIEW.json');verdict=rd(D/'VERDICT.json');repair=rd(D/'REPAIR_REQUESTS.json');qual=rd(D/'QUALIFICATIONS.json')
assert len(recon['core'])==363 and len(recon['context_only_zero_credit'])==1
items=recon['core']+recon['context_only_zero_credit'];assert len(items)==364 and {x['reader_record']['id'] for x in items}==set(ri)
for x in items:
 assert x['reader_record']==ri[x['reader_record']['id']]
 for y in x['producer_records']:assert y==pi[y['id']]
 assert x['disposition']
assert len(inventory)==355 and {x['producer_record']['id'] for x in inventory}==set(pi)
for x in inventory:assert x['producer_record']==pi[x['producer_record']['id']] and set(x['source_reader_correspondences'])<=set(ri) and x['disposition']
assert history['initial_records']==b['records'] and history['active_records']==a['records'] and history['initial_coverage']==b['coverage'] and history['active_coverage']==a['coverage']
assert history['self_correction']==rd(S/'addendum_01_validation.json') and history['exposure']==rd(S/'exposure_declaration.json')
rc={(c['segment_id'],c['layer']):c for c in a['coverage']};pc={(c['segment_id'],c['layer']):c for c in p['coverage']};layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'}
assert len(cells)==160 and {(c['ref'],c['layer']) for c in cells}=={(ref,l) for ref in j['core_refs'] for l in layers};zero=collections.Counter()
for c in cells:
 key=(c['segment_id'],c['layer']);assert c['reader']==rc[key] and c['producer']==pc[key] and c['source_text']==texts[key[0]] and c['ref']==refs[key[0]];assert set(c['mapping_ids'])<=set(ri)
 for side,cv in [('reader',rc[key]),('producer',pc[key])]:
  if not cv['record_ids']:zero[side]+=1;assert c['zero_disposition'] and c['zero_disposition']!='NOT_A_ZERO_CELL'
assert obs['original_observations']==rd(P/'source_pass_observations.json')
for ob in obs['original_observations']:
 assert refs[ob['segment_id']]==ob['ref'];assert len(ob['passes'])==8
 for pa in ob['passes']:
  cv=pc[(ob['segment_id'],pa['layer'])];assert pa['record_ids']==cv['record_ids'] and pa['result']==cv['extraction_result']
  assert all(q in texts[ob['segment_id']] for q in pa['evidence_quotes'])
quotes=collections.Counter()
def walk(x,n):
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():assert texts[x['segment_id']][x['start_char']:x['end_char']]==x['quote'];quotes[n]+=1
  for val in x.values():walk(val,n)
 elif isinstance(x,list):
  for val in x:walk(val,n)
for n,x in [('initial',b),('active',a),('producer',p),('reader_mapping',recon),('producer_inventory',inventory),('repair',repair),('observations',obs)]:walk(x,n)
for x in scope['core']+scope['context']:assert x['text']==texts[x['id']] and x['ref']==refs[x['id']] and hashlib.sha256(x['text'].encode()).hexdigest()==x['text_sha256']
assert verdict['status']=='REPAIR_REQUIRED' and verdict['blocking_safe_requests_sha256']==sha(D/'REPAIR_REQUESTS.json')
assert len(repair['requests'])==5 and repair['mandatory_inherited_qualifications']==qual['inherited']==rd(P/'INHERITED_QUALIFICATIONS.json');assert {x['id'] for x in qual['current']}=={f'391-U{i}' for i in range(1,7)}
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(union)==1761;root=rd(R/'COMPARISON_EFFORT_INTAKES_396.json');assert root['comparison_after_mapped']==1761
overlap=[r for r in j['core_refs'] if (sh['Horayot'],r) in union];new=[r for r in j['core_refs'] if r not in overlap]
times={'source_addendum_freeze':(S/'FREEZE_ADDENDUM_01.json').stat().st_mtime,'producer_freeze':(P/'hash_manifest.json').stat().st_mtime,'comparison_prepare':(D/'prepare.py').stat().st_mtime,'comparison_freeze':(D/'MANIFEST.json').stat().st_mtime};assert max(times['source_addendum_freeze'],times['producer_freeze'])<times['comparison_prepare']<times['comparison_freeze']
out=dict(kind='delegated403_original_comparison_technical_intake',status='PASS_BOUNDED_COMPARISON_EFFORT_ORIGINAL_REPAIR_REQUIRED',core_refs=j['core_refs'],reader_records=364,reader_core_maps=363,reader_context_maps=1,producer_inverse_records=355,cells=160,zero_counts=dict(zero),all_zero_dispositions_present=True,exact_quote_instances=dict(quotes),observation_rows=20,observation_layer_bindings=160,original_verdict=verdict,original_safe_repair=repair,all_qualifications=qual,source_history=history,prefreeze_producer_failure=rd(P/'BUILD_FAILURE_001.json'),chronology=times,baseline_mapped_comparison_union=1761,historical_unmapped=6,baseline_reported=1767,duplicate_comparison_coordinates=overlap,new_comparison_coordinates=new,recommended_comparison_effort_credit=len(new),recommended_mapped_comparison_union=1761+len(new),recommended_reported_comparison_union=1767+len(new),source_total_unchanged=2906,source_credit=0,context_credit=0,credit_awarded_here=0,admission=False,eligibility_change=False,promotion_authorized=False,canonical_writes=0,limits=['Own exact pins/source slices/record maps/inverse inventory/all160cells/zero dispositions/observation bindings/source history/chronology and comparison dedup; not fresh semantic adjudication.','18-base+candidate native replay remains delegated391 evidence; not repeated by403.','Original391R1-R5 repair-required stays visible and separate from later400 repair;400 not inspected.','All inherited restrictions and391U1-U6 retained; mapping presence is not semantic equivalence or blind agreement.','Filesystem timestamps support ordering but do not authenticate full access telemetry.'])
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(dict(files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}),f,indent=2);f.write('\n')
print(json.dumps(dict(manifest=sha(O/'MANIFEST.json'),audit=sha(O/'audit.json'),new=len(new),overlap=overlap,zeroes=dict(zero))))
