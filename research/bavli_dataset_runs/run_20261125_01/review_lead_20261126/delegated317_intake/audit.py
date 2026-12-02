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
job=load('jobs/bavli_arakhin_next311.json','11d078231ec14c5c16a5e7332b1558a34ace3e9845d8ee4e15707a038ce6f695')
manifest('delegated311_source/immutable_manifest.json','979c6ae233453330438330e89283c08ae1aa21a25bdb1838c878fc40ddf4378e')
reading=load('delegated311_source/initial_reading.json','a1904997687bfebe19ea6d9e66ae6f9e0d113f441999ef1f0c66a284343517b4')
ex=load('delegated311_source/exposure_declaration.json')
reported=load('delegated311_source/validation.json')
schema=None
for doc in job['common_documents']:
    p=Path(doc['path']);b=p.read_bytes();inputs[str(p)]={'sha256':h(b),'bytes':len(b)};check('common pin '+p.name,h(b)==doc['sha256'])
    if p.name=='schema.json':schema=json.loads(b)
    elif p.suffix=='.json':json.loads(b)
    else:b.decode('utf-8-sig')
errs=[{'path':list(e.absolute_path),'message':e.message} for e in Draft202012Validator(schema).iter_errors(reading)]
check('JSON schema',not errs,errs)
raw=load(job['source']['path'],job['source']['sha256'])
check('reading source pin',reading['source_sha256']==job['source']['sha256'])
for key,name in [('schema_sha256','schema.json'),('protocol_sha256','PROTOCOL.md')]:check('reading '+key,reading[key]==next(x['sha256'] for x in job['common_documents'] if Path(x['path']).name==name))
core=set(job['core_refs']);minimum=set(job['minimum_context_refs']);declared=set(ex['source_content_read_refs'])
check('20 distinct exact cores',len(core)==20==job['core_count'])
check('exposure cores',set(ex['core_refs'])==core)
check('44 declared refs including minimum',len(declared)==44 and minimum<=declared)
check('24 exact context refs',declared-core==set(ex['context_only_refs']) and len(declared-core)==24)
for item in ex['inputs_accessed']:
    p=Path(item['path']);check('declared pinned input '+p.name,str(p) in inputs and inputs[str(p)]['sha256']==item['sha256'])
segments={}; byref={}
for ref in declared:
    m=re.fullmatch(r'Arakhin (\d+)([ab]):(\d+)',ref);assert m
    i=2*(int(m[1])-1)+(m[2]=='b');j=int(m[3])-1
    sid='seg_'+h('|'.join(['Arakhin',raw['versionTitle'],str(i),str(j)]).encode())[:20]
    text=raw['text'][i][j];segments[sid]={'ref':ref,'text':text,'source_index':[i,j]};byref[ref]=sid
for co in job['source_coordinates']:
    s=segments[byref[co['ref']]];check('neutral coordinate '+co['ref'],co['source_index']==s['source_index'] and co['text_sha256']==h(s['text'].encode()))
records=reading['records']; ids=[r['id'] for r in records]; idx={r['id']:r for r in records}
check('369 unique records',len(ids)==len(set(ids))==369)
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
    check('coverage result matches records '+ref+' '+layer,(bool(rl) and cell['extraction_result']=='records_found') or (not rl and cell['extraction_result']=='none_found_after_pass') or (sid not in coreids and cell['extraction_state']=='in_progress' and cell['extraction_result'] is None))
    check('coverage rationale '+ref+' '+layer,bool(cell.get('rationale','').strip()))
    if sid in coreids:
        check('core completed '+ref+' '+layer,cell['extraction_state']=='completed')
        expected_records={k for k,v in active.items() if v['layer']==layer and any(e['segment_id']==sid for e in v['evidence'])}
        if layer!='reconciliation':check('core coverage full active inventory '+ref+' '+layer,set(rl)==expected_records)
        if not rl:zeroes.append({'ref':ref,'layer':layer,'rationale':cell['rationale']})
    else:check('context semantic layers incomplete '+ref+' '+layer,layer=='structure' or cell['extraction_state']!='completed')
partitions={}
for ref in core:
    sid=byref[ref]; intervals=sorted((e['start_char'],e['end_char'],k) for k,v in active.items() if v['layer']=='structure' and v['content'].get('primary') for e in v['evidence'] if e['segment_id']==sid)
    cursor=0;valid=True
    for a,b,_ in intervals:
        if a!=cursor:valid=False
        cursor=b
    check('primary exact partition '+ref,valid and cursor==len(segments[sid]['text']))
    partitions[ref]=intervals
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
check('baseline2675',len(prior)==root298['source_union']==2675)
manifest('delegated304_intake/immutable_manifest.json','21cdf08dc1773660085da1164a36016c84486e74f9bfec23f7c8ccd38d0238cc')
a304=load('delegated304_intake/audit.json');root309=load('SOURCE_CREDIT_AND_Q1_ERRATUM_309.json')
check('accepted300 net20',len(set(a304['new_source_refs'])-prior)==20);prior.update(a304['new_source_refs'])
check('baseline2695',len(prior)==root309['source_union']==2695)
for p,v in inputs.items():check('input unchanged '+p,h(Path(p).read_bytes())==v['sha256'])
sotah=next(x for x in base['tractates'] if x['tractate']=='Arakhin')
check('prior same source version',sotah['source_pin']['sha256']==job['source']['sha256'])
prob=set(sotah['probability_refs']);end=set(sotah['endpoint_refs']);overlap=core&prior;new=core-prior
result={'kind':'delegated317_independent_source_only_technical_intake','status':'PASS_MECHANICAL_SOURCE_ONLY' if not failures else 'FAIL_MECHANICAL_NO_CREDIT_RECOMMENDATION','reading_sha256':inputs[str(R/'delegated311_source/initial_reading.json')]['sha256'],'checks_count':len(checks),'failures':failures,'record_count':len(records),'active_record_count':len(active),'source_quote_offsets_checked':quotes,'core_refs':sorted(core),'core_coverage_cells':sum(x['segment_id'] in coreids for x in coverage),'context_coverage_cells':sum(x['segment_id'] not in coreids for x in coverage),'context_state_counts':dict(collections.Counter(x['extraction_state'] for x in coverage if x['segment_id'] not in coreids)),'context_only_refs':sorted(declared-core),'declared_minimum_union_refs':sorted(minimum),'declared_additional_refs':sorted(declared-minimum),'core_primary_partitions':partitions,'zero_core_dispositions':zeroes,'open_tails':tails,'baseline_source_union_verified':len(prior),'prior_source_overlap_refs':sorted(overlap),'new_source_refs':sorted(new),'recommended_unique_source_increment':len(new) if not failures else 0,'recommended_source_union':len(prior|core) if not failures else len(prior),'probability_membership_refs':sorted(core&prob),'endpoint_membership_refs':sorted(core&end),'probability_endpoint_overlap_refs':sorted(core&prob&end),'outside_original_plan_refs':sorted(core-(prob|end)),'new_probability_membership_refs':sorted(new&prob),'new_endpoint_membership_refs':sorted(new&end),'new_original_plan_refs':sorted(new&(prob|end)),'new_outside_original_plan_refs':sorted(new-(prob|end)),'selection_cohort':job['cohort'],'source_credit_awarded_here':0,'comparison_credit':0,'context_credit':0,'full_admission':False,'eligibility_change':False,'human_certification':False,'limitations':['Own independent mechanical checks only; no semantic omission/correctness certification or producer comparison.','Original source was accessed for exact coordinates/quotes only, not a new source reading.','Exposure and44ref reading assertions remain reader declarations, not platform telemetry.','Coordinated vow/assessment/consecration capacities retained as coordinated claims; no claim of semantic atomic gold.','Declared uncertainties: version-dependent lamp actor identities; Rava6b17 and Rabbah7a3 not harmonized.','Historical source union is root-accepted coordinate accounting, not independent certification of earlier readings.','Context structure cells completed; all168 other context cells in_progress, selective annotations only; zero context credit.','Owner/epoch are source-only schema placeholders, not production authority.','Original reading, validation and uncertainty notes preserved unchanged.']}
def save(n,x):(D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('audit.json',result);save('CHECKS.json',checks);save('INPUT_HASHES.json',inputs)
print(json.dumps({k:v for k,v in result.items() if k in ['status','checks_count','record_count','source_quote_offsets_checked','core_coverage_cells','context_coverage_cells','prior_source_overlap_refs','recommended_unique_source_increment','new_original_plan_refs','new_outside_original_plan_refs','failures']}))
