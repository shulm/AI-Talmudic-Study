from schema import *

def cases():
    m=read(F/'MANIFEST.json')
    assert readers()==read(F/'LOCAL_SEALS.json')['locks']
    for n in range(5):
        packets=read(U/'A'/f'b{n}.json')
        rr={r:{x[0]:x for x in read(U/r/f'r{n}.json')} for r in 'AB'}
        for b in packets:
            j=b['id'];meta=m['personal'][j];context=meta['context']
            keys=context['focus']+list(chain.from_iterable(context['links'].values()))
            assert len(keys)==len(b['lines'])==context['entries']
            assert all(row[0]==k for k,row in enumerate(b['lines']))
            card=dict(family_id=meta['family'],focal_problem_id=meta['anchor'],index=j,
                source_digest=digest(U/'A'/f'b{n}.json'),release=cfg['source'],line_to_segment=keys,
                source_packet=f'A/b{n}.json',reference_only_access=['GPT-6 A','GPT-6 B'],
                identity_hypothesis=meta['targets'],prior_roles=meta['old_blocks'],
                permitted_use='private_source_validation_only',human_validated=False,
                production_admitted=False,scoring=False,review_provenance={},weak=context['links'])
            for r in 'AB':
                x=rr[r][j]
                spans=checkrow(x,b)
                _,scope,q,c,a,ps,need,notes,links=x
                card['review_provenance'][r]=dict(lock=digest(U/r/f'r{n}.json'),scope=scope,neutral_question=q,
                    material_conditions=c,competing_propositions=a,positions=ps,exact_spans=spans,
                    required_context=need,qualifications=notes,link_decisions=links)
            required=sorted({k for r in 'AB' for k in rr[r][j][6]}|
                            {p[4] for r in 'AB' for p in rr[r][j][5]}|
                            {keys.index(meta['anchor'])})
            card['historical_exposure']={keys[k]:meta['access'][keys[k]] for k in required}
            card['prior_block']=any(set(v['prior'])-{'incident'} or v['oversized'] or v['unknown_root']
                                    for v in card['historical_exposure'].values())
            card['missing_neighbor']=any(not x for x in context['links'].values())
            yield card
if __name__=='__main__':
    for c in cases():
        print(c['index'],c['prior_block'],c['missing_neighbor'])
        for r,v in c['review_provenance'].items():
            print(r,v['scope'],v['neutral_question'],v['material_conditions'],v['competing_propositions'],
                  [(p[0],p[1]) for p in v['positions']])
