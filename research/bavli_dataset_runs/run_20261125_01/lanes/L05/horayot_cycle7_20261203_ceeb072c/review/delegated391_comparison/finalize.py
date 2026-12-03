exec(compile((__import__('pathlib').Path(__file__).parent/'prepare.py').read_text('utf-8-sig'),'prepare.py','exec'))
pref='hor20261203c7_';M={};notes={};required={}
def put(k,v,n=None):
 M['h380.'+k]=[pref+x for x in v.split()]
 if n:notes['h380.'+k]=n
for line in '''c.students two_scholars poverty
c.appoint appointment
c.summon summons
c.service service_given
c.serviceverse service_verse
c.fortunate fortunate_prince
c.asheranswer wording_diff
c.righteous1 rnh_good
c.wicked1 rnh_bad
c.righteous2 rava_good
c.wicked2 rava_bad
c.visit studied
c.studya studied
c.wealtha land
c.apply rava_application
c.passoverframe pesach_good pesach_bad
c.passovergood pesach_good
c.passoverbad pesach_bad
c.notbest still_pesach
c.wivesframe wife_example sister_example
c.wifegood wife_example
c.sisterbad sister_example
c.lotframe daughters_intent lot_intent
c.daughters daughters_intent
c.lotbad lot_intent
c.lotverse verse_evil
c.lift analogy_lift
c.eyes analogy_eyes
c.saw analogy_see
c.loaf analogy_loaf
c.watered analogy_drink
c.knowledge awareness
c.drink no_second_drink
c.separate lot_left
c.strife strife
c.exclude ammon_verse
c.lotdesire desire_lot
c.shame shame
c.permanent ammon_forever
c.tamar tamar zimri
c.zimri zimri
c.greater greater
c.jaelverse yael_verse
c.mothers matriarchs
c.ravprinciple rav_practice
c.eventually rav_motive
c.equal equal
c.seven seven
c.sevenverse fell_verse
c.wickedgood evil_good
c.ravrepeat rav_practice_repeat
c.eventuallyrepeat rav_motive_repeat
c.balak balak_reward
c.genealogy ruth_descent
q.boatq q_sail
q.power q_authority
q.ordinary q_lay
q.intentional q_deliberate
q.asherq q_ashrei
q.ecclintro q_vanity
q.two_worlds q_two_worlds
q.studyq q_study
q.wealthq q_wealth
q.hoseaq q_paths
q.wickedq q_wicked
q.samewayq q_one_path
q.lotintentq q_lot_good
q.coercedq q_coerced
q.dotq awareness
q.undoneq q_done
q.brotherq q_brother
q.desireq q_separate
q.tentsq q_tents
q.indeedq q_greater
q.pleasureq q_benefit
q.passover_still_eaten still_pesach
q.desireq q_separate
 e.service_answer service_answer
 e.service_support verse_service
 e.asher_objection ashrei_objection
 e.asher_answer wording_answer
 e.rava_objection two_worlds_objects
 e.rava_change_good rava_good_answer rava_good rnh_good
 e.rava_change_bad rava_bad_answer rava_bad rnh_bad
 e.study_answer study_answer
 e.wealth_answer wealth_answer
 e.application repeat_rava
 e.passover_objection wicked_objects
 e.passover_reason still_support wicked_objects
 e.two_paths two_paths_objects two_paths_objects2
 e.lot_replace daughters_answer lot_answer two_paths_objects two_paths_objects2
 e.lot_intent_objection lot_good_objects
 e.lot_intent_answer evil_answer
 e.lift_support support_lift
 e.eyes_support support_eyes
 e.saw_support support_see
 e.loaf_support support_loaf
 e.water_support support_drink
 e.coercion_objection coerced_objects
 e.knowledge_answer awareness_answers
 e.dot_answer awareness
 e.undo_objection done_objects
 e.drink_answer second_answer
 e.exclude_support ammon_support
 e.permanent_support forever_support
 e.jael_support yael_support
 e.mothers_answer matriarchs_answer
 e.indeed_objection question_objects
 e.rav_objection rav_objects
 e.rationale motive_support
 e.equivalence_correction equal_replaces
 e.seven_support fell_support
 e.pleasure_objection benefit_objects
 e.benefit_answer evil_benefit_answer
 e.repeat_reason motive_support_repeat
 e.balak_support balak_support
 e.genealogy_support genealogy_support
 e.righteous1_interpretation rnh_good_answer
 e.wicked1_interpretation rnh_bad_answer
 e.passovergood_interpretation pesach_good_answer
 e.passoverbad_interpretation pesach_bad_answer
 e.separate_interpretation lot_left_answer
 e.strife_interpretation strife_answer
 e.lotdesire_interpretation desire_answer
 e.shame_interpretation shame_answer
 e.context.dialogue service_cont service'''.splitlines():
 k,v=line.strip().split(' ',1);put(k,v)
for stem,num in [('visit',3),('passoverframe',4),('wivesframe',5)]:
 for kind in ['c','u','a']:required['h380.'+kind+'.'+stem]='391-R'+str(num)
required.update({'h380.q.passover_still_eaten':'391-R1','h380.q.dotq':'391-R2','h380.u.dotq':'391-R2','h380.e.dot_answer':'391-R2'})
for r in a['records']:
 k=r['id'];layer=r['layer'];stem=k.split('.',2)[-1]
 if k in M:continue
 if layer=='structure':
  M[k]=[z['id'] for z in p['records'] if z['layer']=='structure' and any(e['segment_id']==f['segment_id'] for e in r['evidence'] for f in z['evidence'])]
  notes[k]='Reader segment-level boundary versus producer grouped primary interval; boundary labels are not one-for-one agreement.'
 elif layer=='edges' and '.struct.' in k:
  M[k]=sorted(set(t for endpoint in [r['content']['source_id'],r['content']['target_id']] for t in M.get(endpoint,[])))
  notes[k]='Internal continuation absorbed into grouped producer primary structure; no independent edge-level match or new boundary decision.'
 elif layer in ['utterances','attributions','positions']:
  basekey='h380.c.'+stem if 'h380.c.'+stem in M else 'h380.q.'+stem
  targets=M.get(basekey,[]);suffix={'utterances':'_u','attributions':'_a','positions':'_p'}[layer]
  M[k]=[t+suffix for t in targets if t+suffix in pm]
  notes[k]='Corresponding semantic occurrence, with layer/role, grouping, local status and question linkage differences retained in full records and qualifications.'
# Explicit transmission and variant inventories: no inferred exact match from surface translation.
for k,v in {'at.fortunate':'fortunate_prince_a','at.hoseaq':'report_yohanan_transmitter','at.dotq':'reciter_transmitter','at.ravprinciple':'rav_chain_transmitter','at.eventually':'rav_chain_transmitter','at.wickedgood':'yohanan_rashbi_transmitter','at.ravrepeat':'rav_chain_repeat_transmitter','at.eventuallyrepeat':'rav_chain_repeat_transmitter','at.balak':'rav_chain_repeat_transmitter','a.dotq':'reciter_quoted_authority','a.desireq':'variant_q_separate q_separate_a','a.lotdesire':'variant_desire_lot desire_lot_a','a.shame':'variant_shame shame_a'}.items():put(k,v)
notes['h380.at.fortunate']='Reader models anonymous baraita as transmitter. Producer retains ת״ר in source evidence but no separate transmission attribution; citation frame only, not a demonstrated historical personal chain.'
for k in ['e.rava_change_good','e.rava_change_bad']:notes['h380.'+k]='Explicit replacement is preserved in producer prose/conditions and changed local statuses, with answer edges; no typed correction edge. Do not claim exact edge agreement.'
notes.update({'h380.e.application':'Reader support versus producer quotation: repeated application, not an identical graph predicate.','h380.e.passover_reason':'Reader direct objection versus producer support-to-question plus question objection; composed path, not one edge.','h380.e.lot_replace':'Replacement preserved through rejected analogy statuses and new answers; no typed correction edge. Frame omissions remain391-R4/R5.','h380.e.equivalence_correction':'Reader correction versus producer qualification. Both preserve explicit אימא replacement of superiority by equivalence; no automatic correction/qualification-type equivalence.','h380.e.pleasure_objection':'Reader targets initial greater claim and calls edge source-explicit; producer targets corrected equal claim and marks endpoint editorial. Preserve disagreement; question does not revive rejected superiority.','h380.c.lotframe':'The shared Lot-and-daughters case is distributed across two explicit producer claims; no additional missing identity premise.','h380.e.context.dialogue':'Source immediate10a19 dialogue frame versus producer10a18 service-frame continuation; broad thematic link not exact immediate-boundary equivalence.'})
for r in a['records']:
 assert r['id'] in M,r['id']
 for t in M[r['id']]:assert t in pm,t
coreids={byref[x]['id'] for x in job['core_refs']}
rows=[];context=[]
for r in a['records']:
 k=r['id'];targets=M[k];iscore=any(e['segment_id'] in coreids for e in r['evidence'])
 row=dict(reader_record=r,producer_records=[pm[t] for t in targets],disposition='REPAIR_REQUIRED_PARTIAL_OR_ABSENT' if k in required else ('BOUNDED_CORRESPONDENCE_WITH_RETAINED_DIFFERENCES' if targets else 'CONTEXT_ONLY_NO_CORE_CORRESPONDENCE'),repair_request=required.get(k),note=notes.get(k,'Semantic content checked against the exact source occurrence; full records retain differences in granularity, attribution frame, conditions and local status.'))
 (rows if iscore else context).append(row)
save('READER_RECONCILIATION.json',dict(kind='NONBLIND_SOURCE_DERIVED_ALL_RECORD_MAPPING',core=rows,context_only_zero_credit=context,limits='Mappings are bounded semantic correspondences, not identical schemas or blind agreement. Partial correspondences attached to repair requests do not satisfy the missing source proposition/question.'))
# All originals and semantic self-correction preserved, with exact records and coverage deltas.
assert all(am[r['id']]==r for r in a0['records']);new=[r for r in a['records'] if r['id'] not in {z['id'] for z in a0['records']}]
save('SOURCE_HISTORY.json',dict(initial_sha256=h(D/'initial_reading.json'),addendum_sha256=h(D/'reading_addendum_01.json'),initial_records=a0['records'],active_records=a['records'],added_records=new,original_records_unchanged=True,initial_coverage=a0['coverage'],active_coverage=a['coverage'],self_correction=rd(D/'addendum_01_validation.json'),exposure=rd(D/'exposure_declaration.json'),no_retroactive_blind_agreement=True))
ac={(c['segment_id'],c['layer']):c for c in a['coverage']};pc={(c['segment_id'],c['layer']):c for c in p['coverage']};assert set(ac)==set(pc) and len(ac)==160
cells=[]
for key,c in ac.items():
 d=pc[key];rs=c['record_ids'];ps=d['record_ids'];repairrefs=[r['id'] for r in rd(O/'REPAIR_REQUESTS.json')['requests'] if byref[r['ref']]['id']==key[0]]
 if key[1]=='reconciliation':zero='READER_RECONCILIATION_NO_RECORD_SCHEMA_CONVENTION; producer references checked semantic records. This is an omission audit, not a missing reconciliation annotation.'
 elif not rs and not ps:zero='BOUNDED_ACCEPTED_ZERO: no new explicit question in this segment; earlier question is answered or continued. Both rationales preserved.'
 elif not rs:zero='READER_NARRATIVE_POSITION_OMISSION_UNDER_NARROWER_DOCTRINAL_CONVENTION: producer local narrative claims have position records; accepted nonzero representation, no retroactive reader agreement.'
 elif not ps:zero='PRODUCER_INTERNAL_CONTINUATION_ZERO_ACCEPTED: reader segment-to-segment continuation is within one producer grouped primary structure; no additional argument edge required here.'
 else:zero='NOT_A_ZERO_CELL'
 cells.append(dict(segment_id=key[0],ref=segs[key[0]]['ref'],layer=key[1],reader=c,producer=d,zero_disposition=zero,source_text=segs[key[0]]['text'],bounded_occurrence_repairs=repairrefs if key[1] in ['utterances','claims','attributions','questions','edges','reconciliation'] else [],mapping_ids=rs))
save('CELL_COMPARISON.json',cells)
inv=[]
for r in p['records']:
 ids=[k for k,ts in M.items() if r['id'] in ts]
 inv.append(dict(producer_record=r,source_reader_correspondences=ids,disposition='MAPPED_BOUNDED_CORRESPONDENCE' if ids else 'PRODUCER_REFINEMENT_OR_RELATION_PRESENT_WITHOUT_SEPARATE_READER_RECORD',source_refs=sorted({segs[e['segment_id']]['ref'] for e in r['evidence']}),review_note='Independently checked exact source occurrence, endpoints and conditions. A refinement is not evidence of blind agreement. Full semantic qualifications apply.'))
save('PRODUCER_INVENTORY.json',inv)
# Preserve inherited instruction tree byte-for-byte as JSON data, plus explicit current bounds.
quals=[dict(id='391-U1',restriction='Gamaliel/Yehoshua dialogue roles derive from10a19; appointment subject inferred. Ship-star narrative remains contextual, no astronomical verification. Scholars capacity is reported not measured. 10b2 ריב״ז expansion differs between reader and producer; abbreviation retained; anonymous baraita citation frame is not a fully typed personal transmission chain. The rhetorical intentional-sin inference is not a sin-offering law for deliberate sin.'),dict(id='391-U2',restriction='Rava son of Rabbah10b3, Rav Nahman bar Rav Hisda10b4, Rava10b5 and Rabbah10b13 remain distinct. Initial Ecclesiastes interpretation is replaced; initial Passover and wife/sister analogies are challenged/rejected as appropriate, not settled rulings of wickedness. Relation types and grouping differ: correction versus answer/status, support versus quotation and composed objection paths. All producer position question_id values are null; answer edges/prose do not imply fully typed position-question linkage.'),dict(id='391-U3',restriction='10b11 five associations preserved with literal Genesis34:4/Samson anomaly; no silent citation emendation. Reader assigns continued exposition to Yohanan; producer leaves anonymous with contextual uncertainty. Quoted verse/mishnah/elders authority versus anonymous quotation framing is not exact speaker agreement.10b12 knowledge at rising does not establish awareness during first intercourse; later drinking is the answer.'),dict(id='391-U4',restriction='10b14 Rava or Rabbi Yitzhak remains an unresolved alternative via explicit variant records; anonymous default records must be read together with those linked variants, not as evidence no attribution exists. Quoted Ammonite/Moabite prohibitions are local prooftexts, not exhaustive practical law.10b15 superiority is corrected to equivalence in16; no general license to transgress.17 pleasure objection targets original superiority for reader and corrected equality for producer; retain endpoint/explicitness disagreement.'),dict(id='391-U5',restriction='Rav Yehuda transmits Rav, Rabbah bar bar Hana transmits Yohanan, anonymous reciter transmits Rabbi Yosi bar Rabbi Honi, and Yohanan transmits Rabbi Shimon ben Yohai. Distinguish transmission from ownership and current narrator.16/18 Rav sayings remain separate occurrences not unique topics; genealogy is separately attributed and its generations retained.10b17 sevenfold account remains exegetical; וגו does not supply omitted words. Context10b19–11a11 has zero new core credit.'),dict(id='391-U6',restriction='Original363 reader records and additive364th question remain immutable; source self-correction was precomparison, not retroactive blind agreement. Producer duplicate-ID failure and prefreeze edge rename remain historical. Reader narrative-position zeros and reconciliation schema convention, and producer grouped-structure internal-continuation zero, are explicitly bounded in all160cells. No source or producer completeness claim may erase five391 repairs. Grouped narrative claims and composite utterances are not independent atomic claims.')]
save('QUALIFICATIONS.json',dict(inherited=inherited,current=quals))
obs=rd(P/'source_pass_observations.json');assert len(obs)==20
for o in obs:
 sid=byref[o['ref']]['id'];assert len(o['passes'])==8
 for z in o['passes']:
  assert set(z['record_ids'])==set(pc[(sid,z['layer'])]['record_ids'])
save('OBSERVATION_REVIEW.json',dict(original_observations=obs,coverage_id_alignment='PASS',semantic_status='Five omissions require bounded corresponding observation updates; original completed-pass observations are preserved, not semantic completeness certificates.'))
assert rd(J/'CURRENT.json')['snapshot_sha256']==bh
assert len(rows)+len(context)==364 and len(inv)==355 and all(c['zero_disposition'] for c in cells)
save('VALIDATION.json',dict(status='TECHNICAL_PASS_SEMANTIC_REPAIR_REQUIRED',reader_initial=363,reader_active=364,core_records=len(rows),context_only_records=len(context),producer_records=355,coverage_cells=160,all_cells_explicit_zero_disposition=True,source_addendum_preserved=True,producer_inverse_inventory_complete=True,base_proposals=18,candidate_proposals=19,prospective_completed=321,actual_completed=301,canonical_base_unchanged=bh,repair_requests=5,independent_review_credit=0,new_source_credit=0))
save('VERDICT.json',dict(status='REPAIR_REQUIRED',scope='Horayot10a20–10b18 NONBLIND comparison after both freezes',blocking_safe_requests_sha256=h(O/'REPAIR_REQUESTS.json'),repairs=['391-R1','391-R2','391-R3','391-R4','391-R5'],technical='Both source freezes, intake389 and producer freeze verified; literal evidence and independent full18-base+candidate native replay PASS.',semantic='Five bounded omissions; other records and all160cells reconciled with explicit granularity/role/graph differences, source chronology and inherited qualifications preserved.',promotion_authority='Parent coordinator only; no promotion recommendation until additive repair recheck.',new_source_credit=0,canonical_writes=0))
(O/'REPORT.md').write_text('# 391 Horayot cycle7 independent nonblind comparison\n\nREPAIR_REQUIRED. Five bounded omissions: the explicit rhetorical question at10b8, dotted-vav question at10b12, visit premise at10b6, two-person Passover roasting frame at10b7, and shared wife/sister household frame at10b8. Exact source evidence and safe requests are in REPAIR_REQUESTS.json. Existing outcomes are not silently discarded.\n\nBoth freezes and full18 historical proposals plus detached candidate replay pass. All364 active reader records (including context separated at zero credit), all355 producer records and all160 coverage cells are inventoried. Source initial363 and additive question remain visible. Every zero cell has an explicit disposition. Partial correspondence is not acceptance of a missing semantic premise.\n\nQUALIFICATIONS.json retains all inherited restrictions plus391 bounds, including quotation and transmission frames, differing graph predicates/endpoints, null position-question foreign keys, corrected local statuses, disputed attribution continuation, narrative atomicity and occurrence/topic distinction. Original duplicate-ID builder failure and prefreeze rename are preserved.\n\nNo canonical writes, promotion, new source credit or engineering changes. Coordinator alone may authorize subsequent promotion after a separate additive recheck.\n',encoding='utf8')
save('MANIFEST.json',{f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'})
print('MANIFEST',h(O/'MANIFEST.json'),'VERDICT',h(O/'VERDICT.json'))
