from pathlib import Path
import sys,copy,json
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path('F:/Sefaria_QA/tamid152_correction_20261129');out.mkdir(exist_ok=True);job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');owner='/root/tamid_continuation_20261129';runner.authorize(job,owner,2);j,src=runner.load(job);base=runner.current(job);assert runner.sha(runner.encoded(base))=='338f6684498137f192af50a15992e98860a3c3f3bdc854055e73cf9d9a9663f8';old={r['id']:r for r in base['records'] if r['release_state']=='valid'};byref={s['ref']:s for s in src.values()}
coord=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');a=runner.read(coord/'research/bavli_dataset_runs/ACTIVE_RUN.json');c=runner.read(coord/a['contract_path']);assert runner.sha((coord/a['contract_path']).read_bytes())==a['contract_sha256']
for f,h in c['production_files'].items():assert runner.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner=owner,epoch=2,execution=dict(route='interactive_agent',agent_id=owner,model_id=None),records=[],coverage=[],open_tails=base['open_tails'])
def ev(ref,quote=None):
 s=byref[ref];t=s['text'];q=quote or t;a=t.index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def add(k,l,refs,content,links=[],uncertainty=[],origin='source_paraphrase'):
 r=dict(id='tam152.'+k,layer=l,evidence=[ev(x) for x in refs],content=content,links=links,uncertainty=uncertainty,origin=origin);p['records'].append(r);return r
r=add('gate_respondents','attributions',['Tamid 32b:3'],dict(surface='אמרו ליה',role='anonymous',candidates=[],scope='Unidentified respondents at the Eden gate reply with זה השער לה׳ to the entry request; distinct from the sages named in32b:4.',transmission_chain=[]),uncertainty=['No identities assigned to the gate respondents.']);r['evidence']=[ev('Tamid 32b:3',"אמרו ליה (תהלים קיח, כ) זה השער לה' וגו'")]
add('version_distinction','edges',['Tamid 32b:3'],dict(source_id='tam010.context.gate',target_id='tam010.context.face',relation='distinction',explicitness='source_explicit'),['tam010.context.gate','tam010.context.face'],['איכא דאמרי introduces alternate reports; neither is selected as historically established.'])
add('gate_response','edges',['Tamid 32b:3'],dict(source_id='tam010.context.gate_reply',target_id='tam010.context.gate',relation='answer',explicitness='source_explicit'),['tam010.context.gate_reply','tam010.context.gate'],['Answer here denotes response to the entry request פתחו לי בבא contained in the composite target claim; the imperative is not relabeled as a literal interrogative.'])
repl={}
for oid,nid in [('tam011.cover_coals','tam152.cover_coals'),('tam011.cover_coals.p','tam152.cover_coals.p')]:
 r={k:copy.deepcopy(v) for k,v in old[oid].items() if k not in ['release_state','review_state','ml_eligible']};r.update(id=nid,supersedes=oid);r['evidence'] += [ev('Tamid 33a:3')];r['uncertainty'] += ['The immediately preceding occurrence33a:3 explicitly places coal covering on Sabbath. In33a:4 בשבת may syntactically qualify the sheretz clause; this occurrence is not evidence of an exclusive weekday prohibition.']
 if r['layer']=='claims':r['content']['scope'] += '; repeated coal-use occurrence at33a:4 read with explicit Sabbath case at33a:3; no exclusive applicability inferred'
 else:r['content']['local_status'] += '; preceding Sabbath case preserved as cross-occurrence context, not a weekday prohibition'
 p['records'].append(r);repl[oid]=nid
add('coal_sabbath_context','edges',['Tamid 33a:3','Tamid 33a:4'],dict(source_id='tam011.sabbath_cover',target_id='tam152.cover_coals',relation='qualification',explicitness='editorial_reconstruction'),['tam011.sabbath_cover','tam152.cover_coals'],['Contextual scope qualification across repeated occurrences; no exclusive weekday prohibition and no claim that the final בשבת necessarily governs every listed use.'],origin='editorial_inference')
def remap(v):
 if isinstance(v,str):return repl.get(v,v)
 if isinstance(v,list):return [remap(x) for x in v]
 if isinstance(v,dict):return {k:remap(x) for k,x in v.items()}
 return v
for r in p['records']:r['links']=remap(r['links']);r['content']=remap(r['content'])
live={k:v for k,v in old.items() if k not in repl};live.update({r['id']:r for r in p['records']})
affected={e['segment_id'] for r in p['records'] for e in r['evidence']}
for cell in base['coverage']:
 if cell['segment_id'] in affected:
  cell={k:copy.deepcopy(v) for k,v in cell.items() if k!='proposal_execution'};layer=cell['layer'];ids=[k for k,r in live.items() if (layer=='reconciliation' or layer==r['layer']) and any(e['segment_id']==cell['segment_id'] for e in r['evidence'])];cell['record_ids']=ids;cell['extraction_result']='records_found' if ids else 'none_found_after_pass';cell['rationale'] += ' Bounded152 reread: P1 anonymous gate response/version relation and S1 Sabbath cross-occurrence scope; optionalP2/P3 unchanged.';p['coverage'].append(cell)
runner.validate_apply(base,p,src,j);runner.immutable(out/'PROPOSAL.json',runner.encoded(p));runner.immutable(out/'BASE_SNAPSHOT.json',runner.encoded(base));print(runner.sha(runner.encoded(p)))

