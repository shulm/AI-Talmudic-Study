"""Read-only replay of bounded production and correction deltas."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]/'research/bavli_production_v1'))
import runner as r
for slug,prefix in [('bavli_keritot','keritot_3b10_4a1'),('bavli_gittin','gittin_cmp01'),('bavli_keritot','keritot_cmp_typed_correction')]:
    old=r.read(HERE/'keritot_3b10_4a1_snapshot.json') if prefix=='keritot_cmp_typed_correction' else r.read(HERE/'resume_20261126'/slug/'snapshot.json')
    receipt=r.read(HERE/(prefix+'_receipt.json'))
    assert r.sha(r.encoded(old))==receipt['previous_snapshot_sha256']
    raw=(HERE/(prefix+'_proposal.json')).read_bytes()
    assert r.sha(raw)==receipt['proposal_sha256']
    job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02')/slug
    meta,segments=r.load(job)
    new=r.validate_apply(old,json.loads(raw),segments,meta)
    new['proposals']=old['proposals']+[receipt['proposal_sha256']]
    assert r.sha(r.encoded(new))==receipt['snapshot_sha256']
    assert r.encoded(new)==(HERE/(prefix+'_snapshot.json')).read_bytes()
    a={x['id']:x for x in old['records']};b={x['id']:x for x in new['records']}
    assert all(b[k]==v for k,v in a.items())
    counts=r.report(new,segments)['completed_by_layer']
    assert set(counts.values())=={100 if slug=='bavli_keritot' else 110}
    assert all(not x['ml_eligible'] for x in new['records'])
    print(json.dumps(dict(job_id=slug,status='PASS_EXACT_DELTA_REPLAY',snapshot_sha256=receipt['snapshot_sha256'],completed_by_layer=counts)))
