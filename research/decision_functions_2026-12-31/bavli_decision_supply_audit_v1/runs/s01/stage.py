from inputs import *
m=read(F/'MANIFEST.json')
stamp={}
for r in 'AB':
    folder=U/r;folder.mkdir(exist_ok=True)
    for n in range(5):
        out=[]
        for x in m['personal'][8*n:8*n+8]:
            q=x['context']; assert q['status']=='ok' and q['entries']<=96
            lines=[]
            for group,ids in enumerate([q['focus'],*q['links'].values()]):
                for i in ids:
                    ref1,t=sql('select ref,text_plain from source_segments where segment_id=?',(i,)).fetchone()
                    lines.append([len(lines),group,'*' if i==x['anchor'] else '',ref1,t])
            out.append(dict(id=x['id'],lines=lines,links=len(q['links'])))
        p=folder/f'b{n}.json'
        assert not p.exists()
        save(p,out);stamp[p.name]=digest(p)
save(F/'PACKETS.json',dict(freeze='e2a36e7e69265b82f6faf0c6f928cba87afa94c5',sha=stamp,entries=sum(x['context']['entries'] for x in m['personal'])))
