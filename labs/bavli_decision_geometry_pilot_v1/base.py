from pathlib import Path
import json,hashlib,re,time,sys,sqlite3,os
from collections import Counter,defaultdict
W=Path.home()/'g55private'
B=W/'research/bavli_research_dataset_v1'
D=Path('research/decision_functions_2026-12-29/bavli_decision_geometry_pilot_v1')
O=D/'runs/local01'
read=lambda p:json.loads(p.read_bytes())
pins=read(D/'DESIGN.json')['source_pins']
R=Path('F:/Talmud_Workspace/releases')/pins['release_id']
def rows(name):
    with open(R/'jsonl'/(name+'.jsonl'),'rb') as f:
        yield from map(json.loads,f)
def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def key(x):return sha(('55pilot:'+str(x)).encode())
if __name__=='__main__':
    sys.path.insert(0,str(B))
    from bavli_dataset.source import SourceIndex
    root=Path('F:/Sefaria-Export-master/json/Talmud/Bavli')
    idx=SourceIndex.load(B/'supplemental_inputs/source_index.json.gz',root)
    assert set(idx.text_state.values())=={'verified'}
    for s in rows('source_segments'):assert idx.segments[s['segment_id']].raw==s['text']
    db=R/'bavli_v1.sqlite'
    con=sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)
    rel=read(R/'RELEASE.json')
    hashes={}
    for n,i in sorted(rel['tables'].items()):
        hashes[n]=digest(R/'jsonl'/(n+'.jsonl'))
        assert hashes[n]==i['sha256'] and con.execute('select count(*) from '+n).fetchone()[0]==i['rows']
    content=sha(''.join(f'{n}:{h}\n' for n,h in hashes.items()).encode())
    manifest=sha((B/'inputs52.json').read_bytes().replace(b'\r\n',b'\n'))
    assert content==pins['release_content_sha256'] and manifest==pins['input_manifest_sha256']
    save(O/'integrity.json',dict(pins=pins,content=content,manifest=manifest,tables=hashes,source=str(root),source_files=idx.pins,db=str(db),sqlite_bytes_sha256=digest(db)))
