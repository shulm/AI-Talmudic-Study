from inputs import *
assert read(F/'ACCESS.json')['context']==old['context_sha']
e,d=load(); graph=d['graph']; segments=e['segments']; aliases=d['aliases']
src={i:(t,n,r,sha) for i,t,n,r,sha in sql('select segment_id,tractate,ordinal,ref,text_sha256 from source_segments')}
at={(t,n):i for i,(t,n,r,sha) in src.items()}
ctx=read(V/'context.json')[:8]
contact={k for x in ctx for k,g,z in x['context']}
prior={g for x in ctx for k,g,z in x['context']}
for x in ctx:prior.update(g for g,n,z in x['dependencies'].values() if n)
opened={x['family'] for x in old['packets'][:8]}
grouped=defaultdict(set);members=defaultdict(set)
for i,g in sql("""select segment_id,group_id from occurrence_spans join group_memberships using(occurrence_id)
 where span_role='core' and group_type='leakage'"""):
    grouped[i].add(g);members[g].add(i)
root={i:v[0] for i,v in segments.items()}
for i,g in list(root.items()):
    for b in grouped[i]:root[b]=g
for x in graph.values():
    for b in x['groups']:root[b]=x['f']
for x in ctx:
    for i,g,z in x['context']:root[i]=g
for i in src:
    if i not in root:root[i]=min([root.get(g,g) for g in grouped[i]] or [i])
units=defaultdict(set)
for i in src:units[root[i]].add(i)
too_big={g for g,n in sql("select group_id,size from groups where group_type='leakage'") if n>=500}
def permitted(i):return src[i][0] in T and not grouped[i]&too_big
def envelope(i):
    x=graph[i];t,n=src[i][:2]
    core=units[x['f']]|set().union(*(members[g] for g in x['groups']))
    main=core|{at[t,j] for j in range(n-8,n+9) if (t,j) in at}
    def sort(ids):return sorted(ids,key=lambda k:src[k][:2])
    links={g:sort(units[g]) if units[g] and all(map(permitted,units[g])) else [] for g in x['weak']}
    size=len(main)+sum(map(len,links.values()))
    status='ok' if size<=96 else 'UNRESOLVED_CONTEXT_LIMIT'
    if not all(map(permitted,core)) or any(src[k][0] not in T for k in main):status='OUTSIDE_SCOPE_CONTEXT'
    return dict(core=sort(core),focus=sort(main),links=links,entries=size,status=status)
def history(i):
    return dict(oversized=bool(grouped[i]&too_big),root=root[i],source_sha=src[i][3],prior=e['exposure'].get(root[i],[]),
        reference61=root[i] in prior or i in contact,unknown_root=not (i in segments or i in contact or grouped[i]))
oldpersonal={x['family'] for x in plan if x['block']!='background'}
people={p for b,i,p,j in witness if b}
blocked=people|{q for p in people for q in aliases[p]}
assert len(people)==15
original={(p,i) for b,i,p,j in witness if b}
lead={p:[] for p in targets}
raw_alias=defaultdict(set)
for p,s in sql("select person_id,surface from person_aliases where person_id is not null"):
    if p in targets and s and any(n in s for n in ['רבה','הונא','רבי','שמעון','רבינו הקדוש']):raw_alias[s].add(p)
amb={}
for aid,can,s in sql("select attribution_id,identity_candidates,surface from attributions where identity_state!='exact_name'"):
    amb[aid]=[p for p in targets if p in str(can) or p in raw_alias[s]]
for j,(i,p,role,v,flags,prov,report) in enumerate(e['events']):
    options=prov[2] if v=='C' else amb.get(prov[0],[])
    for target in targets:
        reason='direct' if target==p else 'alternative' if target in options else 'collision' if p in aliases[target] else 'reporter' if target in (report or []) else None
        if not reason:continue
        f=segments[i][0];loss=[]
        if reason!='direct':loss.append(reason+'_only')
        loss.extend(k for k in ['component_scope','hold','nonholder_role','unknown_identity','topic_pending','exposed'] if k in flags)
        if f in opened:loss.append('cached')
        if i not in graph or graph[i]['people'].get(target,[None])[0]!=j:loss.append('not_primary_event')
        lead[target].append(dict(f=f,i=i,event=j,reason=reason,loss=loss,original=(target,i) in original))
packets={};ranked={}
for p in targets:
    chosen={}
    for x in sorted(lead[p],key=lambda x:(not x['original'],x['f'],x['i'],x['event'])):
        if x['loss']:continue
        f=x['f']
        if f in chosen:x['loss'].append('duplicate_family')
        elif len(chosen)>=12:x['loss'].append('cap')
        else:
            chosen[f]=x['i']
            packets.setdefault(f,[]).append((not x['original'],x['i'],p))
    ranked[p]=chosen
def packet(f,i,ps):
    q=envelope(i)
    ids=set(q['focus']).union(*map(set,q['links'].values()))
    return dict(family=f,anchor=i,targets=ps,context=q,access={k:history(k) for k in sorted(ids)},
        old_blocks=[x['block'] for x in plan if x['family']==f],
        original_people=[a['person'] for x in plan if x['family']==f for a in x['observations']])
personal=[packet(f,min(opts)[1],[p for _,i,p in opts]) for f,opts in packets.items()]
exclude=oldpersonal|set(packets)|opened
for x in personal:exclude.update(x['context']['links'])
personal_context=set().union(*(set(x['access']) for x in personal))
bg=[];bgloss=Counter();picked=set()
for i,x in sorted(graph.items(),key=lambda k:(k[1]['f'],k[0])):
    f=x['f']
    if f in exclude or set(x['weak'])&set(packets):why='family_or_dependency'
    elif set(x['people'])&blocked:why='identity'
    elif f in picked:why='same_family'
    elif set(envelope(i)['focus'])&personal_context:why='context_contact'
    elif len(bg)==12:why='cap'
    else:
        bg.append(packet(f,i,sorted(x['people'])));picked.add(f);continue
    bgloss[why]+=1
for batch in (personal,bg):
    for n,x in enumerate(batch):
        x['id']=n;x['metadata_sha']=h(json.dumps(x,sort_keys=True))
with (F/'LEADS.json.gz').open('wb') as fp,gzip.GzipFile(fileobj=fp,mode='wb',mtime=0) as out:out.write(json.dumps(lead,sort_keys=True).encode())
m=dict(base='fd7dabb3c108a557e6259724e4fedc37a7acdb40',graph=old['native']['private'],
    selected=ranked,personal=personal,background=bg,background_losses=bgloss,
    prior61=sorted(prior),cached=sorted(opened),access_policy='RULES.md',lead_sha=digest(F/'LEADS.json.gz'),
    counts={p:dict(events=len(r),first_loss=Counter(x['loss'][0] if x['loss'] else 'selected' for x in r),
    direct=len({x['f'] for x in r if x['reason']=='direct'}),selected=len(ranked[p])) for p,r in lead.items()})
save(F/'MANIFEST.json',m)
print(len(personal),len(bg),Counter(x['context']['status'] for x in personal),[x['context']['entries'] for x in personal])
