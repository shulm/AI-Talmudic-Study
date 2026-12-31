"""Private case-card contract and fail-closed inventory controls."""
from inputs import *
import copy
def require(test,field):
    if not test:raise ValueError(field)
def menu(q,c,a):
    require(isinstance(q,str) and q.strip() and c and 2<=len(a)<=4 and len(set(a))==len(a),'menu')
    require(all(isinstance(t,str) and t.strip().lower().strip('.!?') not in ('','yes','no','כן','לא') for t in a),'bare')
def clear(x):
    return (x['scope'] and x['role']=='holder' and x['coherent'] and x['history']
            and not x['prior'] and not x['dependencies'] and x['local'] and x['choice'])
def formulation(x,seal):
    require(set(x)=={'question','conditions','alternatives'},'label or metadata')
    menu(**dict(q=x['question'],c=x['conditions'],a=x['alternatives']))
    require(h(json.dumps(x,sort_keys=True))==seal,'material change')
def unique(xs):
    keys=[(x['person'],x['family']) for x in xs]
    require(len(set(keys))==len(keys),'duplicate')
def seal(path):
    expect=path.with_suffix('.sha256').read_text(encoding='utf-8-sig').strip().split()[0].lower()
    require(digest(path)==expect,path.name)
    return expect
def readers():
    # Verify ALL paired locks before allowing comparison.
    paths=[U/r/f'r{n}.json' for r in 'AB' for n in range(5)]
    locks={str(p.relative_to(U)):seal(p) for p in paths}
    for r in 'AB':
        for n,v in read(F/'PACKETS.json')['sha'].items():require(digest(U/r/n)==v,n)
    return locks
def checkrow(x,b):
    j,scope,q,c,a,ps,need,notes,links=x
    require(j==b['id'] and b['lines'] and len(b['lines'])<=96,'id/context')
    if a:menu(q,c,a)
    require(set(need)<=set(range(len(b['lines']))),'reference')
    spans=[]
    for name,role,chain1,y,n,quote,statement in ps:
        require(type(n)==int and 0<=n<len(b['lines']),'evidence line')
        require(y is None or type(y)==int and 0<=y<len(a),'choice index')
        text=b['lines'][n][-1]
        require(quote and quote in text,'anchor')
        spans.append(dict(line=n,sha=h(text),matches=[[k,k+len(quote)] for k in range(len(text)) if text.startswith(quote,k)]))
    return spans
def tests():
    ok=dict(scope=True,role='holder',coherent=True,history=True,prior=False,dependencies=False,local=True,choice=True)
    assert clear(ok)
    outcomes={}
    for label,delta in [('narrative',dict(scope=False)),('presenter',dict(role='reporter')),
        ('pooled',dict(coherent=False)),('identity',dict(history=False)),('exposure',dict(prior=True)),('link',dict(dependencies=True))]:
        assert not clear({**ok,**delta});outcomes[label]='excluded'
    example=dict(question='Which rule applies?',conditions='If the actor did not consent',alternatives=['Payment is due','Payment is waived'])
    bound=h(json.dumps(example,sort_keys=True));formulation(example,bound)
    for label,delta in [('negation',dict(conditions='If the actor did consent')),('condition',dict(conditions='Always')),
        ('label',dict(chosen=0)),('yes_no',dict(alternatives=['yes','no'])),('duplicate',{})]:
        try:
            if delta:formulation({**example,**delta},bound)
            else:unique([dict(person='p',family='f')]*2)
        except ValueError:outcomes[label]='rejected'
        else:raise AssertionError(label)
    tasks=read(V/'formulations.json');choices=read(V/'sealed_choices.json')
    assert set(tasks)==set(choices)=={'0','2','3','4','5','6'}
    for n,x in tasks.items():
        f=x['formulation']
        formulation(f,h(json.dumps(f,sort_keys=True)))
        assert all(0<=a<len(f['alternatives']) for a in choices[n]['local_choice'].values())
    assert [x['event'] for x in ledger if x['status']=='invalid']==[9393,9707,35583,47222,48869,13978,11593]
    save(F/'TESTS.json',dict(checks=outcomes,cached_menus=len(tasks),cached_failed_nominations=7))
if __name__=='__main__':tests()
