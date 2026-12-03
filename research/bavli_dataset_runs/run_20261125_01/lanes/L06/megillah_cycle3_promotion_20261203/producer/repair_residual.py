import pathlib,sys,json,copy,hashlib,datetime
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
root=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_cycle3_detached_20261203');prior=root/'repair_v1/final';out=root/'repair_v2';out.mkdir(exist_ok=False);job=root.parent/'bavli_megillah';j,ss=r.load(job);r.authorize(job,'/root/bava_kamma_owner',2);actual=r.current(job);actualhash=r.sha(r.encoded(actual));assert actualhash=='1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5'
vpath=root.parent/'compare_megillah_cycle3_20261203/repair_recheck/REPAIR_VERDICT.json';assert r.sha(vpath.read_bytes())=='c273bf09190f0d6eb0e330d43426063133569b56fb44661a5dd9e7630e017965';base=r.read(prior/'candidate_snapshot.json');assert r.sha(r.encoded(base))=='0adae139e679587f3d558e2e0f92c5925781ee29efc1f14c01aa35aab73b9c82'
originals={str(p):r.sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and out not in p.parents};sid='seg_9109798abb2f050a7c2b';print(ss[sid]['ref'],ss[sid]['text']);replacement='unmarked precision argument (continued Elazar voice or anonymous editorial contribution; no marked speaker switch establishes either exclusively)'
coverage=[]
for c in base['coverage']:
 if c['segment_id']==sid and c['layer'] in ['structure','claims','questions','edges']:
  x={k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'};assert 'anonymous precision argument' in x['rationale'];x['rationale']=x['rationale'].replace('anonymous precision argument',replacement);coverage.append(x)
assert len(coverage)==4
p={k:copy.deepcopy(v) for k,v in r.read(prior/'correction_proposal.json').items() if k not in ['records','coverage']};p.update(records=[],coverage=coverage,open_tails=base['open_tails']);r.immutable(out/'correction_proposal.json',r.encoded(p));ph=r.sha((out/'correction_proposal.json').read_bytes());candidate=r.validate_apply(base,p,ss,j);candidate['proposals']=base['proposals']+[ph];sh=r.sha(r.encoded(candidate));r.immutable(out/'candidate_snapshot.json',r.encoded(candidate))
digest=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest();cells={(c['segment_id'],c['layer']):c for c in candidate['coverage']};changed={(c['segment_id'],c['layer']) for c in coverage};obs=[]
for row in r.read(prior/'production_observations.json')['cells']:
 x=r.read(prior/row['source_pass_evidence']['path']);key=x['segment_id'],x['layer'];x['snapshot_sha256']=sh;x['coverage_cell_sha256']=digest(cells[key])
 if key in changed:
  x['proposal_sha256']=ph;x['observed_features']=[a.replace('anonymous precision argument',replacement) for a in x['observed_features']]
  for item in x['observations']:item['assessment']=item['assessment'].replace('anonymous precision argument',replacement)
 path=out/row['source_pass_evidence']['path'];r.immutable(path,r.encoded(x));obs.append(dict(segment_id=key[0],layer=key[1],source_pass_evidence=dict(path=path.relative_to(out).as_posix(),sha256=r.sha(path.read_bytes()))))
now=datetime.datetime.now(datetime.timezone.utc).isoformat();r.immutable(out/'production_observations.json',r.encoded(dict(kind='post_review_residual_corrected_observations',candidate_snapshot_sha256=sh,correction_proposal_sha256=ph,cells=obs,frozen_at=now,phase='C3_P1_RESIDUAL post-review')))
deps=r.read(prior/'dependencies.json');deps.update(base_snapshot_sha256=r.sha(r.encoded(base)),candidate_snapshot_sha256=sh,proposal_sha256=ph,phase='post-review C3_P1_RESIDUAL coverage-only',frozen_at=now);r.immutable(out/'dependencies.json',r.encoded(deps))
delta=dict(finding='C3_P1_RESIDUAL',records_delta=0,cores_delta=0,typed_records_and_tails_unchanged=True,coverage_changes=[dict(before=next(z for z in base['coverage'] if z['segment_id']==c['segment_id'] and z['layer']==c['layer']),after=cells[(c['segment_id'],c['layer'])]) for c in coverage],observation_change='10b27 questions source observation qualifies voice alternatives; all46 snapshot hashes rebound, only changed cell native origin updates to this proposal.',dependency_change='Native record dependency inventory unchanged; candidate/proposal/base pins updated.',preserved_artifacts=originals,reader_artifacts_accessed=False);r.immutable(out/'SEMANTIC_DEPENDENCY_DELTA.json',r.encoded(delta))
f=dict(phase='post-review C3_P1_RESIDUAL',base_snapshot_sha256=r.sha(r.encoded(base)),correction_proposal_sha256=ph,candidate_snapshot_sha256=sh,production_observations_sha256=r.sha((out/'production_observations.json').read_bytes()),dependencies_sha256=r.sha((out/'dependencies.json').read_bytes()),delta_sha256=r.sha((out/'SEMANTIC_DEPENDENCY_DELTA.json').read_bytes()),frozen_at=now,canonical_mutations=0,reader_artifacts_accessed=False);r.immutable(out/'FREEZE.json',r.encoded(f))
# Full historical and three-detached-proposal replay.
s=r.empty();chain=[]
for h in actual['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;prev=s['proposals'];s=r.validate_apply(s,r.read(path),ss,j);s['proposals']=prev+[h]
assert r.encoded(s)==r.encoded(actual)
for path in [root/'proposal.json',prior/'correction_proposal.json',out/'correction_proposal.json']:
 h=r.sha(path.read_bytes());prev=s['proposals'];s=r.validate_apply(s,r.read(path),ss,j);s['proposals']=prev+[h];chain.append(h)
assert r.encoded(s)==r.encoded(candidate);assert len(s['proposals'])==34;assert s['records']==base['records'] and s['open_tails']==base['open_tails'];assert all(v==380 for v in r.report(s,ss)['completed_by_layer'].values());assert not any('anonymous precision argument' in c['rationale'] for c in s['coverage'] if c['segment_id']==sid)
active={x['id']:x for x in s['records'] if x['release_state']=='valid'};origins={}
for path in [root/'proposal.json',prior/'correction_proposal.json',out/'correction_proposal.json']:
 for c in r.read(path)['coverage']:origins[(c['segment_id'],c['layer'])]=r.sha(path.read_bytes())
required={(c['segment_id'],c['layer']) for c in r.read(root/'proposal.json')['coverage'] if c['layer']=='reconciliation' or not c['record_ids']};assert {(x['segment_id'],x['layer']) for x in obs}==required
for row in obs:
 path=out/row['source_pass_evidence']['path'];assert r.sha(path.read_bytes())==row['source_pass_evidence']['sha256'];x=r.read(path);key=x['segment_id'],x['layer'];assert x['snapshot_sha256']==sh and x['proposal_sha256']==origins[key] and x['coverage_cell_sha256']==digest(cells[key]);assert ss[key[0]]['text'][x['start']:x['end']]==x['quote'];scope={k:v for k,v in active.items() if any(e['segment_id']==key[0] for e in v['evidence'])}
 for item in x['observations']:assert item['record_hashes']=={k:digest(v) for k,v in scope.items() if key[1]=='reconciliation' or v['layer']==key[1]}
 if key[0]==sid:
  assert all('anonymous precision argument' not in a for a in x['observed_features']);assert all('anonymous precision argument' not in a['assessment'] for a in x['observations'])
 if key[1]=='reconciliation':assert x['checked_record_hashes']=={k:digest(v) for k,v in scope.items()}
for row in deps['new_records']:
 x=active[row['record_id']];c=x['content'];expected=sorted(set(x['links']+([c['claim_id']] if x['layer']=='positions' else [])+([c['source_id'],c['target_id']] if x['layer']=='edges' else [])));assert row['record_sha256']==digest(x) and row['dependencies']==expected;assert all(k in active for k in expected)
for k,h in deps['external_record_dependencies'].items():assert digest(active[k])==h
assert all(r.sha(pathlib.Path(p).read_bytes())==h for p,h in originals.items());assert r.sha(r.encoded(r.current(job)))==actualhash;r.authorize(job,'/root/bava_kamma_owner',2)
report=dict(status='PASS_DETACHED_RESIDUAL_REPAIR_ONLY',historical_proposals=31,detached_chain=chain,candidate_snapshot_sha256=sh,records_added=0,cores_added=0,changed_coverage_cells=4,observations=46,full_native_replay=True,typed_graph_and_tails_unchanged=True,all_observation_native_origin_bindings_valid=True,no_exclusive_anonymous_precision_in_active_core_rationales_or_observations=True,exact_dependencies_valid=True,canonical_unchanged=True,originals_unchanged=True,independent_recheck='pending',admission=False,ml_eligible=False);r.immutable(out/'validation.json',r.encoded(report));r.immutable(out/'ARTIFACT_MANIFEST.json',r.encoded(dict(files={p.relative_to(out).as_posix():r.sha(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='ARTIFACT_MANIFEST.json'})));print(json.dumps(f));print(json.dumps({n:r.sha((out/n).read_bytes()) for n in ['FREEZE.json','validation.json','ARTIFACT_MANIFEST.json']}))
