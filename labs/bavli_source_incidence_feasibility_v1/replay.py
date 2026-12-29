from common import *
G={x['occurrence_id']:x['group_id'] for x in rows('group_memberships') if x['group_type']=='leakage'}
groups={x['group_id']:x for x in rows('groups') if x['group_type']=='leakage'}
safe={g for g,x in groups.items() if x['size']<500 and set(x['tractates'])<=T}
S={s['segment_id']:s for s in rows('source_segments')}
byref={s['ref']:i for i,s in S.items()}
def loc(i):return S[i]['tractate'],S[i]['ordinal']
idx={loc(i):i for i in S}
def window(i,k):
    t,n=loc(i)
    return [idx[t,j] for j in range(n-k,n+k+1) if (t,j) in idx]
old=set()
B=Path('research/bavli_research_dataset_v1')
for xs,k in [(read(next((B/'assessments').glob('*.json')))['items'],2),(read(B/'reference/sample_manifest.json')['selection'],30)]:
    for x in xs:old.update(window(byref[x['ref']],k))
old.update(byref[r] for r in ['Shabbat 127b:9','Arakhin 2a:1','Avodah Zarah 29b:5'])
sp=defaultdict(set)
for x in rows('occurrence_spans'):sp[G[x['occurrence_id']]].add(x['segment_id'])
edges=defaultdict(set)
for x in rows('parallel_edges'):
    a,b=[G[x[k+'_occurrence_id']] for k in ['src','tgt']]
    if a!=b:edges[a].add(b);edges[b].add(a)
def expand(ids):return ids.union(*(edges[g] for g in list(ids)))
prior=expand({g for g in sp if old&sp[g]})
L=read(P/'index.json')
diag=expand({L[i][1] for m in read(P/'retrieval.json').values() for hit in m['hits'] for i in hit[1:3]})
assert dict(prior=sorted(prior),diagnostic=sorted(diag))==read(P/'exposure.json')
safe-=prior
pool=defaultdict(lambda:defaultdict(set))
pairs=defaultdict(set)
strict=[]
loss=Counter()
flags=Counter()
dec=list(rows('decision_candidates'))
for d in dec:
    g=d['leakage_group']; e=d['evaluator']; p=e['target_person_id']
    if g and p:pairs[g].add(p)
    if g and e['identity_state']=='exact_name' and e['role']=='holder':strict.append((p,g))
    reasons=[r for r,b in [('outside_or_prior',g not in safe),('diagnostic',g in diag),
      ('identity',e['identity_state']!='exact_name'),('length',len(sp.get(g,()))>20),
      ('candidate_flags',any(r.startswith(('restriction','quality','overlapping')) for r in d['exclusion_reasons']))] if b]
    flags.update(reasons)
    if reasons:loss[reasons[0]]+=1
    else:pool[g][d['problem_id']].add(p)
degree=Counter(p for ps in pairs.values() for p in ps)
def priority(g):
    return (bool(edges[g]),-max(len(s) for s in pool[g].values()),-sum(degree[p] for p in pairs[g]),key(g))
selected=[];occupied=set(old);used=set()
j1=set().union(*(sp[g] for g in diag))
gloss=Counter();gflags=Counter()
for g in sorted(pool,key=priority):
    ss=sorted(sp[g],key=loc)
    context=sorted({j for i in ss for j in window(i,5)},key=loc)
    reasons=[r for r,b in [('span',len({loc(i)[0] for i in ss})!=1 or loc(ss[-1])[1]-loc(ss[0])[1]>=20),
       ('topic',loc(ss[0])[0]=='Berakhot' and not any(re.search('תפל|תפיל|שמע|מתפלל',S[i]['text_plain']) for i in ss)),
       ('focus',bool(used.intersection(ss))),('padding',bool(occupied.intersection(context))),
       ('diagnostic_context',bool(j1.intersection(context)))] if b]
    gflags.update(reasons)
    if reasons:gloss[reasons[0]]+=1;continue
    occupied.update(context);used.update(ss)
    selected.append(dict(group=g,focus=ss,context=context))
assert selected==read(P/'priority.json')
sample={x['group'] for x in selected}
result=dict(rows=len(dec),first_loss=loss,overlap=flags,groups=len(pool),group_first_loss=gloss,
    group_overlap=gflags,selected=len(sample),selected_all=stats((p,g) for g in sample for p in pairs[g]))
for label,scope in [('global',set(pairs)),('scope',safe),('selected',sample)]:
    ds=[(p,g) for p,g in strict if g in scope]
    result[label]=dict(events=len(ds),**stats(ds))
assert [result[k]['families'] for k in ('global','scope','selected')]==[837,194,67]
if __name__=='__main__':save(O/'A.json',result);print(result['group_first_loss'],result['first_loss'])
