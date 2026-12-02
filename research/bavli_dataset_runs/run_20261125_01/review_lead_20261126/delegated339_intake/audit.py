import json,hashlib,collections,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=R/'delegated331_comparison';P=Path('F:/Sefaria_QA/horayot_cycle5_20261202');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf8'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(D/'MANIFEST.json','a95178505df96f57c6249c5a69201d84100dbb36f4fa982f5ce9a52bec74e11c');m=rd(D/'MANIFEST.json')
for n,h in m['files'].items():pin(D/n,h)
integ=rd(D/'INTEGRITY.json')
for p,h in integ['pins'].items():pin(p,h)
for n in ['immutable_manifest.json','immutable_manifest_v2.json']:
 for f in rd(R/'delegated319_source'/n)['files']:pin(f['path'],f['sha256'])
receipt=rd(P/'PREPARATION_RECEIPT.json')
for n,h in receipt['files'].items():pin(P/n,h)
j=rd(R/'jobs/bavli_horayot_next319.json');pin(j['source']['path'],j['source']['sha256'])
for f in j['common_documents']:pin(f['path'],f['sha256'])
raw=rd(j['source']['path']);texts={};refs={}
for i,page in enumerate(raw['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Horayot',raw['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20];texts[sid]=t;refs[sid]=f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
initial=rd(R/'delegated319_source/initial_reading.json');active=rd(R/'delegated319_source/source_only_reading_v2.json');proposal=rd(P/'proposal.json');snapshot=rd(P/'candidate_snapshot.json');ai={x['id']:x for x in initial['records']};ri={x['id']:x for x in active['records']};pi={x['id']:x for x in proposal['records']};si={x['id']:x for x in snapshot['records']}
assert (len(ai),len(ri),len(pi))==(216,220,316)
for rid,rec in pi.items():assert all(si[rid][k]==v for k,v in rec.items())
recon=rd(D/'READER_RECONCILIATION.json');inventory=rd(D/'PRODUCER_INVENTORY.json');cells=rd(D/'CELL_COMPARISON.json')['cells'];v=rd(D/'VERDICT.json');repair=rd(D/'REPAIR_REQUESTS.json');scope=rd(D/'SOURCE_SCOPE.json')
assert recon['initial_records']==initial['records'] and recon['initial_reading_sha256']==sha(R/'delegated319_source/initial_reading.json') and recon['v2_sha256']==sha(R/'delegated319_source/source_only_reading_v2.json')
assert {x['reader_id'] for x in recon['items']}==set(ri) and len(recon['items'])==220
for item in recon['items']:
 assert item['reader_record']==ri[item['reader_id']];assert item['producer_records']==[pi[x] for x in item['producer_ids']]
for x in recon['supersessions']:
 a=x['initial_record'];b=x['replacement_record'];assert a==ai[a['id']] and b==ri[b['id']] and b['supersedes']==a['id']
assert len(recon['supersessions'])==6 and len(recon['new_v2_records'])==4
for x in recon['new_v2_records']:assert x==ri[x['id']] and x['id'] not in ai
assert len(inventory['records'])==316 and {x['record']['id'] for x in inventory['records']}==set(pi)
for x in inventory['records']:
 assert x['record']==pi[x['record']['id']];assert all(rid in ri for rid in x['source_correspondence']);assert x['disposition']
rc={(x['segment_id'],x['layer']):x for x in active['coverage']};pc={(x['segment_id'],x['layer']):x for x in proposal['coverage']};layers={'structure','utterances','questions','claims','attributions','positions','edges','reconciliation'}
assert len(cells)==160 and {(x['ref'],x['layer']) for x in cells}=={(ref,l) for ref in j['core_refs'] for l in layers}
zero=collections.Counter();zero_limit=[]
for c in cells:
 sid=c['reader_coverage']['segment_id'];key=(sid,c['layer']);assert refs[sid]==c['ref'] and c['source_text']==texts[sid];assert c['reader_coverage']==rc[key] and c['producer_coverage']==pc[key]
 assert c['producer_records']==[pi[x] for x in pc[key]['record_ids']];assert all(x in ri for x in c['mapped_source_items'])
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
qual=repair['mandatory_inherited_qualifications'];q287=rd(P/'INHERITED_REVIEW287_QUALIFICATIONS.json');q305=rd(P/'INHERITED_REVIEW305_QUALIFICATIONS.json');assert qual=={'287':q287,'305':q305};assert len(q287['producer_safe_qualifications'])+len(q305['mandatory_qualifications'])==6
finding=v['blocking_findings'][0];assert len(finding['record_ids'])==4
for rid in finding['record_ids']:
 assert pi[rid]['evidence'][0]['start_char']==35 and pi[rid]['evidence'][0]['end_char']==46
for key in ['incorrect_evidence','correct_evidence','preferred_context_evidence']:
 e=finding[key];assert texts[finding['segment_id']][e['start_char']:e['end_char']]==e['quote']
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']};assert len(union)==1461
for n in [268,272,290,293,306,314,324]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:
  tractate=next(t for t in sh if ref.startswith(t+' '));union.add((sh[tractate],ref))
assert len(union)==1601;rd(R/'SOURCE_AND_COMPARISON_CREDIT_329.json');pending=rd(R/'delegated332_intake/audit.json')['new_comparison_coordinates'];assert len(pending)==20 and all(x.startswith('Megillah ') for x in pending)
overlap=[x for x in j['core_refs'] if (sh['Horayot'],x) in union];new=[x for x in j['core_refs'] if x not in overlap]
times={'reader_original_manifest_mtime':(R/'delegated319_source/immutable_manifest.json').stat().st_mtime,'reader_v2_manifest_mtime':(R/'delegated319_source/immutable_manifest_v2.json').stat().st_mtime,'producer_receipt_frozen_at':receipt['frozen_at'],'comparison_prepare_mtime':(D/'prepare.py').stat().st_mtime,'comparison_manifest_mtime':(D/'MANIFEST.json').stat().st_mtime}
assert times['reader_original_manifest_mtime']<=times['reader_v2_manifest_mtime']<times['comparison_prepare_mtime']<times['comparison_manifest_mtime'];assert datetime.datetime.fromisoformat(receipt['frozen_at']).timestamp()<times['comparison_prepare_mtime']
out={'kind':'delegated339_technical_comparison_intake','status':'PASS_COMPARISON_EFFORT_INTAKE_ORIGINAL_CANDIDATE_REMAINS_BLOCKED','frozen_manifest_sha256':sha(D/'MANIFEST.json'),'repair_requests_sha256':sha(D/'REPAIR_REQUESTS.json'),'core_refs':j['core_refs'],'active_reader_records':220,'initial_reader_records':216,'explicit_supersessions':6,'new_reader_records':4,'inverse_producer_inventory':316,'cells':160,'zero_cell_counts':dict(zero),'exact_quote_occurrences':dict(quotes),'original_verdict':v,'inherited_six_qualifications':qual,'freeze_ordering':times,'freeze_ordering_limit':'Pinned files and local timestamps support freeze ordering; receipt timestamp and exposure declaration are not complete platform telemetry.','baseline_mapped_comparison_union':1601,'historical_unmapped_comparison_credits':6,'baseline_reported_comparison_total':1607,'duplicate_comparison_coordinates':overlap,'new_comparison_coordinates':new,'recommended_comparison_effort_credit':len(new),'recommended_mapped_before_pending332':1601+len(new),'recommended_reported_before_pending332':1607+len(new),'pending332_disjoint_comparison_coordinates':pending,'recommended_mapped_if332_accepted':1621+len(new),'recommended_reported_if332_accepted':1627+len(new),'source_credit':0,'context_credit':0,'credit_awarded_here':0,'admission':False,'eligibility_change':False,'candidate_promotion_authorized':False,'own_vs_delegated':'Own hashes, exact quote equality, record/cell/inverse bindings, corrections, qualifications and comparison-coordinate accounting. Native17proposal replay and scholarly judgments remain delegated331 evidence; no semantic rerun or native replay performed.','limits':['Literal quote and native PASS do not resolve wrong repeated occurrence in four records.','Original REPAIR_REQUIRED retained; repairrecheck338 not accessed or incorporated.','No source-coordinate dedup substituted for comparison dedup.','No exact typed semantic equivalence inferred from mapping existence.']}
out['zero_disposition_limitations']=zero_limit
for p,h in pins.items():assert sha(p)==h
for name,obj in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
manifest={'kind':'immutable_delegated339_technical_comparison_intake','files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'audit':sha(O/'audit.json'),'new':len(new),'overlap':overlap,'zeroes':dict(zero)}))
