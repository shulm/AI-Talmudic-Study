from freeze import *
from renderer import render,digest as text_digest,query_adapter
m=read(out/'REVIEW_MANIFEST.json')
assert digest(priv/'context.json')==m['context_sha']
ctx=read(priv/'context.json')
locks=read(priv/'locks.json')
for folder,files in locks.items():
    for name,d in files.items():assert digest(priv/folder/name)==d.lower()
def load_reader(letter):
    home=priv/letter
    r=read(home/'review.json')
    ev=read(home/'evidence.json')
    assert sorted(x['id'] for x in r)==list(range(8))
    for j,x in enumerate(sorted(r,key=lambda z:z['id'])):
        path=home/f'case{j}.json'
        assert digest(path)==m['packets'][j]['sha']
        case=read(path)
        context={t[0]:s for s,t in zip(ctx[j]['context'],case['context'],strict=True)}
        assert set(x['necessary_refs'])<=context.keys(),j
        exposed=[context[ref][0] for ref in x['necessary_refs'] if set(context[ref][2])-{'incident'}]
        x['prior']=exposed
        if x['menu']:
            menu=x['menu']
            assert 2<=len(menu['alternatives'])<=4
            for text in [menu['question'],menu['conditions'],*menu['alternatives']]:
                output,log=render(text,'formulation',text_digest(text),[],protected=[(0,len(text))],reviewed=True)
                assert output==text and not log['edits']
            assert all(len(t.split())>=2 for t in menu['alternatives'])
    return sorted(r,key=lambda z:z['id']),ev
def adapter_guard():
    # No predictive input is authorized here.
    try:query_adapter([],{},authorized_queries=[],authorized_support={})
    except ValueError:return True
    raise AssertionError()

if __name__=='__main__':
    assert adapter_guard()
    a,ea=load_reader('A');b,eb=load_reader('B')
    contract=dict(reference_origin='independent_ai_source_review',human_validated=False,production_admitted=False,permitted_use='source_validation_and_future_protocol_preparation')
    def holder(s):
        return {'תנא קמא בשחזור הסוגיה':'תנא קמא','חכמים':'רבנן'}.get(s,s.replace('״','"'))
    tasks={};outcomes={};pairs=[];anchors=0
    for j,(u,v) in enumerate(zip(a,b)):
        f=subset[j]
        assert u['id']==v['id']==j
        packet=read(priv/f'case{j}.json')
        source={r:t for r,t,d in packet['context'] if h(t)==d}
        assert len(source)==len(packet['context'])
        common_prior=sorted(set(u['prior'])&set(v['prior']))
        assert bool(u['menu'])==bool(v['menu'])==(j not in [1,7])
        for x in [u,v]:assert set(x['links'])==set(packet['links'])
        pairs.append(dict(case=j,anchor=packet['anchor'],necessary=[len(x['necessary_refs']) for x in (u,v)],joint_prior=common_prior,paired_menu=bool(u['menu']),link_count=len(packet['links'])))
        if not u['menu']:continue
        def aligned(evidence,reverse):
            nonlocal_choices={}
            for p in evidence[str(j)]['choices']:
                assert p['quote'] and p['quote'] in source[p['ref']]
                assert p['index'] in (0,1)
                person=holder(p['holder'])
                assert person not in nonlocal_choices
                nonlocal_choices[person]=p['index']^int(reverse)
            return nonlocal_choices
        ca=aligned(ea,False);cb=aligned(eb,j in (2,4))
        assert ca==cb and set(ca.values())=={0,1},j
        anchors+=len(ca)+len(cb)
        # Use reader A polarity, conditions and local ordering, expand deictic references.
        menu=dict(u['menu'])
        if j==3:menu['conditions']=v['menu']['conditions']
        if j in [2,3,4,5,6]:
            menu['alternatives']=[menu['conditions'].rstrip('.')+'. '+t for t in menu['alternatives']]
        for t in [menu['question'],menu['conditions'],*menu['alternatives']]:
            assert render(t,'formulation',text_digest(t),[],protected=[(0,len(t))],reviewed=True)[0]==t
        tasks[j]=dict(**contract,researcher_reformulation=True,problem=f['problem'],family=f['family'],formulation=menu,local_only=True)
        outcomes[j]=dict(local_choice=ca,evidence_keys=['A','B'],anonymous_excluded_from_person_credit=j in (2,6))
    save(priv/'formulations.json',tasks)
    save(priv/'sealed_choices.json',outcomes)
    save(out/'REFERENCE_RECEIPT.json',dict(**contract,freeze='9553cfba3af04c4cde2b7a02c8826cc4bb5a4412',readers=['GPT-6 A','GPT-6 B'],isolation='clean contexts, separate folders and instructions, shared host',native_sha256=locks,private_outputs={n:digest(priv/n) for n in ['formulations.json','sealed_choices.json','dependency_inventory.json']},cases=pairs,opened=list(range(8)),unfinished=[],assessments=16,adjudications=0,local_tasks=len(tasks),local_choices=sum(len(x['local_choice']) for x in outcomes.values()),matched_quotes=anchors,adapter_rejects_empty=True,authorization_for_scoring=False))
