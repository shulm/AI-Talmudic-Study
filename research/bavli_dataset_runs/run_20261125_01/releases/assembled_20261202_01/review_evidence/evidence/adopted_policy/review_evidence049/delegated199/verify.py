"""Independent set and input-byte verification; writes only validation.json."""
import json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
a=json.loads((D/'audit.json').read_text(encoding='utf-8'))
checks=[]
def check(label,ok):
    checks.append({'check':label,'pass':bool(ok)})
    assert ok,label
for p,v in a['artifact_hash_provenance'].items():
    check('unchanged input '+p,hashlib.sha256(Path(p).read_bytes()).hexdigest()==v['sha256'])
rows=a['tractates']; check('37 distinct tractates',len(rows)==len({x['tractate'] for x in rows})==37)
totals={k:{c:0 for c in a['totals'][k]} for k in a['totals']}
for row in rows:
    tract=row['tractate']; allp={x['ref'] for x in row['plan_coordinates']}
    prob={x['ref'] for x in row['plan_coordinates'] if 'probability_sample' in x['roles']}
    end={x['ref'] for x in row['plan_coordinates'] if 'endpoint' in x['roles']}
    for kind,key in [('source','mapped_source'),('comparison','mapped_comparison')]:
        actual={ref for e in a['events'] if e['kind']==kind for ref in e['refs'] if ref.rsplit(' ',1)[0]==tract}
        check(tract+' '+kind+' union',actual==set(row[kind+'_refs']))
        check(tract+' '+kind+' exact remaining',allp-actual==set(row['planned_not_in_mapped_'+kind+'_refs']))
        counts={'union':len(actual),'probability_membership':len(actual&prob),'endpoint_membership':len(actual&end),'probability_endpoint_overlap':len(actual&prob&end),'original_plan_union':len(actual&allp),'outside_original_plan':len(actual-allp)}
        check(tract+' '+kind+' counts',counts==row[key])
        check(tract+' '+kind+' coordinate pin',all(a['coordinate_catalog'][ref]['source_sha256']==row['source_pin']['sha256'] for ref in actual))
    for k in totals:
        for c in totals[k]: totals[k][c]+=row[k][c]
check('totals independently summed',totals==a['totals'])
check('accepted source matches mapped',totals['mapped_source']['union']==2505)
check('comparison gap explicit',1357-totals['mapped_comparison']['union']==sum(x.get('unmapped_credit_count',0) for x in a['unresolved'])==6)
check('no new credit/admission',a['new_source_credit']==a['new_comparison_credit']==0 and not a['full_admission'] and not a['eligibility_change'])
out={'status':'PASS','checks':len(checks),'failures':[],'scope':'Set algebra and exact input bytes only; six comparison credits remain unmapped. No semantic review or current-version admission.'}
(D/'validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out))
