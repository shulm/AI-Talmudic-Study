"""S01 adjudicated synthesis. No fitting, selection or substitution."""
from cards import cases
from identity import identity
from schema import *
from itertools import chain
# Focal role and local menu judgments after semantic reconciliation.
# Each row describes the nominated identity only. Do not transfer a different speaker's menu.
notes=[
'qualified single position after attribution relocation',
'incomplete mapping across primary and secondary support distinctions',
'different named authority; concession',
'cited precedent does not establish focal extension',
'analogy from a separate case',
'single speaker resolves question',
'qualified single position',
'competing rules with timing and alternate reconciliations',
'reporter only',
'single position, purpose distinguishes cases',
'reporting and harmonization',
'single conditional position, two presentations',
'unassigned pair, no ordinal inference',
'interpreter of other positions',
'paired timing dispute',
'two matched alternatives after separating another operation',
'censure does not determine liability or permission under identical danger conditions',
'competing blessing requirements, meal qualifications',
'local contrast against closing ruling; rejected for usable supply',
'new eligibility contrast; linked continuation belongs to same analysis',
'matched travel conditions',
'conditions not aligned for alternatives',
'failed attempt distinguished from completed assignment',
'alternative proofs, no opposing procedural outcomes',
'nonprocedural evaluation',
'reported practice, no personal choice between explanations',
'actor, interpretation by another',
'evaluation of earlier views, assigned explanations not a personal menu',
'general principle applied by the discussion, no direct focal ruling',
'competing transmissions of applications, no single maintained personal choice',
'narrative, no procedure',
'qualified contrast; same governing distinction as cached P2',
'monetary obligation with means distinguished from lack of means',
'liability issue distinct from preceding argument']
local={0,1,5,6,7,9,11,14,15,16,17,18,19,20,21,22,23,28,29,31,32,33}
choice={7,14,15,17,18,19,20,31,32,33}
pending={1,16,28,29}
expected={3:'B',4:'B',15:'B',18:'B',28:'A',29:'A',32:'B'}
# Menus aligned by meaning. Only the two pecking alternatives correspond across N15.
align={7:[0,1],14:[0,1],15:[0,1,None],17:[0,1,2],18:[0,1],19:[0,1],20:[0,1],31:[0,1],32:[0,1],33:[0,1]}
surface=[{'רבה'},{'רב הונא'},{'רבי',"ר'"},{'ר"ש',"ר' שמעון",'רבי שמעון'}]
def build():
    pair,locks=identity()
    locks['C/judgments.json']=seal(U/'C/judgments.json')
    assert locks==read(F/'DOSSIER_SEALS.json')
    locks['C/history.json']=seal(U/'C/history.json')
    adj=read(U/'C/judgments.json'); hist=read(U/'C/history.json')
    assert {int(k):v[0] for k,v in adj.items()}==expected
    assert set(hist)=={k for a,b in pair for k in a if a[k][1]!=b[k][1]}
    assert len(hist)+len(adj)<=12
    allrows=[];private={}
    m=read(F/'MANIFEST.json')
    def finalize(card,k,t,position,problem,scope,dependency,prior,why,conditional):
        a,b=pair[t];p=targets[t]
        cluster=bool(a[k][0] and b[k][0] and any(a[k][0]==a[q][0] and b[k][0]==b[q][0] for q in a if q!=k))
        historical=a[k][1] and b[k][1]
        if k in hist:
            vote=hist[k][0]
            historical=vote in ('A','B') and (a if vote=='A' else b)[k][1]
        assert not historical or cluster
        flag=dict(scope=scope,role='holder' if position else 'other',history=historical,
            prior=prior,dependencies=dependency,local=position,choice=problem,coherent=problem)
        row=dict(key=k,person=p,family=card['family_id'],anchor=card['focal_problem_id'],
            component='common_sacred_responsibility' if k in ('N31','P2') else card['family_id'],
            local=position,problem=problem,cluster=cluster,historical=historical,
            scope=scope,dependency_block=dependency,exposure_block=prior,usable=clear(flag),
            possibility=bool((problem or conditional) and not prior and scope and k!='N18'),
            reason=why,identity_adjudicated=k in hist)
        card.update(identity_evidence=dict(A=a[k],B=b[k],adjudication=hist.get(k)),
                    permitted_use='source_validation_only',human_validated=False,production_admitted=False,
                    dependency_status=dependency,summary=row)
        allrows.append(row);private[k]=card
    for card in cases():
        j=card['index'];x=m['personal'][j];assert len(x['targets'])==1
        t=targets.index(x['targets'][0]);k=f'N{j}'
        r=card['review_provenance']
        if j in choice:
            def ix(reader):
                pos=[a for a in r[reader]['positions'] if a[0] in surface[t] and a[1]=='holder' and a[3] is not None]
                assert len(pos)==1,(j,reader)
                return pos[0][3]
            assert align[j][ix('A')]==ix('B')
            selected=r[expected.get(j,'A')]
            f=dict(question=selected['neutral_question'],conditions=selected['material_conditions'],alternatives=selected['competing_propositions'])
            formulation(f,h(json.dumps(f,sort_keys=True)))
            card.update(neutral_view=f,alignment=align[j],formulation_sha=h(json.dumps(f,sort_keys=True)))
        card['scope_qualification']=notes[j]
        card['original_source_versions']={i:v['source_sha'] for i,v in x['access'].items()}
        card['role_and_chain_schema']=['holder_or_speaker','role','reporter_to_holder','local_index','line','anchor','proposition']
        card['local_adjudication']=adj.get(str(j))
        card['paired_disposition']=notes[j]
        # Adjudicator-required references are additive.
        if str(j) in adj:
            for n in adj[str(j)][2]:
                i=card['line_to_segment'][n]
                card['historical_exposure'][i]=x['access'][i]
        prior=any(set(v['prior'])-{'incident'} or v['oversized'] or v['unknown_root'] for v in card['historical_exposure'].values())
        # Linked N19 is one continuation; N18 a different prayer. N31/P2 are not two independent choices.
        debt=card['missing_neighbor'] or j in {1,4,13,18,28,29,31}
        finalize(card,k,t,j in local,j in choice,j not in {23,24,25,26,30},debt,prior,notes[j],j in pending)
    for x in ledger[:12]:
        if x['person'] not in targets:continue
        j=x['case'];k=f'P{j}'; t=targets.index(x['person'])
        card=dict(family_id=x['family'],focal_problem_id=x['problem'],prior=x,
            cached_receipt=ref['cases'][j],prior_files=ref['private_outputs'],
            original_menu=read(V/'formulations.json').get(str(j)),original_evidence=read(V/'sealed_choices.json').get(str(j)),
            packet_sha=old['packets'][j]['sha'],reader_files=ref['native_sha256'])
        req=set().union(*(set(read(V/r/'review.json')[j]['necessary_refs']) for r in 'AB'))
        cached_context=read(V/'context.json')[j]['context']
        cached_lines=read(V/f'case{j}.json')['context']
        card['required_context']=[row for line,row in zip(cached_lines,cached_context,strict=True) if line[0] in req]
        assert len(card['required_context'])==len(req)
        prior=any(set(x[2])-{'incident'} for x in card['required_context'])
        card['private_path']=f'w60private/case{j}.json'
        card['source_digest']=card['packet_sha']
        card['reference_only_access']='cached PR61'
        finalize(card,k,t,j in {0,2,4,5},j in {0,2,4,5},j!=7,j in {0,2},prior,x['reason'],False)
    unique(allrows)
    assert len(private)==40 and len(notes)==34
    return allrows,private,locks

def counts(rows):
    def n(test):return len({x['component'] for x in rows if test(x)})
    return dict(inspected=len(rows),independent_components=n(lambda x:True),
        local=n(lambda x:x['local']),problems=n(lambda x:x['problem']),
        textual_decisions=n(lambda x:x['problem'] and x['cluster']),
        historical_decisions=n(lambda x:x['problem'] and x['historical']),
        usable=n(lambda x:x['usable']),conditional_ceiling=n(lambda x:x['possibility']),
        textual_links_all=n(lambda x:x['cluster']),historical_links_all=n(lambda x:x['historical']))
def summarize(rows):
    return {p:{scope:counts([x for x in rows if x['person']==p and x['key'].startswith(prefix)])
        for scope,prefix in [('new','N'),('cached','P'),('combined','')]} for p in targets}
if __name__=='__main__':
    rows,cards,locks=build()
    print(json.dumps(summarize(rows),indent=1))
