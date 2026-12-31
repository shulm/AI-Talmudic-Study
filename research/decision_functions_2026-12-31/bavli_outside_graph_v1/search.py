"""Discovery only. Run with Python -B -X utf8 from repository root."""
import sys,gzip
from pathlib import Path
out=Path(__file__).parent
lib=Path('labs/bavli_source_incidence_feasibility_v1')
sys.path.insert(0,str(out.parent/'bavli_decision_supply_audit_v1/runs/s01'))
from inputs import *
dest=Path.home()/'outside60private'
dest.mkdir(exist_ok=True)
for n,v in old['native']['private'].items():assert digest(W/n)==v
assert digest(V/'context.json')==old['context_sha']
assert digest(R/'bavli_v1.sqlite')==old['native']['sqlite']
assert digest(R/'jsonl/source_segments.jsonl')==read(P/'integrity.json')['tables']['source_segments']
e,d=load()
# Reconstruct PR60 component membership only, no search or census runners.
exec((lib/'replay.py').read_text(encoding='utf8').split('old=set()')[0])
edges=defaultdict(set)
for a,b in sql('select src_occurrence_id,tgt_occurrence_id from parallel_edges'):
    edges[G[a]].add(G[b])
exec('parent={}'+(lib/'census.py').read_text(encoding='utf8').split('parent={}',1)[1].split('ex=defaultdict')[0])
assert all(root(i)==v[0] for i,v in e['segments'].items())
graph={x['f'] for x in d['graph'].values()}
assert len(graph)==1194 and all(set(x['weak'])==weak[x['f']] for x in d['graph'].values())
m=read(F/'MANIFEST.json')
history={g for g,v in e['exposure'].items() if set(v)-{'incident'}}
history.update(root(i) for x in read(V/'context.json')[:8] for i,g,z in x['context'])
history.update(m['prior61'])
history.update(root(i) for x in m['personal'] for i in x['access'])
reserved={root(i) for x in m['background'] for i in x['access']}
def allowed(g):
    return all(loc(i)[0] in T for i in units[g]) and all(groups[b]['size']<500 and set(groups[b]['tractates'])<=T for b in families[g])
assert not T.intersection(t for t, in sql('select distinct tractate from restrictions'))
scope={g for g in units if allowed(g)}
free=scope-graph-history-reserved
# Explicit name before speech or ruling. Canonical plus standard title spelling.
names={n for n in e['names'].values() if n and re.fullmatch('[א-ת ]+',n)}
names|={'רב','שמואל','רבה','רבא','רבי','אביי'}
formula=re.compile(r'(?<![א-ת])ו?('+'|'.join(map(re.escape,sorted(names,key=lambda x:(-len(x),x))))+r') (אומר|אמר|אוסר|מתיר|מחייב|פוטר|מכשיר|פוסל|מתירין|אוסרין)(?![א-ת])')
def plain(i):
    return ' '.join(re.sub(r"(?<![א-ת])([ו]?)ר[׳'] ",r"\1רבי ",S[i]['text_plain']).split())
def pattern(i):return [a.group(1) for a in formula.finditer(plain(i))]
# Alternatives must display legal polarity or an explicit answer contrast.
terms=re.compile('אסור|מותר|אוסר|מתיר|פטור|חייב|מחייב|פוטר|כשר|פסול|מכשיר|פוסל|אינו|אינה|אין |צריך|יוצא|משלם|קנה|יחזיר|טמא|טהור|מערב|מטלטל|מדליק|מברך|קורא|מתפלל|שוחט|אוכל|נותן|מניח|עושין|עד |לכתחילה')
danger=re.compile('חד אמר|איפוך|לא פליגי|הדר ביה|חזר בו|תסתיים|איכא דאמרי|תיובתא|אמר ליה|אמר להו|מאי טעמא|משמיה|משום ר')
leads=[]
for i in sorted(S,key=loc):
    g=root(i)
    if g not in free:continue
    a=pattern(i)
    if not a:continue
    j=idx.get((loc(i)[0],loc(i)[1]+1))
    ids=[i]
    if len(set(a))<2 and j and root(j)==g:
        ids.append(j);a+=pattern(j)
    if len(set(a))!=2:continue
    text=' '.join(map(plain,ids))
    if not terms.search(text) or danger.search(text):continue
    if any(re.search(re.escape(n)+' אמר (רב|רבי|שמואל|אביי)',text) for n in a):continue
    target=sorted(p for p in targets if e['names'][p] in a or (p==targets[2] and 'רבי' in a))
    local=sorted(set(k for z in ids for k in window(z,2)),key=loc)
    if any(root(k) not in scope-history-reserved for k in local):continue
    if len(units[g])>40:continue
    leads.append(dict(anchor=i,focus=ids,family=g,targets=target,weak=len(weak[g]),ref=S[i]['ref'],tractate=loc(i)[0],digest=h(text)))
unique={}
for x in sorted(leads,key=lambda x:(not x['targets'],loc(x['anchor']))):unique.setdefault(x['family'],x)
print('scope,free,leads,unique',len(scope),len(free),len(leads),len(unique))
print(Counter((x['tractate'],bool(x['weak'])) for x in unique.values()),Counter(p for x in unique.values() for p in x['targets']))
save(dest/'leads.json',list(unique.values()))
# Broader screen for Mishnah-style attribution, abbreviations and verb-first clauses.
name='(?:'+'|'.join(map(re.escape,sorted(names,key=lambda x:(-len(x),x))))+r'|ר["״][א-ת]{1,4})'
more=re.compile(r'(?<![א-ת])ו?(?:('+name+r') (?:אומר|אמר|סבר|אוסר|מתיר|פוטר|מחייב|מכשיר|פוסל|מצריך|אומרים|מתירין|אוסרין)|(?:אמר|דברי) ('+name+r'))(?![א-ת]| בר | בן )')
def named(i):return [(z[1] or z[2]) for z in more.finditer(plain(i))]
for i in sorted(S,key=loc):
    g=root(i)
    if g not in free:continue
    a=named(i)
    if not a:continue
    ids=[i]
    if len(set(a))==1:
        j=idx.get((loc(i)[0],loc(i)[1]+1))
        if not j or root(j) not in free:continue
        ids.append(j);a+=named(j)
    if len(set(a))<2:continue
    text=' '.join(map(plain,ids))
    if danger.search(text) or not (terms.search(text) or 'דברי' in text or text.count('אומר')>=2):continue
    if any(re.search(re.escape(n)+' אמר (רב|רבי|שמואל|אביי)',text) for n in a):continue
    target=sorted(p for p in targets if e['names'][p] in a or (p==targets[2] and 'רבי' in a) or (p==targets[3] and any(n in a for n in ['ר"ש','ר״ש'])))
    if g not in unique:unique[g]=dict(anchor=i,focus=ids,family=g,targets=target,weak=len(weak[g]),ref=S[i]['ref'],tractate=loc(i)[0],digest=h(text))
print('expanded',len(unique),Counter(x['tractate'] for x in unique.values()))
print('targets',Counter(p for x in unique.values() for p in x['targets']))
print('segments',sum(len(units[g]) for g in free))
save(dest/'expanded.json',list(unique.values()))
def state(g):
    return [k for k,b in [('old',g in history),('graph',g in graph),('reserved',g in reserved),('outside',g not in scope)] if b]
packet={}
for j,x in enumerate(unique.values()):
    g=x['family'];focus=x['focus']
    context=sorted({k for i in focus for k in window(i,8)},key=loc)
    x['context']=[(k,root(k),state(root(k))) for k in context]
    x['neighbors']={a:[state(a),len(units[a])] for a in sorted(weak[g])}
    x['core']=[(k,root(k)) for k in focus]
    for k in context:
        if not state(root(k)):packet[k]=[S[k]['ref'],S[k]['text_plain']]
    for a in weak[g]:
        if not state(a) and len(units[a])<=25:
            for k in units[a]:packet[k]=[S[k]['ref'],S[k]['text_plain']]
save(dest/'texts.json',packet)
save(out/'screen.json',list(unique.values()))
save(out/'counts.json',dict(allowed=len(scope),graph=len(scope&graph),historical_outside=len((scope-graph)&history),reserved_remaining=len((scope-graph-history)&reserved),free=len(free),segments=sum(len(units[g]) for g in free),narrow=len(leads),expanded=len(unique),prior_graph=read(O/'GRAPH.json')['hashes'],source=digest(R/'jsonl/source_segments.jsonl'),context=digest(V/'context.json'),manifest=h((F/'MANIFEST.json').read_text(encoding='utf8'))))
# Capture additional focal anchors obscured by one-per-family grouping.
extra=[]
for i in sorted(S,key=loc):
    if root(i) not in free or i in {x['anchor'] for x in unique.values()}:continue
    t=plain(i)
    if len(set(named(i)))>=2 and (terms.search(t) or 'דברי' in t or t.count('אומר')>=2) and not danger.search(t):
        extra.append(i)
save(dest/'other.json',extra)
print('other',len(extra))
