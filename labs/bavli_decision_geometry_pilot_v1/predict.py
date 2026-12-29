"""K=4 supplied-menu experiment. No file access to evaluation outcomes."""
from collections import Counter
from itertools import combinations
import numpy as np
from scipy.special import log_softmax, softmax
from scipy.optimize import minimize,linear_sum_assignment
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import PCA

heads={'S8':np.arange(8),'S16':np.arange(16),'I16':np.r_[0:8,16:24]}
ridge=[10.,1.,.1]
effect=[0.,1.,4.]
def unit(x):
    n=np.linalg.norm(x,axis=-1,keepdims=True)
    return x/np.where(n==0,1,n)

def features(menus,emb,bg):
    # menus[g] = [rendered question including conditions, rendered answer, ...]
    assert all(3<=len(m)<=5 and all(type(t)==str and t.strip() for t in m) for m in menus.values())
    texts=sorted({t for g in bg for t in menus[g]})
    X=np.asarray([emb[t] for t in texts],float)
    pca=PCA(n_components=16,svd_solver='full').fit(X)
    rank=np.linalg.matrix_rank(X-pca.mean_)
    lex=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),max_features=50000,sublinear_tf=True).fit(texts)
    raw={};phi={};Z={};L={}
    for g,m in menus.items():
        E=np.asarray([emb[t] for t in m],float)
        assert np.allclose(np.linalg.norm(E,axis=1),1,atol=1e-5)
        phi[g]=E
        z=pca.transform(E)
        z[:,rank:]=0
        Z[g]=unit(z)
        a=Z[g][1:]
        f=np.column_stack((a,a*Z[g][0],E[1:]@E[0]))
        raw[g]=f-f.mean(0)
        l=lex.transform(m)
        L[g]=(l[1:]@l[0].T).toarray().ravel()
    rms=np.sqrt(np.mean([(raw[g]**2).mean(0) for g in sorted(bg)],0))
    scale=np.where(rms<1e-8,np.inf,rms)
    return {g:f/scale for g,f in raw.items()},phi,Z,L,scale,dict(rank=int(rank),zero_scale=np.flatnonzero(rms<1e-8).tolist(),zero_rows=sum(int((np.linalg.norm(z,axis=1)==0).sum()) for z in Z.values()))

def match(hist,phi,topics):
    panel=sorted(hist)
    vocab=sorted({topics[g] for s in panel for g,y in hist[s]})
    a=np.array([[sum(topics[g]==t for g,y in hist[s])/4 for t in vocab] for s in panel])
    b=unit(np.array([np.mean([phi[g][0] for g,y in hist[s]],0) for s in panel]))
    imbalance=np.abs(a[:,None]-a).sum(2)
    cost=(imbalance+1-b@b.T)/2
    np.fill_diagonal(cost,np.inf)
    i,j=linear_sum_assignment(cost)
    return {panel[u]:[panel[v],float(cost[u,v]),float(imbalance[u,v])] for u,v in zip(i,j)}

def family_weights(rows):
    n=Counter(g for s,g in rows)
    return np.array([1/len(n)/n[g] for s,g in rows])

def prepare(menus,emb,topics,train,dev,validation,test,queries):
    # labeled mappings keyed by (person,family), queries contain ONLY keys
    blocks=[train,dev,validation,test,queries]
    fam=[{g for s,g in block} for block in blocks]
    people=[{s for s,g in block} for block in blocks]
    assert all(a.isdisjoint(b) for a,b in combinations(fam,2))
    assert all(a.isdisjoint(b) for a,b in combinations([people[0],people[1],people[3]],2))
    assert len(train)>=100 and len(fam[0])>=40 and len(people[0])>=5 and len(fam[4])>=40
    assert len(queries)==len(set(queries))
    for i,low in [(1,5),(3,10)]:
        assert people[i]==people[i+1] and low<=len(people[i])<=2*low
        assert set(Counter(s for s,g in blocks[i]).values())=={4}
        assert min(Counter(s for s,g in blocks[i+1]).values())>=4
    for block in blocks[:-1]:
        assert all(0<=y<len(menus[g])-1 for (s,g),y in block.items())
    F,P,Z,L,scale,meta=features(menus,emb,fam[0])
    def histories(block):
        return {s:sorted((g,y) for (u,g),y in block.items() if s==u) for s in sorted({u for u,g in block})}
    H=histories(test)
    rng=np.random.default_rng(55)
    corrupt={s:[(g,int(rng.integers(len(F[g])))) for g,y in h] for s,h in H.items()}
    donors=match(H,P,topics)
    G=sorted(fam[4])
    swap=dict(zip(G,G[1:]+G[:1]))
    ids=[f'pop/{r}' for r in ridge]+[f'dev/{s}/{h}/{r}' for r in ridge for h in heads for s in sorted(people[1])]+[f'{k}/{s}/{h}' for k in ['own','random'] for h in heads for s in H]
    manifest=dict(ids=ids,meta=meta,donors=donors,corrupt=corrupt,swap=swap)
    return manifest,(F,P,Z,L,scale,train,histories(dev),validation,H,queries)

def run(manifest,state,log):
    F,P,Z,L,scale,train,D,V,H,Q=state
    base={g:np.zeros(len(f)) for g,f in F.items()}
    def solve(name,data,col,r):
        log['started'].append(name)
        assert log['started']==manifest['ids'][:len(log['started'])]
        weights=family_weights(data)
        def obj(w):
            loss=r*w@w/2
            grad=r*w
            for ((s,g),y),p in zip(data.items(),weights):
                a=F[g][:,col]
                lp=log_softmax(base[g]+a@w)
                loss-=p*lp[y]
                grad+=p*(np.exp(lp)@a-a[y])
            return loss,grad
        fit=minimize(obj,np.zeros(len(col)),jac=True,method='L-BFGS-B',options=dict(maxiter=500,gtol=1e-9,ftol=1e-14,maxls=50))
        assert fit.success and np.max(abs(fit.jac))<1e-6,name
        log['completed'].append(name)
        return fit.x
    def choose(losses):
        return next(k for k,v in losses.items() if v<=min(losses.values())+1e-8)
    def loss(fn):
        log['selection_rows']+=len(V)
        return float(family_weights(V)@[-log_softmax(fn(s,g))[y] for (s,g),y in V.items()])
    pop={r:solve(f'pop/{r}',train,np.arange(33),r) for r in ridge}
    scores={'pop':{r:loss(lambda s,g:F[g]@w) for r,w in pop.items()}}
    theta=pop[choose(scores['pop'])]
    base={g:f@theta for g,f in F.items()}
    def kernel(g,h,flat=False):
        w=np.array([1 if flat else np.exp(5*(P[g][0]@P[j][0]-1)) for j,y in h])
        v=np.stack([P[j][y+1]-softmax(base[j])@P[j][1:] for j,y in h])
        return P[g][1:]@(w@v/(1+w.sum()))
    scores['lex']={r:loss(lambda s,g:r*L[g]) for r in effect}
    scores['kernel']={r:loss(lambda s,g:base[g]+r*kernel(g,D[s])) for r in effect}
    def personal(k,h,r,hist):
        suffix=f'/{r}' if k=='dev' else ''
        return {s:solve(f'{k}/{s}/{h}'+suffix,{(s,g):y for g,y in rows},heads[h],r) for s,rows in hist.items()}
    scores['personal']={}
    for r in ridge:
        losses=[]
        for h,c in heads.items():
            W=personal('dev',h,r,D)
            losses.append(loss(lambda s,g:base[g]+F[g][:,c]@W[s]))
        scores['personal'][r]=float(np.mean(losses))
    best={k:choose(v) for k,v in scores.items()}
    R=manifest['corrupt']
    W={(k,h):personal(k,h,best['personal'],hist) for k,hist in [('own',H),('random',R)] for h in heads}
    assert log['completed']==manifest['ids']
    out=[]
    for s,g in Q:
        pred={'uniform':base[g]*0,'lex':best['lex']*L[g],'pop':base[g]}
        donor=manifest['donors'][s][0]
        for k,u,hist in [('own',s,H),('donor',donor,H),('random',s,R)]:
            for h,c in heads.items():
                pred[h+k]=base[g]+F[g][:,c]@W['random' if k=='random' else 'own',h][u]
            pred['kernel'+k]=base[g]+best['kernel']*kernel(g,hist[u])
        pred['flat']=base[g]+best['kernel']*kernel(g,H[s],True)
        a=Z[g][1:,:8]*Z[manifest['swap'][g]][0,:8]
        pred['swap']=base[g]+np.c_[F[g][:,:8],(a-a.mean(0))/scale[16:24]]@W['own','I16'][s]
        log['prediction_rows']+=len(pred)
        lp={m:log_softmax(x) for m,x in pred.items()}
        out.append([s,g,{m:[np.exp(x).tolist(),x.tolist()] for m,x in lp.items()}])
    return out,best,scores
