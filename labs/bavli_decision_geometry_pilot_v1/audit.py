from frame import *
from tokenizers import Tokenizer
P=read(O/'priority.json')
L=read(W/'views.json')
H=read(O/'retrieval.json')
out={}
for name,I in [('index',range(len(L))),('queries',{i for r in H.values() for k,i,*_ in r['hits']}),('union',{i for r in H.values() for row in r['hits'] for i in row[1:3]})]:
    def flag(i,k,w):return bool(re.search(r'(?<![א-ת])(?:ו|ש)?'+w+r'(?![א-ת])',L[i][k]))
    out[name]=dict(n=len(I),lost={w:sum(flag(i,-2,w) and not flag(i,-1,w) for i in I) for w in ['לא','אם','לאו','חייב','פטור']},residue=sum(bool(re.search('כרב|כשמואל|אביי|רבא|רבי |רב ',L[i][-1])) for i in I))
out['scope']={}
for name,gs in [('global',set(pairs)),('scope',safe),('selected',{x['group'] for x in P})]:
    ds=[d for d in D0 if d['leakage_group'] in gs and d['evaluator']['identity_state']=='exact_name' and d['evaluator']['role']=='holder']
    inc={(d['evaluator']['target_person_id'],d['leakage_group']) for d in ds}
    deg=Counter(p for p,g in inc)
    out['scope'][name]=dict(n=len(ds),edges=len(inc),families=len(set(g for p,g in inc)),people=len(deg),degree8=sum(n>=8 for n in deg.values()),degree4=sum(n>=4 for n in deg.values()),strict_person_problem=len({(d['evaluator']['target_person_id'],d['problem_id']) for d in ds}))
weak=defaultdict(set)
for x in rows('segment_parallel_edges'):
    a,b=x['src_segment_id'],x['tgt_segment_id']
    weak[a].add(b);weak[b].add(a)
bytext=defaultdict(set)
for i,s in S.items():bytext[s['text_normalized']].add(i)
risk={}
for j,x in enumerate(P):
    g=x['group'];ctx=set(x['context'])
    duplicate={s for i in x['focus'] for s in bytext[S[i]['text_normalized']] if s not in ctx}
    links={s for i in x['focus'] for s in weak[i] if s not in ctx}
    risk[j]=dict(external_occurrences=len(edges[g]),external_segments=len(links),duplicates=len(duplicate),packet=digest(W/f'batch{j//80}'/f'{j:03}.txt'))
out['risk']=risk
save(O/'audit.json',out)
print(out['scope'],sum(any(list(v.values())[:3]) for v in risk.values()))
