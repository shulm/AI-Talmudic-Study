exec((__import__('pathlib').Path(__file__).parent/'source_inspection.py').read_text(encoding='utf-8-sig').split('for i,pg')[0])
cand=read(P/'DETACHED_SNAPSHOT_044.json');active=[z for z in cand['records'] if z['release_state']=='valid'];core=set(refs)
for ref in j['core_refs']:
 print('\nCELL',ref)
 for name,rr in [('P',active),('R',r['records'])]:
  for z in rr:
   if z['layer'] in ['attributions','edges'] and any(refs.get(e['segment_id'])==ref for e in z['evidence']):print(name,z['id'],json.dumps(z['content'],ensure_ascii=False), 'U',z['uncertainty'])

