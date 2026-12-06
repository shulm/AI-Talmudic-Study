from pathlib import Path
import sys,copy
from datetime import datetime,timezone
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;root=out.parent;old=root/'producer';job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ready=r.read(root.parent/'READINESS_001.json');receipt0=r.read(old/'DRAFT_RECEIPT.json')
assert r.sha((old/'candidate_epoch4.json').read_bytes())=='3518c5e6554d3c8b361684c8195b8b7328ea6c5700754140dce8fa57568ca60d'
for f,h in [('FINAL_FREEZE.json','c1a489bb6d8d10abffa86c5d98d9a34645ce592cf83d82410dcb141488bb4f2a'),('VERDICT.json','5ea578234d6834c5e0528e3dba4b131d5945a6f809204f6c62ba60b27f8c0f77')]:assert r.sha((root/'independent_comparison'/f).read_bytes())==h
original_hashes={str(p.relative_to(old)):r.sha(p.read_bytes()) for p in old.rglob('*') if p.is_file()}
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
J,S=r.load(job);base=r.current(job);assert r.sha(r.encoded(base))==receipt0['base_snapshot_sha256'];assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
before={n:r.sha((job/n).read_bytes()) for n in ['OWNER.json','CURRENT.json']}
p=r.read(old/'candidate_epoch4.json');obs=r.read(old/'exact_cell_observations.json');prior=copy.deepcopy(p);byref={s['ref']:s for s in S.values()}
s=byref['Sotah 7a:12'];quote='לא אם אמרת בנדה שכן יש לה היתר תאמר בסוטה שאין לה היתר';start=s['text'].index(quote);e=dict(segment_id=s['id'],start_char=start,end_char=start+len(quote),quote=quote)
q='sot.r1v2.q18';u='sot.r1v2.uq18';a='sot.r1v2.aq18';edge='sot.r1v2.eq18'
def add(i,l,c,links):
 p['records'].append(dict(id=i,layer=l,evidence=[e],content=c,origin='source_paraphrase',links=links,uncertainty=['Unnamed collective respondents; no individual identity inferred. Rhetorical challenge to Yosei analogy, not a new unrelated halakhic question.']))
add(q,'questions',dict(formulation='וכי אפשר ללמוד מנידה שיש לה היתר לסוטה שאין לה היתר?',question_origin='explicit',conditions=['השוואת נידה שיש לה היתר לסוטה שאין לה היתר'],answer_set_status='none'),['sot.r1.c18','sot.r1.c17'])
add(u,'utterances',dict(textual_voice='anonymous collective respondents',discourse_role='Explicit rhetorical challenge to Yosei a-fortiori comparison',composition='atomic'),[q])
add(a,'attributions',dict(surface='אמרו לו',role='anonymous',candidates=[],scope=q,transmission_chain=[]),[q])
# Speaker marker belongs to the actual attribution evidence; leave challenge quote on other rows.
p['records'][-1]['evidence']=[dict(segment_id=s['id'],start_char=0,end_char=len('אמרו לו'),quote='אמרו לו'),e]
add(edge,'edges',dict(source_id=q,target_id='sot.r1.c17',relation='objection',explicitness='source_explicit'),[q,'sot.r1.c17'])
explain='D01 source reread: לא אם אמרת...תאמר is the explicit rhetorical challenge to Yosei’s analogy, represented as a question with anonymous collective attribution and objection edge. c18 retains the permission distinction, c19 its scriptural warrant and e18 the propositional objection. No named respondent or additional halakhic problem inferred.'
zeros={
'Sotah 7a:8':'D02 source-specific questions zero: ומה נדה...לא כל שכן is Judah’s inferential a-fortiori conclusion, embedded in the asserted warrant c10 supporting c09; it does not ask for an answer or challenge another inference here. Unlike 7a12 לא אם אמרת...תאמר rebuttal, this clause advances the inference. Its rhetorical form and full conditions are preserved in the quoted evidence and claim; no separate question row is introduced.',
'Sotah 7a:11':'D02 source-specific questions zero: ומה נדה...לא כ"ש is Yosei’s inferential a-fortiori conclusion, embedded in c17 supporting c16. It asserts the comparison rather than posing a separate answer-seeking or rebuttal question. The following7a12 challenges this very inference and now has an explicit question record. Yosei remains distinct from Judah’s parallel occurrence.'}
changed=[]
for cell,cov in zip(obs['cells'],p['coverage']):
 assert (cell['segment_id'],cell['layer'])==(cov['segment_id'],cov['layer'])
 ref=cell['ref'];layer=cell['layer'];rationale=None
 if ref=='Sotah 7a:12' and layer in ['questions','utterances','attributions','edges','reconciliation']:
  rationale=explain+' '+layer+' pass: retained original rows plus only sourced rhetorical-challenge additions.'
 elif ref in zeros and layer in ['questions','reconciliation']:
  rationale=(zeros[ref] if layer=='questions' else cov['rationale']+' '+zeros[ref])
 if rationale is None:continue
 items=[x for x in p['records'] if (layer=='reconciliation' or x['layer']==layer) and any(v['segment_id']==cell['segment_id'] for v in x['evidence'])]
 ids=[x['id'] for x in items];result='records_found' if ids else 'none_found_after_pass'
 cov.update(record_ids=ids,rationale=rationale,extraction_result=result)
 cell.update(produced_record_ids=ids,observation=rationale,observed_result=result,findings=[dict(record_id=x['id'],content=x['content'],evidence=[v for v in x['evidence'] if v['segment_id']==cell['segment_id']]) for x in items],uncertainty=[v for x in items for v in x['uncertainty']])
 changed.append(dict(ref=ref,layer=layer))
assert p['records'][:len(prior['records'])]==prior['records']
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;chain=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=chain+[h]
assert state==base
ph=r.sha(r.encoded(p))
try:pred=r.validate_apply(base,p,S,J)
except Exception as exc:
 r.immutable(out/('NATIVE_FAILURE_'+ph+'.json'),r.encoded(dict(error=repr(exc),candidate_sha256=ph)));r.immutable(out/('FAILED_CANDIDATE_'+ph+'.json'),r.encoded(p));raise
pred['proposals']=base['proposals']+[ph];obs['candidate_sha256']=ph
obs['repair_exposure']='Nonblind producer repair after distinct frozen comparison. No independent-reader output accessed. Original source rechecked for D01-D04.'
inv=r.read(old/'dependency_inventory.json');inv['candidate_sha256']=ph
newids={x['id'] for x in p['records']};baseids={x['id'] for x in base['records']};deps=[]
for x in p['records']:
 d=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in newids|baseids:d.add(v)
 assert d<=newids|baseids;deps.append(dict(record_id=x['id'],new_dependencies=sorted(d&newids),accepted_base_dependencies=sorted(d&baseids)))
inv['dependencies']=deps
lineage=dict(original_candidate_sha256=receipt0['candidate_sha256'],candidate_sha256=ph,base_snapshot_sha256=receipt0['base_snapshot_sha256'],unchanged_draft_records=[x['id'] for x in prior['records']],changed_draft_records=[],new_records=[x['id'] for x in p['records'][len(prior['records']):]],changed_cells=changed,native_supersessions=[],explanation='Pure additions plus coverage/observation revisions. All209 original unaccepted draft records preserved identically. No revised original row or replacement ID is necessary; new rows use separate r1v2 IDs. V2 applies directly to canonical base, not v1.',D01='Added explicit rhetorical question, utterance, anonymous attribution and objection edge; existing c18/e18 remain valid.',D02='Source-specific inferential-conclusion zero rationale for7a8/11; reconciliation records this distinction.',D03='Open structural boundaries and all open_tails unchanged.',D04='All continuation qualifications and core observations for7a16/19/22 and7b1 preserved identically; no extra context core credit.',original_files_sha256=original_hashes)
assert p['open_tails']==prior['open_tails'];assert all(v==221 for v in r.report(pred,S)['completed_by_layer'].values())
lookup={x['id']:x for x in pred['records']};assert all(x==lookup[x['id']] for x in base['records'])
assert len(p['coverage'])==len(obs['cells'])==160
for objname,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('dependency_inventory.json',inv),('DRAFT_LINEAGE.json',lineage)]:r.immutable(out/objname,r.encoded(obj))
assert before=={n:r.sha((job/n).read_bytes()) for n in before}
assert original_hashes=={str(x.relative_to(old)):r.sha(x.read_bytes()) for x in old.rglob('*') if x.is_file()}
receipt=dict(status='DETACHED_V2_REPAIR_FROZEN_PENDING_EXTERNAL_RECHECK',base_snapshot_sha256=receipt0['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),dependency_inventory_sha256=r.sha(r.encoded(inv)),lineage_sha256=r.sha(r.encoded(lineage)),scope_sha256=receipt0['scope_sha256'],source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],owner=dict(owner='/root/sanhedrin',epoch=4),historical_proposals_replayed=len(base['proposals']),old_records_unchanged=len(base['records']),original_draft_rows_unchanged=len(prior['records']),new_records=len(p['records']),additional_records=4,exact_cells=160,exact_cores=20,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,ml_eligible=False,independent_review_completed=False,qualification=False,token_usage=None,cost=None,qualifications='All prior restrictions and chronology retained. D03 structural tails and D04 context constraints unchanged. Original failure, post-freeze context exposure and original review remain immutable. No independent source-only reading accessed. Narrow repair only; no general admission.',utc_freeze=datetime.now(timezone.utc).isoformat(),files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
if (out/'DRAFT_RECEIPT.json').exists():receipt['utc_freeze']=r.read(out/'DRAFT_RECEIPT.json')['utc_freeze']
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print({k:v for k,v in receipt.items() if k.endswith('sha256')});print('receipt',r.sha((out/'DRAFT_RECEIPT.json').read_bytes()))
