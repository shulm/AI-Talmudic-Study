from base import *
assert read(O/'integrity.json')['pins']==pins
T=['Bava Kamma','Bava Metzia','Shabbat','Eruvin','Beitzah','Pesachim','Sukkah','Moed Katan','Berakhot']
G={x['occurrence_id']:x['group_id'] for x in rows('group_memberships') if x['group_type']=='leakage'}
safe={x['group_id'] for x in rows('groups') if x['group_type']=='leakage' and x['size']<500 and set(x['tractates'])<=set(T)}
S={s['segment_id']:s for s in rows('source_segments')}
byref={s['ref']:i for i,s in S.items()}
loc=lambda i:(S[i]['tractate'],S[i]['ordinal'])
index={loc(i):i for i in S}
def window(i,k):
    t,n=loc(i)
    return [index[t,j] for j in range(n-k,n+k+1) if (t,j) in index]
old=set()
for xs,k in [(read(next((B/'assessments').glob('*.json')))['items'],2),(read(B/'reference/sample_manifest.json')['selection'],30)]:
    for x in xs:old.update(window(byref[x['ref']],k))
old.update(byref[r] for r in ['Shabbat 127b:9','Arakhin 2a:1','Avodah Zarah 29b:5'])
sp=defaultdict(set)
for x in rows('occurrence_spans'):sp[G[x['occurrence_id']]].add(x['segment_id'])
edges=defaultdict(set)
for x in rows('parallel_edges'):
    a,b=[G[x[k+'_occurrence_id']] for k in ['src','tgt']]
    if a!=b:edges[a].add(b);edges[b].add(a)
def expand(ids):
    return ids.union(*(edges[g] for g in list(ids)))
ex=expand({g for g in sp if old&sp[g]})
safe-=ex
D0=list(rows('decision_candidates'))
pairs=defaultdict(set);probs=set();counts=defaultdict(Counter);choices=defaultdict(set)
for d in D0:
    e=d['evaluator'];g=d['leakage_group'];p=e['target_person_id']
    for k in ['argument_status','identity_state','role','transmission_state']:counts[k][e[k]]+=1
    counts['menu'][len(d['learner_input']['alternatives'])]+=1
    counts['exclusions'].update(d['exclusion_reasons'])
    assert not d['eligible']
    if g and p:
        pairs[g].add(p);probs.add((p,d['problem_id']))
        choices[p,g].add(d['problem_id'])
degree=Counter(p for ps in pairs.values() for p in ps)
save(O/'funnel.json',dict(counts=counts,provisional_person_problem=len(probs),person_family=sum(degree.values()),families=len(pairs),people=len(degree),degree_hist=Counter(degree.values()),multi_problem=sum(len(v)>1 for v in choices.values()),problems=len(set(d['problem_id'] for d in D0)),missing_group=sum(not d['leakage_group'] for d in D0),old=len(ex)))
save(O/'graph.json',{g:sorted(ps) for g,ps in pairs.items()})
if __name__=='__main__':
    # Balanced question index. Keep raw, release and boundary-aware views separate.
    names={x['surface'] for x in rows('person_aliases') if x['identity_category'] in ['individual','unresolved'] and x['surface'] and len(x['surface'])>=2}
    pat=re.compile(r'(?<![א-ת])(?:'+'|'.join(map(re.escape,sorted(names,key=lambda x:(-len(x),x))))+r')(?![א-ת])')
    def norm(t):return ' '.join(re.sub('[^א-תa-zA-Z0-9 ]',' ',re.sub('[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c7]','',t)).split())
    Q=defaultdict(list);raw={}
    for x in rows('records'):
        if x['kind']!='question' or x['version_status']!='effective':continue
        t=x['tractate'];g=G.get(x['occurrence_id']);a=x['text'] or ''
        raw[x['record_id']]=a
        if g not in safe or t not in T:continue
        b=norm(pat.sub(' ',a))
        if 7<=len(b.split())<=35:Q[t].append([key(x['record_id']),g,t,x['family'],a,b])
    L=[];seen=set();used=set()
    for t in T:
        n=0
        for item in sorted(Q[t]):
            if item[-1] in seen or item[1] in used:continue
            L.append(item);seen.add(item[-1]);used.add(item[1]);n+=1
            if n==90:break
    masks={d['problem_id']:[raw[d['evaluator']['question_record_id']],d['learner_input']['question']] for d in D0 if d['evaluator']['question_record_id']}
    save(W/'views.json',L)
    print(Counter(x[2] for x in L),len(safe),len(pairs))
    save(O/'mask.json',dict(questions=len(masks),changed=sum(a!=b for a,b in masks.values()),internal_left_or_right=sum(bool(re.search(r'[א-ת]\[חכם\]|\[חכם\][א-ת]',b)) for a,b in masks.values()),nonprefix_suffix=sum(bool(re.search(r'\[חכם\][א-ת]',b)) for a,b in masks.values())))
