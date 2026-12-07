import json,sys,shutil
from pathlib import Path
out=Path('F:/Sefaria_QA/resume_20261206/wave_queues/Arakhin/block_01/returned_artifacts/producer_v2')
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_integration_release_v2_1_1');import admission211 as gate
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');pins=r.read(out/'PINS.json');base=r.current(job);j,src=r.load(job);cand=r.read(out/'CANDIDATE.json');prop=r.read(out/'INITIAL_PROPOSAL.json')
before={n:r.sha((job/n).read_bytes()) for n in ['CURRENT.json','OWNER.json']}
assert r.sha(r.encoded(base))==pins['base_snapshot_sha256'];assert r.sha((out/'CANDIDATE.json').read_bytes())==pins['candidate_sha256']
def save(name,obj):r.immutable(out/name,r.encoded(obj));return {'path':name,'sha256':r.sha((out/name).read_bytes())}
det=out/'detached_job';det.mkdir(exist_ok=True)
for n in ['JOB.json','OWNER.json','source_manifest.json','source_inventory.json']:r.immutable(det/n,(job/n).read_bytes())
for h in base['proposals']:r.immutable(det/'proposals'/f'{h}.json',(job/'proposals'/f'{h}.json').read_bytes())
r.immutable(det/'proposals'/f"{pins['proposal_sha256']}.json",(out/'INITIAL_PROPOSAL.json').read_bytes())
r.immutable(det/'snapshots'/f"{pins['candidate_sha256']}.json",(out/'CANDIDATE.json').read_bytes());r.immutable(det/'CURRENT.json',r.encoded({'snapshot_sha256':pins['candidate_sha256']}))
replay=r.replay(det);save('DETACHED_REPLAY.json',replay);export=r.export(det,out/'exports')
pre=gate.check_prerequisites(cand['coverage'],src);assert pre['pass'];assert len(pre['completed_intersection'])==230;save('PREREQUISITES.json',pre)
old={x['id']:x for x in base['records']};new={x['id']:x for x in cand['records']};repairs=[k for k in old if 'repair20261130' in k];assert len(repairs)==15
for k in repairs:assert r.encoded(old[k])==r.encoded(new[k])
observations=r.read(out/'PRODUCER_SOURCE_OBSERVATIONS.json');om={x['segment_id']:x for x in observations['core_observations']};cells=[]
for cell in cand['coverage']:
 sid=cell['segment_id'];layer=cell['layer']
 if sid not in om:continue
 note=om[sid];text=src[sid]['text'];assert text==note['evidence']['quote']
 scoped={k:gate.digest(v) for k,v in new.items() if any(e['segment_id']==sid for e in v['evidence'])}
 cited={k:scoped[k] for k in cell.get('record_ids',[]) if k in scoped}
 assessment=note['layers'][layer]
 if layer=='utterances':assessment+=' '+note['layers']['structure']+' '+note['layers']['attributions']
 item=dict(kind='source_pass_observation',snapshot_sha256=pins['candidate_sha256'],proposal_sha256=pins['proposal_sha256'],coverage_cell_sha256=gate.digest(cell),source_sha256=j['source_sha256'],segment_id=sid,layer=layer,observer_id='/root/arakhin_block01_producer',observed_features=[assessment],limitations='Producer source assessment; independent comparison pending. Represented source uncertainty and rejected hypotheses remain in exact records. This is not admission or scholarly certification.',quote=text,start=0,end=len(text),observations=[dict(observation_id=f"ar.e3.b012.obs.{note['ordinal']}.{layer}",source_spans=[dict(segment_id=sid,start=0,end=len(text),quote=text)],feature_kind={'structure':'structure','attributions':'attribution','questions':'question','edges':'reasoning'}.get(layer,'other_explicit_source_feature'),assessment=assessment,disposition='represented' if cited else 'not_applicable_to_layer',record_hashes=cited,finding_ids=[])],pass_disposition='complete_no_additional_omission')
 if layer=='reconciliation':item.update(checked_layers=list(gate.LAYERS[:-1]),checked_record_hashes=scoped)
 ref=save(f"observations/{note['ordinal']}_{layer}.json",item);cells.append(dict(segment_id=sid,layer=layer,source_pass_evidence=ref))
assert len(cells)==160
obsref=save('OBSERVATIONS.json',dict(kind='producer_source_pass_observations_bundle',snapshot_sha256=pins['candidate_sha256'],proposal_sha256=pins['proposal_sha256'],source_sha256=j['source_sha256'],cells=cells,independent_review=False,core_admitted=False,scope='20 new cores only; legacy cells outside scope',prior_source_notes_sha256=r.sha((out/'PRODUCER_SOURCE_OBSERVATIONS.json').read_bytes())))
assert before=={n:r.sha((job/n).read_bytes()) for n in before}
receipt=dict(kind='detached_candidate_verification',proposal_sha256=pins['proposal_sha256'],candidate_sha256=pins['candidate_sha256'],observations=obsref,replay_pass=replay['replay_pass'],prerequisites_pass=pre['pass'],candidate_completed_by_layer=replay['completed_by_layer'],canonical_completed_by_layer=r.report(base,src)['completed_by_layer'],preserved_repair_record_ids=repairs,new_cores=20,new_observation_cells=160,canonical_submission=False,canonical_files_sha256=before,independent_comparison='pending',core_admitted=False,ml_eligible=False,next_ref='Arakhin 7b:18',owner=pins['owner'])
save('VERIFICATION_RECEIPT.json',receipt)
print(json.dumps(receipt,ensure_ascii=False))

export_b=r.export(det,out/'exports_b')
afiles={str(x.relative_to(out/'exports')):r.sha(x.read_bytes()) for x in (out/'exports').rglob('*') if x.is_file()}
bfiles={str(x.relative_to(out/'exports_b')):r.sha(x.read_bytes()) for x in (out/'exports_b').rglob('*') if x.is_file()}
assert afiles==bfiles
save('DETERMINISTIC_EXPORTS.json',dict(pass_result=True,files=afiles,canonical_mutation=False))
import datetime
files=[dict(path=x.relative_to(out).as_posix(),sha256=r.sha(x.read_bytes())) for x in sorted(out.rglob('*')) if x.is_file() and x.name not in ['MANIFEST.json','FREEZE_MANIFEST.json']]
save('MANIFEST.json',dict(kind='detached_producer_manifest',files=files,proposal_sha256=pins['proposal_sha256'],candidate_sha256=pins['candidate_sha256'],new_core_count=20,new_cells=160,independent_review_seen=False,canonical_submission=False,admission=False,ml_eligible=False))
save('FREEZE_MANIFEST.json',dict(kind='producer_freeze',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),manifest_sha256=r.sha((out/'MANIFEST.json').read_bytes()),proposal_sha256=pins['proposal_sha256'],candidate_sha256=pins['candidate_sha256'],role='/root/arakhin_block01_producer',independent_reading_seen=False,core_count=20,typed_cells=160,canonical_submission=False,resource_telemetry='Unknown; visible agent path only'))
print('FREEZE',r.sha((out/'FREEZE_MANIFEST.json').read_bytes()))
