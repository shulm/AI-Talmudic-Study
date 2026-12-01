import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent; P=Path('F:/Sefaria_QA/tamid177_promoted_repair_20261130')
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(x): return hashlib.sha256(x).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
s=read(P/'ACCEPTED_SNAPSHOT.json'); a=read(R/'readings/tamid_batch001.json'); scope=read(O/'scope.json'); integrity=read(O/'INTEGRITY.json')
snapshot=sha((P/'ACCEPTED_SNAPSHOT.json').read_bytes()); records={r['id']:r for r in s['records']}; segments={x['ref']:x for x in scope['source_segments']}
layers=['structure','utterances','claims','attributions','questions','positions','edges']
last={}; recproposal={}
for ph in s['proposals']:
 p=read(P/'accepted_proposals'/f'{ph}.json')
 for c in p['coverage']: last[(c['segment_id'],c['layer'])]=ph
 for r in p['records']: recproposal[r['id']]=ph
maps='''tam001.three,tam001.avtinas,tam001.nitzotz,tam001.moked
tam001.upper
tam001.young
tam001.dome,tam001.large
tam001.elders
tam001.keys
tam001.ground
tam001.not_sleep
tam001.placement
tam001.own_cover
tam001.emission
tam001.route
tam001.fire
tam001.latrine,tam001.locked
tam001.open
tam001.immerse,tam001.dry,tam001.warm
tam001.wait,tam001.depart
tam001.prepare
tam001.time
tam001.knock
tam001.invite
tam001.winner
tam001.abaye_basis
tam001.insufficient,tam001.levites21
tam001.r1.verse_separation
tam001.r1.aaron_one,tam001.r1.sons_two
tam002.grammar
tam002.one_place,tam002.moses_analogy
tam002.ravashi
tam002.upper_q
tam002.upper_room
tam002.above
tam002.below
tam002.outside_door
tam002.your_service
tam002.their_service
tam002.first_remaining,tam002.arrangement
tam002.moked_lemma
tam002.two_gates,tam002.heil_gate,tam002.courtyard_gate
tam002.wicket
tam002.adjacent,tam002.one_sufficient
tam002.steps
tam002.whole_stone,tam002.whole_stone_q
tam002.prepared_context
tam003.beds_answer
tam003.young_q
tam003.not_service
tam003.service
tam003.three_repeat
tam003.twentyone
tam003.mount_gates
tam003.mount_corners
tam003.court_gates
tam003.court_corners
tam003.offering_chamber
tam003.curtain_chamber
tam003.behind
tam003.chronicles
tam003.twentyfour
tam003.asuppim
tam003.parbar_guard
tam003.companion
tam003.parbar_meaning'''.splitlines()
assert len(maps)==len(a['atomic_claims'])==63
cm=[]
for c,ids in zip(a['atomic_claims'],maps):
 rr=[records[i] for i in ids.split(',')]; assert all(x['release_state']=='valid' for x in rr)
 cm.append(dict(reader_claim=c,producer_record_ids=[r['id'] for r in rr],record_sha256={r['id']:sha(enc(r)) for r in rr},disposition='represented_with_reader_corrections_retained' if c['id'] in ['tamid_b001_c019','tamid_b001_c028','tamid_b001_c039','tamid_b001_c040','tamid_b001_c041','tamid_b001_c059','tamid_b001_c060'] else 'represented',note='Question-shaped frozen items c030/c046 map to question layer, not fabricated maintained positions. Mixed holder lists corrected in discrepancy ledger.'))
rows=[]
for line in (O/'observations.tsv').read_text(encoding='utf8').splitlines():
 fields=line.split('\t'); assert len(fields)==8
 ref='Tamid '+fields[0]; seg=segments[ref]; cells=[]
 for layer,note in zip(layers,fields[1:]):
  c=next(c for c in s['coverage'] if c['segment_id']==seg['id'] and c['layer']==layer)
  cells.append(dict(layer=layer,source_feature_observation=note,disposition='targeted_rework' if ref=='Tamid 26b:6' and layer=='edges' else 'accepted_with_declared_limits',coverage_cell=c,coverage_cell_sha256=sha(enc(c)),coverage_proposal_sha256=last[(seg['id'],layer)],record_inventory=[dict(id=i,record_sha256=sha(enc(records[i])),proposal_sha256=recproposal[i]) for i in c['record_ids']],zero_or_abstained_disposition=note if c['extraction_result']!='records_found' else None))
 c=next(c for c in s['coverage'] if c['segment_id']==seg['id'] and c['layer']=='reconciliation')
 rc=[x for x in cm if any(e['ref']==ref for e in x['reader_claim']['evidence'])]
 rows.append(dict(ref=ref,segment_id=seg['id'],source_evidence=dict(start_char=0,end_char=len(seg['text']),quote=seg['text'],text_sha256=sha(seg['text'].encode())),cells=cells,reconciliation=dict(source_based_omission_observation='Compared the complete source segment, its frozen propositions and dialogue features against all seven active layer inventories. '+('The explicit two-gates objection relation is missing: 203-P1.' if ref=='Tamid 26b:6' else 'No additional producer omission established under the declared granularity; question-shaped items and quoted lemmas are not forced into maintained claims.'),reader_claim_ids=[x['reader_claim']['id'] for x in rc],coverage_cell=c,coverage_cell_sha256=sha(enc(c)),coverage_proposal_sha256=last[(seg['id'],'reconciliation')],record_inventory=[dict(id=i,record_sha256=sha(enc(records[i])),proposal_sha256=recproposal[i]) for i in c['record_ids']],disposition='targeted_rework' if ref=='Tamid 26b:6' else 'accepted_with_declared_limits')))
assert [x['ref'] for x in rows]==a['core_refs']
seg=segments['Tamid 26b:6']; quote='וחד שומר הוא דהוה בבית המוקד ורמינהי שני שערים היו בבית המוקד'; end=len(quote); assert seg['text'][:end]==quote
findings=[dict(id='203-P1',side='producer',category='omitted_argument_relation',severity='major_for_argument_extraction',refs=['Tamid 26b:6'],source_evidence=dict(segment_id=seg['id'],start_char=0,end_char=end,quote=quote),producer_record_ids=['tam002.two_gates','tam002.single_guard','tam002.adjacent_support','tam002.one_answer'],reader_original='Boundary summary: adjacent gates answer guard-count challenge; c039–c041 distinguish premises and answer in propositions, but mixed holder fields are retained as reader errors.',finding='The source explicitly introduces the two-gate teaching as an objection (ורמינהי). Active edges contain adjacency support and the one-guard answer, but no edge captures the two-gates challenge. The question text preserves the challenge linguistically; this is an edge-layer omission, not an absent source passage or absent question.',proposed_action='Add a source-anchored objection relation from the two-gate premise to the one-guard issue, or an equivalent explicit contradiction representation consistent with schema; update only affected edges/reconciliation cells and recheck all linked records. Do not turn the resolved objection into a maintained disagreement.',resolution_state='open_requires_producer_response_and_independent_recheck',affected_layers=['edges','reconciliation']),
dict(id='203-R1',side='reader',category='overspecific_translation',refs=['Tamid 26a:3'],reader_claim_ids=['tamid_b001_c019'],original='arrival varies around cockcrow',correction='Pinned wording is קרות הגבר; this bounded source does not decide cock versus crier. Producer tam001.time explicitly retains the untranslated temporal marker.',resolution_state='reader_correction_proposed_original_preserved'),
dict(id='203-R2',side='reader',category='holder_scope',refs=['Tamid 26b:6','Tamid 27a:5'],reader_claim_ids=['tamid_b001_c039','tamid_b001_c040','tamid_b001_c041','tamid_b001_c059','tamid_b001_c060'],original='Each 26b:6 claim has cited mishnah; R. Yehudah; Abaye as a combined holder string; both 27a:5 claims have anonymous objection; Abaye answer.',correction='C039 cited Mishnah; c040 Rabbi Judah; c041 Abaye. C059 anonymous challenge; c060 Abaye. Producer separates these scopes correctly. Original propositions often already identify the proper speaker, but holder fields must not be consumed as joint attribution.',resolution_state='reader_correction_proposed_original_preserved'),
dict(id='203-R3',side='reader',category='atomic_omission',refs=['Tamid 27a:6'],reader_claim_ids=['tamid_b001_c061','tamid_b001_c062'],original='Atomic list preserves guard and companion but lacks the opening twenty-two objection.',correction='Source אכתי עשרין ותרי הוו is separately represented by producer tam003.twentytwo and still_objection. Frozen narrative mentions count progression but is not an exhaustive atomic inventory.',resolution_state='reader_correction_proposed_original_preserved'),
dict(id='203-U1',side='reader_and_producer',category='terse_source_interpretation',refs=['Tamid 26a:9'],reader_claim_ids=['tamid_b001_c028'],producer_record_ids=['tam002.moses_analogy'],original='Reader says comparison with Moses gives distinct individual places.',correction='Keep exact terse printed analogy and prior Aaron-one/sons-two context; producer uncertainty appropriately avoids treating this clause alone as explicit allocation to every son.',resolution_state='uncertainty_retained'),
dict(id='203-L1',side='method',category='baseline_limit',original='Frozen reading has 63 atomic_claim entries, six broad boundary/dialogue summaries and one free-text relation; no complete typed seven-layer inventories.',correction='Adequate preserved source-first comparison baseline for the 30 cores, but not an independently certified exhaustive seven-layer gold standard. Current all-layer observations are a new nonblind comparison, and any source-first recall percentage is prohibited.',resolution_state='limitation_retained')]
save('COMPARISON.json',dict(artifact_kind='nonblind_independent_exact_version_comparison',reviewer='/root/compare_tamid203',snapshot_sha256=snapshot,source_reading_sha256=integrity['pins'][str(R/'readings/tamid_batch001.json')],new_source_credit=0,comparison_credit_candidate_after_root_intake=30,context_refs_read=a['context_expansion_refs'],context_comparison_credit=0,core_comparisons=rows,claim_correspondence=cm,discrepancies=findings,original_reader_uncertainties=a['uncertainties'],blind_comparator=False,producer_mutated=False,human_certification=False,ml_eligible=False))
save('VERDICT.json',dict(verdict='REWORK_TARGETED',snapshot_sha256=snapshot,scope='30 initial Tamid cores only; remaining 177 not assessed here',integrity='PASS',core_comparison_count=30,layer_cell_comparison_count=240,frozen_atomic_items_mapped=63,producer_errors=1,reader_correction_groups=3,uncertainty_groups=1,baseline_limitations=1,affected_scope='Tamid26b:6 edges and reconciliation; downstream argument-extraction views of this challenge',unchanged_valid_utility='Other inspected content remains provisionally useful within stated granularity and uncertainty.',task_eligible_counts={'retrieval':0,'segmentation':0,'attribution':0,'argument_extraction':0,'qa':0,'scholar_choice':0},eligibility_note='No task-admission policy executed; zero means not newly admitted, not all content invalid.',admission_run=False,human_certification=False,ml_eligible=False,required_next=['Root intake and count reconciliation','Producer response to203-P1, new immutable correction if accepted, exact replay and independent recheck','Preserve reader corrections and baseline limits','Production source-pass observation logs and policy gates remain separately required; these comparator observations do not fabricate gate completion']))
save('VALIDATION.json',dict(mechanical_status='PASS',semantic_verdict='REWORK_TARGETED',snapshot_sha256=snapshot,exact_18_chain_read_only_replay=integrity['read_only_replay'],reading_quotes_verified=105,core_refs_exact=len(rows),layer_cells=len(rows)*8,claim_maps=len(cm),all_mapped_records_valid=True,all_coverage_cells_and_record_inventories_bound=True,zero_cells=sum(c['coverage_cell']['extraction_result']!='records_found' for r in rows for c in r['cells']),abstained_cells=sum(c['coverage_cell']['extraction_result']=='abstained_ambiguous' for r in rows for c in r['cells']),producer_findings_open=['203-P1'],no_new_source_credit=True,no_admission=True))
(O/'REPORT.md').write_text('''# Tamid initial 30 — delegated203

**REWORK_TARGETED**, bound to snapshot `13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3`. All 30 initial cores (25b:1–27a:7) were compared across eight layers against the preserved source-first reading. This comparator is nonblind. Candidate comparison credit is 30 only after root intake; new source credit is zero.

The frozen reading SHA `6c18c9845856d5c04b2e57c0770d79e4a054137abd13eadcaec8264ad3bdc3db` matches its sidecar and validation007. All 105 quoted occurrences and core span hashes match the pinned original. Runner, contract, packet manifest and snapshot pins passed; a read-only `validate_apply` replay reproduced all 18 accepted proposals and the exact snapshot. No producer mutation or lock-file write occurred.

One producer omission remains: at **26b:6**, the explicit two-gate objection introduced by ורמינהי lacks an argument edge. Existing records retain the two-gate premise, question, adjacency support and answer. Add an objection relation or equivalent explicit representation, then update and independently recheck the affected edges/reconciliation cells. This is not a lost passage or a maintained dispute.

All 63 frozen atomic items have explicit record correspondence; two are question-shaped and map to questions. Reader corrections remain visible: the translation “cockcrow” is overspecific here; mixed holder fields conflate cited Mishnah/Rabbi Judah/Abaye and anonymous challenge/Abaye; the twenty-two objection at 27a:6 is absent from the atomic list but present in production. The terse Moses analogy remains uncertain. The frozen reading's broad summaries and free-text relations are not a complete seven-layer gold standard; do not derive a recall percentage from it.

`COMPARISON.json` records all 240 cells, exact coverage/proposal/record bindings, complete segment evidence, substantive per-layer observations, zero-cell dispositions, 63 correspondences, and all discrepancies. Thirty context refs were read to retain garment, count and lottery continuations; they receive no added core/comparison credit. Quoted lemmas retained in utterance evidence were not mechanically forced into redundant claims. No attribution error was established in the current producer scope.

No admission was run, no human certification is claimed, and ML eligibility remains false. Remaining177 applicability belongs to a separate review. Production source-pass logs and task-specific policy prerequisites remain separate; this review does not manufacture them. Root must intake the evidence and preserve the open defect before any correction or later admission work.
''',encoding='utf8')
files=['prepare.py','finalize.py','observations.tsv','scope.json','INTEGRITY.json','COMPARISON.json','VERDICT.json','VALIDATION.json','REPORT.md']
save('MANIFEST.json',dict(artifact_kind='delegated203_hash_manifest',files=[dict(path=n,sha256=sha((O/n).read_bytes()),bytes=(O/n).stat().st_size) for n in files]))
print(json.dumps(read(O/'VALIDATION.json')))
