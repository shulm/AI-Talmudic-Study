"""No text, answer indices, candidate menus or optimizer inputs."""
from freeze import *
def measure(events):
    seen=set(); family_block={}; person_cohort={}; problem={}; ids=set()
    rows0=[0]*5; by=defaultdict(Counter); fs=[set() for _ in blocks]
    panel=[set() for _ in range(3)]
    for f in families:
        g=f['family']; b=blocks.index(f['block']); c=(b+1)//2
        for a in f['observations']:
            s=a['person']; j=a['event']
            if j not in events:continue
            assert j not in ids and (s,g) not in seen
            ids.add(j);seen.add((s,g))
            assert family_block.setdefault(g,b)==b and problem.setdefault(g,f['problem'])==f['problem']
            assert person_cohort.setdefault(s,c)==c and not (b and f['background_only'])
            fs[b].add(g);panel[c].add(s);by[s][b]+=1;rows0[b]+=1
    assert ids==events
    assert all(not ((set(plan['identities'][s]['collision_candidates'])-{s})&person_cohort.keys()) for s in person_cohort)
    tests={'background_rows':rows0[0]>=100,'background_families':len(fs[0])>=40,'background_people':len(panel[0])>=5,'development_panel':5<=len(panel[1])<=10,'evaluation_panel':10<=len(panel[2])<=20,'evaluation_query_families':len(fs[4])>=40}
    personal={}
    for c in (1,2):
        for s in sorted(panel[c]):
            n,q=by[s][2*c-1],by[s][2*c]
            tests[s+'_support']=n==4
            tests[s+'_query']=q>=4
            personal[s]=[n,q]
    return dict(rows=rows0,families=list(map(len,fs)),scholars=list(map(len,panel)),personal_support_query=personal,tests=tests,passed=all(tests.values()))
if __name__=='__main__':
    records=[json.loads(x) for x in (out/'ELIGIBILITY_AND_IDENTITY.jsonl').read_bytes().splitlines()]
    states={r['event']:r['status'] for r in records}
    assert len(states)==len(records)==223 and set(states.values())<={'invalid','validated','unresolved','unopened'}
    assert all(r['merge'] is None for r in records) # stop for explicit handling if established
    base=measure(set(states))
    assert base['passed']
    validated=measure({e for e,s in states.items() if s=='validated'})
    optimistic=measure({e for e,s in states.items() if s!='invalid'})
    assert not optimistic['passed']
    save(out/'FIXED_WITNESS_CHECK.json',dict(status='FIXED_WITNESS_REFUTED',order=blocks,base=base,validated=validated,optimistic=optimistic,counts=Counter(states.values()),failed=[k for k,v in optimistic['tests'].items() if not v],removed=[r for r in records if r['status']=='invalid'],unchanged_constraints=['one person per event','one problem per family','one row per person-family','single cohort per person','single block per family','original collision exclusions','no replacements']))
