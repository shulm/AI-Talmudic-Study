import json,hashlib
from pathlib import Path
B=Path(__file__).parent;R=B.parent;P=Path('F:/Sefaria_QA/tamid152_correction_20261129')
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda x:(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode('utf8')
objsha=lambda x:hashlib.sha256(canonical(x)).hexdigest()
def save(n,x):
 p=B/n;assert not p.exists();p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
paths=[R/'delegated152/comparison.json',R/'delegated152/verdict.json',R/'delegated152/adjudication_addendum.json',R/'delegated156/evidence.json',R/'delegated156/verdict.json',R/'TAMID156_CORRECTION_INTAKE_158.json',R/'delegated145/reading.json',R/'delegated145/reading_r2.json',P/'FINAL_SNAPSHOT.json',P/'BASE_SNAPSHOT.json']
inputs={str(p):sha(p) for p in paths}
current=read(P/'FINAL_SNAPSHOT.json');base=read(P/'BASE_SNAPSHOT.json');reader=read(R/'delegated145/reading_r2.json');initial=read(R/'delegated145/reading.json')
assert sha(P/'FINAL_SNAPSHOT.json')=='66c1f86a3685febbdbebe2cfea6c2803376c31ab65a2f0c5f1f202e00055d53d'
assert sha(R/'delegated145/reading_r2.json')=='bf97b75dfe1192239f32a93c1bf62c0c25d5a713dbb82b5568447be6ae2c07d4'
assert sha(R/'delegated145/reading.json')=='59f0858e97f9597aea22e6e3ead84511cd38767ff43f4569cbccb58394cc716a'
cmp=read(paths[0]);add=read(paths[2]);e156=read(paths[3]);root=read(paths[5])
assert root['verdict_sha256']==sha(paths[4]) and root['evidence_sha256']==sha(paths[3])
lookup={('producer',r['id']):r for r in current['records']};lookup.update({('reader',r['id']):r for r in reader['records']})
baseids={r['id']:r for r in base['records']};initialids={r['id']:r for r in initial['records']}
inventory=read(Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid/source_inventory.json'))
source_byid={r['id']:r for r in inventory};source_byref={r['ref']:r for r in inventory}
states={'152-P1':'bounded_resolved','152-S1':'producer_bounded_resolved_reader_scope_caveat_retained','152-P2':'optional_enhancement','152-P3':'optional_enhancement','152-R1':'reader_error_only','152-R2':'reader_error_only','152-U1':'uncertainty_retained','152-U2':'uncertainty_retained','152-U3':'uncertainty_retained'}
fields={'152-P1':['content.scope','content.role','content.relation','content.source_id','content.target_id'],'152-S1':['content.scope','content.conditions','content.local_status','uncertainty'],'152-P2':['content.question_id'],'152-P3':['content.conditions','content.proposition'],'152-R1':['content.proposition','content.discourse_role'],'152-R2':['content.proposition','content.relation'],'152-U1':['content.role','content.candidates','content.transmission_chain'],'152-U2':['content.proposition','uncertainty'],'152-U3':['content.relation','content.explicitness','content.proposition']}
consequences={'152-P1':'No remaining P1 correction requirement on this exact snapshot; retain original historical failure.', '152-S1':'Producer correction resolved only at exact new records. Reader original scope caveat remains; no automatic reader repair or producer defect transfer.', '152-P2':'Do not block acceptance solely for nullable question_id; existing answer edges establish relation. Optional direct position-table improvement.', '152-P3':'Do not infer unconditional applicability from empty conditions alone; read proposition and evidence. Structured condition extraction optional.', '152-R1':'Reader omitted semantic prayer unit; do not mark correctly extracted producer prayer defective.', '152-R2':'Reader omitted specified relation records; do not penalize producer for their absence in reader.', '152-U1':'Preserve raw names and attribution alternatives; no forced transmission chain or unsupported expansion.', '152-U2':'Preserve object/actor/textual alternatives; no silent harmonization.', '152-U3':'Interpretation is not temporal replacement or restriction of weekly song; retain stated relation caveat.'}
bindings=[];unresolved=[]
for f in cmp['findings']:
 fid=f['id'];records=[]
 for rid in f['affected_ids']:
  side='reader' if rid.startswith('t145.') else 'producer';rec=lookup.get((side,rid))
  if rec is None:unresolved.append(dict(finding=fid,id=rid,status='unmatched'));continue
  spans=[]
  for e in rec['evidence']:
   sr=source_byref[e['segment_id']] if side=='reader' else source_byid[e['segment_id']]
   assert sr['text'][e['start_char']:e['end_char']]==e['quote']
   spans.append(dict(e,ref=sr['ref'],native_segment_id=sr['id']))
  historic=baseids.get(rid) if side=='producer' else initialids.get(rid)
  records.append(dict(subject_type=side,job='bavli_tamid' if side=='producer' else 'bavli_tamid_continuation145',native_id=rid,record_canonical_sha256=objsha(rec),wrapper_convention='Complete original snapshot record including release_state/review_state/ml_eligible' if side=='producer' else 'Complete original reader record; no production wrapper fields injected',container_sha256=sha(P/'FINAL_SNAPSHOT.json') if side=='producer' else sha(R/'delegated145/reading_r2.json'),producer_snapshot_sha256=sha(P/'FINAL_SNAPSHOT.json'),binding_status='historical_superseded_not_active_restriction' if rec.get('release_state')=='superseded' else 'exact_bound',historical_record_canonical_sha256=objsha(historic) if historic else None,historical_container_sha256=sha(P/'BASE_SNAPSHOT.json') if side=='producer' else sha(R/'delegated145/reading.json'),source_spans=spans,fields_of_interest=fields[fid],field_applicability='Only fields present on this native record apply; omission findings are scoped to the identified layer/source, not fabricated absent records.',scope=f['refs']))
 resolution=next((x for x in e156['findings'] if x['prior']==fid),None)
 if resolution:
  for rid in resolution['ids']:
   rec=lookup[('producer',rid)];records.append(dict(subject_type='producer',job='bavli_tamid',native_id=rid,record_canonical_sha256=objsha(rec),wrapper_convention='Complete original snapshot record including release_state/review_state/ml_eligible',container_sha256=sha(P/'FINAL_SNAPSHOT.json'),producer_snapshot_sha256=sha(P/'FINAL_SNAPSHOT.json'),binding_status='exact_resolution_record',source_spans=[dict(e,ref=source_byid[e['segment_id']]['ref']) for e in rec['evidence']],scope=f['refs'],fields_of_interest=fields[fid]))
 review_evidence=[dict(subject_type='review_evidence',artifact=str(paths[0]),artifact_sha256=sha(paths[0]),native_id=fid,record_canonical_sha256=objsha(f),scope=f['refs'])]
 adjudication=next((x for x in add['adjudications'] if x['finding']==fid),None)
 if adjudication:review_evidence.append(dict(subject_type='review_evidence',artifact=str(paths[2]),artifact_sha256=sha(paths[2]),native_id=fid,record_canonical_sha256=objsha(adjudication)))
 if resolution:review_evidence.append(dict(subject_type='review_evidence',artifact=str(paths[3]),artifact_sha256=sha(paths[3]),native_id=fid,record_canonical_sha256=objsha(resolution)))
 bindings.append(dict(finding=fid,effective_status=states[fid],historical_initial_assessment=f['assessment'],historical_initial_action=f['required_action'],records=records,originating_review_evidence=review_evidence,adjudication_precedence='152 initial comparison < 152 additive adjudication for P2/P3 and exact quotations < 156 exact P1/S1 correction recheck, acknowledged158. Other findings unchanged.',task_consequence=consequences[fid],exposure='NONBLIND comparator and additive evidence binder; no fresh source reading or new semantic review',chronology='Initial reader preserved; source-only r2 preceded152 comparison; additive adjudication preceded correction156; root158 confirmed exact correction. This manifest derives existing evidence only.'))
save('EVIDENCE_MANIFEST.json',dict(artifact_kind='additive_exact_record_evidence_for_shared_integration_owner_not_overlay_schema_or_gate',tractate='Tamid',job='bavli_tamid',producer_snapshot_sha256=sha(P/'FINAL_SNAPSHOT.json'),canonicalization='SHA256 of UTF-8 (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(comma,colon)) + LF). Python JSON types preserved. Hash complete native record object; no fields removed/renamed/added. Same encoding convention as pinned runner. Container hashes use exact original file bytes.',input_files=inputs,bindings=bindings,unresolved_bindings=unresolved,omission_binding_limit='R1/R2 bind existing reader records/layer context; missing records have no native IDs or hashes and are never fabricated. S1 old producer records are explicitly superseded; resolution binds new IDs. No automatic mapping to unrelated producer IDs.',other_scope=[dict(tractate='Makkot',status='not_attempted',reason='Optional expansion declined; no direct149/139 evidence inspected by this Tamid binder.')],initial_reader_sha256=sha(R/'delegated145/reading.json'),effective_reader_sha256=sha(R/'delegated145/reading_r2.json'),new_coverage=0,fresh_reading=False,fullcontext_credit=0,full_admission=False,ml_eligible=False,human_certification=False))
assert all(sha(Path(p))==h for p,h in inputs.items())
save('RECEIPT.json',dict(status='EXACT_EVIDENCE_BOUND_NO_NEW_ADMISSION',findings=len(bindings),record_bindings=sum(len(x['records']) for x in bindings),unmatched_bindings=unresolved,superseded_historical_bindings=[x['native_id'] for f in bindings for x in f['records'] if x['binding_status']=='historical_superseded_not_active_restriction'],ambiguities_explicit=['Omission evidence has no missing-record ID; only existing contextual records are hashed.','U1/U2/U3 semantic uncertainties remain; exact binding does not resolve them.','No Makkot binding attempted.'],files=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(B.iterdir()) if p.is_file()],inputs_unchanged=True))
print(json.dumps(dict(receipt_sha256=sha(B/'RECEIPT.json'),manifest_sha256=sha(B/'EVIDENCE_MANIFEST.json'),record_bindings=sum(len(x['records']) for x in bindings),unmatched=unresolved)))
