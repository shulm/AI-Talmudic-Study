from pathlib import Path
import sys,copy
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;root=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
fp=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated351_comparison/TARGETED_REPAIR_REQUESTS.json');assert r.sha(fp.read_bytes())=='82efe4f324fda848bf20691faaf270658ef203d366c7a491e7db53cb2b97f9c7';f=r.read(fp)
orig=r.read(root/'candidate_epoch4.json');assert r.sha(r.encoded(orig))==f['proposal_sha256'];p=copy.deepcopy(orig);R=p['records'];old={x['id']:x for x in orig['records']};prefix='sot.c4.'
bh='dd0882d98b12fd664931943d42991dd71a64ebd6c4627e428356cf514b39f32a';assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};ready=r.read(root.parent/'READINESS_001.json')
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
for e in f['findings'][0]['evidence']:assert S[e['segment_id']]['text_sha256']==e['source_text_sha256'] and S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
def ev(ref,q):
 s=byref[ref];a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
changes={prefix+k:prefix+k+'.v2' for k in ['p18','p19','report17','t17']}
while True:
 n=len(changes)
 for x in R:
  deps=x['links']+[x['content'].get(k) for k in ['source_id','target_id','claim_id','question_id','scope']]
  if x['id'] not in changes and any(d in changes for d in deps if isinstance(d,str)):changes[x['id']]=x['id']+'.v2'
 if len(changes)==n:break
for x in R:
 if x['id'] in changes:
  x['id']=changes[x['id']];x['links']=[changes.get(k,k) for k in x['links']]
  for k in ['source_id','target_id','claim_id','question_id','scope']:
   if isinstance(x['content'].get(k),str):x['content'][k]=changes.get(x['content'][k],x['content'][k])
rows={x['id']:x for x in R};targets=[prefix+'c'+str(n) for n in range(18,25)]
qualification='Contextual reported-teaching provenance from Amram reporting Sheshet; anonymous narrative/question/inference wording is not represented as a new verbatim named speech. Later6b14 baraita supports result, explicitly not this reason.'
for k in ['p18','p19']:
 x=rows[changes[prefix+k]];x['content']['holder_candidates']=['רב ששת'];x['content']['local_status']+='; reported authority Sheshet via Amram, anonymous formulation retained';x['uncertainty'].append(qualification)
 x['evidence'].insert(0,ev('Sotah 6a:10','אמר רב עמרם הא מילתא אמר לן רב ששת ואנהר לן עיינין ממתניתין'))
for k in ['report17','t17']:
 x=rows[changes[prefix+k]];x['links']+=targets;x['uncertainty'].append(qualification)
 x['evidence'].append(ev('Sotah 6a:11',"ואנהר לן עיינין ממתני'"))
rows[changes[prefix+'report17']]['content']['discourse_role']='Amram report of Sheshet teaching, contextual verse rationale and introduced Mishnah illumination; anonymous dialectical formulation distinguished'
rows[changes[prefix+'t17']]['content']['scope']='Reported Sheshet teaching c17, contextual verse rationale c18-c19 and introduced Mishnah illumination c20-c24; not literal attribution of every anonymous dialectical sentence'
added=[]
for n in range(18,25):
 target=prefix+'c'+str(n);kind='verse rationale' if n<20 else 'introduced Mishnah illumination, retaining anonymous dialectical voice'
 evidence=[ev('Sotah 6a:10','אמר רב עמרם הא מילתא אמר לן רב ששת ואנהר לן עיינין ממתניתין')]
 if n>=20:evidence.append(ev('Sotah 6a:11',"ואנהר לן עיינין ממתני'"))
 for e in old[target]['evidence']:
  if e not in evidence:evidence.append(e)
 for role,name,label in [('quoted_authority','רב ששת','authority'),('transmitter','רב עמרם','reporter')]:
  ident=prefix+'v2.'+label+str(n);added.append(ident)
  R.append(dict(id=ident,layer='attributions',evidence=copy.deepcopy(evidence),content=dict(surface=name,role=role,candidates=[name],scope=target+'; contextual provenance of '+kind,transmission_chain=['רב עמרם','רב ששת']),origin='editorial_inference',links=[target,changes[prefix+'report17'],changes[prefix+'t17']],uncertainty=[qualification]))
rows={x['id']:x for x in R};assert all(rows[k]==v for k,v in old.items() if v['layer']=='claims')
inv=r.read(root/'dependency_inventory.json');reused=[next(x for x in base['records'] if x['id']==v['id']) for v in inv['reused_context_records']];allrows=R+reused
obs=r.read(root/'exact_cell_observations.json');changedcells=[]
for c in p['coverage']:
 items=[x for x in allrows if (c['layer']=='reconciliation' or x['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in x['evidence'])];ids=[x['id'] for x in items]
 if ids!=c['record_ids']:
  changedcells.append([c['segment_id'],c['layer']]);c['record_ids']=ids;c['rationale']+=' S351-01: evidence-bound Sheshet reported authority/Amram reporter provenance supplied for verse rationale and introduced Mishnah illumination. Existing anonymous attributions and all substantive claims preserved; not new verbatim named speech.6b14 supports result not reason, context only.'
for c in obs['cells']:
 if [c['segment_id'],c['layer']] in changedcells:
  match=next(x for x in p['coverage'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer']);c['produced_record_ids']=match['record_ids'];c['observation']=match['rationale'];c['observed_result']=match['extraction_result'];items=[x for x in allrows if x['id'] in c['produced_record_ids']]
  c['findings']=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==c['segment_id']]) for x in items];c['uncertainty']=[u for x in items for u in x['uncertainty']]
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert state==base
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph];obs['candidate_sha256']=ph
assert len(p['coverage'])==160 and len({(x['segment_id'],x['layer']) for x in p['coverage']})==160 and all(v==181 for v in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(newrows[x['id']]==x for x in base['records']);unchanged=[k for k in old if k not in changes];assert all(old[k]==rows[k] for k in unchanged)
assert len(R)==242 and len(changes)==4 and len(unchanged)==224 and all(x.get('supersedes') is None for x in R)
baseids={x['id'] for x in base['records']};newids={x['id'] for x in R};deps=[]
for x in R:
 d=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in baseids|newids:d.add(v)
 assert d<=baseids|newids;deps.append(dict(record_id=x['id'],new_dependencies=sorted(d&newids),accepted_base_dependencies=sorted(d&baseids)))
inv['candidate_sha256']=ph;inv['dependencies']=deps;inv['repair_context']=dict(ref='Sotah 6b:14',text_sha256=byref['Sotah 6b:14']['text_sha256'],finding='Supports result not original reason; context only, zero added core credit')
lineage=dict(original_draft_sha256=f['proposal_sha256'],candidate_sha256=ph,base_snapshot_sha256=bh,changed_draft_ids=changes,unchanged_draft_ids=unchanged,added_ids=added,changed_cells=changedcells,exact_record_deltas=[dict(old_id=k,new_id=v,before=old[k],after=rows[v]) for k,v in changes.items()],policy='Unsubmitted v1 immutable externally; direct same base. Draft revisions not canonical supersessions. All substantive claims unchanged.',producer_safe_findings_sha256=r.sha(fp.read_bytes()),repairs=['S351-01'])
exposure=dict(actual_preparer='/root/sanhedrin',read_only_bounded_findings=str(fp),findings_sha256=r.sha(fp.read_bytes()),independent_source_reading_opened=False,full_comparison_opened=False,prior_exposure_preserved=str(root/'review_exposure.json'))
for name,obj in [('candidate_epoch4_v2.json',p),('predicted_snapshot_v2.json',pred),('exact_cell_observations_v2.json',obs),('dependency_inventory_v2.json',inv),('draft_lineage.json',lineage),('review_exposure_v2.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4) and r.read(job/'CURRENT.json')['snapshot_sha256']==bh
receipt=dict(status='DETACHED_V2_TARGETED_REPAIR_NOT_PROMOTED',candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),dependency_inventory_sha256=r.sha(r.encoded(inv)),lineage_sha256=r.sha(r.encoded(lineage)),base_snapshot_sha256=bh,owner=dict(owner='/root/sanhedrin',epoch=4),new_records=len(R),unchanged_v1_records=len(unchanged),revised_v1_records=len(changes),added_v1_records=len(added),exact_cells=160,core_count=20,changed_cells=changedcells,source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],base_replay_pass=True,native_apply_pass=True,old_canonical_records_unchanged=len(base['records']),reused_accepted_context_records=8,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_recheck_pending=True,ml_eligible=False,files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='V2_RECEIPT.json'})
r.immutable(out/'V2_RECEIPT.json',r.encoded(receipt));print('HASHES',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],receipt['dependency_inventory_sha256'],r.sha((out/'V2_RECEIPT.json').read_bytes()));print('DELTA',len(unchanged),len(changes),len(added),len(changedcells))
