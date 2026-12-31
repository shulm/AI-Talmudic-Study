"""Read-only authorized replay. Does not dispatch, evaluate a gate or reseal."""
from inventory import *
from collections import Counter
import tempfile
m=read(F/'MANIFEST.json')
assert m['lead_sha']==digest(F/'LEADS.json.gz')
for n,v in m['graph'].items():assert digest(W/n)==v
for n,v in ref['private_outputs'].items():assert digest(V/n)==v
for folder,files in ref['native_sha256'].items():
    for n,v in files.items():assert digest(V/folder/n)==v.lower()
assert digest(V/'context.json')==old['context_sha']
for name,sha in read(F/'PRIVATE_DIGESTS.json')['native'].items():
    assert digest(U/name)==sha,name
rows,private,locks=build()
assert read(F/'LEDGER.json')==rows and read(F/'LAYERED.json')==summarize(rows)
for key,card in private.items():
    saved=read(U/'sealed'/(key+'.json'))
    assert saved==json.loads(json.dumps(card)),key
    assert saved['production_admitted']==saved['human_validated']==False
    if key.startswith('N'):
        j=int(key[1:])
        packet=read(U/'A'/f'b{j//8}.json')[j%8]
        assert len(packet['lines'])<=96
        for seg,line in zip(saved['line_to_segment'],packet['lines'],strict=True):
            assert sql('select ref,text_plain from source_segments where segment_id=?',(seg,)).fetchone()==tuple(line[3:])
gate=read(F/'GATE.json')
assert not gate['open_background'] and gate['opened']==0
assert gate['frozen_input_sha']==digest(F/'PRIVATE_DIGESTS.json')
assert sum(x['usable'] for x in rows)==3
assert len(set(i for x in m['personal'] for i in x['access']))==715
assert len({x['family'] for x in m['personal']+m['background']})==46
assert max(x['context']['entries'] for x in m['personal']+m['background'])<=96
assert all(len(read(U/r/f'r{n}.json'))==size for r in 'AB' for n,size in enumerate([8,8,8,8,2]))
print('PASS',len(private),'cards',len(locks),'sealed reading/adjudication files',
    len(read(F/'PRIVATE_DIGESTS.json')['native']),'private digests')
print(Counter((x['key'][0],x['usable']) for x in rows))
