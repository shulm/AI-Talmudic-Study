import pathlib,json,hashlib
B=pathlib.Path(__file__).parent.resolve()
for name in ['reading','exposure']:
 p=(B/(name+'.json')).resolve();target=(B/('initial_'+name+'.json')).resolve()
 assert p.parent==B and target.parent==B and not target.exists()
 p.rename(target)
r=json.loads((B/'initial_reading.json').read_text(encoding='utf8'));ex=json.loads((B/'initial_exposure.json').read_text(encoding='utf8'))
recs=r['records'];byid={x['id']:x for x in recs}
def matching(layer,ref):return [x for x in recs if x['layer']==layer and x['evidence'][0]['segment_id']=='Tamid '+ref]
def conds(ref,lists):
 cs=matching('claims',ref);assert len(cs)==len(lists)
 for c,conditions in zip(cs,lists):
  c['content']['conditions']=conditions
  for p in recs:
   if p['layer']=='positions' and p['content']['claim_id']==c['id']:p['content']['conditions']=conditions
conds('28a:7',[[],['Multiple aspirants'],['Multiple aspirants race'],['Two aspirants tie']])
conds('28a:13',[[],['Before touching the vessel'],[]])
conds('28b:9',[[],['Side area cannot hold the unconsumed limbs/fats']])
conds('28b:10',[[],[],['Festival']])
conds('29a:5',[['Ordinary weekday'],['Sabbath'],[],[]])
for c in matching('claims','28b:10')[:2]:c['content']['assertion_mode']='asserted'
for c in matching('claims','29a:5')[2:]:c['content']['assertion_mode']='asserted'
for p in matching('positions','27b:14'):p['content']['holder_candidates']=['רב','רב הונא']
for p in matching('positions','27b:10'):
 c=byid[p['content']['claim_id']]
 if 'two camps' in c['content']['proposition']:
  p['content']['holder_candidates']=[];p['uncertainty'].append('The text does not explicitly repeat attribution for the two-camp rule; it may be the anonymous explanatory continuation.')
for ref in ['29a:8','29a:9','29a:10','29a:12']:
 for p in matching('positions',ref):
  p['content']['holder_candidates']=[];p['uncertainty'].append('Anonymous exposition of the named position, not an independently quoted named statement.')
for p in matching('positions','30a:1'):p['content']['holder_candidates']=['רחבה']
# Remove compound reporting labels from authority records. Dedicated chain records preserve all links.
for ref,terminal in [('27b:3','קהלא קדישא שבירושלים'),('28a:2','רבי יוחנן'),('28a:4','רבי יונתן'),('29a:11','שמואל'),('29b:2','רבי שמעון הסגן')]:
 for a in matching('attributions',ref):
  if a['content']['role']=='speaker' and (('→' in a['content']['surface']) or ('reports' in a['content']['surface']) or ('בשם' in a['content']['surface']) or ('משום' in a['content']['surface'])):
   a['content']['role']='quoted_authority';a['content']['candidates']=[terminal]
for a in matching('attributions','27b:14'):
 if a['content']['role']=='speaker':a['content']['candidates']=['רב','רב הונא'];a['uncertainty'].append('Two separate parent-to-son reports, not a combined single speaker.')
for ref in ['27b:15','27b:17']:
 for a in matching('attributions',ref):
  a['content']['candidates']=['רב','רב הונא'];a['content']['role']='speaker';a['uncertainty'].append('Inherited from preceding instruction chain; not restated locally.')
for a in matching('attributions','29b:3'):a['content']['candidates']=['רבי שמעון הסגן'];a['content']['role']='quoted_authority';a['content']['transmission_chain']=['רבן שמעון בן גמליאל','רבי שמעון הסגן']
for a in matching('attributions','30a:1'):a['content']['candidates']=['רחבה']
for a in matching('attributions','30a:2'):
 if a['content']['role']=='speaker':a['content']['candidates']=['רב הונא','רב חסדא'];a['uncertainty'].append('Unassigned candidate pair; name order does not identify the individual view.')

new=[]
def add(layer,ref,content,evidence,links=None):
 rid=f't161.add.{layer}.{len(new)+1:03}'
 x=dict(id=rid,layer=layer,evidence=evidence,content=content,origin='source_paraphrase',uncertainty=[],links=links or []);new.append(x);return rid
def claim_position(ref,prop,holder,evidence,mode='asserted',status='Locally stated',links=None):
 cid=add('claims',ref,dict(proposition=prop,conditions=[],scope='Tamid '+ref,assertion_mode=mode),evidence,links)
 add('positions',ref,dict(holder_candidates=holder,claim_id=cid,question_id=None,conditions=[],local_status=status),evidence,[cid])
 return cid
e=matching('attributions','27a:13')[-1]['evidence']
claim_position('27a:13','Rabbi Nathan requires at least thirteen treasurers corresponding to thirteen gates.',['רבי נתן'],e,links=[matching('utterances','27a:13')[1]['id']])
e=matching('utterances','27b:1')[0]['evidence']
claim_position('27b:1','One unnamed view distinguishes the high priest belt from the ordinary priest belt.',[],e,status='Anonymous cited alternative; holder not assigned.')
claim_position('27b:1','Another unnamed view equates the ordinary priest belt and the high priest belt.',[],e,status='Anonymous cited alternative; holder not assigned.')
# The text supplies a scriptural basis, not a modern botanical claim.
e=matching('utterances','28b:6')[0]['evidence']
q=matching('questions','28b:6')[0]['id'];u=matching('utterances','28b:6')[1]['id']
add('edges','28b:6',dict(source_id=u,target_id=q,relation='answer',explicitness='source_explicit'),e,[u,q])
recs.extend(new)
# Give positions a question link when their utterance is an explicit answer in this reading.
answer_map={x['content']['source_id']:x['content']['target_id'] for x in recs if x['layer']=='edges' and x['content']['relation']=='answer' and byid.get(x['content']['target_id'],{}).get('layer')=='questions'}
for p in recs:
 if p['layer']=='positions':
  matches=[answer_map[z] for z in p['links'] if z in answer_map]
  if len(set(matches))==1:p['content']['question_id']=matches[0];p['links'].append(matches[0])

# Entire revised reading has fresh IDs and explicit supersession of its immutable original.
mapping={x['id']:x['id'].replace('t161.','t161.r2.',1) for x in recs if x not in new}
for x in recs:
 old=x['id']
 if old in mapping:x['id']=mapping[old];x['supersedes']=old
 x['links']=[mapping.get(z,z) for z in x['links']]
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in mapping:x['content'][k]=mapping[v]
for c in r['coverage']:
 c['record_ids']=[x['id'] for x in recs if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 if c['record_ids']:c['extraction_result']='records_found'
 c['rationale']+=' Completed means the declared manual pass was performed, not exhaustive atomic granularity or human certification.'
ex['semantic_review_scope']={'required_manual_passes_performed_for_all_core_refs':True,'required_manual_passes_performed_for_annotated_context_refs':True,'atomic_exhaustiveness_claim':False,'qualification':'AI provisional source-only reading; claims may still admit finer granularity, additional supported relations, or scholarly correction. Mechanical completeness is only structural and schema-level.'}
ex['initial_reading_sha256']=hashlib.sha256((B/'initial_reading.json').read_bytes()).hexdigest()
ex['corrections']='See correction_history.json; revisions freeze source-based refinements before any producer access.'
for name,data in [('reading.json',r),('exposure.json',ex)]:
 p=B/name;assert not p.exists();p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
history=dict(initial_failure={'action':'First original-source console display','error':'UnicodeEncodeError cp1252 on Hebrew metadata before source rows were displayed','remedy':'Re-ran with stdout UTF-8; no source edits or alternate edition','validation_failure':False},initial_validation='initial_validation_receipt.json passed all mechanical gates for initial reading',refinements=['Scoped conditions individually for race, vessel contact, side capacity, festival ash retention, and Sabbath pyre size.','Separated ultimate holders from compound transmission labels and anonymous exposition.','Retained uncertainty about whether the two-camp rule is attributed to Rabbi Yohanan or anonymous continuation.','Added explicit Rabbi Nathan claim and both anonymous belt positions.','Linked answer positions to source questions and added explicit verse-interpretation answer.'],immutability='Initial reading/exposure and initial validation receipt retained. Revised records receive new IDs with supersedes; no producer accessed.',limitations=['All 70 core refs received each declared manual pass. Semantic atomic exhaustiveness is not certified.','Abbreviated Yoma context remains unread.','Structural full coverage is not fullcontext credit.'])
(B/'correction_history.json').write_text(json.dumps(history,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(len(recs))
