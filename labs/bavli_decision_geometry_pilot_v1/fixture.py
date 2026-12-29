"""Constructed engineering fixture only. Replay receives labels after serialization."""
from base import *
from predict import *
import scipy,psutil

def replay(saved,truth):
    assert len(saved)==len(truth) and {(s,g) for s,g,p in saved}==set(truth)
    methods=sorted(saved[0][2])
    assert len(methods)==17
    families=defaultdict(list);people=defaultdict(list)
    for s,g,pred in saved:
        assert sorted(pred)==methods
        y=truth[s,g];row=[]
        for m in methods:
            p,l=np.array(pred[m])
            assert np.isfinite(l).all() and abs(p.sum()-1)<1e-12 and np.max(abs(np.exp(l)-p))<1e-12
            row.append([-l[y],sum((p-np.eye(len(p))[y])**2),float(p.argmax()==y)])
        families[g].append(row);people[s].append(row)
    f=np.array([np.mean(v,0) for v in families.values()])
    per={s:np.mean(v,0).tolist() for s,v in people.items()}
    draws=np.random.default_rng(55).integers(len(f),size=(2000,len(f)))
    boot=f[draws,:,0].mean(1)
    delta={m:np.percentile(boot[:,methods.index(m)]-boot[:,methods.index('I16own')],[2.5,97.5]).tolist() for m in ['pop','S8own','S16own','I16donor']}
    return dict(methods=methods,coverage=1,metrics=f.mean(0).tolist(),per=per,macro=np.mean(list(per.values()),0).tolist(),intervals=delta)

if __name__=='__main__':
    start=time.time()
    rng=np.random.default_rng(9)
    M={str(g):[f'constructed {g} token {i}' for i in range(3+g%3)] for g in range(96)}
    E={t:unit(rng.normal(size=32)) for m in M.values() for t in m}
    T={g:int(g)%3 for g in M}
    def block(persons,groups):
        return {(str(s),str(g)):int(rng.integers(len(M[str(g)])-1)) for s in persons for g in groups}
    train=block(range(5),range(40))
    dev=block(range(5,10),range(40,44))
    val=block(range(5,10),range(44,48))
    test=block(range(10,20),range(48,52))
    q=[(str(s),str(g)) for s in range(10,20) for g in range(52+4*(s-10),56+4*(s-10))]
    args=(M,E,T,train,dev,val,test,q)
    manifest,state=prepare(*args)
    assert len(manifest['ids'])==108
    assert all(s!=v[0] for s,v in manifest['donors'].items())
    # Held-out order changed, background fixed.
    alt={g:([m[0]]+m[:0:-1] if int(g)>=52 else m) for g,m in M.items()}
    rev=features(alt,E,{g for s,g in train})[0]
    a=np.stack([state[0][g] for s,g in q if len(M[g])==3])
    v=rng.normal(size=33)
    assert np.allclose(log_softmax(a@v,axis=1),[log_softmax(x@v) for x in a],rtol=0,atol=1e-12)
    assert all(np.allclose(rev[g][::-1],state[0][g],rtol=0,atol=1e-12) for s,g in q)
    log=dict(started=[],completed=[],selection_rows=0,prediction_rows=0)
    try:
        output,best,scores=run(manifest,state,log)
        save(W/'fixture.json',output)
        truth={(s,g):0 for s,g in q}
        assert replay(read(W/'fixture.json'),truth)==replay(output,truth)
        log.update(replay=True,scientific_fits=0,fixture_only=True,scipy=scipy.__version__,wall=time.time()-start,cpu=time.process_time(),peak=psutil.Process().memory_info().peak_wset)
    finally:save(O/'fixture_receipt.json',log)
