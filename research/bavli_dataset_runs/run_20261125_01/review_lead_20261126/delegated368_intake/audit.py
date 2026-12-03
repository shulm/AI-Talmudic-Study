import json,hashlib,collections,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated362_comparison';P=Path('F:/Sefaria_QA/horayot_cycle6_20261202');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf8'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(D/'MANIFEST.json','e1f675d60da6af0ee2e466176a780ad15e42c9fb8b5557738b492ba3a480f596');m=rd(D/'MANIFEST.json')
for n,h in m['files'].items():pin(D/n,h)
integ=rd(D/'INTEGRITY.json')
for p,h in integ['pins'].items():pin(p,h)
for n in ['IMMUTABLE_MANIFEST_INITIAL.json','IMMUTABLE_MANIFEST_V2.json']:
 for f in rd(R/'delegated349_source'/n)['files']:pin(R/'delegated349_source'/f['file'],f['sha256'])
receipt=rd(P/'PREPARATION_RECEIPT.json')
for n,f in rd(P/'hash_manifest.json')['files'].items():pin(P/n,f['sha256'])
for n,h in rd(R/'delegated359_intake/MANIFEST.json').items():pin(R/'delegated359_intake'/n,h)
j=rd(R/'jobs/bavli_horayot_next349.json');pin(j['source']['path'],j['source']['sha256'])
for f in j['common_documents']:pin(f['path'],f['sha256'])
raw=rd(j['source']['path']);texts={};refs={}
for i,page in enumerate(raw['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Horayot',raw['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20];texts[sid]=t;refs[sid]=f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
initial=rd(R/'delegated349_source/INITIAL_READING.json');active=rd(R/'delegated349_source/ACTIVE_READING_V2.json');proposal=rd(P/'proposal.json');snapshot=rd(P/'candidate_snapshot.json');ai={x['id']:x for x in initial['records']};ri={x['id']:x for x in active['records']};pi={x['id']:x for x in proposal['records']};si={x['id']:x for x in snapshot['records']}
assert len(ri)==270 and len(pi)==315
for rid,rec in pi.items():assert all(si[rid][k]==v for k,v in rec.items())
recon=rd(D/'READER_RECONCILIATION.json');inventory=rd(D/'PRODUCER_INVENTORY.json');cells=rd(D/'CELL_COMPARISON.json')['cells'];v=rd(D/'VERDICT.json');repair=rd(D/'REPAIR_REQUESTS.json');scope=rd(D/'SOURCE_SCOPE.json')
assert recon['initial_records']==initial['records']
assert recon['initial_manifest_sha256']==sha(R/'delegated349_source/IMMUTABLE_MANIFEST_INITIAL.json') and recon['v2_manifest_sha256']==sha(R/'delegated349_source/IMMUTABLE_MANIFEST_V2.json')
assert {x['reader_id'] for x in recon['items']}==set(ri) and len(recon['items'])==270
for item in recon['items']:
 assert item['reader_record']==ri[item['reader_id']];assert item['producer_records']==[si[x] for x in item['producer_ids']]
assert recon['source_qc_corrections']==rd(R/'delegated349_source/SOURCE_QC_CORRECTIONS_V2.json')
assert len(inventory['records'])==315 and {x['record']['id'] for x in inventory['records']}==set(pi)
for x in inventory['records']:
 assert x['record']==pi[x['record']['id']];assert all(rid in ri for rid in x['source_correspondence']);assert x['disposition']
rc={(x['segment_id'],x['layer']):x for x in active['coverage']};pc={(x['segment_id'],x['layer']):x for x in proposal['coverage']};layers={'structure','utterances','questions','claims','attributions','positions','edges','reconciliation'}
assert len(cells)==160 and {(x['ref'],x['layer']) for x in cells}=={(ref,l) for ref in j['core_refs'] for l in layers}
zero=collections.Counter();zero_limit=[]
for c in cells:
 sid=c['reader_coverage']['segment_id'];key=(sid,c['layer']);assert refs[sid]==c['ref'] and c['source_text']==texts[sid];assert c['reader_coverage']==rc[key] and c['producer_coverage']==pc[key]
 assert c['producer_records']==[pi[x] for x in pc[key]['record_ids']];assert all(x in ri for x in c['source_mapping_ids'])
 for name,cv in [('reader',rc[key]),('producer',pc[key])]:
  if not cv['record_ids']:
   zero[name]+=1
   if not c['zero_disposition']:zero_limit.append({'ref':c['ref'],'layer':c['layer'],'side':name,'extraction_result':cv['extraction_result'],'limit':'Dedicated zero_disposition null; explicit zero retained in coverage, with general comparison observation only.'})
quotes=collections.Counter()
def walk(x,n):
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():assert texts[x['segment_id']][x['start_char']:x['end_char']]==x['quote'];quotes[n]+=1
  for val in x.values():walk(val,n)
 elif isinstance(x,list):
  for val in x:walk(val,n)
for name,obj in [('initial',initial),('active',active),('proposal',proposal),('reconciliation',recon),('inventory',inventory),('cells',cells)]:walk(obj,name)
for x in scope['core']+scope['context']:
 assert x['text']==texts[x['id']] and x['ref']==refs[x['id']];assert hashlib.sha256(x['text'].encode()).hexdigest()==x['text_sha256']
assert repair['requests']==v['blocking_findings'] and v['verdict']=='REPAIR_REQUIRED_CANDIDATE_ONLY'
qual=repair['mandatory_inherited_qualifications'];assert qual==v['mandatory_inherited_qualifications']==rd(P/'INHERITED_QUALIFICATION_INSTRUCTIONS.json')
finding=v['blocking_findings'][0];assert len(finding['record_ids'])==1
rec=pi[finding['record_ids'][0]];assert rec['content']==finding['current_content'] and rec['content']['composition']=='atomic'
assert finding['source_evidence'] in rec['evidence']
for k,n in [('source_exposure','EXPOSURE_INITIAL.json'),('pause','PAUSE_CHECKPOINT_INITIAL.json'),('resume','RESUME_CHECKPOINT.json')]:assert integ[k]==rd(R/'delegated349_source'/n)
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']};assert len(union)==1461
for n in [268,272,290,293,306,314,324,332,339,344,354]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:
  tractate=next(t for t in sh if ref.startswith(t+' '));union.add((sh[tractate],ref))
assert len(union)==1681;rd(R/'SOURCE_AND_COMPARISON_CREDIT_329.json');pending=rd(R/'delegated360_intake/audit.json')['new_comparison_coordinates'];assert len(pending)==20 and all(x.startswith('Megillah ') for x in pending)
overlap=[x for x in j['core_refs'] if (sh['Horayot'],x) in union];new=[x for x in j['core_refs'] if x not in overlap]
times={'reader_v2':rd(R/'delegated349_source/IMMUTABLE_MANIFEST_V2.json')['recorded_at_utc'],'prepare_mtime':(D/'prepare.py').stat().st_mtime,'producer_manifest_mtime':(P/'hash_manifest.json').stat().st_mtime,'comparison_manifest_mtime':(D/'MANIFEST.json').stat().st_mtime}
assert datetime.datetime.fromisoformat(times['reader_v2']).timestamp()<times['prepare_mtime'] and times['producer_manifest_mtime']<times['prepare_mtime']<times['comparison_manifest_mtime']
assert not zero_limit
out={'kind':'delegated368_original_comparison_technical_intake','status':'PASS_BOUNDED_COMPARISON_EFFORT_ORIGINAL_REPAIR_REQUIRED','manifest_sha256':sha(D/'MANIFEST.json'),'repair_sha256':sha(D/'REPAIR_REQUESTS.json'),'core_refs':j['core_refs'],'initial_reader_records':len(ai),'active_reader_records':270,'producer_inverse_inventory':315,'cells':160,'zero_counts':dict(zero),'all_zero_dispositions_present':True,'exact_quote_instances':dict(quotes),'original_verdict':v,'original_repair_request':repair,'reader_qc_corrections':recon['source_qc_corrections'],'chronology':times,'preauthorization_pause':integ['pause'],'prospective_resume':integ['resume'],'source_exposure':integ['source_exposure'],'baseline_mapped_comparison_union':1681,'historical_unmapped':6,'baseline_reported':1687,'duplicate_comparison_coordinates':overlap,'new_comparison_coordinates':new,'recommended_comparison_effort_credit':len(new),'pending360_disjoint_coordinates':pending,'recommended_mapped_before360':1681+len(new),'recommended_reported_before360':1687+len(new),'recommended_mapped_with360':1701+len(new),'recommended_reported_with360':1707+len(new),'source_credit':0,'context_credit':0,'credit_awarded_here':0,'admission':False,'promotion_authorized':False,'canonical_writes':0,'eligibility_change':False,'limits':['Own exact hash/quote/mapping/coverage/zero/chronology and comparison-dedup checks; no new semantic adjudication or native replay.','Original362composition-metadata REPAIR remains unchanged; future365recheck not accessed.','Original reader errors and43premature source reads/pause/prospective authorization preserved, never retroactively authorized.','Native17base+candidate replay remains delegated362 evidence.','Freeze timestamps support order but do not authenticate complete platform exposure telemetry.','All prior qualifications and362Urestrictions retained; mapping existence is not semantic equivalence.']}
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
manifest={'kind':'immutable_delegated368_comparison_intake','files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'audit':sha(O/'audit.json'),'new':len(new),'overlap':overlap,'zeroes':dict(zero)}))
