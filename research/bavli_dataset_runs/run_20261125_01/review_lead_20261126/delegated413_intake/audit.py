import json,hashlib,runpy,copy,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;B=Path('F:/Sefaria_QA/readiness_20261203/L03_arakhin_cycle4');C=B/'independent_comparison';V=C/'v2_recheck';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');G=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');H=lambda b:hashlib.sha256(b).hexdigest();pins=json.loads((O/'SOURCE_INPUT_HASHES.json').read_text());objhash=lambda x:H(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
def manifest(p):
 m=rd(p);fs=m['files']
 if isinstance(fs,dict):
  for f,h in fs.items():pin(p.parent/f,h)
 else:
  for f in fs:pin(f['path'],f['sha256'])
 return m
q=rd(R/'ARAKHIN_INTAKE_QUEUE_413.json')
for f,h in q['pins'].items():pin(B/('independent_comparison/'+f if f.startswith('v2_recheck/') else f),h)
for p in [B/'producer_v1/MANIFEST.json',B/'producer_v2/MANIFEST.json',C/'FREEZE_MANIFEST.json',V/'FREEZE_MANIFEST.json']:manifest(p)
j=rd(B/'capacity_reservation/NEUTRAL_READER_JOB.json');reader=rd(B/'independent_source_reader/independent_proposal.json');intake=rd(C/'REVIEW_LEAD_INTAKE.json');findings=rd(C/'FINDINGS_PRIVATE.json');verdict=rd(C/'VERDICT.json');recheck=rd(V/'RECHECK.json');request=rd(B/'EXACT_PROMOTION_REQUEST_V2.json');dispatch=rd(B/'BOTH_FREEZES_COMPARATOR_DISPATCH.json');running=rd(B/'ACTUAL_RUNNING_018.json');auth=G/'research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/ARAKHIN_CYCLE4_DETACHED_AUTHORIZATION_018.json';pin(auth,'7c26e734ec4ec42964c5fe21b3ff02bb979315503a13916c3e26c647134978ed');assert subprocess.check_output(['git','-C',str(G),'show',running['authorization_commit']+':'+auth.relative_to(G).as_posix()])==auth.read_bytes();authority=rd(auth)
for x in intake['source_reader'].values():pin(x['path'],x['sha256'])
runner=G/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(runner),run_name='technical413');job,ss=ns['load'](B/'producer_v2/detached_job');before={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};base=rd(J/'snapshots'/(request['base_snapshot_sha256']+'.json'));assert rd(J/'CURRENT.json')['snapshot_sha256']==request['base_snapshot_sha256'];assert rd(J/'OWNER.json')==request['owner'];s=ns['empty']();chain=[]
for h in base['proposals']:
 p=B/'producer_v2/detached_job/proposals'/f'{h}.json';pin(p,h);hist=s['proposals'];s=ns['validate_apply'](s,rd(p),ss,job);s['proposals']=hist+[h];chain.append(h)
assert ns['encoded'](s)==ns['encoded'](base)
states=[];props=[]
for version in ['producer_v1','producer_v2']:
 p=rd(B/version/'INITIAL_PROPOSAL.json');z=ns['validate_apply'](copy.deepcopy(base),p,ss,job);z['proposals']=base['proposals']+[H((B/version/'INITIAL_PROPOSAL.json').read_bytes())];assert ns['encoded'](z)==(B/version/'CANDIDATE.json').read_bytes();states.append(z);props.append(p)
assert states[0]['proposals'][-1] not in states[1]['proposals'];assert H(ns['encoded'](states[1]))==request['expected_snapshot_sha256']==q['candidate'];assert len(states[1]['proposals'])==len(base['proposals'])+1
ci=[{r['id']:r for r in s['records']} for s in states];ri={r['id']:r for r in reader['records']};pc={(c['segment_id'],c['layer']):c for c in states[0]['coverage']};rc={(c['segment_id'],c['layer']):c for c in reader['coverage']};core={c['id'] for c in j['core_coordinates']};cells=rd(C/'CELL_COMPARISON.json');seen={'reader':set(),'producer':set()};zeros={'reader':0,'producer':0}
assert len(cells['cells'])==160 and {(c['segment_id'],c['layer']) for c in cells['cells']}==set(rc)
for c in cells['cells']:
 k=c['segment_id'],c['layer'];assert c['producer_cell']==pc[k] and c['reader_cell']==rc[k];assert c['assessment']
 for side,idx in [('reader',ri),('producer',ci[0])]:
  ids=c[side+'_cell']['record_ids'];assert {x['id'] for x in c[side+'_records']}==set(ids);seen[side].update(ids)
  for x in c[side+'_records']:assert x['record_sha256']==objhash(idx[x['id']]) and x['content']==idx[x['id']]['content'] and x['uncertainty']==idx[x['id']]['uncertainty']
  if not ids:zeros[side]+=1;assert c[side+'_cell']['rationale'] and c['disposition']
 for m in c['semantic_mapping']:assert set(m['reader_ids'])<=set(ri) and set(m['producer_ids'])<=set(ci[0])
missing={side:sorted(rid for rid,r in idx.items() if any(e['segment_id'] in core for e in r['evidence']) and r.get('release_state','valid')=='valid' and rid not in seen[side]) for side,idx in [('reader',ri),('producer',ci[0])]};assert not any(missing.values())
# Exact replacement delta, without applying v1 then v2.
diff=rd(B/'producer_v2/DIFF.json');added=set(ci[1])-set(ci[0]);changed={k for k in ci[0] if ci[0][k]!=ci[1][k]};assert added=={r['id'] for r in diff['added_records']} and changed=={r['id'] for r in diff['changed_records']}
for r in diff['added_records']:assert ci[1][r['id']]==r
for r in diff['changed_records']:assert ci[0][r['id']]==r['previous'] and ci[1][r['id']]==r['revised']
cov1={(c['segment_id'],c['layer']):c for c in states[0]['coverage']};cov2={(c['segment_id'],c['layer']):c for c in states[1]['coverage']};cd={k for k in cov1 if cov1[k]!=cov2[k]};assert cd=={(x['segment_id'],x['layer']) for x in recheck['coverage_deltas']}
for x in recheck['coverage_deltas']:k=x['segment_id'],x['layer'];assert x['before']==cov1[k] and x['after']==cov2[k]
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  for start,end in [('start_char','end_char'),('start','end')]:
   if {'segment_id',start,end,'quote'}<=x.keys():assert ss[x['segment_id']]['text'][x[start]:x[end]]==x['quote'];quotes+=1
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
for x in [*props,cells,findings,rd(C/'SOURCE_AND_BOUNDARY_REVIEW.json')]:walk(x)
obs_count={}
for version,idx,cov in [('producer_v1',ci[0],cov1),('producer_v2',ci[1],cov2)]:
 count=0
 for bundle in ['OBSERVATIONS.json','INHERITED_OBSERVATIONS.json']:
  for c in rd(B/version/bundle)['cells']:
   e=c['source_pass_evidence'];p=B/version/e['path'];pin(p,e['sha256']);obs=rd(p);assert obs['coverage_cell_sha256']==objhash(cov[c['segment_id'],c['layer']]);walk(obs)
   for x in obs['observations']:
    for rid,h in x['record_hashes'].items():assert objhash(idx[rid])==h
   count+=1
 obs_count[version]=count
assert before=={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()}
# Exact accepted coordinate unions; historical six unmapped comparison entries remain separate.
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};su={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['source_refs']};cu={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']}
for n in [278,284,291,304,317,318,324,326,335,356,359,384,388,389,395]:
 a=rd(R/f'delegated{n}_intake/audit.json');rows=a if isinstance(a,list) else a.get('readings',[a])
 for row in rows:
  for ref in row['new_source_refs']:su.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408]:
 a=rd(R/f'delegated{n}_intake/audit.json')
 for ref in a['new_comparison_coordinates']:cu.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(su)==2906 and len(cu)==1801,(len(su),len(cu))
core_refs=[c['ref'] for c in j['core_coordinates']];so=[r for r in core_refs if (sh['Arakhin'],r) in su];co=[r for r in core_refs if (sh['Arakhin'],r) in cu];freshs=[r for r in core_refs if r not in so];freshc=[r for r in core_refs if r not in co];plan=next(t for t in ledger['tractates'] if t['tractate']=='Arakhin');prob=sorted(set(freshs)&set(plan['probability_refs']));end=sorted(set(freshs)&set(plan['endpoint_refs']))
out={'status':'QUALIFIED_PASS_SOURCE_AND_COMPARISON_EFFORT_DIRECT_BASE_V2','source_stage':rd(O/'SOURCE_CHECKS.json'),'core_refs':core_refs,'new_source_refs':freshs,'prior_source_overlap_refs':so,'new_comparison_coordinates':freshc,'duplicate_comparison_coordinates':co,'baseline_source_union':len(su),'baseline_mapped_comparison_union':len(cu),'historical_unmapped_comparison':6,'recommended_unique_source_credit':len(freshs),'recommended_comparison_effort_credit':len(freshc),'new_probability_refs':prob,'new_endpoint_refs':end,'new_outside_plan_refs':sorted(set(freshs)-set(prob)-set(end)),'candidate_sha256':q['candidate'],'native_full_base_proposal_chain':chain,'native_candidate_method':'Separate base+v1 and base+v2 validation. V1 hash absent from v2 chain. No original+repair sequence.','producer_record_counts':[len(p['records']) for p in props],'source_record_count':len(ri),'cells':160,'inherited_cells_zero_extra_credit':18,'zero_counts':zeros,'matrix_records_seen':{k:len(v) for k,v in seen.items()},'unmapped_core_records':missing,'mapping_limit':cells['mapping_limit'],'observations_checked':obs_count,'quote_instances':quotes,'original_verdict':verdict,'original_findings':findings,'repair_decisions_same_comparator':recheck['repair_decisions'],'repair_delta':diff,'repair_coverage_delta_count':len(cd),'reader_qualifications':intake['reader_specific_qualifications'],'inherited_limits':intake['exposure_and_provenance_limits'],'recheck_limits':recheck['limits'],'chronology_attributed':{'running':running,'dispatch':dispatch},'queue_path_erratum':'v2_recheck/FREEZE_MANIFEST.json resolves under independent_comparison/v2_recheck; exact queued hash verified.','canonical_files_unchanged':len(before),'canonical_writes':0,'credit_awarded':0,'admission':False,'promotion_authorized':False,'limits':['Source first technically verified before comparison inspection; intaker remains NONBLIND, not a new reader.','Neutral job preauthorization flags preserved; later authority018 Git/actual-running declaration binds authorization, not authenticated full access telemetry.','Reader R1-R4, U1-U2 and inherited353/A3/297/344/shared omissions remain; producer P1/P2 repair does not clear reader errors.','Cell semantic groups are not exhaustive pairwise bijections or agreement statistics. No semantic reread certification.','V1 remains never-promoted history; v2 directly replaces it against unchanged canonical base.']}
for name,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
print(out['status'],len(freshs),len(freshc),len(chain),quotes,obs_count)
