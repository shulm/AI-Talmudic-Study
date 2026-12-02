from validate import *
if __name__=='__main__':
 refs=j['core_refs'][int(sys.argv[1]):int(sys.argv[2])] if len(sys.argv)>2 else rd(R/'delegated161/exposure.json')['original_displayed_context_refs']
 for ref in refs:
  print('\n###',ref,texts[ref])
  for label,rs in [('P',pp),('R',rr)]:
   for x in rs:
    if x['layer'] in ['claims','questions','edges','attributions'] and any(mp.get(e['segment_id'],e['segment_id'])==ref for e in x['evidence']):
     print(label,x['id'],json.dumps(x['content'],ensure_ascii=False))
