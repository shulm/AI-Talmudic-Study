from freeze import *
original=families
lib=Path(sys.path[0])
# Reconstruct only the pinned strong membership and direct link logic, no allocation.
exec((lib/'replay.py').read_text(encoding='utf8').split('old=set()')[0])
exec('sql='+(lib/'census.py').read_text(encoding='utf8').split('sql=',1)[1].split('weak=')[0])
native=json.load(gzip.open(W/'events.gz'))
assert all(root(i)==v[0] for i,v in native['segments'].items())
audit=[];packets=[]
for j,f in enumerate(subset):
    i=f['problem'];g=f['family']
    assert h(S[i]['text_plain'])==f['source_digest'] and sorted(families[g])==sorted(f['strong_groups'])
    def permitted(a):
        return all(loc(k)[0] in T for k in units[a]) and all(groups[b]['size']<500 and set(groups[b]['tractates'])<=T for b in families[a])
    def doc(k):
        t=S[k]['text_plain']
        return [S[k]['ref'],t,h(t)]
    assert permitted(g)
    focus=sorted(set(window(i,8))|units[g],key=loc)
    dep={};notes={}
    for n,a in enumerate(f['weak_links']):
        ids=sorted(units[a],key=loc) if permitted(a) else []
        dep[n]=[doc(k) for k in ids]
        notes[n]=[a,len(ids),native['exposure'].get(a,[])]
    packet=dict(id=j,anchor=S[i]['ref'],context=[doc(k) for k in focus],links=dep)
    path=priv/f'case{j}.json'
    save(path,packet)
    audit.append(dict(context=[[k,root(k),native['exposure'].get(root(k),[])] for k in focus],dependencies=notes))
    packets.append(dict(family=g,sha=digest(path),context=len(focus),neighbors=notes))
    if j<8:print(j,packet['anchor'],path.stat().st_size,[v[1] for v in notes.values()])
save(priv/'context.json',audit)
save(priv/'blank.json',dict(id=None,necessary_refs=[],links={},roles=[],identities=[],continuation='',scope='',menu=None,uncertainty='',exclusion='',choices=[]))
save(out/'REVIEW_MANIFEST.json',dict(pin='150052210fa62eb052e25786b995372cf1ead9d1',native=read(priv/'verified.json'),parent_files={n:h((O/n).read_text(encoding='utf8')) for n in ['ASSIGNMENT_WITNESS.json','NEXT_REVIEW_MANIFEST.json']},full=counts(original),selected=counts(subset),indices=[plan['families'].index(f) for f in subset],packets=packets,context_sha=digest(priv/'context.json'),blank_sha=digest(priv/'blank.json'),incidences=len(links),unique_edges=len({tuple(sorted((f['family'],n))) for f in subset for n in f['weak_links']}),unique_targets=len(set(i for p,i in links)),batch=8,max_readings=152,max_extra=24,rules=h((out/'RULES.md').read_text(encoding='utf8'))))
