from pathlib import Path
import json, hashlib, sqlite3, re, time
from collections import defaultdict, Counter
from itertools import chain

D=Path('research/decision_functions_2026-12-29')
A=D/'bavli_source_incidence_feasibility_v1'
O=A/'runs/k01'
P=D/'bavli_decision_geometry_pilot_v1/runs/local01'
W=Path.home()/'incidence58private'
W.mkdir(exist_ok=True)
def read(p): return json.loads(p.read_bytes())
def save(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=1)+'\n',encoding='utf8',newline='\n')
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def key(s):return h('55pilot:'+s)
design=read(A/'DESIGN.json')
T=set(design['scope']['source_tractates'])
R=Path('F:/Talmud_Workspace/releases')/design['source']['release_id']
def rows(name):
    with (R/'jsonl'/(name+'.jsonl')).open('rb') as f:yield from map(json.loads,f)
def stats(items):
    pairs=set(items)
    d=Counter(p for p,g in pairs)
    return dict(pairs=len(pairs),families=len({g for p,g in pairs}),people=len(d),
                histogram=dict(Counter(d.values())),thresholds=[sum(x>=k for x in d.values()) for k in (8,12,20)])
if not __debug__: raise RuntimeError('checks required')
