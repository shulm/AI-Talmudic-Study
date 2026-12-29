"""Independent saved graph checker. No search imports."""
from common import *
import gzip

def check(d,view,rows):
    ids=set(); pairs=set(); blocks={}; problems={}; context={}; cohort={}
    counts=Counter(); fs=defaultdict(set); panel=defaultdict(set)
    for b,i,p,j in rows:
        assert b in range(5)
        x=d['graph'][i]; f=x['f']
        eid,origin,role=x['people'][p]
        assert origin<=view and eid==j and j not in ids
        ids.add(j)
        assert (p,f) not in pairs
        pairs.add((p,f))
        assert problems.setdefault(f,i)==i and blocks.setdefault(f,b)==b
        assert not b or not x['exposed']
        for s in x['padding']:assert context.setdefault(s,b)==b
        c=(b+1)//2
        assert cohort.setdefault(p,c)==c
        panel[c].add(p);counts[b,p]+=1;fs[b].add(f)
    for p in cohort:assert not (set(d['aliases'].get(p,[]))-{p}).intersection(cohort)
    assert 92<=len(blocks)<=320 and len(ids)>=220
    assert len(panel[0])>=5 and len(fs[0])>=40 and sum(counts[0,p] for p in panel[0])>=100
    assert 5<=len(panel[1])<=10 and 10<=len(panel[2])<=20 and len(fs[4])>=40
    for c in [1,2]:
        for p in panel[c]:assert counts[2*c-1,p]==4 and counts[2*c,p]>=4
    return dict(families=[len(fs[b]) for b in range(5)],people=[len(panel[c]) for c in range(3)],rows=len(ids))

def tests():
    from copy import deepcopy
    d=dict(graph={},aliases={})
    rows=[]
    for b,n in enumerate([100,20,20,40,40]):
        for k in range(n):
            p=(b+1)//2*10+k%[5,5,5,10,10][b];j=len(rows)
            d['graph'][j]=dict(f=j,people={p:[j,'B','holder']},padding=[j],exposed=False)
            rows.append([b,j,p,j])
    check(d,'B',rows)
    bad=[]
    for kind in ['two_problems','ambiguous_event','alias','duplicate_family','padding','exposed_query','wrong_history']:
        z=deepcopy(d);g=z['graph'];r=deepcopy(rows)
        if kind=='two_problems':g[1]['f']=0
        if kind=='ambiguous_event':g[1]['people'][1][0]=r[1][3]=0
        if kind=='alias':z['aliases'][0]=[10]
        if kind=='duplicate_family':g[100]['f']=0
        if kind=='padding':g[100]['padding']=[0]
        if kind=='exposed_query':g[219]['exposed']=True
        if kind=='wrong_history':r[100][0]=2
        try:check(z,'B',r)
        except AssertionError:bad.append(kind)
        else:raise ValueError(kind)
    return bad

if __name__=='__main__':
    receipt=dict(rejected=tests())
    if (O/'ASSIGNMENT_WITNESS.json').exists():
        assert digest(W/'graph.gz')==read(O/'GRAPH.json')['hashes']['graph.gz']
        d=json.load(gzip.open(W/'graph.gz'))
        results=read(O/'ASSIGNMENT_WITNESS.json')
        assert set(results)==set(design['search']['graphs_searched'])
        for label,r in results.items():
            if r['status']=='CANDIDATE_WITNESS_FOUND':
                assert label.endswith('CONDITIONAL_REVIEW')
                receipt[label]=check(d,label[0],r['rows'])
            elif r['status']=='INFEASIBLE_FOR_DEFINED_GRAPH':
                if label.endswith('SUPPORTED_LINKS_ONLY'):
                    assert len(d['supported'])<220
                else:
                    potential=defaultdict(set)
                    for x in d['graph'].values():
                        for p,v in x['people'].items():
                            if not x['exposed'] and v[1]<=label[0]:potential[p].add(x['f'])
                    eligible={p for p,s in potential.items() if len(s)>=8}
                    assert eligible==set(r['eligible'])
                    # Independent family-capacity cut. Every eligible singleton
                    # outside the two incompatible pairs must participate in B.
                    conflicts={tuple(sorted([p,q])) for p in eligible for q in d['aliases'][p]
                               if p!=q and q in eligible}
                    blocked=set(chain.from_iterable(conflicts))
                    assert len(blocked)==2*len(conflicts)
                    assert len(eligible)-len(conflicts)==15
                    required=eligible-blocked
                    scarce={'per_08cd42ea91b544d88f39','per_cac51cb7b7c270973ab1','per_f482bbc8f142b53e7d7a'}
                    assert scarce<=required
                    capacity=defaultdict(int)
                    for x in d['graph'].values():
                        if x['exposed']:continue
                        k=sum(p in scarce and v[1]<=label[0] for p,v in x['people'].items())
                        capacity[x['f']]=max(capacity[x['f']],k)
                    assert sum(capacity.values())<8*len(scarce)
                    receipt[label+'_cut']=dict(maximum=sum(capacity.values()),required=24,
                        incompatible=sorted(conflicts),scholars=sorted(scarce))
                receipt[label]='bound verified'
            else:receipt[label]='no certificate'
        save(O/'CHECK.json',receipt)
    print(receipt)
