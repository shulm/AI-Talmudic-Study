import json,pathlib,hashlib,datetime
O=pathlib.Path(__file__).parent;R=O.parent;P=pathlib.Path('F:/Sefaria_QA/sanhedrin_20261130_20')
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(name,data):(O/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
reader=read(R/'delegated167/reading.json');producer=read(P/'frozen/proposal.json');job=read(R/'jobs/bavli_sanhedrin_targeted167.json');inv=read(P/'full_chain_packet/source_inventory.json')
refs=job['core_refs'];byref={x['ref']:x for x in inv};byid={x['id']:x for x in inv};layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
def ev(ref,quote=None):
 t=byref[ref]['text'];a=t.index(quote) if quote else 0;b=a+len(quote) if quote else len(t)
 return dict(ref=ref,segment_id=byref[ref]['id'],start_char=a,end_char=b,quote=t[a:b])
F=[]
def finding(id,side,kind,refs_,recordids,detail,repair,spans,severity='material'):
 F.append(dict(id=id,side=side,kind=kind,severity=severity,refs=refs_,record_ids=recordids,assessment=detail,proposed_resolution=repair,source_evidence=[ev(*x) for x in spans],status='open_no_mutation'))
finding('P1','producer','textual_voice_holder_conflation',['Sanhedrin 3a:7'],['sanh.nov30.c30u','sanh.nov30.c31u'],
 'The utterance textual_voice fields name Rava and Rav Aha, although the text anonymously allocates acceptance of Shmuel. The same records correctly call this an anonymous comparison in discourse_role; comparison_voice and position_holder records also preserve the distinction. This is an internal field inconsistency, not evidence that the whole packet treats the allocations as direct quotations.',
 'Use anonymous textual voice for the allocating utterances and retain Rava/Rav Aha solely as holders of the allocated positions; preserve existing mitigating attribution.',
 [('Sanhedrin 3a:7','לרבא לית ליה דשמואל לרב אחא בריה דרב איקא אית ליה דשמואל')])
finding('P2','producer','narrator_assessment_assigned_to_doctrinal_holder',['Sanhedrin 3a:10'],['sanh.nov30.c34','sanh.nov30.c34u','sanh.nov30.c34a','sanh.nov30.c34p'],
 'c34 states the narrator assessment that the enumeration explanation works for the penalty view, but c34p assigns that assessment to the unnamed penalty-view holder and c34u gives that holder as textual voice. The source only supplies that holder for the underlying half-damage doctrine. The packet correctly refrains from naming the authority and preserves the money alternative; those safeguards do not resolve this scope mismatch.',
 'Separate the anonymous conditional assessment from the reported proposition that half damage is a fine; bind each holder to its own doctrinal proposition. Keep the underlying doctrine unresolved.',
 [('Sanhedrin 3a:10','הניחא למאן דאמר פלגא ניזקא קנסא')])
finding('P3','producer','incomplete_answer_graph',['Sanhedrin 3b:2'],['sanh.nov30.e29','sanh.nov30.c39','sanh.nov30.c40','sanh.nov30.c41','sanh.nov30.q14'],
 'The only answer edge to the source-of-three question is from c39, whose proposition counts the first occurrence as one. The second and third cumulative counts exist but have no support/answer links connecting them to the answer. The full evidence span on e29 preserves the text but does not change its one-count source endpoint. This is graph incompleteness, not missing source text or a false total.',
 'Connect the complete cumulative three-count derivation to q14, using c41 with its supporting counts or an explicit composite answer. Preserve the open continuation.',
 [('Sanhedrin 3b:2',None)])
finding('R1','reader','explicit_question_omitted',['Sanhedrin 3a:1'],['s167.utterances.067','s167.claims.068','s167.edges.071'],
 'Reader question coverage says none_found_after_pass, but the cited teaching explicitly asks why monetary procedure was relaxed. The rationale is preserved in a composite claim and utterance, so the loss is question/answer representation rather than loss of the teaching. Producer q04 and e11 correctly recover it.',
 'Add the explicit reason question and answer relation, keeping Rabbi Hanina as the quoted teaching source.',
 [('Sanhedrin 3a:1','ומה טעם אמרו דיני ממונות לא בעינן דרישה וחקירה כדי שלא תנעול דלת בפני לווין')])
finding('R2','reader','question_comparability_mismatch',['Sanhedrin 3a:10'],['s167.questions.121','s167.positions.125','s167.positions.128'],
 'The two doctrinal positions (half damage is fine/money) point to q121, which asks how the Mishnah enumeration works under the money view. They are premises conditioning that question, not alternative answers to it. The reader retains both propositions but uses the same generic Unnamed view candidate label; local_status keeps anonymity but cannot establish comparability.',
 'Keep the doctrinal alternatives distinct and unassigned by name; use a separate reconstructed doctrinal question or null question links, and encode their conditioning role for the enumeration challenge.',
 [('Sanhedrin 3a:10',None)])
finding('R3','reader','local_status_underspecified',['Sanhedrin 2b:3'],['s167.positions.042'],
 'The initial Abbahu interpretation is labeled only Locally asserted. The later Rava replacement is present elsewhere, so this is a local-status/graph limitation rather than a claim that the reader omitted Rava. Producer c01p explicitly preserves the initial stage and later reformulation.',
 'State the provisional interpretation and its later reformulation in local_status or a source-grounded revision relation.',
 [('Sanhedrin 2b:3','אמר רבי אבהו מה הן קתני'),('Sanhedrin 3a:5','אלא אמר רבא תרתי קתני משום דרבי חנינא')],severity='limited')
U=[dict(id='U1',refs=['Sanhedrin 2b:5'],issue='Both readings retain the body/property analogy but do not create a question record for מה לי ... מה לי. Whether this rhetorical equivalence requires a separate question depends on granularity policy; do not automatically certify zero-question coverage as exhaustive.',evidence=[ev('Sanhedrin 2b:5','מה לי חבל בגופו מה לי חבל בממונו')],verdict='unresolved_representation_choice'),
 dict(id='U2',refs=['Sanhedrin 3b:2'],issue='Producer baraita_report calls דתנו רבנן a teaching collective and explicitly denies rival-holder status, but transmission_chain lists the baraita frame followed by Rabbi Yoshiyah. This may represent provenance containment rather than a literal oral transmission chain. The convention must be explicit; no historical transmitter chain is established by these words.',evidence=[ev('Sanhedrin 3b:2','דתנו רבנן'),ev('Sanhedrin 3b:2','דברי רבי יאשיה')],verdict='unresolved_chain_semantics'),
 dict(id='U3',refs=['Sanhedrin 3b:1'],issue='Producer paraphrase שאינו בקרן should be read as differing from exact principal payment, not as denying that half damage compensates part of a loss. Reader wording differing from principal is clearer. Neither text settles fine versus compensation here.',evidence=[ev('Sanhedrin 3b:1','שאינו משתלם בראש הוא תנא נמי חצי נזק דממון שאינו משתלם בראש הוא')],verdict='clarification_recommended_not_definite_false_ruling')]
notes=[
 'Opening objection and Abbahu exclusion agree; producer atomizes voices and marks initial stage; reader local status needs R3. No final exemption from three inferred.',
 'Both counterfactual clauses retained. Producer separates the embedded reason and stores antecedents; reader stores antecedents in proposition prose. No final inclusion inferred.',
 'Verse support, body/property analogy and repeated exclusion agree. Rhetorical-question granularity U1 remains open; producer analogy/support graph is more explicit.',
 'Scope question and Abbahu quoted invalidity rule agree. Producer records rejected candidate separately; reader keeps it in question. לדברי הכל remains inside Abbahu statement, not narrator rejection of Shmuel.',
 'Expertise exemption replaces the rejected number interpretation; answer linkage is present in both. Single short clause legitimately yields no new question.',
 'Two horns of the conditional dilemma agree. Reader question contains both; producer also exposes conditional/queried claims. This granularity difference is not automatically an omission.',
 'Torah baseline, relaxation, and Hanina authority agree. Producer separates the anonymous application from the quoted teaching; reader composite voice and named holder remain distinguishable.',
 'Both preserve verse equality and borrower rationale with Hanina as cited source. Reader explicit-question omission R1; producer correctly separates reason question and answer.',
 'Rejected immunity implication and borrower-policy response retained. Producer hypothetical claim and reader question are different encodings of the same provisional inference; not a final exemption.',
 'Two-clause implication is a challenge here and accepted by Rava later. Reader question versus producer challenged claim/question preserve the sequence.',
 'Repeated-three objection retained without inventing a new legal holding. Reader links Rava answer to this question; producer has objection edge but only links Rava to q06. This is a limited relation omission at the shared answer, not a changed legal view.',
 'Rava and Rav Aha son of Rav Ika are distinct. One-judge Torah baseline, verse proof and rabbinic safeguard retained; patronymic is not Rav and not a transmission chain. Reader links answer to both textual objections; producer q06 answer link only.',
 'Both objections and replies retained. Liability question is a separate occurrence from 3a:2 with a different rationale. Producer hypothetical immunity claims and reader question encoding are both intelligible.',
 'Shmuel validity plus insolent-court qualification and anonymous allocations agree; no invented Rav-Shmuel dispute. Producer textual_voice fields conflict with its own anonymous reporting fields (P1).',
 'Full-damage redundancy and answer are literary explanation; final continuation retains the link. Mishnah lemma is context, not a new practical holding.',
 'Initial money/fine distinction retained and limited by next segment. Reader uses challenged assertion mode; producer describes provisional limitation in local_status. Do not treat producer asserted flag alone as final adjudication.',
 'Both unnamed half-damage alternatives retained without name-order inference. Producer narrator/holder scope error P2; reader question-comparability error R2. Neither annotation settles doctrine.',
 'Replacement answer starts here and continues physically at 3b:1. Both preserve enumeration rationale without truncating the sentence into final doctrine.',
 'Completion groups non-exact-principal payments and repeats full/half literary linkage. No decision on penalty versus money inferred. U3 concerns clarity of producer paraphrase only.',
 'All three cumulative counts and Yoshiyah attribution retained; producer separates counts but answer graph is incomplete P3. Open-right continuation correctly preserves Yonatan and rejected hermeneutic reconstruction; U2 is unresolved provenance-chain convention.'
]
cells=[];perref=[]
for ref,note in zip(refs,notes):
 sid=byref[ref]['id'];pr=[r for r in producer['records'] if any(e['segment_id']==sid for e in r['evidence'])];rr=[r for r in reader['records'] if any(e['segment_id']==ref for e in r['evidence'])]
 for layer in layers:
  pc=next(c for c in producer['coverage'] if c['segment_id']==sid and c['layer']==layer);rc=next(c for c in reader['coverage'] if c['segment_id']==ref and c['layer']==layer)
  cells.append(dict(ref=ref,layer=layer,comparison_performed=True,producer_result=pc['extraction_result'],reader_result=rc['extraction_result'],producer_record_ids=pc['record_ids'],reader_record_ids=rc['record_ids'],finding_ids=[f['id'] for f in F if ref in f['refs']],assessment_note_ref=ref))
 perref.append(dict(ref=ref,source_evidence=ev(ref),source_based_comparison=note,all_eight_layers_inspected=True,producer_record_ids=[r['id'] for r in pr],reader_record_ids=[r['id'] for r in rr],source_omission_assessment='Source reread independently for bounded comparison; see specific findings and unresolved alternatives, not producer self-attestation.'))
context=[]
for n in range(3,14):context.append(ev(f'Sanhedrin 3b:{n}'))
evidence=dict(artifact_kind='bounded_source_evidence_and_semantic_findings',source_sha256=job['source']['sha256'],offset_convention='Python Unicode code points; half-open; original markup retained',core_evidence=perref,findings=F,unresolved_alternatives=U,context_only=dict(refs=[x['ref'] for x in context],source_evidence=context,assessment='Yonatan excludes initial mention and adds odd-number rule. 3b:4 rejects a general דורשין תחילות dispute; Yoshiyah uses distinctive אלהים wording. 3b:6–11 challenge broad alignment with Judah and distinguish the scope of odd-court requirements. 3b:12–13 preserve majority judgment in monetary cases by a fortiori reasoning. These continuations constrain 3b:2, without new core or full-context coverage credit.',incidental_exposure=['Sanhedrin 2b:1','Sanhedrin 2b:2','Sanhedrin 3b:14','Sanhedrin 3b:15','Sanhedrin 3b:16','Sanhedrin 3b:17'],coverage_credit=0))
write('evidence.json',evidence)
comparison=dict(artifact_kind='exact_version_nonblind_comparison',comparator='/root/compare_sanhedrin172',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='COMPARISON_COMPLETE_WITH_OPEN_FINDINGS',reader_sha256=sha(R/'delegated167/reading.json'),producer_snapshot_sha256='a36e77f13437f5c466f508bf0c46bcbfff36ad06345d94a2c1e90c493e6f97a8',proposal_sha256=sha(P/'frozen/proposal.json'),authorization_sha256=sha(P/'frozen/authorization.json'),coordinator_commit_reported='dda6431',coordinator_commit_independently_fetched=False,compatibility_sha256=sha(P/'frozen/compatibility_receipt.json'),base_snapshot_sha256='b4575728a42e6d57296e8b079cdd84fea74831dfacbaa9d7f15aff767daf79c7',owner='/root/sanhedrin',epoch=2,cohort='risk_targeted_expansion_not_probability_sample',core_refs=refs,core_count=20,layer_cells=cells,validation_sha256=sha(O/'validation.json'),evidence_sha256=sha(O/'evidence.json'),scope_limitations=['NONBLIND comparison against completed source-only reading; neither annotation is treated as gold.','All eight layers of exactly20 cores compared; no extrapolation to full tractate or source census.','Producer snapshot remains unreviewed/ineligible in canonical state; this receipt does not mutate it.','Original-plan completion credit0; context coverage credit0; comparison accounting is subject to root intake.'],comparison_performed_core_count=20,original_plan_credit=0,new_source_reading_credit=0,full_admission=False,eligibility_change=False,human_certification=False)
write('comparison.json',comparison)
write('verdict.json',dict(status='BOUNDED_COMPARISON_COMPLETE_CHANGES_NEEDED',technical_integrity='PASS',semantic_clean_pass=False,producer_material_findings=['P1','P2','P3'],reader_findings=['R1','R2','R3'],unresolved_alternatives=['U1','U2','U3'],additional_limited_relation_omission='Rava answer to repeated-three objection is explicit in reader but absent from producer answer edges (3a:4–5); see per-ref notes.',comparison_sha256=sha(O/'comparison.json'),meaning='Comparison completed on exact supplied version, with preserved producer and reader defects. No full admission, certification, repair, or promotion is implied.',required_next_step='Any remediation must be separately authorized, frozen as a successor, and rechecked; do not alter either reviewed artifact.',original_plan_credit=0,full_admission=False,eligibility_change=False,human_certification=False))
# Verify evidence spans, every core/layer cell, retained packet hashes, and immutable readiness.
for item in perref+[{'source_evidence':x} for x in context]:
 e=item['source_evidence'];assert byref[e['ref']]['text'][e['start_char']:e['end_char']]==e['quote']
for f in F:
 for e in f['source_evidence']:assert byref[e['ref']]['text'][e['start_char']:e['end_char']]==e['quote']
assert len(cells)==160 and len({(x['ref'],x['layer']) for x in cells})==160
assert sha(O/'readiness.json')=='47cccc8d875be36868ec37239f99aa31120cdbff82f86c1bb2a6d9519c5f182c'
for rel,h in read(P/'packet_manifest.json').items():assert sha(P/'full_chain_packet'/rel)==h
write('hashes.json',dict(artifact_kind='comparison_delivery_hashes',files={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='hashes.json'},packet_manifest_sha256=sha(P/'packet_manifest.json'),readiness_unchanged=True,packet_hashes_unchanged=True,core_layer_cells_verified=160,source_evidence_verified=True))
print(json.dumps({'comparison_sha256':sha(O/'comparison.json'),'verdict_sha256':sha(O/'verdict.json'),'hashes_sha256':sha(O/'hashes.json'),'status':'BOUNDED_COMPARISON_COMPLETE_CHANGES_NEEDED'}))
