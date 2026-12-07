import pathlib,json,hashlib,datetime,copy
O=pathlib.Path(__file__).parent;P=O.parent;A=P/'post_comparison_repair_001'
R=P.parent/'wave_20261206_block01_compare/post_reader_repair_recheck_001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def freeze(name,x):
    b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    with (O/name).open('xb') as f:f.write(b)
    return hashlib.sha256(b).hexdigest()
assert sha(R/'MANIFEST.json')=='5fb9f05eb9a22db2e87c8bedd5fbbdfe444621d887c1a5a83ffaf022e2db8b7c'
assert sha(R/'VERDICT.json')=='d4e0d48e148a5109b04da0e60cc11064f50e43072de2afa51f078fe2edc280a2'
paths=[p for p in P.iterdir() if p.is_file()]+[p for p in A.iterdir() if p.is_file()]
before={str(p):sha(p) for p in paths}
residual=read(R/'RESIDUAL_OMISSION_ID_REPAIRS.json')
prior=read(A/'CORRECTED_OMISSION_INVENTORY.json');result=copy.deepcopy(prior)
standalone=read(A/'CORRECTED_STANDALONE.json');active={r['id']:r for r in standalone['records']};assert len(active)==326
chain={}
for p in [P/'CORRECTION_001.json',A/'TYPED_CORRECTION.json']:
    for r in read(p)['records']:
        if 'supersedes' in r:
            assert r['supersedes'] not in chain;chain[r['supersedes']]=r['id']
def resolve(rid):
    trail=[rid]
    while rid in chain:
        rid=chain[rid];assert rid not in trail;trail.append(rid)
    return rid,trail
changes=[]
for row in result['core']:
    ids=[]
    for old in row['retained_record_ids']:
        new,trail=resolve(old);ids.append(new)
        if old!=new:changes.append(dict(ref=row['ref'],old=old,active=new,lineage=trail))
    row['retained_record_ids']=ids
assert len(changes)==11
expected={(r['ref'],r['stale_id'],r['active_successor']) for r in residual['findings']}
assert {(r['ref'],r['old'],r['active']) for r in changes}==expected
for r in residual['findings']:assert chain[r['stale_id']]==r['self_review_successor']
checks=[];assert len(result['core'])==20
core_sids={c['segment_id'] for c in standalone['coverage']};assert {r['segment_id'] for r in result['core']}==core_sids
for old,row in zip(prior['core'],result['core']):
    # Only ID-list entries may differ; preserve all prose and metadata verbatim.
    assert {k:v for k,v in old.items() if k!='retained_record_ids'}=={k:v for k,v in row.items() if k!='retained_record_ids'}
    assert len(row['retained_record_ids'])==len(set(row['retained_record_ids']))
    for rid in row['retained_record_ids']:
        assert rid in active,(row['ref'],rid)
        assert any(e['segment_id']==row['segment_id'] for e in active[rid]['evidence']),(row['ref'],rid,'wrong segment')
    expected_ids={rid for rid,r in active.items() if any(e['segment_id']==row['segment_id'] for e in r['evidence'])}
    assert set(row['retained_record_ids'])==expected_ids,(row['ref'],'incomplete or extra inventory')
    checks.append(dict(ref=row['ref'],segment_id=row['segment_id'],retained_count=len(row['retained_record_ids']),all_ids_active=True,all_ids_evidence_bound_to_segment=True,complete_active_evidence_inventory=True,prose_unchanged=True))
assert {k:v for k,v in prior.items() if k!='core'}=={k:v for k,v in result.items() if k!='core'}
eh=freeze('EXPOSURE_DECLARATION.json',dict(actual_utc=utc(),phase='post_comparison_nonblind_inventory_only',bounded_input=str(R/'RESIDUAL_OMISSION_ID_REPAIRS.json'),bounded_input_sha256=sha(R/'RESIDUAL_OMISSION_ID_REPAIRS.json'),comparator_manifest_sha256=sha(R/'MANIFEST.json'),comparator_verdict_sha256=sha(R/'VERDICT.json'),manifest_and_verdict_access='hash only',producer_artifacts_accessed=False,additional_core_credit=0,canonical_writes=False,session_id=None,cost_telemetry=None,telemetry_status='unknown'))
ih=freeze('CORRECTED_OMISSION_INVENTORY.json',result)
mh=freeze('EXACT_11_ID_MAPPING.json',dict(actual_utc=utc(),mapping=changes,method='Compose original -> selfreview -> postcomparison lineage from immutable typed deltas.'))
assert before=={str(p):sha(p) for p in paths}
vh=freeze('VALIDATION.json',dict(actual_utc=utc(),passed=True,all_20_segment_checks=checks,exact_changed_entries=11,active_records=326,all_prose_and_other_inventory_metadata_unchanged=True,typed_data_and_coverage_unchanged=True,original_files_byte_identical=True,additional_core_credit=0,retroactive_independent_pass=False,comparator_recheck='pending'))
manifest=freeze('MANIFEST.json',dict(actual_freeze_utc=utc(),phase='post_comparison_nonblind_inventory_only',files={'EXPOSURE_DECLARATION.json':eh,'CORRECTED_OMISSION_INVENTORY.json':ih,'EXACT_11_ID_MAPPING.json':mh,'VALIDATION.json':vh,'repair_inventory.py':sha(pathlib.Path(__file__))},preserved_files=before,typed_standalone=str(A/'CORRECTED_STANDALONE.json'),typed_standalone_sha256=sha(A/'CORRECTED_STANDALONE.json'),note='Inventory metadata timestamp is intentionally preserved with all prose; this manifest timestamps the additive repair.',canonical_writes=False,additional_core_credit=0,review_state='pending_final_narrow_recheck',ml_eligible=False))
print(json.dumps(dict(manifest_sha256=manifest,inventory_sha256=ih,mapping_sha256=mh,validation_sha256=vh,completed_utc=utc())))
