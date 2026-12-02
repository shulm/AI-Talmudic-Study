"""Independent SOURCE-ONLY mechanical intake. No producer files or executors."""
from pathlib import Path
import json,hashlib,re,collections
from jsonschema import Draft202012Validator
R=Path(__file__).resolve().parent.parent; D=Path(__file__).resolve().parent
inputs={}; checks=[]; failures=[]
def h(b):return hashlib.sha256(b).hexdigest()
def check(name,ok,detail=None):
    checks.append({'check':name,'pass':bool(ok),'detail':detail})
    if not ok:failures.append(checks[-1])
def load(p,pin=None):
    p=Path(p);p=p if p.is_absolute() else R/p
    b=p.read_bytes(); hh=h(b)
    inputs[str(p)]={'sha256':hh,'bytes':len(b)}
    if pin:check('SHA256 '+str(p),hh==pin)
    return json.loads(b.decode('utf-8-sig'))
def manifest(p,pin):
    d=load(p,pin); entries=d['files']
    if isinstance(entries,dict): entries=[{'path':k,**(v if isinstance(v,dict) else {'sha256':v})} for k,v in entries.items()]
    for e in entries:
        q=Path(e['path'])
        if not q.is_absolute():q=R/Path(p).parent/q
        b=q.read_bytes();inputs[str(q)]={'sha256':h(b),'bytes':len(b)}
        check('manifest binding '+str(q),h(b)==e['sha256'])
    return d
job=load('jobs/bavli_horayot_next300.json','bd3e9a6aade9c683dae64d337a393833d2dbec37860db1965826e351da1074ac')
manifest('delegated300_source/horayot300_initial_manifest.json','c8b3fdc5f09c1fbb0160b8eb5e56faab1ec8e7a9def0a15832e911e0c3d9cea0')
manifest('delegated300_source/horayot300_q1_manifest.json','b516edaa0a4d00053ce6108d19ff5bc40f6a927b2af1dacd6a589d50b17dfd7d')
initial=load('delegated300_source/horayot300_initial_reading.json','84fc710ce7884f1d0f96faa79c6377eb081402f81479ed7b7421a3ceaa185a6c')
q1=load('delegated300_source/horayot300_reading_q1.json')
ex=load('delegated300_source/horayot300_exposure.json')
add=load('delegated300_source/horayot300_additive_q1.json')
reading=initial
schema=None
for doc in job['common_documents']:
    p=Path(doc['path']);b=p.read_bytes();inputs[str(p)]={'sha256':h(b),'bytes':len(b)};check('common pin '+p.name,h(b)==doc['sha256'])
    if p.name=='schema.json':schema=json.loads(b)
    elif p.suffix=='.json':json.loads(b)
    else:b.decode('utf-8-sig')
core=set(job['core_refs']);minimum=set(job['minimum_context_refs']);declared=set(ex['source_refs_read'])
raw=load(job['source']['path'],job['source']['sha256'])
check('20 exact core refs',len(core)==20 and core==set(ex['core_refs']))
check('43 minimum plus18 additional61 declared',len(minimum)==43 and minimum<=declared and len(declared)==61 and declared-minimum==set(ex['additional_context_refs']))
segments={}; byref={}
for ref in declared:
    m=re.fullmatch(r'Horayot (\d+)([ab]):(\d+)',ref);assert m
    i=2*(int(m[1])-1)+(m[2]=='b');j=int(m[3])-1
    sid='seg_'+h('|'.join(['Horayot',raw['versionTitle'],str(i),str(j)]).encode())[:20]
    text=raw['text'][i][j];segments[sid]={'ref':ref,'text':text,'source_index':[i,j]};byref[ref]=sid
for co in job['source_coordinates']:
    s=segments[byref[co['ref']]];check('neutral coordinate '+co['ref'],co['source_index']==s['source_index'] and co['text_sha256']==h(s['text'].encode()))
import copy
mapping={x['old_id']:x['new_id'] for x in add['changes']}
check('17 unique declared replacements',len(mapping)==17==len(set(mapping.values())))
expected=copy.deepcopy(initial)
qidx={x['id']:x for x in q1['records']}
for rec in expected['records']:
    old=rec['id']
    if old in mapping:
        new=qidx[mapping[old]];q=new['content']['question_id']
        check('Q1 replaces position and adds previously null question '+old,rec['layer']=='positions' and rec['content']['question_id'] is None and q is not None)
        rec['id']=mapping[old];rec['supersedes']=old;rec['content']['question_id']=q;rec['links'].append(q)
    rec['links']=[mapping.get(x,x) for x in rec['links']]
    for k,v in rec['content'].items():
        if k.endswith('_id') and isinstance(v,str):rec['content'][k]=mapping.get(v,v)
for c in expected['coverage']:c['record_ids']=[mapping.get(x,x) for x in c['record_ids']]
delta_exact=expected==q1
check('exact Q1 delta only17 question links plus necessary id redirections',delta_exact)
versions={}
for version,original in [('initial',initial),('q1',q1)]:
    reading=copy.deepcopy(original)
    if version=='q1':reading['records'] += [x for x in initial['records'] if x['id'] in mapping]
    errs=[e.message for e in Draft202012Validator(schema).iter_errors(reading)];check('schema '+version,not errs,errs)
    check('source pin '+version,reading['source_sha256']==job['source']['sha256'])
    for key,name in [('schema_sha256','schema.json'),('protocol_sha256','PROTOCOL.md')]:check(version+' '+key,reading[key]==next(x['sha256'] for x in job['common_documents'] if Path(x['path']).name==name))
    records=reading['records']; ids=[r['id'] for r in records]; idx={r['id']:r for r in records}
    check('unique records',len(ids)==len(set(ids)))
    superseded={r['supersedes'] for r in records if r.get('supersedes')}
    check('supersession targets exist',superseded<=set(ids))
    active={k:v for k,v in idx.items() if k not in superseded}
    for rec in records:
        chain=set();cur=rec['id']
        while cur in idx:
            if cur in chain:check('supersession cycle '+rec['id'],False);break
            chain.add(cur);cur=idx[cur].get('supersedes')
    quotes=0
    for rec in records:
        for ev in rec['evidence']:
            sid=ev['segment_id'];check('evidence permitted original ref '+rec['id'],sid in segments)
            if sid not in segments:continue
            s=segments[sid]['text'];a=ev['start_char'];b=ev['end_char'];quotes+=1
            check('exact Unicode quote '+rec['id'],0<=a<b<=len(s) and s[a:b]==ev['quote'])
    for rid,rec in active.items():
        check('active links '+rid,all(x in active for x in rec.get('links',[])))
        c=rec['content'];layer=rec['layer']
        if layer=='positions':
            check('position claim FK '+rid,c['claim_id'] in active and active[c['claim_id']]['layer']=='claims')
            q=c.get('question_id');check('position question FK '+rid,q is None or q in active and active[q]['layer']=='questions')
        if layer=='edges':
            targets=[c['source_id'],c['target_id']];allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
            check('edge active typed endpoints '+rid,all(t in active and active[t]['layer'] in allowed for t in targets))
        for key,value in c.items():
            if key.endswith('_id') and value is not None:check('active content FK '+rid+' '+key,value in active)
    tails=reading['open_tails'];expected={k for k,v in active.items() if v['layer']=='structure' and v['content']['boundary']!='closed'}
    check('exact unique active open tails',len(tails)==len(set(tails)) and set(tails)==expected)
    layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'}
    coverage=reading['coverage']; cells=[(c['segment_id'],c['layer']) for c in coverage]
    check('coverage unique declared scope',len(cells)==len(set(cells)) and set(cells)=={(s,l) for s in segments for l in layers})
    coreids={byref[x] for x in core};zeroes=[]
    for cell in coverage:
        sid=cell['segment_id'];rl=cell['record_ids'];layer=cell['layer'];ref=segments[sid]['ref']
        check('coverage active same-layer source bindings '+ref+' '+layer,len(rl)==len(set(rl)) and all(k in active and (layer=='reconciliation' or active[k]['layer']==layer) and any(e['segment_id']==sid for e in active[k]['evidence']) for k in rl))
        check('coverage result matches records '+ref+' '+layer,(bool(rl) and cell['extraction_result']=='records_found') or (not rl and cell['extraction_result']=='none_found_after_pass') or (sid not in coreids and (not rl or layer=='reconciliation') and cell['extraction_state']=='in_progress' and cell['extraction_result'] is None))
        check('coverage rationale '+ref+' '+layer,bool(cell.get('rationale','').strip()))
        if sid in coreids:
            check('core completed '+ref+' '+layer,cell['extraction_state']=='completed')
            expected_records={k for k,v in active.items() if v['layer']==layer and any(e['segment_id']==sid for e in v['evidence'])}
            if layer!='reconciliation':check('core coverage full active inventory '+ref+' '+layer,set(rl)==expected_records)
            if not rl:zeroes.append({'ref':ref,'layer':layer,'rationale':cell['rationale']})
        else:pass # Context state inventoried below; no context credit.
    partitions={}
    for ref in core:
        sid=byref[ref]; intervals=sorted((e['start_char'],e['end_char'],k) for k,v in active.items() if v['layer']=='structure' and v['content'].get('primary') for e in v['evidence'] if e['segment_id']==sid)
        cursor=0;valid=True
        for a,b,_ in intervals:
            if a!=cursor:valid=False
            cursor=b
        check('primary exact partition '+ref,valid and cursor==len(segments[sid]['text']))
        partitions[ref]=intervals
    versions[version]={'records_in_freeze':len(original['records']),'ledger_records':len(records),'active_records':len(active),'quotes_checked':quotes,'core_cells':sum(x['segment_id'] in coreids for x in coverage),'zero_core_dispositions':zeroes,'partitions':partitions,'context_states':{ref:dict(collections.Counter(c['extraction_state'] for c in coverage if c['segment_id']==byref[ref])) for ref in sorted(declared-core)}}
# Historical source-coordinate metadata only; never producer annotations.
base=load('delegated267_progress/progress.json','aaed725707f26269abab241e65fb159f26d9389292ab1b19a1f26c1ec586b857')
prior={ref for t in base['tractates'] for ref in t['source_refs']};check('baseline2616',len(prior)==2616)
root280=load('SOURCE_CREDIT_AND_RECHECK_INTAKE_280.json')
manifest('delegated278_intake/MANIFEST.json','71158811c24cd99738b72ed7567a6802d1b8c9b9809cd501dd8fc3e7b00abfa4')
for row in load('delegated278_intake/audit.json')['readings']:
    rr=set(row['core_refs']);check('accepted273 net20',len(rr-prior)==20);prior|=rr
root286=load('SOURCE_CREDIT_INTAKE_286.json')
manifest('delegated284_intake/ADDENDUM_MANIFEST.json','b2298c0f2762f2b96e69e4609d18d64dfee667c0f5d4b3d23e0be8ec6202186b')
md=load('delegated284_intake/MANIFEST.json')
for e in md['files']:
    if Path(e['path']).name=='audit.json':d284=load('delegated284_intake/audit.json',e['sha256'])
for row in d284['readings']:
    rr=set(row['core_refs']);check('accepted279 net20',len(rr-prior)==20);prior|=rr
check('accepted prior2656 source union',len(prior)==root286['source_union']==2656)
manifest('delegated291_intake/immutable_manifest.json','b97943459d1678ea1e046eb9c651924904804e689ae8b6ee7e050784493247f7')
a291=load('delegated291_intake/audit.json');root298=load('SOURCE_CREDIT_INTAKE_298.json')
check('accepted285 net19',len(set(a291['new_source_refs'])-prior)==19);prior.update(a291['new_source_refs'])
check('accepted baseline2675',len(prior)==root298['source_union']==2675)
t=next(x for x in base['tractates'] if x['tractate']=='Horayot')
check('historical same source pin',t['source_pin']['sha256']==job['source']['sha256'])
prob=set(t['probability_refs']);end=set(t['endpoint_refs']);new=core-prior
for version,v in versions.items():
    check('exact fully completed context '+version,{ref for ref,states in v['context_states'].items() if states.get('completed')==8}=={'Horayot 9a:6','Horayot 9a:7','Horayot 9a:8'})
for p,v in inputs.items():check('input unchanged '+p,h(Path(p).read_bytes())==v['sha256'])
result={'kind':'delegated304_source_only_technical_intake','status':'PASS_MECHANICAL_SOURCE_ONLY' if not failures else 'FAIL','checks_count':len(checks),'failures':failures,'versions':versions,'q1_actual_replacement_count':17,'q1_dispatch_claim_count':18,'q1_delta_exact':delta_exact,'q1_dependency':'Superseded original records reside in initial freeze; Q1 validated as two-freeze ledger.','core_refs':sorted(core),'declared_read_refs':sorted(declared),'baseline_source_union_verified':len(prior),'prior_source_overlap_refs':sorted(core&prior),'new_source_refs':sorted(new),'recommended_unique_source_increment':len(new) if not failures else 0,'recommended_source_union':len(prior|core) if not failures else len(prior),'probability_membership_refs':sorted(core&prob),'endpoint_membership_refs':sorted(core&end),'new_original_plan_refs':sorted(new&(prob|end)),'new_outside_original_plan_refs':sorted(new-(prob|end)),'selection_cohort':job['cohort'],'context_credit':0,'source_credit_awarded_here':0,'comparison_credit':0,'semantic_certification':False,'eligibility_change':False,'limitations':['Mechanical source-only checks, no semantic certification or producer comparison.','Declared61 source refs are exposure assertions, not telemetry; only9a6–8 context fully annotated across layers.','Initial and Q1 frozen files remain unchanged. Q1 has17 replacements, not dispatch18.','Technical recommendation only; root acceptance required.']}
def save(n,x):(D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('audit.json',result);save('CHECKS.json',checks);save('INPUT_HASHES.json',inputs)
print(json.dumps({k:v for k,v in result.items() if k not in ['versions','declared_read_refs']}))
