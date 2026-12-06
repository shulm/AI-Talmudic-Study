import json, pathlib, hashlib, importlib.util, collections
O=pathlib.Path(__file__).parent
W=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126'
P=L/'bava_batra/detached_20261206_044'
R=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20d_20261206')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
j=read(L/'audit/BB_NEXT20_READINESS_20261206_088/NEUTRAL_JOB.json');src=read(pathlib.Path(j['source']['path']))
p=read(P/'PROPOSAL_044.json');r=read(R/'final_active_standalone.json')
refs={x['id']:x['ref'] for x in j['source_coordinate_manifest']}
for i,pg in [(28,src['text'][28]),(29,src['text'][29]),(30,src['text'][30])]:
 for n,t in enumerate(pg):
  if (i==28 and n<10) or (i==30 and n>12):continue
  ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'
  print('\nSOURCE',ref,t)
  for name,data in [('P',p),('R',r)]:
   for rec in data['records']:
    if rec['layer'] in ['claims','questions'] and any(refs.get(e['segment_id'])==ref for e in rec['evidence']):print(name,rec['id'],json.dumps(rec['content'],ensure_ascii=False))
