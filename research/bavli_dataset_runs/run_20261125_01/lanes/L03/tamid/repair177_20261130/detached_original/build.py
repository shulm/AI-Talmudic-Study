"""Detached 177-P1/P2 relation preparation only. No canonical writes."""
import copy
import json
from pathlib import Path
import sys

REPO=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study')
sys.path.insert(0,str(REPO/'research/bavli_production_v1'))
import runner as r
sys.path.insert(0,str(REPO/'research/bavli_integration_release_v2'))
import admission
OUT=Path(__file__).resolve().parent
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid')
REVIEW=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126')
BASE='66c1f86a3685febbdbebe2cfea6c2803376c31ab65a2f0c5f1f202e00055d53d'
before=(JOB/'CURRENT.json').read_bytes();owner=(JOB/'OWNER.json').read_bytes()
assert json.loads(before)['snapshot_sha256']==BASE
assert json.loads(owner)==dict(owner='/root/tamid_continuation_20261129',epoch=2)
j,segs=r.load(JOB);state=r.current(JOB);byid={x['id']:x for x in state['records']}
refs={x['ref'].split(' ',1)[1]:x for x in segs.values()}
def emit(name,value):r.immutable(OUT/name,r.encoded(value))
def ev(ref):
    x=refs[ref];return dict(segment_id=x['id'],start_char=0,end_char=len(x['text']),quote=x['text'])

review_manifest=(REVIEW/'delegated177/hashes.json').read_bytes()
assert r.sha(review_manifest)=='e8eb6343a3d5b9364f3ff8c390b503629fed63dab9203ce1d8bce439d1bc9195'
for item in json.loads(review_manifest)['files']:
    raw=(REVIEW/'delegated177'/item['path']).read_bytes();assert len(raw)==item['bytes'] and r.sha(raw)==item['sha256']
    r.immutable(OUT/'review177'/item['path'],raw)
r.immutable(OUT/'review177/hashes.json',review_manifest)
r.immutable(OUT/'TAMID177_COMPARISON_INTAKE_181.json',(REVIEW/'TAMID177_COMPARISON_INTAKE_181.json').read_bytes())

specs=[
 ('tam177.repair.gates_objection','tam004.seven_gates','tam004.court_gates',['27a:10','27a:12','27a:13'],'177-P1',
  'The objection targets reading the five guarded gates as the total gate count. Abaye distinguishes unguarded gates and Rava gives competing tannaitic accounts; neither source is marked finally rejected.'),
 ('tam177.repair.arcade_east_objection','tam006.no_arcades','tam006.east',['28a:12','28b:3','28b:4'],'177-P2',
  'Local objection to the eastern arcade account; Rav Hisda resolves the apparent conflict by masonry construction. This is not a final rejection of the Mishnah.'),
 ('tam177.repair.arcade_west_objection','tam006.no_arcades','tam006.west',['28a:12','28b:3','28b:4'],'177-P2',
  'The same local objection applies to the western arcade account. Two directional endpoints preserve the existing granularity; they are not two independent objections or source occurrences.')]
records=[]
for rid,a,b,rr,finding,limit in specs:
    assert rid not in byid and byid[a]['release_state']==byid[b]['release_state']=='valid'
    assert byid[a]['layer']==byid[b]['layer']=='claims'
    assert not any(x['release_state']=='valid' and x['layer']=='edges' and x['content']['relation']=='objection' and x['content']['source_id']==a and x['content']['target_id']==b for x in state['records'])
    records.append(dict(id=rid,layer='edges',evidence=[ev(x) for x in rr],
        content=dict(source_id=a,target_id=b,relation='objection',explicitness='source_explicit'),
        origin='source_paraphrase',links=[a,b],uncertainty=[limit,'Detached nonblind repair preparation; exact-version independent review and coordinator authorization still required.']))
coverage=[]
# Only the two source locations where the objections occur receive updated edge-pass indexes.
locations={'27a:12':[records[0]['id']],'28b:3':[records[1]['id'],records[2]['id']]}
for ref,ids in locations.items():
    sid=refs[ref]['id'];old=next(c for c in state['coverage'] if c['segment_id']==sid and c['layer']=='edges')
    assert old['extraction_state']=='completed'
    cell=copy.deepcopy(old);cell.pop('proposal_execution',None)
    cell['record_ids']=sorted(set(cell['record_ids'])|set(ids));cell['extraction_result']='records_found'
    cell['rationale']+=' Bounded177-P1/P2 source-based omission correction adds the explicit local objection relation; existing answers and qualifications retained, no coverage credit added.'
    coverage.append(cell)
proposal=dict(schema_version=r.VERSION,tractate=j['tractate'],**json.loads(owner),source_sha256=j['source_sha256'],
    schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],
    execution=dict(route='interactive_agent',agent_id='/root/export_repair_20261130',model_id=None),
    records=records,coverage=coverage,open_tails=state['open_tails'])
candidate=r.validate_apply(copy.deepcopy(state),proposal,segs,j)
ph=r.sha(r.encoded(proposal));candidate['proposals']=state['proposals']+[ph]
assert {x['id']:x for x in candidate['records'] if x['id'] in byid}==byid
before_gate=admission.check_prerequisites(state['coverage'],segs)
gate=admission.check_prerequisites(candidate['coverage'],segs)
assert before_gate['pass'] and gate['pass'] and before_gate['completed_by_layer']==gate['completed_by_layer']
assert len(gate['completed_intersection'])==207
replayed=r.empty()
for h in state['proposals']:
    raw=(JOB/'proposals'/f'{h}.json').read_bytes();assert r.sha(raw)==h
    p=json.loads(raw);history=JOB/'ownership_history'/f"{p['epoch']}.json"
    expected=r.read(history) if history.exists() else json.loads(owner)
    assert expected==dict(owner=p['owner'],epoch=p['epoch'])
    prev=replayed['proposals'];replayed=r.validate_apply(replayed,p,segs,j);replayed['proposals']=prev+[h]
assert r.encoded(replayed)==r.encoded(state)
repeated=r.validate_apply(replayed,proposal,segs,j);repeated['proposals']=state['proposals']+[ph]
assert r.encoded(repeated)==r.encoded(candidate)
assert (JOB/'CURRENT.json').read_bytes()==before and (JOB/'OWNER.json').read_bytes()==owner

emit('PROPOSAL.json',proposal);emit('CANDIDATE_SNAPSHOT.json',candidate);emit('PREREQUISITES.json',gate)
emit('BASE_BINDING.json',dict(snapshot_sha256=BASE,owner=json.loads(owner),source_sha256=j['source_sha256'],
    source_manifest_sha256=r.sha((JOB/'source_manifest.json').read_bytes()),schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],
    runner_sha256=r.sha((REPO/'research/bavli_production_v1/runner.py').read_bytes()),prospective_gate_sha256=r.sha((REPO/'research/bavli_integration_release_v2/admission.py').read_bytes()),
    review_manifest_sha256=r.sha(review_manifest),intake181_sha256=r.sha((REVIEW/'TAMID177_COMPARISON_INTAKE_181.json').read_bytes())))
emit('REPAIR_ASSESSMENT.json',dict(exposure='Nonblind repair author saw177review and existing production before reading original source; no source-only credit',
    confirmed_findings=['177-P1','177-P2'],source_reading=['Tamid27a:8–27b:4','Tamid28a:9–28b:5'],
    changes=[dict(record_id=rid,source_id=a,target_id=b,source_refs=rr,finding=f,scope=limit) for rid,a,b,rr,f,limit in specs],
    preserved_resolutions=['tam004.abaye_answer','tam004.rava_answer','tam006.masonry_answer','tam006.masonry_east','tam006.masonry_west'],
    explicit_exclusions=[dict(finding='174-P1',status='CONTESTED; no repair or position taken;177-A1 withdrawal retained'),
      dict(finding='174-R4',status='Reader-side21 residual revision dependencies, not producer graph errors; no producer bulk correction. Separate reader applicability assessment remains with review lead')],
    preserved_reader_defects=['177-R1','177-R2','177-R3'],preserved_uncertainties=['177-U1','177-U2','177-U3'],
    current_unchanged=True,owner_unchanged=True,production_hold_retained=True,independent_recheck_required=True,admission=False,ml_eligible=False))
window=[]
for x in segs.values():
    ref=x['ref'].split(' ',1)[1];page,n=ref.split(':');n=int(n)
    if page=='27a' and n>=8 or page=='27b' and n<=4 or page=='28a' and n>=9 or page=='28b' and n<=5:window.append(x)
emit('SOURCE_WINDOW.json',window)
emit('VALIDATION.json',dict(status='PASS_DETACHED_ONLY',proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),
    full_historic_proposals_replayed=len(state['proposals']),detached_proposals_replayed=1,new_records=3,supersessions=0,
    original_records_byteequivalent=True,updated_existing_edge_coverage_cells=2,completed_intersection=207,source_coverage_added=0,
    prospective_prerequisites_pass=True,canonical_promoted=False,independent_review=False))
files=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=r.sha(p.read_bytes())) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='MANIFEST.json']
emit('MANIFEST.json',dict(status='DETACHED_PREPARATION_REQUIRES_INDEPENDENT_REVIEW_AND_COORDINATOR_AUTHORIZATION',files=files))
print(json.dumps(r.read(OUT/'VALIDATION.json'),sort_keys=True));print('manifest',r.sha((OUT/'MANIFEST.json').read_bytes()),'files',len(files))
