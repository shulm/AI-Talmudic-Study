from schema import *
locks=readers()
m=read(F/'MANIFEST.json')
e,d=load()
B={b['id']:b for n in range(5) for b in read(U/'A'/f'b{n}.json')}
R={r:{x[0]:x for n in range(5) for x in read(U/r/f'r{n}.json')} for r in 'AB'}
for r,rows in R.items():
    assert len(rows)==34
    for j,row in rows.items():checkrow(row,B[j])
receipt={}
for t,p in enumerate(targets):
    ids=[x['id'] for x in m['personal'] if p in x['targets']]
    cache=[x['case'] for x in ledger[:12] if x['person']==p]
    bundle={}
    for j in ids:
        lines=B[j]['lines']
        center=next(n for n,g,a,ref1,text in lines if a)
        mentions={k[4] for r in 'AB' for k in R[r][j][5]}
        bundle['N'+str(j)]=[[ref1,text] for n,g,a,ref1,text in lines if not g and (abs(n-center)<=2 or n in mentions)]
    for j in cache:
        b=read(V/f'case{j}.json')
        n=next(i for i,(ref1,_,_) in enumerate(b['context']) if ref1==b['anchor'])
        bundle['P'+str(j)]=[a[:2] for a in b['context'][max(0,n-2):n+3]]
    total=sum(map(len,bundle.values()))
    assert total<=96
    value=dict(hypothesis=e['names'][p],collisions=[e['names'][a] for a in d['aliases'][p]],
        sources=bundle,meaning='N and P are distinct source keys. Evaluate attribution links only.')
    for r in 'AB':
        file=U/r/f'd{t}.json'
        assert not file.exists()
        save(file,value)
    receipt[t]=dict(sha=digest(file),entries=total)
save(F/'LOCAL_SEALS.json',dict(locks=locks,assessments=68,dossiers=receipt))
print(receipt)
