"""Detached serializer. No canonical mutation; --verify-only performs no writes."""
import sys,json,collections,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=next(p for p in D.parents if (p/'research/bavli_production_v1/runner.py').exists())
spec=importlib.util.spec_from_file_location('pinned_runner',ROOT/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
LANE=D.parent.parent
AUTH=r.read(D/'AUTHORIZATION044.json'); assert r.sha((D/'AUTHORIZATION044.json').read_bytes())=='faf1d156e559bdc8b8bd5b3cc65d21329058e43ce0b9c48f8a69d730f5d9590f'
READY=r.read(Path(AUTH['readiness']['path']))
assert r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())==READY['contract_sha256']
for path,h in READY['actual_production_files'].items():assert r.sha((ROOT/path).read_bytes())==h,path
for k in ['source','original_schema']:assert r.sha(Path(READY[k]['path']).read_bytes())==READY[k]['sha256']
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
meta,ss=r.load(JOB);base=r.read(JOB/'snapshots'/(AUTH['base_snapshot_sha256']+'.json'))
assert r.sha(r.encoded(base))==AUTH['base_snapshot_sha256']; assert r.read(JOB/'OWNER.json')==AUTH['owner'];assert len(base['proposals'])==43
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==AUTH['base_snapshot_sha256']
assert set(r.report(base,ss)['completed_by_layer'].values())=={377}
for c0 in AUTH['core_coordinates']:assert all(ss[c0['id']][k]==c0[k] for k in c0)
for key in ['readiness','neutral_job','capacity','verification']:
 x=AUTH[key];assert r.sha(Path(x['path']).read_bytes())==x['sha256']
for x in r.read(Path(AUTH['neutral_job']['path']))['common_documents']:assert r.sha(Path(x['path']).read_bytes())==x['sha256']
refs={s['ref'].removeprefix('Bava Batra '):s for s in ss.values()}
rows=[];notes={};zeros={}
def ev(ref,quote=None):
 t=refs[ref]['text'];quote=t if quote is None else quote;assert t.count(quote)==1,(ref,quote);a=t.index(quote)
 return dict(segment_id=refs[ref]['id'],start_char=a,end_char=a+len(quote),quote=quote)
def add(key,layer,content,evidence,links=(),uncertainty=(),origin='source_paraphrase'):
 rid='bb.d044.'+key;rows.append(dict(id=rid,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(uncertainty),origin=origin));return rid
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
   ids=[x['id'] for x in base['records']+rows if x.get('release_state','valid')=='valid' and (x['layer']==layer or layer=='reconciliation') and any(z['segment_id']==sid for z in x['evidence'])]
   rationale=notes[ref] if layer=='reconciliation' else (notes[ref]+' Explicit '+layer+' inventory retained.' if ids else zeros[(ref,layer)])
   cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 tails=base['open_tails']+[x['id'] for x in rows if x['layer']=='structure' and x['content']['boundary']!='closed']
 p=dict(schema_version=r.VERSION,tractate='Bava Batra',owner=AUTH['owner']['owner'],epoch=3,source_sha256=meta['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/bb044_writer',model_id=None),records=rows,coverage=cov,open_tails=tails)
 if '--verify-only' not in sys.argv:r.immutable(D/('ATTEMPT_'+r.sha(r.encoded(p))+'.json'),r.encoded(p))
 candidate=r.validate_apply(base,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph]
 active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
 # Check typed dependencies across the entire active graph, preserving any historical scope-format exceptions explicitly.
 exceptions=[]
 for x in active.values():
  z=x['content'];deps=list(x['links'])
  if x['layer']=='attributions':
   if z['scope'] in active:
    if active[z['scope']]['layer']!='utterances':
     assert not x['id'].startswith('bb.d044.'),(x['id'],'new scope type')
     exceptions.append(dict(id=x['id'],kind='inherited_nonutterance_scope',scope=z['scope'],target_layer=active[z['scope']]['layer']))
    if z['scope'] not in x['links']:exceptions.append(dict(id=x['id'],kind='historical_scope_not_link',scope=z['scope']))
    deps.append(z['scope'])
   else:
    assert not x['id'].startswith('bb.d044.'),(x['id'],'new prose scope forbidden')
    exceptions.append(dict(id=x['id'],kind='inherited_prose_scope',scope=z['scope']))
  if x['layer']=='positions':
   assert active[z['claim_id']]['layer']=='claims';deps.append(z['claim_id'])
   if z['question_id']:assert active[z['question_id']]['layer']=='questions';deps.append(z['question_id'])
  if x['layer']=='edges':
   deps += [z['source_id'],z['target_id']]
   pair=[active[z[k]]['layer'] for k in ['source_id','target_id']]
   assert pair==['structure','structure'] if z['relation']=='continuation' else all(k in ['claims','utterances','questions','positions'] for k in pair)
  assert all(k in active for k in deps),(x['id'],'active dependency')
  if x['id'].startswith('bb.d044.'):
   assert all(k in x['links'] for k in deps),(x['id'],'typed link absent')
   if x['layer']=='attributions' and z['surface']:assert any(z['surface'] in a['quote'] for a in x['evidence'])
 for cell in cov:
  expected={x['id'] for x in active.values() if (x['layer']==cell['layer'] or cell['layer']=='reconciliation') and any(z['segment_id']==cell['segment_id'] for z in x['evidence'])}
  assert set(cell['record_ids'])==expected,(ss[cell['segment_id']]['ref'],cell['layer'],expected-set(cell['record_ids']))
 report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={397};assert set(report['next_unprocessed_by_layer'].values())=={'Bava Batra 16a:2'}
 replay=r.empty()
 for h in base['proposals']:
  raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h;old=replay['proposals'];replay=r.validate_apply(replay,json.loads(raw),ss,meta);replay['proposals']=old+[h]
 assert r.encoded(replay)==r.encoded(base)
 replay=r.validate_apply(replay,p,ss,meta);replay['proposals']=base['proposals']+[ph];assert r.encoded(replay)==r.encoded(candidate)
 inherited_paths=[D.parent/'detached_20261206_042/QUALIFICATIONS_043.json',D.parent/'detached_20261206_042/INHERITED_QUALIFICATIONS.json',D.parent/'detached_20261206_042/SCOPE_AUDIT_CLARIFICATION.json']
 inherited=dict(bindings=[dict(path=str(x),sha256=r.sha(x.read_bytes())) for x in inherited_paths],qualifications=r.read(inherited_paths[0]),canonical_base_sha256=AUTH['base_snapshot_sha256'],limits='Preserve F01-F08/SA8, P01/P02/P03, original failures and bounded repair histories; 419 historical prose scopes and valid claim scope are not new strict utterance scope. No all-history semantic or all-pairs graph completeness certification.')
 context=dict(fully_reviewed=['Bava Batra 15a:11-15','Bava Batra 16a:2-13'],incidental_display=['Bava Batra 16a:14-21'],no_extra_credit=True,boundaries='15a:16 continues earlier parable argument, ends with unanswered name/place challenge. Chronology through15b:8 resumes15a:11-14.15b:9-11 related homilies.15b:12 begins Job narrative exegesis;16a:1 completes15b:17 statement but larger narrative continues16a:2 onward. Open left continuations and open right narrative retained, not declarations of settled historical truth.')
 unresolved=['Dialogue turn attribution in15a:16 inherited as qualified inference; no final historicity consensus.', 'Rabbi Eleazar amora15a:17 distinguished from tannaitic Rabbi Eleazar15b:5; no forced biographical identification beyond source context.', 'Anonymous prooftexts and replies not automatically assigned to preceding sage; embedded biblical speakers typed separately.', 'יש אומרים chronology permits gentile Job but does not assert he was gentile; all other cited tannaim imply Israelite Job under Moses-premise argument.', 'Aggadic narrative and scriptural quotations are source claims, not historically verified events or scholar-choice examples.', 'Inherited F01-F08/SA8 and prose-scope qualifications retained; question alternatives partial and graph not certified all-pairs complete.']
 starts=r.read(D/'ACTUAL_STARTS.json');assert r.sha((D/'ACTUAL_STARTS.json').read_bytes())=='203b27837c4a45ecdaa63c194b8ead619d022bb96d6b82ee1488e115903bc146'
 receipt=dict(status='DETACHED_FROZEN_NOT_PROMOTED',actual_start_utc='2026-12-06 19:27:48 UTC',agent='/root/bb044_writer',authorization_sha256=r.sha((D/'AUTHORIZATION044.json').read_bytes()),base_snapshot_sha256=AUTH['base_snapshot_sha256'],proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),core_count=20,core_cells=160,record_counts=dict(collections.Counter(x['layer'] for x in rows)),zero_cells=[dict(ref=ss[x['segment_id']]['ref'],layer=x['layer'],rationale=x['rationale']) for x in cov if not x['record_ids']],native_full_chain_replay=dict(prior_proposals=43,plus_candidate=1,exact_bytes=True),context=context,actual_pair_start_receipt=starts,unresolved=unresolved,report=report,canonical_writes=0,admission=False,ml_eligible=False,promotion_authorized=False)
 audit=dict(checks=['Native JSON Schema and all exact original codepoint spans across43+candidate','Exact primary partitions for completed source and all active open tails','All active typed position/question/edge FKs, attribution scopes with explicit inherited exceptions','All active link dependencies valid; new typed FKs included in links','All160 new cells bidirectional active-record evidence closure','No additional context coverage;397 per pass and next16a:2','Hash-pinned source/schema/production/contract/base and exact authority','Full43+candidate pure native replay exact bytes'],inherited_scope_exceptions=exceptions,new_scope_exceptions=0,limits='Validation is structural and reproducible, not all-history semantic or all-pairs argument completeness certification.')
 payloads={'PROPOSAL_044.json':r.encoded(p),'DETACHED_SNAPSHOT_044.json':r.encoded(candidate),'RECEIPT_044.json':r.encoded(receipt),'INHERITED_QUALIFICATIONS.json':r.encoded(inherited),'VALIDATION_044.json':r.encoded(audit),'COVERAGE_160.json':r.encoded(cov),'SOURCE_OMISSION_REREAD.json':r.encoded(dict(notes=notes,zero_rationales=[dict(ref=a,layer=b,rationale=v) for (a,b),v in zeros.items()],context=context))}
 if '--verify-only' in sys.argv:
  for name,b in payloads.items():assert (D/name).read_bytes()==b,name
  for name,h in r.read(D/'FREEZE_044.json')['files'].items():assert r.sha((D/name).read_bytes())==h,name
  print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',proposal_sha256=ph,candidate_sha256=receipt['candidate_snapshot_sha256'],full_native_replay='43+1',cells=160,exceptions=len(exceptions))));return
 for name,b in payloads.items():r.immutable(D/name,b)
 files={name:r.sha((D/name).read_bytes()) for name in list(payloads)+['author_044.py','helper_044.py','AUTHORIZATION044.json','ACTUAL_STARTS.json']}
 for fp in D.glob('ATTEMPT*'):files[fp.name]=r.sha(fp.read_bytes())
 for fp in D.glob('PREFREEZE*'):files[fp.name]=r.sha(fp.read_bytes())
 r.immutable(D/'FREEZE_044.json',r.encoded(dict(files=files,source_sha256=meta['source_sha256'],contract_sha256=READY['contract_sha256'],production_commit=READY['production_commit'],agent='/root/bb044_writer',independent_review_pending=True)))
 print(json.dumps(dict(status=receipt['status'],proposal_sha256=ph,candidate_sha256=receipt['candidate_snapshot_sha256'],record_counts=receipt['record_counts'],cells=160)))
