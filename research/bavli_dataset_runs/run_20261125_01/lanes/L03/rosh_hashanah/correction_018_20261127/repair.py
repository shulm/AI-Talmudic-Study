import sys,json,copy
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_rosh_hashanah');BASE='616852734b13eb9f5d2ef8684baab242f51dae7b9f89de64a5c776f06d67395c';REVIEW=OUT.parent.parent/'rh_next20_018_review_20261127/comparison'
job,segs=runner.load(J);runner.authorize(J,'L03/rosh_hashanah',3);state=runner.current(J);assert runner.sha(runner.encoded(state))==BASE
old={r['id']:r for r in state['records']};S={s['ref']:s for s in segs.values()}
p={k:job[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/rosh_hashanah',epoch=3,execution={'route':'interactive_agent','agent_id':'/root/rosh_hashanah','model_id':None},records=[],coverage=[],open_tails=state['open_tails'])
a='rh.e3.b018.yitzhak_shmuel';b='rh.e3.b018.fix1.yitzhak_shmuel';r=copy.deepcopy(old[a]);r['id']=b;r['supersedes']=a
for k in ['review_state','release_state','ml_eligible']:r.pop(k,None)
r['uncertainty'].append('Printed א״ר abbreviates the title; Rabbi in candidates and chain is a conventional/contextual expansion, not a title spelled out at this occurrence. Preserve Yitzhak bar Nahmani→Shmuel report; do not force Rav instead.')
p['records']=[r]
for c in state['coverage']:
 if a in c['record_ids']:
  c=copy.deepcopy(c);c.pop('proposal_execution',None);c['record_ids']=[b if x==a else x for x in c['record_ids']];c['rationale']+=' Independent RH018-01 correction: raw א״ר title expansion is explicitly qualified; chain unchanged.';p['coverage'].append(c)
assert len(p['coverage'])==1;runner.validate_apply(state,p,segs,job);runner.immutable(OUT/'PROPOSAL.json',runner.encoded(p))
runner.immutable(OUT/'PROMOTION.json',runner.encoded(runner.submit(J,OUT/'PROPOSAL.json','L03/rosh_hashanah',3)))
replay=runner.replay(J);assert replay['completed_by_layer']=={k:322 for k in runner.LAYERS};runner.immutable(OUT/'REPLAY.json',runner.encoded(replay))
ep=J/'exports/correction_018_20261127';runner.immutable(OUT/'EXPORT.json',runner.encoded(runner.export(J,ep)))
response={'status':'TARGETED_CORRECTION_PENDING_INDEPENDENT_RECHECK','base_snapshot_sha256':BASE,'snapshot_sha256':replay['snapshot_sha256'],'proposal_sha256':runner.sha((OUT/'PROPOSAL.json').read_bytes()),'finding_sha256':runner.sha((REVIEW/'FINDINGS.json').read_bytes()),'finding_id':'RH018-01','disposition':'One immutable attribution revision qualifies abbreviated title expansion; source surface and correct Yitzhak bar Nahmani to Shmuel chain remain unchanged.','revised_id':b,'superseded_id':a,'new_rows':1,'superseded_rows':1,'coverage_cells_refreshed':1,'completed_by_layer':replay['completed_by_layer'],'independent_review_seen':True,'independent_acceptance_pending':True,'source_sha256':job['source_sha256'],'export_path':str(ep),'export_manifest_sha256':runner.sha((ep/'manifest.json').read_bytes()),'next_ref':'Rosh Hashanah13b:12','next_source_index':[25,11],'open_tails':state['open_tails'],'remaining_per_layer':703,'ml_eligible':False,'all_demanding_tasks':False,'tractate_delivered':False,'resume':'Independent exact recheck of this correction; next production under coordinator instructions at13b12, reusing Shmuel context through14a5 and extending mixing primary immutably.','committed':False}
runner.immutable(OUT/'RESPONSE.json',runner.encoded(response));runner.immutable(OUT/'RESUME.md',(response['resume']+'\nExact snapshot '+response['snapshot_sha256']+'; proposal '+response['proposal_sha256']+'\n322/1025 per layer,703remain. Next13b12[25,11];ownerL03/rosh_hashanah epoch3. One attribution caveat,onecoveragecell; independent recheck pending.\n').encode())
m={f.name:runner.sha(f.read_bytes()) for f in OUT.iterdir() if f.is_file() and f.name!='MANIFEST.json'};runner.immutable(OUT/'MANIFEST.json',runner.encoded(m));print(json.dumps({'snapshot':response['snapshot_sha256'],'proposal':response['proposal_sha256'],'response':m['RESPONSE.json'],'manifest':runner.sha((OUT/'MANIFEST.json').read_bytes())}))
