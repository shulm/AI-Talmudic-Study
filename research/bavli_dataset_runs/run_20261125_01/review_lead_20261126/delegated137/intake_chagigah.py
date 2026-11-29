import json, pathlib, hashlib, re, shutil
P=pathlib.Path(__file__).resolve().parent.parent
O=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/bavli_chagigah')
R=B.parent/'review/chagigah_comparison_20261127'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
checks=[]
def ck(name,passed,detail=None): checks.append(dict(check=name,passed=bool(passed),detail=detail))
files=list(R.glob('*.comparison.*.json'))
capture=[]
for p in files:
    h=sha(p); ck('hash_named_artifact',h==p.name.split('.')[-2],p.name)
    dest=O/p.name
    if not dest.exists(): shutil.copyfile(p,dest)
    ck('byte_exact_capture',p.read_bytes()==dest.read_bytes(),p.name)
    capture.append(dict(original_path=str(p),capture=dest.name,sha256=h))
ledger=read(next(R.glob('initial30.comparison.*.json')))
ck('reported_initial_sha',sha(next(R.glob('initial30.comparison.*.json')))=='ff28e4415915ade1615728f5d53ab1c0fc2c2e2ffdea28d37ab4f1a0a3724d77')
rp=P/'readings/chagigah_batch001.json'; reading=read(rp)
ck('initial_reading_sha',sha(rp)==ledger['reading_sha256'])
for x in [reading['source'],reading['original_source_schema'],reading['frozen_plan']]+reading['common_documents']:
    ck('bound_input_sha',pathlib.Path(x['path']).exists() and sha(x['path'])==x['sha256'],x)
plan=read(reading['frozen_plan']['path']); declared=plan.pop('plan_sha256')
ck('canonical_plan',hashlib.sha256(b'bavli-source-only-review-plan-v1\0'+json.dumps(plan,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()==declared)
h=ledger['snapshot_sha256']; sp=B/'snapshots'/f'{h}.json'; ck('exact_snapshot_sha',sha(sp)==h)
s=read(sp); records={x['id']:x for x in s['records']}; inv=read(B/'source_inventory.json'); refs={x['ref']:x for x in inv}; ids={x['id']:x for x in inv}
raw=read(reading['source']['path'])['text']; job=read(B/'JOB.json')
for x in inv:
    a,b=x['source_index']; ck('inventory_original_coordinate',x['text']==raw[a][b] and x['ref']==f'Chagigah {a//2+1}{"a" if a%2==0 else "b"}:{b+1}',x['ref'])
evidence_count=0
for f in reading['findings']:
    for e in f['evidence']:
        evidence_count+=1; ck('reading_evidence_original_slice',refs[e['ref']]['text'][e['start_char']:e['end_char']]==e['quote'],f['id'])
for d in ledger['defects']:
    for e in d['evidence']:
        ck('defect_original_slice',ids[e['segment_id']]['ref']==e['ref'] and ids[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'],d['id'])
    for x in d['worker_records']: ck('exact_worker_record',records.get(x['id'])==x,x['id'])
for q in ledger['defects'][3]['record_ids']:
    ck('question_attribution_absence_in_exact_snapshot',not any(x['layer']=='attributions' and q in x['links'] for x in s['records']),q)
for k,n in [('schema_sha256','schema.json'),('protocol_sha256','PROTOCOL.md')]: ck('job_contract',job[k]==sha(P/'source_only_common'/n),k)
core=set()
for p in files:
    b=read(p)
    if 'block_id' not in b: continue
    original=next(x for x in reading['selected_blocks'] if x['block_id']==b['block_id'])
    ck('block_binding',b['core_refs']==original['core_refs'] and b['roles']==original['roles'] and b['parent_ledger_sha256']==sha(next(R.glob('initial30.comparison.*.json'))) and b['snapshot_sha256']==h and b['reading_sha256']==sha(rp),b['block_id'])
    core.update(b['core_refs'])
coverage=read(P/'COVERAGE_CHECKPOINT_127.json'); cj=next(x for x in coverage['jobs'] if x['tractate']=='Chagigah')
ck('existing_reading_coverage_reconciliation',len(core)==cj['union_core_segments']==30 and all(x['block_id'] not in cj['remaining_selected_block_ids'] for x in reading['selected_blocks']))
manifest=read(P/'DELIVERY_MANIFEST_006.json')
ck('earlier_delivery_reading_binding',ledger['reading_sha256'] in json.dumps(manifest))
out=dict(kind='NONBLIND_RECOVERED_ARTIFACT_INTAKE',status='RECOVERED_BYTES_AND_LOCAL_BINDINGS_VERIFIED_CHRONOLOGY_AND_RUNNER_INCOMPLETE',capture=capture,checks=checks,summary=dict(total_checks=len(checks),failed=sum(not x['passed'] for x in checks),original_findings=len(reading['findings']),reading_evidence_slices=evidence_count),producer_snapshot_sha256=h,reading_sha256=sha(rp),preserved_original_verdict=ledger['verdict'],preserved_open_defect_ids=[x['id'] for x in ledger['defects']],source_reader_provenance={k:reading[k] for k in ['agent_id','model_id','blind','producer_annotations_seen','production_comparison_performed']},provenance_limit='Reader blindness is the original declared provenance, not newly independently observed. This intake is label-exposed.',chronology={'verified':'Existing DELIVERY_MANIFEST_006 binds unchanged reading hash; comparison embeds same hash. This establishes documentary binding, not trusted temporal ordering.','not_verified':'No independently authenticated timestamp/publication history proving reading freeze preceded producer exposure was available in this intake; git log returned no history for the reading.'},external_only={'replay':ledger['replay'],'historical_comparison_verdict':ledger['verdict'],'blind_reading_claim':True},coverage_reconciliation={'existing_checkpoint':'COVERAGE_CHECKPOINT_127.json','existing_core':30,'recovered_core':30,'new_reading_credit':0,'new_comparison_credit':0,'comparison_credit_reason':'Hold credit pending authenticated chronology, runner provenance, and complete current comparison-union reconciliation. Pending intake031 already assigns zero; checkpoint008 has zero Chagigah comparison coordinates. No global aggregate changed.','blocks':[x['block_id'] for x in reading['selected_blocks']],'probability_core':20,'endpoint_core':10,'context_only_not_core':12},blockers=['Original comparator runner/code SHA is absent from recovered ledger. Historical replay PASS remains externally reported; no author helper executed.','Independent temporal proof of freeze-before-exposure not established.','Audit-agent exclusions/correction snapshot bindings not present in recovered four ledgers; no corrected-version claim admitted.','Current global compared-coordinate union is aggregate numeric data; complete coordinate-ledger reconciliation is required before comparison credit.'],full_tractate_admission=False,task_eligibility_change=False,human_scholarly_certification=False,new_blind_reading=False)
(O/'CHAGIGAH_INTAKE_137.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out['summary']))
