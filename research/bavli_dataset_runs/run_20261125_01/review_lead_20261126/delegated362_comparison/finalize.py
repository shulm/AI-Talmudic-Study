exec(compile((__import__('pathlib').Path(__file__).parent/'prepare.py').read_text('utf-8-sig'),'prepare.py','exec'))
uid='hor20261202c6_10a_19_voyage_provisions_u';u=pm[uid];assert u['content']['composition']=='atomic';e=u['evidence'][0]
request=dict(id='362-R1',severity='targeted_composition_metadata',refs=['Horayot 10a:19'],record_ids=[uid],problem='Utterance covering travel, Gamliel bread, Yehoshua bread/flour and Gamliel shortage/reliance is explicitly multi-proposition, but content.composition is atomic.',source_evidence=e,current_content=u['content'],requested_action='Represent this multi-part narrative utterance as composite, or split it into appropriately bounded atomic utterances. Preserve all four narrative propositions and their distinctions. Keep narrative attribution anonymous, reply-speaker inference and variant uncertainty unchanged. Freeze an additive detached correction with explicit draft lineage and complete changed-dependency/coverage/observation inventory; do not overwrite original candidate or insert it canonically. The minimal correction is composition=composite; no broad source re-extraction is requested.',acceptance='Correct composition metadata, preserved full narrative meaning, exact source offsets and active dependency closure, coverage/observations and independent pinned native replay. Grouped narrative claim remains disclosed as composite content, not four independent atomic claim records.')
save('REPAIR_REQUESTS.json',dict(status='TARGETED_REPAIR_REQUIRED',proposal_sha256=h(P/'proposal.json'),candidate_sha256=h(P/'candidate_snapshot.json'),requests=[request],mandatory_inherited_qualifications=inherited,restrictions='Producer-safe original source and producer evidence only. Preserve287/305/331/345 restrictions and five reader-zero omissions. No new source credit, promotion or canonical mutation.'))
print('SAFE_REPAIR',h(O/'REPAIR_REQUESTS.json'))
sm={r['id']:r for r in s['records']};ac={(c['segment_id'],c['layer']):c for c in a['coverage']};pc={(c['segment_id'],c['layer']):c for c in p['coverage']};M={};pref='hor20261202c6_'
def put(k,v):M['s349.'+k]=[pref+x for x in v.split()]
for line in '''c.priest.after 10a_1_retired_priest_premise
c.parallel 10a_1_paired_teaching
c.ruler.after 10a_1_prince_order_reason
c.priest.sin.before.departure.v2 10a_1_paired_teaching
c.former.verse 10a_2_priest_retirement_verse
c.former.kal 10a_3_exclude_retired_hypothesis
c.priest.error 10a_3_priest_instruction_premise
c.former.override 10a_3_priest_verse_rebuttal
c.ruler.unwitting.action.v2 10a_3_prince_act_premise
c.former.ruler.kal 10a_4_priest_inclusion_premise 10a_4_prince_act_second 10a_4_prince_retired_hypothesis
c.former.ruler.no 10a_4_prince_verse_limit
c.mishnah.ordinary 10a_5_before_appointment
c.shimon.aware.before 10a_5_shimon_known_before
c.shimon.aware.after 10a_5_shimon_known_after
c.king 10a_6_prince_is_king
c.king.no.superior 10a_6_king_no_superior
c.priest.prior.verse 10a_7_priest_prior_verse
c.priest.prior.kal 10a_8_prince_no_prior_premise 10a_8_priest_no_act_premise 10a_8_priest_prior_kal
c.priest.prior.distinction 10a_9_retirement_difference
c.priest.prior.possible 10a_9_priest_prior_possible
c.priest.prior.final 10a_9_priest_prior_final
c.ruler.prior.verse 10a_10_prince_prior_verse
c.ruler.prior.kal 10a_11_priest_retired_prior_premise 10a_11_prince_retired_no_premise 10a_11_prince_prior_kal
c.ruler.prior.distinction 10a_12_act_difference
c.ruler.prior.possible 10a_12_prince_prior_possible
c.ruler.prior.final 10a_12_prince_prior_final
c.decree.hypothesis 10a_13_decree_hypothesis
c.decree.no 10a_13_conditional_priest 10a_13_conditional_prince
c.judah.lesions 10a_15_judah_tidings
c.shimon.forced 10a_15_shimon_oness
c.decree.reason 10a_15_decree_analogy_reason 10a_15_if_required
c.lesions.after.speech 10a_16_negaim_from_speech
c.lesions.zav.kal 10a_16_both_impurities 10a_16_zav_from_speech 10a_16_time_analogy
c.zav.forced.no 10a_17_zav_no_oness
c.lesions.forced.yes 10a_17_negaim_oness
c.lesions.limit.verse 10a_17_time_final
c.rava.winds 10a_17_rava_spirits
c.pappa.magic 10a_17_pappa_sorcery
c.sick.ruler 10a_18_illness_initial
c.leprous.ruler 10a_18_leprous_prince
c.king.leprosy.verse 10a_18_king_leprosy_verse
c.king.servant 10a_18_service_inference
c.ship.travel 10a_19_voyage_provisions
c.ship.shortage 10a_19_voyage_provisions
c.ship.provisions.v2 10a_19_voyage_provisions
c.ship.yehoshua.provisions.v2 10a_19_voyage_provisions
c.ship.star 10a_19_star_report
c.ship.precaution 10a_19_possible_star
q.redundancy 9b_12_q_redundancy
q.former.priest 10a_2_q_retirement_source
q.former.ruler 10a_4_q_prince_retired
q.preappointment 10a_5_before_appointment 10a_5_shimon_known_before 10a_5_shimon_known_after
q.ruler.definition 10a_6_q_prince_definition
q.prior.source 10a_7_q_prior_source
q.decree 10a_13_q_decree
q.decree.why 10a_14_q_why_decree
q.forced.lesions 10a_16_q_oness
q.forced.meaning 10a_16_q_oness 10a_17_rava_spirits 10a_17_pappa_sorcery
q.sick.ruler 10a_18_q_illness
q.ship.foresight 10a_19_q_provisions
e.redundancy 10a_1_paired_answer
e.former.answer 10a_2_verse_answers
e.former.override 10a_3_verse_rejects_exclusion
e.former.repeat 10a_3_repeat_answers 10a_2_verse_answers
e.ruler.no 10a_4_limit_answers
e.ruler.kal.no 10a_4_limit_rejects
e.shimon.branch 10a_5_knowledge_distinction
e.shimon.v.first 10a_5_shimon_qualifies
e.king.answer 10a_6_king_answers
e.king.qualification 10a_6_criterion_support_king
e.prior.source 10a_7_prior_verse_answers
e.prior.distinction 10a_9_difference_objects_kal
e.prior.no 10a_9_verse_rejects_prior
e.parallel.prior 10a_10_parallel_priest
e.ruler.prior.distinction 10a_12_act_objects_kal
e.ruler.prior.final 10a_12_verse_rejects_possible
e.decree.answer 10a_13_conditional_answer
e.decree.reject 10a_13_conditional_objects_decree
e.decree.quoted 10a_14_q_why_decree_u 10a_14_why_targets_hypothesis
e.decree.reason 10a_15_reason_answers_why
e.decree.precedent 10a_15_judah_analogy_reason
e.forced.challenge 10a_16_q_oness
e.zav.distinction 10a_17_negaim_objects_time
e.lesions.proof 10a_17_time_verse_supports
e.rava.answer 10a_17_rava_answers
e.pappa.answer 10a_17_pappa_answers
e.rava.qualify 10a_17_rava_limits_shimon
e.pappa.qualify 10a_17_pappa_limits_shimon
e.sick.challenge 10a_18_illness_question_objects
e.sick.resolve 10a_18_leprosy_answers
e.sick.qualify 10a_18_leprosy_limits
e.sick.proof 10a_18_verse_supports_leprosy
e.king.service.v2 10a_18_verse_supports_service
e.ship.answer 10a_19_possibility_answers
e.ship.reason 10a_19_star_supports_precaution
e.service.analogy 10a_19_story_illustrates_service
a.anon.redundancy 9b_12_q_redundancy_a 10a_1_retired_priest_premise_a 10a_1_prince_order_reason_a 10a_1_paired_teaching_a
a.baraita.former 10a_2_priest_retirement_verse_a 10a_3_prince_act_premise_a 10a_3_priest_instruction_premise_a 10a_3_exclude_retired_hypothesis_a 10a_3_priest_verse_rebuttal_a
a.shimon.mishnah 10a_5_shimon_known_before_a 10a_5_shimon_known_after_a
a.mishnah.anon 10a_5_before_appointment_a
a.king.anon 10a_6_prince_is_king_a 10a_6_king_no_superior_a
a.prior.baraita 10a_7_priest_prior_verse_a 10a_8_prince_no_prior_premise_a 10a_8_priest_no_act_premise_a 10a_8_priest_prior_kal_a 10a_9_retirement_difference_a 10a_9_priest_prior_possible_a 10a_9_priest_prior_final_a
a.ruler.prior.baraita 10a_10_prince_prior_verse_a 10a_11_priest_retired_prior_premise_a 10a_11_prince_retired_no_premise_a 10a_11_prince_prior_kal_a 10a_12_act_difference_a 10a_12_prince_prior_possible_a 10a_12_prince_prior_final_a
a.decree.baraita 10a_13_decree_hypothesis_a 10a_13_conditional_priest_a 10a_13_conditional_prince_a
a.judah 10a_15_judah_tidings_a
a.shimon.lesions 10a_15_shimon_oness_a
a.anon.decree.reason 10a_15_decree_analogy_reason_a 10a_15_if_required_a
a.lesions.baraita 10a_16_negaim_from_speech_a 10a_16_both_impurities_a 10a_16_zav_from_speech_a 10a_16_time_analogy_a 10a_17_zav_no_oness_a 10a_17_negaim_oness_a 10a_17_time_final_a
a.rava 10a_17_rava_spirits_a
a.pappa 10a_17_pappa_sorcery_a
a.sick.baraita 10a_18_illness_initial_a
a.avdimi 10a_18_leprous_prince_a 10a_18_king_leprosy_verse_a
a.ship.question 10a_19_q_provisions_a
a.ship.answer 10a_19_star_report_a 10a_19_possible_star_a'''.splitlines():
 z=line.split();put(z[0],' '.join(z[1:]))
notes=[
'Cross-page question and retired-priest premise continue into10a1. Reader positions zero only because its position anchor is on next page; producer multi-segment position is source-supported. Continuation direction differs between reader and producer; neither direction is silently normalized.',
'Priest after-departure premise, ruler after-departure ordinary offering, prior-sin priest bull and editorial parallel rationale preserved. Reader separate new premise maps to composite paired-teaching claim. Square brackets preserved. Anonymous continuation represented locally by producer, reader anchors voice at9b12.',
'Former-priest offering question and quoted baraita verse answer retained. Anonymous baraita collective frame is not a historical chain; no named authority inferred.',
'Ruler unwitting-action/retirement premise and priest instruction-plus-action condition support rejected exclusion inference. Verse defeats exclusion, not the prerequisites. Reader hypothetical and producer rejected labels reflect stages. Questions-zero accepted because source-basis question remains10a2. [לא] preserved.',
'Reverse a-fortiori attempts extension to former ruler, verse restricts special ruler offering to sin in office. Not exemption from every ordinary offering. Reader baraita continuation versus producer anonymous dialectic remains an unadjudicated frame boundary. Question/answer graph preserved.',
'Anonymous preappointment ordinary-person rule distinguished from Shimon knowledge-before and knowledge-after branches. Producer question-zero accepted: reader question is explicitly editorial topic inventory, no missing literal interrogative. Null producer position FKs do not equal reader topic linkage. Later verses do not settle all awareness conditions.',
'Explicit who-is-ruler question: king and no-superior-except-God criterion. Reader qualification versus producer support edge differ in type but both preserve criterion. No modern political application inferred.',
'Quoted priest verse excludes preappointment sins from special offering, not ordinary-person liability. Source-basis question is not complete derivation of Shimon awareness rules. Parenthetical לאשמת preserved.',
'Proposed priest prior-sin exclusion via ruler comparison, premises explicitly split by producer. Derivation challenged9; exclusion result survives independently by verse. Questions-zero accepted as a-fortiori claim within prior source question. Anonymous continuation coverage differs, not new authority.',
'Retirement difference defeats comparison, then rejected possible prior-sin inclusion, then verse exclusion. Reader claim assertion_mode challenged for the difference is not a rejection of that valid distinction; local status and producer asserted reading are retained. No new literal question required.',
'Parallel ruler baraita is separate occurrence and analogous verse exclusion; no historical transmission. Questions-zero accepted, answer remains connected to source question7.',
'Reverse comparison premises lead to a prior-sin exclusion argument;12 defeats proof while verse supports result. Questions-zero accepted. Reader composite inference maps to producer premises and conclusion; no doctrine counted twice.',
'Unwitting-action difference defeats proof, possible inclusion rejected, verse establishes exclusion. Reader challenged label for difference is stage metadata, not falsehood of premise. No additional question beyond source7; no awareness-rule adjudication.',
'Could sin be decreed is a rejected hypothetical, answered by conditional priest/ruler comparison. Rabbi Judah is not assigned this hypothetical as his own doctrine. Conditions and relation directions checked.',
'אמר מר repeats hypothesis then asks rationale. Zero claims/positions accepted; no new accepted decree claim. Producer quotation is embedded in question utterance and qualification edge rather than separate quotation edge. Reader zero attribution is no newly named speaker, producer anonymous local voice is compatible.',
'Judah announcement and Shimon involuntary-lesion exclusion are distinct quoted positions; anonymous reply uses Judah precedent only to explain a rejected possibility. Reader analogy edge points reason-to-precedent, producer precedent-to-reason; preserve direction disagreement. בשורה not embellished as joy or motive. No separate question for rhetorical לאו in answer.',
'Question challenges broad Shimon exclusion; cited baraita temporal limit and zav analogy retained. Producer splits impurity and temporal premises. Reader explicit objection edge to Shimon is only expressed by producer question wording plus later answer/qualification edges, not an exact typed edge. No failure of temporal result when proof is challenged.',
'Zav/no-oness versus lesions/oness refutes analogy; verse preserves temporal limit. Rava and Rav Pappa offer winds/spirits versus sorcery explanations; no forced equivalence, practical ruling or Rav identification. Reader editorial meaning-question maps to existing explicit16question plus answers; producer question-zero accepted. Preserve literal רוחות ambiguity.',
'General illness is challenged and narrowed by Rav Avdimi bar Hama to leprous ruler. Verse supports narrowing and service inference; source v2 fixed support direction. Priest/king historical identity not supplied. Reader scriptural-voice versus producer citing-speaker positions differ; anonymous service inference is contextual, not explicitly named anew.',
'BLOCKING362-R1: four-part voyage/provisions/shortage utterance incorrectly marked atomic; minimal composite correction required. Grouped claim preserves all source content but is not four atomic records. Pronoun-resolved Gamliel/Yehoshua dialogue is inference; no title certainty, astronomical identification or claim star actually caused delay. Parenthetical/square variants preserved. Story-service analogy depends on10a20–10b1 context, not provisions alone.'
]
assert len(notes)==20
# Derived mappings keep the exact claim correspondences while exposing absent topic-question FKs.
for r in a['records']:
 if r['layer']=='positions' and r['content']['claim_id'] in M:M[r['id']]=[k+'_p' if k+'_p' in pm else k for k in M[r['content']['claim_id']]]
for r in a['records']:
 if r['layer'] in ['structure','utterances']:
  M[r['id']]=[x['id'] for x in p['records'] if x['layer']==r['layer'] and any(e['segment_id']==f['segment_id'] and max(e['start_char'],f['start_char'])<min(e['end_char'],f['end_char']) for e in r['evidence'] for f in x['evidence'])]
  if r['id']=='s349.str.9b.11':M[r['id']]=['hor20261202c5_9b_11_s_retirement']
for r in a['records']:
 if r['id'].startswith('s349.cont.'):
  M[r['id']]=list(dict.fromkeys(M.get(r['content']['source_id'],[])+M.get(r['content']['target_id'],[])))
  if r['id']=='s349.cont.0.0':M[r['id']].append(pref+'9b_12_continue_retirement')
items=[]
for r in a['records']:
 refs=list(dict.fromkeys(segs[e['segment_id']]['ref'] for e in r['evidence']));core=[ref for ref in refs if ref in job['core_refs']]
 if core:assert r['id'] in M,r['id']
 targets=M.get(r['id'],[]);assert all(k in sm for k in targets),(r['id'],targets)
 items.append(dict(reader_id=r['id'],reader_record=r,core_refs=core,context_refs=[ref for ref in refs if ref not in core],producer_ids=targets,producer_records=[sm[k] for k in targets],mapping_kind='Explicit semantic correspondence, not exact record/type/count/direction equality' if r['layer'] not in ['structure','utterances'] else 'Manually reviewed interval/voice correspondence; granular structures may map to shared structure',disposition='CONTEXT_ONLY_ZERO_CREDIT' if not core else 'TARGETED_COMPOSITION_REPAIR' if uid in targets else 'REVIEWED_WITH_DISCLOSED_DIFFERENCES',notes=[notes[job['core_refs'].index(ref)] for ref in core]))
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
  if not c['record_ids'] and not rc['record_ids']:zero='BOTH_ZERO_ACCEPTED: '+c['rationale']+' Source-only rationale retained: '+rc['rationale']
  elif not c['record_ids']:zero='PRODUCER_ZERO_ACCEPTED_WITH_SOURCE_EDITORIAL_INVENTORY_PRESERVED: reader question is editorial topic inventory; source statements/answers retained without fabricated literal question. '+c['rationale']
  elif not rc['record_ids']:zero='READER_ZERO_NOT_NONEXISTENCE_PROOF: reader anchors anonymous voice or cross-page position elsewhere; producer local anonymous attribution or shared premise is source-supported. '+rc['rationale']
  else:zero='NOT_A_ZERO_CELL: both nonzero inventories mapped and inspected.'
  cells.append(dict(ref=ref,layer=layer,source_text=seg['text'],reader_coverage=rc,producer_coverage=c,producer_records=[pm[k] for k in c['record_ids']],source_mapping_ids=[x['reader_id'] for x in items if ref in x['core_refs'] and x['reader_record']['layer']==layer],producer_observation=oc[key],comparison_observation=note,zero_disposition=zero,disposition='TARGETED362-R1' if ref=='Horayot 10a:19' and layer in ['utterances','reconciliation'] else 'REVIEWED_WITH_QUALIFICATIONS'))
assert len(cells)==160 and all(c['zero_disposition'] for c in cells)
save('CELL_COMPARISON.json',dict(cells=cells,context_credit=0,no_null_zero_dispositions=True))
save('READER_RECONCILIATION.json',dict(items=items,initial_records=a0['records'],source_qc_corrections=rd(D/'SOURCE_QC_CORRECTIONS_V2.json'),initial_manifest_sha256=h(D/'IMMUTABLE_MANIFEST_INITIAL.json'),v2_manifest_sha256=h(D/'IMMUTABLE_MANIFEST_V2.json'),context_credit=0,chronology='43premature reads preserved; pause0annotations then prospective resume. No retroactive authorization or blindness restoration claimed.'))
covered={k for x in items for k in x['producer_ids']}
save('PRODUCER_INVENTORY.json',dict(records=[dict(record=r,source_correspondence=[x['reader_id'] for x in items if r['id'] in x['producer_ids']],disposition='Mapped exact IDs with qualified semantic correspondence' if r['id'] in covered else 'Additional decomposition or relation, inspected in source/producer cells; not automatically additional source credit') for r in p['records']],records_count=len(p['records'])))
quals=[dict(id='362-U1',refs=['Horayot 10a:3','Horayot 10a:4','Horayot 10a:5','Horayot 10a:7','Horayot 10a:8','Horayot 10a:9','Horayot 10a:10','Horayot 10a:11','Horayot 10a:12'],restriction='Preserve special-offering versus ordinary-person liability, sin/appointment/departure/awareness chronology and priest instruction-plus-action prerequisites. Rejected proof is not rejected result. Source question inventories, anonymous baraita/dialectic frame and producer local attributions are not exact typed agreement; no historical chain inferred.'),dict(id='362-U2',refs=['Horayot 10a:14','Horayot 10a:15','Horayot 10a:16','Horayot 10a:17'],restriction='Preserve embedded quotation versus explicit quotation edge, analogy direction disagreement, and absent producer explicit objection edge16: question content plus answer/qualification graph is not exact typed-edge equivalence. Retain בשורה without emotional gloss, רוחות ambiguity and Rava/Pappa alternative explanations without forced identity or practical ruling.'),dict(id='362-U3',refs=['Horayot 10a:18','Horayot 10a:19'],restriction='Verse speaker/quoted-authority distinction and unnamed service-inference continuation remain contextual. Voyage claim is grouped, not four independent atomic claims; utterance composition requires362-R1. Gamliel title and dialogue speaker resolution are not independently established history. Star report is narrative, not astronomy verification or certain cause of delay. Story-service analogy depends on context10a20–10b1 and earns no context credit.')]
save('VERDICT.json',dict(verdict='REPAIR_REQUIRED_CANDIDATE_ONLY',blocking_findings=[request],qualifications=quals,mandatory_inherited_qualifications=inherited,core_count=20,cells=160,producer_records=315,reader_initial_records=262,reader_active_records=270,all_reader_records_mapped_or_context_preserved=True,all_zero_dispositions_explicit=True,context_credit=0,new_source_credit=0,canonical_mutations=0,promotion_authorized=False,ml_eligible=False,admission=False,comparison_effort_recommendation='Minimal composite-utterance metadata repair plus exact changed dependency/coverage/observation/native replay recheck. No broad source repeat or new source credit.'))
save('VALIDATION.json',dict(status='TECHNICAL_PASS_TARGETED_METADATA_REPAIR',source_records=len(items),cells=len(cells),producer_records=len(p['records']),producer_zero_cells=sum(not c['record_ids'] for c in p['coverage']),reader_zero_cells=sum(not c['record_ids'] for c in a['coverage']),null_zero_dispositions=0,source_context_credit=0,new_credit=0,native_replay='17 historical plus candidate exact bytes',canonical_mutations=0))
(O/'REPORT.md').write_text('# Delegated362 nonblind comparison\n\nREPAIR REQUIRED, candidate only. Twenty cores9b12–10a19,160cells,270active reader records and315producer records inspected.262initial records and all source-QC corrections preserved. Both freezes and pinned17historical-plus-candidate replay pass; prospective all-layer intersection301.\n\n362-R1 is a narrow composition error: the four-part voyage/provisions/shortage utterance at10a19 is marked atomic. Minimal composite metadata correction plus dependency/coverage/observation closure required; source content is present. Grouped narrative claim remains explicitly non-atomic in this comparison. Safe instructions in REPAIR_REQUESTS.json.\n\nEvery zero cell has an explicit disposition; editorial topic questions differ from missing literal questions, and reader voice anchors do not certify absence of anonymous producer attribution. Exact mappings retain relation-direction, type, attribution-frame, composite-content and local-status differences. Full inverse producer inventory retained.\n\nPremature43reads, pause0annotations and prospective resume chronology remain unchanged; no retrospective authorization. Preserve all inherited287/305/331/345 qualifications and new bounded restrictions. No canonical change, promotion, admission, eligibility or new source credit.\n',encoding='utf8')
for f,v in pins.items():assert h(f)==v
assert rd(J/'CURRENT.json')['snapshot_sha256']==bh
save('MANIFEST.json',dict(kind='immutable_delegated362_nonblind_comparison',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}))
print('VERDICT',h(O/'VERDICT.json'));print('MANIFEST',h(O/'MANIFEST.json'))
