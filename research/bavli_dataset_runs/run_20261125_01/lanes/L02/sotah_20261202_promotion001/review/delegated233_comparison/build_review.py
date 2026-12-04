"""Serialize manually adjudicated source comparisons; no automatic semantic grader."""
import json, pathlib, hashlib
O=pathlib.Path(__file__).parent
R=O.parent
P=pathlib.Path('F:/Sefaria_QA/readiness_20261202/L02_sotah/detached')
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    p=O/n
    assert not p.exists(),str(p)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
D=read(O/'comparison_inputs.json')
S={x['ref']:x['source'] for x in D}
reader=read(R/'delegated228_source/reading.json')
producer=read(P/'candidate_epoch4.json')
rm={x['id']:x for x in reader['records']}
pm={x['id']:x for x in producer['records']}
def evidence(ref,quote=None):
    t=S[ref]['text']; quote=t if quote is None else quote; start=t.index(quote)
    return dict(ref=ref,segment_id=S[ref]['id'],start_char=start,end_char=start+len(quote),quote=quote)
F=[]
def finding(fid,kind,refs,layers,rids,pids,assessment,action,severity='medium'):
    F.append(dict(id=fid,kind=kind,severity=severity,refs=refs,affected_layers=layers,reader_record_ids=rids,producer_record_ids=pids,evidence=[evidence(x) for x in refs],initial_comparator_interpretation=assessment,final_comparator_interpretation=assessment,corrections=[],repair_request=action))
finding('S233-P01','producer_question_context_omission',['Sotah 4a:19','Sotah 4a:21','Sotah 4b:1'],['questions','reconciliation'],['s228.questions.68','s228.questions.88','s228.questions.90'],['sot.d1202.q15','sot.d1202.q19','sot.d1202.q20'],
 'q15 asks only distant/near without identifying the weaver-thread tying measure. q19/q20 list adjectives/materials without identifying the loaf-in-basket extraction measure. Their conditions and links are empty. Exact evidence and surrounding claims preserve the context, but the question formulations are not independently comparable. The reader is similarly terse and does not cure this omission. Uncertain referents of particular adjectives need not be decided to state the certain activity being measured.',
 'Revise these three questions with the certain measurement context: tying a weaver thread for q15; reaching into the basket to take a loaf for q19/q20. Explicitly retain q20 as continuation of the same alternatives and keep all five pairs and unresolved outcome. Preserve uncertainty about the particular far/near or fresh/old referents. Update only necessary immutable dependency closure; do not invent resolutions.')
finding('S233-P02','producer_reported_authority_omission',['Sotah 4a:14','Sotah 4a:15','Sotah 4a:16','Sotah 4a:17','Sotah 4a:18'],['attributions','reconciliation'],['s228.attributions.62','s228.attributions.63'],['sot.d1202.c02','sot.d1202.c04','sot.d1202.c07','sot.d1202.c09','sot.d1202.c12','sot.d1202.c13'],
 'The producer correctly marks the harmonizing voice anonymous and preserves the named Tannaim in prose. However all structured attribution rows for these five report-comparisons identify only anonymous Gemara. No linked named reported-authority attribution represents Eliezer, Joshua, Ben Azzai, Akiva, or Judah ben Beteira in these repeated occurrences. At 4a:18 the independent reader specifically retains Judah as the reported position holder and Akiva as the quoted/addressee authority. The anonymous interpretive voice is not a substitute for the named authority whose measure is being reported.',
 'Add evidence-bound named reported-authority/quoted-authority attributions for the five compared measures and the Akiva-relative reply in 4a:18, linked to the appropriate reported claims. Preserve anonymous narrator/interpretive utterances and do not recast the harmonizations as verbatim personal Tannaitic speech. Earlier base occurrences do not replace these repeated source occurrences.')
finding('S233-P03','producer_atomic_warrant_and_support_omission',['Sotah 4b:9'],['claims','utterances','positions','attributions','edges','reconciliation'],['s228.claims.172','s228.edges.174'],['sot.d1202.c41','sot.d1202.u41','sot.d1202.p41'],
 'c41 retains the Torah-study exception and Torah/high-priest comparison in one proposition, but the separately asserted scriptural explanation of יקרה (דכתיב בה ... יקרה היא מפנינים מכהן גדול שנכנס לפני ולפנים) has no independent warrant record or support edge. The reader distinguishes this rationale from the adultery/Gehinnom conclusion. Thus literal content is present, but atomic argument structure is incomplete; this is not a missing Torah exception or a false conclusion.',
 'Separate or add the evidence-bound Torah-value/inner-sanctuary warrant and link it as support for the corrected interpretation/conclusion, retaining even-if-he-studied-Torah and both Rava objections. Use suitable provisional attribution; do not turn the high-priest comparison into a new practical ruling.')
finding('S233-P04','producer_distinction_edge_omission',['Sotah 4b:10','Sotah 4b:11'],['edges','reconciliation'],['s228.edges.184'],['sot.d1202.c42','sot.d1202.c44'],
 'The producer correctly distinguishes Yohanan transmitting Shimon ben Yohai in c42 from Yohanan own statement in c44 and their position metadata. The explicit דידיה contrast has no typed distinction edge between those propositions. The independent reader supplies that relation. This is an argument-relation omission, not mistaken authorship or a demonstrated logical dispute.',
 'Add evidence-bound distinction edge from c44 (Yohanan own saying) to c42 (reported Shimon ben Yohai saying), preserving both holders and transmission. Do not label disagreement, retraction or mutually exclusive rulings.')
finding('S233-R01','reader_invalid_typed_continuation',['Sotah 4a:21','Sotah 4b:1'],['edges'],['s228.edges.91','s228.questions.90','s228.questions.88'],[],
 's228.edges.91 uses relation continuation with question-to-question endpoints. Pinned runner line123 requires both endpoints structure. A read-only neutral coordinate mapping followed by validate_apply fails exactly with continuation endpoints must be structure. JSON Schema permits the relation string and string endpoint IDs but does not express this cross-record restriction. Reader build_reading checks endpoint existence, not endpoint layers. Original schema_valid/links_valid receipts remain intact and are narrower than full runner validity.',
 'Root may issue an additive typed-edge correction; preserve original228 freeze. Represent continuation with suitable structure endpoints or another supported valid mechanism. Do not copy this invalid reader edge into producer. No blanket source-evidence invalidation.','medium')
finding('S233-R02','reader_unsupported_name_expansion',['Sotah 4a:19'],['attributions','utterances','positions'],['s228.attributions.67','s228.utterances.64','s228.positions.66'],[],
 'Reader expands ר"א בן ירמיה to R. Eliezer b. Jeremiah without uncertainty. The pinned source and reread context 4a:3 repeat only the abbreviation; unlike the distinct Eliezer at 4a:11, this occurrence is not expanded in the checked source. Producer retains the abbreviation and uncertainty. This is insufficient support for a uniquely resolved identity, not a finding that Eliezer is historically false.',
 'Retain abbreviated authority or mark expansion provisional pending independently sourced identity evidence. No producer change requested.','low')
finding('S233-R03','reader_rationale_status_error',['Sotah 4a:15','Sotah 4a:17'],['claims','utterances','positions'],['s228.claims.44','s228.positions.45','s228.utterances.43','s228.claims.54','s228.positions.55','s228.utterances.53'],[],
 'Reader labels the propositions That would collapse this opinion into Eliezer/Ben Azzai as rejected. These conditional consequences are the accepted local reasons for rejecting the equality proposal, not themselves rejected claims. Producer correctly asserts each conditional rationale and describes its rejection target in local_status.',
 'Additive reader correction should distinguish the accepted conditional objection from the rejected equality suggestion. Preserve original interpretations and quotations.','low')
F[4]['additive_correction_disposition']='Original typed-edge defect resolved by source-only v2 removal of edge91; open-tail inventory also corrected. All203 surviving records unchanged and mapped corrected reader passes full pinned runner validation. Initial finding and evidence retained; see reader_correction_binding.json. R02/R03 remain.'
write('findings.json',{'findings':F,'producer_repair_requests':4,'reader_findings':3,'source_text_material_claim_content_omissions':0,'qualification':'Zero wholly missing claim content does not imply complete atomic/argument/attribution/question representation.'})

# Manually established semantic correspondences, including supported differences.
claims={23:'01',29:'03',39:'05',44:'06',34:'08',49:'10',54:'11',59:'13',65:'14',71:'15',75:'16',81:'17',85:'18',93:'20',97:'21',104:'23',108:'24',112:'25',116:'26',186:'27',124:'29',129:'30',134:'31',139:'32',144:'33',148:'34',152:'35',190:'36',157:'37',194:'38',167:'41',172:'41',176:'42',198:'43',181:'44',202:'45'}
questions={21:'q01',27:'c02',37:'c04',42:'q06',32:'c07',47:'c09',52:'q11',57:'c12',68:'q15',78:'q17',88:'q19',90:'q20',101:'q22',120:'q28',155:'q37',162:'q39',163:'q40'}
edges={26:'e01',31:'e03',41:'e05',46:'e06',36:'e08',51:'e10',56:'e11',61:'e13',73:'e15',83:'e17',91:None,95:'e20b',102:'e22',106:'e23',110:'e24',114:'e25',188:'e27',122:'e28',127:'e29',146:'e33',150:'e34',192:'e36',161:'e37',196:'e38',164:'e39',165:'e40',170:'e41',174:None,200:'e43',184:None,204:'e45'}
attrs={25:'aq01',62:None,63:None,67:'a14',69:'aq15',77:'a16',79:'aq17',87:'a18',89:'aq19',99:'t21',100:'a21',118:'t26',119:'a26',121:'aq28',126:'a29',131:'t30',132:'a30',136:'t31',137:'a31',141:'t32',142:'a32',154:'a35',159:'t37',160:'a37',169:'a41',178:'t42',179:'a42',183:'a44'}
M=[]
for rec in reader['records']:
    num=int(rec['id'].split('.')[-1]); layer=rec['layer']; targets=[]; status='represented'; note='Manual semantic correspondence, not byte or label equality.'
    if layer=='claims': targets=['sot.d1202.c'+claims[num]]
    elif layer=='questions':
        targets=['sot.d1202.'+questions[num]]
        if questions[num].startswith('c'):
            status='supported_representation_difference'; note='Reader reconstructs a question from התם/הכא juxtaposition; producer preserves the discrepancy as a claim and the answer/correction relation. No mandatory inferred-question record assumed; reader explicit label is stronger than literal interrogative syntax.'
    elif layer=='edges':
        targets=[] if edges[num] is None else ['sot.d1202.'+edges[num]]
        if num==91: status='reader_typed_defect';note='S233-R01; producer preserves both question portions and unresolved outcomes without copying invalid edge.'
        elif num in [174,184]:status='producer_relation_omission';note='S233-P03' if num==174 else 'S233-P04'
        elif num in [41,51]:status='supported_representation_difference';note='Reader answer to reconstructed question versus producer correction of discrepancy claim; both preserve the explicit אימא correction.'
    elif layer=='attributions':
        targets=[] if attrs[num] is None else ['sot.d1202.'+attrs[num]]
        if num in [62,63]:status='producer_attribution_omission';note='S233-P02'
        if num==169:targets+=['sot.d1202.aq39','sot.d1202.aq40']
    elif layer=='positions':
        cnum=int(rec['content']['claim_id'].split('.')[-1]);targets=['sot.d1202.p'+claims[cnum]]
    elif layer=='utterances':
        linked=next(x for x in reader['records'] if x['layer']=='claims' and rec['id'] in x['links']);targets=['sot.d1202.u'+claims[int(linked['id'].split('.')[-1])]]
    elif layer=='structure':
        ref=rec['evidence'][0]['segment_id']; targets=[x['id'] for z in D if z['ref']==ref for x in z['producer_records'] if x['layer']=='structure'];note='Exact primary source partition preserved. Local piece versus larger-topic boundary labels are not treated as automatic disagreement.'
    assert all(t in pm for t in targets)
    related=[x['id'] for x in F if rec['id'] in x['reader_record_ids']]
    M.append({'reader_record_id':rec['id'],'layer':layer,'producer_record_ids':targets,'disposition':status,'note':note,'related_findings':related})
assert len(M)==204 and len({x['reader_record_id'] for x in M})==204
write('all_reader_record_mappings.json',M)

notes=[
 'Rav Ashi wind-return alternatives remain literal and unresolved; anonymous תיקו not a named ruling. Prior Abaye context differentiates walking around from wind return.',
 'Eliezer reported measures reconciled as equal; no independent adopted dispute. Structured named report-authority omission P02. Reconstructed reader question versus producer claim is supported difference.',
 'Joshua combined mixing and drinking retained. Equality suggestion rejected because it collapses Joshua into Eliezer; conditional reason itself is accepted (reader R03). P02 named report authority.',
 'Ben Azzai egg-roasting equals drinking, not mixing plus drinking. P02 named report authority; question reconstruction difference does not establish lost source content.',
 'Akiva roasting plus swallowing retained; equality proposal rejected by Ben Azzai collapse. Reader rationale-status R03 and producer attribution P02.',
 'Judah ben Beteira relative reply to Akiva retained with three eggs successively, swallowing alone equivalent to roasting and swallowing. Structured named authorities missing P02.',
 'Weaver tying measure and Rav Ashi far/near question remain unresolved. No invented tool location. Question context P01 and reader unsupported name expansion R02.',
 'Hanin splinter-removal measure, tightness alternatives, and unresolved outcome preserved; no alternative selected.',
 'Pelimo loaf-in-basket measure and first three paired conditions preserved; continuation required. P01 question context; no local outcome falsely assigned before next core.',
 'Same Rav Ashi loaf question continues wheat/barley and soft/hard, תיקו covers all alternatives. Producer links both question parts to outcome. P01 context; reader continuation edge R01 invalid.',
 'Isaac bar (Rav) Yosef transmitter distinct from Yohanan holder; personal measure explanation challenged by unmarried Ben Azzai premise, not settled biography.',
 'All three anonymous alternative answers preserved without priority: marriage then separation, unnamed teacher, divine secret. No teacher invented or biographical conclusion selected.',
 'Rav Avira alternates Ami and Asi authorities, not joint authorship or order-resolved identity. Handwashing simile and scriptural warrant preserved, later Rava challenge retained.',
 'Rava word-order objection and replacement prostitution-to-bread-need interpretation preserved. No confusion with Rav or deletion of initial exposition.',
 'Zerika transmits abbreviated RA; Hiyya bar Ashi transmits Rav. First/last water directions distinct, baraita supports elevation only, returning-water contamination risk preserved.',
 'Abbahu drying-hands simile distinguished from no washing; Ezekiel warrant preserved. No new empirical impurity ruling inferred from simile.',
 'Verse question answered by Yohanan via Hiyya bar Abba; arrogance/adultery interpretation and warrant preserved and marked challenged by next Rava passage.',
 'Both Rava wording objections retained. Even-Torah-study condition and Gehinnom conclusion intact; independent Torah-value rationale compressed and support edge omitted P03.',
 'Yohanan transmits Shimon ben Yohai, not own teaching. Pride/idolatry simile and paired תועבה warrant preserved. No later discussion falsely concluded.',
 'Yohanan own teaching distinguished from prior transmission in content; pride/denial simile and high-heart/forgetting proof preserved. Typed distinction missing P04; 4b12 onward context only.'
]
rows=[]
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
for x,note in zip(D,notes):
    cells=[]
    for layer in layers:
        rc=next(y for y in x['reader_coverage'] if y['layer']==layer);pc=next(y for y in x['producer_coverage'] if y['layer']==layer)
        findings=[f['id'] for f in F if x['ref'] in f['refs'] and layer in f['affected_layers']]
        cells.append({'layer':layer,'reader_coverage':rc,'producer_coverage':pc,'reader_record_ids':[y['id'] for y in x['reader_records'] if y['layer']==layer],'producer_record_ids':[y['id'] for y in x['producer_records'] if y['layer']==layer],'disposition':'findings_or_qualifications' if findings else 'source_checked_no_material_defect_identified','findings':findings,'zero_disposition_reviewed':rc['extraction_result']!='records_found' or pc['extraction_result']!='records_found','source_based_assessment':note})
    rows.append({'ref':x['ref'],'exact_source_evidence':evidence(x['ref']),'initial_comparator_interpretation':note,'final_comparator_interpretation':note,'corrections':[],'cells':cells})
assert len(rows)==20 and sum(len(x['cells']) for x in rows)==160
write('per_ref_comparison.json',rows)
write('preserved_interpretations.json',{'reader_initial_frozen_manifest_sha256':sha(R/'delegated228_source/immutable_manifest.json'),'reader_initial_reading_sha256':sha(R/'delegated228_source/reading.json'),'initial_reader_records_and_coverage':'comparison_inputs.json contains exact original per-ref records and coverage; all204 IDs mapped separately. Original validation PASS is preserved, with additive typed caveat R01.','producer_initial_records_and_coverage':'comparison_inputs.json preserves exact candidate per-ref records and coverage.','producer_observations':read(P/'exact_cell_observations_epoch4.json'),'producer_exposure':read(P/'EXPOSURE_HISTORY.json'),'reader_exposure':read(R/'delegated228_source/exposure.json'),'supported_representation_differences':['Juxtaposed התם/הכא contradictions may be represented as discrepancy claims with answer/correction edges; a separate inferred-question record is not mandatory merely because reader created one.','Nullable position question_id does not alone establish an omission when a valid answer edge retains relation.','Anonymous interpretive voice is retained even where reported authorities require separate attribution.','Scriptural warrant voice versus the expositor using it is a representational distinction; no forced uniquely certain speech-boundary conclusion.','Different local primary-interval boundaries versus encompassing topic boundaries do not alone prove a source omission.'],'remaining_uncertainties':['Far/near referent in weaver measure; referents of loaf adjectives; all Rav Ashi measurement alternatives unresolved.','Abbreviated RA ben Yirmeya and RA after Zerika not uniquely expanded from checked source.','Parenthetical Rav in Isaac bar (Rav) Yosef preserved.','Avira Ami/Asi alternatives, unnamed Ben Azzai teacher, and three alternative explanations not resolved.'],'comparator_corrections':[],'source_attribution':'Sefaria export / Wikisource Talmud Bavli; CC-BY-SA without invented numeric version.'})
write('verdict.json',{'verdict':'REWORK_TARGETED','review_mode':'NONBLIND_CANDIDATE_ONLY','core_count':20,'layer_cells':160,'scope_first':'Sotah 4a:13','scope_last':'Sotah 4b:11','candidate_proposal_sha256':sha(P/'candidate_epoch4.json'),'predicted_snapshot_sha256':sha(P/'predicted_snapshot_epoch4.json'),'base_snapshot_sha256':'91eb70119c85ce79a7db46b31fc6eea59519398cf0da6e6502dcfc959a4585b8','producer_findings':['S233-P01','S233-P02','S233-P03','S233-P04'],'reader_findings':['S233-R01','S233-R02','S233-R03'],'all_independent_records_mapped':204,'all_independent_claims_examined':36,'wholly_missing_material_claim_content':0,'limitations':'Atomic warrant/typed relations, named report attributions and independently comparable questions need bounded repair. Reader typed-edge/status/name defects are separate and do not invalidate all source evidence.','source_credit_granted':0,'comparison_credit_granted':0,'promotion_authorized':False,'eligibility_granted':False,'admission_granted':False,'human_certification':False,'context_credit':0,'producer_mutation':False,'frozen_reader_mutation':False,'next_core_production_authorized':False})
write('validation.json',{'pins_and_full_replay':'presemantic_validation.json','reader_typed_contract':'reader_typed_check.json','all204_reader_records_in_mapping':True,'all20refs160cells_checked':True,'all_zero_dispositions_checked':True,'manual_semantic_assessment':'Source and frozen reader findings checked independently of producer reconciliation checklist; mappings are serialization of manual comparison, not an automated semantic validator.','full_source_context':'context_evidence.json; Sotah4a:1–5a:5 as listed, no context credit','source_offsets_checked':True,'producer238_record_source_spans_runner_checked':True,'original_reading_and_producer_preserved':True,'no_preparer_PASS_inheritance':True,'no_contact_with_reader_or_producer':True,'remaining_qualifications':['AI provisional review, no human certification','Candidate-only; no current successor or authorization to promote inferred','Typed continuation failure is limited to reader edge91; original schema/offset/existence results remain true within scope.']})
write('correction_effect.json',{'reader_versions_bound':'reader_correction_binding.json','original_reader_record_count':204,'corrected_reader_record_count':203,'original_R01_preserved_but_corrected_in_v2':True,'remaining_reader_semantic_caveats':['S233-R02','S233-R03'],'producer_findings_unchanged':True,'no_new_credit':True,'read_only_lookup_disclosure':'First correction manifest lookup used immutable_manifest.json; directory listing identified actual immutable_manifest.v2.json, then exact requested hash verified. No files modified by lookup.'})
write('hash_manifest.json',{'artifact_kind':'immutable_nonblind_candidate_comparison233','files':{p.name:sha(p) for p in sorted(O.iterdir()) if p.is_file()},'source_reading_not_to_be_sent_to_producer':True})
print('manifest',sha(O/'hash_manifest.json'))
print('verdict',sha(O/'verdict.json'))
