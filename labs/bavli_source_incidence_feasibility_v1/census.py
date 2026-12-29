from replay import *
import gzip
from contextlib import closing
sql=sqlite3.connect((R/'bavli_v1.sqlite').as_uri()+'?mode=ro',uri=True).execute
held={t for t, in sql('select distinct tractate from restrictions')}
assert not T&held
parent={}
def root(x):
    parent.setdefault(x,x)
    while parent[x]!=x:
        parent[x]=parent[parent[x]];x=parent[x]
    return x
def join(a,b):
    a,b=root(a),root(b)
    parent[max(a,b)]=min(a,b)
for occ,i in sql("select occurrence_id,segment_id from occurrence_spans where span_role='core'"):join(G[occ],i)
for a,b in sql("select src_occurrence_id,tgt_occurrence_id from occurrence_relations where type in ('continuation','continues_question','alternative_version')"):
    if a in G and b in G:join(G[a],G[b])
for a,b in sql("select src_occurrence_id,tgt_occurrence_id from parallel_edges where review_state='deterministic'"):join(G[a],G[b])
duplicates={}
for i,s in S.items():
    t=s['text_normalized']
    if len(t)>=40:join(i,duplicates.setdefault(t,i))
families=defaultdict(set)
for g in groups:families[root(g)].add(g)
units=defaultdict(set)
for i in S:units[root(i)].add(i)
weak=defaultdict(set)
def link(a,b):
    a,b=root(a),root(b)
    if a!=b:weak[a].add(b);weak[b].add(a)
for g,links in edges.items():
    for j in links:link(g,j)
for a,b in sql('select src_segment_id,tgt_segment_id from segment_parallel_edges'):link(a,b)
ex=defaultdict(set)
def mark(i,r):ex[root(i)].add(r)
for i in old:mark(i,'prior_context')
for g in prior|diag:mark(g,'prior' if g in prior else 'J1')
for g in diag:
    for i in sp[g]:mark(i,'J1_context')
for x in selected:
    for i in x['context']:mark(i,'packet')
u=read(P.parent/'identity01/exposure.json')
for g in u['extra']+u['selected']:mark(g,'public_or_selected')
for ref,gs in u['producer_review_pending'].items():
    mark(byref[ref],'producer')
    for g in gs:mark(g,'producer')
for f in sorted(Path('.').glob('*results/*.json')):
    if not (f.name.endswith('_index.json') or f.name in ('candidates.json','broad_candidates.json','classified_candidates.json')):continue
    v=read(f)
    for x in (v['entries'] if isinstance(v,dict) else v):
        for y in [x]+x.get('source_units',x.get('units',[])):
            if y.get('ref') in byref:mark(byref[y['ref']],f.parent.name)
del v
for g in list(groups):
    if sp[g].intersection(old|occupied|j1):mark(g,'context_contact')
for f in list(ex):
    for j in weak[f]:ex[j].add('incident')
# A topic marker is a lead only. Context is not evidence for a particular conclusion.
topics=['נזק|חייב|פטור|תשלו|שלם|שומר|ממון|שכר|קנ[יה]|מכר|לוה|אביד|גנב|גזל|בעלים|חצר|פרה|שור|פיקדון|פקדון',
 'תפל|תפיל|קריאת שמע|קורא את שמע|מתפלל|עמידה|ברכ',
 'שבת|טלטל|סוכ|לולב|ערב[הות]|אתרוג|פסח|חמץ|מצה|מצות|עירוב|מבוי|תחום|מועד|יום טוב|יו"ט|ביצה|מלאכ|הוצאה|רשות|מוקצה|נר|שופר|דופן|סכך']
def topic(i):
    t=loc(i)[0]
    n=0 if t.startswith('Bava') else 1 if t=='Berakhot' else 2
    return bool(re.search(topics[n],S[i]['text_plain']))
names={p:n for p,n in sql("select person_id,canonical_name from persons where category='individual'")}
aliases=defaultdict(set)
for p,n in names.items():aliases[n].add(p)
for p,n in sql('select person_id,surface from person_aliases where person_id is not null'):
    if p in names and n and len(n)>=3:aliases[n].add(p)
# Fixed single canonical registry hypothesis per attribution. Collision sets constrain panels.
collision=defaultdict(set)
for surface,a in aliases.items():
    if surface not in names.values():continue
    for p in a:collision[p].update(a-{p})
for a,b in [('רבא','רבה'),('רב יהודה','רבי יהודה'),('רב אסי','רבי אסי'),('רבי אלעזר','רבי אליעזר')]:
    for p in aliases[a]:
        for q in aliases[b]:collision[p].add(q);collision[q].add(p)
events=[];seen=set()
candidate={x['evaluator']['position_record_id'] for x in dec}
allowed={'holder','holder_or_speaker','speaker','answerer','holder_candidate','quoted_authority'}
def add(i,p,role,origin,provenance,reporter=None):
    f=root(i); gs=families[f]
    flags=[]
    if any(groups[g]['size']>=500 or not set(groups[g]['tractates'])<=T for g in gs) or any(loc(z)[0] not in T for z in units[f]):flags.append('component_scope')
    if any(set(groups[g]['tractates'])&held for g in gs):flags.append('hold')
    if not topic(i):flags.append('topic_pending')
    if role not in allowed:flags.append('nonholder_role')
    if p not in names:flags.append('unknown_identity')
    if set(ex.get(f,[]))-{'incident'}:flags.append('exposed')
    if 'incident' in ex.get(f,[]):flags.append('incident')
    if weak.get(f):flags.append('parallel')
    if len(gs)>1:flags.append('merged')
    if i in used:flags.append('old_focus')
    if i in occupied-used:flags.append('old_padding')
    if len(units[f])>20:flags.append('long')
    if i in occupied:flags.append('old_context')
    if role!='holder':flags.append('role_review')
    if p in names and collision[p]:flags.append('alias_collision')
    if not gs or not gs.intersection(menu):flags.append('missing_candidate_menu')
    if not gs.intersection(questions):flags.append('missing_question')
    if len(gs)>1 or len(units[f])>1:flags.append('continuation_review')
    if p in names and role in allowed:seen.add((i,p))
    events.append([i,p,role,origin,flags,provenance,reporter])
menu={d['leakage_group'] for d in dec if 2<=len(d['learner_input']['alternatives'])<=4}
questions={G[o] for o, in sql("select occurrence_id from records where version_status='effective' and occurrence_id is not null and kind='question'")}
evidence=defaultdict(list)
for r,i,a,b in sql('select revision_id,segment_id,start_char,end_char from record_evidence order by revision_id,ordinal'):
    if loc(i)[0] in T:evidence[r].append((i,a,b))
for aid,p,role,oid,r,rid,k,first,state in sql("""select attribution_id,person_id,role,r.occurrence_id,r.revision_id,r.record_id,kind,first_segment_id,identity_state
 from attributions a join records r using(revision_id) where r.version_status='effective' and a.version_status='effective' order by attribution_id"""):
    ev=evidence.get(r)
    if not ev:
        if first not in S or loc(first)[0] not in T:continue
        ev=[(first,None,None)]
    i=ev[0][0]
    original_role=role
    if oid not in G or root(i)!=root(G[oid]):role='context_only'
    add(i,p if state=='exact_name' else None,role,'B',[aid,G.get(oid),rid,k,rid in candidate,state,ev,original_role,p])
# Longest canonical surface in an explicit formula, with a separate reporter slot.
lex={n:sorted(a) for n,a in aliases.items() if len(n)>=3 and any(names[p]==n for p in a) and re.fullmatch('[א-ת ]+',n)}
name='(?:'+'|'.join(map(re.escape,sorted(lex,key=lambda x:(-len(x),x))))+')(?![א-ת]| בר | בן )'
pattern=re.compile(r'(?<![א-ת])(?:ו?אמר(?: ליה)? (?:(?P<report>'+name+r') אמר )?(?P<after>'+name+r')|ו?(?P<before>'+name+r') (?:אומר|אמר|סבר)(?![א-ת]))')
for i,s in sorted(S.items()):
    if loc(i)[0] not in T:continue
    for m in pattern.finditer(s['text_plain']):
        a=m['after'] or m['before']
        ids=lex[a]; p=ids[0] if len(ids)==1 else None
        if p and (i,p) in seen and not m['report']:continue
        add(i,p,'quoted_authority' if m['report'] else 'speaker','C',[m.start(),m.end(),ids],lex.get(m['report']))
loss={};graph={}
for view in 'BC':
    rows0=[e for e in events if e[3]<=view]
    ledger={};over=Counter(k for e in rows0 for k in e[4])
    for k in ['input','component_scope','hold','nonholder_role','unknown_identity','topic_pending','exposed']:
        rows0=[e for e in rows0 if k not in e[4]]
        ledger[k]=dict(events=len(rows0),segments=len({e[0] for e in rows0}),**stats((p,root(i)) for i,p,*_ in rows0 if p))
    loss[view]=dict(overlap=over,cumulative=ledger)
for j,(i,p,r,v,flags,prov,reporter) in enumerate(events):
    if set(flags)&{'component_scope','hold','topic_pending','nonholder_role','unknown_identity'}:continue
    f=root(i)
    x=graph.setdefault(i,dict(f=f,people={},exposed=bool(set(ex.get(f,[]))-{"incident"}),incident=bool(ex.get(f)),padding=window(i,2),
        weak=sorted(weak[f]),groups=sorted(families[f]),digest=h(S[i]['text_plain'])))
    x['people'].setdefault(p,[j,v,r])
for v in 'BC':
    loss[v]['incident_excluded']=stats((p,x['f']) for x in graph.values() if not x['incident'] for p,z in x['people'].items() if z[1]<=v)
    loss[v]['new_position_events']=sum(1 for e in events if e[3]=='B' and not e[5][4])
    loss[v]['fixed']={n:len({x['f'] for x in graph.values() if not x['exposed'] and any(names[p]==n and z[1]<=v for p,z in x['people'].items())}) for n in ['רב','שמואל']}
def archive(file,obj):
    with (W/file).open('wb') as fp,gzip.GzipFile(fileobj=fp,mode='wb',mtime=0) as out:
        out.write(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
archive('events.gz',dict(events=events,segments={i:[root(i),h(S[i]['text_plain']),window(i,2)] for i in set(e[0] for e in events)},exposure={k:sorted(v) for k,v in ex.items()},names=names))
archive('graph.gz',dict(graph=graph,aliases={k:sorted(v) for k,v in collision.items()},supported=read(P.parent/'identity01/gate.json')['observations']))
save(O/'FILTER.json',loss)
save(O/'GRAPH.json',dict(hashes={n:digest(W/n) for n in ['events.gz','graph.gz']},problems=len(graph),families=len(set(x['f'] for x in graph.values())),exposure=Counter(k for v in ex.values() for k in v),origins=Counter(e[3] for e in events)))
print(len(graph),[(v,loss[v]['cumulative']['exposed']['thresholds']) for v in 'BC'])
