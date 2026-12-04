from pathlib import Path
import sys,copy
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;root=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
fp=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated301_comparison/TARGETED_REPAIR_REQUESTS.json');assert r.sha(fp.read_bytes())=='7f5f934277a2275367029d79304dbf0a3196760f58b916dc4471a38dc188552b';f=r.read(fp)
orig=r.read(root/'candidate_epoch4.json');assert r.sha(r.encoded(orig))==f['proposal_sha256'];p=copy.deepcopy(orig);R=p['records'];old={x['id']:x for x in orig['records']};prefix='sot.c3.'
bh='b357bcab4904703d5b35d52803d8557e2a5873acbad9bc3ece7965a9c7e861e9';assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};ready=r.read(root.parent/'READINESS_001.json')
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
for finding in f['findings']:
 for e in finding['evidence']:assert S[e['segment_id']]['text_sha256']==e['source_text_sha256'] and S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
def ev(ref,q):
 s=byref[ref];a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
changes={prefix+k:prefix+k+'.v2' for k in ['p43','a42','aq42','u42','uq42','p42']}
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
rows={x['id']:x for x in R}
x=rows[changes[prefix+'p43']];x['content']['question_id']=prefix+'q38';x['links'].append(prefix+'q38')
unc='Literal reply marker is א״ל without a repeated personal name; Rav Yosef is a contextual candidate inferred from the preceding named Yosef/Abaye exchange, not explicitly named in this reply.'
for k in ['a42','aq42']:
 x=rows[changes[prefix+k]];x['content']['surface']='א״ל — unnamed reply marker';x['content']['candidates']=['רב יוסף'];x['uncertainty'].append(unc)
 x['evidence']=[ev('Sotah 5b:8','אמר רב יוסף'),ev('Sotah 5b:9','א"ל אביי אלא מעתה חליצה נמי לא תיבעי'),ev('Sotah 5b:9','א"ל אילו איתיה לבעל מי לא בעיא גט השתא נמי תיבעי חליצה')]
for k in ['u42','uq42']:
 x=rows[changes[prefix+k]];x['content']['textual_voice']='Unnamed reply; רב יוסף inferred from dialogue';x['uncertainty'].append(unc)
x=rows[changes[prefix+'p42']];x['content']['local_status']+='; holder candidate inferred from dialogue, not repeated name';x['uncertainty'].append(unc)
# Only metadata/identity-evidence and required dependent IDs change; substantive conditional claim remains identical.
assert rows[changes[prefix+'c42']]['content']==old[prefix+'c42']['content']
assert rows[changes[prefix+'p42']]['content']['conditions']==old[prefix+'p42']['content']['conditions']
obs=r.read(root/'exact_cell_observations.json');changedcells=[]
for c in p['coverage']:
 items=[x for x in R if (c['layer']=='reconciliation' or x['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in x['evidence'])];ids=[x['id'] for x in items]
 if ids!=c['record_ids']:
  changedcells.append([c['segment_id'],c['layer']]);c['record_ids']=ids;c['rationale']+=' S301 targeted repair: second-report position binds existing yibbum question;5b9 literal unnamed reply marker separated from dialogue-inferred Yosef with preceding named exchange evidence. Get/chalitzah conditions and alternate report unchanged; dependent draft IDs updated.'
for c in obs['cells']:
 if [c['segment_id'],c['layer']] in changedcells:
  match=next(x for x in p['coverage'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer']);c['produced_record_ids']=match['record_ids'];c['observation']=match['rationale'];c['observed_result']=match['extraction_result'];items=[x for x in R if x['id'] in c['produced_record_ids']]
  c['findings']=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==c['segment_id']]) for x in items];c['uncertainty']=[u for x in items for u in x['uncertainty']]
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert state==base
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph];obs['candidate_sha256']=ph
assert len(p['coverage'])==160 and len({(x['segment_id'],x['layer']) for x in p['coverage']})==160 and all(v==161 for v in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(newrows[x['id']]==x for x in base['records']);unchanged=[k for k in old if k not in changes];assert all(old[k]==rows[k] for k in unchanged)
assert len(R)==238 and all(x.get('supersedes') is None for x in R)
lineage=dict(original_draft_sha256=f['proposal_sha256'],candidate_sha256=ph,base_snapshot_sha256=bh,changed_draft_ids=changes,unchanged_draft_ids=unchanged,added_ids=[],changed_cells=changedcells,exact_record_deltas=[dict(old_id=k,new_id=v,before=old[k],after=rows[v]) for k,v in changes.items()],policy='Unsubmitted v1 preserved externally; v2 direct same accepted base. Draft ID revisions and dependency closure are not canonical supersessions.',producer_safe_findings_sha256=r.sha(fp.read_bytes()),repairs=['S301-01','S301-02'])
exposure=dict(actual_preparer='/root/sanhedrin',read_only_bounded_findings=str(fp),findings_sha256=r.sha(fp.read_bytes()),independent_source_reading_opened=False,full_comparison_opened=False,prior_exposure_preserved=str(root/'review_exposure.json'))
for name,obj in [('candidate_epoch4_v2.json',p),('predicted_snapshot_v2.json',pred),('exact_cell_observations_v2.json',obs),('draft_lineage.json',lineage),('review_exposure_v2.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4) and r.read(job/'CURRENT.json')['snapshot_sha256']==bh
receipt=dict(status='DETACHED_V2_TARGETED_REPAIR_NOT_PROMOTED',candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),lineage_sha256=r.sha(r.encoded(lineage)),base_snapshot_sha256=bh,owner=dict(owner='/root/sanhedrin',epoch=4),new_records=len(R),unchanged_v1_records=len(unchanged),revised_v1_records=len(changes),added_v1_records=0,exact_cells=160,core_count=20,changed_cells=changedcells,source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],base_replay_pass=True,native_apply_pass=True,old_canonical_records_unchanged=len(base['records']),predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_recheck_pending=True,ml_eligible=False,files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='V2_RECEIPT.json'})
r.immutable(out/'V2_RECEIPT.json',r.encoded(receipt));print(ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],r.sha((out/'V2_RECEIPT.json').read_bytes()));print('DELTA',len(unchanged),len(changes),changedcells)
