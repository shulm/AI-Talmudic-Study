"""One process per named scenario. No outcomes or scientific fitting."""
from common import *
import gzip,sys,itertools
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix

def search(label,d):
    fail='INFEASIBLE_FOR_DEFINED_GRAPH'
    if label.endswith('SUPPORTED_LINKS_ONLY'):
        assert len(d['supported'])==4
        return dict(status=fail,upper_bound=4,required=220)
    view=label[0]
    graph=d['graph']; aliases=d['aliases']
    options=defaultdict(set)
    for i,x in graph.items():
        for p,v in x['people'].items():
            if not x['exposed'] and v[1]<=view:options[p].add(x['f'])
    eligible=sorted(p for p in options if len(options[p])>=8)
    # Partition into disjoint cliques of incompatible identity hypotheses.
    cover=[]
    for p in sorted(eligible,key=lambda p:(-len(set(aliases[p])&set(eligible)),p)):
        for clique in cover:
            if all(q in aliases[p] for q in clique):
                clique.append(p);break
        else:cover.append([p])
    info=dict(eligible=eligible,cover=cover,degrees={p:len(s) for p,s in options.items()})
    if len(cover)<15:return dict(status=fail,**info)
    return allocate(view,graph,aliases,eligible,info)

def allocate(view,graph,aliases,eligible,info):
    fail="INFEASIBLE_FOR_DEFINED_GRAPH"
    # Binary variables for problem/block, usage, cohort and padding occupancy.
    costs=[]; I=[];J=[];V=[];lo=[];hi=[]
    def var(cost=0):
        costs.append(cost);return len(costs)-1
    def bound(pos,low=-np.inf,high=np.inf,neg=()):
        for t,a in [(pos,1),(neg,-1)]:
            for j in t:I.append(len(lo));J.append(j);V.append(a)
        lo.append(low);hi.append(high)
    problem=defaultdict(list);family=defaultdict(list);used={};members=defaultdict(list)
    byperson=defaultdict(list);pad=defaultdict(lambda:defaultdict(list))
    for i,x in sorted(graph.items()):
        for b in range(1 if x['exposed'] else 5):
            people=[p for p,v in sorted(x['people'].items()) if v[1]<=view and (not b or p in eligible)]
            if not people:continue
            z=var();problem[b].append(z);family[x['f']].append(z)
            for s in x['padding']:pad[s][b].append(z)
            local=[]
            for p in people:
                j=var();used[j]=[b,i,p,x['people'][p][0]]
                local.append(j);byperson[p,b].append(j)
                bound([j],high=0,neg=[z])
            bound([z],high=0,neg=local)
    for vs in family.values():bound(vs,high=1)
    for group in pad.values():
        if len(group)<2:continue
        cells=[]
        for vs in group.values():
            y=var();cells.append(y)
            for z in vs:bound([z],high=0,neg=[y])
        bound(cells,high=1)
    for p in sorted({p for p,b in byperson}):
        for c,bs in enumerate([[0],[1,2],[3,4]]):
            if c and p not in eligible:continue
            y=var();members[p].append(y)
            for b in bs:
                vs=byperson[p,b]
                bound(vs,low=0,neg=[y]*(1 if b==0 else 4))
                bound(vs,high=0,neg=[y]*(4 if b in (1,3) else len(vs)))
        bound(members[p],high=1)
    for p in members:
        for q in aliases[p]:
            if q in members and p<q:bound(members[p]+members[q],high=1)
    for c,n in enumerate([5,5,10]):
        bound([vs[c] for vs in members.values() if len(vs)>c],low=n,high=[np.inf,10,20][c])
    bound(problem[0],low=40);bound(problem[4],low=40)
    bound([j for j,row in used.items() if row[0]==0],low=100)
    bound(list(chain.from_iterable(problem.values())),high=320)
    m=coo_matrix((V,(I,J)),shape=(len(lo),len(costs))).tocsc()
    res=milp(costs,integrality=np.ones(len(costs)),bounds=Bounds(0,1),
        constraints=LinearConstraint(m,lo,hi),options={'time_limit':260,'presolve':True,'threads':1,'random_seed':58})
    info.update(solver=str(res.message),shape=m.shape)
    if res.x is None:
        return dict(status=fail if res.status==2 else 'SEARCH_UNRESOLVED',**info)
    return dict(status='CANDIDATE_WITNESS_FOUND',rows=[v for j,v in used.items() if res.x[j]>.5],**info)

if __name__=='__main__':
    label=sys.argv[1]
    assert label in design['search']['graphs_searched']
    assert digest(W/'graph.gz')==read(O/'GRAPH.json')['hashes']['graph.gz']
    save(W/(label+'.json'),search(label,json.load(gzip.open(W/'graph.gz'))))
