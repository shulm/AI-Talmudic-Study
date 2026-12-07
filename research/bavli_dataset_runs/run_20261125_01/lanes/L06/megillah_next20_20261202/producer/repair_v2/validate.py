import sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
root=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_next20_detached_20261202');out=root/'repair_v2';job=root.parent/'bavli_megillah';j,ss=r.load(job);base=r.current(job);f=r.read(out/'FREEZE.json');r.need(r.sha(r.encoded(base))==f['base_snapshot_sha256'],'canonical base');r.authorize(job,'/root/bava_kamma_owner',2)
s=r.empty()
for h in base['proposals']:
 raw=(job/'proposals'/(h+'.json')).read_bytes();r.need(r.sha(raw)==h,'history hash');s=r.validate_apply(s,json.loads(raw),ss,j);s['proposals']=s['proposals']+[h]
r.need(r.encoded(s)==r.encoded(base),'history replay')
origin={}
for path,h in [(root/'proposal.json',f['original_proposal_sha256']),(out/'correction_proposal.json',f['correction_proposal_sha256'])]:
 r.need(r.sha(path.read_bytes())==h,'proposal hash');p=r.read(path);s=r.validate_apply(s,p,ss,j);s['proposals']=s['proposals']+[h]
 for c in p['coverage']:origin[c['segment_id'],c['layer']]=(h,dict(c,proposal_execution=p['execution']))
r.need(r.sha(r.encoded(s))==f['candidate_snapshot_sha256'],'corrected detached replay')
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
allrecs={x['id']:x for x in s['records']};valid={k:v for k,v in allrecs.items() if v['release_state']=='valid'};hashes={k:digest(v) for k,v in valid.items()};required={k for k,(h,c) in origin.items() if k[1]=='reconciliation' or not c['record_ids']};ob=r.read(out/'production_observations.json');r.need(r.sha((out/'production_observations.json').read_bytes())==f['production_observations_sha256'],'observations hash');r.need({(x['segment_id'],x['layer']) for x in ob['cells']}==required,'omission required set')
for row in ob['cells']:
 ref=row['source_pass_evidence'];path=out/ref['path'];r.need(r.sha(path.read_bytes())==ref['sha256'],'leaf hash');x=r.read(path);key=x['segment_id'],x['layer'];h,c=origin[key];text=ss[key[0]]['text'];r.need(x['quote']==text[x['start']:x['end']],'source quote');r.need(x['proposal_sha256']==h and x['coverage_cell_sha256']==digest(c) and x['snapshot_sha256']==f['candidate_snapshot_sha256'],'observation provenance')
 for o in x['observations']:
  for k,v in o['record_hashes'].items():r.need(hashes.get(k)==v and any(e['segment_id']==key[0] for e in valid[k]['evidence']),'observation record')
 if key[1]=='reconciliation':r.need(x['checked_record_hashes']=={k:hashes[k] for k,v in valid.items() if any(e['segment_id']==key[0] for e in v['evidence'])},'reconciliation exact inventory')
deps=r.read(out/'dependencies.json');r.need(r.sha((out/'dependencies.json').read_bytes())==f['dependency_inventory_sha256'],'dependency hash')
for x in deps['new_records']:
 r.need(x['record_sha256']==digest(allrecs[x['record_id']]),'record hash');r.need(x['release_state']==allrecs[x['record_id']]['release_state'],'status')
 if x['release_state']=='valid':r.need(all(y in valid for y in x['dependencies']),'active dependency')
for rel,h in r.read(out/'original_file_hashes.json').items():r.need(r.sha((root/rel).read_bytes())==h,'original modified '+rel)
first=r.read(root/'proposal.json');correction=r.read(out/'correction_proposal.json');core={c['segment_id'] for c in first['coverage']};r.need(len(core)==20 and len(origin)==160,'exact20 scope');r.need({c['segment_id'] for c in correction['coverage']}<=core,'correction outside scope');r.need(len(correction['records'])==9,'repair record count')
for oldid in ['mg29d_c_yehoshuafood','mg29d_p_yehoshuafood','mg29d_e_foodreason']:r.need(allrecs[oldid]['release_state']=='superseded','missing supersession')
for k in ['mg29d_e_sameauthority','mg29d_q_ravina','mg29d_c_replacementtannaim']:r.need(k in valid,'lost original reasoning')
export=out/'detached_export';export.mkdir(exist_ok=True)
for name,data in [('records.json',s['records']),('coverage.json',s['coverage']),('correction_records.json',correction['records']),('core_coverage.json',[c for c in s['coverage'] if c['segment_id'] in core])]:r.immutable(export/name,r.encoded(data))
m=dict(kind='post_review_detached_export',candidate_snapshot_sha256=f['candidate_snapshot_sha256'],original_proposal_sha256=f['original_proposal_sha256'],correction_proposal_sha256=f['correction_proposal_sha256'],files={x.name:r.sha(x.read_bytes()) for x in sorted(export.iterdir()) if x.is_file() and x.name!='manifest.json'},canonical_promotion=False);r.immutable(export/'manifest.json',r.encoded(m))
validation=dict(status='PASS_POST_REVIEW_DETACHED_ONLY',base_snapshot_sha256=f['base_snapshot_sha256'],candidate_snapshot_sha256=f['candidate_snapshot_sha256'],canonical_unchanged=r.sha(r.encoded(r.current(job)))==f['base_snapshot_sha256'],owner_unchanged=r.read(job/'OWNER.json')==dict(owner='/root/bava_kamma_owner',epoch=2),original_files_unchanged=True,original_core_count=20,new_cores=0,corrected_cells=len(correction['coverage']),new_records=9,superseded_records=3,active_required_observation_cells=len(required),historical_plus_two_detached_proposals_replayed=True,source_evidence_and_dependencies_valid=True,export_manifest_sha256=r.sha((export/'manifest.json').read_bytes()),pending='Independent P1/P2/P3 exact-version recheck; no admission or canonical promotion authorized',independent_review_credit=False,ml_eligible=False)
r.immutable(out/'validation.json',r.encoded(validation));print(validation);print('validation_sha256',r.sha((out/'validation.json').read_bytes()));print('freeze_sha256',r.sha((out/'FREEZE.json').read_bytes()))
