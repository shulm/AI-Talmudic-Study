import pathlib,json,hashlib,datetime,copy
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');R=B/'wave_20261206_block01_source';D=R/'post_comparison_repair_002';C=B/'wave_20261206_block01_compare';OUT=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def need(x,s):
 if not x:raise AssertionError(s)
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
pins={'MANIFEST.json':'a5242a050d1f980354c7f0a43afe5d316f584658e1fee0e976b3b4bb3780d9d6','CORRECTED_OMISSION_INVENTORY.json':'60ad1f7d7129ff150fc0e729f0fb9a8cce911ca28547df9cb702ff984339dd48','EXACT_11_ID_MAPPING.json':'2895ca93b7be10fb56489ad0ddfd9213e1f9d36fe71c285915624efdf7ffdfce','VALIDATION.json':'e2e855581c1d08d5c7b449297c502697c38b0bed794b4e54f19bb202142df502'}
for n,h in pins.items():need(sha(D/n)==h,n)
manifest=read(D/'MANIFEST.json')
for n,h in manifest['files'].items():need(sha(D/n)==h,n)
for path,h in manifest['preserved_files'].items():need(sha(path)==h,path)
for folder,name in [(C,'FREEZE_MANIFEST.json'),(C/'post_reader_repair_recheck_001','MANIFEST.json')]:
 for n,h in read(folder/name)['files'].items():need(sha(folder/n)==h,'prior comparison '+n)
typedpath=R/'post_comparison_repair_001/CORRECTED_STANDALONE.json';need(sha(typedpath)=='896d2c05b0102995674a67e8f0f393917ecc7c20e9b2a2bea1836af8085f0f83','typed unchanged');typed=read(typedpath);records={r['id']:r for r in typed['records']}
old=read(R/'post_comparison_repair_001/CORRECTED_OMISSION_INVENTORY.json');new=read(D/'CORRECTED_OMISSION_INVENTORY.json');mapping=read(D/'EXACT_11_ID_MAPPING.json')['mapping'];res=read(C/'post_reader_repair_recheck_001/RESIDUAL_OMISSION_ID_REPAIRS.json')['findings'];need(len(mapping)==len(res)==11,'11 replacements')
need({(x['ref'],x['old'],x['active']) for x in mapping}=={(x['ref'],x['stale_id'],x['active_successor']) for x in res},'exact residual match')
lineage={r['supersedes']:r['id'] for f in [R/'CORRECTION_001.json',R/'post_comparison_repair_001/TYPED_CORRECTION.json'] for r in read(f)['records'] if 'supersedes' in r}
for m in mapping:
 chain=[m['old']]
 while chain[-1] in lineage:chain.append(lineage[chain[-1]])
 need(chain==m['lineage'] and chain[-1]==m['active'],'lineage')
expected=copy.deepcopy(old);lookup={x['old']:x['active'] for x in mapping};changes=0
for row in expected['core']:
 changes+=sum(i in lookup for i in row['retained_record_ids']);row['retained_record_ids']=[lookup.get(i,i) for i in row['retained_record_ids']]
need(changes==11 and expected==new,'only11IDdelta; all prose metadata unchanged')
core={c['segment_id'] for c in typed['coverage']};need(len(new['core'])==20 and {x['segment_id'] for x in new['core']}==core,'20 inventories')
inventory=[]
for row in new['core']:
 sid=row['segment_id'];ids=row['retained_record_ids'];need(len(ids)==len(set(ids)),'no duplicates');need(all(i in records for i in ids),'all active');need(all(any(e['segment_id']==sid for e in records[i]['evidence']) for i in ids),'source relevance')
 expectedids={r['id'] for r in records.values() if any(e['segment_id']==sid for e in r['evidence'])};need(set(ids)==expectedids,'complete segment inventory')
 inventory.append(dict(ref=row['ref'],segment_id=sid,active_record_ids=ids,all_active=True,all_source_segment_relevant=True,complete_for_segment=True,prose_unchanged=True))
producer=B/'wave_20261206_block01_producer/candidate_snapshot.json';need(sha(producer)=='479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd','producer unchanged')
save('EXACT_INVENTORY_CHECKS.json',dict(actual_start_utc=start,actual_completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins=pins,exact_replacements=mapping,all20_inventories=inventory,typed_sha256=sha(typedpath),only11_id_replacements=True,all_prose_metadata_unchanged=True,typed_records_coverage_tails_unchanged=True,preserved_reader_files=len(manifest['preserved_files']),original_and_negative_comparison_freezes_preserved=True))
save('FINAL_BOUNDED_VERDICT.json',dict(status='W1_R1_W1_R2_TYPED_RATIONALE_OMISSION_REPAIRS_SUPPORTED_W1_POST_R1_RESOLVED',actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='Inventory-only repair002 narrow recheck; exact20 Megillah11a15–24/11b1–10',repair002_manifest_sha256=pins['MANIFEST.json'],inventory_sha256=pins['CORRECTED_OMISSION_INVENTORY.json'],corrected_reader_standalone_sha256=sha(typedpath),producer_candidate_sha256=sha(producer),exact11_replacements=True,all20_inventory_active_ids_source_relevance_completeness=True,all_prose_typed_coverage_unchanged=True,prior_typed_rationale_native_support='Retained from repair001 recheck; unchanged bytes, no unrelated rerun claimed',original_bounded_verdict_sha256=sha(C/'FINAL_BOUNDED_VERDICT.json'),negative_repair001_verdict_sha256=sha(C/'post_reader_repair_recheck_001/VERDICT.json'),remaining_required_repairs=[],limitations=['Original W1_R1/W1_R2 and residual W1_POST_R1 failure receipts remain historical; no retroactive clean first reading.','Reader repair remains post-comparison/nonblind; no fresh source-only credit.','All historical C3_P1/R1-R3/C2_R1/D1-D7, graph/granularity/direction/chronology qualifications retained.','No canonical writes, admission, publication, human certification, extra core or next-block activation.'],fresh_source_credit=0,new_core_credit=0,canonical_writes=0))
save('MANIFEST.json',dict(actual_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},input_pins=pins,canonical_writes=False))
print('VERDICT',sha(OUT/'FINAL_BOUNDED_VERDICT.json'),'MANIFEST',sha(OUT/'MANIFEST.json'))
