from pathlib import Path
import json,hashlib,datetime
O=Path(__file__).resolve().parent; C=O.parent;B=C.parent
read=lambda p:json.loads(p.read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,d):
 p=O/n;assert not p.exists();p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
P=read(B/'producer_r1/PROPOSAL.json');R=read(B/'reader_r1/PROPOSAL.json');pr={x['id']:x for x in P['records']};rr={x['id']:x for x in R['records']}
pp='beh.roll2.20261206r1.'
def remap(v):return json.loads(json.dumps(v,ensure_ascii=False).replace('beh.roll2.20261206.','beh.roll2.20261206r1.').replace('br2.','br2r1.'))
lineage=[]
for side,oldfile,oldpre,newpre,oldkey,newkey in [('producer','PROPOSAL.json','beh.roll2.20261206.','beh.roll2.20261206r1.','prior_id','revised_id'),('reader','INDEPENDENT_PROPOSAL.json','br2.','br2r1.','old_record_id','new_record_id')]:
 old=read(B/side/oldfile); new=P if side=='producer' else R;newmap={v['id']:v for v in new['records']};ln=read(B/(side+'_r1')/'LINEAGE.json');lm={v[newkey]:v for v in ln['records']}
 assert len(lm)==len(newmap) and set(lm)==set(newmap)
 evidence_changes=[];uncertainty_changes=[]
 for a in old['records']:
  nid=a['id'].replace(oldpre,newpre);assert lm[nid][oldkey]==a['id'];v=newmap[nid]
  if a['evidence']!=v['evidence']:evidence_changes.append(nid)
  assert all(u in v['uncertainty'] for u in a['uncertainty'])
  if a['uncertainty']!=v['uncertainty']:uncertainty_changes.append(nid)
 assert not evidence_changes
 lineage.append(dict(side=side,old_records=len(old['records']),revised_records=len(new['records']),every_prior_record_mapped=True,evidence_changed_existing=evidence_changes,uncertainty_additions_existing=uncertainty_changes,removed_uncertainty=False,external_lineage_justified='Originals detached/unaccepted, so no invalid native supersedes links; namespace remap and external lineage retain exact originals.'))
closure={
'F01':dict(status='CLOSED',reason='Producer now records Rav Pappa agreement including Meir, doubtful-tithe exemption, two-sided-claim distinction, rejected forgetting rationale and alternate broader reading. Qualifications link to core gifts liability.',records=[pp+x for x in ['r1_maaser','r1_maaser_reason','r1_forgetting','r1_alternate_reading','r1_pappa','r1_maaser_limit','r1_maaser_limit2']]),
'F02':dict(status='CLOSED',reason='Producer distinguishes retained Eliezer doctrine from rejected inference about sages. Denial is reconciled, position scope corrected, objection/correction retarget separate rejected sages-inference claim.',records=[pp+x for x in ['c9_1.p','c10_1','c10_1.p','r1_sages_inference','e17','e19']]),
'F03':dict(status='CLOSED',reason='Both preserve valid conditional and add rejected equal-division antecedent. Citation edges target that antecedent. Conditional-test edges are read jointly with contrary observed Akiva ruling, not as bare logical falsification by a conditional alone. Reader explicitly labels additional edge editorial reconstruction; producer uses source-explicit argument shorthand. Difference is retained, not a reversal of conclusion.',records=[pp+'r1_equal_division',pp+'e37',pp+'r1_conditional_test','br2r1.claims.067','br2r1.edges.023','br2r1.edges.042']),
'F04':dict(status='CLOSED',reason='Reader025 now retains Heaven and explicit a-fortiori human exactness at18a1 itself; position reiterates consequence and sages-question restriction. Earlier065 occurrence remains separate.',records=['br2r1.claims.025','br2r1.positions.025']),
'F05':dict(status='CLOSED',reason='Reader corrected all identified textual voices and analogous inferred/quoted/reconstructed voices: school Yannai, anonymous interpretation, Yohanan citing or reconstructing parties. Named position holders retained separately; source evidence unchanged.',records=['br2r1.utterances.'+str(x).zfill(3) for x in [13,14,23,25,28,29,31,32,33,38,40,43,44,47,48,51,52,63,64,65]]),
'F06':dict(status='CLOSED',reason='Reader055/058 now phrase the broader hypothetical rulings themselves with rejected status, aligning correction edges with rejected alternatives. Conditions/local status and added attribution uncertainties identify anonymous reconstruction.',records=['br2r1.claims.055','br2r1.positions.055','br2r1.claims.058','br2r1.positions.058']),
'F07':dict(status='CLOSED',reason='Producer adds explicit אלא מאי interpretation question and accepted meaning answer edge while retaining reductio question.',records=[pp+'r1_qmeaning',pp+'r1_meaning_answer'])}
cells=[]
for old in read(C/'CELL_CROSSWALK.json'):
 v=remap(old);v['initial_adjudication_preserved']=True
 v['producer_cell']=next(c for c in P['coverage'] if c['segment_id']==v['segment_id'] and c['layer']==v['layer'])
 v['reader_cell']=next(c for c in R['coverage'] if c['segment_id']==v['segment_id'] and c['layer']==v['layer'])
 v['delta_adjudication']=[dict(finding=f,**closure[f]) for f in v['related_findings']]
 v['current_disposition']='RECHECKED_AFTER_BOUNDED_CORRECTION_NO_OPEN_FINDING'
 cells.append(v)
assert len(cells)==160
cross=[]
for old in read(C/'CLAIM_CROSSWALK.json'):
 v=remap(old);rid=v['reader_claim_id'];v['reader_claim']=rr[rid]
 if rid=='br2r1.claims.057':v['producer_claim_ids']=[pp+'r1_maaser',pp+'r1_maaser_reason']
 if rid=='br2r1.claims.058':v['producer_claim_ids']=[pp+'r1_forgetting']
 v['producer_claims']=[pr[x] for x in v['producer_claim_ids']]
 v['initial_assessment']=old['assessment'];v['assessment']='SOURCE_GROUNDED_DELTA_RECHECK_PASS';v['adjudication']='Initial semantic crosswalk retained with exact revised records; all related F01–F07 corrections closed. This is postcomparison delta evidence, not new blind agreement.'
 cross.append(v)
cross.append(dict(reader_claim_id='br2r1.claims.067',reader_claim=rr['br2r1.claims.067'],producer_claim_ids=[pp+'r1_equal_division'],producer_claims=[pr[pp+'r1_equal_division']],scope='core',assessment='SOURCE_GROUNDED_DELTA_RECHECK_PASS',findings=['F03'],adjudication='Both now represent the rejected interpretation independently from its valid conditional consequence.'))
assert len(cross)==67
all_p_claims=[v for v in P['records'] if v['layer']=='claims'];covered={x for c in cross for x in c['producer_claim_ids']}
extras=[]
for v in all_p_claims:
 if v['id'] not in covered:
  note='Original producer-only question/proof claim retained; reader represents same move through question/utterance rather than separate claim; initial comparison applies.'
  if v['id'].endswith('r1_sages_inference'):note='New explicit rejected proof inference; reader024/025 and position023 express its denial/scope without separate antecedent claim. Source17b7–18a1 supports addition.'
  if v['id'].endswith('r1_alternate_reading'):note='Additional context hypothetical at18b6, rejected by Rav Pappa teaching. Reader057 preserves accepted limit but does not separately atomize this contextual alternative. No core coverage credit or new reader completeness claim.'
  extras.append(dict(record=v,assessment=note))
save('CELL_CROSSWALK.json',cells);save('CLAIM_CROSSWALK.json',cross);save('PRODUCER_ADDITIONAL_CLAIMS.json',extras)
save('LINEAGE_CHECK.json',lineage)
save('REVIEW.json',dict(status='DELTA_R1_PASS_ALL_INITIAL_FINDINGS_CLOSED',closure=closure,new_substantive_defects=[],coverage_cells=160,reader_claims=67,reader_core_claims=57,reader_context_claims=10,producer_claims=len(all_p_claims),source_check='Affected exact native source quotes reread including17b7–18a1,18a9,18a14,18b3–6; all original160cell source adjudications retained and checked against exact revision deltas. Native runner independently validates literal offsets and all graph references.',qualification=False,ml_eligible=False,admission=False,promotion_authorized=False,restrictions=['Postcomparison corrections confer no fresh source-only independence or new blind agreement credit.','Original comparison procedural deviation and subsecond freeze timestamp caveats remain preserved.','First-block publication/review, prior exposure and admission restrictions are unchanged; this delta does not certify or waive them.','All records remain AI provisional and native review_state unreviewed; coordinator alone decides any authorized next action.','No canonical/source writes; exactbase validation only.'],original_comparison_manifest_sha256=sha(C/'FROZEN_MANIFEST.json'),updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
save('EXPOSURE_FAILURES.json',dict(agent_id='/root/bek_block2_comparator',session_id=None,model_id=None,phase='POSTCOMPARISON_DELTA_NOT_FRESH_READING',start_time_utc=None,end_time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),telemetry='Unknown session/model/token/cost/CPU telemetry, not zero.',failures=['First inline hash-check command had Python SyntaxError (assignment expression in comprehension iterable); no checks ran; repaired in delta_check.py before substantive revised-proposal display.','Initial lineage display was unexpectedly huge single-line and truncated; replaced with programmatic full lineage validation and compact semantic delta display.'],original_failures_reference='../EXPOSURE_TIMING_FAILURES.json',hash_before_semantic_delta_read=True,initial_lineage_partial_display_before_successful_hashes=True,no_canonical_writes=True))
# Include executed integrity script as immutable provenance without touching original comparison members.
(O/'delta_check.py').write_bytes((C/'delta_check.py').read_bytes())
save('FROZEN_MANIFEST.json',dict(state='FROZEN_DELTA_R1_PASS_LIMITED_QUALIFICATION_FALSE',freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[dict(path=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.iterdir()) if p.is_file()]))
print('MANIFEST',sha(O/'FROZEN_MANIFEST.json'));print('REVIEW',sha(O/'REVIEW.json'))
