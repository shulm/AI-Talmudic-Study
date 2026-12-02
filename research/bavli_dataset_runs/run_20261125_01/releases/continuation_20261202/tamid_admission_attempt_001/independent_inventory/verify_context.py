exec(open('F:/Sefaria_QA/tamid_admission_20261202/independent_inventory/verify_v2.py',encoding='utf-8-sig').read().split('res=dict(')[0])
c=read(p/'CONTEXT_proposed_v3.json');ti=read(p/'TRUSTED_EVIDENCE_INVENTORY_PROPOSED.json');assert sha(p/'CONTEXT_proposed_v3.json')=='aca79fb77e21a04f39dd6309bffbd5e4af87f7dffd138802ddc8e1ab53d084e4';assert sha(p/'TRUSTED_EVIDENCE_INVENTORY_PROPOSED.json')=='2922a9c66d40d4c588a05e0a83606a9beeab68acda82f14c86e3c330b4eb13ef'
assert c['snapshot_sha256']==r.sha(r.encoded(s));assert c['coverage']==s['coverage'];assert c['source_segments']=={k:v['text'] for k,v in ss.items()};assert c['record_hashes']=={k:digest(v) for k,v in active.items()};assert c['record_source_ids']=={k:sorted({e['segment_id'] for e in v['evidence']}) for k,v in active.items()};assert [x['sha256'] for x in c['proposal_refs']]==s['proposals']
for z in c['proposal_refs']:assert sha(p/z['path'])==z['sha256']
for z in ti['files']:assert sha(p/z['path'])==z['sha256'] and (p/z['path']).stat().st_size==z['bytes']
assert len(ti['files'])==132 and set(c['verified_evidence_sha256'])=={x['sha256'] for x in ti['files']};assert c['approved_evidence_sha256']==[] and c['admission_hold'] is True
for key,name in [('compatibility','compatibility_adapter'),('policy','policy_proposed'),('plan','plan_adapter'),('restrictions','restrictions_proposed_v2')]:assert c[key+'_sha256']==sha(p/'evidence'/(name+'.json'))
assert c['restrictions']==read(p/'evidence/restrictions_proposed_v2.json')['entries']
cohorts={};allcores=[]
for name in ['145','161','162','initial30']:
 rd=read(p/'evidence'/('reading_adapter_'+name+'.json'));cp=read(p/'evidence'/('comparison_adapter_'+name+'.json'));ex=read(p/'evidence'/('exposure_requirement_'+name+'.json'))
 assert set(rd['core_ids'])==set(cp['core_ids']);allcores+=rd['core_ids'];cohorts[name]=len(rd['core_ids']);assert cp['started_at'] is None and cp['finished_at'] is None and cp['new_comparison_credit']==0;assert ex['kind']=='unresolved_exposure_requirement'
 for key in ['original_reading','original_freeze']:
  z=rd[key]
  if z:assert sha(p/z['path'])==z['sha256']
 if rd['original_freeze']:
  freeze=read(p/rd['original_freeze']['path']);assert rd['frozen_at'] in json.dumps(freeze)
 else:assert rd['frozen_at'] is None
 original=read(p/rd['original_reading']['path']);encoded=json.dumps(original)
 # Scope entries must be present in original reader coverage or explicit references.
 for sid in rd['core_ids']:assert sid in encoded or ss[sid]['ref'] in encoded
 expected={k for k,v in active.items() if set(c['record_source_ids'][k])&set(rd['core_ids'])};assert {x['record_key'] for x in cp['record_checks']}==expected
 for x in cp['record_checks']:assert x['record_sha256']==digest(active[x['record_key']])
assert len(allcores)==len(set(allcores))==207 and set(allcores)==set(ss)
res=dict(status='PASS_TRUST_INPUT_CONSISTENCY_NOT_ADMISSION',context_sha256=sha(p/'CONTEXT_proposed_v3.json'),inventory_sha256=sha(p/'TRUSTED_EVIDENCE_INVENTORY_PROPOSED.json'),verified_files=132,coverage_cells=1656,active_records=2329,native_proposals=19,source_segments=207,cohort_counts=cohorts,chronology='Three freeze times match preserved freeze files; initial30 null preserved. All four comparisons retain null times and exposures explicitly unresolved.',scope='Nonblind technical input verification. Full source texts, record hashes/scopes, native coverage including proposal_execution, proposal order/hashes and exact restrictions match canonical55c5. No observer telemetry, chronology or new comparison credit invented.',admissions=0)
r.immutable(p/'independent_inventory/CONTEXT_V3_VERIFICATION.json',r.encoded(res));print(res);print(sha(p/'independent_inventory/CONTEXT_V3_VERIFICATION.json'))
