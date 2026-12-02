import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent; P=Path('F:/Sefaria_QA/horayot_next20_20261202'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p): return json.loads(p.read_text(encoding='utf8'))
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def hh(x): return hashlib.sha256(x).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
reader=rd(R/'delegated229_source_correction/reading.v2.json'); p=rd(P/'proposal.json'); candidate=rd(P/'candidate_snapshot.json'); integrity=rd(O/'INTEGRITY.json'); scope=rd(O/'SOURCE_SCOPE.json'); byref={x['ref']:x for x in scope['core']}; rr={r['id']:r for r in reader['records']}; pr={r['id']:r for r in candidate['records']}; prefix='hor20261202_'
base=rd(J/'snapshots/6198b17a128ec016a817f4db0584f5b4f25217e107d9a11d36a98a966e276fe7.json')
assert all(pr[r['id']]==r for r in base['records'])
assert all(c in candidate['coverage'] for c in base['coverage'])
assert all(x in candidate['open_tails'] for x in base['open_tails'])
assert len(candidate['records'])-len(base['records'])==331
assert all(r.get('supersedes') is None for r in p['records'])
ids={r['id'] for r in p['records']}; assert all(set(r.get('links',[]))<=ids for r in p['records'])
mapping='''6b_11_m_shogeg
6b_11_m_act_intentional
6b_11_m_ruling_intentional
6b_11_m_public_analogy
6b_13_abaye_forgot
6b_13_maybe_intentional
6b_13_forgot_liability
6b_14_baraita_public
7a_1_public_exception
7a_1_infer_public
7a_2_prince_exception
7a_2_infer_prince
7a_3_public_bull,7a_3_public_no_asham
7a_3_anointed_bull,7a_3_anointed_no_asham
7a_3_prefer_public
7a_4_prince_goat_idolatry,7a_4_prince_definite_asham
7a_4_anointed_goat_idolatry,7a_4_anointed_definite_asham
7a_4_prefer_prince
7a_5_verse_resolves
7a_5_anointed_needs_error
7a_6_others_hypothesis
7a_6_own_sin_only
7a_8_equal_error_rule,7a_8_anointed_unequal
7a_8_public_derivation_recalled
7a_9_asham_surplus
7a_10_separate_atonement
7a_10_joint_atonement
7a_10_court_partial
7a_10_anointed_partial
7a_10_idolatry_partial
7a_11_joint_separate_hypothesis
7a_12_joint_exception_similarity
7a_12_prince_separate
7a_12_prince_joint
7a_12_infer_anointed_separate,7a_12_infer_anointed_joint
7a_13_prince_yk
7a_13_anointed_yk
7a_14_yk_separate_hypothesis
7a_14_separate_resolved,7a_14_ownsin_verse
7a_14_joint_resolved,7a_14_ownsin_verse
7a_15_priest_expert_only,7a_15_separate_obvious
7a_15_court_invalid
7a_15_each_lamb_goat
7a_15_priest_ruling_invalid
7b_1_pappa_both_expert'''.splitlines()
assert len(mapping)==45
maps=[]
for i,targets in enumerate(mapping,1):
 r=rr[f'h229.claims.{i:03d}']; targets=[prefix+x for x in targets.split(',')]
 assert all(pr[t]['layer']=='claims' and pr[t]['release_state']=='valid' for t in targets)
 maps.append(dict(reader_record=r,reader_sha256=hh(enc(r)),producer_ids=targets,producer_record_sha256={t:hh(enc(pr[t])) for t in targets},disposition='local_uncertainty_repair237-P1' if i==6 else 'unresolved_interpretive_difference237-U1' if i==25 else 'represented_with_boundary_uncertainty237-U2' if i in [21,22] else 'represented',note='Different splitting and provisional-versus-eventual labels assessed with full local continuation; not an automatic string match.'))
for i in [46,47,48]:
 r=rr[f'h229.claims.{i:03d}']; maps.append(dict(reader_record=r,reader_sha256=hh(enc(r)),producer_ids=[],disposition='context_only_outside20core_production_scope',note='Source context independently read; producer open tail and Rav Pappa local-status qualifier retain continuation. No omission charged for unassigned context, no core credit.'))
layers=['structure','utterances','claims','attributions','questions','positions','edges']; rows=[]
for line in (O/'observations.tsv').read_text(encoding='utf8').splitlines():
 f=line.split('\t'); assert len(f)==8; ref='Horayot '+f[0]; seg=byref[ref]; cells=[]
 for layer,note in zip(layers,f[1:]):
  rc=next(c for c in reader['coverage'] if c['segment_id']==ref and c['layer']==layer)
  pc=next(c for c in candidate['coverage'] if c['segment_id']==seg['id'] and c['layer']==layer)
  findings=[]
  if ref=='Horayot 6b:13' and layer in ['claims','positions','attributions','utterances']: findings=['237-P1']
  if ref=='Horayot 7a:9' and layer=='edges': findings=['237-P2']
  cells.append(dict(layer=layer,source_observation=note,disposition='targeted_repair' if findings else 'compared_with_declared_limits',finding_ids=findings,reader_coverage=rc,producer_coverage=pc,producer_cell_sha256=hh(enc(pc)),producer_proposal_sha256=integrity['pins'][str(P/'proposal.json')],reader_record_inventory=[dict(id=x,sha256=hh(enc(rr[x]))) for x in rc['record_ids']],producer_record_inventory=[dict(id=x,sha256=hh(enc(pr[x]))) for x in pc['record_ids']],producer_zero_disposition=note if pc['extraction_result']!='records_found' else None,reader_zero_disposition=('Reader zero reconciled against source feature and producer inventory: '+note) if rc['extraction_result']!='records_found' else None))
 rc=next(c for c in reader['coverage'] if c['segment_id']==ref and c['layer']=='reconciliation'); pc=next(c for c in candidate['coverage'] if c['segment_id']==seg['id'] and c['layer']=='reconciliation')
 obs='Compared every source clause and dialogue feature against all seven layer inventories and independent reader claims. '
 obs+= 'Nested possibility [שמא] is absent from producer paraphrase though preserved literally:237-P1.' if ref=='Horayot 6b:13' else 'Interpretive disagreement237-U1 retained; reconstructed answer edge must carry appropriate epistemic status237-P2.' if ref=='Horayot 7a:9' else 'No additional substantive producer omission established. Differences in atomization, quoted repetition and hypothesis/question encoding remain explicit.'
 cells.append(dict(layer='reconciliation',source_observation=obs,disposition='targeted_repair' if ref in ['Horayot 6b:13','Horayot 7a:9'] else 'compared_with_declared_limits',reader_coverage=rc,producer_coverage=pc,producer_cell_sha256=hh(enc(pc)),producer_proposal_sha256=integrity['pins'][str(P/'proposal.json')],reader_record_inventory=[dict(id=x,sha256=hh(enc(rr[x]))) for x in rc['record_ids']],producer_record_inventory=[dict(id=x,sha256=hh(enc(pr[x]))) for x in pc['record_ids']],reader_zero_disposition='Reader reconciliation is a pass/rationale with no additional records; not a claim that no review occurred.',producer_zero_disposition=None))
 rows.append(dict(ref=ref,segment_id=seg['id'],source_evidence=dict(start_char=0,end_char=len(seg['text']),quote=seg['text'],sha256_utf8=seg['text_sha256']),cells=cells,reader_claim_ids=[m['reader_record']['id'] for m in maps if any(e['segment_id']==ref for e in m['reader_record']['evidence'])]))
assert [x['ref'] for x in rows]==integrity['core_refs'] and sum(len(r['cells']) for r in rows)==160
def bound(ids): return [dict(record=pr[i],record_sha256=hh(enc(pr[i]))) for i in ids]
findings=[dict(id='237-P1',side='producer',category='loss_of_supported_modality',severity='localized_semantic_repair',ref='Horayot 6b:13',source_evidence=pr[prefix+'6b_13_maybe_intentional']['evidence'],producer_records=bound([prefix+'6b_13_maybe_intentional',prefix+'6b_13_maybe_intentional_p',prefix+'6b_13_maybe_intentional_u',prefix+'6b_13_maybe_intentional_a']),reader_ids=['h229.claims.006','h229.positions.006','h229.utterances.007'],finding='Source explicitly prints [שמא] within the counterfactual: if the rationale became known he MIGHT withdraw. The producer paraphrases the nested counterfactual as היה חוזר בו, a certain withdrawal within an overall hypothetical argument, and uncertainty is empty. Marking the whole exemption rejected does not retain the separate inner modality.',repair_request='Add אולי/שמא/עשוי to the retraction paraphrase or explicit inherited uncertainty preserving bracketed [שמא]; ensure related scope/position/utterance fields do not assert certain withdrawal. Preserve the hypothetical exemption as rejected by קמ״ל and preserve original bytes. Use new IDs/supersedes and repair dependent links/cells if records change.',resolution='open_requires_producer_response'),dict(id='237-P2',side='producer',category='overstated_relation_explicitness',severity='localized_argument_metadata_repair',ref='Horayot 7a:9',source_evidence=pr[prefix+'7a_9_surplus_answers']['evidence'],producer_records=bound([prefix+'7a_9_surplus_answers',prefix+'7a_9_q_asham_surplus',prefix+'7a_9_asham_surplus']),reader_ids=['h229.claims.025','h229.edges.021'],finding='The exact target question is editorial_reconstruction and both endpoint interpretations explicitly acknowledge compressed/uncertain syntactic scope. Yet the answer edge is source_explicit, source_paraphrase and has no uncertainty, anchored only to אלא אשם כדי נסבה. An answer-like response is text-attested, but this precise interpreted question/answer relation is not an unqualified explicit fact.',repair_request='Retain the proposed answer relation while marking its interpretation editorial_reconstruction/editorial_inference and carrying the endpoint syntactic-scope uncertainty, or provide a comparably scoped representation distinguishing explicit response marker from reconstructed target. Do not replace the producer interpretation with reader interpretation automatically.',resolution='open_requires_producer_response'),dict(id='237-U1',side='reader_and_producer',category='unresolved_syntactic_scope',refs=['Horayot 7a:8','Horayot 7a:9'],reader_original='h229.claims.024–025 and edge021 treat appended לאשמת העם as unnecessary for the current guilt-offering derivation.',producer_original='public_derivation_recalled supports exclusion; asham_surplus limits the earlier asham comparison premise rather than retracting the appended verse.',disposition='Both preserved. Producer interpretation is plausible from אלא אשם כדי נסבה; reader remains a supported uncertainty record, not adjudicated gold. No finding that asham-talui exemption or priest/public rule is reversed. Exclude this exact scope relation from unqualified QA/argument gold until adjudicated.'),dict(id='237-U2',side='reader_and_producer',category='anonymous_voice_boundary',ref='Horayot 7a:6',reader_original='Reader continues anonymous baraita through6.',producer_original='Producer labels6 stam, after baraita5 and before אמר מר7.',disposition='Printed אימא does not itself explicitly identify whether continuation is baraita or anonymous Gemara framing. Retain both provenance readings as a boundary uncertainty; no named-sage disagreement or transmission chain may be inferred.'),dict(id='237-R1',side='reader',category='baseline_inventory_limits',refs=['Horayot 6b:12','Horayot 7a:1','Horayot 7a:2','Horayot 7a:3','Horayot 7a:10','Horayot 7a:11'],finding='Reader sparsely encodes inherited anonymous attributions, omits a separate atomic public-liability premise7a1 and ruler-liability premise7a2, and does not add a question for נראה למי דומה7a3. Producer adds these source-supported features. Reader zero cells do not establish producer over-extraction.',disposition='Preserve frozen reader; additive audit observation only. No completeness metric or forced symmetry.'),dict(id='237-G1',side='comparison',category='reasonable_granularity',finding='Reader has20primary per-segment structures, producer3longer units; producer retains closed local derivations and open-right final unit. Hypotheses can be represented as rejected/challenged claims with local-status text rather than duplicate questions. These are not automatically errors.',disposition='Accepted within exact content and continuation checks.')]
job=rd(R/'jobs/bavli_horayot_next229.json'); raw=rd(Path(job['source']['path']))
extra=[]
for n in range(14,21):
 t=raw['text'][13][n-1];extra.append(dict(ref=f'Horayot 7b:{n}',start_char=0,end_char=len(t),quote=t,sha256_utf8=hh(t.encode())))
save('CONTEXT_SUPPLEMENT.json',dict(reason='Read continuation beyond minimum to test producer ordinary-commandment versus idolatry qualification and no-asham distinction; not core scope or coverage.',source_sha256=job['source']['sha256'],evidence=extra,new_credit=0))
save('COMPARISON.json',dict(artifact_kind='nonblind_independent_candidate20_comparison',reviewer='/root/compare_tamid203',delegated_id='237',snapshot_sha256=integrity['candidate_snapshot_sha256'],producer_proposal_sha256=hh((P/'proposal.json').read_bytes()),reading_original_sha256=hh((R/'delegated229_source/reading.json').read_bytes()),reading_corrected_sha256=hh((R/'delegated229_source_correction/reading.v2.json').read_bytes()),reading_tail_correction_preserved=True,original_prose_uncertainty=rd(R/'delegated229_source_correction/uncertainty_metadata.json'),core_comparisons=rows,reader_claim_maps=maps,reader_all_record_inventory=[dict(id=r['id'],layer=r['layer'],refs=[e['segment_id'] for e in r['evidence']],sha256=hh(enc(r)),scope='core' if any(e['segment_id'] in byref for e in r['evidence']) else 'context_only') for r in reader['records']],findings=findings,context_refs_read=[x['ref'] for x in scope['context']]+[x['ref'] for x in extra],context_new_credit=0,blind_comparator=False,canonical_mutations=0,promotion=False,admission=False,new_source_credit=0,new_comparison_credit=0,ml_eligible=False,human_certification=False))
save('REPAIR_REQUESTS.json',dict(scope='Producer-facing bounded findings only; not the unreviewed source-only package',candidate_snapshot_sha256=integrity['candidate_snapshot_sha256'],requests=[{k:v for k,v in f.items() if k!='reader_ids'} for f in findings if f['id'] in ['237-P1','237-P2']],route='Root routes requests to producer; this agent sent no producer message.'))
save('VERDICT.json',dict(verdict='REWORK_TARGETED',candidate_only=True,snapshot_sha256=integrity['candidate_snapshot_sha256'],core_count=20,cell_count=160,producer_repair_requests=['237-P1','237-P2'],unresolved_interpretations=['237-U1','237-U2'],integrity='PASS',source_independent_omission_check='All45core reader claims explicitly mapped;3additional reader claims are context-only. No additional missing core proposition established; modality loss and relation certainty require targeted repair.',remaining_requirements=['Preserve original reader/producer versions and uncertainty','Producer response or new immutable targeted repair with dependency closure','Independent exact revised-candidate recheck before any promotion decision','Later actual authority/identity/chain check if separately authorized','No admission, eligibility or credit follows from this review'],promotion_authorized=False,admission=False,ml_eligible=False,new_source_credit=0,new_comparison_credit=0))
save('VALIDATION.json',dict(status='PASS_MECHANICAL_WITH_SEMANTIC_REWORK',read_only_base12_candidate13_replay=True,reader_quotes_verified=218,reader_records=218,reader_core_records=204,reader_context_records=14,reader_claims=48,core_claim_maps=45,context_claim_dispositions=3,core_refs=20,coverage_cells=160,producer_zero_cells=sum(c['extraction_result']!='records_found' for c in p['coverage']),reader_zero_cells=sum(c['extraction_result']!='records_found' for c in reader['coverage']),producer_abstained_cells=sum(c['extraction_result']=='abstained_ambiguous' for c in p['coverage']),old_records_preserved=len(base['records']),old_coverage_preserved=True,old_tails_preserved=True,new_records=331,no_external_dependencies=True,source_context_refs_read=len(scope['context'])+len(extra),semantic_findings_open=['237-P1','237-P2']))
(O/'REPORT.md').write_text('''# Horayot next20 — independent candidate comparison237

**REWORK_TARGETED**, candidate `e354ae8be05c17d06d4b4eb11442d28346211d7539d1b3aceaec870785b1f070`, proposal `ec5fe3f3d8a1d79c9311d09bdae8d474ac5411bab3578c4d92c9b2bbff3143b4`. Compared all20cores6b:11–7b:1 across160cells. Nonblind comparator; no new credit, promotion authorization, admission or eligibility.

Independent pinned-runner replay reproduced12base proposals plus the detached13th exactly. Reader original and corrected hashes/manifests passed; correction changes only open_tails and preserves original prose uncertainty. Verified218reader quotations, all20source coordinate pins, unchanged1558old records/coverage/tails, and no new external link dependencies.

Two bounded repairs are requested. **237-P1,6b:13:** the rejected-hypothesis paraphrase drops the inner [שמא] modality and says he would withdraw, although source says he might; retain that possibility in semantic fields as well as literal evidence. **237-P2,7a:9:** an unqualified source_explicit answer edge points to a reconstructed question whose interpretation is explicitly uncertain; retain the relation with reconstructed/uncertain status or distinguish the explicit response marker from its inferred target.

All45core reader claims have exact record correspondence. Three additional reader claims and14reader records are context-only, not missing assigned production. Both sides'7a:9 readings remain preserved: they differ about which citation/premise is redundant, and no automatic gold interpretation is chosen. The anonymous baraita/Gemara boundary at7a:6 also remains uncertain. Producer preserves key conditional cases, ordinary-commandment/idolatry limits, source versus proposed analogy, and rejected hypotheses versus asserted premises; no named-authority conflation was established.

The complete31context refs include minimum context plus7b:14–20, read to test idolatry qualifications. Later location/prohibition discussions and teiku are not counted as core. Producer zero cells and reader sparse attribution/reconciliation inventories are explicitly dispositioned rather than treated as omissions automatically. No scholarly accuracy percentage is claimed.

`COMPARISON.json` contains per-ref exact source evidence,160cell inventories/hashes,48claim dispositions and findings. `REPAIR_REQUESTS.json` is the bounded producer-facing artifact for root routing; original source-only materials remain untouched. New immutable correction and independent revised-candidate recheck are required before any separate promotion decision.
''',encoding='utf8')
files=['prepare.py','finalize.py','observations.tsv','INTEGRITY.json','SOURCE_SCOPE.json','CONTEXT_SUPPLEMENT.json','COMPARISON.json','REPAIR_REQUESTS.json','VERDICT.json','VALIDATION.json','REPORT.md']
save('MANIFEST.json',dict(artifact_kind='delegated237_frozen_comparison_manifest',files=[dict(path=n,sha256=hh((O/n).read_bytes()),bytes=(O/n).stat().st_size) for n in files]))
print(json.dumps(dict(verdict='REWORK_TARGETED',manifest_sha256=hh((O/'MANIFEST.json').read_bytes()),comparison_sha256=hh((O/'COMPARISON.json').read_bytes()),validation=rd(O/'VALIDATION.json'))))
