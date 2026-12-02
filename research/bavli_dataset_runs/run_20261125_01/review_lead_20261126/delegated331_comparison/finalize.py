exec(compile((__import__('pathlib').Path(__file__).parent/'prepare.py').read_text('utf-8-sig'),'prepare.py','exec'))
seg=byref['Horayot 9a:10'];ids=[r['id'] for r in p['records'] if '9a_10_certain_court' in r['id']];assert len(ids)==4
q=seg['text'];start=q.rindex('וב"ד פטורין');assert start==83
request=dict(id='331-R1',severity='blocking_semantic_evidence',ref=seg['ref'],segment_id=seg['id'],record_ids=ids,problem='All four definite-guilt-offering court-exemption records point to the first repeated phrase at [35,46), inside the conditional-guilt-offering clause. Literal quote identity passes but this is the wrong occurrence for their asham-vadai conditions.',source_text=q,incorrect_evidence=dict(start_char=35,end_char=46,quote=q[35:46]),correct_evidence=dict(start_char=83,end_char=94,quote=q[83:94]),preferred_context_evidence=dict(start_char=47,end_char=94,quote=q[47:94]),requested_action='Create new IDs with explicit supersedes for all four records; anchor the definite-offering clause or its final court-exemption occurrence, update links, typed claim references, coverage and source-pass observations, repair dependency closure, and freeze a new detached candidate and receipt. Preserve all original artifacts. No source-only files are required for this repair.',acceptance='All four new evidence spans address the final definite-offering clause; exact quote, active foreign keys, coverage, source observations and full native historical-plus-candidate replay pass. Inherited six qualifications remain unchanged.')
inherited={str(n):rd(P/f'INHERITED_REVIEW{n}_QUALIFICATIONS.json') for n in [287,305]}
save('REPAIR_REQUESTS.json',dict(status='BLOCKING_REPAIR_REQUIRED',candidate_sha256=h(P/'candidate_snapshot.json'),proposal_sha256=h(P/'proposal.json'),requests=[request],mandatory_inherited_qualifications=inherited,restrictions='Producer-safe source and producer evidence only. No promotion or new credit. Preserve all 287-U1/U2/U3 and305-U1/U2/U3.'))
print('REPAIR_REQUESTS',h(O/'REPAIR_REQUESTS.json'))
pm={r['id']:r for r in p['records']};am={r['id']:r for r in a['records']};am0={r['id']:r for r in a0['records']};pc={(c['segment_id'],c['layer']):c for c in p['coverage']};ac={(c['segment_id'],c['layer']):c for c in a['coverage']}
prefix='hor20261202c5_'
M={}
def put(k,v):M['h319.'+k]=[prefix+x for x in v.split()]
# Explicit semantic mappings, including many-to-one compression and cross-layer representations.
for line in '''c6a 9a_6_leachat_hypothesis
c6b 9a_6_akiva_prince_counter
c7 9a_7_abaye_rava_distinguish
c8 9a_8_final_location 9a_8_tenth_all 9a_8_alternative_location
c9a 9a_9_ordinary_individual
c9b 9a_9_ordinary_prince
c9c 9a_9_ordinary_priest_court
c9d 9a_9_idol_three
c9e 9a_9_idol_court
c10a 9a_10_doubt_individual_prince
c10b 9a_10_doubt_priest_court
c10c 9a_10_certain_three
c10d.v2 9a_10_certain_court
c11a 9a_11_variable_court
c11b 9a_11_variable_three
c11c 9a_11_shimon_priest_temple
c11d 9a_11_variable_offering
c11e 9a_11_eliezer_prince_goat
c12a 9a_12_shimon_doubt
c12b 9a_12_shimon_doubt
c12c 9a_12_shimon_certain
c12d.v2 9a_12_shimon_certain
c13a 9a_13_shimon_court_three
c13b 9a_13_shimon_prince_priest
c13c 9a_13_shimon_prince_priest
c13d 9a_13_shimon_prince_priest
c13e 9a_13_shimon_variable_exempt
c13f 9a_13_shimon_variable_exempt
c14a 9a_14_first_inference
c14b 9a_14_last_inference
cB1 9b_1_conflict
cB2a 9b_2_poverty_distinction
cB2b 9b_2_shimon_akiva_poorest
cB2c 9b_2_shimon_diff_poor
cB3 9b_3_offering_equal 9b_3_priest_not_equal
cB4a 9b_4_prince_yk
cB4b 9b_4_priests_year
cB5 9b_5_rava_sin_offering 9b_5_kahal_individuals
cB6 9b_6_johanan_eliezer_scope
cB6r 9b_6_temple_karet
cB7a 9b_7_substitute_premise
cB7b 9b_7_pappa_all_hypothesis 9b_7_q_bull_omitted
cB7c 9b_7_omission_support_scope
cB8a 9b_8_huna_alternative
cB8b 9b_8_q_akiva_bull
cB8c 9b_8_no_further
cB9a 9b_9_johanan_no_asham
cB9b 9b_9_tanna_asham
cB9c 9b_9_sheshet_eliezer
cB9d 9b_9_sheshet_eliezer
cB9e 9b_9_kashya
cB11a 9b_11_priest_sin_then_retire
cB11b 9b_11_prince_sin_then_retire
cB11c 9b_11_priest_retire_then_sin
cB11d 9b_11_prince_retire_then_sin
q6 9a_6_q_leachat
q7 9a_7_q_why_meachat
q14 9a_14_q_internal
qB3 9b_3_q_temple_exempt
qB4a 9b_4_q_prince_equal
qB4b 9b_4_q_priests_yk
qB5 9b_5_q_priest_year
qB8 9b_8_q_huna_alternative
qB9 9b_9_q_johanan_conflict
q11.v2 9a_11_q_variable_kind
qB8r.v2 9b_8_q_akiva_bull
e6 9a_6_counter_support_question 9a_6_question_objects_hypothesis
e7 9a_7_distinction_answers
e8 9a_8_location_answers
e11 9a_11_temple_qualifies_three
e14a 9a_14_first_from_clause
e14b 9a_14_first_support_question 9a_14_last_support_question 9b_1_conflict_targets_first
eB1 9b_1_conflict 9b_1_conflict_targets_first 9b_1_conflict_targets_last 9b_2_distinction_resolves
eB2 9b_2_distinction_answers 9b_2_distinction_resolves
eB2f 9b_2_poorest_qualifies_last 9a_14_last_from_clause
eB3 9b_3_hezekiah_answers
eB4q 9b_4_prince_question_targets
eB4a 9b_4_prince_answer
eB4bq 9b_4_priests_question_targets
eB4b 9b_4_priests_answer
eB5q 9b_5_year_objects
eB5 9b_5_rava_corrects_criterion
eB6 9b_6_johanan_qualifies_m
eB6r 9b_6_karet_support_scope
eB7 9b_7_pappa_support_johanan
eB7a 9b_7_substitute_support_question
eB8a 9b_8_huna_objects_omission
eB8b 9b_8_bull_rejects_alternative
eB8c 9b_8_closure_supports_bull 9b_8_bull_rejects_alternative
eB9a 9b_9_sheshet_identifies
eB9b 9b_9_sheshet_eliezer
eB9q 9b_9_question_objects_identification
eB9e 9b_9_kashya_marks_unresolved
e11q.v2 9a_11_variable_kind_answers
eB8r.v2 9b_8_bull_rejects_alternative
a6 9a_6_akiva_prince_counter_a
a7 9a_7_abaye_rava_distinguish_a
a11s 9a_11_shimon_priest_temple_a
a11e 9a_11_eliezer_prince_goat_a
a12 9a_12_shimon_doubt_a 9a_12_shimon_certain_a
a13 9a_13_shimon_court_three_a 9a_13_shimon_prince_priest_a 9a_13_shimon_variable_exempt_a
aB2 9b_2_poverty_distinction_a 9b_2_shimon_akiva_poorest_u 9b_2_shimon_diff_poor_u
aB3 9b_3_q_temple_exempt_a 9b_3_hezekiah_verse_a 9b_3_offering_equal_a 9b_3_priest_not_equal_a
aB3s 9b_3_q_temple_exempt 9a_11_shimon_priest_temple_a
aB5 9b_5_rava_sin_offering_a 9b_5_kahal_individuals_a
aB6 9b_6_johanan_eliezer_scope_a 9b_6_temple_karet_a
aB7 9b_7_pappa_all_hypothesis_a 9b_7_substitute_premise_a 9b_7_q_bull_omitted_a 9b_7_omission_support_scope_a
aB8 9b_8_q_huna_alternative_a 9b_8_huna_alternative_a
aB8p 9b_8_q_akiva_bull_a
aB6e 9b_6_johanan_eliezer_scope 9a_11_eliezer_prince_goat_a
aB8k 9b_8_huna_alternative 9b_8_q_huna_alternative
aB9y 9b_9_johanan_no_asham 9b_9_johanan_no_asham_a 9b_9_johanan_no_asham_p
aB9e 9b_9_johanan_no_asham
 aB9t 9b_9_tanna_asham_a
 aB9s 9b_9_sheshet_eliezer_a'''.splitlines():
 x=line.split();put(x[0],' '.join(x[1:]))
notes=[
'לאחת all-or-none is a rejected transfer; Akiva ruler testimony exception is retained. Counterexample objection is represented through question-support and objection edges, not identical edge endpoints.',
'Abaye AND Rava jointly explain מאחת/לאחת; neither dispute nor anonymous alternative. Anonymous follow-up is distinct from named answer. Reader whole-segment anonymous attribution is overbroad unless scoped to follow-up.',
'Final tenth-ephah placement, all-tier implication and hypothetical alternative placements retained in three producer claims versus one reader composite. No transfer to לאחת.',
'Ordinary karet/sin-offering conditions, actor-specific offerings and idolatry offerings retained. Reader translates כשבה ושעירה as alternatives; producer preserves literal conjunction without adjudication. Keep conditional prerequisites and occurrence distinctions.',
'BLOCKING R1: asham vadai court-exemption family uses earlier asham talui repeated phrase [35,46), not correct final [83,94). Semantic proposition is right; evidence occurrence is wrong. Reader initial same error and v2 correction retained separately.',
'Court/general liability attribution boundary before דברי ר״ש remains unsettled. Priest temple exception and Eliezer ruler-goat scope retained. Explicit offering question and answer edge exist, although producer variable-offering position question_id is null; not equivalent FK linkage.',
'Shimon explicit baraita repeats the Mishnah as another occurrence. Producer combines individual/ruler liability with priest/court exemption within two offering-specific claims; v2 reader correct court-definite anchor maps to full producer definite clause.',
'Shimon baraita court, ruler and priest rules and exceptions all retained in composite producer claims. Poorest-tier distinction concerns priest, not a new limitation of court exemption or erasure of ruler testimony exception. Conditions must be read jointly across 13–9b2.',
'Both implications form one apparent contradiction. Producer represents source support into a question, reader direct objection/qualification edges; graph paths differ. Later poverty distinction reconciles rather than repeals either clause.',
'קשיין אהדדי is local apparent conflict, resolved immediately at9b2. Reader unresolved_outcome label is a provisional stage only; producer explicit objection endpoints plus following local_resolution are more specific.',
'Rav Huna son of Rav Yehoshua reconciles poverty versus lowest poverty. Reader assigns comparative reports to explanatory speaker, producer assigns Shimon as reported holder with speaker in utterance/local status. No identity with Rav Huna son of Rav Natan at9b8. Agreement/disagreement with Akiva is tier- and offense-specific.',
'Hezekiah explains Shimon; verse, initial equal-offering criterion and exemption are split by producer. Initial formulation is corrected at9b5, exemption survives. Shimon target authority appears in question and prior explicit attribution; no new local standalone holder attribution.',
'Ruler/Yom Kippur and priests/year replies answer separate anonymous objections. Their premises feed the next objection, not a final universal offering criterion.',
'Rava corrects offering equality to sin-offering equality with individuals. Generic preceding priest objection is not expanded with external examples. ומאי ניהו קהל is retained as exposition; continuation attribution to Rava remains contextual rather than newly named speech.',
'Yohanan scopes Eliezer to temple impurity because karet resembles fixed offering. Holder/interpreter distinction is in claim content and prior attribution; source-only separate Eliezer attribution is not a separate local producer record. Analogy does not decide asham talui.',
'Rav Pappa supplies substitution premise and omission argument for temple-only scope. Producer turns the should-have-taught premise into explicit rhetorical question with rejected broad-scope hypothesis. Both remain local argument, not an adopted all-offense rule.',
'Rav Huna son of Rav Natan challenges Rav Pappa; proposed agreement with Akiva is rejected alternative, not established Eliezer attribution. Pappa reply is inferred by turn-taking. Rhetorical bull question carries reader paraphrased negative claim without separate producer claim/position. ותו לא מידי is local close, not resolution of next unit.',
'Yohanan reports Eliezer concession; unnamed reciter addresses Rav Sheshet; Sheshet proposes Eliezer identification using karet rationale. Distinguish reported holder from reporter and recipient from lineage. Producer compresses rationale/support into identification claim, no independent support edge. Final קשיא unresolved: reader answer-set none versus producer partial is retained, not treated as an existing answer.',
'Editorial hadran, with utterance and anonymous formula attribution. Zero legal claims/questions/positions/edges justified; neither sage nor legal conclusion.',
'Four actor/order combinations retained. Prior-to-retirement versus after-retirement sin changes ruler offering, not priest bull. Source context9b12–10a4 explains;10a5ff introduces preappointment cases separately. Reader closed extended context structure and producer open-right core structure are compatible scopes, not identical boundaries.'
]
assert len(notes)==20
# Positions map to the corresponding producer position, or explicit rhetorical representation when no position is asserted.
for r in a['records']:
 if r['layer']=='positions' and r['content']['claim_id'] in M:
  M[r['id']]=[k+'_p' if k+'_p' in pm else k for k in M[r['content']['claim_id']]]
# Structures and utterances use verified source interval overlap after the manual voice/structure inspection above.
for r in a['records']:
 if r['layer'] in ['structure','utterances']:
  M[r['id']]=[x['id'] for x in p['records'] if x['layer']==r['layer'] and any(e['segment_id']==f['segment_id'] and max(e['start_char'],f['start_char'])<min(e['end_char'],f['end_char']) for e in r['evidence'] for f in x['evidence'])]
 if r['id'].startswith('h319.anon.'):
  ref='Horayot '+r['id'].split('anon.')[1];sid=byref[ref]['id'];M[r['id']]=[x['id'] for x in p['records'] if x['layer']=='attributions' and x['content']['role']=='anonymous' and any(e['segment_id']==sid for e in x['evidence'])]
# Preserve context records separately; absence from producer core cannot count as omission.
items=[]
for r in a['records']:
 refs=list(dict.fromkeys(segs[e['segment_id']]['ref'] for e in r['evidence']));core=[ref for ref in refs if ref in job['core_refs']]
 if core:assert r['id'] in M,r['id']
 targets=M.get(r['id'],[]);assert all(k in pm for k in targets)
 items.append(dict(reader_id=r['id'],reader_record=r,core_refs=core,context_refs=[ref for ref in refs if ref not in core],producer_ids=targets,producer_records=[pm[k] for k in targets],mapping_kind='explicit semantic correspondence; compression, cross-layer representation and relation-path differences retained; not asserted identity' if r['layer'] not in ['structure','utterances'] else 'manually reviewed source-interval/voice correspondence',disposition='BLOCKING_WRONG_OCCURRENCE' if any(k in ids for k in targets) else 'CONTEXT_ONLY_ZERO_CREDIT' if not core else 'BOUNDED_CORRESPONDENCE_WITH_QUALIFICATIONS',notes=[notes[job['core_refs'].index(ref)] for ref in core]))
obs=rd(P/'source_pass_observations.json');oc={}
for ob in obs:
 seg=segs[ob['segment_id']];assert ob['text_sha256']==hashlib.sha256(seg['text'].encode()).hexdigest()
 for z in ob['passes']:
  key=(seg['id'],z['layer']);assert key not in oc;oc[key]=z;assert z['record_ids']==pc[key]['record_ids'];assert all(q in seg['text'] for q in z['evidence_quotes'])
assert len(oc)==160 and set(oc)==set(pc)
cells=[]
for ref,note in zip(job['core_refs'],notes):
 seg=byref[ref]
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  key=(seg['id'],layer);c=pc[key];rc=ac[key]
  cells.append(dict(ref=ref,layer=layer,source_text=seg['text'],reader_coverage=rc,producer_coverage=c,producer_records=[pm[k] for k in c['record_ids']],mapped_source_items=[x['reader_id'] for x in items if ref in x['core_refs'] and x['reader_record']['layer']==layer],producer_observation=oc[key],comparison_observation=note,disposition='BLOCKING_R1' if ref=='Horayot 9a:10' and layer in ['utterances','claims','attributions','positions','reconciliation'] else 'REVIEWED_WITH_QUALIFICATIONS',zero_disposition='No independent local '+layer+' record required in this source segment; incoming relations and neighboring questions are preserved in their own source cells. Hadrian formula is nonlegal; assertions without explicit question do not require invented questions.' if not c['record_ids'] else None))
initial_changes=[dict(initial_record=am0[r['supersedes']],replacement_record=r) for r in a['records'] if r.get('supersedes')]
assert len(initial_changes)==6
new=[r for r in a['records'] if r['id'] not in am0 and not r.get('supersedes')];assert len(new)==4
save('READER_RECONCILIATION.json',dict(provenance='NONBLIND comparator; no source-first credit',items=items,initial_records=a0['records'],initial_reading_sha256=h(D/'initial_reading.json'),v2_sha256=h(D/'source_only_reading_v2.json'),supersessions=initial_changes,new_v2_records=new,corrections=rd(D/'corrections_v2.json'),context_credit=0))
save('CELL_COMPARISON.json',dict(cells=cells,context_credit=0,notes='Exact source records and producer target records preserved; explicit correspondence does not erase missing standalone typed records or differing graph paths. Source-pass prose is not certification.'))
# Inverse inventory ensures every producer record is visible, including refinements absent from source-only record IDs.
covered={k for x in items for k in x['producer_ids']}
save('PRODUCER_INVENTORY.json',dict(records=[dict(record=r,source_correspondence=[x['reader_id'] for x in items if r['id'] in x['producer_ids']],disposition='Mapped above' if r['id'] in covered else 'Additional decomposition or relation; manually inspected in source cells and ref observations') for r in p['records']],records_count=len(p['records'])))
quals=[dict(id='331-U1',refs=['Horayot 9a:9','Horayot 9a:11','Horayot 9a:13','Horayot 9b:2'],restriction='Preserve literal כשבה ושעירה and unsettled boundary of דברי רבי שמעון. Poverty-tier reconciliation concerns priest; do not narrow court exemption or erase prince testimony exception from compressed clauses. Null position question_id at9a11 is not complete question-FK coverage, although answer edge exists.'),dict(id='331-U2',refs=['Horayot 9b:2','Horayot 9b:3','Horayot 9b:5','Horayot 9b:6','Horayot 9b:8','Horayot 9b:9'],restriction='Reported-holder versus explanatory-speaker roles are represented differently and sometimes only in prose. Do not export absent local standalone attribution as a complete typed transmission graph. Preserve inferred turn-taking and continuation attribution as contextual. Unnamed reciter-to-Sheshet is recipient frame, not established lineage.'),dict(id='331-U3',refs=['Horayot 9b:1','Horayot 9b:8','Horayot 9b:9'],restriction='9b1 apparent contradiction resolves at9b2;9b8 local close does not resolve9b9. Final קשיא has no answer despite producer answer_set_status partial. Rhetorical bull answer and identification rationale are compressed across layers; missing separate claim/position/support edge must remain visible, not counted as exact typed equivalence.')]
save('VERDICT.json',dict(verdict='REPAIR_REQUIRED_CANDIDATE_ONLY',blocking_findings=[request],qualifications=quals,inherited_qualification_sha256={n:h(P/f'INHERITED_REVIEW{n}_QUALIFICATIONS.json') for n in [287,305]},core_count=20,cells=160,producer_records=316,reader_initial_records=216,reader_v2_records=220,supersessions=6,new_v2_records=4,source_context_credit=0,new_source_credit=0,canonical_mutations=0,promotion_authorized=False,admission=False,ml_eligible=False,comparison_effort_recommendation='Bounded repair of four wrong-occurrence records and full dependency/coverage/observation/replay revalidation; no new source credit. Recompare only changed semantic family plus affected graph closure; preserve this failed candidate and all alternatives.',limitations=['NONBLIND comparison after both freezes','Exposure claims are declarations, not telemetry','No external commentary/textual-witness adjudication','No exact record-count equivalence; typed omissions/compressions disclosed']))
save('VALIDATION.json',dict(status='TECHNICAL_PASS_SEMANTIC_REPAIR_REQUIRED',native_replay='16 historical proposals plus candidate byte-identical',source_item_count=len(items),cells=len(cells),producer_records=len(p['records']),producer_zero_cells=sum(not c['record_ids'] for c in p['coverage']),producer_observation_cells=len(oc),supersessions=len(initial_changes),new_records=len(new),all_core_records_mapped=True,canonical_mutations=0,initial_failed_setup='First script referenced nonexistent intake immutable_manifest.json; corrected path to actual MANIFEST.json before successful independent verification; no input mutation.'))
(O/'REPORT.md').write_text('# Delegated331 nonblind comparison\n\nREPAIR REQUIRED, candidate only. All20cores Horayot9a:6–9b:11,160cells,220active reader records and316producer records inspected. Both source freezes and producer receipt verified; pinned runner independently replayed16historical proposals and candidate to exact frozen bytes.\n\nR1: four producer definite-guilt court-exemption records at9a:10 cite the earlier identical phrase in the conditional-guilt clause [35,46), instead of final definite clause [83,94). Correct proposition does not rescue wrong occurrence. Supersede all four, update dependency/coverage/observations, freeze and replay a new detached candidate. Producer-safe instructions are REPAIR_REQUESTS.json.\n\nPreserve216initial records,6supersessions and4new v2question/relation records. Exact semantic mappings disclose compressed clauses, changed graph paths and absent standalone typed representations; they do not assert equality. Source attribution differences and unresolved alternatives remain in the reconciliation. All six inherited qualifications remain mandatory. Additional restrictions concern attribution boundary, tier scope, reporter/holder distinctions, rhetorical replies and final unresolved קשיא.\n\nNo canonical changes, promotion, admission, eligibility or new source credit. Context earns zero. Recommend bounded comparison effort after repair, not another source-credit increment.\n',encoding='utf8')
# Recheck frozen inputs at finish; never modify canonical state.
for f,v in pins.items():assert h(f)==v
assert rd(J/'CURRENT.json')['snapshot_sha256']==bh
save('MANIFEST.json',dict(kind='immutable_delegated331_nonblind_comparison',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}))
print('VERDICT',h(O/'VERDICT.json'));print('MANIFEST',h(O/'MANIFEST.json'))
