from base import *
from itertools import chain
rev=read(O/'review.json')
enc=read(O/'encoding.json')
fix=read(O/'fixture_receipt.json')
ref=rev['reference']
inc=[(p['person'],x['group']) for x in ref for p in x['positions']]
deg=Counter(s for s,g in inc)
assert len(set(inc))==len(inc)==25 and len(ref)==11 and max(deg.values())==2
assert len(read(O/'priority.json'))==len(rev['decisions'])==87
assert all(digest(W/f)==h for f,h in rev['locks'].items())
assert max(chain.from_iterable(x['tokens'] for x in ref))<=512
assert fix['replay'] and len(set(fix['completed']))==108 and fix['completed']==fix['started']
assert len(set(enc['inputs']))<=12000 and max(enc['tokens'])<=512
grades=read(O/'grades.json')
assert len(grades['A'])==112 and grades['A'].keys()==grades['B'].keys()
assert all(digest(W/f)==h for f,h in grades['locks'].items())
assert all(v==min(grades['A'][k],grades['B'][k]) for k,v in grades['lower'].items())
hits=read(O/'retrieval.json')
L=read(O/'index.json')
assert len({x[1] for x in L})==len(L)==661
for m,r in hits.items():
    assert len(r['hits'])==60 and len({h[1] for h in r['hits']})==20
    assert all(L[i][1]!=L[j][1] for k,i,j,rank,score in r['hits'])
    assert sum(grades['lower'][k]>=2 for k,*_ in r['hits'])==dict(e5=3,lex=5)[m]
status='REFERENCE_INSUFFICIENT_FOR_PRIMARY'
save(O/'SPLIT_MANIFEST.json',dict(status=status,certificate='necessary counts fail before any partition',minimum_families=[40,4,4,4,40],minimum_rows=[100,20,20,40,40],minimum_personal_panel=15,available_degree8=0,available=inc,blocks=None,unused_reason='all rows blocked by global infeasibility',optional=[]))
save(O/'PREFIT_MANIFEST.json',dict(status=status,frozen=False,selection_commit='b5ccf0d284bffbb1606f7a357f9b390f53d12952',episodes=[],donors=[],corruptions=[],fit_ids=[],reason='gate failed before any predictive preprocessing or fitting',encoder=enc['revision'],reference_sha=digest(O/'review.json')))
save(O/'MODEL_SELECTION.json',dict(status=status,real_planned=0,real_completed=0,real_forward=0,selected=None,predictions=None))
save(O/'RESOURCE_USAGE.json',dict(encoding={k:enc[k] for k in ['seconds','cpu','peak']},fixture={k:fix[k] for k in ['wall','cpu','peak']},device='CPU',units='seconds, peak process working set bytes',downloads=1,unique_inputs=len(set(enc['inputs'])),source_readings=174,pair_grades=224,coordinator_case_budget_charged=25,reader_sessions=4,reader_turns=6,aggregate_tokens=None,total_cpu=None,total_wall=None,limitations='Timers exclude some imports. No full tree or reader costs. Initial curl failed certificate revocation checks before download. Invoke-WebRequest succeeded on same revision. No paid service.'))
save(O/'VERIFICATION.json',dict(status=status,checks='private hashes, pair coverage and grades, family exclusion, token caps, reviewed incidence, fixture inventory and replay',fixture_only=True,scientific_predictions=False,limitations='No verification of historical truth. Mask preservation failed. No real split or predictive results to verify.',sha256={p.name:digest(p) for p in O.glob('*.json') if p.name!='VERIFICATION.json'}))
