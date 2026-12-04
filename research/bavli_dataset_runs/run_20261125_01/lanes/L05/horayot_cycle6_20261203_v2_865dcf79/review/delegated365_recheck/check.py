import json,hashlib,importlib.util,copy
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;A=R/'delegated362_comparison';P=Path('F:/Sefaria_QA/horayot_cycle6_20261202');V=P/'v2';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text('utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert h(A/'MANIFEST.json')=='e1f675d60da6af0ee2e466176a780ad15e42c9fb8b5557738b492ba3a480f596'
for n,v in rd(A/'MANIFEST.json')['files'].items():assert h(A/n)==v
for f,v in rd(A/'INTEGRITY.json')['pins'].items():assert h(Path(f))==v
assert h(V/'hash_manifest.json')=='214b73dbb1740151e9ff2bcef4f5bf289d22bd9748f3b5ecfbf1597b337e542f'
for n,v in rd(V/'hash_manifest.json').items():assert h(V/n)==v
for n,v in rd(V/'ORIGINAL_ARTIFACTS.json').items():assert h(P/n)==v
ph='fa304e9b73604d07c972c6dec741083af2f78d65ec7a0fcc6753c24a8ed866a6';ch='865dcf793fef013072c5d21c0aa11ab2d5f9f3f06e797193a7163c29bdbd8316';assert h(V/'proposal.json')==ph and h(V/'candidate_snapshot.json')==ch
p1=rd(P/'proposal.json');p2=rd(V/'proposal.json');r1={r['id']:r for r in p1['records']};r2={r['id']:r for r in p2['records']};old='hor20261202c6_10a_19_voyage_provisions_u';new=old+'_v2';claim='hor20261202c6_10a_19_voyage_provisions'
assert set(r1)-set(r2)=={old} and set(r2)-set(r1)=={new}
assert len([k for k in set(r1)&set(r2) if r1[k]==r2[k]])==313
expected=copy.deepcopy(r1[old]);expected['id']=new;expected['content']['composition']='composite';assert r2[new]==expected and r2[new]['supersedes'] is None
expected=copy.deepcopy(r1[claim]);expected['links']=[new if x==old else x for x in expected['links']];assert r2[claim]==expected
assert all(r1[k]==r2[k] for k in set(r1)&set(r2) if k!=claim)
# Direct-base detached draft: modified claim link retains its never-canonical draft ID; no historical accepted record is overwritten.
dep=rd(V/'dependency_closure.json');assert dep['draft_lineage']['original_record_id']==old and dep['draft_lineage']['replacement_record_id']==new and dep['draft_lineage']['native_supersedes'] is None;assert dep['draft_lineage']['original_proposal_sha256']==h(P/'proposal.json')
diff=rd(V/'EXACT_DIFF.json');assert len(diff['changed_records'])==2
for d in diff['changed_records']:assert d['before']==r1[d['old_id']] and d['after']==r2[d['new_id']]
assert {d['old_id'] for d in diff['changed_records']}=={old,claim}
# Exact full proposal delta: only new utterance ID/composition, dependent claim link, two coverage references and declared execution identity.
expected=copy.deepcopy(p1)
for r in expected['records']:
 if r['id']==old:r['id']=new;r['content']['composition']='composite'
 elif r['id']==claim:r['links']=[new if x==old else x for x in r['links']]
for c in expected['coverage']:c['record_ids']=[new if x==old else x for x in c['record_ids']]
expected['execution']=p2['execution'];assert expected==p2;assert diff['execution_agent_change']==dict(before=p1['execution'],after=p2['execution'])
c1={(c['segment_id'],c['layer']):c for c in p1['coverage']};c2={(c['segment_id'],c['layer']):c for c in p2['coverage']};changed=[k for k in c1 if c1[k]!=c2[k]];assert len(changed)==2 and {k[1] for k in changed}=={'utterances','reconciliation'};sid=changed[0][0];assert all(k[0]==sid for k in changed)
assert len(diff['changed_coverage_cells'])==2
for d in diff['changed_coverage_cells']:
 k=(d['before']['segment_id'],d['before']['layer']);assert d['before']==c1[k] and d['after']==c2[k]
o1=rd(P/'source_pass_observations.json');o2=rd(V/'source_pass_observations.json');assert json.loads(json.dumps(o1,ensure_ascii=False).replace(old,new))==o2
assert len(diff['changed_observations'])==1;assert diff['changed_observations'][0]['before'] in o1 and diff['changed_observations'][0]['after'] in o2
assert diff['unchanged_record_count']==313 and diff['unchanged_coverage_cells']==158 and diff['unchanged_observations']==19
audit_expected=json.loads(json.dumps(rd(P/'source_occurrence_semantic_audit.json'),ensure_ascii=False).replace(old,new))
for row in audit_expected['all_evidence_rows']:
 if row['record_id']==new:row['semantic_target']['composition']='composite'
assert audit_expected==rd(V/'source_occurrence_semantic_audit.json')
assert (V/'INHERITED_QUALIFICATION_INSTRUCTIONS.json').read_bytes()==(P/'INHERITED_QUALIFICATION_INSTRUCTIONS.json').read_bytes();assert (V/'REPAIR_REQUESTS.json').read_bytes()==(A/'REPAIR_REQUESTS.json').read_bytes()
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0';spec=importlib.util.spec_from_file_location('runner365',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J)
job=rd(R/'jobs/bavli_horayot_next349.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for d in job['common_documents']:assert h(Path(d['path']))==d['sha256']
canonical_before=(J/'CURRENT.json').read_bytes();bh=rd(V/'PREPARATION_RECEIPT.json')['base'];assert rd(J/'CURRENT.json')['snapshot_sha256']==bh=='56ff06916a963ebe9675d4e96df2e888b939a632bf4f87881115933deaded4f6';assert rd(J/'OWNER.json')==dict(owner=p2['owner'],epoch=p2['epoch'])
base=rd(J/'snapshots'/f'{bh}.json');assert h(J/'snapshots'/f'{bh}.json')==bh;assert len(base['proposals'])==17;s=m.empty()
for x in base['proposals']:
 f=J/'proposals'/f'{x}.json';assert h(f)==x;prev=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=prev+[x]
assert m.encoded(s)==m.encoded(base);baseids={r['id'] for r in base['records']};assert not {old,new,claim}&baseids
prev=s['proposals'];s=m.validate_apply(s,p2,segs,j);s['proposals']=prev+[ph];assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes();report=m.report(s,segs);assert set(report['completed_by_layer'].values())=={301}
sm={r['id']:r for r in s['records']};assert all(sm[r['id']]==r for r in base['records']);sc={(c['segment_id'],c['layer']):c for c in s['coverage']};assert all(sc[(c['segment_id'],c['layer'])]==c for c in base['coverage'])
for ob in o2:
 seg=segs[ob['segment_id']];assert ob['text_sha256']==hashlib.sha256(seg['text'].encode()).hexdigest()
 for z in ob['passes']:assert z['record_ids']==c2[(seg['id'],z['layer'])]['record_ids'];assert all(q in seg['text'] for q in z['evidence_quotes'])
e=r2[new]['evidence'][0];assert segs[e['segment_id']]['ref']=='Horayot 10a:19' and segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
assert r1[old]['content']['composition']=='atomic' and r2[new]['content']['composition']=='composite'
for n,v in rd(A/'MANIFEST.json')['files'].items():assert h(A/n)==v
for f,v in rd(A/'INTEGRITY.json')['pins'].items():assert h(Path(f))==v
assert (J/'CURRENT.json').read_bytes()==canonical_before
save('CHECKS.json',dict(status='PASS_NARROW362_R1_REPAIR',producer_manifest_sha256=h(V/'hash_manifest.json'),original362_manifest_sha256=h(A/'MANIFEST.json'),proposal_sha256=ph,candidate_sha256=ch,metadata_before=r1[old],metadata_after=r2[new],dependent_claim_before=r1[claim],dependent_claim_after=r2[claim],lineage=dep['draft_lineage'],unchanged_records=313,changed_coverage_cells=2,unchanged_coverage_cells=158,changed_observations=1,unchanged_observations=19,source_occurrence_audit_delta='Exact utterance-ID substitution and matching semantic_target.composition atomic-to-composite; no evidence change',native_readonly_replay='All17historical proposals plus corrected candidate; exact frozen bytes',candidate_proposals=len(s['proposals']),report=report,inherited_records_preserved=len(base['records']),canonical_before_after_identical=True,original_failure_preserved=True,prior_reservation_absence='Earlier Dec3 check found no v2 directory; that historical observation is retained and is not contradicted by this later freeze.',source349_chronology='Premature43reads, pause0annotations, prospective resume and both source reading versions remain preserved unchanged.',new_source_credit=0,canonical_mutations=0))
quals=rd(A/'VERDICT.json')['qualifications']
save('VERDICT.json',dict(verdict='ACCEPT_WITH_QUALIFICATIONS_CANDIDATE_ONLY',repair='362-R1 resolved by composite utterance; grouped claim content remains unchanged and non-atomic as disclosed.',proposal_sha256=ph,candidate_sha256=ch,all362_qualifications_preserved=quals,qualification_interpretation='362-U3 historical requires-repair wording is retained verbatim; only its utterance-composition requirement is now discharged by this verified correction. Remaining restrictions apply unchanged.',mandatory_inherited_qualifications=rd(V/'INHERITED_QUALIFICATION_INSTRUCTIONS.json'),blocking_repairs=[],scope='Narrow metadata/draft-lineage/dependency/coverage/observation audit and full native replay; no broad semantic reread.',new_source_credit=0,canonical_mutations=0,promotion_authorized=False,ml_eligible=False,admission=False))
(O/'REPORT.md').write_text('# Delegated365 narrow repair recheck\n\nACCEPT WITH QUALIFICATIONS, corrected candidate only.362-R1 is resolved: the voyage/provisions/shortage utterance is composite with a new draft ID, and its dependent claim link is updated.313records,158coverage cells and19observations are unchanged; only2cells and1observation change by ID substitution. Source occurrence audit changes that ID and its matching composition metadata.\n\nAll17historical proposals plus corrected candidate replay to exact frozen bytes with301completed per layer. Actual canonical281checkpoint remains unchanged. Original atomic-metadata failure and362freeze remain preserved. The earlier absence-of-v2 reservation is a true historical checkpoint.349premature-read/pause/resume chronology and reader corrections remain unchanged.\n\nAll inherited287/305/331/345 and362qualifications remain binding.362-U3 repair requirement is discharged only for utterance composition; grouped claim remains non-atomic and all other restrictions remain. No new source credit, canonical change, promotion, admission or eligibility.\n',encoding='utf8')
save('MANIFEST.json',dict(kind='immutable_delegated365_narrow_recheck',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}))
print('VERDICT',h(O/'VERDICT.json'));print('MANIFEST',h(O/'MANIFEST.json'))
