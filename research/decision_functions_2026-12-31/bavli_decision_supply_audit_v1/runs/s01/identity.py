from schema import *
def identity():
    pairs=[];receipt={}
    for n in range(4):
        rr=[]
        for r in 'AB':
            p=U/r/f'i{n}.json'; q=U/r/f'd{n}.json'
            assert digest(q)==read(F/'LOCAL_SEALS.json')['dossiers'][str(n)]['sha']
            receipt[f'{r}/i{n}.json']=seal(p)
            z=read(p);assert set(z)==set(read(q)['sources'])
            assert all(type(v[1])==bool and v[2] for v in z.values())
            rr.append(z)
        pairs.append(rr)
    return pairs,receipt
if __name__=='__main__':
    pairs,receipt=identity()
    for n,(a,b) in enumerate(pairs):
        for k in a:print(k,a[k][:2],b[k][:2])
    print('locked',len(receipt))
