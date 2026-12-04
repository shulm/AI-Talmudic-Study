"""Detached serializer. No canonical mutation; --verify-only performs no writes."""
import sys,json,collections,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=next(p for p in D.parents if (p/'research/bavli_production_v1/runner.py').exists())
spec=importlib.util.spec_from_file_location('pinned_runner',ROOT/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
LANE=D.parent.parent
AUTH=r.read(D/'AUTHORIZATION_035.json'); assert r.sha((D/'AUTHORIZATION_035.json').read_bytes())=='7c538bba91d03751fd098ca283c6af95a4cc713dab48af5ef446eebd04371107'
READY=r.read(LANE/'audit/BB_NEXT20_READINESS_20261203_030/READINESS.json')
assert r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())==READY['contract_sha256']
for path,h in READY['actual_production_files'].items():assert r.sha((ROOT/path).read_bytes())==h,path
for k in ['source','original_schema']:assert r.sha(Path(READY[k]['path']).read_bytes())==READY[k]['sha256']
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
meta,ss=r.load(JOB);base=r.read(JOB/'snapshots'/(AUTH['base_snapshot_sha256']+'.json'))
assert r.sha(r.encoded(base))==AUTH['base_snapshot_sha256']; assert r.read(JOB/'OWNER.json')==AUTH['owner'];assert len(base['proposals'])==39
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==AUTH['base_snapshot_sha256']
assert set(r.report(base,ss)['completed_by_layer'].values())=={337}
for c0 in AUTH['core_coordinates']:assert all(ss[c0['id']][k]==c0[k] for k in c0)
refs={s['ref'].removeprefix('Bava Batra '):s for s in ss.values()}
rows=[];notes={};zeros={}
def ev(ref,quote=None):
 t=refs[ref]['text'];quote=t if quote is None else quote;assert t.count(quote)==1,(ref,quote);a=t.index(quote)
 return dict(segment_id=refs[ref]['id'],start_char=a,end_char=a+len(quote),quote=quote)
def add(key,layer,content,evidence,links=(),uncertainty=(),origin='source_paraphrase'):
 rid='bb.d040.'+key;rows.append(dict(id=rid,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(uncertainty),origin=origin));return rid
def attr(key,u,surface,candidates,role,anchor,chain=(),uncertainty=()):
 assert not surface or any(surface in z['quote'] for z in anchor),(key,surface)
 return add(key,'attributions',dict(surface=surface,role=role,candidates=list(candidates),scope=u,transmission_chain=list(chain)),anchor,[u],uncertainty)
def speech(key,ref,quote,who='',surface='',anchor=None,role='speaker',act='assertion',composite=False,uncertainty=()):
 evidence=[ev(ref,quote)];u=add(key+'.u','utterances',dict(textual_voice=who or 'anonymous discussion',discourse_role=act,composition='composite' if composite else 'atomic'),evidence,uncertainty=uncertainty)
 ae=evidence+[z for z in (anchor or []) if z not in evidence]
 attr(key+'.a',u,surface,[who] if who else [],role if who else 'anonymous',ae,uncertainty=uncertainty);return u
def c(key,ref,quote,text,who='',surface='',anchor=None,mode='asserted',conditions=(),scope='Local source statement; no later halakhic ruling inferred',role='speaker',composite=False,uncertainty=(),question=None,holder=None):
 u=speech(key,ref,quote,who,surface,anchor,role,mode,composite,uncertainty);evidence=[ev(ref,quote)]
 cid=add(key+'.c','claims',dict(proposition=text,conditions=list(conditions),scope=scope,assertion_mode=mode),evidence,[u],uncertainty)
 add(key+'.p','positions',dict(holder_candidates=([who] if who else []) if holder is None else holder,claim_id=cid,question_id=question,conditions=list(conditions),local_status=mode+'; '+scope),evidence,[cid]+([question] if question else []),uncertainty);return cid
def q(key,ref,quote,text,who='',surface='',anchor=None,conditions=(),status='partial',uncertainty=()):
 u=speech(key,ref,quote,who,surface,anchor,act='explicit question',uncertainty=uncertainty)
 return add(key+'.q','questions',dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status=status),[ev(ref,quote)],[u],uncertainty)
def e(key,a,b,rel,ref,quote=None,editorial=False,extra=()):
 return add(key,'edges',dict(source_id=a,target_id=b,relation=rel,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[ev(ref,quote)]+list(extra),[a,b],origin='editorial_inference' if editorial else 'source_paraphrase')
def structure(key,rs,title,boundary='closed'):
 return add(key,'structure',dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),[ev(x) for x in rs],origin='editorial_inference')
def finish():
 core=[x['id'] for x in AUTH['core_coordinates']];cov=[]
 for sid in core:
  ref=ss[sid]['ref'].removeprefix('Bava Batra ');assert ref in notes
  for layer in r.LAYERS:
   ids=[x['id'] for x in rows if (x['layer']==layer or layer=='reconciliation') and any(z['segment_id']==sid for z in x['evidence'])]
   rationale=notes[ref] if layer=='reconciliation' else (notes[ref]+' Explicit layer inventory retained.' if ids else zeros[(ref,layer)])
   cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 tails=base['open_tails']+[x['id'] for x in rows if x['layer']=='structure' and x['content']['boundary']!='closed']
 p=dict(schema_version=r.VERSION,tractate='Bava Batra',owner=AUTH['owner']['owner'],epoch=3,source_sha256=meta['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/bb040_writer',model_id=None),records=rows,coverage=cov,open_tails=tails)
 # Immutable attempt is retained even if subsequent native validation fails.
 if '--verify-only' not in sys.argv:r.immutable(D/('ATTEMPT_'+r.sha(r.encoded(p))+'.json'),r.encoded(p))
 candidate=r.validate_apply(base,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph]
 active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
 for x in rows:
  z=x['content']
  if x['layer']=='attributions':assert active[z['scope']]['layer']=='utterances' and z['scope'] in x['links']
  if x['layer']=='positions':assert active[z['claim_id']]['layer']=='claims' and z['claim_id'] in x['links'];assert z['question_id'] is None or active[z['question_id']]['layer']=='questions'
  if x['layer']=='edges':assert all(z[k] in x['links'] for k in ['source_id','target_id'])
 for cell in cov:
  expected={x['id'] for x in active.values() if (x['layer']==cell['layer'] or cell['layer']=='reconciliation') and any(z['segment_id']==cell['segment_id'] for z in x['evidence'])};assert set(cell['record_ids'])==expected,(cell,expected-set(cell['record_ids']))
 report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={357};assert set(report['next_unprocessed_by_layer'].values())=={'Bava Batra 14b:8'}
 # Native full-chain replay uses pure validate_apply, avoiding replay()'s lock-file mutation.
 replay=r.empty()
 for h in base['proposals']:
  raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h;old=replay['proposals'];replay=r.validate_apply(replay,json.loads(raw),ss,meta);replay['proposals']=old+[h]
 assert r.encoded(replay)==r.encoded(base)
 replay=r.validate_apply(replay,p,ss,meta);replay['proposals']=base['proposals']+[ph];assert r.encoded(replay)==r.encoded(candidate)
 inherited_paths=[D.parent/'detached_20261203_037/INHERITED_QUALIFICATIONS.json',LANE/'audit/BB_COMPARISON_INTAKE408_20261203_019/audit.json',LANE/'audit/BB_REPAIR_INTAKE415_20261203_026/audit.json',LANE/'audit/BB_ACTUAL423_20261203_031/VERDICT_FINAL.json']
 inherited=dict(bindings=[dict(path=str(x),sha256=r.sha(x.read_bytes())) for x in inherited_paths],qualification='Preserve original408 REWORK,038 N03801,039 correction; reader R01-R04,shared S01,reader-side S02,G01/G02, historical prose-scope and incomplete pairwise/full-snapshot semantic limits. No independent-review inheritance, admission or ML eligibility.',canonical_base_sha256=AUTH['base_snapshot_sha256'])
 receipt=dict(status='DETACHED_FROZEN_NOT_PROMOTED',actual_start_utc='2026-12-03 20:38:53 UTC',agent='/root/bb040_writer',authorization_sha256=r.sha((D/'AUTHORIZATION_035.json').read_bytes()),base_snapshot_sha256=AUTH['base_snapshot_sha256'],proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),core_count=20,core_cells=160,record_counts=dict(collections.Counter(x['layer'] for x in rows)),zero_cells=[dict(ref=ss[x['segment_id']]['ref'],layer=x['layer'],rationale=x['rationale']) for x in cov if not x['record_ids']],native_full_chain_replay=dict(prior_proposals=39,plus_candidate=1,exact_bytes=True),checks=['pinned actual production/source/schema/protocol','native JSON Schema and all exact original spans','all primary partitions and exact open-tail inventory','new typed attribution scopes and links','all position/question and edge FKs and links','active dependency closure','all160 cells bidirectional evidence coverage','context excluded from new coverage','full39+candidate native pure replay'],context=dict(fully_reviewed=['Bava Batra 13b:9-14a:2','Bava Batra 14b:8'],incidental_display=['Bava Batra 13b:1-8','Bava Batra 14b:9-15a:17'],no_extra_credit=True,reused_records=['bb.d037.rollq.q','bb.d037.contr.c','bb.d037.layout'],boundaries='Margin discussion closes14a:4; dimensions/narratives14a:5-7; ark proof14a:8-14b:7 closes before fresh baraita14b:8. Old open fragment retained with forward continuation edge, not silently revised.'),unresolved=['Rebbi explicitly does not know parchment measure; no inferred number.','Rav Hamnuna and Rabbi Zeira offer possibilities, not established event correction.','Anonymous dialectic reconstructs Rabbi Meir/Rabbi Yehuda proof allocation; distinguish it from direct utterances.','Original inherited open structures retained; no whole-tractate closure or admission.'],report=report,canonical_writes=0,admission=False,ml_eligible=False,promotion_authorized=False)
 payloads={'PROPOSAL_040.json':r.encoded(p),'DETACHED_SNAPSHOT_040.json':r.encoded(candidate),'RECEIPT_040.json':r.encoded(receipt),'INHERITED_QUALIFICATIONS.json':r.encoded(inherited)}
 if '--verify-only' in sys.argv:
  for name,b in payloads.items():assert (D/name).read_bytes()==b,name
  for name,h in r.read(D/'FREEZE_040.json')['files'].items():assert r.sha((D/name).read_bytes())==h,name
  print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',proposal_sha256=ph,candidate_sha256=receipt['candidate_snapshot_sha256'],full_native_replay='39+1',cells=160)));return
 for name,b in payloads.items():r.immutable(D/name,b)
 files={name:r.sha((D/name).read_bytes()) for name in list(payloads)+['author_040.py','helper_040.py','AUTHORIZATION_035.json']}
 r.immutable(D/'FREEZE_040.json',r.encoded(dict(files=files,source_sha256=meta['source_sha256'],contract_sha256=READY['contract_sha256'],production_commit=READY['production_commit'],agent='/root/bb040_writer',independent_review_pending=True)))
 print(json.dumps(dict(status=receipt['status'],proposal_sha256=ph,candidate_sha256=receipt['candidate_snapshot_sha256'],record_counts=receipt['record_counts'],cells=160)))
