exec((__import__('pathlib').Path(__file__).parent/'detail.py').read_text(encoding='utf-8-sig').split('for ref')[0])
for ref in ['Bava Batra 15a:16','Bava Batra 15b:7','Bava Batra 15b:8','Bava Batra 15b:9','Bava Batra 15b:10']:
 print('\n',ref)
 print(src['text'][int(ref.split()[-1].split(':')[0][:-1])*2-2+(ref.split()[-1].split(':')[0][-1]=='b')][int(ref.split(':')[-1])-1])
 for name,rr in [('P',active),('R',r['records'])]:
  for z in rr:
   if z['layer'] in ['claims','questions'] and any(refs.get(e['segment_id'])==ref for e in z['evidence']):print(name,z['id'],json.dumps(z['content'],ensure_ascii=False))
print('ALL CLAIM KEYS')
for name,rr in [('P',active),('R',r['records'])]:
 print(name,[(z['id'],[refs[e['segment_id']] for e in z['evidence'] if e['segment_id'] in refs]) for z in rr if z['layer']=='claims' and any(e['segment_id'] in refs for e in z['evidence'])])

