import copy
# Reuse only the frozen read-only setup and independent audit function. Do not
# execute its original artifact writer or alter the first comparison.
from pathlib import Path
script=Path(__file__).with_name('compare024.py').read_text(encoding='utf8')
exec(script.split("checks={'hashes':")[0])
revision=read(P/'producer_r1/PROPOSAL.json');lineage=read(P/'producer_r1/LINEAGE.json')
overlay=read(P/'READER_D06_ADJUDICATION_OVERLAY.json')
bindings={
 'producer_r1/PROPOSAL.json':'aaaaabf0ab273ca3040433667f10601b23c7af582540f0bb1d31838aef723365',
 'producer_r1/FREEZE.json':'ced587b50ad9f2b13a5bc327dd47e5568f0b326f9d40ba47a47f9894fbbacdd2',
 'READER_D06_ADJUDICATION_OVERLAY.json':'a96887482a1dcf8f88e6cc68081c289239bda0dcdd218b5121a089fa7c9cd420'}
for name,h in bindings.items():assert sha(P/name)==h,name
original_freeze=read(O/'FREEZE.json')
assert all(sha(O/name)==h for name,h in original_freeze['files'].items())
assert all(sha(P/name)==h for name,h in expected.items())
assert all(sha(P/'producer_r1'/name)==h for name,h in read(P/'producer_r1/FREEZE.json')['files'].items())
mapping=lineage['mapping'];new={r['id']:r for r in revision['records']}
assert set(mapping)==set(pr) and len(set(mapping.values()))==len(mapping)==204
assert set(mapping.values())<=set(new)
reverse={v:k for k,v in mapping.items()}
def normalize(x):
 if isinstance(x,str):return reverse.get(x,x)
 if isinstance(x,list):return [normalize(v) for v in x]
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
 return x
changes=[]
for oldid,newid in mapping.items():
 a=pr[oldid];b=normalize(new[newid]);diff={k:{'before':a.get(k),'after':b.get(k)} for k in set(a)|set(b) if a.get(k)!=b.get(k)}
 if diff:changes.append({'old_id':oldid,'new_id':newid,'delta':diff})
allowed={'a9weak','a9weak.p','a10death','a10death.p','a11trad','a11trad.p','a12trad','a12trad.p','b6name','b6name.p','b6split','b6split.p','eb3','eb7quote','e9analogy'}
assert {r['old_id'].removeprefix('beh.n024.20261203.') for r in changes}==allowed
for oldid,newid in mapping.items():
 assert pr[oldid]['evidence']==new[newid]['evidence']
 assert pr[oldid]['uncertainty']==new[newid]['uncertainty']
additions=[r for r in revision['records'] if r['id'] not in reverse]
assert len(additions)==19 and all(r['layer']=='attributions' for r in additions)
for k in prod:
 if k not in ['records','coverage','open_tails']:assert prod[k]==revision[k],k
assert normalize(revision['open_tails'])==prod['open_tails']
assert not any(r.get('supersedes') for r in revision['records'])
# The original producer was never accepted. Detached revision lineage maps all
# IDs; no canonical supersedes field is fabricated against absent active IDs.
assert not(set(pr)&set(base_records))
assert lineage['canonical_supersedes']==[]
coverage_deltas=[]
oldcov={(c['segment_id'],c['layer']):c for c in prod['coverage']}
for c in revision['coverage']:
 old=oldcov[c['segment_id'],c['layer']];n=normalize(c)
 d={k:{'before':old.get(k),'after':n.get(k)} for k in set(old)|set(n) if old.get(k)!=n.get(k)}
 if d:coverage_deltas.append({'segment_id':c['segment_id'],'layer':c['layer'],'delta':d})
 if c['layer']!='attributions':assert n['record_ids']==old['record_ids']
assert len(revision['coverage'])==160
revision_checks=audit(revision,base_records);assert not revision_checks['errors']
adjudicated=copy.deepcopy(reader);ar={r['id']:r for r in adjudicated['records']}
assert overlay['original_reader_sha256']==expected['source_reader/SOURCE_ONLY_READING.json']
assert overlay['comparison_sha256']==sha(O/'COMPARISON.json')
assert {c['original_id'] for c in overlay['changes']}=={'sr024.cB8c','sr024.pB8c'}
for change in overlay['changes']:
 rid=change['original_id'];assert change['original_record']==rr[rid]
 target=change['adjudicated_record'];test=copy.deepcopy(rr[rid]);test['content']['conditions']=['Gentile demands payment and recipient does not pay','Animal unavailable']
 assert target==test
 ar[rid].clear();ar[rid].update(copy.deepcopy(target))
reader_checks=audit(adjudicated,{});assert not reader_checks['errors']
# Validate all six detached context identifiers against exact source refs/hashes.
context_mapping=[]
for c in account['context_annotated']:
 canonical=byref[c['ref']]
 assert hashlib.sha256(texts[c['segment_id']].encode()).hexdigest()==c['text_sha256']==canonical['text_sha256']
 context_mapping.append({'detached_id':c['segment_id'],'canonical_id':canonical['id'],'ref':c['ref'],'text_sha256':c['text_sha256']})
rp='beh.n024.20261203r1.'
resolutions=[
 {'finding':'D01','status':'RESOLVED_IN_R1','records':[rp+'eb7quote'],'judgment':'Actual gentile clause versus counterfactual Israelite distinction now uses distinction, retaining the hypothetical claim status and source-explicit textual contrast.'},
 {'finding':'D02','status':'RESOLVED_IN_R1','records':[rp+'eb3'],'judgment':'Support now runs from exemption to queried ownership inference. Editorial explicitness retained; no quotation relation remains.'},
 {'finding':'D03','status':'RESOLVED_IN_R1','records':[rp+'e9analogy'],'judgment':'Support now runs from category name to applicable redemption rule. Independent obstacle and prior firstborn/tithe contrast retained.'},
 {'finding':'D04','status':'RESOLVED_IN_R1','records':[r['id'] for r in additions],'judgment':'Nineteen exact-evidence attribution records cover missing anonymous, cited and inherited scopes. Ten zero attribution cells become populated; nonzero citation cells gain distinct authorities. 16b12 explicitly remains reconstructed inherited Rav Yehuda; new16b13 anonymous voice is supported and within repair scope.'},
 {'finding':'D05','status':'RESOLVED_IN_R1','records':[rp+k for k in ['a11trad','a11trad.p','a12trad','a12trad.p','b6name','b6name.p','b6split','b6split.p']],'judgment':'Received-tradition premises now asserted. Rava meta-objection claims asserted as events, positions explicitly mark objection role rather than legal ruling or defeat; Abaye remains challenged/replaced.'},
 {'finding':'D06','status':'RESOLVED_ONLY_IN_POST_COMPARISON_OVERLAY','records':['sr024.cB8c','sr024.pB8c'],'judgment':'Demand and nonpayment are added to fallback seizure condition in exactly these two records. Original blind reader remains unchanged and deficient on D06; overlay is lead-authored adjudication, not fresh blind evidence or canonical revised records.'},
 {'finding':'D07','status':'RESOLVED_IN_R1','records':[rp+k for k in ['a9weak','a9weak.p','a10death','a10death.p']],'judgment':'Post-redemption substitution condition added to claims and positions, claim scope made explicit, links target accepted c6die. Literal local evidence unchanged; inherited condition independently verified at16a6.'}
]
assert new[rp+'eb7quote']['content']['relation']=='distinction'
assert new[rp+'eb3']['content']['source_id']==rp+'b1child' and new[rp+'eb3']['content']['target_id']==rp+'b3infer'
assert new[rp+'e9analogy']['content']['source_id']==rp+'a9name' and new[rp+'e9analogy']['content']['target_id']==rp+'a9redeem'
for k in ['a9weak','a9weak.p','a10death','a10death.p']:assert new[rp+k]['content']['conditions'] and 'beh.next20.20261202r2.c6die' in new[rp+k]['links']
for k in ['a11trad','a12trad','b6name','b6split']:assert new[rp+k]['content']['assertion_mode']=='asserted'
save('DELTA_R1_DETAILS.json',{'record_changes':changes,'new_attribution_records':additions,'coverage_deltas':coverage_deltas,'lineage_count':len(mapping),'missing_old_records':0,'unexpected_record_deltas':0,'evidence_unchanged_for_all_204_prior_records':True,'uncertainty_unchanged_for_all_204_prior_records':True,'canonical_supersedes_note':'Original unsubmitted; standalone explicit LINEAGE.json used. All204 IDs remapped, no old IDs reused or canonical active records superseded.','reader_overlay_changes':overlay['changes'],'context_mapping':context_mapping})
cells=[]
for old in read(O/'ALL_160_CELLS.json'):
 c=next(c for c in revision['coverage'] if c['segment_id']==old['segment_id'] and c['layer']==old['layer'])
 cells.append({'ref':old['ref'],'segment_id':old['segment_id'],'layer':old['layer'],'producer_r1_record_ids':c['record_ids'],'result':c['extraction_result'],'prior_discrepancy_ids':old['discrepancy_ids'],'delta_status':'RECHECKED_AFTER_CORRECTION' if old['discrepancy_ids'] or c['layer']=='attributions' else 'UNCHANGED_SEMANTICS_REBOUND_TO_R1','initial_source_observation':old['source_observation'],'limitation':'Prior source observation retained as history; resolved findings refer to DELTA_R1_ADJUDICATION.json. Reader D06 fixed only in adjudicated overlay.'})
save('DELTA_R1_ALL_160_CELLS.json',cells)
report={'verdict':'ACCEPT_PARTIAL_WITH_EXCEPTIONS','scope':'Exact20 Bekhorot16a9–16b13 and160cells, not tractate-wide acceptance','delta_status':'ALL_SEVEN_FINDINGS_RESOLVED_IN_SPECIFIED_REVISED_OR_ADJUDICATED_VIEWS','producer_r1_sha256':bindings['producer_r1/PROPOSAL.json'],'producer_r1_freeze_sha256':bindings['producer_r1/FREEZE.json'],'reader_original_sha256':expected['source_reader/SOURCE_ONLY_READING.json'],'reader_overlay_sha256':bindings['READER_D06_ADJUDICATION_OVERLAY.json'],'prior_comparison_sha256':sha(O/'COMPARISON.json'),'prior_freeze_sha256':sha(O/'FREEZE.json'),'resolutions':resolutions,'record_summary':{'original':204,'revised':223,'mapped_prior_records':204,'changed_prior_records_after_ID_normalization':15,'new_attributions':19,'coverage_cells':160,'zero_cells':35,'unexpected_deltas':0},'mechanical_checks':{'producer_r1':revision_checks,'reader_with_overlay_custom':reader_checks,'exact_source_context_mapping':True,'initial_freeze_files_unchanged':True,'producer_and_reader_originals_unchanged':True,'new_producer_freeze_files_verified':True},'native_qualification':'Producer graph independently checked against pinned accepted base snapshot. Reader original is schema-shaped and custom-graph-valid but not directly compatible with canonical inventory because of six detached context IDs. Exact source mapping independently verified; parent mapped-only native pass is a separate derived check. This delta recheck does not claim original reader native replay or new canonical acceptance.','overlay_qualification':'Same IDs in overlay are before/after adjudication display only, not a submit-ready replacement packet. A future canonical correction must use proper revision IDs/dependencies. No source-only reading added; no reader exposure request made.','uncertainty_preservation':'All204 prior uncertainty arrays and evidence spans unchanged. Risk actor, generation pronouns, reconstructed אמר לך, and incomplete16b13/17a continuation qualifications preserved. No final winner inferred.','remaining_exceptions':['AI provisional, no human scholarly certification','Exact finite scope only, not full tractate or representative recall','Original reader D06 remains historically deficient; corrected only in explicitly identified overlay','Original reader native inventory incompatibility retained','No task-specific admission or ML eligibility conferred'],'source_credit':0,'canonical_writes':False,'ml_eligible':False,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
save('DELTA_R1_ADJUDICATION.json',report)
names=['delta024_r1.py','DELTA_R1_DETAILS.json','DELTA_R1_ALL_160_CELLS.json','DELTA_R1_ADJUDICATION.json']
save('DELTA_R1_FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{n:sha(O/n) for n in names},'prior_freeze_sha256':sha(O/'FREEZE.json'),'inputs':bindings,'immutable_delta_adjudication':True,'canonical_writes':False})
print(json.dumps({'verdict':report['verdict'],'delta_status':report['delta_status'],'adjudication_sha256':sha(O/'DELTA_R1_ADJUDICATION.json'),'freeze_sha256':sha(O/'DELTA_R1_FREEZE.json'),'unexpected_deltas':0}))
