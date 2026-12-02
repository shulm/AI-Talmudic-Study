import json, pathlib, hashlib, collections
R=pathlib.Path(__file__).resolve().parent.parent; O=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('F:/Sefaria_QA/readiness_20261202/L03_arakhin/cycle2_candidate_v2')
read=lambda p:json.loads(p.read_text('utf-8-sig'))
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,value):
    p=O/name
    text=json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    if p.exists():
        assert p.read_text('utf-8')==text,name
    else:p.write_text(text,encoding='utf-8')
reader=read(R/'delegated273_source/initial_reading.json'); prop=read(P/'INITIAL_PROPOSAL.json'); candidate=read(P/'CANDIDATE.json')
inv=read(P/'detached_job/source_inventory.json'); byref={z['ref']:z for z in inv}; refs={z['id']:z['ref'] for z in inv}
active={z['id']:z for z in candidate['records'] if z['release_state']=='valid'}
cores=list(dict.fromkeys(c['segment_id'] for c in reader['coverage']))
def ids(tokens):
    return ['ar.e3.b008.'+v[1:] if v.startswith('@') else 'ar.e3.b009.'+v for v in tokens.split()]
raw={
'13a':'@yehuda_declarer @yehuda_no_subject @context.yehuda_why','13b':'@context.yehuda_broader','13c':'tumtum_declarer tumtum_not_subject androgynos_declarer androgynos_not_subject',
'14a':'@context.rava_meir_result','14b':'@context.rava_meir_reason','14c':'@context.rava_yehuda_reason','14d':'@context.rava_yehuda_result','15a':'@context.ezra','15b':'@context.no_daat','16a':'@context.with_daat','16b':'@context.ezra','17':'@context.stored','18a':'@context.meila_q','18b':'@context.no_benefit @context.no_meila','19a':'altar_no_meila','19b':'@context.maintenance_meila','20':'@context.discouragement',
'1a':'donation_accept','1b':'donation_refuse','2':'stage_distinction','3a':'begin_no_gifts','3b':'end_identifiable_no','3c':'end_unidentified_yes','3d':'raven_example','4a':'royal_objection','4b':'monarchy_exception','4c':'shmuel_monarchy','5a':'produce_examine','5b':'produce_priest','5c':'produce_store','5d':'produce_heaven_concern','6a':'beam_examine','6b':'beam_cut_use','6c':'beam_store','6d':'beam_heaven_concern','7':'name_only_hyp','8a':'no_name_store','8b':'beam_novelty','8c':'name_not_place','9':'handles_cut_store','10a':'charity_use','10b':'self_only_hyp','10c':'both_users','11a':'zeira_alay','11b':'zeira_zo','12a':'rava_reverse_zo','12b':'rava_reverse_alay','12c':'no_wording_difference','context13':'context.charity_baraita','context14a':'context.no_delay','context14b':'context.heqdesh_use_no context.charity_use_yes','context15':'context.alternate_composite','context16a':'context.before_collector','context16b':'context.after_collector','context6b1':'context.yannai_practice context.yannai_exception'}
cm={k:ids(v) for k,v in raw.items()}
qm={k:ids(v) for k,v in {'13':'@context.yehuda_why','17':'@context.yehuda_verse_q','18':'@context.meila_q','19':'v2.meila_baraita_q','1':'donation_conflict','3':'identifiable_q','4':'royal_objection','6':'beam_objection','12':'rava_reverse_q','context13':'context.charity_baraita_q'}.items()}
eraw={'13answer':'@context.yehuda_reason','13proof':'@context.tumtum_basis @context.androgynos_basis','15support':'@context.meir_outcome_basis','15reason':'no_daat_rava_evaluation','16reason':'@context.yehuda_reason_basis','16objection':'@context.yehuda_outcome_objection','17answer':'@context.stored_answer','18proof':'@context.no_meila_basis','18obj':'stored_consequence_objection','19obj':'meila_question_counter','19refute':'@context.stored_counter','20answer':'@context.replacement_answer replacement_to_yehuda_challenge','20correct':'@context.replacement','20qual':'',
'1conflict':'baraita_conflict','2answer':'stage_answers','3example':'example_answer','3dist':'begin_stage_detail stage_qualifies_refuse','3dist2':'endyes_stage_detail stage_qualifies_accept','3support':'endno_stage_detail','4obj':'royal_objection_target','4answer':'royal_answer','4proof':'royal_support','5reason':'produce_reason','6reason':'beam_reason','7obj':'name_inference_objection','7infer':'name_only_hyp beam_store beam_objection','8reject':'reject_name_inference','8answer':'beam_answer','8reason':'name_remainder_reason','9proof':'handles_support','10limit':'self_only_hyp self_only_correction charity_use','10correct':'self_only_correction','11limit':'zeira_qualification','12obj':'reverse_zo_reason rava_challenge_zeira zeira_zo_restrict','12obj2':'reverse_alay_contrast rava_challenge_zeira','12correct':'final_corrects_zeira_alay','12resolve':'final_answer','context14answer':'context.baraita_use_answer','context14support':'context.baraita_support_rava','context15parallel':'context.alternate_quotation','context15support':'context.alternate_wording','context16qual':'context.collector_limit charity_use no_wording_difference','context6b1':'context.yannai_qualification','continuation1':'charity_structure','continuation2':'charity_structure context.yannai_exception'}
em={k:ids(v) for k,v in eraw.items()}
sm={k:ids(v) for k,v in {'s13':'non_jew_closed','s14_16':'non_jew_closed','s17_20':'non_jew_closed','s1_4':'donation_structure','s5_9':'terumah_structure','s10_12':'charity_structure','s13_16context':'charity_structure','s6b1context':'charity_structure context.yannai_exception'}.items()}
for m in [cm,qm,em,sm]:
    for v in m.values():
        for i in v: assert i in active,i
def source_rows(refs_):
    return [{'ref':ref,'segment_id':byref[ref]['id'],'start_char':0,'end_char':len(byref[ref]['text']),'quote':byref[ref]['text']} for ref in refs_]
findings=[
 {'id':'A283-P01','severity':'targeted_rework','refs':['Arakhin 5b:13','Arakhin 5b:17','Arakhin 5b:18'],'records':ids('@context.yehuda_why @context.yehuda_verse_q @context.meila_q'),
 'issue':'Three inherited question records newly used for core coverage leave the comparative case implicit. The first omits the non-Jewish fixed-valuation case and Rabbi Yehuda; the second names Rabbi Yehuda and a verse fragment but omits his non-Jewish declaring capacity being challenged; the third says only If so and does not identify Avimi’s stored-away valuation payment or its hypothetical no-meila consequence.',
 'source_assessment':'These referents are explicit across 5b:13–19. Evidence quotations and producer coverage prose supply them, but the structured question formulations/conditions omit them. This is a bounded question-comparability defect, not an omitted source passage or schema-validation failure.',
 'request':'Create immutable successors with explicit case, branch and condition: (1) why Yehuda includes a non-Jew as fixed-valuation declarer but excludes that person as subject; (2) how that declaring capacity accords with the building-exclusion verse; (3) if the non-Jew’s valuation payment is put away as Avimi proposed, should it consequently lack meila liability? Preserve the hypothetical challenge and the distinct 5b:19 counter-baraita question. Update all dependent edges, coverage and observation bindings; preserve originals.'},
 {'id':'A283-P02','severity':'targeted_rework','refs':['Arakhin 5b:15','Arakhin 5b:16','Arakhin 5b:17','Arakhin 5b:20'],'records':ids('@context.ezra @context.ezra.p @context.meir_outcome_basis @context.yehuda_outcome_objection ezra_yehuda_evaluation @context.discouragement @context.replacement'),
 'issue':'The replacement explains the building exclusion as discouragement, but the earlier Ezra-based valuation objection remains represented as an unqualified asserted proof. The graph corrects Avimi’s stored-away answer and answers the verse question; it does not connect the replacement to the earlier use of that same verse as the valuation objection.',
 'source_assessment':'5b:17 asks how Yehuda handles the verse; 5b:20 replaces the storage answer with משום רפיון ידים. This qualifies the force of the earlier verse-based objection. It does not explicitly retract every one of Rava’s four evaluations, and no such wholesale retraction is requested.',
 'request':'Retain the original Ezra argument as an initial argument; add a supported qualification relation from the discouragement explanation to that argument and clarify the local status of the affected argument/position. Preserve Rava’s separate outcome/rationale evaluations and uncertainty about any broader retraction. Use immutable successors/dependency closure where existing records change; do not rewrite the initial interpretation out of the record.'}
]
for f in findings:f['evidence']=source_rows(f['refs'])
write('findings.json',findings)
notes={
'13a':'The capacity premise is retained in the quoted utterance and existing Yehuda capacity claims; no mandatory duplicate claim for a premise repeated inside an explicit question. P01 concerns the question formulation, not absence of the doctrine.',
'15a':'Initial verse argument present; P02 requires a bounded continuation qualification, not erasure.',
'16b':'Same verse argument reused across two evaluation roles; preserve occurrence evidence and P02 qualification.',
'18a':'The hypothetical consequence is represented by the question and its objection edge rather than a duplicate claim; P01 concerns its missing explicit case.',
'4a':'Explicit counterexample is represented as a question plus objection, rather than a separate assertoric claim.',
'5d':'Rav-reported unit is preserved. Exact concluding redactional voice remains uncertain; reader flags it, producer scopes it to the report. Do not turn this into proof of verbatim Rav speech.',
'8c':'Both readings restrict the gloss to surrounding material; removed inscription still requires storage. No permission to destroy the name.',
'12c':'Reader assigns Rava with uncertainty; producer uses Gemara conclusion after Rava. אלא has no new speaker formula and following תניא כוותיה דרבא supports association with Rava; preserve both scoped readings, not forced speaker replacement.',
'context15':'Producer separates Kahana/Zevid outer exchange from Nahman→Rabbah bar Avuh→Rav alternate chain. Reader composite reporting route is explicitly qualified; it must not be interpreted as evidence of direct teacher-to-student transmission between every adjacent name.'}
special_edges={'20qual':'Missing bounded qualification; A283-P02.','18proof':'Analogy versus support is an acceptable representation of cited no-meila precedent; question endpoint supplies hypothetical consequence, subject to P01.','1conflict':'Both represent explicit textual opposition; producer labels modeled edge editorial reconstruction and does not invent named dialogue.','3support':'Qualification versus support of stage distinction is a supported representation difference.','7infer':'Provisional inference remains in its own rejected/hypothetical claim, with beam case and correction. No mandatory duplicate edge inferred from reader choice.','10limit':'Initial self-only restriction and subsequent correction are retained. No forced duplicate qualification edge when claim and correction preserve the relationship.','12obj':'Producer expresses the combined reversal through one explicit question and supporting horns; no mandatory separate objection edge for each horn.','12obj2':'Same combined-question representation; both branches and provisional statuses retained.','12resolve':'Answer versus local_resolution relation preserves the same local resolution, not global adjudication.','context16qual':'Collector-stage limitation binds charity_use; final no-difference claim explicitly carries later collector limitation. No unrestricted permission inferred.','continuation1':'Producer uses one open-right charity unit with contextual evidence rather than reader’s subdivided structures. No mandatory continuation edge between nonexistent duplicate units.','continuation2':'Contextual Yannai exception retained under open charity discussion; context carries zero core credit.'}
rows=[]
for z in reader['records']:
    ident=z['id'];layer=z['layer'];suffix=ident.split('.',1)[1];refs_z=list(dict.fromkeys(e['segment_id'] for e in z['evidence']));note='Supported semantic representation; exact reader form need not be duplicated.';mapped=[];finding=[]
    if layer=='claims':
        key=suffix[2:];mapped=cm[key];note=notes.get(key,note)
    elif layer=='positions':
        key=suffix[2:];mapped=[v+'.p' for v in cm[key] if v+'.p' in active] or cm[key];note=notes.get(key,note)
    elif layer=='questions':mapped=qm[suffix[2:]]
    elif layer=='edges':mapped=em[suffix[2:]];note=special_edges.get(suffix[2:],note)
    elif layer=='structure':mapped=sm[suffix];note='Source-supported alternative unit granularity. Producer closes valuation through5b20, donations6a4, terumah6a9; charity stays open with necessary later qualifications. No additional core credit.'
    elif layer=='utterances':
        mapped=[a['id'] for a in active.values() if a['layer']=='utterances' and any(refs[e['segment_id']] in refs_z for e in a['evidence'])];note='Atomic reader phrase preserved within exact composite producer utterance; named/quoted voices checked separately, no mandatory utterance splitting.'
        if not mapped and all(x not in cores for x in refs_z):
            mapped=cm[suffix[2:]];note='Context-only utterance wording retained in exact claim evidence and contextual attributions; no new context eight-layer coverage or credit is required.'
    elif layer=='attributions':
        scope=z['content']['scope'];key=scope.removeprefix('blind273.c_');mapped=[v+'.p' for v in cm.get(key,[]) if v+'.p' in active]
        mapped += [a['id'] for a in active.values() if a['layer']=='attributions' and any(refs[e['segment_id']] in refs_z for e in a['evidence'])]
        note='Mapped positions plus scoped attribution records preserve authority, reporting role and occurrence. Multiple local candidate records listed as a comparison bundle, not as interchangeable speakers.'
        if key in notes:note+=' '+notes[key]
    for f in findings:
        if set(mapped)&set(f['records']):finding.append(f['id'])
    if ident=='blind273.e_20qual':finding=['A283-P02']
    assert mapped or finding,ident
    rows.append({'reader_record_id':ident,'layer':layer,'reader_original':z,'producer_record_ids':list(dict.fromkeys(mapped)),'producer_exact_records':[active[i] for i in dict.fromkeys(mapped)],'disposition':'bounded_rework' if finding else 'represented_or_supported_alternative','findings':finding,'assessment':note,'core_refs':[x for x in refs_z if x in cores],'context_refs':[x for x in refs_z if x not in cores]})
assert len(rows)==len(reader['records'])==300
write('all_reader_record_mappings.json',rows)
cells=[]
for ref in cores:
    sid=byref[ref]['id'];rr=[z for z in rows if ref in z['core_refs']];pc=[c for c in prop['coverage'] if c['segment_id']==sid];rc=[c for c in reader['coverage'] if c['segment_id']==ref]
    assert len(pc)==len(rc)==8
    for c in pc:
        original=next(x for x in rc if x['layer']==c['layer']);relevant=[z for z in rr if z['layer']==c['layer']]
        cells.append({'ref':ref,'layer':c['layer'],'producer_cell':c,'reader_cell':original,'reader_mapping_ids':[z['reader_record_id'] for z in relevant],'findings':sorted(set(f for z in relevant for f in z['findings'])),'zero_disposition':'No independent feature omitted on reread; no new interrogative required for answer/quotation/assertion alone.' if c['extraction_result']!='records_found' or original['extraction_result']!='records_found' else None,'assessment':'Reviewed against original segment and necessary continuation. Reconciliation layer includes source-specific constraints and all affected semantic layers; a zero in one representation does not force the other to zero.'})
assert len(cells)==160
write('per_ref_all8_comparison.json',cells)
qualifications={
'initials_preserved':['Source273 original freeze and technical278 PASS remain unchanged. Technical validity is not a semantic-gold verdict.','Producer v1 215 records retained; v2 adds the explicit5b19 question and objection without changing the215 records. No producer mutation by comparator.','Earlier240/258 findings and qualifications remain frozen. Their review of then-context records is not automatic approval of newly counted cores.'],
'supported_uncertainties':notes,
'reader_specific_assessment':['No new typed endpoint defect found in source273. Abaye→Shmuel is a citation/reporting route, not established direct transmission; producer safely represents quoted authority.','Reader’s Rava attribution for final אלא לא שנא is explicitly uncertain and supported by following תניא כוותיה דרבא; producer anonymous-conclusion wording is also supportable.','Context273 composite Kahana/Zevid route carries explicit non-direct-transmission qualification. Preserve it rather than treating the whole source reading as invalid.'],
'not_errors':['Composite utterances with separately scoped voices.','Nullable position question_id when answer edges supply relationships.','Support versus analogy, answer versus local_resolution, and finer versus coarser valid structures when semantic content remains.','Hypothetical or asserted-at-the-time claims with explicit rejected/provisional position status; no silent final adoption.','Earlier capacity doctrine reused for a repeated premise inside a question; exact occurrence retained in utterance and evidence.'],
'limits':['NONBLIND comparator; original source-only273 reader not contacted.','Producer and reader exposure histories are declarations, not telemetry.','20 targeted cores, all outside original probability plan per verified278; no context/boundary credit.','Candidate-only review; zero newly awarded source/comparison credit, eligibility, admission or certification.','Next6a13 onward is context only and not production-clearance.']}
write('preserved_interpretations_and_qualifications.json',qualifications)
base=read(pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin/snapshots/1fd0d7d38036030ce103435c6ee53d4affa583727e9e8018666d43cfb66a1881.json'))
br={z['id']:z for z in base['records']};cr={z['id']:z for z in candidate['records']};old='ar.e3.b008.non_jew_structure';new='ar.e3.b009.non_jew_closed'
changed=[k for k in br if br[k]!=cr.get(k)];assert changed==[old];before=dict(br[old]);after=dict(cr[old]);assert before.pop('release_state')=='valid' and after.pop('release_state')=='superseded' and before==after
repairs=[k for k in br if k.startswith('ar.e1.repair20261130.')];assert len(repairs)==15 and all(br[k]==cr[k] for k in repairs)
bc={(x['segment_id'],x['layer']):x for x in base['coverage']};cc={(x['segment_id'],x['layer']):x for x in candidate['coverage']};delta=[k for k in bc if bc[k]!=cc[k]];assert len(delta)==12
dep=[]
for k in delta:
    u,v=bc[k],cc[k];assert k[1] in ['structure','reconciliation'];assert [new if i==old else i for i in u['record_ids']]==v['record_ids'];assert u['extraction_result']==v['extraction_result'] and u['extraction_state']==v['extraction_state'];dep.append({'ref':refs[k[0]],'layer':k[1],'before':u,'after':v})
v1dir=P.parent/'cycle2_candidate_v1';v1=read(v1dir/'INITIAL_PROPOSAL.json');v1r={z['id']:z for z in v1['records']};v2r={z['id']:z for z in prop['records']};assert all(v2r[k]==v for k,v in v1r.items());assert len(set(v2r)-set(v1r))==2
write('dependency_and_history_validation.json',{'base_record_count':len(br),'new_records':len(set(cr)-set(br)),'only_changed_prior_record':old,'change':'release_state only; old evidence/content retained','prior_repair_ids_unchanged':repairs,'inherited_cell_updates':dep,'old_structure_explicit_record_dependents':[z['id'] for z in base['records'] if old in json.dumps({'content':z['content'],'links':z['links']})],'implicit_dependencies_assessed':'Six prior structure and six reconciliation cells remap to closed successor spanning5b7–20. All prior claims, positions, questions, edges unchanged. Source continuation closes this discourse; closed does not adjudicate every earlier view. P01/P02 qualify newly core semantic records rather than treating old-context review as full admission.','v1_files':{str(f):hashfile(f) for f in sorted(v1dir.iterdir()) if f.is_file()},'v1_record_count':len(v1r),'v2_additions':sorted(set(v2r)-set(v1r)),'v1_records_unchanged':True,'new_cores':20,'new_cells':160,'boundary_credit':0})
contracts=read(P/'PINS.json')['active_run'];work=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study')
checks={}
for rel,expected in [(contracts['contract_path'],contracts['contract_sha256'])]+[(contracts[k]['path'],contracts[k]['sha256']) for k in ['prospective_engineering_supplement','admission_gate_disposition']]:
    assert hashfile(work/rel)==expected;checks[rel]=expected
intake=R/'delegated278_intake';assert hashfile(intake/'MANIFEST.json')=='71158811c24cd99738b72ed7567a6802d1b8c9b9809cd501dd8fc3e7b00abfa4'
assert all(hashfile(intake/z['path'])==z['sha256'] for z in read(intake/'MANIFEST.json')['files'])
for name in ['OBSERVATIONS.json','INHERITED_OBSERVATIONS.json']:
    obs=read(P/name)
    for cell in obs['cells']:
        pin=cell['source_pass_evidence'];assert hashfile(P/pin['path'])==pin['sha256']
write('final_validation.json',{'contracts_rehashed':checks,'technical278_manifest_sha256':hashfile(intake/'MANIFEST.json'),'source_reader_records_mapped':len(rows),'reader_layers':dict(collections.Counter(z['layer'] for z in reader['records'])),'reader_exact_quotes':sum(len(z['evidence']) for z in reader['records']),'all8_core_cells':len(cells),'reader_zero_cells':sum(c['extraction_result']!='records_found' for c in reader['coverage']),'producer_zero_core_cells':sum(c['producer_cell']['extraction_result']!='records_found' for c in cells),'all_producer_observation_sidecar_hashes_checked':True,'mechanical_result':'PASS','semantic_result':'TARGETED_REWORK_TWO_GROUPS','no_mutation':True})
producer_only={'kind':'bounded_source_based_repair_requests_no_reader_disclosure','proposal_sha256':hashfile(P/'INITIAL_PROPOSAL.json'),'candidate_sha256':hashfile(P/'CANDIDATE.json'),'requests':findings,'constraints':['Preserve all original versions and prior15repairs.','Immutable successor/dependency closure; no unauthorized new cores.','Preserve Rava outcome/rationale distinctions and uncertainty; do not force wholesale retraction.','Return exact frozen candidate for independent recheck; this is not promotion authorization.']}
write('producer_only_targeted_requests.json',producer_only)
write('verdict.json',{'verdict':'REWORK_TARGETED_TWO_GROUPS','scope':'Arakhin5b13–6a12 exact20cores/160cells plus12inherited structure/reconciliation updates','proposal_sha256':hashfile(P/'INITIAL_PROPOSAL.json'),'candidate_sha256':hashfile(P/'CANDIDATE.json'),'source_freeze_sha256':hashfile(R/'delegated273_source/FREEZE_MANIFEST.json'),'technical_replay':'PASS_FULL11_BASE_PLUS_CANDIDATE','findings':[f['id'] for f in findings],'all_independent_reader_records_dispositioned':300,'prior15repairs_preserved':True,'boundary_closure':'supported, no additional core credit','originals_and_uncertainties_preserved':True,'new_credit':0,'promotion_authorization':False,'admission':False,'ml_eligibility':False,'human_certification':False,'next_scope_authorized':False})
write('hash_manifest.json',{'artifacts':{p.name:hashfile(p) for p in sorted(O.iterdir()) if p.is_file()},'freeze':'additive immutable comparison283; originals untouched','new_credit':0})
print('MANIFEST',hashfile(O/'hash_manifest.json'));print('VERDICT',hashfile(O/'verdict.json'));print('PRODUCER_REQUESTS',hashfile(O/'producer_only_targeted_requests.json'))
