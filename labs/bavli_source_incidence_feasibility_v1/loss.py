"""Post-extraction crosswalk, no allocation."""
from common import *
import gzip
x=json.load(gzip.open(W/'events.gz'))
g=json.load(gzip.open(W/'graph.gz'))['graph']
assert all(digest(W/f)==d for f,d in read(O/'GRAPH.json')['hashes'].items())
selected={r['group'] for r in read(P/'priority.json')}
cross=Counter(); flags=Counter(); roles=Counter(); origins=Counter()
for i,p,r,v,fs,data,rep in x['events']:
    if v=='B':
        old='selected' if data[1] in selected else 'outside'
        orig='candidate_position' if data[4] else 'other_record'
        roles[data[3],data[7]]+=1
    else:
        old='raw';orig='chain' if rep else 'direct_formula'
    state=next((f for f in ('component_scope','hold','nonholder_role','unknown_identity','topic_pending','exposed') if f in fs),'conditional')
    cross[old,orig,state]+=1
    if state=='conditional':flags.update(fs)
    origins[v]+=1
def flat(c):return {'/'.join(k):v for k,v in c.items()}
def edges(v):
    return {(p,r['f']) for i,r in g.items() for p,z in r['people'].items() if z[1]<=v and not r['exposed']}
added=edges('C')-edges('B')
out=dict(state=flat(cross),roles=flat(roles),origins=origins,conditional_overlap=flags,
         raw_increment=stats(added),heldout_C_new_families=len({f for p,f in added}-{f for p,f in edges('B')}))
save(O/'CROSSWALK.json',out)
print(out['state'],out['conditional_overlap'])
