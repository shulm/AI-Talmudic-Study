import json,hashlib,datetime
from pathlib import Path
O=Path(__file__).resolve().parent
P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/bava_batra/detached_20261206_042')
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20c_20261203')
def read(p):return json.loads(Path(p).read_bytes())
def write(f,x):(O/f).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=read(P/'PROPOSAL_042.json');r=read(R/'final.standalone.native.json');pi={x['id']:x for x in p['records']};ri={x['id']:x for x in r['records']};scope=read(R/'source_scope.json');refs={s['id']:s['ref'] for s in scope['segments']}
def pid(k):return 'bb.d042.'+k
def rid(k):return k if k in ri else k+'.sa1'
pairs='''prophet_order:order.prophets
hosea_prior:hosea.early
hosea_verse:hosea.early
earlier_prophets:hosea.firstq
hosea_four:hosea.johanan
hosea_bundle:hosea.group,sa.hosea.late,sa.hosea.collected
short_loss:hosea.loss
isaiah_earlier:isaiah.q
kings_end:order.reason.kings
jeremiah_destruction:order.reason.jeremiah
ezekiel_arc:order.reason.ezekiel_start,order.reason.ezekiel_end
isaiah_consolation:order.reason.isaiah
theme_sequence:order.sequence
writings_order:order.writings
no_calamity_open:misfortune.start
ruth_outcome:ruth.end
ruth_david:ruth.name
moses_books:author.moses0,author.moses1,author.moses2,moses.job.reprise
joshua_books:author.joshua0,author.joshua1,joshua.reprise
samuel_books:author.samuel0,author.samuel1,author.samuel2,samuel.reprise
david_psalms:david.ten,david.reprise
contributor_adam:david.through.adam
contributor_melchizedek:david.through.melchizedek
contributor_abraham:david.through.abraham
contributor_moses:david.through.moses
contributor_heman:david.through.heman
contributor_jeduthun:david.through.jeduthun
contributor_asaph:david.through.asaph
korah_sons:david.korah
jeremiah_books:author.jeremiah0,author.jeremiah1,author.jeremiah2
hezekiah_books:author.hezekiah0,author.hezekiah1,author.hezekiah2,author.hezekiah3
assembly_books:author.assembly0,author.assembly1,author.assembly2,author.assembly3
ezra_books:author.ezra0,author.ezra1
ezra_lineage:ezra.rav
nehemiah_completion:ezra.nehemiah
joshua_repeat:eight.reprise
joshua_matches:eight.compat
joshua_last:eight.before,eight.after
moses_normal:shimon.before
moses_tears:shimon.after
baruch_dictation:baruch.analogy
eight_reading:reading.rav
reading_exclusive:reading.only
reading_compatible:reading.both
eleazar_completion:eleazar.complete
phinehas_completion:phinehas.complete
gad_nathan_completion:samuel.complete
ethan_abraham:ethan.rav
ethan_verse:ethan.proof
heman_moses:heman.rav
heman_proof:heman.proof
two_heman:heman.two
job_moses:levi.date
job_efo_proof:levi.proof
job_isaac_hyp:job.alt.isaac
job_jacob_hyp:job.alt.jacob
job_joseph_hyp:job.alt.joseph
job_lawgiver:job.lawgiver
job_spies:rava.date
uz_tree:rava.lexical
moses_tree:rava.age,rava.protection
job_scene:job.scene
job_parable:job.parable
job_named:job.reply
lamb_parable:parable.analogy'''
maprows=[]
for line in pairs.splitlines():
 a,b=line.split(':'); ps=[pid(a+'.c')];rs=[rid(k+'.c') for k in b.split(',')];assert all(i in pi for i in ps) and all(i in ri for i in rs),(a,b)
 typ='same_source_proposition';notes=[]
 if len(rs)>1:typ='one_to_many_granularity';notes.append('All listed propositions retained; compare occurrence notes separately from unique proposition agreement.')
 if a in ['moses_books','joshua_books','samuel_books','david_psalms']:typ='granularity_plus_missing_producer_reprise_occurrence';notes.append('Reader has a later local reprise record; producer earlier proposition and later objection/support edges preserve content but do not create the repeated occurrence. F03.')
 if a=='hosea_verse':typ='scriptural_lemma_embedded_in_reader_premise';notes.append('Reader evidence contains cited Hosea lemma; no independent scriptural-lemma claim.')
 if a in ['ethan_verse','heman_proof','job_efo_proof','uz_tree']:notes.append('Same proof proposition, different named-versus-anonymous attribution scope. F01 unresolved.')
 if a=='moses_tears':notes.append('Producer translates בדמע as in tears; reader retains Hebrew without lexical adjudication. F02.')
 if a=='moses_tree':notes.append('Producer origin explicitly editorial_inference; reader source_paraphrase with embedded Moses quoted-authority row. F04; reconstructed speech is not verified direct Mosaic speech.')
 if a in ['reading_exclusive','job_isaac_hyp','job_jacob_hyp','job_joseph_hyp','job_parable','lamb_parable']:notes.append('Assertion_mode differs, but producer scope/edges preserve later challenge or rejection; no maintained-opinion contradiction inferred.')
 maprows.append(dict(producer_claim_ids=ps,reader_claim_ids=rs,classification=typ,notes=notes))
for a,b in [('death_verse','eight.deathq.q'),('take_scroll','shimon.q.q')]:maprows.append(dict(producer_claim_ids=[pid(a+'.c')],reader_claim_ids=[],reader_other_record_ids=[rid(b)],classification='scriptural_premise_embedded_in_reader_question',notes=['The exact biblical quotation is retained in reader evidence; separate lemma-claim granularity differs.']))
for a,b in [('ruth.q','ruth_calamityq.q'),('rava.q','uz_treeq.q')]:maprows.append(dict(producer_claim_ids=[],reader_claim_ids=[rid(a+'.c')],producer_other_record_ids=[pid(b)],classification='asserted_premise_embedded_in_producer_question',notes=['Rhetorical premise retained in question; not wholly omitted source content.']))
assert {x['id'] for x in p['records'] if x['layer']=='claims'}=={i for z in maprows for i in z['producer_claim_ids']}
assert {x['id'] for x in r['records'] if x['layer']=='claims'}=={i for z in maprows for i in z['reader_claim_ids']}
for z in maprows:
 z['producer_propositions']=[pi[i]['content']['proposition'] for i in z['producer_claim_ids']];z['reader_propositions']=[ri[i]['content']['proposition'] for i in z['reader_claim_ids']]
 z['producer_evidence']=[e for i in z['producer_claim_ids'] for e in pi[i]['evidence']];z['reader_evidence']=[e for i in z['reader_claim_ids'] for e in ri[i]['evidence']]
write('CLAIM_CROSSWALK.json',maprows)
findings=[
 dict(id='F01',category='substantive_attribution_scope_disagreement_unresolved',refs=['Bava Batra 15a:9','Bava Batra 15a:10','Bava Batra 15a:11','Bava Batra 15a:14'],producer_ids=[pid(k+'.a') for k in ['ethan_verse','heman_proof','job_efo_proof','uz_tree']],reader_ids=[rid(k+'.a') for k in ['ethan.proof','heman.proof','levi.proof','rava.lexical']],finding='Producer assigns the ensuing כתיב הכא / כתיב התם proof to Rav, Rav, Rabbi Levi bar Lahma and Rava respectively. Reader assigns the proof exposition to an anonymous voice while retaining the named headline teachings.',adjudication='The original source has a named introductory teaching followed by proof exposition, without a fresh speaker name at the proof boundary. Either span interpretation is plausible; the source alone does not justify treating the proof attribution as independently explicit. Preserve an attribution-scope uncertainty rather than counting four proven speaker errors or four new disputes.',required_before_scholar_choice='Resolve or exclude proof-speaker targets; do not silently export named proof claims as explicit direct speech.'),
 dict(id='F02',category='lexical_and_name_resolution_policy_difference',refs=['Bava Batra 15a:4','Bava Batra 15a:5','Bava Batra 15a:6'],producer_ids=[pid(k) for k in ['joshua_last.a','moses_tears.c','reading_exclusive.c']],reader_ids=[rid(k) for k in ['eight.after.a','shimon.after.c','reading.only.c']],finding='Producer expands ר"י as Rabbi Yehuda and ר"ש as Rabbi Shimon and translates בדמע as in tears; reader preserves printed abbreviations and בדמע. Producer receipt says בדמע is retained without lexical adjudication, but its English claim selects tears.',adjudication='No witness adjudication was performed. This is an explicit normalization/interpretation difference, not proof that the usual tears translation is false. The producer qualification must accurately describe its selected gloss; retain Hebrew wording and an interpretation qualifier for strict source-only export. Alternative ר"י / רבי נחמיה transmission is preserved by both, never assigned by name order.'),
 dict(id='F03',category='source_occurrence_omission_not_unique_proposition_omission',refs=['Bava Batra 15a:7','Bava Batra 15a:8','Bava Batra 15a:9','Bava Batra 15a:11'],producer_ids=[pid(k+'.c') for k in ['joshua_books','samuel_books','david_psalms','moses_books']],reader_ids=[rid(k+'.c') for k in ['joshua.reprise','samuel.reprise','david.reprise','moses.job.reprise']],finding='Reader creates four separate local reprise claims/utterances and quotation links. Producer links later objections/support to earlier catalogue claims, without separate records for the repeated opening statements.',adjudication='The propositions survive, so this is not four missing beliefs. Repeated source occurrences are underrepresented in producer utterance/claim/position inventory. This matters for occurrence-sensitive training or retrieval and should be repaired additively if that task is admitted.'),
 dict(id='F04',category='embedded_role_and_inference_encoding_difference',refs=['Bava Batra 15a:5','Bava Batra 15a:14','Bava Batra 15a:15','Bava Batra 15a:16'],producer_ids=[pid(k) for k in ['baruch_dictation.a','moses_tree.a','job_parable.a','job_named.a','job_namesq.a']],reader_ids=['sa.a.baruch','sa.a.moses',rid('job.parable.a'),rid('job.reply.a')],finding='Reader supplies distinct embedded Baruch and Moses quoted-authority rows. Producer preserves their roles in prose but lacks these typed embedded-role rows. Producer names an unnamed scholar descriptor as a candidate with speaker role and marks inferred Job responder attribution source_paraphrase; reader makes the scholar anonymous and responder editorial_inference. Producer more clearly marks the Moses tree reconstruction editorial_inference.',adjudication='Neither package invents the identity of a known named scholar, and both narrative prose notices distinguish the people from amora Shmuel. Typed origin/role differences remain material. Preserve provenance in export; do not rely on origin alone to certify literal direct speech. Moses in the interpreted biblical question is an embedded reconstructed speaker, not a new Talmud narrator.'),
 dict(id='F05',category='graph_inventory_difference',refs=['Bava Batra 14b:8','Bava Batra 14b:9','Bava Batra 14b:10','Bava Batra 14b:11','Bava Batra 15a:9','Bava Batra 15a:10'],producer_ids=[pid(k) for k in ['hosea_order_objection','separate_challenge','isa_objection','job_order_objection','ethan_objection','heman_duplicate_objection']],reader_ids=[],finding='Producer has explicit objection-to-target edges for these ordering/counting questions. Reader retains the questions and answer/support edges but lacks these corresponding target links.',adjudication='Reader source content is present; graph completeness differs. These six relation instances cannot be counted as six missing propositions or contradictory readings. A graph task should add or justify omitted links. Conversely the reader final supports richer reprise quotation links and a reading-rule qualification link; neither graph is certified all-pairs complete.'),
 dict(id='F06',category='structure_boundary_and_tail_policy_difference',refs=['Bava Batra 14b:12–15a:10','Bava Batra 15a:11–15a:16'],producer_ids=[pid(k) for k in ['authorship','lastverses','completion','psalmnames','jobdate','jobparable']],reader_ids=[rid(k) for k in ['s.authorship','s.job_date','s.job_existence']],finding='Producer uses eight primary local units and leaves Job date/parable structures open_right, with no context coverage credit. Reader uses five units, includes full15a:16 context coverage and closes local Job units. Both native partitions and tail equality pass.',adjudication='Different editorial extent policies, not an established source contradiction. The parable exchange reaches an unanswered name/city counterquestion at15a:16, then15a:17 resumes chronology; chronology continues into15b. Reader closed local unit does not certify settled historicity or exhaustive Job dates, and producer open tail does not mean its15a:16 content was unread. No comparison denominator expansion.'),
 dict(id='F07',category='coverage_bookkeeping_difference',refs=scope['core_refs'],producer_ids=[],reader_ids=[],finding='Producer reconciliation cells inventory all source-evidenced records; reader reconciliation cells contain no independent semantic record IDs and explicitly document an audit pass. Both have zero records whose layer is reconciliation.',adjudication='All160 core cells exist and have rationales in both. Twenty reader reconciliation zero cells are not twenty missing source facts. The five question-layer zero cells agree and are supported by source rereading.'),
 dict(id='F08',category='granularity_and_local_status_difference',refs=scope['core_refs'],producer_ids=[],reader_ids=[],finding='Producer67 versus reader89 claims reflects grouped authorship works, split Ezekiel predicates, explicit biblical lemmas versus embedded premises, separate reprises, and split tree predicates. Producer hypothetical/asserted/reconciled versus reader rejected/challenged/asserted statuses differ for proposals already explicitly challenged or corrected.',adjudication='The bidirectional crosswalk accounts for every final claim, including context claims. Read scope, conditions, evidence and edges together. Counts are source-record counts, neither unique-topic counts nor an accuracy estimate. No contradictory headline ruling was established in this window.')]
write('FINDINGS.json',findings)
notes=[
'Baraita order and Hosea chronology distinguish the earlier prophets from four contemporaries. Hosea first-prophecy and first-book questions are distinct. Biblical Samuel is a book here.',
'Two questions receive two reasons: grouping with the final prophets and loss risk for a short separate scroll. Reader splits two premises that producer groups.',
'Isaiah chronology is a premise; thematic destruction/consolation sequence explains order. Ezekiel has two predicates; combined versus split claim is granularity.',
'Job-first is conditional on Moses-era dating. Calamity objection and Ruth favorable outcome are answered through Rabbi Yohanan name exposition; no unconditional Job date inferred.',
'Who wrote them introduces author subjects, not speaking sages. Seven named elders here plus three Korah sons next segment total ten; authored works are grouped versus split.',
'Only continuation adding three sons of Korah. No new question, no individual names, no fresh independent dispute. Keep previous list link.',
'Four author groups, both mnemonic strings, and Ezra extent עד לו are retained. No new question. Modern composition versus editing categories are not established.',
'Rav teaching through Rav Yehuda receives support from catalogue. Nehemiah completion follows genealogy notice. Neither Ezra nor Nehemiah becomes current speaker.',
'Catalogue reprise aligns with Joshua-ending view. Death lemma motivates objection; Moses/Joshua before-after distinction has alternative transmitted attribution. No name-order assignment.',
'Scroll-completeness objection, two dictation procedures and Baruch analogy are all present. Retain בדמע lexical caveat and separate embedded from local speaker roles.',
'Rav through Rav Giddel through Rabbi Yehoshua bar Abba gives reading rule. Proposed exclusion of ר"ש is explicitly overturned by compatibility answer; יחיד remains unadjudicated.',
'Joshua then Eleazar death notices yield Eleazar then Phinehas completion; completion qualifies original authorship. Producer lacks separate local reprise occurrence.',
'Biblical Samuel death notice leads to Gad/Nathan completion together. No Rav/Shmuel dispute. Producer lacks separate local reprise occurrence.',
'Ethan counting question is answered by Rav identifying Abraham already in list. Proof-speaker scope unresolved; producer lacks separate David reprise occurrence.',
'Two Hemans resolves double counting without retracting Rav identification. Proof-speaker scope differs. No artificial Rav versus anonymous contradiction in final answer.',
'Moses catalogue reprise supports Rabbi Levi chronology. אפוא proof challenged next segment. מי יתן within scripture is not a new Gemara question; producer lacks reprise occurrence.',
'Isaac, Jacob, Joseph are three anonymous proposed lexical alternatives, each rejected by next response. No maintained named chronological opinions fabricated.',
'לא סד plus ויוחקו/מחוקק rejects alternatives and supports Moses dating. No fresh interrogative; source proof is not an external historical demonstration.',
'Rava spies date can narrow Mosaic period. Uz/tree mismatch receives longevity/protection explanation, not forced disagreement with Rabbi Levi. Embedded Moses speech is reconstructed.',
'Narrative distinguishes unnamed scholar, Rabbi Shmuel bar Nahmani and narrator. Parable thesis is challenged by named-man verse;15a:16 counterexample and final unanswered question must remain visible.'
]
layernotes={
'structure':'Compared primary partitions and extent. Eight versus five editorial groups; source coordinates identical. F06 where relevant.',
'utterances':'Compared questions, assertions, narration, citations and composites. Reprises and attribution-scope differences are logged rather than silently merged.',
'claims':'Bidirectional claim crosswalk includes all claims and embedded-premise alternatives. Count differences alone are not misses.',
'attributions':'Checked anonymous voices, named speakers, transmission, biblical actors and embedded roles. F01/F02/F04 preserve unresolved identity/scope issues.',
'questions':'Checked literal/rhetorical questions and local answer status; quoted biblical language alone does not create a Gemara question.',
'positions':'Checked holder/claim/question typed links and conditions, including alternatives, corrected hypotheses and challenged parable claim; no consensus inferred from asserted mode alone.',
'edges':'Checked source-supported answers, objections, support, analogies, quotations and corrections. Mechanical endpoint validity does not prove exhaustive graph inventory; F05.',
'reconciliation':'Source omission reread completed. Bookkeeping differs: producer all evidenced record IDs, reader audit-only zero IDs; F07.'}
pc={(c['segment_id'],c['layer']):c for c in p['coverage']};rc={(c['segment_id'],c['layer']):c for c in r['coverage']};matrix=[]
for ref,note in zip(scope['core_refs'],notes):
 s=next(s for s in scope['segments'] if s['ref']==ref)
 for layer in layernotes:
  a=pc[(s['id'],layer)];b=rc[(s['id'],layer)]
  fids=[f['id'] for f in findings if ref in f['refs'] or f['id'] in ['F06','F08']]
  matrix.append(dict(ref=ref,segment_id=s['id'],layer=layer,source_text_sha256=s['text_sha256'],producer_record_ids=a['record_ids'],reader_record_ids=b['record_ids'],producer_result=a['extraction_result'],reader_result=b['extraction_result'],source_observation=note,layer_observation=layernotes[layer],producer_zero_rationale=a['rationale'] if not a['record_ids'] else None,reader_zero_rationale=b['rationale'] if not b['record_ids'] else None,finding_ids=fids,status='compared_provisionally_not_admission'))
assert len(matrix)==160
write('CELL_COMPARISON_160.json',matrix)
write('SOURCE_READ.json',dict(source_sha256=scope['source_sha256'],actual_start_utc='2026-12-06 18:42:59 UTC',core_refs=scope['core_refs'],fully_read_context=['Bava Batra 14b:7','Bava Batra 15a:16','Bava Batra 15a:17']+[f'Bava Batra 15b:{i}' for i in range(1,12)],source_access='Original pinned Wikisource Talmud Bavli JSON read directly; scope copy checked byte-equivalent per segment',core_cells=160,additional_coverage_credit=0,boundary_conclusion='14b:7 closes previous ark discussion;14b:8 starts baraita.15a:15–16 parable exchange ends in unanswered name/city question;15a:17 resumes Job chronology through15b:8;15b:9–11 associated interpretations checked. No witness or commentary adjudication.'))
write('PRESERVED_HISTORY.json',dict(producer_prefreeze_failures=[dict(file=f,sha256=sha(P/f),content=read(P/f)) for f in ['PREFREEZE_FAILURE001.json','PREFREEZE_FAILURE002.json','PREFREEZE_FAILURE003.json']],scope_clarification=read(P/'SCOPE_AUDIT_CLARIFICATION.json'),reader_initial_sha256=sha(R/'initial.native.json'),reader_additives=[dict(file=f,sha256=sha(R/f)) for f in ['selfaudit.additive.native.json','selfaudit.second.native.json']],reader_selfaudit_events=read(R/'selfaudit.ledger.json')['events']+[read(R/'selfaudit.second.ledger.json')],historical_projection=dict(file='final.active.native.json',sha256=sha(R/'final.active.native.json'),used_as_final=False),final_projection=dict(file='final.standalone.native.json',sha256=sha(R/'final.standalone.native.json')),inherited_qualifications=read(P/'INHERITED_QUALIFICATIONS.json')))
write('COMPARISON_REPORT.json',dict(status='NONBLIND_COMPARISON_COMPLETE_WITH_QUALIFICATIONS_NOT_ADMISSION',agent='/root/bb042_comparator',actual_start_utc='2026-12-06 18:42:59 UTC',prepared_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='Bava Batra14b:8–15a:15 exact20;160 core cells',mechanical_result='Own readonly native full41+candidate exact-byte replay and reader initial+two additives+standalone projection pass. Quotes/offsets, typed FKs, active links, scope inventory, partitions, tails, exact core coverage checked.',producer=dict(new_records=439,claims=67,structure=8,base_proposals=41),reader=dict(final_records=504,claims=89,structure=5,selfaudit_events=8),crosswalk=dict(producer_claims=67,reader_claims=89,bidirectional=True,includes_context_claims=True),conclusion='Substantial source-proposition agreement; no contradictory headline ruling established. Attribution scope, lexical normalization, occurrence inventory and typed embedded roles remain material qualifications. Reader graph omissions and structural/bookkeeping differences separately recorded; neither delivery is a gold label set.',substantive_findings=['F01','F02','F03','F04'],other_differences=['F05','F06','F07','F08'],zero_questions_agree=['15a:1','15a:2','15a:11','15a:13','15a:15'],historical_scope_inventory='419 inherited prose scopes unresolved as typed IDs; one schema-permitted claim scope, not420 malformed attributions.',canonical_writes=0,source_corpus_writes=0,admission=False,promotion_authorized=False,ml_eligible=False,task_credit=dict(probability_review_cells=0,risk_sample_cells=0,endpoint_review_cells=0,certified_qa=0,scholar_choice=0),limitations=['Nonblind comparison after both independent freezes; comparator read project handoff.','AI provisional review, not human certification or exhaustive tractate/graph review.','Exact20 prospective window, not probability sample; no accuracy estimate.','No source-witness adjudication; proof attribution and lexical interpretation remain unresolved.','Inherited qualifications and original failures preserved; no silent historical repair.']))
print('Prepared claim crosswalk, all160 cells, findings, source read, preserved history and report.')
