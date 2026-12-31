"""Read-only evidence replay, emit only public aggregates to stdout."""
from pathlib import Path
import json,hashlib,sqlite3,sys
here=Path(__file__).parent
w=Path.home()/'verify64private'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(t):return hashlib.sha256(t.encode()).hexdigest()
locks=read(here/'LOCKS.json')
for n,v in locks.items():assert sha(w/n)==v,n
release=Path('F:/Talmud_Workspace/releases/bavli_v1_c3925a513961')
sql=sqlite3.connect((release/'bavli_v1.sqlite').as_uri()+'?mode=ro',uri=True).execute
parent=here.parent/'bavli_outside_graph_v1'
assert sha(Path.home()/'outside60private/findings.json')==read(parent/'review.json')['private_hashes']['findings.json']
screen=read(parent/'screen.json')
meta=read(w/'meta.json')
cases=read(w/'A/packet.json')
assert cases==read(w/'B/packet.json')
seen=set()
def check(ref,t):
    i,=sql('select segment_id from source_segments where ref=? and text_plain=?',(ref,t)).fetchone()
    seen.add(i)
    return i
seals=read(here.parent/'bavli_decision_supply_audit_v1/runs/s01/LOCAL_SEALS.json')
for n in ['1','2']:
    original=Path.home()/f's62private/A/d{n}.json'
    assert sha(original)==seals['dossiers'][n]['sha']
    assert read(w/f'compare{n}.json')==read(original)
    for window in read(original)['sources'].values():
        for ref,t in window:check(ref,t)
original={str(c['case']):c for c in read(Path.home()/'outside60private/findings.json')}
results={}
for j,item in cases.items():
    x=meta[j]
    assert set(x['neighbors'])==set(screen[int(j)]['neighbors'])
    info={s['ref']:s for s in x['around']+sum(x['neighbors'].values(),[])}
    lines=dict(item['lines']+sum(item['links'],[]))
    for ref,t in lines.items():
        s=info[ref]
        assert s['tractate'] and not s['reserved'] and h(t)==s['sha'] and check(ref,t)==s['segment']
    readers=[];pairs=[];spans=[]
    for folder in ['A','B']:
        r=read(w/folder/'review.json')[j]
        assert j in read(w/folder/'identity.json')
        req=set(r['necessary'])
        assert req<=lines.keys()
        readers.append(req)
        keys=[]
        for p in r['positions']:
            t=lines[p['ref']];q=p['quote']
            assert q in t and q
            spans.append((folder,p['ref'],t.index(q),len(q)))
            keys.append([p['ref'],p['holder'].replace('׳',"'")])
        pairs.append(sorted(keys))
    assert pairs[0]==pairs[1]
    for claim in original[j]['local_readings']:
        ref=claim['ref']
        assert [ref,claim['holder_surface']] in pairs[0]
        assert lines[ref][claim['start']:claim['end']]==claim['quote']
        assert h(lines[ref])==claim['source_sha256']
    union=set.union(*readers); common=set.intersection(*readers)
    assert all(info[r]['screen64'] for r in [item['anchor']])
    results[j]=dict(root=screen[int(j)]['family'],ref=item['anchor'],positions_per_reader=len(pairs[0]),matched_spans=len(spans),necessary_union=sorted(union),prior_joint=sorted(r for r in common if info[r]['seen_before64']),prior_union=sorted(r for r in union if info[r]['seen_before64']))
assert all(v['prior_joint'] for v in results.values())
print(json.dumps(dict(cases=results,accessed_segments=sorted(seen),fresh_clearances=0),indent=1,sort_keys=True))
