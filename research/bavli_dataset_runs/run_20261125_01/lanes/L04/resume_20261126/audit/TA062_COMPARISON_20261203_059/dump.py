exec(open(__file__.replace('dump.py','inspect.py'),encoding='utf-8-sig').read().split("a=load")[0])
j=load(R/'neutral_job.json'); src=load(pathlib.Path(j['source']['path']))
a=load(P/'detached_snapshot.json'); b=load(R/'final/replayed_state.json')
for n,s in enumerate(j['source_coordinate_manifest']):
 if not int(__import__('sys').argv[1])<=n<int(__import__('sys').argv[2]):continue
 print('\nSOURCE',s['ref'],src['text'][s['source_index'][0]][s['source_index'][1]])
 for label,st in [('P',a),('R',b)]:
  print(label)
  for z in st['records']:
   if z.get('release_state')!='valid' or not any(e['segment_id']==s['id'] for e in z['evidence']):continue
   if z['layer']=='structure':continue
   print(z['id'],z['layer'],json.dumps(z['content'],ensure_ascii=False),json.dumps(z['uncertainty'],ensure_ascii=False))
