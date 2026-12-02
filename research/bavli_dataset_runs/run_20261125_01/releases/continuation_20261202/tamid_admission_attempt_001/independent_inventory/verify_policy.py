exec(open('F:/Sefaria_QA/tamid_admission_20261202/independent_inventory/verify_v2.py',encoding='utf-8-sig').read().split('res=dict(')[0])
v2=read(p/'evidence/restrictions_proposed_v2.json');v1=read(p/'evidence/restrictions_proposed.json');aa=json.loads(json.dumps(v1));cov={(c['segment_id'],c['layer']):c for c in s['coverage']};ap=read(p/'REVIEW_CURRENT_APPLICABILITY.json');checks={}
for x,y in zip(aa['entries'],v2['entries']):
 assert x['finding_id']==y['finding_id']
 if x['disposition']=='resolved_bounded':
  x['affected_record_hashes']=y['affected_record_hashes'];x['applicability_receipt']=y['applicability_receipt'];ref=y['applicability_receipt'];f=p/ref['path'];assert sha(f)==ref['sha256'];c=read(f);assert c['snapshot_sha256']==v2['snapshot_sha256']
  for k,h in c['record_hashes'].items():assert digest(active[k])==h
  for z in c['coverage_cells']:assert digest(cov[z['segment_id'],z['layer']])==z['coverage_cell_sha256']
  for z in c['semantic_inputs']+[c['applicability_receipt']]:assert sha(p/z['path'])==z['sha256']
  if y['finding_id']!='203-P1':
   expected=set()
   for refname in y['source_refs']:expected.update(next(z for z in ap['rows'] if z['ref']==refname)['current_record_hashes'])
   assert expected==set(c['record_hashes'])
  checks[y['finding_id']]=dict(records=len(c['record_hashes']),coverage=len(c['coverage_cells']),receipt_sha256=sha(f))
assert aa==v2
for id,ids in {'177-P1':['tam177.repair.gates_objection'],'177-P2':['tam177.repair.arcade_east_objection','tam177.repair.arcade_west_objection'],'152-P1':['tam152.gate_respondents','tam152.gate_response','tam152.version_distinction'],'203-P1':['tamrepair203_two_gate_objection']}.items():
 c=read(p/'evidence'/('correction_'+id+'_v2.json'));assert set(ids)<=set(c['record_hashes'])
entries={x['finding_id']:x for x in v2['entries']};assert entries['174-P1']['disposition']==entries['177-P3']['disposition']=='withdrawn_finding_preserved';assert entries['152-P2']['disposition']==entries['152-P3']['disposition']=='optional_enrichment'
# Check claimed existing answer links rather than presume null question_id implies lost answer.
for k in ['tam010.context.eye.p','tam010.context.dust.p','tam011.circuit_start.p']:
 claim=active[k]['content']['claim_id'];assert any(z['layer']=='edges' and z['content'].get('source_id')==claim and z['content'].get('relation')=='answer' for z in active.values())
plan=read(p/'evidence/plan_adapter.json');assert len(plan['required_ids'])==len(set(plan['required_ids']))==207 and set(plan['required_ids'])==set(ss);assert sha(p/plan['derivation']['path'])==plan['derivation']['sha256']
res=dict(status='RECOMMEND_ADOPTION_OF_EXACT_PROPOSED_POLICY_AND_V2_LEDGER_SUBJECT_TO_ALL_ADMISSION_GATES',policy_sha256=sha(p/'evidence/policy_proposed.json'),restrictions_v2_sha256=sha(p/'evidence/restrictions_proposed_v2.json'),plan_sha256=sha(p/'evidence/plan_adapter.json'),correction_receipts=checks,disposition_counts=dict(collections.Counter(x['disposition'] for x in v2['entries'])),native_uncertainties=400,inventory_receipt=sha(p/'independent_inventory/INVENTORY_V2_VERIFICATION.json'),findings=['V2 preserves every v1 finding/disposition; only five applicability receipt pointers and affected-record bindings expanded. Corrective records and exact coverage cells are now pinned.','174-P1 and initial177-P3 withdrawals retained; initial findings not erased.','152-P2 nullable links retain existing answer edges. 152-P3 conditional proposition/evidence retained with explicit prohibition on treating empty conditions as unconditional.','400 native uncertainties preserved exactly; reader limitations remain reader limitations.','466 is required observation inventory, not missing observation count. This check does not establish final adapter completeness or admission.'],limits=['Nonblind technical applicability and policy consistency; no fresh source reading credit.','Verifier prepared original203 repair; no independent semantic approval of own repair. Existing delegated220 approval is hash-bound.','No policy adoption, canonical mutation or admission performed.'],harness_notes=['Normalized coverage order and native evidence field names; accommodated comparison observation key variants. These were verifier harness assumptions, not additional producer defects.'])
r.immutable(p/'independent_inventory/POLICY_V2_RECOMMENDATION.json',r.encoded(res));print(res);print(sha(p/'independent_inventory/POLICY_V2_RECOMMENDATION.json'))

