import json,hashlib,datetime,copy
from pathlib import Path
import jsonschema
R=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
job=read(R.parent/'jobs/bavli_horayot_next349.json');source=read(Path(job['source']['path']))
initial=read(R/'INITIAL_READING.json');active=copy.deepcopy(initial); old={r['id']:r for r in initial['records']}; replacements={};new=[];changes=[]
def ev(ref,q):
    d,n=ref.split()[1].split(':');i=2*(int(d[:-1])-1)+(d[-1]=='b');j=int(n)-1;t=source['text'][i][j];a=t.index(q)
    return {'segment_id':'seg_'+sha('|'.join(['Horayot',source['versionTitle'],str(i),str(j)]).encode())[:20],'start_char':a,'end_char':a+len(q),'quote':q}
def replace(id):
    x=copy.deepcopy(old[id]);x['id']=id+'.v2';x['supersedes']=id;replacements[id]=x['id'];new.append(x);return x
e=replace('s349.e.king.service');e['content']['source_id']='s349.c.king.leprosy.verse';e['content']['target_id']='s349.c.king.servant';e['links']=[e['content']['source_id'],e['content']['target_id']]
changes.append({'category':'relation_direction','original_id':e['supersedes'],'replacement_id':e['id'],'reason':'The cited verse supports the inference of prior service; the inference does not support the verse narrative.'})
u=replace('s349.c.ship.provisions.u');u['content']['composition']='composite'
c=replace('s349.c.ship.provisions');c['evidence']=[ev('Horayot 10a:19',"בהדי דר' גמליאל הוה פיתא")];c['content']['proposition']='Gamliel carried bread.';c['links']=[u['id']]
p=replace('s349.c.ship.provisions.p');p['evidence']=copy.deepcopy(c['evidence']);p['content']['claim_id']=c['id'];p['links']=[c['id']]
c2=copy.deepcopy(c);c2['id']='s349.c.ship.yehoshua.provisions.v2';c2['supersedes']=None;c2['evidence']=[ev('Horayot 10a:19','בהדי רבי יהושע הוה פיתא וסולתא')];c2['content']['proposition']='Yehoshua carried bread and fine flour.';new.append(c2)
p2=copy.deepcopy(p);p2['id']=c2['id']+'.p';p2['supersedes']=None;p2['evidence']=copy.deepcopy(c2['evidence']);p2['content']['claim_id']=c2['id'];p2['links']=[c2['id']];new.append(p2)
changes.append({'category':'atomicity','original_id':c['supersedes'],'replacement_ids':[c['id'],c2['id']],'reason':'Split the two travellers’ provision reports into separate claims; corresponding shared utterance explicitly composite.'})
def addclaim(id,ref,quote,proposition,conditions,holder):
    evidence=[ev(ref,quote)];uid=id+'.u';pid=id+'.p'
    base={'evidence':evidence,'origin':'source_paraphrase','uncertainty':[],'supersedes':None}
    new.append({**base,'id':uid,'layer':'utterances','content':{'textual_voice':holder,'discourse_role':'asserted premise','composition':'atomic'},'links':[]})
    new.append({**base,'id':id,'layer':'claims','content':{'proposition':proposition,'conditions':conditions,'scope':ref+'; local discussion','assertion_mode':'asserted'},'links':[uid]})
    new.append({**base,'id':pid,'layer':'positions','content':{'holder_candidates':[holder],'claim_id':id,'question_id':None,'conditions':conditions,'local_status':'Locally stated premise; no practical-halakhic certification'},'links':[id]})
    changes.append({'category':'omitted_atomic_premise','new_id':id,'reason':'Premise was present inside a larger inference but now has a separate atomic claim.'})
addclaim('s349.c.priest.sin.before.departure.v2','Horayot 10a:1','גבי משיח [חטא ואח"כ עבר] מביא פר','An anointed priest who sins and then leaves office brings a bull.',['Sin while anointed; later departure from office'],'anonymous dialectic citing Mishnah')
addclaim('s349.c.ruler.unwitting.action.v2','Horayot 10a:3','נשיא שמביא בשגגת מעשה','A ruler’s special offering can be brought for unwitting action alone.',['Ruler; unwitting action; contrast with priest requiring erroneous ruling'],'anonymous baraita')
active['records']=[r for r in active['records'] if r['id'] not in replacements]+new
for r in active['records']:
    r['links']=[replacements.get(x,x) for x in r['links']]
    for key in ['claim_id','question_id','source_id','target_id']:
        if key in r['content']:r['content'][key]=replacements.get(r['content'][key],r['content'][key])
for cell in active['coverage']:
    cell['record_ids']=[r['id'] for r in active['records'] if (r['layer']==cell['layer'] or cell['layer']=='reconciliation') and any(e['segment_id']==cell['segment_id'] for e in r['evidence'])]
    cell['extraction_result']='records_found' if cell['record_ids'] else 'none_found_after_pass'
ids={r['id']:r for r in active['records']};inventory=read(R/'READ_INVENTORY.json');texts={}
for row in inventory['source_segments']:
    i,j=row['source_index'];texts[row['segment_id']]=source['text'][i][j]
jsonschema.Draft202012Validator(read(Path(job['common_documents'][1]['path']))).validate(active)
assert len(ids)==len(active['records'])
for r in active['records']:
    for x in r['links']: assert x in ids
    for e in r['evidence']:assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
    c=r['content']
    if r['layer']=='positions':assert ids[c['claim_id']]['layer']=='claims' and (c['question_id'] is None or ids[c['question_id']]['layer']=='questions')
    if r['layer']=='edges':
        types={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
        assert ids[c['source_id']]['layer'] in types and ids[c['target_id']]['layer'] in types
assert len(active['coverage'])==160
for cov in active['coverage']:
    for id in cov['record_ids']:assert (ids[id]['layer']==cov['layer'] or cov['layer']=='reconciliation') and any(e['segment_id']==cov['segment_id'] for e in ids[id]['evidence'])
for row in inventory['source_segments']:
    if row['role']!='core':continue
    intervals=sorted((e['start_char'],e['end_char']) for r in active['records'] if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==row['segment_id']);cursor=0
    for a,b in intervals:assert a==cursor;cursor=b
    assert cursor==row['characters']
assert len(set(active['open_tails']))==len(active['open_tails'])
assert set(active['open_tails'])=={r['id'] for r in active['records'] if r['layer']=='structure' and r['content']['boundary']!='closed'}
manifest=read(R/'IMMUTABLE_MANIFEST_INITIAL.json')
for f in manifest['files']:assert sha((R/f['file']).read_bytes())==f['sha256']
assert sha((R/'PAUSE_CHECKPOINT_INITIAL.json').read_bytes())=='e3855d4548c9617db4aa1e24246bf5fed43513bed0388b5c8c6c8cd0c4d4e5d7'
def write(name,obj):
    with (R/name).open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
write('SOURCE_QC_CORRECTIONS_V2.json',{'artifact_kind':'additive_source_only_corrections','recorded_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'initial_manifest_sha256':sha((R/'IMMUTABLE_MANIFEST_INITIAL.json').read_bytes()),'origin':'Final source-only omission/atomicity/relation check; no producer or prior-review comparison.','changes':changes,'new_or_replacement_records':new,'initial_files_preserved':True})
write('ACTIVE_READING_V2.json',active)
write('VALIDATION_V2.json',{'artifact_kind':'mechanical_validation','recorded_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':['Initial manifest files remain byte-identical','Pause checkpoint exact expected hash','Common schema','Unique IDs','Exact original Unicode-codepoint evidence','Links/typed FKs/edge endpoint layers','20 primary full-character partitions','160 coverage cells with same-layer evidenced record IDs','Unique exact open-tail set'],'record_count':len(active['records']),'layer_record_counts':{l:sum(r['layer']==l for r in active['records']) for l in ['structure','utterances','claims','attributions','questions','positions','edges']},'limits':'Local mechanical checks only; no production validator/replay, independent telemetry proof, semantic certification, human scholarship or eligibility claim. Initial flaws preserved; V2 source-only repairs do not erase chronology.'})
files=[p for p in R.iterdir() if p.is_file()]
write('IMMUTABLE_MANIFEST_V2.json',{'artifact_kind':'source_only_additive_freeze','recorded_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[{'file':p.name,'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(files)],'policy':'Preserve all initial and V2 files; later changes additive only. Excludes this manifest itself. No producer comparison.'})
print(json.dumps({'record_count':len(active['records']),'active_sha256':sha((R/'ACTIVE_READING_V2.json').read_bytes()),'manifest_sha256':sha((R/'IMMUTABLE_MANIFEST_V2.json').read_bytes())}))
