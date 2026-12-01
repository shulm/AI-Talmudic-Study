import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent
P=Path('F:/Sefaria_QA/tamid203_repair_20261201'); B=Path('F:/Sefaria_QA/tamid177_promoted_repair_20261130')
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid')
def rd(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins={P/'MANIFEST.json':'c28d56422b73e123caec51dde0232bf26ab807b802f0400a9f36efc79f1373ce',P/'repair_proposal.json':'a7db38ad94bde3e02c38ee13522ba74bbd3ae2fbc37cb44291c413dcad5b7258',P/'candidate_snapshot.json':'7b1834f6f2b54feea37e5680f5e396999e3ade229db844e96f99920c72df4db3',B/'ACCEPTED_SNAPSHOT.json':'13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3',B/'MANIFEST_FINAL.json':'a3ecc89c2aa1f510a1947235bfe05d972ab31ca1e3da572073fb2e994c26d7eb',T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0',T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json':'6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174',R/'delegated203/MANIFEST.json':'617a5969cdacc008af2ca9ce7ba4c80e05ec640c082ffa1eae5b3e1ec08a22fa',R/'readings/tamid_batch001.json':'6c18c9845856d5c04b2e57c0770d79e4a054137abd13eadcaec8264ad3bdc3db'}
for p,v in pins.items(): assert h(p)==v,(str(p),h(p))
for directory,manifest in [(P,'MANIFEST.json'),(B,'MANIFEST_FINAL.json'),(R/'delegated203','MANIFEST.json')]:
 for f in rd(directory/manifest)['files']: assert h(directory/f['path'])==f['sha256']
spec=importlib.util.spec_from_file_location('pinned_runner',T); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
j,segments=m.load(J); byref={v['ref']:v for v in segments.values()}
initial_current=rd(J/'CURRENT.json'); initial_owner=rd(J/'OWNER.json'); base=rd(B/'ACCEPTED_SNAPSHOT.json'); candidate=rd(P/'candidate_snapshot.json'); proposal=rd(P/'repair_proposal.json')
assert initial_current['snapshot_sha256']==h(B/'ACCEPTED_SNAPSHOT.json')
assert initial_owner==dict(owner=proposal['owner'],epoch=proposal['epoch'])
s=m.empty()
assert len(base['proposals'])==18
for ph in base['proposals']:
 p=B/'accepted_proposals'/f'{ph}.json'; assert h(p)==ph
 old=s['proposals']; s=m.validate_apply(s,rd(p),segments,j); s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
old=s['proposals']; computed=m.validate_apply(s,proposal,segments,j); computed['proposals']=old+[h(P/'repair_proposal.json')]
assert m.encoded(computed)==m.encoded(candidate) and m.sha(m.encoded(computed))==h(P/'candidate_snapshot.json')
br={r['id']:r for r in base['records']}; cr={r['id']:r for r in candidate['records']}
added=sorted(cr.keys()-br.keys()); removed=sorted(br.keys()-cr.keys()); changed=[i for i in br if i in cr and br[i]!=cr[i]]
assert added==['tamrepair203_two_gate_objection'] and not removed and not changed
bc={(c['segment_id'],c['layer']):c for c in base['coverage']}; cc={(c['segment_id'],c['layer']):c for c in candidate['coverage']}
assert bc.keys()==cc.keys()
changes=[k for k in bc if bc[k]!=cc[k]]; sid=byref['Tamid 26b:6']['id']
assert set(changes)=={(sid,'edges'),(sid,'reconciliation')}
for k in changes:
 assert cc[k]['record_ids']==bc[k]['record_ids']+added
 assert {x for x in cc[k] if cc[k][x]!=bc[k].get(x)}=={'record_ids','rationale','proposal_execution'}
for key in base:
 if key not in ['records','coverage','proposals']: assert base[key]==candidate[key]
edge=cr[added[0]]
assert edge['content']==dict(explicitness='source_explicit',relation='objection',source_id='tam002.two_gates',target_id='tam002.single_guard')
assert edge['release_state']=='valid' and edge['review_state']=='unreviewed' and edge['ml_eligible']==False
assert edge['evidence'][0]['quote']==byref['Tamid 26b:6']['text'][0:61]
dependencies=['tam002.two_gates','tam002.single_guard','tam002.adjacent','tam002.one_sufficient','tam002.adjacent_support','tam002.one_answer','tam002.wicket','tam002.wicket.p','tam002.judah.a','tam002.abaye.a','tam002.two_gates.p']
for d in dependencies: assert br[d]==cr[d]
for d in rd(P/'LINEAGE.json')['dependencies']: assert m.sha(m.encoded(cr[d['record_id']]))==d['record_sha256']
context=[byref[f'Tamid 26b:{n}'] for n in [5,6,7,8]]
evidence=dict(artifact_kind='independent_nonblind_candidate_only_source_recheck',reviewer='/root/compare_tamid203',prepared_by=proposal['execution']['agent_id'],candidate_sha256=h(P/'candidate_snapshot.json'),base_sha256=h(B/'ACCEPTED_SNAPSHOT.json'),proposal_sha256=h(P/'repair_proposal.json'),source_context=[dict(ref=x['ref'],segment_id=x['id'],start_char=0,end_char=len(x['text']),quote=x['text'],text_sha256=x['text_sha256']) for x in context],new_edge=edge,new_edge_record_sha256=m.sha(m.encoded(edge)),dependencies=[dict(record=cr[d],record_sha256=m.sha(m.encoded(cr[d]))) for d in dependencies],changed_cells=[dict(segment_id=k[0],layer=k[1],before=bc[k],after=cc[k],before_sha256=m.sha(m.encoded(bc[k])),after_sha256=m.sha(m.encoded(cc[k]))) for k in changes],independent_assessment={
 'source_extent':'The new evidence is exact 26b:6 code points [0,61): opening one-guard challenge, urminhi marker, and two-gates premise. It does not improperly extend Rabbi Judah\'s wicket detail or Abaye\'s answer into the objecting voice.',
 'direction_and_target':'two_gates is the counter-premise; single_guard is a question-form record of the challenged one-guard issue. Objection from this premise to that issue is coherent under the schema allowing edge endpoints to question records. It does not assert that the question itself is a false maintained proposition.',
 'resolution':'The rest of 26b:6 explicitly says Abaye: adjacent gates suffice with one guard looking both ways. Unchanged adjacent_support and one_answer retain this resolution, and the new uncertainty explicitly excludes maintained disagreement.',
 'attribution':'The objecting frame is anonymous; Rabbi Judah holds wicket detail and Abaye adjacency/sufficiency. No Rav/Rabbi Judah conflation or newly assigned named objector is introduced.',
 'context':'26b:5 is the repeated Moked lemma; 26b:7 begins the separate stone-tier inquiry, answered in 26b:8. No boundary expansion is needed for this edge.',
 'reader_errors':'203-R1 cockcrow overspecificity,203-R2 mixed holder lists,203-R3 omitted atomic twenty-two challenge remain preserved. Repair does not revise those frozen readings.',
 'scope':'Exactly one edge and two existing coverage cells; no claim, position, question, structure, source coverage, historical record, or eligibility changed.',
 'outcome':'203-P1 is substantively remedied in this detached candidate only.'},historical_restrictions=['203 original REWORK_TARGETED verdict remains immutable and true of base snapshot','No Yoma parallel narrative supplied; frozen abbreviated-export uncertainty preserved','Other177 review and any UYoma restriction are outside this repair and unchanged','No new source or comparison credit','No promotion authorization, admission, or eligibility'])
save('EVIDENCE.json',evidence)
assert initial_current==rd(J/'CURRENT.json') and initial_owner==rd(J/'OWNER.json')
save('VALIDATION.json',dict(status='PASS_DETACHED_CANDIDATE_MECHANICS',pins={str(p):v for p,v in pins.items()},manifest_files_verified=True,base_proposals_replayed=18,detached_proposals_applied=1,read_only_validate_apply=True,exact_candidate_match=True,added_records=added,removed_records=removed,changed_historical_records=changed,changed_coverage_cells=[dict(segment_id=k[0],layer=k[1]) for k in changes],owner_epoch_matches_current=initial_owner,owner_match_is_not_promotion_authorization=True,current_before=initial_current,current_after=rd(J/'CURRENT.json'),canonical_writes=0,preparer_pass_inherited=False))
save('VERDICT.json',dict(verdict='ACCEPT_DETACHED_TARGETED_REPAIR_ONLY',finding='203-P1',status='REMEDIED_IN_CANDIDATE_NOT_YET_CANONICAL',base_snapshot_sha256=h(B/'ACCEPTED_SNAPSHOT.json'),proposal_sha256=h(P/'repair_proposal.json'),candidate_snapshot_sha256=h(P/'candidate_snapshot.json'),independent_nonblind_source_recheck=True,unresolved_repair_issues=[],original203_verdict_preserved=True,remaining_requirements=['Explicit coordinator promotion authority under existing owner/epoch controls','At actual submission verify exact reviewed semantic payload/proposal identity and unchanged base, or re-review any rebind/change','After authorized promotion independently confirm actual accepted proposal and full successor chain reproduce reviewed candidate identity','Retain prior reader corrections, UYoma and all other historical restrictions','No admission or task eligibility follows from this candidate verdict'],promotion_authorized=False,admission=False,ml_eligible=False,new_source_credit=0,new_comparison_credit=0,human_certification=False))
(O/'REPORT.md').write_text('''# Detached 203-P1 recheck — delegated220

**ACCEPT_DETACHED_TARGETED_REPAIR_ONLY.** Independently read 26b:5–8 and the unchanged dependency records. The exact new objection edge from `tam002.two_gates` to question-form `tam002.single_guard` correctly represents the anonymous ורמינהי challenge. Its [0,61) evidence includes the counter-premise without attributing Rabbi Judah's detail or Abaye's reply to the objector. Existing adjacency support and one-guard answer remain unchanged; the new uncertainty excludes a maintained dispute.

All requested pins and packet hashes passed. The pinned runner independently replayed the 18-proposal base and applied the detached proposal read-only, exactly reproducing candidate `7b1834f6f2b54feea37e5680f5e396999e3ade229db844e96f99920c72df4db3`. The diff contains one added edge and two coverage-cell updates, no changed historical records or other snapshot fields besides proposal lineage. Current canonical pointer remains the base `13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3`; owner/epoch match is not authorization.

203-P1 is remedied only in this candidate. Original203 verdict, reader corrections, abbreviated Yoma uncertainty/UYoma restrictions, and all unrelated limitations remain. No new source/comparison credit, promotion authorization, admission, eligibility, or human certification. Actual submitted successor still requires explicit authority, proposal/semantic identity and accepted-chain confirmation. `EVIDENCE.json` retains exact per-ref source quotations, dependency record hashes, before/after coverage cells and independent reasoning.
''',encoding='utf8')
save('MANIFEST.json',dict(artifact_kind='delegated220_detached_independent_recheck',files=[dict(path=p.name,bytes=p.stat().st_size,sha256=h(p)) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print(json.dumps(dict(verdict=rd(O/'VERDICT.json')['verdict'],manifest_sha256=h(O/'MANIFEST.json'),verdict_sha256=h(O/'VERDICT.json'))))
