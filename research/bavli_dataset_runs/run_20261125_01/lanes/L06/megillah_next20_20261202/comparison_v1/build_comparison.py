import json, pathlib, hashlib, datetime, collections
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
OUT=B/'compare_megillah_next20_20261202'
PD=B/'megillah_next20_detached_20261202'
RD=B/'review_megillah_next20_20261202'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json')
raw=read(source)
texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':v for i,pg in enumerate(raw['text']) for j,v in enumerate(pg)}
P=read(PD/'proposal.json'); D=read(PD/'dependencies.json'); O=read(PD/'production_observations.json'); S=read(PD/'candidate_snapshot.json')
R=read(RD/'SOURCE_ONLY_INVENTORY_CORRECTED.json'); R0=read(RD/'SOURCE_ONLY_INVENTORY.json')
expected={'proposal.json':'37bcb8340625c6f39a070b4e482b81ba5e336c793f1f7c21f23670ac8306510a','production_observations.json':'9e7990da82db8e39b95ca129354d91ae678e479d1fa2de471d8b5be478ad4659','dependencies.json':'4d443ca09dc07695e3f9c2a0ca457e880f0cba00af6eb68d0acb80b7020dd10e','candidate_snapshot.json':'83f962c993c24bf35d857eb52b9dc7947d63eb0f24ea9086611e912524d70836'}
for f,h in expected.items(): assert sha(PD/f)==h
assert sha(RD/'SOURCE_ONLY_INVENTORY_CORRECTED.json')=='eba432e9acfe7c76c31cc7a078936c16e2c42d9d49f65413b79a506d34d06b78'
assert sha(RD/'SOURCE_ONLY_FREEZE_MANIFEST_CORRECTED.json')=='34173a4b763f916c29f74c8e0e44048ee47df1bf62301e97502785280335bbd8'
assert sha(source)=='1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87'
refs=D['core_refs']; idrefs=dict(zip(D['core_ids'],refs)); idrefs.update({v['segment_id']:v['ref'] for v in D['context_only_source_spans']}); refids={v:k for k,v in idrefs.items()}
rec={x['id']:x for x in P['records']}; snap={x['id']:x for x in S['records']}; cov={(x['segment_id'],x['layer']):x for x in P['coverage']}
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
assert len(refs)==20 and len(cov)==160 and len(P['coverage'])==160
assert set(x['ref'] for x in R['records'])==set(refs) and R['records']==R0['records']
for ref in refs:
 sid=refids[ref]
 assert all((sid,l) in cov for l in layers)
 spans=sorted((e['start_char'],e['end_char']) for r in rec.values() if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid)
 assert spans[0][0]==0 and spans[-1][1]==len(texts[ref]) and all(a[1]==b[0] for a,b in zip(spans,spans[1:]))
for x in rec.values():
 assert {k:v for k,v in snap[x['id']].items() if k not in ['ml_eligible','release_state','review_state']}==x
 for e in x['evidence']: assert texts[idrefs[e['segment_id']]][e['start_char']:e['end_char']]==e['quote']
 for k in x['links']: assert k in rec
 if x['layer']=='edges': assert x['content']['source_id'] in rec and x['content']['target_id'] in rec
 if x['layer']=='positions': assert x['content']['claim_id'] in rec
for row in R['records']:
 for e in [row['core_evidence']]+row['context_evidence']:
  assert texts[e['ref']][e['start']:e['end']]==e['quote']
  assert hashlib.sha256(texts[e['ref']].encode()).hexdigest()==e['text_sha256']
for x in D['new_records']:
 assert digest(snap[x['record_id']])==x['record_sha256']
 rr=rec[x['record_id']]; deps=set(rr['links'])
 if rr['layer']=='positions':deps.add(rr['content']['claim_id'])
 if rr['layer']=='edges':deps.update([rr['content']['source_id'],rr['content']['target_id']])
 assert sorted(deps)==x['dependencies'] and x['uncertainty']==rr['uncertainty']
observations={}; observation_inventory=[]
for cell in O['cells']:
 f=PD/cell['source_pass_evidence']['path']; ob=read(f); key=(cell['segment_id'],cell['layer']); c=cov[key]
 assert sha(f)==cell['source_pass_evidence']['sha256']
 assert digest(dict(c,proposal_execution=P['execution']))==ob['coverage_cell_sha256']
 for oo in ob['observations']:
  for k,v in oo['record_hashes'].items():assert digest(snap[k])==v
  for e in oo['source_spans']:assert texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote']
 observations[key]=ob
 observation_inventory.append(dict(path=str(f),sha256=sha(f),ref=idrefs[key[0]],layer=key[1],assessments=[x['assessment'] for x in ob['observations']],record_hashes_verified=True,source_spans_verified=True))
assert set(observations)=={k for k,c in cov.items() if c['layer']=='reconciliation' or not c['record_ids']}
def ev(ref,quote):
 t=texts[ref]; start=t.index(quote);return dict(ref=ref,segment_id=refids[ref],start_char=start,end_char=start+len(quote),quote=quote)
findings=[
 dict(id='P1',status='required_revision',kind='omitted_argument_relation',refs=['Megillah 10a:6'],layers=['edges','reconciliation'],producer_ids=['mg29d_c_tannaiticproposal','mg29d_c_mari','mg29d_c_othermishnah'],source_evidence=[ev('Megillah 10a:6','תנאי היא')],reader_pointer='/records/10',explanation='The zero edge cell says no further explicit argumentative link, but תנאי היא is a proposed tannaitic response to the preceding objection, not a detached declaration. The claim preserves the proposal; the response relation is absent.',required_change='Add a source-grounded provisional answer/resolution relation to the preceding objection or reconstructed underlying question. Keep subsequent Ravina challenge and replacement tannaitic evidence; do not mark this as final success. Regenerate edge coverage and observation.'),
 dict(id='P2',status='required_revision',kind='non_atomic_claim_with_distinct_conditions',refs=['Megillah 10a:7'],layers=['claims','positions','edges','reconciliation'],producer_ids=['mg29d_c_yehoshuafood','mg29d_p_yehoshuafood','mg29d_e_foodreason'],source_evidence=[ev('Megillah 10a:7','אוכלין קדשי קדשים אע"פ שאין קלעים'),ev('Megillah 10a:7','קדשים קלים ומעשר שני אע"פ שאין חומה')],reader_pointer='/records/11',explanation='One claim and one position bundle two eating permissions with distinct object classes and absent-boundary conditions. The text is paraphrased faithfully, but separate atomic claim/condition extraction is not achieved.',required_change='Split most-sacred offerings despite absent curtains from lesser-sacred offerings/second tithe despite absent wall. Preserve Rabbi Yehoshua attribution, explicit conditions and enduring-sanctity support for both. Retain original record through explicit supersession; update dependencies and reconciliation.'),
 dict(id='P3',status='required_revision',kind='omitted_repeated_objection_occurrence',refs=['Megillah 10a:10'],layers=['edges','reconciliation'],producer_ids=['mg29d_e_secondwording','mg29d_c_secondwording','mg29d_c_firstcities','mg29d_e_sameauthority'],source_evidence=[ev('Megillah 10a:10','ורמינהו'),ev('Megillah 10b:2',"קשיא דר' ישמעאל אדר' ישמעאל")],reader_pointer='/records/14',explanation='The initial ורמינהו introduces the contrasting report as an objection. The only edge grounded at 10a:10 is the reply to why cities were enumerated; mg29d_e_sameauthority records only the later 10b:2 contradiction. The earlier explicit objection occurrence is absent as an argument relation.',required_change='Represent the 10a:10 introductory objection with its exact occurrence, linked to the first report and the contrasting report completed/corrected through 10b:2. Keep the later 10b:2 occurrence separate. Do not present the provisional וקידשום wording itself as the contrary doctrine.')
]
notes=[
 'Mishnah comparison and conditional voluntary-offering rule preserved; small/private altar scope explicitly qualified in native uncertainty. Later correction is not lost.',
 'Explicit only-Pesach challenge, answer and correction preserved. No named speaker invented.',
 'Authorship question, anonymous identification, Rabbi Shimon report and fixed/unfixed communal obligations represented.',
 'Shiloh visibility versus Jerusalem wall boundaries preserved for lesser-sacred offerings and second tithe.',
 'Most-sacred rule preserved; unfinished Shiloh clause joins 10a:1 via two evidence spans without merging source segments.',
 'Completes Shiloh permission and Jerusalem prohibition. Later repeated citation remains a different occurrence.',
 'Initial heard Honio teaching plus two narrator premises retained. Native uncertainty and retraction edge prevent treatment as final practical ruling.',
 'Rest/Shiloh and inheritance/Jerusalem identification and analogy preserved; inference belongs to subsequently challenged permission.',
 'Unspecified questioners, Yitzhak denial and Rava oath/direct-learning report preserved. Retraction interpretation supported by next segment.',
 'Retraction question, Rav Mari objection and additional Mishnah objection represented separately. No identification as Rav.',
 'Eliezer curtains report and temporary tannaitic proposal represented, but response edge missing: P1. Zero questions acceptable.',
 'Yehoshua sacrifice, eating permissions and enduring-sanctity reason retained; Eliezer inference qualified as hypothetical. Eating claim requires split: P2.',
 'Ravina addresses Rav Ashi; possible common enduring-sanctity view, separate curtain question and privacy answer preserved. Correction edge concerns inference, not proof of historical agreement.',
 'Replacement evidence, first Yishmael report, enumeration question and nonenduring-sanctity inference preserved.',
 'Two internal rhetorical questions and first sanctified wording retained; initial narrator objection occurrence missing as edge: P3.',
 'Single-word questioning echo retained as explicit question, not new affirmative claim or held position; zero claim/position cells justified.',
 'Question continued across page; bracketed [הא] retained; sanctified corrected to enumerated, without erasing earlier first report.',
 'Joshua-era-wall ancestral tradition condition, unexpanded these-commandments scope, enduring-sanctity rationale and later contradiction represented.',
 'Two anonymous alternatives retained without choosing: divergent transmitters or reassignment to Elazar bar Yosei. Former-wall proof supports latter. Eliezer not conflated.',
 'Opening broad maxim and Levi/Yonatan alternative preserved; Great Assembly separate source. Native uncertainty, open-right structure and external continuation dependency retain Rav Ashi qualification.'
]
fieldmap={'structure':['structure'],'utterances':['structure','attribution_and_transmission','first_reading'],'claims':['claim_and_conditions','first_reading','continuation_correction_or_qualification'],'attributions':['attribution_and_transmission'],'questions':['structure','claim_and_conditions','first_reading'],'positions':['claim_and_conditions','attribution_and_transmission','continuation_correction_or_qualification'],'edges':['supported_relations','continuation_correction_or_qualification'],'reconciliation':['omission_guard','first_reading','continuation_correction_or_qualification']}
cells=[]
for index,ref in enumerate(refs):
 sid=refids[ref];ri=next(i for i,x in enumerate(R['records']) if x['ref']==ref)
 for layer in layers:
  c=cov[(sid,layer)]; ids=c['record_ids']; assert all(k in rec for k in ids)
  if layer!='reconciliation':assert all(rec[k]['layer']==layer for k in ids)
  fs=[x['id'] for x in findings if ref in x['refs'] and layer in x['layers']]
  zero_reason=None
  if not ids:
   if layer=='questions':zero_reason='No explicit interrogative/challenge in this segment; declarative content read independently. Questions elsewhere not imported.'
   elif ref=='Megillah 10a:11':zero_reason='קידשום is a questioning echo, not a new asserted or authority-held proposition; question and later correction represented separately.'
   elif ref=='Megillah 10a:6':zero_reason='Disagree with zero: תנאי היא is a provisional response; P1.'
   else:zero_reason='No additional local argumentative edge required. Comparison/continuation remains in structure/claims; later incoming corrections do not require fabricated local moves.'
  cells.append(dict(ref=ref,segment_id=sid,layer=layer,producer_record_ids=ids,producer_extraction_result=c['extraction_result'],reader_record_pointer=f'/records/{ri}',reader_field_pointers=[f'/records/{ri}/{f}' for f in fieldmap[layer]],source_evidence=[dict(ref=ref,segment_id=sid,start_char=0,end_char=len(texts[ref]),quote=texts[ref])],comparison_status='revision_required' if fs else 'supported_at_bounded_comparison',findings=fs,zero_record_verdict=zero_reason,comparator_source_assessment=notes[index],observation_file=next((x['path'] for x in observation_inventory if x['ref']==ref and x['layer']==layer),None)))
record_mappings=[]
for x in rec.values():
 rr=sorted(set(idrefs[e['segment_id']] for e in x['evidence']))
 record_mappings.append(dict(producer_record_id=x['id'],layer=x['layer'],candidate_record_sha256=digest(snap[x['id']]),reader_record_pointers=[f'/records/{i}' for i,row in enumerate(R['records']) if row['ref'] in rr],exact_evidence=[dict(e,ref=idrefs[e['segment_id']]) for e in x['evidence']],native_uncertainty=x['uncertainty'],dependencies=next(a['dependencies'] for a in D['new_records'] if a['record_id']==x['id']),findings=[f['id'] for f in findings if x['id'] in f['producer_ids']]))
exposure=dict(role='independent_comparator_not_producer',prior_context_overlap_refs=refs[:16],prior_context_overlap_count=16,previously_unread_core_refs=refs[16:],fresh_source_only_review_credit=0,explanation='All comparison follows frozen output exchange; four previously unread core segments do not turn this label-exposed comparison into a fresh source-only reading. Global review lead deduplicates all credit.',current_source_read_refs=['Megillah 9b:14']+refs+[f'Megillah 10b:{i}' for i in range(5,14)],producer_label_access='authorized after both freezes',reader_access='both preserved original and corrected versions inspected',canonical_writes=0)
reader_review=dict(original_inventory_sha256=sha(RD/'SOURCE_ONLY_INVENTORY.json'),original_manifest_sha256=sha(RD/'SOURCE_ONLY_FREEZE_MANIFEST.json'),corrected_inventory_sha256=sha(RD/'SOURCE_ONLY_INVENTORY_CORRECTED.json'),corrected_manifest_sha256=sha(RD/'SOURCE_ONLY_FREEZE_MANIFEST_CORRECTED.json'),source_records_identical=True,changed_top_level_keys=[k for k in sorted(set(R)|set(R0)) if R.get(k)!=R0.get(k)],core_source_reading_errors_found=[],limitations=['Eight descriptive global pass headings do not constitute the schema eight-layer 160-cell matrix: utterances are folded into prose and conditions receive a separate heading. This comparator supplies its own explicit 160-cell mapping, not retroactive reader pass certification.','Reader context list has 100 total read references including 20 core; context-only count is 80, not 100.','Reader context-only Rav/Shmuel remarks beyond 10b:13 are outside comparator scope and were not independently reviewed here.','Freshness is reader self-report plus coordinator dispatch evidence; this comparator does not independently certify fork parameters.'],original_files_modified=False,producer_errors_not_imputed_to_reader=True)
checks=dict(frozen_input_hashes_match=True,source_sha256=sha(source),core_count=20,core_codepoint_count=sum(len(texts[r]) for r in refs),core_coverage_cells=160,proposal_records=176,producer_layer_counts=dict(collections.Counter(x['layer'] for x in rec.values())),zero_record_cells=18,zero_cells_accepted=17,zero_cells_revision_required=1,observation_files=38,observation_file_hashes_match=True,observation_source_spans_match=True,observation_coverage_and_record_hashes_match=True,dependency_hashes_and_links_match=True,structure_exact_partition=True,source_evidence_slices_match=True,reader_evidence_slices_match=True,reader_original_corrected_records_identical=True,nonempty_cells_revision_required=sum(bool(x['findings']) and bool(x['producer_record_ids']) for x in cells),native_uncertainties_preserved=sum(bool(x['uncertainty']) for x in rec.values()),canonical_changes=0,comparison_check_correction='Initial local checker used proposal-only record hashes and bare coverage hashes; corrected to candidate snapshot records and coverage with proposal_execution. This was comparator-checker format error, not producer hash failure; original inputs unchanged.')
save('EXACT_MAPPINGS.json',dict(exposure=exposure,cell_mappings=cells,record_mappings=record_mappings,observation_inventory=observation_inventory,reader_review=reader_review))
save('VERDICT.json',dict(status='REVISIONS_REQUIRED_DETACHED_ONLY',scope='Exact20 and all8 schema passes; bounded comparator findings, not full-tractate certification',findings=findings,checks=checks,reader_review=reader_review,exposure=exposure,boundary=dict(declared_core_end='Megillah 10b:4',semantic_tail='open_right',read_continuation_end='Megillah 10b:13',safe_unit_end='Megillah 10b:12',next_declared_unprocessed_start='Megillah 10b:5',no_core_enlargement=True),uncertainties=['No textual-witness or commentary comparison performed.','P1 targets may use a reconstructed question if marked editorial; do not fabricate a literal question.','P3 initial objection points to the complete contrasting report; initial corrected wording alone is not the contradiction.','Composite utterances are permitted by schema; generic utterance labels are low-specificity but are not treated as failed atomic claims.','Some other compound claims could be refined, but P2 isolates the clear independently conditioned pair; no claim of exhaustive optimal atomization.','No new review state, ML eligibility, approval, promotion, or unique-topic credit assigned.']))
files={str(p):sha(p) for p in [source]+[PD/f for f in expected]+list(RD.glob('SOURCE_ONLY*.json'))+[PD/'FREEZE.json',PD/'author.py']}
files.update({x['path']:x['sha256'] for x in observation_inventory})
save('COMPARISON_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='REVISIONS_REQUIRED_DETACHED_ONLY',inputs=files,outputs={n:sha(OUT/n) for n in ['VERDICT.json','EXACT_MAPPINGS.json','build_comparison.py']},no_canonical_mutation=True,source_only_reader_freezes_precede_authorized_comparison=True))
print(json.dumps(dict(checks=checks,outputs={n:sha(OUT/n) for n in ['VERDICT.json','EXACT_MAPPINGS.json','COMPARISON_FREEZE_MANIFEST.json']}),ensure_ascii=False,indent=2))
