"""Read only prior membership definitions, no discovery replay."""
from pathlib import Path
parent=Path('research/decision_functions_2026-12-31/bavli_outside_graph_v1')
search=parent/'search.py'
exec(search.read_text(encoding='utf8').split('# Explicit name before')[0].replace('Path(__file__).parent','parent'))
private=Path.home()/'verify64private'
if any((private/role/'review.json').exists() for role in 'AB'):
    raise SystemExit('Sealed workspace. Use verify.py instead.')
screen=read(out/'screen.json')
prior64=set(read(out/'review.json')['reference_only_segments'])
assert digest(dest/'findings.json')==read(out/'review.json')['private_hashes']['findings.json']
def meta(i):
    a=root(i)
    return dict(segment=i,ref=S[i]['ref'],root=a,prior=sorted(e['exposure'].get(a,[])),seen_before64=a in history,screen64=i in prior64,scope=a in scope,tractate=loc(i)[0] in T,reserved=a in reserved,graph=a in graph,sha=h(S[i]['text_plain']))
def summarize(j):
    x=screen[j];g=x['family']
    assert g in free and g==root(x['anchor']) and set(x['neighbors'])==weak[g]
    adj={k:sorted(units[k],key=loc) for k in weak[g]}
    return dict(core=[meta(i) for i in sorted(units[g],key=loc)],neighbors={k:[meta(i) for i in v] for k,v in adj.items()},around=[meta(i) for i in window(x['anchor'],12)])
data={str(j):summarize(j) for j in (42,57,58)}
save(private/'meta.json',data)
for k,z in data.items():
    print(k,'core',len(z['core']),[(i,len(v),Counter(x['ref'].rsplit(' ',1)[0] for x in v)) for i,v in z['neighbors'].items()])
    print('reserved', [x['ref'] for x in z['around'] if x['reserved']])


bundle={}
for j,item in data.items():
    refs=item['around']
    bundle[j]=dict(anchor=S[screen[int(j)]['anchor']]['ref'],lines=[[x['ref'],S[x['segment']]['text_plain']] for x in refs if x['tractate'] and not x['reserved']],links=[[[x['ref'],S[x['segment']]['text_plain']] for x in entries if x['tractate'] and not x['reserved']] for entries in sorted(item['neighbors'].values(),key=len,reverse=True)])
for role in 'AB':
    f=private/role
    f.mkdir(exist_ok=True)
    save(f/'packet.json',bundle)
for t in [1,2]:
    p=U/'A'/f'd{t}.json'
    assert digest(p)==read(F/'LOCAL_SEALS.json')['dossiers'][str(t)]['sha']
    save(private/f'compare{t}.json',read(p))
