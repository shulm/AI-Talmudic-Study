import pathlib,json,hashlib,ast,copy,datetime,collections,jsonschema
O=pathlib.Path(__file__).parent;B=O.parent.parent;PD=B/'megillah_cycle3_detached_20261203';F=PD/'repair_v1/final'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pins={'correction_proposal.json':'a25ef5f5b247c6a106f717bfbadcc1a9b27ed4929a2cc8da4de31b5f02dabd16','candidate_snapshot.json':'0adae139e679587f3d558e2e0f92c5925781ee29efc1f14c01aa35aab73b9c82','FREEZE.json':'53285a0243a72c55f2f8cf9abe2b58b8a13722785037570ecbe22ec1f198ca05','ARTIFACT_MANIFEST.json':'b5561d6491e3611d786f08f993e8bea819bf688e6bd5cf7c670f2fc885b619de','SEMANTIC_DEPENDENCY_DELTA.json':'3fbc13076e43c768921cce345bf984d4ff5ebef067c13f151e67062315ef8228'}
for n,v in pins.items():assert sha(F/n)==v
for n,v in read(F/'ARTIFACT_MANIFEST.json')['files'].items():assert sha(F/n)==v
oldmanifest=read(O.parent/'COMPARISON_FREEZE_MANIFEST.json')
for p,v in oldmanifest['inputs'].items():assert sha(pathlib.Path(p))==v
for n,v in oldmanifest['outputs'].items():assert sha(O.parent/n)==v
P=read(F/'correction_proposal.json');S=read(F/'candidate_snapshot.json');BASE=read(PD/'candidate_snapshot.json');D=read(F/'dependencies.json');delta=read(F/'SEMANTIC_DEPENDENCY_DELTA.json');CM=read(F/'correction_mapping.json');ORIG=read(PD/'proposal.json')
assert sha(PD/'candidate_snapshot.json')=='d6d2038fea03bec176d6c26cacc0b836e7f81d22b83e1cd235f9170d9e44dd74'
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');assert sha(source)==P['source_sha256'];raw=read(source)['text'];texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,page in enumerate(raw) for j,t in enumerate(page)}
inv=read(B/'review_megillah_cycle3_20261203/SOURCE_INVENTORY.json')['segments'];idrefs={x['id']:x['ref'] for x in inv};segments={k:{'text':texts[v]} for k,v in idrefs.items()}
for x in BASE['records']:
 if x['layer']=='structure' and x['content']['primary']:
  for e in x['evidence']:
   if e['start_char']==0:segments.setdefault(e['segment_id'],{'text':e['quote']})
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');runner=HERE/'runner.py';assert sha(runner)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
fn=next(n for n in ast.parse(runner.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
env=dict(read=read,HERE=HERE,jsonschema=jsonschema,need=need);exec(compile(ast.Module(body=[fn],type_ignores=[]),str(runner),'exec'),env)
replayed=env['validate_apply'](copy.deepcopy(BASE),P,segments,{k:P[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']});assert all(replayed[k]==S[k] for k in ['records','coverage','open_tails'])
br={x['id']:x for x in BASE['records']};sr={x['id']:x for x in S['records']};sup={x['supersedes']:x['id'] for x in P['records']};assert len(sup)==14 and sup==CM['supersession']
assert collections.Counter(x['layer'] for x in P['records'])=={'positions':8,'utterances':5,'attributions':1}
changes=[]
for n in P['records']:
 old=br[n['supersedes']];assert n['evidence']==old['evidence'] and n['links']==old['links'] and n['layer']==old['layer']
 for e in n['evidence']:assert texts[idrefs[e['segment_id']]][e['start_char']:e['end_char']]==e['quote']
 if n['layer']=='positions':
  assert all(n['content'][k]==old['content'][k] for k in ['claim_id','conditions','question_id']);assert len(n['content']['holder_candidates'])==2
 assert n['uncertainty'] and 'alternatives' in n['uncertainty'][-1]
 changes.append(dict(old_id=old['id'],new_id=n['id'],layer=n['layer'],before=old,after=sr[n['id']],source_refs=[idrefs[e['segment_id']] for e in n['evidence']]))
for id,x in br.items():
 if id not in sup:assert sr[id]==x,id
 else:assert sr[id]['release_state']=='superseded'
assert set(sr)-set(br)==set(sup.values()) and S['open_tails']==BASE['open_tails']
bc={(c['segment_id'],c['layer']):c for c in BASE['coverage']};sc={(c['segment_id'],c['layer']):c for c in S['coverage']};changed={k for k in bc if bc[k]!=sc[k]};assert len(changed)==16 and changed=={(c['segment_id'],c['layer']) for c in P['coverage']}
assert changed=={(c['segment_id'],c['layer']) for c in delta['changed_coverage_cells']}
for c in delta['changed_coverage_cells']:
 k=(c['segment_id'],c['layer']);assert c['before']==bc[k] and c['after']==sc[k]
for k,c in sc.items():
 assert bool(c['record_ids'])==bool(bc[k]['record_ids'])
 assert c['record_ids']==[sup.get(id,id) for id in bc[k]['record_ids']]
for x in D['new_records']:assert h(sr[x['record_id']])==x['record_sha256']
for id,v in D['external_record_dependencies'].items():assert h(sr[id])==v
observations=[]
for c in read(F/'production_observations.json')['cells']:
 p=F/c['source_pass_evidence']['path'];o=read(p);assert sha(p)==c['source_pass_evidence']['sha256'];k=(c['segment_id'],c['layer']);assert h(sc[k])==o['coverage_cell_sha256'];assert o['snapshot_sha256']==sha(F/'candidate_snapshot.json')
 for z in o['observations']:
  for id,v in z['record_hashes'].items():assert sr[id]['release_state']=='valid' and h(sr[id])==v
  for e in z['source_spans']:assert texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote']
 observations.append(dict(path=str(p),sha256=sha(p),ref=idrefs[c['segment_id']],layer=c['layer'],assessment=[z['assessment'] for z in o['observations']]))
assert len(observations)==46
boundedkeys={(c['segment_id'],c['layer']) for c in ORIG['coverage']};assert len(boundedkeys)==160
residual_cells=[dict(ref=idrefs[k[0]],layer=k[1],rationale=sc[k]['rationale']) for k in boundedkeys if 'anonymous precision argument' in sc[k]['rationale']]
residual_obs=[x for x in observations if any('anonymous precision argument' in a for a in x['assessment'])]
assert {x['layer'] for x in residual_cells}=={'structure','claims','questions','edges'} and len(residual_obs)==1
activebounded=[sr[sup.get(x['id'],x['id'])] for x in ORIG['records']];assert len(activebounded)==216
assert not any('anonymous precision argument' in json.dumps(x['content']) for x in activebounded)
find=dict(id='C3_P1_RESIDUAL',kind='active_coverage_observation_propagation',status='repair_required',finding='All14 typed supersessions resolve the voice ambiguity without forced normalization. Four current10b27 coverage rationales and the final questions observation still assert anonymous precision argument exclusively, so repair propagation remains incomplete.',cells=residual_cells,observations=residual_obs,requested_repair='Version an additional correction to those four active cell rationales, replacing exclusive anonymous wording with unmarked inference plus the established alternatives; update affected question observation and all hashes/bindings/dependency delta. Preserve claim/edge/structure records and all zero results. Do not rewrite original or intermediate freezes.')
checks=dict(native_correction_apply_pass=True,candidate_records_coverage_tails_reproduced=True,supersessions=14,positions=8,attributions=1,utterances=5,changed_cells=16,bounded_cells=160,bounded_active_records=216,producer_zero_cells=sum(not sc[k]['record_ids'] for k in boundedkeys),observations=46,new_cores=0,original_claims_edges_and_other_unsuperseded_records_unchanged=True,evidence_links_and_position_claim_conditions_unchanged=True,native_endpoint_layers_FKs_partitions_tails_valid=True,zero_cell_results_unchanged=True,original_comparison_and_input_hashes_unchanged=True,typed_repair_semantics_pass=True,propagation_complete=False,canonical_writes=0)
save('REPAIR_MAPPINGS.json',dict(checks=checks,supersessions=changes,changed_cells=delta['changed_coverage_cells'],observations=observations,residual=find,old_and_new_tails=dict(before=BASE['open_tails'],after=S['open_tails'])))
save('REPAIR_VERDICT.json',dict(status='C3_P1_TYPED_REPAIR_SUPPORTED_PROPAGATION_RESIDUAL_REPAIR_REQUIRED',checks=checks,original_candidate_sha256=sha(PD/'candidate_snapshot.json'),repair_candidate_sha256=sha(F/'candidate_snapshot.json'),correction_sha256=sha(F/'correction_proposal.json'),findings=[find],limitations=['Native recheck here applies exact correction to verified original candidate; owner full31+original+repair replay is separately reported, not newly claimed as my full-chain replay.','Original C3 verdict and all C2_R1/R1–R3/D1–D7, direction/granularity, context and exposure qualifications remain historical and effective.','No new source-only credit, canonical promotion, publication, admission or certification.','Intermediate repair draft remains preserved; final typed utterance removed its residual exclusive wording, but active coverage and question observation still need propagation.']))
inputs={str(p):sha(p) for p in F.rglob('*') if p.is_file()};inputs[str(source)]=sha(source);inputs[str(runner)]=sha(runner);inputs[str(PD/'candidate_snapshot.json')]=sha(PD/'candidate_snapshot.json');inputs[str(O.parent/'COMPARISON_FREEZE_MANIFEST.json')]=sha(O.parent/'COMPARISON_FREEZE_MANIFEST.json')
save('RECHECK_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=inputs,outputs={n:sha(O/n) for n in ['recheck.py','REPAIR_MAPPINGS.json','REPAIR_VERDICT.json']},canonical_writes=0))
print(json.dumps({n:sha(O/n) for n in ['REPAIR_MAPPINGS.json','REPAIR_VERDICT.json','RECHECK_FREEZE_MANIFEST.json']},indent=2))
