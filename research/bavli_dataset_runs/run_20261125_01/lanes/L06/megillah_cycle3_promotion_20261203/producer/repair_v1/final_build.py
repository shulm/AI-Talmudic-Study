import pathlib,sys,json,copy,hashlib,datetime
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
root=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_cycle3_detached_20261203');out=root/'repair_v1'/'final';out.mkdir(exist_ok=False);job=root.parent/'bavli_megillah';j,ss=r.load(job);r.authorize(job,'/root/bava_kamma_owner',2);actual=r.current(job);assert r.sha(r.encoded(actual))=='1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5'
compare=root.parent/'compare_megillah_cycle3_20261203';assert r.sha((compare/'REPAIR_REQUEST.json').read_bytes())=='e5c8d8bbd55e5f8e62286ab5dde831441f447f5b9e0ec5f208aa2ba08de201cf';assert r.sha((compare/'BOUNDED_VERDICT.json').read_bytes())=='8f5b7e7c615255040107727a5203261d203e9e0b57558aa46184376d001f1687'
originals={str(p):r.sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and (root/'repair_v1') not in p.parents};base=r.read(root/'candidate_snapshot.json');assert r.sha(r.encoded(base))=='d6d2038fea03bec176d6c26cacc0b836e7f81d22b83e1cd235f9170d9e44dd74';p0=r.read(root/'proposal.json');allrec={x['id']:x for x in base['records']};request=r.read(compare/'REPAIR_REQUEST.json')
for items in request['findings'][0]['source_evidence'].values():
 for e in items:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
for sid in {e['segment_id'] for items in request['findings'][0]['source_evidence'].values() for e in items}:print(ss[sid]['ref'],ss[sid]['text'])
scopes={'house':'רבי אבא בר כהנא','lionproof':'ריש לקיש','bearproof':'ריש לקיש','makhproof':'רבי אלעזר','roofproof':'רבי אלעזר','joycity':'רבא','confusion':'רבא','causative':'רבי אלעזר'}
qual='Named-prologue scope is established, but no speaker switch is marked for this embedded proof/inference. Named speaker continuation and anonymous editorial contribution remain alternatives; historical authorship is unestablished.'
recs=[];mapping={}
def revision(rid):
 x=copy.deepcopy(allrec[rid]);x={k:v for k,v in x.items() if k not in ['release_state','review_state','ml_eligible']};x['id']=rid.replace('mg32d_','mg32r1_');x['supersedes']=rid;x['uncertainty'].append(qual);mapping[rid]=x['id'];recs.append(x);return x
for k,n in scopes.items():
 x=revision('mg32d_p_'+k);x['content']['holder_candidates']=[n+' (prologue scope; possible continued voice)','anonymous editorial voice (alternative; not established)'];x['content']['local_status']='Asserted proof/inference within named prologue; exact speaking voice unresolved'
x=revision('mg32d_a_anon_10b_27');x['content']=dict(surface='ודיקא נמי',role='speaker',candidates=['רבי אלעזר (possible continuation)','anonymous editorial voice (alternative)'],scope='Unmarked inference after named Elazar distinction; neither historical voice established exclusively',transmission_chain=[])
for ref in ['10b_27','10b_28','11a_4','11a_6','11a_8']:
 x=revision('mg32d_u_'+ref);x['content']['textual_voice']=x['content']['textual_voice'].replace('and anonymous textual inference','and unmarked textual inference');x['content']['textual_voice']+='; embedded proof/inference may continue named speaker or be anonymous editorial voice, without marked switch';x['content']['discourse_role']=x['content']['discourse_role'].replace('anonymous precision argument','unmarked precision argument (Elazar continuation or anonymous editorial contribution)')
# Revision closure: no active links point to replaced positions/utterances/attribution in this proposal.
for x in allrec.values():
 if x.get('release_state')=='valid' and x['id'] not in mapping:
  c=x['content'];ds=x['links']+([c['claim_id']] if x['layer']=='positions' else [])+([c['source_id'],c['target_id']] if x['layer']=='edges' else [])
  assert not set(ds)&set(mapping),(x['id'],'needs dependent revision')
coverage=[]
for cell in p0['coverage']:
 if set(cell['record_ids'])&set(mapping) or (cell['layer']=='reconciliation' and any(ss[e['segment_id']]['ref'].replace('Megillah ','').replace(':','_') in ['10b_27','10b_28','11a_4','11a_6','11a_8'] for x in recs for e in x['evidence'] if e['segment_id']==cell['segment_id'])):
  c=copy.deepcopy(cell);c['record_ids']=[mapping.get(k,k) for k in c['record_ids']];c['rationale']=c['rationale'].replace('anonymous precision argument','unmarked precision argument').replace('Rabbi Elazar and anonymous textual inference','Rabbi Elazar and unmarked textual inference');c['rationale']+=' C3_P1: '+qual;coverage.append(c)
p={k:copy.deepcopy(v) for k,v in p0.items() if k not in ['records','coverage']};p.update(records=recs,coverage=coverage,open_tails=base['open_tails']);r.immutable(out/'correction_proposal.json',r.encoded(p));ph=r.sha((out/'correction_proposal.json').read_bytes());candidate=r.validate_apply(base,p,ss,j);candidate['proposals']=base['proposals']+[ph];sh=r.sha(r.encoded(candidate));r.immutable(out/'candidate_snapshot.json',r.encoded(candidate))
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'};hashes={k:digest(v) for k,v in active.items()};cells={(c['segment_id'],c['layer']):c for c in candidate['coverage']};changed={(c['segment_id'],c['layer']) for c in coverage};obs=[]
for row in r.read(root/'production_observations.json')['cells']:
 oldfinding=r.read(root/row['source_pass_evidence']['path']);x=copy.deepcopy(oldfinding);key=x['segment_id'],x['layer'];cell=cells[key];scope={k:v for k,v in active.items() if any(e['segment_id']==key[0] for e in v['evidence'])};matched={k:hashes[k] for k,v in scope.items() if key[1]=='reconciliation' or v['layer']==key[1]};x.update(snapshot_sha256=sh,proposal_sha256=ph if key in changed else r.sha((root/'proposal.json').read_bytes()),coverage_cell_sha256=digest(cell));x['limitations']+=' Post-review C3_P1 qualification phase; original source-only first reading preserved.'
 if key in changed:
  x['observed_features']=[s.replace('anonymous precision argument','unmarked precision argument')+' '+qual for s in x['observed_features']]
 for item in x['observations']:
  item['record_hashes']=matched
  if key in changed:item['assessment']=item['assessment'].replace('anonymous precision argument','unmarked precision argument')+' '+qual
 if key[1]=='reconciliation':x['checked_record_hashes']={k:hashes[k] for k in scope}
 path=out/row['source_pass_evidence']['path'];r.immutable(path,r.encoded(x));obs.append(dict(segment_id=key[0],layer=key[1],source_pass_evidence=dict(path=path.relative_to(out).as_posix(),sha256=r.sha(path.read_bytes()))))
now=datetime.datetime.now(datetime.timezone.utc).isoformat();r.immutable(out/'production_observations.json',r.encoded(dict(kind='post_review_corrected_source_observations',candidate_snapshot_sha256=sh,correction_proposal_sha256=ph,original_proposal_sha256=r.sha((root/'proposal.json').read_bytes()),cells=obs,phase='post-review',frozen_at=now)))
deps=copy.deepcopy(r.read(root/'dependencies.json'));deps.update(candidate_snapshot_sha256=sh,proposal_sha256=ph,base_snapshot_sha256=r.sha(r.encoded(base)),phase='post-review C3_P1',frozen_at=now)
combined=[x for x in active.values() if x['id'].startswith(('mg32d_','mg32r1_'))];deps['new_records']=[dict(record_id=x['id'],record_sha256=hashes[x['id']],layer=x['layer'],source_ids=sorted({e['segment_id'] for e in x['evidence']}),dependencies=sorted(set(x['links']+([x['content']['claim_id']] if x['layer']=='positions' else [])+([x['content']['source_id'],x['content']['target_id']] if x['layer']=='edges' else []))),uncertainty=x['uncertainty']) for x in combined];deps['correction_mapping']=mapping;r.immutable(out/'dependencies.json',r.encoded(deps))
r.immutable(out/'correction_mapping.json',r.encoded(dict(finding='C3_P1',supersession=mapping,claims_and_argument_edges_unchanged=True,new_cores=0,source_evidence=request['findings'][0]['source_evidence'],qualification=qual,originals=originals)))
f=dict(phase='post-review C3_P1',base_snapshot_sha256=r.sha(r.encoded(base)),correction_proposal_sha256=ph,candidate_snapshot_sha256=sh,production_observations_sha256=r.sha((out/'production_observations.json').read_bytes()),dependencies_sha256=r.sha((out/'dependencies.json').read_bytes()),correction_mapping_sha256=r.sha((out/'correction_mapping.json').read_bytes()),frozen_at=now,reader_artifacts_accessed=False,canonical_mutations=0);r.immutable(out/'FREEZE.json',r.encoded(f));print(json.dumps(f));print('revisions',len(recs),'cells',len(coverage))
