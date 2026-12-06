import json,copy,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent
def read(n):return json.loads((O/n).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,x):
 b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();p=O/name
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 return sha(b)
p=read('selfaudit.additive.native.json');old=next(r for r in p['records'] if r['id']=='sa.e.reading.rule');new=copy.deepcopy(old);new['id']='sa.e.reading.rule.fix2';new['supersedes']=old['id'];new['content'].update(source_id='reading.both.c.sa1',target_id='reading.rav.c.sa1',relation='qualification',explicitness='source_explicit');new['links']=['reading.both.c.sa1','reading.rav.c.sa1'];new['uncertainty']=[]
cov=copy.deepcopy(p['coverage'])
for c in cov:
 if old['id'] in c['record_ids']:c['record_ids']=[new['id'] if id==old['id'] else id for id in c['record_ids']];c['rationale']+=' SA8 corrects a self-audit relation: compatibility answer qualifies Rav’s rule; the rule itself is not an answer to the alignment question.'
delta={k:copy.deepcopy(v) for k,v in p.items() if k not in ['records','coverage']};delta.update(records=[new],coverage=[c for c in cov if new['id'] in c['record_ids']])
save('selfaudit.second.native.json',delta)
final=copy.deepcopy(p);final['records']=[new if r['id']==old['id'] else r for r in final['records']];final['coverage']=cov
lineage={r['id']:r['supersedes'] for r in final['records'] if r.get('supersedes')}
for r in final['records']:r.pop('supersedes',None)
save('final.standalone.native.json',final)
save('final.lineage.json',dict(final_ids_to_superseded=lineage,chain=['initial.native.json','selfaudit.additive.native.json','selfaudit.second.native.json'],final='final.standalone.native.json',earlier_projection='final.active.native.json',note='Earlier projection preserved unchanged; final standalone strips only supersedes metadata, with lineage retained here and in the additive chain.'))
save('selfaudit.second.ledger.json',dict(id='SA8',ref='Bava Batra 15a:6',category='selfaudit_introduced_relation_error',initial_selfaudit_id=old['id'],corrected_id=new['id'],description='The first self-audit introduced a misleading answer edge from Rav’s reading rule to the alignment question. Corrected to a qualification edge from the compatibility answer to Rav’s rule. This semantic defect is preserved even though native mechanical validation had passed.',resolution='corrected_additively'))
save('exposure_log.json',dict(actual_start_utc='2026-12-06 18:34:19 UTC',completion_pre_manifest_utc='2026-12-06 18:41:10 UTC',role='/root/bb042_source_reader',exposures=['Clock-only probes on December 3 and December 6; no source or file read then.','Exact neutral job pinned by dispatch','Only its three common documents, original source schema, native runner, and original Wikisource Hebrew source','Own isolated output files only after authoring'],prohibited_exposures=[],handoff_prerequisite='Parent reports handoff fulfilled; this isolated reader did not open handoff.',fully_reviewed_core=read('source_scope.json')['core_refs'],fully_reviewed_context=['Bava Batra 15a:16'],incidental_display_only=read('source_scope.json')['incidental_display'],core_denominator=160,context_excluded_from_denominator=True,initial_frozen_before_selfaudit=True,initial_frozen_before_producer_comparison=True,producer_comparison='not performed',external_search='none; exact pinned original is sole semantic source',source_schema_note='Schema metadata was displayed; large output truncated. Only coordinate schema and pinned hashes used; no outside commentary read.',source_reread='All 20 core strings plus 15a:16 reread directly from original after initial freeze.'))
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation'];scope=read('source_scope.json');coreids={s['id'] for s in scope['segments'] if s['ref'] in scope['core_refs']}
matrix=[]
for l in layers:
 cells=[c for c in cov if c['layer']==l and c['segment_id'] in coreids]
 matrix.append(dict(layer=l,core_total=20,core_completed=len(cells),core_records_found=sum(c['extraction_result']=='records_found' for c in cells),core_zero_after_pass=sum(c['extraction_result']=='none_found_after_pass' for c in cells),active_record_count=sum(r['layer']==l for r in final['records'])))
save('QA_REPORT.json',dict(status='INDEPENDENT_SOURCE_ONLY_COMPLETE_NOT_ADMISSION',scope='Bava Batra 14b:8–15a:15; context 15a:16 only',cohort='prospective_exact_next20_not_probability_sample',core_segments=20,core_layer_cells=160,context_segments=1,context_layer_cells=8,layer_matrix=matrix,active_records=len(final['records']),structural_units=5,structural_unit_note='Observed editorial primary groups, not sample units; no accuracy estimate derived.',initial_records=479,selfaudit_events=8,semantic_corrections='SA1–SA8; preserved initial and both additive proposals',mechanical_failures=[],probability_review_cells=0,endpoint_review_cells=0,risk_sample_cells=0,task_eligible_counts=dict(ml=0,scholar_choice=0,certified_qa=0),review_state='AI provisional source-only reading',ml_eligible=False,publication=False,canonical_writes=False,comparison='none',limitations=['No producer-version verdict can be issued without authorized comparison.','Not human certification or tractate completion.','Unresolved abbreviated/alternative attribution, בדמע interpretation, יחיד reading meaning and anonymous dialogue attribution retained.','Final local name/city objection unanswered; later Job-date discussion not fully reviewed.'],reproduce='python verify_only.py (read-only; exact source/common docs/native validator required)',final_artifact='final.standalone.native.json'))
print(json.dumps(dict(final_sha256=sha((O/'final.standalone.native.json').read_bytes()),second_additive_sha256=sha((O/'selfaudit.second.native.json').read_bytes()),records=len(final['records'])),indent=2))
