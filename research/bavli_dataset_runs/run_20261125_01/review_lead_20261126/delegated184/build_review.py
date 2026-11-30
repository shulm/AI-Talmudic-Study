"""Serialize comparator184's manual judgments; this is not a semantic classifier."""
import json, hashlib, pathlib, datetime, collections

D = pathlib.Path(__file__).parent
R = D.parent
P = pathlib.Path('F:/Sefaria_QA/horayot_preparation_20261130')
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
B = read(D/'comparison_inputs.json')
byref = {x['ref']:x for x in B}
reader = read(R/'delegated179/reading.json')
ri = {x['id']:x for x in reader['records']}
pi = {r['id']:r for x in B for r in x['producer']}
job = read(R/'jobs/bavli_horayot_targeted179.json')
source = read(pathlib.Path(job['source']['path']))
texts = {f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{n+1}':t for i,page in enumerate(source['text']) for n,t in enumerate(page)}
def save(name,value):
    with (D/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def pid(ref,suffix): return 'horprep20261130_'+ref.split()[1].replace(':','_')+'_'+suffix
def ev(ref,quote):
    t=texts[ref];a=t.index(quote)
    return dict(ref=ref,start_char=a,end_char=a+len(quote),quote=quote)

# Order and prose below were manually determined after reading every core and the context.
notes = [
('5b:2','Two counterfactual readings are each excluded by the other verse. Anonymous reasoning must not become an Abaye/Rava dispute. Producer preserves both alternatives and their exclusions in prose, but combines each accepted exclusion with its rejected hypothesis under one rejected claim. Reader separates four propositions. This is a status-scope defect, not four wholly omitted ideas.'),
('5b:3','The idolatry-domain objection is answered by מעיני מעיני. Both preserve the transfer, anonymous voice, question and answer; one composite utterance versus producer atomic is granularity metadata, with no lost speaker or argument. No practical ruling follows.'),
('5b:4','Rabbi Yehuda is the doctrinal subject, not the speaker of both alternatives. One tribe under the Great Court and the majority-based versus no-difference alternatives are retained. Producer marks the alternatives possible and reconciliation points to8–9. Segment-closed versus reader open-right is not independently a false conclusion.'),
('5b:5','The first source gives one bull and Rabbi Shimon two; seven tribes would require eight, and a tribal court cannot establish this liability for Rabbi Shimon. The attempted one-tribe Great Court setting is defeated in7. Producer preserves setting failure but omits the two eliminating premises from typed claims/positions; reconciliation mentions both, so these are layer omissions, not total textual silence.'),
('5b:6','Rabbi Meir requires a majority; the proposed identification as Rabbi Yehuda is displaced by7. Both retain these distinct statuses. The majority premise narrows the identification and does not itself name the first tanna; its answer edge is at most a partial eliminative answer, not proof of a separate disagreement.'),
('5b:7','Alternative six-tribe population-majority setting defeats the preceding proof. The cited six-majority OR seven-without-majority rule is transmitted by Rabbi Shimon ben Elazar in Rabbi Meir\'s name, resolved through5a:7–8. Producer correctly adds a transmission record but leaves an inconsistent direct holder attribution and position for the transmitter. No claim that he independently disagrees with Rabbi Meir is supported.'),
('5b:8','The baraita distinguishes tribal court (only sinning tribe liable) and Great Court (other tribes also liable), locally resolving4. Both preserve the conditions in proposition prose and the successful proof. Producer uses utterance-to-utterance answer links, allowed by the runner; no mandatory question endpoint or complete answer-set enum is imposed.'),
('5b:9','Rav Ashi infers the Great Court contrast from redundant explicit exemption. Reader splits redundancy premise and inference; producer compresses them into an explicit redundancy inference. Acceptable granularity with Rav Ashi distinct from Rav, supportive relation to8 and no new dispute.'),
('5b:10','New question concerns Rabbi Shimon and one tribe under the Great Court. Producer\'s queried claim duplicates its question without asserting a settled view. Reader zero claims is not evidence that producer invented a ruling. Conditions remain in source and queried proposition, despite abbreviated question wording.'),
('5b:11','Repeated source occurrence must remain distinct from5. Same two eliminating premises (seven needs eight; tribal court unavailable) are absent as typed claims. Producer correctly rejects this proof in view of12; the eventual liability conclusion comes from13, not retrospective acceptance of this proof.'),
('5b:12','The first opinion cannot be Meir in a one-tribe case or Yehuda with only one bull, since other tribes are drawn in. Alternative Shimon ben Elazar setting defeats11. Producer preserves all three claims and rejection link. Reference back to earlier setting preserves context; no new direct Shimon ben Elazar ruling is asserted here.'),
('5b:13','Sages\' Great Court restriction is identified locally as Rabbi Shimon, resolving10. The majority requirement that eliminates Rabbi Meir appears only in reconciliation and raw quote, not a typed claim. Identification is correctly described as anonymous inference rather than a name in the mishnah quotation.'),
('5b:14','Question about one tribe as congregation and the new-courtyard digression are separate. Rabbi Yohanan explains only the latter. Producer preserves both propositions but merges questions and labels the offered congregation proof an objection to its question merely because it is challenged later. Question merger alone is granularity; the relation is wrong. Reader preserves Yehuda/Shimon as doctrinal subjects more explicitly.'),
('5b:15','Rav Aha bar Yaakov objects that Jerusalem may include Benjamin, then supplies a replacement proof from Benjamin\'s future birth. Producer correctly keeps both under his name; the alternative proof answers14\'s source inquiry, not whether Jerusalem differs. Its edge to the local Jerusalem question therefore misroutes the answer. Reader\'s correction/support distinction is reasonable, not mandatory vocabulary.'),
('5b:16','Rav Sheva (רב שבא, not Rava) proposes twelve collectively; Rav Kahana replies rhetorically about eleven. Producer preserves speaker identities and hypothetical status. Reader makes dialogue antecedent inference explicit. Producer\'s first claim objects to a question that restates itself, rather than to15\'s proof. Reply-to-question answer remains defensible; qualification across utterances does not repair the self-objection.'),
('5b:17','Rabbi Shimon rules out a merely numerical reading, then rules out edibility by analogy to the burnt offering, continued in6a:1. Producer negative propositions describe the accepted exclusions yet marks them rejected. Reader hypothetical edibility is genuinely rejected; the rejection itself is not. Both preserve open-right continuation.'),
('6a:1','Continued baraita: Levite dedication sin offering is not eaten. Subject and Rabbi Shimon are correctly inherited. Producer structure-to-structure continuation is valid. Reader claim-to-claim continuation conflicts with pinned runner contract; preserve reader artifact and append correction rather than treating its graph as authoritative.'),
('6a:2','Rabbi Yosei analogy, Rabbi Yehuda\'s idolatry identification and Rav Yehuda transmitting Shmuel about Zedekiah remain distinct. Producer negative wording claim has inverted rejected status; two historical claims are wrongly linked as answers to the burnt-offering wording question. It omits the explicit analogy relation to the preceding non-consumption case. Boundary of Rabbi Yosei quotation versus rhetorical gloss remains uncertain, as reader notes.6a:10 temporary ruling prevents normative generalization.'),
('6a:3','Four compatibility scenarios are retained: Yehuda twelve tribes or seven plus dragged others; Shimon eleven plus court; Meir twelve repeated sins. These are anonymous scenarios under named views, not historical chronology. Producer hypothetical status and reconciliation explicitly say so; holder tagging is ambiguous scope metadata, not a confirmed false historical assertion. Meir court-only premise appears in its question but lacks a separate typed claim, a layer omission.'),
('6a:4','Death of original sinners is an objection, not final refutation. Continuation5–10 distinguishes public and individual, rejects proposed proofs, notes survivors and ends with temporary ruling. Both preserve open tail and do not produce those context cores. Producer self-question objection edge is misdirected; its cross-utterance objection to prior accounting remains plausible and is not rejected merely for differing from reader target6a:2.')
]

findings=[]
def finding(fid,refs,category,severity,rs,ps,evidence,judgment,action,layers,kind='producer_error'):
    findings.append(dict(id=fid,refs=['Horayot '+r for r in refs],kind=kind,category=category,severity=severity,
      reader_record_ids=rs,producer_record_ids=ps,evidence=evidence,initial_interpretation=judgment,
      final_interpretation=judgment,correction_history=[],resolution_state='open_rework' if kind=='producer_error' else 'preserved_nonproducer_observation',
      proposed_action=action,affected_layers=layers,producer_snapshot_sha256=read(D/'presemantic_validation.json')['snapshot_sha256']))
finding('H184-P01',['5b:7'],'transmitter_holder_conflation','high',['h179.7.a','h179.7.a2','h179.7.c2.p'],[pid('Horayot 5b:7',s) for s in ['attributions_2','positions_2','attributions_3']],
 [ev('Horayot 5b:7','ר"ש בן אלעזר אומר משמו'),ev('Horayot 5a:7','רבי מאיר אומר'),ev('Horayot 5a:8','רבי שמעון בן אלעזר אומר משמו')],
 'Transmission record correctly identifies Meir contextually, but separate holder records still assign the transmitted rule to Shimon ben Elazar without qualification. The source establishes him as transmitter, not an independently attested holder of this report.',
 'Revise holder attribution and position consistently with the contextual Meir antecedent, or explicitly retain unresolved reported holder; preserve transmitter and antecedent uncertainty. Quarantine affected scholar-position exports pending recheck.', ['attributions','positions','reconciliation'])
for n in [5,11]:
 finding(f'H184-P02-{n}',[f'5b:{n}'],'typed_claim_omission','medium',[f'h179.{n}.c3',f'h179.{n}.c4'],[pid(f'Horayot 5b:{n}',s) for s in ['claims_1','claims_2','claims_3']],
 [ev(f'Horayot 5b:{n}', 'ר"ש תמניא בעי' if n==5 else 'שמנה פרים בעי'),ev(f'Horayot 5b:{n}','רבי שמעון לית ליה')],
 'Two independently found elimination premises are absent from claims/positions. Reconciliation mentions them, so full-proposal recall differs from typed-layer recall.',
 'Add source-anchored seven-to-eight conditional premise and tribal-court exclusion with Rabbi Shimon attribution, conditions and their eliminative role. Preserve both occurrences.', ['claims','positions','edges','reconciliation'])
finding('H184-P03',['5b:13'],'typed_claim_omission','medium',['h179.13.c2'],[],[ev('Horayot 5b:13','אילימא רבי מאיר רובא בעי')],
 'Meir majority premise is present only in reconciliation/raw source, absent from typed claims.', 'Add the elimination premise with local one-tribe scope and relation to sages identification.', ['claims','positions','edges','reconciliation'])
finding('H184-P04',['6a:3'],'typed_claim_omission','medium',['h179.20.c4'],[pid('Horayot 6a:3','questions_1')],[ev('Horayot 6a:3','לרבי מאיר דאמר בית דין מביאין ולא צבור')],
 'Meir court-only premise is correctly mentioned in the question but absent as a typed doctrinal claim; it is not another hypothetical chronology.', 'Add the asserted court-versus-public premise without turning the anonymous twelve-sins scenario into Meir\'s historical report.', ['claims','positions','reconciliation'])
for ref,rs,suffixes,quote in [
 ('5b:2',['h179.2.c1','h179.2.c2','h179.2.c3','h179.2.c4'],['claims_1','claims_2','positions_1','positions_2'],'להכי כתיב לכל העם בשגגה'),
 ('5b:17',['h179.17.c1','h179.17.c2','h179.17.c3'],['claims_1','claims_2','positions_1','positions_2'],'אם ללמד שהם שנים והלא כבר נאמר'),
 ('6a:2',['h179.19.c1'],['claims_1','positions_1'],'הכל עולה סלקא דעתך אפשר שחטאת עולה אלא הכל כעולה')]:
 finding('H184-P05-'+ref.replace(':','_'),[ref],'negation_status_scope','high' if ref!='5b:2' else 'medium',rs,[pid('Horayot '+ref,s) for s in suffixes],[ev('Horayot '+ref,quote)],
  'The producer proposition states the rejection/exclusion itself, yet assertion_mode and position status label that whole proposition rejected. At5b:2 each proposition also bundles hypothetical and accepted exclusion. Prose is informative but typed truth/status is inconsistent.',
  'Separate rejected hypothesis from accepted rebuttal, or keep the existing negative proposition and mark its own asserted status. Revalidate positions and edges against the revised propositions.', ['claims','positions','edges','reconciliation'])
for fid,ref,suffixes,rs,quote,why in [
 ('H184-P06','5b:14',['edges_1'],['h179.14.e1'],'אמרי דכתיב ויעמד יהושפט בקהל יהודה וירושלים','The offered verse answers the source inquiry; its later challenge does not make it an objection to that inquiry.'),
 ('H184-P07','5b:15',['edges_2'],['h179.15.e3'],'אלא אמר רב אחא בר יעקב','The replacement verse proof answers the one-tribe source inquiry in14, not the local question whether Jerusalem differs because of Benjamin.'),
 ('H184-P08','5b:16',['edges_1'],['h179.16.e1'],'דלמא הכי קא"ל רחמנא','The twelve-tribes alternative objects to15\'s inference; it does not object to the identical alternative formulated as its own question.'),
 ('H184-P09','6a:2',['edges_3','edges_4'],['h179.19.c2','h179.19.c3'],'דתניא רבי יהודה אומר על עבודת כוכבים הביאום','Identifying the sin and historical period does not answer how sin offerings can be called burnt offerings. The proper wording answer is the non-consumption analogy.'),
 ('H184-P10','6a:4',['edges_1'],['h179.21.e'],'והא מייתי להו הנהו דחטאו','The death objection challenges the offered account; a proposition restating that objection does not object to its own equivalent question.')]:
 finding(fid,[ref],'argument_relation_endpoint','medium',rs,[pid('Horayot '+ref,s) for s in suffixes],[ev('Horayot '+ref,quote)],why,
 'Revise the specific edge to a supported endpoint/relation, or omit an unsupported duplicate edge while preserving the real argument. Recheck linked views.', ['edges','reconciliation'])
finding('H184-P11',['6a:2'],'argument_relation_omission','medium',['h179.19.e2'],[],[ev('Horayot 6a:2','כיוצא בו אמר רבי יוסי'),ev('Horayot 6a:1','אף חטאת לא נאכלת')],
 'Explicit analogous non-consumption case is retained in source text but lacks a typed analogy relation to the preceding case.',
 'Add an analogy edge between the appropriate non-consumption claims/utterances with exact evidence; do not infer identity of legal circumstances.', ['edges','reconciliation'])
finding('H184-R01',['6a:1'],'reader_runner_endpoint_contract','medium',['h179.18.e'],[pid('Horayot 6a:1','edges_1')],[ev('Horayot 6a:1','אף חטאת לא נאכלת')],
 'Frozen reader uses continuation with claims endpoints. Pinned runner validate_apply requires structure endpoints for continuation. JSON schema alone permits this, but reader validation_receipt and intake183 blanket typed-edge pass overstate runner compatibility. Producer continuation is correctly structure-to-structure.',
 'Append an explicit reader/intake erratum; preserve original bytes. A future corrected reader graph can connect structure records for continuation. Do not penalize producer or silently rewrite frozen reader.', ['edges'], 'reader_defect')
finding('H184-U01',['6a:2'],'quotation_boundary_uncertainty','low',['h179.19.a1','h179.19.c1'],[pid('Horayot 6a:2','attributions_1'),pid('Horayot 6a:2','attributions_2')],[ev('Horayot 6a:2','כיוצא בו אמר רבי יוסי'),ev('Horayot 6a:2','הכל עולה סלקא דעתך')],
 'The introductory Yosei attribution is clear; the exact quoted-speech versus anonymous rhetorical-gloss boundary is not. Producer direct attribution is plausible but less cautious than the reader; no false attribution is established by this uncertainty alone.',
 'Retain boundary uncertainty when exporting exact speaker spans. No historical identity reassignment without evidence.', ['attributions','utterances'], 'unresolved_source_ambiguity')

# Explicit correspondence for all48 independent core claims; a zero means typed-layer omission.
claim_maps = [[1,1,2,2],[1],[2,3],[1,2,0,0,3],[2,1],[1,2],[1,2],[1,1],[],[1,2,0,0,3],[1,2,3],[1,0,2],[1,2],[2],[1],[1,2,3],[1],[2,3,4],[1,2,3,0,4],[1]]
claim_alignment=[]
for x,nums in zip(B,claim_maps):
    claims=[r for r in x['reader'] if r['layer']=='claims'];assert len(claims)==len(nums)
    for rr,n in zip(claims,nums):
        target=pid(x['ref'],f'claims_{n}') if n else None
        if target: assert target in pi
        issues=[f['id'] for f in findings if rr['id'] in f['reader_record_ids'] and f['kind']=='producer_error']
        claim_alignment.append(dict(ref=x['ref'],reader_record_id=rr['id'],producer_record_id=target,
          disposition='present_with_recorded_issue' if n and issues else 'represented_at_different_granularity' if n else 'absent_from_typed_claim_layer',
          finding_ids=issues,reader_evidence=rr['evidence'],producer_evidence=pi[target]['evidence'] if target else []))

reviews=[]
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
for x,(short,note) in zip(B,notes):
    assert x['ref']=='Horayot '+short
    cells=[]
    for layer in layers:
        fs=[f for f in findings if x['ref'] in f['refs'] and layer in f['affected_layers']]
        status='rework_targeted' if any(f['kind']=='producer_error' for f in fs) else 'reader_correction_only' if any(f['kind']=='reader_defect' for f in fs) else 'uncertainty_preserved' if fs else 'compared_no_confirmed_error'
        cells.append(dict(layer=layer,status=status,finding_ids=[f['id'] for f in fs],
            reader_record_ids=[r['id'] for r in x['reader'] if r['layer']==layer],
            producer_record_ids=[r['id'] for r in x['producer'] if r['layer']==layer],
            coverage=next(c for c in x['coverage'] if c['layer']==layer),
            interpretation_note=note))
    reviews.append(dict(ref=x['ref'],exact_source=ev(x['ref'],x['text']),source_text_sha256=hashlib.sha256(x['text'].encode()).hexdigest(),
      initial_interpretation=note,final_interpretation=note,corrections=[],layers=cells,
      boundary_assessment='Source-segment granularity versus discussion boundary is not by itself treated as a defect; explicit continuation and semantic status checked separately.',
      conditions_assessment='Required factual conditions checked jointly in proposition, evidence, position and reconciliation. Topic-label conditions arrays are not treated as semantic erasure when factual scope survives elsewhere; structured condition normalization recommended.',
      question_assessment='No unsupported complete-answer enum or mandatory question-to-claim architecture imposed. Composite questions are assessed on actual lost distinctions and edge routing.',
      source_to_reader_to_producer_claim_alignment=[a for a in claim_alignment if a['ref']==x['ref']]))

context_refs=['Horayot 5a:3','Horayot 5a:7','Horayot 5a:8','Horayot 5b:1']+[f'Horayot 6a:{i}' for i in range(5,11)]
save('context_evidence.json',{'context_full_review_credit':0,'production_authorization_for_context':False,'evidence':[ev(ref,texts[ref]) for ref in context_refs]})
save('per_ref_comparison.json',{'role':'NONBLIND comparator','core_count':20,'layer_cells':160,'reviews':reviews,'claim_alignment_count':len(claim_alignment),'typed_claim_omission_occurrences':sum(a['producer_record_id'] is None for a in claim_alignment)})
save('discrepancies.json',{'findings':findings,'initial_judgments_preserved':True,'producer_mutations':False,'reader_mutations':False,'adjudication_with_producer_or_reader':False})
save('reader_intake_erratum.json',{'finding':next(f for f in findings if f['id']=='H184-R01'),'reader_sha256':sha(R/'delegated179/reading.json'),'intake183_sha256':sha(R/'HORAYOT179_READING_INTAKE_183.json'),'earlier_readiness_limit':'Readiness checked pins and exact spans, not typed-edge runner compatibility; readiness is unchanged.','status':'APPEND_ONLY_ERRATUM','source_reading_credit_decision':'Root-owned; comparator does not alter intake credit.','pin_contract':{'runner_sha256':'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0','rule':'if relation == continuation: source and target layers must both be structure'},'affected_reader_edge':ri['h179.18.e']})
errors=[f for f in findings if f['kind']=='producer_error']
v={'artifact_kind':'exact_version_nonblind_semantic_comparison','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'verdict':'REWORK_TARGETED','scope':'Exactly20 cores Horayot5b:2–6a:4; eight layers; no tractate-wide verdict',
 'snapshot_sha256':'7b80d7a1e22851aca7f799fb6310422fc03b897499e650af8cbf4bec81568cb3','proposal_sha256':'5bd8dc62185086b3d91a5e6cf40bcd8c0b5039211df8ecb40659f8dda69b5798',
 'source_reading_sha256':'f448765157c74a6f6ae83f52612184caf18f8e224ce7a9ba3c82035666ef50f7','authorization_sha256':'a44cbe8c5ff920ae12536d769d74ef9b2e743445972221b94617a252de766d3b',
 'owner':'/root/horayot_prepare_20261130','epoch':3,'production_contract_commit':'15bba19d80273232b4554dfe507ceb37e97843a2',
 'source_sha256':job['source']['sha256'],'schema_sha256':job['common_documents'][1]['sha256'],'protocol_sha256':job['common_documents'][0]['sha256'],
 'mechanical_integrity':'PASS: independent read-only nine-proposal replay; pins; owner transition; current successor; source exactness; submitted receipts; two export directories byte-equal',
 'core_count':20,'original_plan_count':10,'targeted_only_count':10,'context_full_review_credit':0,'independent_core_claims':48,'typed_claim_omission_occurrences':6,
 'omission_interpretation':'Six claims across four source occurrences missing from typed claim layer; these premises survive in reconciliation or question prose. Not six entirely absent ideas or a corpus recall estimate.',
 'producer_finding_count':len(errors),'reader_defect_count':1,'unresolved_source_ambiguity_count':1,
 'findings_by_category':dict(collections.Counter(f['category'] for f in errors)),
 'required_rework':['Repair5b:7 reported-holder/transmitter inconsistency and quarantine affected scholar-position views.','Separate rejected hypotheses from accepted negative rebuttals at5b:2,5b:17,6a:2.','Restore six independent typed premises at5b:5/11/13 and6a:3.','Repair enumerated argument-edge endpoints and missing analogy; preserve valid cross-utterance relations.','Revalidate dependent records and exports under a separately authorized immutable successor; do not inherit this version\'s review unchanged.'],
 'scope_of_hold':'Affected claims, attributions, positions, argument edges and dependent semantic exports within this20core proposal; no assertion of a shared corpus/tool defect or stop of unrelated valid work. Existing general admission hold retained.',
 'comparison_credit_candidate':20,'comparison_credit_awarded_by_this_agent':0,'source_credit_change':0,'full_admission':False,'ml_eligible':False,'task_eligible_count':0,'human_certification':False,
 'exposure':{'nonblind':True,'candidate_inspected':False,'accepted_producer_records_inspected':True,'original_reader_contact':False,'semantic_inspection_started_after_saved_presemantic_validation':True},
 'limits':['No scholar certification or practical halakhic decision.','No fresh blind reading claim; frozen179 is an independent but fallible source reading.','No full tractate or context-core credit.','No producer/source/reader mutation.','Ownership bytes and coordinator authorization hash verified; no cryptographic signer authentication claimed.','Repeated source occurrences remain distinct; denominators are segments and independent claims, not unique topics.']}
save('verdict.json',v)
save('exposure.json',{'agent':'/root/compare_horayot184','mode':'NONBLIND','readiness_sha256':sha(D/'readiness.json'),'accepted_snapshot_sha256':v['snapshot_sha256'],'accepted_proposal_sha256':v['proposal_sha256'],'frozen_source_reading_sha256':v['source_reading_sha256'],'contacted_original_reader':False,'producer_feedback_received':False,'unsubmitted_candidate_used':False,'source_only_reading_not_modified':True,'exact_accepted_snapshot_used':True})

# Independent final source checks over saved source evidence and both compared record sets.
assert sha(D/'readiness.json')=='7455905db7f8cf6b4d469a71ad8976c7f3083243caeedafa39ddfcd633891908'
assert sha(R/'delegated179/reading.json')==v['source_reading_sha256']
assert len(reviews)==20 and sum(len(x['layers']) for x in reviews)==160
assert len(claim_alignment)==48 and sum(a['producer_record_id'] is None for a in claim_alignment)==6
for x in reviews:
    e=x['exact_source'];assert texts[e['ref']][e['start_char']:e['end_char']]==e['quote']
for f in findings:
    for rid in f['reader_record_ids']:assert rid in ri
    for rid in f['producer_record_ids']:assert rid in pi
    for e in f['evidence']:assert texts[e['ref']][e['start_char']:e['end_char']]==e['quote']
save('validation.json',{'status':'PASS_ARTIFACT_AND_PIN_CHECKS','semantic_verdict':'REWORK_TARGETED','per_ref_count':20,'eight_layer_cells':160,'independent_core_claims_mapped':48,'producer_records_inspected':sum(len(x['producer']) for x in B),'reader_records_inspected':sum(len(x['reader']) for x in B),'all_finding_record_ids_exist':True,'all_finding_quotes_exact':True,'frozen_readiness_unchanged':True,'frozen_reader_unchanged':True,'no_test_run_claims_scholarly_truth':True,'presemantic_validation_sha256':sha(D/'presemantic_validation.json'),'failures_preserved':['Initial assumed delegated183/delegated185 directory names absent; found actual root receipt names before proceeding.','Earlier readiness default-cp1252 read failed, retried UTF-8; preserved in unchanged readiness.']})
files={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='hash_manifest.json'}
save('hash_manifest.json',{'artifact_kind':'immutable_comparison184_freeze','snapshot_sha256':v['snapshot_sha256'],'files':files,'no_original_artifact_overwrite':True})
print(json.dumps({'verdict':v['verdict'],'producer_findings':len(errors),'reader_defects':1,'claim_layer_omissions':6,'manifest_sha256':sha(D/'hash_manifest.json')}))
