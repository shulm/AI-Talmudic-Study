from inputs import *
m=read(F/'MANIFEST.json')
assert digest(F/'LEADS.json.gz')==m['lead_sha']
leads=json.load(gzip.open(F/'LEADS.json.gz'))
e,d=load()
out={}
for p in targets:
    l=leads[p]
    graph={x['f'] for x in d['graph'].values() if p in x['people']}
    fresh={x['f'] for x in d['graph'].values() if p in x['people'] and not x['exposed']}
    selected=[x for x in l if not x['loss']]
    assert len(set(x['f'] for x in selected))==len(selected)<=12
    assert set(m['selected'][p])=={x['f'] for x in selected}
    cached=[x for x in ledger[:12] if x['person']==p]
    out[p]=dict(event_counts=m['counts'][p],event_flag_overlap=Counter(k for x in l for k in x['loss']),
        graph_including_exposed=len(graph),graph_excluding_exposure=len(fresh),
        cached=[dict(case=x['case'],family=x['family'],reason=x['reason'],prior_status=x['status']) for x in cached],
        uninspected_candidate_families=sorted(fresh-set(m['cached'])-set(m['selected'][p])),
        alternate_hypothesis_families=len({x['f'] for x in l if x['reason']=='alternative'}),
        collisions=d['aliases'][p],original_unopened_first=sum(x['original'] for x in selected),
        new_link_contacts=sum(any(a['reference61'] for a in x['access'].values()) for x in m['personal'] if p in x['targets']))
assert len(m['background'])==12 and not set(x['family'] for x in m['personal'])&set(m['cached'])
save(F/'FUNNEL.json',out)
for k,v in out.items():print(k,v['graph_including_exposed'],v['graph_excluding_exposure'],len(v['uninspected_candidate_families']),v['original_unopened_first'],v['new_link_contacts'])
