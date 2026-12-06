from pathlib import Path
import json,copy,datetime,importlib.util
O=Path(__file__).parent
# Recreate helpers and source-bound initial records without executing any freeze/write.
exec((O/'build_initial.py').read_text(encoding='utf-8').split("save('initial_reading.json',p)")[0])
initial=json.loads((O/'initial_reading.json').read_text(encoding='utf-8')); assert initial==p
base_count=len(R); events=[]
def event(kind,refs,detail):events.append(dict(kind=kind,refs=refs,detail=detail))
unit('judgeverse',6,'שנאמר (איוב כז, יב) הן אתם כולכם חזיתם ולמה זה הבל תהבלו','R. Eleazar (tannaitic citation)','Job’s vanity verse supplies the cited basis for the judges-era interpretation.',role='scriptural support')
edge('ejudgeverse',6,'judgeverse','vanity','support')
unit('beautifulverse',7,'שנאמר (איוב מב, טו) ולא נמצא נשים יפות כבנות איוב בכל הארץ','R. Yehoshua ben Korḥa','Job’s daughters are said to be unmatched in beauty throughout the land.',role='scriptural support')
edge('ebeautifulverse',7,'beautifulverse','ahasuerus','support')
unit('shebaverse',8,'שנאמר (איוב א, טו) ותפל שבא ותקחם','R. Natan','The Sheba dating is supported by the verse reporting Sheba’s attack.',role='scriptural support')
edge('eshebaverse',8,'shebaverse','sheba','support')
unit('chaldeanverse',8,'שנאמר (איוב א, יז) כשדים שמו שלשה ראשים','Sages','The Chaldean dating is supported by the verse reporting three Chaldean bands.',role='scriptural support')
edge('echaldeanverse',8,'chaldeanverse','chaldeans','support')
unit('dinahverse',8,'כתיב הכא (איוב ב, י) כדבר אחת הנבלות תדברי וכתיב התם (בראשית לד, ז) כי נבלה עשה בישראל','Some say','The Dinah identification is supported by the shared נבלה wording in Job and Genesis.',role='scriptural analogy')
edge('edinahverse',8,'dinahverse','dinah','support')
unit('separateverse',9,'שנאמר (שמות לג, טז) ונפלינו אני ועמך','Mar (unnamed cited authority)','The request for separation of Moses and Israel supplies the verse cited for exclusion of gentile prophecy.',role='scriptural support')
edge('eseparateverse',9,'separateverse','moses','support')
unit('gaze',10,'שנאמר הן אתם כולכם חזיתם ולמה זה הבל תהבלו וכתיב (שיר השירים ז, א) שובי שובי השולמית שובי שובי ונחזה בך','R. Yoḥanan','Job’s seeing language is associated with the gaze passage in Song of Songs to support sexual immorality.',role='scriptural analogy')
edge('egaze',10,'gaze','immoral','support')
q('judgesq',11,'מאי דכתיב (רות א, א) ויהי בימי שפוט השופטים','What is meant by the days of the judging of the judges?')
edge('ejudgesq',11,'judged','judgesq','answer')
edge('eabrahamwhere',13,'abraham','where','answer')
edge('epermission',18,'permission','touch','answer')
event('omission_additions',['15b:5','15b:6','15b:7','15b:8','15b:9','15b:10','15b:12','15b:17'],'Added seven explicit scriptural support units with attribution and support links, judges question/answer, Satan response to God, and restricted permission response.')
# Revision map and dependency propagation preserve every frozen original.
changed={}
def revise(key,fn):
 old=next(r for r in R[:base_count] if r['id']==K[key]);new=copy.deepcopy(old);fn(new);changed[old['id']]=new
revise('s0',lambda r:r['content'].update(boundary='open_left'))
revise('s12',lambda r:r['content'].update(boundary='closed'))
revise('continuity1',lambda r:r['content'].update(explicitness='editorial_reconstruction'))
event('boundary_correction',['15a:16','15a:17','15b:11'],'Parable exchange has inherited left context but closes locally. Queen/kingdom interpretation closes locally. Link from parable to dating is broad editorial topic continuity, not explicit logical continuation.')
for key in ['returna','schoola']:
 revise(key,lambda r:r['content'].update(candidates=['R. Yoḥanan','R. Eleazar']))
for key in ['returnp','schoolp']:
 revise(key,lambda r:r['content'].update(holder_candidates=['R. Yoḥanan','R. Eleazar']))
event('identity_normalization',['15a:17'],'Joint named authority is retained with two individual candidates rather than one combined string; does not posit disagreement between them.')
# Correct overbroad role of two transmitted attribution rows.
for key in ['queenwronga','kingdoma']:
 revise(key,lambda r:r['content'].update(role='position_holder'))
event('transmission_role',['15b:11'],'Yonatan marked position_holder with full transmission chain; explicit separate Shmuel bar Naḥmani transmitter retained.')
# Add exact provenance linking inherited attribution to the actually read context.
left=next(s for s in segs.values() if s['ref']=='Bava Batra 15a:15')
left_ev=dict(segment_id=left['id'],start_char=0,end_char=len(left['text']),quote=left['text'])
for key in ['parablea','namea']:
 revise(key,lambda r:r['evidence'].append(copy.deepcopy(left_ev)))
event('context_provenance',['15a:15','15a:16'],'Added original preceding dialogue evidence to inherited speaker attributions; context contributes zero core cells.')
def dependencies(r):
 c=r['content']; result=list(r['links'])
 if r['layer']=='positions':result += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if r['layer']=='edges':result += [c['source_id'],c['target_id']]
 return result
again=True
while again:
 again=False
 for r in R[:base_count]:
  if r['id'] not in changed and any(x in changed for x in dependencies(r)):
   changed[r['id']]=copy.deepcopy(r);again=True
mapping={old:old+'_v2' for old in changed}
def update_refs(r):
 r['links']=[mapping.get(x,x) for x in r['links']]; c=r['content']
 for key in ['claim_id','question_id','source_id','target_id','scope']:
  if key in c and isinstance(c[key],str):c[key]=mapping.get(c[key],c[key])
 return r
revisions=[]
for old,r in changed.items():
 r['id']=mapping[old];r['supersedes']=old;revisions.append(update_refs(r))
additions=[update_refs(copy.deepcopy(r)) for r in R[base_count:]]
active=[copy.deepcopy(r) for r in R[:base_count] if r['id'] not in changed]+revisions+additions
cover=[]
for n,s in enumerate(core):
 for layer in j['required_layers']:
  ids=[r['id'] for r in active if r['layer']==layer and any(e['segment_id']==s['id'] for e in r['evidence'])]
  old=next(c for c in initial['coverage'] if c['segment_id']==s['id'] and c['layer']==layer)
  c=copy.deepcopy(old);c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
  c['rationale']=c['rationale'].replace('Exact five-word completion','Exact three-word completion')+' Second source-only audit: checked full original segment and exact adjacent continuation; explicit verse supports and nested narrative roles checked. '
  if not ids:
   explanations={'questions':'No fresh interrogative is expressed in this cell; its textual role is '+titles[n]+'.','edges':'No extra local argument/continuation endpoint is supplied beyond relations already anchored in their evidence cells.','reconciliation':'Omission inventory only: no extra claim credited; no איפוך, תסתיים, retraction, or practical decision appears in this cell. The cited objections and local replies retain their separate status.'}
   c['rationale']+=explanations.get(layer,'No independent additional '+layer+' record found in the exact '+titles[n]+' text. Do not infer a negative position from absence.')
  cover.append(c)
tails=[r['id'] for r in active if r['layer']=='structure' and r['content']['boundary']!='closed']
delta={**{k:v for k,v in initial.items() if k not in ['records','coverage','open_tails']},'records':revisions+additions,'coverage':cover,'open_tails':tails}
standalone={**delta,'records':[dict((k,v) for k,v in r.items() if k!='supersedes') for r in active]}
save('additive_errata.json',delta);save('final_active_standalone.json',standalone)
save('self_audit_events.json',dict(audit_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),initial_sha256=sha((O/'initial_reading.json').read_bytes()),events=events,added=len(additions),revised=len(revisions),note='Original bytes and native-pass result retained. Word-count typo corrected only in final coverage. No producer or comparator read.'))
print(dict(initial=len(initial['records']),additions=len(additions),revisions=len(revisions),active=len(active),cells=len(cover)))
