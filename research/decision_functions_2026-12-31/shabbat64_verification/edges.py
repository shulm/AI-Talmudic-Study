from pathlib import Path
import json,sqlite3,hashlib
priv=Path.home()/'verify64private'
meta=json.loads((priv/'meta.json').read_bytes())
release=Path('F:/Talmud_Workspace/releases/bavli_v1_c3925a513961')
sql=sqlite3.connect((release/'bavli_v1.sqlite').as_uri()+'?mode=ro',uri=True).execute
out=[]
for j,x in meta.items():
    for g,neighbor in x['neighbors'].items():
        refs={v['segment']:v['ref'] for v in x['core']+neighbor}
        a={v['segment'] for v in x['core']}
        b=set(refs)-a
        def hit(i,k):return i in a and k in b or k in a and i in b
        links=[]
        for edge,i,k in sql('select edge_id,src_segment_id,tgt_segment_id from segment_parallel_edges'):
            if hit(i,k):links.append([edge,refs[i],refs[k]])
        for edge,pairs in sql('select edge_id,evidence_segments from parallel_edges'):
            for i,k in json.loads(pairs or '[]'):
                if hit(i,k):links.append([edge,refs[i],refs[k]])
        out.append(dict(case=j,root=g,links=links,available=sum(v['tractate'] and not v['reserved'] for v in neighbor),size=len(neighbor)))
assert [len(r['links']) for r in out]==[3,3,2]
(Path(__file__).parent/'edges.json').write_bytes((json.dumps(out,indent=1)+'\n').encode())
