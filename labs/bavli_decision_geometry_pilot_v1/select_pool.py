from frame import *
L=read(O/'index.json')
hits=read(O/'retrieval.json')
ex1=expand({L[i][1] for m in hits.values() for h in m['hits'] for i in h[1:3]})
save(O/'exposure.json',dict(prior=sorted(ex),diagnostic=sorted(ex1)))
pool=defaultdict(lambda:defaultdict(set))
for d in D0:
    g=d['leakage_group'];e=d['evaluator']
    if g in safe-ex1 and e['identity_state']=='exact_name' and len(sp[g])<=20 and not any(r.startswith(('restriction','quality','overlapping')) for r in d['exclusion_reasons']):
        pool[g][d['problem_id']].add(e['target_person_id'])
def priority(g):
    return (bool(edges[g]),-max(len(s) for s in pool[g].values()),-sum(degree[p] for p in pairs[g]),key(g))
selected=[];occupied=set(old)
for g in sorted(pool,key=priority):
    if not pool[g]:continue
    ss=sorted(sp[g],key=loc)
    if len({loc(i)[0] for i in ss})!=1 or loc(ss[-1])[1]-loc(ss[0])[1]>=20:continue
    if S[ss[0]]['tractate']=='Berakhot' and not any(re.search('תפל|תפיל|שמע|מתפלל',S[i]['text_plain']) for i in ss):continue
    context=sorted({j for i in ss for j in window(i,5)},key=loc)
    if occupied.intersection(context) or any(set(context)&sp[h] for h in ex1 if h in sp):continue
    occupied.update(context)
    selected.append(dict(group=g,focus=ss,context=context))
    if len(selected)==320:break
save(O/'priority.json',selected)
print(len(pool),len(selected),Counter(S[x['focus'][0]]['tractate'] for x in selected))
print(sum(len(S[i]['text_plain']) for x in selected for i in x['context']))

