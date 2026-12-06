"""Detached serialization only; semantic content explicitly authored separately."""
import sys,importlib.util,json,collections
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=next(p for p in D.parents if (p/'research/bavli_production_v1/runner.py').exists())
spec=importlib.util.spec_from_file_location('pinned_runner',ROOT/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
AUTH=r.read(D/'AUTHORIZATION_021.json')
assert r.sha((D/'AUTHORIZATION_021.json').read_bytes())=='e1cb3a3dfe4afb5c1c4c35a8bd48b3188e6fc3380601be165096c34e03c573c9'
contract=r.read(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')
assert r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())==AUTH['contract_sha256']
for path,h in contract['production_files'].items():assert r.sha((ROOT/path).read_bytes())==h,path
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
meta,ss=r.load(JOB);base=r.current(JOB)
assert r.sha(r.encoded(base))==AUTH['base_snapshot_sha256'];assert r.read(JOB/'OWNER.json')==AUTH['owner']
refs={x['ref'].removeprefix('Bava Batra '):x for x in ss.values()}
for c in AUTH['core_coordinates']:assert all(ss[c['id']][k]==c[k] for k in c)
rows=[];notes={};zeros={}
def ev(ref,quote=None):
 s=refs[ref];t=s['text'];quote=t if quote is None else quote;assert t.count(quote)==1,(ref,quote);a=t.index(quote)
 return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
def add(key,layer,content,evidence,links=(),uncertainty=(),origin='source_paraphrase'):
 rid='bb.d037.'+key;rows.append(dict(id=rid,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(uncertainty),origin=origin));return rid
def speech(key,ref,quote,who='',role='speaker',chain=(),act='assertion',composite=False):
 evidence=[ev(ref,quote)];u=add(key+'.u','utterances',dict(textual_voice=who or 'anonymous discussion',discourse_role=act,composition='composite' if composite else 'atomic'),evidence)
 ae=evidence if not who else evidence+[ev(ref)] if quote!=refs[ref]['text'] else evidence
 add(key+'.a','attributions',dict(surface=who,role=role if who else 'anonymous',candidates=[who] if who else [],scope=u,transmission_chain=list(chain)),ae,[u]);return u
def c(key,ref,quote,text,who='',mode='asserted',conditions=(),scope='Local source formulation; no later halakhic ruling inferred',role='speaker',chain=(),composite=False,uncertainty=()):
 u=speech(key,ref,quote,who,role,chain,mode,composite);e=[ev(ref,quote)]
 cid=add(key+'.c','claims',dict(proposition=text,conditions=list(conditions),scope=scope,assertion_mode=mode),e,[u],uncertainty)
 add(key+'.p','positions',dict(holder_candidates=[who] if who else [],claim_id=cid,question_id=None,conditions=list(conditions),local_status=mode+'; '+scope),e,[cid],uncertainty);return cid
def q(key,ref,quote,text,who='',conditions=()):
 u=speech(key,ref,quote,who,act='explicit question');return add(key+'.q','questions',dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status='partial'),[ev(ref,quote)],[u],['Actual local reply only; no exhaustive choice set or eligibility implied.'])
def e(key,a,b,rel,ref,quote=None,editorial=False):return add(key,'edges',dict(source_id=a,target_id=b,relation=rel,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[ev(ref,quote)],[a,b],origin='editorial_inference' if editorial else 'source_paraphrase')
def structure(key,rs,title,boundary='closed'):
 return add(key,'structure',dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),[ev(x) for x in rs],origin='editorial_inference')
def finish():
 core=[x['id'] for x in AUTH['core_coordinates']];cov=[]
 for sid in core:
  ref=ss[sid]['ref'].removeprefix('Bava Batra ');assert ref in notes
  for layer in r.LAYERS:
   ids=[x['id'] for x in rows if (x['layer']==layer or layer=='reconciliation') and any(v['segment_id']==sid for v in x['evidence'])]
   if layer=='reconciliation':rationale=notes[ref]
   elif not ids:rationale=zeros[(ref,layer)]
   else:rationale=notes[ref]+' Layer-specific retained evidence: '+', '.join(ids)
   cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 tails=base['open_tails']+[x['id'] for x in rows if x['layer']=='structure' and x['content']['boundary']!='closed']
 p=dict(schema_version=r.VERSION,tractate='Bava Batra',owner=AUTH['owner']['owner'],epoch=3,source_sha256=meta['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/bb_capacity_writer_20261203',model_id=None),records=rows,coverage=cov,open_tails=tails)
 candidate=r.validate_apply(base,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph]
 active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
 for x in rows:
  if x['layer']=='attributions':assert active[x['content']['scope']]['layer']=='utterances' and x['content']['scope'] in x['links']
  if x['layer']=='positions':assert x['content']['claim_id'] in x['links']
  if x['layer']=='edges':assert all(x['content'][k] in x['links'] for k in ['source_id','target_id'])
 for z in cov:
  expected={x['id'] for x in rows if (x['layer']==z['layer'] or z['layer']=='reconciliation') and any(t['segment_id']==z['segment_id'] for t in x['evidence'])};assert set(z['record_ids'])==expected
 report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={337};assert set(report['next_unprocessed_by_layer'].values())=={'Bava Batra 14a:3'}
 receipt=dict(status='DETACHED_FROZEN_NOT_PROMOTED',authorization_sha256=r.sha((D/'AUTHORIZATION_021.json').read_bytes()),base_snapshot_sha256=AUTH['base_snapshot_sha256'],proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),new_core_count=20,new_cells=160,record_counts=dict(collections.Counter(x['layer'] for x in rows)),validation='Native JSON Schema, validate_apply exact quotes/primary partitions/open tails, typed attribution scopes, dependency closure and bidirectional coverage passed',context_read='12b:1–14b:12; extra context has no coverage credit',open_tails=tails,unresolved=['Book-margin objection at14a:2 receives distinct answers14a:3–4 outside core; not terminally unresolved.','Rejected attribution inference from Shmuel, rejected reconstructed baraita and parenthesized wording preserved.','All inherited review and qualification restrictions preserved; independent reader pending.'],promotion_authorized=False,admission=False,ml_eligible=False,report=report)
 payloads={'PROPOSAL_037.json':r.encoded(p),'DETACHED_SNAPSHOT_037.json':r.encoded(candidate),'RECEIPT_037.json':r.encoded(receipt)}
 if '--verify-only' in sys.argv:
  for name,b in payloads.items():assert (D/name).read_bytes()==b,name
  freeze=r.read(D/'FREEZE_037.json')
  for name,h in freeze['files'].items():assert r.sha((D/name).read_bytes())==h,name
  print('VERIFY_ONLY_PASS',json.dumps(receipt,ensure_ascii=False));return
 for name,b in payloads.items():r.immutable(D/name,b)
 files={name:r.sha((D/name).read_bytes()) for name in list(payloads)+['author_037.py','helper_037.py','AUTHORIZATION_021.json']}
 r.immutable(D/'FREEZE_037.json',r.encoded(dict(files=files,agent='/root/bb_capacity_writer_20261203',source_sha256=meta['source_sha256'],contract_sha256=AUTH['contract_sha256'],production_commit=AUTH['production_commit'],independent_review_pending=True)))
 print(json.dumps(receipt,ensure_ascii=False))
