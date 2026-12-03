import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;C=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20_20261203');D=C/'recheck072';pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(D/'MANIFEST.json','8bf3be7e93ca562092d0e8acee33d1550e5a5f749ecc8954e15ca9c60bc68705');pin(D/'FINAL_RECEIPT.json','d5a1aa9590bbf35a67b9de09bb104ddf1dc853cd001407429f1e470e906d570c')
for n,h in rd(D/'MANIFEST.json')['files'].items():pin(D/n,h)
for p,h in rd(D/'INPUT_PINS.json').items():pin(p,h)
for n,h in [(437,'3329515814e16451f4dd94dd3f2b8216d2beb10072e853f0b48b0298f98ed946'),(442,'d6a1c01fae60003dd2f49bdc8e486d2962746db642f36aaa7d08b9958d3bf5be')]:
 folder=R/('delegated437_source_intake' if n==437 else 'delegated442_intake');pin(folder/'MANIFEST.json',h)
 for f,hh in rd(folder/'MANIFEST.json')['files'].items():pin(folder/f,hh)
P=next(Path(p).parent for p in pins if p.endswith('FREEZE_072.json'));OLD=P.parent/'detached_20261203_071'
pin(P/'FREEZE_072.json','562ce02d1eef81829ef172022b395ec7086c5772028189ca0c3e18f51663237f');pin(P/'proposal_072.json','908e5ceeadb58fa94f2f51de3e250b1c4c6d98dba5206953c6727e0bc18d8daa')
p=rd(P/'proposal_072.json');old=rd(OLD/'proposal_071b.json');idx={x['id']:x for x in old['records']};newidx={x['id']:x for x in p['records']};delta=rd(D/'EXACT_DELTA.json');assessment=rd(D/'SOURCE_ASSESSMENT.json');validation=rd(D/'VALIDATION.json')
assert validation['native']['candidate_snapshot_sha256']=='b6957f499debcf2b7cab2ed75f47e7881217a0b19fd5f89a9037ad885733a7a1'
mapping={r['supersedes']:r['id'] for r in p['records'] if r.get('supersedes')};added=[r for r in p['records'] if not r.get('supersedes')]
assert len(mapping)==21 and len(added)==12 and len(p['coverage'])==24
assert delta['new_records']==added
for x in delta['supersessions']:assert x['old']==idx[x['old']['id']] and x['new']==newidx[x['new']['id']]
assert {x['old']['id'] for x in delta['supersessions']}==set(mapping)
def remap(x):
 if isinstance(x,str):return mapping.get(x,x)
 if isinstance(x,list):return [remap(v) for v in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
for oid,nid in mapping.items():
 a=idx[oid];b=newidx[nid];expected=remap(a);expected['supersedes']=oid
 if a['layer']=='utterances':
  expected['content']['composition']='composite';expected['links']=b['links'];assert b['links'][:-1]==remap(a['links']);assert b['links'][-1] in {x['id'] for x in added};assert b['content']['textual_voice']=='anonymous discussion'
 assert b==expected
assert all(x['layer'] in ['utterances','attributions','edges'] for x in added)
assert len({e['segment_id'] for x in p['records'] for e in x['evidence']})==3
assert len(assessment['occurrences'])==4 and assessment['remaining_findings']==['R1','R2','R3','R4','U1','U2','U3','G1']
original=rd(C/'FINDINGS.json');parent=rd(R/'delegated442_intake/audit.json')
assert parent['original_findings']==original
before_after={'prior_mapped_comparison_union':parent['recommended_mapped_comparison_union'],'prior_reported_comparison_union':parent['recommended_reported_comparison_union'],'source_total_unchanged':3016,'new_core':0,'new_effort':0,'credit_awarded':0}
out={'kind':'delegated450_exact_ND072_nonblind_repair_technical_intake','status':'PASS_TECHNICAL_EXACT_REPAIR_SAME_COMPARATOR_P1_RESOLUTION_ONLY','candidate_snapshot_sha256':validation['native']['candidate_snapshot_sha256'],'own_execution':{'command':'python -B -X utf8 F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20_20261203/recheck072/verify_only.py --verify-only','receipt':rd(O/'OWN_EXECUTION.json'),'scope':'Executed inspected read-only frozen helper, including native72base->071b->072, independently recomputed dependency closure, exact field deltas, original source quotation checks and coverage. This is own technical execution of existing helper, not newly independent semantic judgment.'},'counts':{'occurrences':4,'new_occurrence_records':12,'dependency_supersessions':21,'updated_cells':24,'affected_segments':3},'original_findings':original,'exact_repair_delta':delta,'same_comparator_source_assessment':assessment,'producer_dispositions':rd(P/'DISPOSITIONS_072.json'),'native_validation':validation,'final_receipt':rd(D/'FINAL_RECEIPT.json'),'inherited_ND121_policies':parent['inherited_policies'],'counter_preservation':before_after,'prior_artifacts_immutable':[437,442],'residuals':['Reader R1-R4 remain unchanged: missing questions, repeated conclusions, quoted Mishnah lemmas, and hare discovery answer endpoint.','U1-U3 continuation speaker/question-origin/relation uncertainty remain unresolved; G1 granularity preserved.','No confirmed shared defect was identified by original comparison; no exhaustive defect-free guarantee.','ND121 answer-inventory restrictions remain; no enum implies answer completeness or choice-QA eligibility.','P1 resolved only by original same comparator on exact072 candidate; not independent semantic certification.','ND071 remains UNPROMOTED in current PR29 per parent instruction; no authority or publication permission inferred.'],'limits':['No new semantic rerun or independent reading; exact claim wording, conditions, status and evidence preservation is mechanical equality, not scholarly sufficiency.','No canonical/source writes, publication, new core/effort credit, admission or eligibility changes.','Full helper native validation reads canonical base and authority data internally; it does not mutate or submit. This role is nonblind.','Original437/442 hashes rechecked; old findings and exact repair delta preserved.']}
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump({'files':{n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json','OWN_EXECUTION.json']}},f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha(O/'MANIFEST.json'),'candidate':out['candidate_snapshot_sha256'],'counts':out['counts'],'credit':0}))
