import json,hashlib,sys,collections
from pathlib import Path
p=Path('F:/Sefaria_QA/tamid_admission_20261202');root=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner as r
read=lambda x:json.loads(Path(x).read_text(encoding='utf-8'));sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
a=read(p/'CELL_EVIDENCE_INVENTORY.json');b=read(p/'CELL_EVIDENCE_INVENTORY_v2.json');n=0
for x in a['cells']:
 if 'structured_comparison_evidence' in x:
  ref=x['structured_comparison_evidence'];old=ref['json_pointer'];ref['json_pointer']=old.replace('/cells/reconciliation','/reconciliation');n+=old!=ref['json_pointer']
assert a==b and n==30
rv=root/'research/bavli_dataset_runs/run_20261125_01/review_lead_20261126';mat=read(rv/'delegated202/applicability_matrix.json');coh={x['ref']:str(x['cohort']) for x in mat['rows']};counts=collections.Counter()
for x in b['cells']:
 if 'structured_comparison_evidence' in x:
  ref=x['structured_comparison_evidence'];d=read(ref['path']);node=d
  for part in ref['json_pointer'].strip('/').split('/'):node=node[int(part)] if isinstance(node,list) else node[part]
  assert d['core_comparisons'][int(ref['json_pointer'].split('/')[2])]['segment_id']==x['segment_id'];assert x['structured_comparison_observation']==node.get('source_feature_observation',node.get('source_based_omission_observation'));counts['203']+=1
 elif 'per_ref_observation' in x:
  ref=x['historical_comparison_evidence'];d=read(ref['path']);row=next(z for z in d['per_ref_ledger'] if z['ref']==x['ref']);assert x['per_ref_observation']==row.get('semantic_review',row.get('review'));assert coh[x['ref']] in ['174','177'];counts['174/177']+=1
 else:assert coh[x['ref']]=='152';counts['152']+=1
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');j,ss=r.load(job);s=r.current(job);active={x['id']:x for x in s['records'] if x['release_state']=='valid'};inv=read(p/'CURRENT_RECORD_INVENTORY.json');assert set(inv['records'])==set(active)
for k,x in inv['records'].items():
 rec=active[k];assert x['record_sha256']==digest(rec) and x['native_record_sha256']==r.sha(r.encoded(rec));assert x['source_ids']==sorted({e['segment_id'] for e in rec['evidence']}) and x['layer']==rec['layer']
restr=read(p/'evidence/restrictions_proposed.json');native=[x for x in restr['entries'] if x['finding_id'].startswith('native:')];expected={k for k,v in active.items() if v.get('uncertainty')};assert {x['record_key'] for x in native}==expected and len(native)==400
for x in native:
 rec=active[x['record_key']];assert x['native_uncertainty']==rec['uncertainty'] and x['record_sha256']==digest(rec) and x['source_spans']==[dict(segment_id=e['segment_id'],start=e['start_char'],end=e['end_char'],quote=e['quote']) for e in rec['evidence']];assert x['disposition']=='retained_uncertainty'
for x in restr['entries']:
 for e in x.get('source_spans',[]):assert ss[e['segment_id']]['text'][e['start']:e['end']]==e['quote']
 for k,h in x.get('affected_record_hashes',{}).items():assert digest(active[k])==h
policy=read(p/'evidence/policy_proposed.json');assert set(policy['permitted_restrictions'])=={x['finding_id'] for x in restr['entries']}
for x in restr['entries']:assert policy['permitted_restrictions'][x['finding_id']]['disposition']==x['disposition']
res=dict(status='PASS_INVENTORY_V2_AND_NATIVE_BINDINGS',inventory_v2_sha256=sha(p/'CELL_EVIDENCE_INVENTORY_v2.json'),exact_pointer_corrections=n,all58_structured_pointers_resolve=True,classifications_independently_mapped=dict(counts),active_records_verified=len(active),native_uncertainties_exactly_preserved=len(native),restriction_source_spans_and_affected_hashes_verified=True,prior_receipt=sha(p/'independent_inventory/INVENTORY_VERIFICATION.json'),harness_note='Initial closure verification used order-sensitive coverage list comparison; sorting by ref/layer resolved reviewer harness mismatch. No artifact defect.',limitations=['Nonblind technical applicability only; no new source review credit or admissions.','Policy bounded correction receipts require additive exact corrected-record bindings; separately reported.'])
r.immutable(p/'independent_inventory/INVENTORY_V2_VERIFICATION.json',r.encoded(res));print(res);print(sha(p/'independent_inventory/INVENTORY_V2_VERIFICATION.json'))



