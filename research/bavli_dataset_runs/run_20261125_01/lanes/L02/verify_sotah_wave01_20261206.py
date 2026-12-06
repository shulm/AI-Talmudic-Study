"""Verify frozen publication and replay accepted proposals without canonical writes."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]/'research/bavli_production_v1'))
import runner as r
root=HERE/'sotah_20261206_wave01'
raw=(root/'PACKAGE_MANIFEST.json').read_bytes()
assert r.sha(raw)=='0250e09935a2f3774efebd42f07f9e91292f091b189015c313f66158c559e0c9'
manifest=json.loads(raw)
for name,h in manifest['files'].items():assert r.sha((root/name).read_bytes())==h,name
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
meta,segments=r.load(job)
assert meta==r.read(root/'JOB.json')
target=r.read(root/'snapshot.json');state=r.empty()
for h in target['proposals']:
    raw=(root/'accepted_proposals'/f'{h}.json').read_bytes();assert r.sha(raw)==h
    chain=state['proposals'];state=r.validate_apply(state,json.loads(raw),segments,meta);state['proposals']=chain+[h]
assert r.encoded(state)==r.encoded(target)
assert r.sha(r.encoded(state))==manifest['actual_snapshot_sha256']
assert r.report(state,segments)['completed_by_layer']==manifest['completed_by_layer']
export=r.read(root/'export/manifest.json')
for name,h in export['files'].items():assert r.sha((root/'export'/name).read_bytes())==h
assert all(not x['ml_eligible'] for x in state['records'])
print(json.dumps({'status':'PASS_FROZEN_PACKAGE_AND_FULL_REPLAY','snapshot_sha256':manifest['actual_snapshot_sha256'],'accepted_proposals':len(target['proposals']),'completed_per_layer':221,'full_tractate_admission':False}))
