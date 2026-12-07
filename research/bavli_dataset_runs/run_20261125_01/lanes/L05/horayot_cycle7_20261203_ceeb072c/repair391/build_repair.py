from pathlib import Path
import json,copy,importlib.util,datetime
D=Path('F:/Sefaria_QA/horayot_cycle7_20261203');O=D/'repair391';O.mkdir(exist_ok=False);R=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot');sp=importlib.util.spec_from_file_location('runner',R/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r);j,ss=r.load(J);actual=r.current(J);assert r.sha(r.encoded(actual))=='865dcf793fef013072c5d21c0aa11ab2d5f9f3f06e797193a7163c29bdbd8316';assert r.read(J/'OWNER.json')=={'owner':'/root/horayot_prepare_20261130','epoch':3};initial=r.read(D/'candidate_snapshot.json');assert r.sha(r.encoded(initial))=='21df92bccf2d18de729dae81596c4cbc2a0c769fc9b94a898deef0fe1feaf0c4';reqpath=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated391_comparison/REPAIR_REQUESTS.json');assert r.sha(reqpath.read_bytes())=='18c011aa43ac61503184569563fe5ce38ccdc1c808090faa191f5ec0b78cc8c7';req=r.read(reqpath);requests={x['id']:x for x in req['requests']};oldmap={x['id']:x for x in initial['records']};pre='hor20261203c7_';p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='/root/horayot_prepare_20261130',epoch=3,execution={'route':'interactive_agent','agent_id':'/root/horayot_repair_20261203','model_id':None},records=[],coverage=[],open_tails=initial['open_tails']);ids={}
def put(key,layer,content,request,links=None,unc=None):
 rid='hor20261203c7r391_'+key;rec={'id':rid,'layer':layer,'content':content,'evidence':[requests[request]['source_evidence']],'links':links or [],'uncertainty':unc or [],'origin':'source_paraphrase','supersedes':None};p['records'].append(rec);ids[key]=rid;return rid
def edge(key,a,b,rel,req):return put(key,'edges',{'source_id':a,'target_id':b,'relation':rel,'explicitness':'source_explicit'},req,[a,b])
q1=put('pesach_question','questions',{'formulation':'וכי לא אכל פסח?','question_origin':'explicit','conditions':['שאלה רטורית אחרי ויתור שלא מן המובחר; לא מחלוקת חדשה'],'answer_set_status':'partial'},'391-R1',[pre+'still_pesach_u'])
edge('pesach_reason',q1,pre+'q_wicked','support','391-R1');edge('pesach_objection',q1,pre+'pesach_bad','objection','391-R1');edge('concession_question',pre+'still_pesach',q1,'qualification','391-R1')
u2=put('dot_u','utterances',{'textual_voice':'תנא המדווח משום רבי יוסי בר רבי חוני','discourse_role':'שאלה דרשנית על הניקוד','composition':'atomic'},'391-R2',unc=['תנא הוא מדווח בלתי מזוהה; אין זיהוי חכם בשם תנא'])
q2=put('dot_question','questions',{'formulation':'למה נקוד על וי״ו שבקומה של בכירה?','question_origin':'explicit','conditions':['בכירה; ידיעה בקימה ולא בשכיבה'],'answer_set_status':'partial'},'391-R2',[u2])
for key,person,role in [('dot_authority','רבי יוסי בר רבי חוני','quoted_authority'),('dot_reporter','תנא','transmitter')]:put(key,'attributions',{'surface':person,'role':role,'candidates':[person],'scope':'שאלת למה נקוד ופירושה המדווח','transmission_chain':['תנא','רבי יוסי בר רבי חוני']},'391-R2',[q2],['תנא הוא תפקיד מדווח לא שם חכם מזוהה'])
edge('awareness_answers_dot',pre+'awareness',q2,'answer','391-R2')
def narrative(key,request,meaning,voice,composition,unc):
 u=put(key+'_u','utterances',{'textual_voice':voice,'discourse_role':'הנחת מסגרת נרטיבית או משל','composition':composition},request,unc=unc);c=put(key,'claims',{'proposition':meaning,'conditions':['מסגרת המעשה או המשל; אינה מכריעה מעבר לתוצאת הבירור הקיים'],'scope':requests[request]['ref'],'assertion_mode':'asserted'},request,[u],unc);put(key+'_a','attributions',{'surface':voice,'role':'anonymous' if voice=='מספר אנונימי' else 'speaker','candidates':[] if voice=='מספר אנונימי' else [voice],'scope':'מסגרת מדווחת; אין הסקת זהות/אחריות נוספת','transmission_chain':[]},request,[c],unc);return c
visit=narrative('visit','391-R3','רב פפא ורב הונא בריה דרב יהושע באו לפני רבא','מספר אנונימי','composite',['ביאה משותפת אינה מחלוקת בין החכמים'])
frame=narrative('roast_frame','391-R4','שני בני אדם צלו פסחיהם; אחד אכל לשם מצוה ואחד לשם אכילה גסה','רבי יוחנן','composite',['רבה בר בר חנה מדווח בשם רבי יוחנן לפי פתיחת10b7; המשל נפרך בהתאמת הכינוי פושע ולא מוכחש תיאור ההנחה'])
put('roast_reporter','attributions',{'surface':'רבה בר בר חנה','role':'transmitter','candidates':['רבה בר בר חנה'],'scope':'מסירת משל רבי יוחנן בהמשך המימרה','transmission_chain':['רבה בר בר חנה','רבי יוחנן']},'391-R4',[frame],['דיווח מפורש בתחילת10b7; הראיה כאן תחום גוף המשל'])
edge('roast_to_good',frame,pre+'pesach_good','support','391-R4');edge('roast_to_bad',frame,pre+'pesach_bad','support','391-R4')
house=narrative('house_frame','391-R5','לכל אחד משני בני אדם אשתו ואחותו עמו בבית; לאחד נזדמנה אשתו ולאחר אחותו','ריש לקיש','composite',['ייחוס המשך אלא לריש לקיש לפי רצף10b8; אין שם מפורש חוזר','המשל נדחה כשני דרכים; אין הסקת כוונה או אחריות מעבר ללשון'])
edge('house_to_wife',house,pre+'wife_example','support','391-R5');edge('house_to_sister',house,pre+'sister_example','support','391-R5')
# Add only affected layer cells; reconciliation inventories retain every prior record.
bycell={(c['segment_id'],c['layer']):c for c in initial['coverage']};updates={}
for rec in p['records']:
 for ev in rec['evidence']:
  for layer in [rec['layer'],'reconciliation']:
   key=(ev['segment_id'],layer)
   if key not in updates:
    updates[key]={k:copy.deepcopy(v) for k,v in bycell[key].items() if k!='proposal_execution'}
   if rec['id'] not in updates[key]['record_ids']:updates[key]['record_ids'].append(rec['id'])
for key,c in updates.items():c['extraction_result']='records_found';c['rationale']+=' תיקון391: נוספו ההתרחשויות החסרות בלבד; השאלות הרטוריות/דרשניות והנחות המסגרת מוקלדות בלי שינוי תוצאות הבירור או הייחוס המסויג.'
p['coverage']=[updates[k] for k in sorted(updates)];candidate=r.validate_apply(initial,p,ss,j);ph=r.sha(r.encoded(p));candidate['proposals']=initial['proposals']+[ph];ch=r.sha(r.encoded(candidate));assert set(r.report(candidate,ss)['completed_by_layer'].values())=={321};assert all(x in candidate['records'] for x in initial['records'])
# Replay18 accepted plus both frozen detached proposals.
s=r.empty()
for h in actual['proposals']:
 raw=(J/'proposals'/f'{h}.json').read_bytes();assert r.sha(raw)==h;prev=s['proposals'];s=r.validate_apply(s,json.loads(raw),ss,j);s['proposals']=prev+[h]
assert r.encoded(s)==r.encoded(actual)
for proposal in [r.read(D/'proposal.json'),p]:
 prev=s['proposals'];s=r.validate_apply(s,proposal,ss,j);s['proposals']=prev+[r.sha(r.encoded(proposal))]
assert r.encoded(s)==r.encoded(candidate)
obs0=r.read(D/'source_pass_observations.json');obs=copy.deepcopy(obs0);allmap={x['id']:x for x in candidate['records']}
for ob in obs:
 for cell in ob['passes']:
  key=(ob['segment_id'],cell['layer'])
  if key in updates:
   cov=updates[key];cell['record_ids']=cov['record_ids'];cell['result']=cov['extraction_result'];cell['observation']=cov['rationale'];cell['evidence_quotes']=list(dict.fromkeys(e['quote'] for rid in cov['record_ids'] for e in allmap[rid]['evidence'] if e['segment_id']==ob['segment_id']))
deps=[{'id':x['id'],'links':x['links'],'existing_dependencies':[{'id':d,'record_sha256':r.sha(r.encoded(oldmap[d]))} for d in x['links'] if d in oldmap]} for x in p['records']]
result={'status':'ADDITIVE_REPAIR_FROZEN_AWAITING_SAME391_RECHECK','frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'canonical_base':r.sha(r.encoded(actual)),'detached_base':r.sha(r.encoded(initial)),'ordered_proposal_hashes':[r.sha((D/'proposal.json').read_bytes()),ph],'candidate_sha256':ch,'new_records':len(p['records']),'supersessions':0,'reason_no_supersession':'All existing outcomes/claims remain valid; five omitted occurrences added with new relations and coverage. No existing record content changed.','changed_cells':len(p['coverage']),'changed_observations':sum(a!=b for a,b in zip(obs0,obs)),'historical_replay':18,'detached_replay':2,'native_replay_pass':True,'canonical_mutations':0,'new_core_credit':0,'reader_materials_accessed':False,'admission':False,'ml_eligible':False}
for name,value in [('correction_proposal.json',p),('candidate_snapshot.json',candidate),('source_pass_observations.json',obs),('dependency_closure.json',deps),('COVERAGE_OBSERVATION_DELTA.json',{'cells':[{'before':bycell[k],'after':v} for k,v in updates.items()],'observations':[{'before':a,'after':b} for a,b in zip(obs0,obs) if a!=b]}),('REPAIR_RECEIPT.json',result)]:r.immutable(O/name,r.encoded(value))
r.immutable(O/'REPAIR_REQUESTS.json',reqpath.read_bytes());r.immutable(O/'build_repair.py',Path(__file__).read_bytes());r.immutable(O/'ORIGINAL_FREEZE_MANIFEST.json',(D/'hash_manifest.json').read_bytes());r.immutable(O/'hash_manifest.json',r.encoded({x.name:r.sha(x.read_bytes()) for x in O.iterdir() if x.is_file()}));assert r.sha(r.encoded(r.current(J)))==result['canonical_base'];print(json.dumps(result,indent=2));print('MANIFEST',r.sha((O/'hash_manifest.json').read_bytes()))
