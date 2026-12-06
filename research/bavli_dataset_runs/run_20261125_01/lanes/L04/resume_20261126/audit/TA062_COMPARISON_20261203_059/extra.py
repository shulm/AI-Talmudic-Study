exec(open(__file__.replace('extra.py','inspect.py'),encoding='utf-8-sig').read().split('a=load')[0])
for lab,f in [('P',P/'proposal.json'),('R',R/'final/replayed_state.json')]:
 x=load(f);print(lab)
 for z in x['records']:
  if z['layer']=='structure' and z.get('release_state','valid')=='valid':print(z['id'],z['content'],[(e['segment_id'],e['start_char'],e['end_char']) for e in z['evidence']])
 for c in x['coverage']:
  if c['layer']=='reconciliation':print(c)
