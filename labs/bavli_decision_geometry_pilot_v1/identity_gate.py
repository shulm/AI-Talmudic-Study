"""Public, zero-fit feasibility certificate for the frozen holder map."""
from base import D, O, read, save, sha
from collections import Counter

out = O.parent/'identity01'
f = out/'holders.json'
data = f.read_bytes().replace(b'\r\n', b'\n')
if not __debug__:
    raise RuntimeError('Assertions required')
import hashlib
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='0080455442aee1947ab33cc02def29e20f1e1ce5'
s = read(D/'DESIGN.json')['splitting']
k = s['primary_available_history_K']
q = s['min_query_families_per_development_or_evaluation_scholar']
dev, test = s['development_min_scholars'], s['evaluation_min_scholars']
min_f = [s['background_min_families'], k, q, k, s['evaluation_min_distinct_query_families']]
min_n = [s['background_min_observations'], dev*k, dev*q, test*k, max(test*q,min_f[-1])]
rows = [(h['study_id'],c['group']) for c in read(f)['cases'] for h in c['holders'] if h['study_id']]
assert len(rows)==len(set(rows))
deg = Counter(i for i,g in rows)
n = len(set(g for i,g in rows))
panels = {str(b):sum(v>=b+q for v in deg.values()) for b in [k,*s['secondary_available_history_K']]}
assert n < sum(min_f) and len(rows)<sum(min_n) and panels[str(k)]<dev+test
grades = read(O/'grades.json')
hits = read(O/'retrieval.json')
assert set(grades['A'])==set(grades['B'])=={r[0] for m in hits.values() for r in m['hits']}
scores = {p:min(a,grades['B'][p]) for p,a in grades['A'].items()}
assert scores==grades['lower']
summary = {}
for m,v in hits.items():
    pairs = v['hits']
    assert len(pairs)==60 and len(set(r[1] for r in pairs))==20
    summary[m] = dict(useful=sum(scores[r[0]]>=2 for r in pairs),
                      broad_or_better=sum(scores[r[0]]>=1 for r in pairs))
save(out/'gate.json',dict(status=s['on_infeasible'],freeze='a11b85821a0cbd900f250974b6b8748bad783a36',
    holder_sha256_lf=sha(data),minimum_families=min_f,minimum_rows=min_n,
    observations=rows,degree=deg,eligible_panels_by_K=panels,
    missing_families=sum(min_f)-n,missing_rows=sum(min_n)-len(rows),
    split=None,histories=[],donors=[],real_fit_ids=[],predictions=None,
    retrieval=summary,agreement=sum(a==grades['B'][p] for p,a in grades['A'].items())))
