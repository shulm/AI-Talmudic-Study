from base import *
S={s['segment_id']:s for s in rows('source_segments')}
for j,x in enumerate(read(O/'priority.json')):
    folder=W/('batch'+str(j//80))
    folder.mkdir(exist_ok=True)
    doc='\n'.join(('*' if i in x['focus'] else ' ')+S[i]['ref']+' '+S[i]['text_plain'] for i in x['context'])
    (folder/f'{j:03}.txt').write_text(doc,encoding='utf8')
save(W/'blank.json',dict(id=None,question='',conditions='',alternatives=[],positions=[dict(holder='',choice=None,reporter='',chain=[],stage='',evidence_ref='',quote='')],continuation='',uncertainty='',exclude=''))
