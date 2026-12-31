from freeze import *
lib=Path(sys.path[0])
exec((out/'prepare.py').read_text(encoding='utf8').split('audit=[]')[0])
counts0=Counter()
meta=[]
for j,f in enumerate(subset):
    for n,a in enumerate(f['weak_links']):
        outside=sorted(({loc(k)[0] for k in units[a]}|{t for b in families[a] for t in groups[b]['tractates']})-T)
        large=any(groups[b]['size']>=500 for b in families[a])
        state='outside' if outside else 'oversized' if large else 'missing' if not units[a] else 'available'
        meta.append(dict(case=j,neighbor=n,group=a,scope=state,oversized=large,outside=outside,delivered_core=j<8 and state=='available'))
        counts0[state]+=1
print(counts0,Counter(m['scope'] for m in meta if m['case']<8))
save(priv/'dependency_inventory.json',meta)
