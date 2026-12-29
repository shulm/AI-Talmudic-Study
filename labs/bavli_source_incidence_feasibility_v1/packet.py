"""Describe an existing checked allocation only. Never selects replacements."""
from common import *
import gzip
z=read(O/'ASSIGNMENT_WITNESS.json')
d=json.load(gzip.open(W/'graph.gz'));g=d['graph']
native=json.load(gzip.open(W/'events.gz'))
for f,s in read(O/'GRAPH.json')['hashes'].items():assert digest(W/f)==s
# Recover peripheral exposure for every segment, including those without an event.
roots={i:r[0] for i,r in native['segments'].items()}

plans={}
for label,r in z.items():
    if r['status']!='CANDIDATE_WITNESS_FOUND':continue
    assert read(O/'CHECK.json')[label]['rows']==len(r['rows'])
    obs=defaultdict(list);ppl=defaultdict(list);cells={};ctx=defaultdict(set)
    for b,i,p,j in r['rows']:
        x=g[i];e=native['events'][j]
        assert e[0]==i and e[1]==p and e[3]<=label[0]
        assert not set(e[4])&{'hold','component_scope','unknown_identity','nonholder_role','topic_pending'}
        assert b==0 or 'exposed' not in e[4]
        cells[x['f']]=b
        for k in x['padding']:ctx[k].add(b)
        obs[i].append(dict(event=j,person=p,role=e[2],origin=e[3],flags=e[4],reporter_candidates=e[6]))
        ppl[p].append(i)
    assert len(cells)==len(obs)<=320
    blocks=design['target']['family_blocks']
    packet=[]
    for i,xs in obs.items():
        x=g[i];b=cells[x['f']]
        # One-for-one structural margin only. No substitute is selected.
        substitutes=sum(y['f'] not in cells and (b==0 or not y['exposed'])
            and all(a['person'] in y['people'] and y['people'][a['person']][1]<=label[0] for a in xs)
            and all(not ctx[k]-{b} for k in y['padding']) for y in g.values())
        # Never distribute context automatically. Unknown peripheral roots are withheld too.
        withheld=[s for s in x['padding'] if s!=i and (s not in roots or
            set(native['exposure'].get(roots[s],[]))-{'incident'})] if b else []
        packet.append(dict(withhold_pending_context_check=withheld,problem=i,family=x['f'],block=blocks[b],source_digest=x['digest'],
           strong_groups=x['groups'],observations=xs,weak_links=x['weak'],background_only=x['exposed'],
           compatible_unselected_problems=substitutes,context=x['padding']))
    packet.sort(key=lambda x:(x['compatible_unselected_problems']>0,x['compatible_unselected_problems'],x['family']))
    plans[label]=dict(families=packet, identities={p:dict(problems=v,collision_candidates=d['aliases'][p]) for p,v in ppl.items()})
save(O/'NEXT_REVIEW_MANIFEST.json',dict(plans=plans,reserve=[],authorized=False,questions=[
    'Is this one in-scope problem with shared conditions and genuinely competing alternatives?',
    'Which proposed authorities hold positions rather than reporting, querying or transmitting?',
    'Do continuation, variants or retraction disqualify the problem?',
    'Can each proposed identity be substantiated across its packets and distinguished from aliases and homonyms?',
    'Are named weak neighbors or peripheral contexts substantive parallels, duplicates or exposed? Quarantine if unresolved.',
    'Can a neutral formulation preserve conditions, negation and stable proposition polarity without revealing an answer?']))
