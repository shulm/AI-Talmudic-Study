# Reconstruct pinned native export bytes in memory; no locks or canonical writes.
expected={}
for layer in m.LAYERS[:-1]:expected[layer+'.jsonl']=b''.join(m.encoded(r) for r in s['records'] if r['layer']==layer)
expected['coverage.json']=m.encoded(s['coverage']);expected['qualification.json']=m.encoded(dict(snapshot_sha256=sh,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'));expected['unresolved.json']=m.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']]);active=[r for r in s['records'] if r['release_state']=='valid']
for sug in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in sug['evidence']};rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])];expected['per_sugya/'+sha(sug['id'].encode())+'.json']=m.encoded(dict(structure=sug,records=rows,selection='segment-overlap context, not semantic containment'))
for name in ['export_1','export_2']:
 E=P/name;assert h(E/'manifest.json')=='c267d896d3c1635404cbe97808301a6d130592e799756f01eb15166b646ad6df';manifest=rd(E/'manifest.json');assert set(manifest['files'])==set(expected)
 for f,b in expected.items():assert (E/f).read_bytes()==b and manifest['files'][f]==sha(b)
 assert {f.relative_to(E).as_posix() for f in E.rglob('*') if f.is_file()}==set(expected)|{'manifest.json'}
