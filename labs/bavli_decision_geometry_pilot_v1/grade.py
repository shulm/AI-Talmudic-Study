from base import *
from difflib import SequenceMatcher
L=read(W/'views.json')
A,B2=[read(W/f'grade{x}.json') for x in 'AB']
P=read(W/'blind.json')
assert A.keys()==B2.keys()==P.keys()
C={k:min(A[k],B2[k]) for k in P}
save(O/'grades.json',dict(A=A,B=B2,lower=C,locks={f:digest(W/f) for f in ['gradeA.json','gradeB.json','blind.json','views.json','emb.npy']}))
print('agreement',sum(A[k]==B2[k] for k in A))
for method,r in read(O/'retrieval.json').items():
    h=r['hits']
    print(method,[Counter(v[k] for k,*_ in h) for v in [A,B2,C]],r['raw_query_shared'],r['probes'])
    for c in [2,3]:print(Counter(L[j][c] for _,i,j,*_ in h),sum(L[j][c]==L[i][c] for _,i,j,*_ in h))
    print('near',sum(SequenceMatcher(None,L[i][-1],L[j][-1]).ratio()>=.85 for _,i,j,*_ in h))
    print('useful queries',len({i for k,i,*_ in h if C[k]>=2}))
for i in sorted(set(i for k,i,*_ in h)):print(i,L[i][-2],'=>',L[i][-1])
for k in P:
    if max(A[k],B2[k])>=2:print(k,A[k],B2[k],P[k])
