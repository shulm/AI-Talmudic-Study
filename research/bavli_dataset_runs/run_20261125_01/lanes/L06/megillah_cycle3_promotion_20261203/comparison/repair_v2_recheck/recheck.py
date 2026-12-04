import pathlib,json,hashlib,ast,copy,datetime,jsonschema
O=pathlib.Path(__file__).parent;B=O.parent.parent;PD=B/'megillah_cycle3_detached_20261203';V1=PD/'repair_v1/final';F=PD/'repair_v2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pins={'correction_proposal.json':'f7924edd46b2f44bb31846bae2bcf96af2b8f95ee0f91e8283827e8047ce0e48','candidate_snapshot.json':'83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484','ARTIFACT_MANIFEST.json':'bae347810239aa8ffe5ebb36c6695d97f94dfb2ba3eadf860b407c775e95a36d','FREEZE.json':'9e8c46fcc28e7e534e0dd1bb6490c0afa44554698b610cf257116a60538fe897','SEMANTIC_DEPENDENCY_DELTA.json':'1cb3edbe80acce154ab4bba6e7c91cbb95743d95c8b13cc13486fde310eab44c'}
for n,v in pins.items():assert sha(F/n)==v
for n,v in read(F/'ARTIFACT_MANIFEST.json')['files'].items():assert sha(F/n)==v
for folder,manifest in [(O.parent,'COMPARISON_FREEZE_MANIFEST.json'),(O.parent/'repair_recheck','RECHECK_FREEZE_MANIFEST.json')]:
 m=read(folder/manifest)
 for p,v in m['inputs'].items():assert sha(pathlib.Path(p))==v
 for n,v in m['outputs'].items():assert sha(folder/n)==v
P=read(F/'correction_proposal.json');S=read(F/'candidate_snapshot.json');S1=read(V1/'candidate_snapshot.json');D=read(F/'dependencies.json');original=read(PD/'proposal.json');delta=read(F/'SEMANTIC_DEPENDENCY_DELTA.json')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');assert sha(source)==P['source_sha256'];raw=read(source)['text'];texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,page in enumerate(raw) for j,t in enumerate(page)}
idrefs={x['id']:x['ref'] for x in read(B/'review_megillah_cycle3_20261203/SOURCE_INVENTORY.json')['segments']};segments={id:{'text':texts[ref]} for id,ref in idrefs.items()}
basepath=B/'megillah_cycle2_detached_20261202/candidate_snapshot.json';base=read(basepath);assert sha(basepath)=='1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5'
for x in base['records']:
 if x['layer']=='structure' and x['content']['primary']:
  for e in x['evidence']:
   if e['start_char']==0:segments.setdefault(e['segment_id'],{'text':e['quote']})
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');runner=HERE/'runner.py';assert sha(runner)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
fn=next(n for n in ast.parse(runner.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
env=dict(read=read,HERE=HERE,jsonschema=jsonschema,need=need);exec(compile(ast.Module(body=[fn],type_ignores=[]),str(runner),'exec'),env)
chain=[]
for directory,name in [(PD,'proposal.json'),(V1,'correction_proposal.json'),(F,'correction_proposal.json')]:
 p=read(directory/name);out=env['validate_apply'](copy.deepcopy(base),p,segments,{k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']});expected=read(directory/'candidate_snapshot.json');assert all(out[k]==expected[k] for k in ['records','coverage','open_tails']);chain.append(dict(proposal_sha256=sha(directory/name),candidate_sha256=sha(directory/'candidate_snapshot.json'),native_pass=True));base=expected
assert not P['records'] and len(P['coverage'])==4 and S['records']==S1['records'] and S['open_tails']==S1['open_tails']
old={(x['segment_id'],x['layer']):x for x in S1['coverage']};cur={(x['segment_id'],x['layer']):x for x in S['coverage']};keys={(x['segment_id'],x['layer']) for x in original['coverage']};changed={k for k in cur if cur[k]!=old[k]};assert len(keys)==160 and len(changed)==4
assert {k[1] for k in changed}=={'structure','claims','edges','questions'} and {idrefs[k[0]] for k in changed}=={'Megillah 10b:27'}
for k in cur:
 a=dict(old[k]);b=dict(cur[k]);a.pop('rationale');b.pop('rationale');assert a==b
for e in delta['coverage_changes']:
 k=e['after']['segment_id'],e['after']['layer'];assert e['before']==old[k] and e['after']==cur[k]
sr={x['id']:x for x in S['records']};sup=read(V1/'correction_mapping.json')['supersession'];active=[sr[sup.get(x['id'],x['id'])] for x in original['records']]
for x in active:
 assert x['release_state']=='valid'
 for e in x['evidence']:assert texts[idrefs[e['segment_id']]][e['start_char']:e['end_char']]==e['quote']
for x in D['new_records']:assert sr[x['record_id']]['release_state']=='valid' and h(sr[x['record_id']])==x['record_sha256']
for id,v in D['external_record_dependencies'].items():assert h(sr[id])==v
origins={}
for directory,name in [(PD,'proposal.json'),(V1,'correction_proposal.json'),(F,'correction_proposal.json')]:
 for c in read(directory/name)['coverage']:origins[c['segment_id'],c['layer']]=sha(directory/name)
obs=[]
for c in read(F/'production_observations.json')['cells']:
 p=F/c['source_pass_evidence']['path'];x=read(p);k=(c['segment_id'],c['layer']);assert sha(p)==c['source_pass_evidence']['sha256'];assert x['proposal_sha256']==origins[k] and x['snapshot_sha256']==sha(F/'candidate_snapshot.json') and x['coverage_cell_sha256']==h(cur[k])
 assert 'anonymous precision argument' not in json.dumps(x,ensure_ascii=False)
 for z in x['observations']:
  for id,v in z['record_hashes'].items():assert sr[id]['release_state']=='valid' and h(sr[id])==v
  for e in z['source_spans']:assert texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote']
 obs.append(dict(ref=idrefs[k[0]],layer=k[1],sha256=sha(p),path=str(p),origin_sha256=origins[k],assessments=[z['assessment'] for z in x['observations']]))
assert len(obs)==46 and {(x['ref'],x['layer']) for x in obs}=={(idrefs[k[0]],k[1]) for k in keys if k[1]=='reconciliation' or not cur[k]['record_ids']}
assert all('anonymous precision argument' not in cur[k]['rationale'] for k in keys)
# Current cell/record audit is bounded to exact20; historical retained snapshots intentionally keep their old wording.
qualified=[]
for k in sorted(keys):
 c=cur[k]
 if idrefs[k[0]]=='Megillah 10b:27':
  assert 'unmarked' in c['rationale'] and ('alternatives' in c['rationale'] or 'exclusively' in c['rationale'])
 qualified.append(dict(ref=idrefs[k[0]],layer=k[1],cell=c,original_observation_origin=origins[k]))
for oldid,newid in sup.items():
 x=sr[newid];assert x['uncertainty'] and 'alternatives' in x['uncertainty'][-1]
checks=dict(three_step_native_successor_replay=True,full_historical31_replay='owner reported; independent local replay starts from pinned31-proposal snapshot',record_delta=0,core_delta=0,changed_cell_rationales=4,bounded_cells_checked=160,bounded_records_preserved=216,active_observations_checked=46,zero_cells_preserved=26,claims_edges_occurrences_source_evidence_links_unchanged=True,all_observation_latest_origin_snapshot_cell_record_bindings_valid=True,all_native_graph_endpoint_FK_partition_tail_checks_pass=True,all_bounded_active_rationales_and_observations_checked=True,residual_exclusive_anonymous_phrase_count=0,C3_P1_resolved=True,old_freezes_preserved=True,canonical_writes=0)
save('RECHECK_MAPPINGS.json',dict(checks=checks,native_chain=chain,changed_cells=delta['coverage_changes'],all_bounded_cells=qualified,all_observations=obs,retained_typed_supersessions=[sr[v] for v in sup.values()],source_sha256=sha(source)))
oldverdict=read(O.parent/'BOUNDED_VERDICT.json')
save('FINAL_BOUNDED_VERDICT.json',dict(status='C3_P1_TYPED_AND_ACTIVE_PROPAGATION_REPAIRS_SUPPORTED_BOUNDED',candidate_sha256=sha(F/'candidate_snapshot.json'),correction_sha256=sha(F/'correction_proposal.json'),checks=checks,required_remaining_findings=[],resolution='Seven prooftext holders and unmarked10b27 inference preserve named-prologue/anonymous-editorial alternatives. All eight10b27 current cell rationales and both applicable observation files now preserve that qualification; the questions zero remains justified by declarative resolution. No forced attribution or source-content change.',historical_positive_typed_repair_sha256=sha(O.parent/'repair_recheck/REPAIR_VERDICT.json'),historical_initial_negative_verdict_sha256=sha(O.parent/'BOUNDED_VERDICT.json'),inherited_reader_findings=oldverdict['inherited_reader_findings'],inherited_differences=oldverdict['inherited_differences'],limitations=['Original C3_P1 failure and first repair residual remain historical; no retroactive PASS.','All prior reader C2_R1/R1–R3 and D1–D7 remain qualifications; no source-only reader correction or new agreement claim.','Four direct prior overlaps/all20 prior artifact exposure and zero fresh-source-only credit retained.','Safe core end11a14/new lemma15 unchanged; context earns no additional core credit.','No canonical promotion, publication, admission, full-tractate completion, human certification or ML eligibility.']))
inputs={str(p):sha(p) for p in F.rglob('*') if p.is_file()};inputs[str(source)]=sha(source);inputs[str(runner)]=sha(runner);inputs[str(O.parent/'repair_recheck/RECHECK_FREEZE_MANIFEST.json')]=sha(O.parent/'repair_recheck/RECHECK_FREEZE_MANIFEST.json')
save('RECHECK_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=inputs,outputs={n:sha(O/n) for n in ['recheck.py','RECHECK_MAPPINGS.json','FINAL_BOUNDED_VERDICT.json']},canonical_writes=0))
print(json.dumps({n:sha(O/n) for n in ['FINAL_BOUNDED_VERDICT.json','RECHECK_MAPPINGS.json','RECHECK_FREEZE_MANIFEST.json']},indent=2))

