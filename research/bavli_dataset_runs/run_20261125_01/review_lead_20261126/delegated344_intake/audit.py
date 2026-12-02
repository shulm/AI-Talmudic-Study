import json,hashlib,collections,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/arakhin_cycle3_independent_comparison_20261202');P=Path('F:/Sefaria_QA/readiness_20261202/L03_arakhin/cycle3_candidate_v2');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf8'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def objhash(x):return hashlib.sha256((json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
pin(D/'MANIFEST.json','51b771f75237df75cd52fa329bcad946fec31b9c4f43c65befdafbc0dc4f1aea');m=rd(D/'MANIFEST.json')
for f in m['files']:pin(D/f['path'],f['sha256']);assert (D/f['path']).stat().st_size==f['bytes']
for f in rd(D/'INPUT_PINS.json'):pin(f['path'],f['sha256']);assert Path(f['path']).stat().st_size==f['bytes']
pm=rd(P/'MANIFEST.json')
for n,h in pm['files'].items():pin(P/n,h)
assert len(pm['files'])==246
reader=rd(R/'delegated311_source/initial_reading.json');rm=rd(R/'delegated311_source/immutable_manifest.json')
for f in rm['files']:pin(f['path'],f['sha256'])
j=rd(R/'jobs/bavli_arakhin_next311.json');pin(j['source']['path'],j['source']['sha256']);raw=rd(j['source']['path']);texts={};refs={}
for i,page in enumerate(raw['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Arakhin',raw['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20];texts[sid]=t;refs[sid]=f'Arakhin {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
snap=rd(P/'CANDIDATE.json');prop=rd(P/'INITIAL_PROPOSAL.json');si={x['id']:x for x in snap['records']};ri={x['id']:x for x in reader['records']};pi={x['id']:x for x in prop['records']};pinv=rd(D/'PRODUCER_RECORD_INVENTORY.json');rinv=rd(D/'READER_RECORD_INVENTORY.json')
assert rinv==reader['records'] and len(rinv)==369
for x in pinv:assert all(si[x['id']][k]==val for k,val in x.items())
hashrecords=si
assert len(pinv)==267
cells=rd(D/'CELL_COMPARISON.json')['cells'];core=rd(D/'CORE_SCOPE.json');context=rd(D/'SOURCE_CONTEXT_COMPLETE.json');assert len(core)==20 and len(context)==45
for x in core+context:assert texts[x['id']]==x['text'] and refs[x['id']]==x['ref'] and hashlib.sha256(x['text'].encode()).hexdigest()==x['text_sha256']
coreids={x['id'] for x in core};corerefs={x['ref'] for x in core};layers={'structure','utterances','claims','positions','questions','attributions','edges','reconciliation'};rc={(x['segment_id'],x['layer']):x for x in reader['coverage']};sc={(x['segment_id'],x['layer']):x for x in snap['coverage']}
assert len(cells)==160 and {(x['segment_id'],x['layer']) for x in cells}=={(sid,l) for sid in coreids for l in layers}
zero=collections.Counter();mappedreader=set();mappedproducer=set()
for c in cells:
 key=(c['segment_id'],c['layer']);assert c['reader_cell']==rc[key] and c['producer_cell']==sc[key];assert c['reader_record_ids']==([] if c['layer']=='reconciliation' else rc[key]['record_ids']);assert objhash(c['producer_cell'])==c['producer_cell_sha256']
 assert set(c['producer_record_hashes'])==set(sc[key]['record_ids'])
 for rid,h in c['producer_record_hashes'].items():assert objhash(hashrecords[rid])==h
 assert c['independent_assessment'];mappedreader.update(c['reader_record_ids']);mappedproducer.update(c['producer_record_hashes'])
 for name,cell in [('reader',rc[key]),('producer',sc[key])]:
  if not cell['record_ids']:zero[name]+=1;assert cell['extraction_result']!='records_found'
mapping=rd(D/'CLAIM_MAPPING.json');expected={rid for rid,x in ri.items() if x['layer']=='claims' and any(e['segment_id'] in coreids for e in x['evidence'])};assert len(expected)==52 and {x['reader_record_id'] for x in mapping['mappings']}==expected
for x in mapping['mappings']:
 assert objhash(ri[x['reader_record_id']])==x['reader_record_sha256']
 for p in x['producer_records']:assert si[p['id']]['layer']==p['layer'] and objhash(hashrecords[p['id']])==p['sha256']
inherited=rd(D/'INHERITED_CELL_REVIEW.json');assert len(inherited)==6
for x in inherited:assert all(sc[(x['cell']['segment_id'],x['layer'])][k]==val for k,val in x['cell'].items())
quotes=collections.Counter()
for name,records in [('reader',rinv),('producer_inventory',pinv),('proposal',prop['records'])]:
 for rec in records:
  for e in rec['evidence']:assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote'];quotes[name]+=1
safe=rd(D/'PRODUCER_SAFE_REQUESTS.json');v=rd(D/'VERDICT.json');recon=rd(D/'READER_RECONCILIATION.json');quals=rd(D/'QUALIFICATIONS.json');integrity=rd(D/'INTEGRITY.json');pres=rd(P/'PRESERVATION.json');prior=rd(R/'delegated297_recheck/verdict.json');start=rd(D/'START.json')
assert v['verdict']==safe['verdict']=='REWORK_TARGETED' and safe['producer_safe'] and not safe['independent_reader_records_or_judgments_included']
req=safe['requests'][0];assert req['finding_id']=='A3-P1' and texts[req['segment_id']]==req['quote'];assert req['current_claim_cell']==sc[(req['segment_id'],'claims')] and req['current_position_cell']==sc[(req['segment_id'],'positions')]
for x in req['existing_original_records']:assert objhash(hashrecords[x['id']])==x['sha256']
assert recon['initial_unchanged'] and recon['original_reading_sha256']==sha(R/'delegated311_source/initial_reading.json')
basepath=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin/snapshots')/f"{v['base_snapshot_sha256']}.json";pin(basepath,v['base_snapshot_sha256']);base=rd(basepath);diff=[]
for old in base['records']:
 new=si[old['id']]
 if old!=new:
  diff.append(old['id']);assert {k for k in set(old)|set(new) if old.get(k)!=new.get(k)}=={'release_state'} and new['release_state']=='superseded'
assert diff==['ar.e3.b009.charity_structure']
failed=rd(P.parent/'cycle3_candidate_v1/INITIAL_PROPOSAL.json');assert len({x['id'] for x in failed['records']})<len(failed['records']);assert len(pi)==len(prop['records'])
chron={'comparison_start':start['started_at'],'comparison_finish':v['finished_at'],'reader_manifest_mtime':(R/'delegated311_source/immutable_manifest.json').stat().st_mtime,'producer_manifest_mtime':(P/'MANIFEST.json').stat().st_mtime};ts=datetime.datetime.fromisoformat(start['started_at']).timestamp();assert chron['reader_manifest_mtime']<ts and chron['producer_manifest_mtime']<ts
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']};assert len(union)==1461
for n in [268,272,290,293,306,314,324,332,339]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:
  tractate=next(t for t in sh if ref.startswith(t+' '));union.add((sh[tractate],ref))
assert len(union)==1641;rd(R/'COMPARISON_CREDIT_WITH_ZERO_FIELD_LIMIT_343.json');ov=sorted(x for x in corerefs if (sh['Arakhin'],x) in union);new=sorted(corerefs-set(ov))
out={'kind':'delegated344_original_external_comparison_technical_intake','status':'PASS_BOUNDED_COMPARISON_EFFORT_WITH_MAPPING_SCOPE_LIMIT','manifest_sha256':sha(D/'MANIFEST.json'),'producer_safe_sha256':sha(D/'PRODUCER_SAFE_REQUESTS.json'),'frozen_files':15,'producer_package_hashes_verified':246,'core_refs':sorted(corerefs),'cells':160,'core_reader_claim_mappings':52,'reader_inventory_records':369,'producer_inventory_records':267,'reader_ids_referenced_by_core_cells':len(mappedreader),'producer_ids_referenced_by_core_cells':len(mappedproducer),'mapping_scope_limit':'Dedicated semantic correspondence covers52core reader claims. Other reader layers are bound through160cell coverage IDs and general per-cell assessment, not an individually adjudicated all369record mapping. Context annotations are selective and earn no credit.','inherited_cell_checks':6,'context_inventory_count':45,'zero_cell_counts':dict(zero),'own_exact_quote_offsets':dict(quotes),'original_verdict':v,'producer_safe_request':safe,'reader_shared_omission':recon,'qualifications':quals,'prior297_verdict':prior,'preservation_receipt':pres,'own_base_preservation_check':{'base_records':len(base['records']),'only_release_state_change':diff,'failed_v1_duplicate_ids_confirmed':True},'chronology':chron,'provenance':'Coordinator reported comparator dispatch; root did not observe this dispatch. NONBLIND after freezes. Timestamps/declarations do not constitute full platform exposure telemetry.','native_replay_evidence':'External comparator reports12base+candidate replay and329source offsets. Intake does not rerun native engine or semantic review; own hash/offset counts separately recorded.','baseline_comparison_mapped':1641,'baseline_comparison_reported':1647,'historical_unmapped':6,'duplicate_comparison_coordinates':ov,'new_comparison_coordinates':new,'recommended_comparison_effort_credit':len(new),'recommended_mapped':1641+len(new),'recommended_reported':1647+len(new),'source_credit':0,'source_union_unchanged':2786,'context_credit':0,'credit_awarded_here':0,'promotion_authorized':False,'admission':False,'eligibility_change':False,'restrictions':['6b11repeated Hanina permission/fixed-amount reason gap remains producer rework in claims/positions/reconciliation.','Reader311 shared omission independently preserved; agreement does not validate absence.','Prior15repairs/6boundary updates/297qualifications and failedv1 preserved; no new credit for inherited checks.','No future repair comparison accessed; same coordinator comparator owns later recheck.']}
out['supplemental_reconciliation_id_limit']='All20reconciliation supplemental reader_record_ids are empty, while reader_cell.record_ids preserve full original membership. This is not a zero reader reconciliation pass.'
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
man={'kind':'immutable_delegated344_original_comparison_intake','files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}}
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(man,f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'audit':sha(O/'audit.json'),'new':len(new),'overlap':ov,'quotes':dict(quotes),'zeroes':dict(zero)}))
