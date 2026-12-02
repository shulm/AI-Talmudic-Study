"""Read-only independent verification of additive progress sets and used bytes."""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
p=json.loads((D/'progress.json').read_text(encoding='utf-8'))
base=Path(p['input_hash_provenance'].keys().__iter__().__next__()).parent
b=json.loads((base/'delegated199/audit.json').read_text(encoding='utf-8'))
checks=0
def check(ok):
    global checks
    assert ok
    checks+=1
for name,pin in p['input_hash_provenance'].items():
    check(hashlib.sha256(Path(name).read_bytes()).hexdigest()==pin['sha256'])
    check(not any(s in name for s in p['exclusions'][:4]))
totals={k:{c:0 for c in p['totals'][k]} for k in p['totals']}
check(len(p['tractates'])==37)
for row in p['tractates']:
    prior=next(x for x in b['tractates'] if x['tractate']==row['tractate'])
    prob=set(row['probability_refs']);end=set(row['endpoint_refs']);plan=prob|end
    check(row['frozen_plan_pin']==prior['frozen_plan_pin'] and row['source_pin']==prior['source_pin'])
    for kind,key in [('source','source'),('comparison','mapped_comparison')]:
        rr=set(prior[kind+'_refs'])
        for e in p['new_accepted_events']:
            if e['tractate']==row['tractate'] and e['kind']==kind:
                check(rr&set(e['explicit_core_refs'])==set(e['prior_overlap_refs']))
                check(set(e['explicit_core_refs'])-rr==set(e['new_unique_refs']))
                rr.update(e['explicit_core_refs'])
        check(rr==set(row[kind+'_refs']))
        check(row[key]=={'union':len(rr),'probability_membership':len(rr&prob),'endpoint_membership':len(rr&end),'probability_endpoint_overlap':len(rr&prob&end),'original_plan_union':len(rr&plan),'outside_original_plan':len(rr-plan)})
        rk='remaining_planned_source_refs' if kind=='source' else 'planned_not_in_mapped_comparison_refs'
        check(set(row[rk])==plan-rr)
    for k in totals:
        for c in totals[k]:totals[k][c]+=row[k][c]
check(totals==p['totals'])
check(sum(len(x['remaining_planned_source_refs']) for x in p['tractates'])==10170)
check(sum(x['unmapped_reported_comparison_credit'] for x in p['tractates'])==6)
check(p['reported_accepted_comparison_total']-totals['mapped_comparison']['union']==6)
check(not p['new_semantic_review'] and not p['eligibility_change'] and p['new_credit_awarded_here']==0)
out={'status':'PASS','checks':checks,'scope':'Independent additive-set reconstruction and used-file bytes; no semantic validation or production replay.'}
(D/'verification.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out))
