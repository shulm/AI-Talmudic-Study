from verify_only import *
from datetime import datetime,timezone
m=read(D/'MECHANICAL_CHECKS.json');assert m['status']=='PASS' and m['full76_replay']
for f,h in m['bindings'].items():assert sha(f)==h
assert read(J/'CURRENT.json')['snapshot_sha256']=='7dcdaf06ec41f73bd06b6fea9c9e742057b5573d9e28839bc6ddddf7e765154b'
history=read(D/'HISTORY_AND_FAILURES.json')
for n,h in history['historical_restrictions']['preserved_files'].items():assert sha(ROOT/n)==h
pol=ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit'
for n,h in history['policy_hashes'].items():assert sha(pol/n)==h
maps=read(D/'CLAIM_MAPS.json');records=read(D/'RECORDS_COMPARED.json');p={x['id']:x for x in records['producer']};r={x['id']:x for x in records['reader_active']}
assert {x['producer_id'] for x in maps['producer_to_reader']}=={k for k,v in p.items() if v['layer']=='claims'}
assert {x['reader_id'] for x in maps['reader_to_producer']}=={k for k,v in r.items() if v['layer']=='claims'}
for x in maps['producer_to_reader']:assert x['reader_ids'] and all(k in r for k in x['reader_ids']);assert x['producer_record']==p[x['producer_id']]
for x in maps['reader_to_producer']:assert all(k in p for k in x['producer_ids']);assert x['reader_record']==r[x['reader_id']]
cells=read(D/'CELL_AUDIT_160.json');assert len(cells)==160 and len({(x['segment_id'],x['layer']) for x in cells})==160
job=read(ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json');source=read(job['source']['path'])
coords={x['id']:x for x in job['source_coordinate_manifest']}
for c in cells:
 i,k=coords[c['segment_id']]['source_index'];assert c['source_text']==source['text'][i][k]
 for rs,key in [(p,'producer_ids'),(r,'reader_ids')]:assert set(c[key])=={x['id'] for x in rs.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])}
 assert c['source_reread'] and c['layer_audit'] and c['uncertainty']
result=dict(status='PASS',core_cells=160,producer_claims=60,reader_active_claims=69,reader_context_only_claims=sum(not x['producer_ids'] for x in maps['reader_to_producer']),native_result_sha256=sha(D/'MECHANICAL_CHECKS.json'),canonical_unchanged=True,credit=0,admission=False,ml_eligible=False)
if '--freeze' in sys.argv:
 assert not (D/'MANIFEST.json').exists()
 dump('ARTIFACT_CHECKS.json',result)
 dump('MANIFEST.json',dict(status='FROZEN_EXACT_NONBLIND_COMPARISON',actual_start_utc='2026-12-06 19:16:36 UTC',frozen_utc=datetime.now(timezone.utc).isoformat(),verdict='ACCEPT_PARTIAL_WITH_EXCEPTIONS',scope='Nedarim66b2–67b5 /20core /160cells',producer_freeze_sha256=sha(P/'FREEZE_075.json'),reader_final_manifest_sha256=sha(R/'FINAL_MANIFEST.json'),files={x.name:sha(x) for x in sorted(D.iterdir()) if x.is_file() and x.name!='MANIFEST.json'},admission=False,credit=0,ml_eligible=False))
else:
 assert read(D/'ARTIFACT_CHECKS.json')==result
 for n,h in read(D/'MANIFEST.json')['files'].items():assert sha(D/n)==h
print(json.dumps(result))
