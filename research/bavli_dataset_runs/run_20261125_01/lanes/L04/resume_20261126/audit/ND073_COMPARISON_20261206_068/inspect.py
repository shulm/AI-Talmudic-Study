import json,pathlib,sys
P=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126')
R=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20b_20261203')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
j=read(P/'audit/ND_NEXT20_READINESS_20261203_053/NEUTRAL_JOB.json');src=read(pathlib.Path(j['source']['path']));p=read(P/'nedarim/detached_20261203_073/proposal_073.json');r=read(R/'FINAL_GRAPH.json')
a,b=map(int,sys.argv[1:])
for coord in j['source_coordinate_manifest'][a:b]:
 sid=coord['id'];i,k=coord['source_index'];print('\nSOURCE',coord['ref'],src['text'][i][k])
 for label,g in [('P',p),('R',r)]:
  print(label)
  for x in g['records']:
   if x.get('release_state','valid')=='valid' and any(e['segment_id']==sid for e in x['evidence']):
    print(x['id'],x['layer'],json.dumps(x['content'],ensure_ascii=False), 'UNC',x['uncertainty'])
