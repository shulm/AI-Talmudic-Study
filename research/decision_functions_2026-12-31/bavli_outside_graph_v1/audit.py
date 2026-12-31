"""Build public dispositions from the private first-pass reading. No fitting."""
from pathlib import Path
import json,hashlib
out=Path(__file__).parent
dest=Path.home()/'outside60private'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_bytes((json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n').encode())
screen=read(out/'screen.json')
why={
'contrast':[2,6,37,42,57,58],
'definition_or_possible_compatibility':[28,36],
'versions_or_missing_continuation':[18,41,49],
'reason_or_application_without_two_direct_rulings':[3,4,7,11,17,30,40,47,51,54,59],
'collective_anonymous_or_single_side':[10,12,27,31,35,45,48],
'report_precedent_or_unrelated_statements':[9,15,19,26,29,50,52,53],
'outside_procedure_scope':[0,1,5,8,13,14,16,20,21,22,23,24,25,32,33,34,38,39,43,44,46,55,56]}
assert sorted(sum(why.values(),[]))==list(range(len(screen)))
assert len({x['family'] for x in screen})==len(screen)==60
texts=read(dest/'texts.json')
cards=read(dest/'findings.json')
assert [x['case'] for x in cards]==why['contrast']
spans=0
for c in cards:
    x=screen[c['case']]
    assert not c['training_allowed'] and not c['identity_verified']
    assert 2<=len({p['holder_surface'] for p in c['local_readings']})==len(c['local_readings'])<=4
    for p in c['local_readings']:
        i=p['segment']
        assert i in x['focus']
        ref,t=texts[i]
        assert ref==p['ref'] and hashlib.sha256(t.encode()).hexdigest()==p['source_sha256']
        assert t[p['start']:p['end']]==p['quote'] and p['holder_surface'] in p['quote']
        spans+=1
# Count inspected focus and conservatively reserve the entire accessible envelope.
ids=set(read(dest/'other.json'))
for x in screen:
    assert all(not flags for k,g,flags in x['context'] if k in x['focus'])
    ids.update(x['focus'])
    ids.update(k for k,g,flags in x['context'] if k in texts)
ids.update(texts)
save(out/'review.json',dict(dispositions=why,private_hashes={n:sha(dest/n) for n in ['findings.json','texts.json','other.json']},spans=spans,reference_only_segments=sorted(ids),extra_screened=read(dest/'other.json'),training=False))
print(len(ids),spans)
