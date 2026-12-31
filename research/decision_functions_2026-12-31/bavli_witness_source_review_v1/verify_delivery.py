from fixed import *
import subprocess
manifest=read(out/'REVIEW_MANIFEST.json')
checker=read(out/'FIXED_WITNESS_CHECK.json')
def gitblob(path):
    return subprocess.check_output(['git','show',manifest['pin']+':'+path.as_posix()])
for n,v in manifest['parent_files'].items():assert hashlib.sha256(gitblob(O/n)).hexdigest()==v
assert h((out/'RULES.md').read_text(encoding='utf8'))==manifest['rules']
assert [families[i] for i in manifest['indices']]==subset
for j,p in enumerate(manifest['packets']):
    assert p['family']==subset[j]['family'] and digest(priv/f'case{j}.json')==p['sha']
for folder in ['A','B']:
    assert digest(priv/folder/'blank.json')==manifest['blank_sha']
    assert {p.name for p in (priv/folder).glob('case*.json')}=={f'case{i}.json' for i in range(8)}
all_ids={a['event'] for f in families for a in f['observations']}
single=measure(all_ids-{11593})
assert not single['passed'] and single['personal_support_query']['per_834d1750783536cd778a']==[3,4]
assert sum(checker['optimistic']['rows'])==216
assert sum(checker['optimistic']['families'])==187
assert checker['optimistic']['personal_support_query']['per_485e1ea014e67304fc39']==[4,3]
context=read(priv/'context.json')
seen={x[0] for packet in context[:8] for x in packet['context']}
assert not seen.intersection(f['problem'] for f in families if f not in subset[:8])
cases=read(out/'REFERENCE_RECEIPT.json')['cases']
assert len(cases)==8
neighbors=read(priv/'dependency_inventory.json')
assert len(neighbors)==108
assert sum(x['delivered_core'] for x in neighbors)==4
assert all(x['scope']=='outside' or x['scope']=='available' for x in neighbors)
print('parent LF hashes, scope, packet delivery, independent single-removal failure, optimistic totals verified')
