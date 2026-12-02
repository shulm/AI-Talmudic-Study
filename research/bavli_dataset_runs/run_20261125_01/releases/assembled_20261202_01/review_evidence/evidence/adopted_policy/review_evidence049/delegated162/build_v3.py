import json,pathlib,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
B=pathlib.Path('research/bavli_dataset_runs/run_20261125_01/review_lead_20261126'); O=B/'delegated162'
j=json.loads((B/'jobs/bavli_tamid_census162.json').read_text(encoding='utf-8-sig'))
raw=pathlib.Path(j['source']['path']).read_bytes(); src=json.loads(raw); sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)==j['source']['sha256']
for d in j['common_documents']+[j['original_source_schema']]: assert sha(pathlib.Path(d['path']).read_bytes())==d['sha256']
spans=[s for b in j['selected_blocks'] for s in b['spans']]
texts={s['ref']:src['text'][s['page_index']][s['segment_index']] for s in spans}
for s in spans: assert sha(texts[s['ref']].encode())==s['span_sha256_utf8']
contexts=['Tamid 29b:'+str(i) for i in range(1,5)]+['Tamid 32b:'+str(i) for i in range(2,8)]
for r in contexts:
 p,n=r.split()[1].split(':'); idx=2*int(p[:-1])-2+(p[-1]=='b'); texts[r]=src['text'][idx][int(n)-1]
# Human-selected clause starts after reading original text. This is not a text-classification algorithm.
D={
'29b:5':['מיתיבי','ומאי ניהו'],
'29b:6':['וכי כל העצים','הן כל העצים','אבל באלו','רבי אליעזר'],
'29b:7':['בשלמא','ומר סבר'],
'29b:8':['אלא למאן'],
'29b:9':['אמר לך','אלא מאי אית'],
'29b:10':['ומי איכא','אין כדרחבה'],
'30a:1':['ושייפי','קורה עבדא','ותלת בריכי'],
'30a:2':['סידר','מאי טעמא','רב הונא ורב חסדא חד אמר','וחד אמר'],
'30a:3':['מיתיבי','אמר לך'],
'30a:4':[],
'30a:5':['מתני׳'],
'30a:6':['הראש'],
'30a:7':['הפיסו'],
'30a:8':['אמר להן צאו','אם הגיע','מתיא בן שמואל','והוא אומר'],
'30a:9':['אמר להן','והרי לשכת','ארבע לשכות'],
'30a:10':['נכנסו','השקו'],
'30b:1':['של זהב','אע"פ'],
'30b:2':['מי שזכה','הטני דומה','והכוז דומה','ושתי מפתחות'],
'30b:3':['בא לו','שני פשפשין','שבדרום','עליו הוא'],
'30b:4':['נטל','לא היה שוחט'],
'30b:5':['מיריחו היו שומעין קול שער','מיריחו היו שומעין קול מגריפה','מיריחו היו שומעין קול השיר','מיריחו היו שומעין קול בן','מיריחו היו שומעין קול החליל'],
'30b:6':['מיריחו היו שומעין קול גביני','מיריחו היו שומעין קול העץ','מיריחו היו שומעין קול השיר','מיריחו היה שומע קול השופר','וי"א'],
'30b:7':['מיריחו','א"ר אלעזר'],
'30b:8':['מי שזכה','ומי שזכו','בית המטבחיים','ועליו','ואנקלאות','וג\' סדרים'],
'30b:9':['מי שזכה','ובאחרונה','והניחו'],
'30b:10':['מי שזכה','מצאן שכבו'],
'30b:11':['ואבן','ומניח'],
'30b:12':[],
'30b:13':['מתני׳','מי שזכו','וכך היה','והשוחט'],
'30b:14':['של שחר','של בין הערבים'],
'30b:15':['שחט השוחט','בא לו','שירי הדם'],
'31a:1':['לא היה'],
'31a:2':['היה מפשיט','הגיע לחזה','חתך את הכרעים','מרק את ההפשט','קרע את הלב'],
'31a:3':['חתך את הידים','עלה לרגל','קרעו'],
'31a:4':['נטל את הפדר','נטל את הקרביים','והכרס','והקרביים'],
'31a:5':['נטל את הסכין','נוקב את החזה'],
'31a:6':['עלה לדופן','חתכה'],
'31a:7':['בא לו','חתכה','הקנה'],
'31a:8':['בא לו','כך היה','נמצא'],
'31a:9':['חתכה','והיא היתה','בא לו לעוקץ','נטל את הרגל','נמצאו'],
'31b:1':['הראשון','הרגל של ימין','השני'],
'31b:2':['השלישי','הרגל של שמאל','הרביעי','החמישי','הששי'],
'31b:3':['הז\'','השמיני','התשיעי','הלכו','וירדו'],
'31b:4':['<big>'],
'31b:5':['לא היו','מאי טעמא','רב הונא ורב חסדא חד אמר','וחד אמר'],
'31b:6':['מאי בינייהו','איכא בינייהו','אי נמי'],
'31b:7':['תנן התם','שמונה'],
'31b:8':['ב\'','על של שיש','ועל של כסף'],
'31b:9':['ובאולם','על של כסף','ועל של זהב'],
'31b:10':['שמעלין','ואחד'],
'31b:11':['מכדי','אמאי עבדי','ניעבדו דכסף','ניעבדו דזהב','אמר רב חיננא'],
'31b:12':['של שחר','מנא הני מילי','אמר רב חסדא'],
'31b:13':['תניא נמי הכי','אתה אומר','כשהוא אומר','הא מה אני מקיים'],
'31b:14':['הא כיצד','ושל בין הערבים'],
'31b:15':['עשרה דברים'],
'32a:1':['מן השמים','אמרו לו','תדע'],
'32a:2':['וחכמים אומרים','שנאמר','ואי חד','ואלא חמה','משום דקאי'],
'32a:3':['אמר להן','אמרו שמים','שנא\''],
'32a:4':['אמר להן','אמרו לו','ונימרו ליה'],
'32a:5':['סברי'],
'32a:6':['אי הכי','מעיקרא','כיון דחזו'],
'32a:7':['אמר להם אידין מתקרי חכים','אמרו ליה איזהו חכם','אמר להם אידין מתקרי גבור','אמרו לו איזהו גבור','אמר להן אידין מתקרי עשיר','אמרו ליה איזהו עשיר'],
'32a:8':['אמר להן מה יעביד איניש ויחיה','אמרו ליה ימית','מה יעביד איניש וימות','יחיה את עצמו','אמר להן מה יעביד איניש ויתקבל','אמרו יסני','אמר להו דידי'],
'32a:9':['אמר להן','אמרו ליה','דהא'],
'32a:10':['אמר להן אידין','אמרו לו','דהא','אמר להן מה דין','אמרו ליה סטנא'],
'32a:11':['אמר להן','אמרו ליה','מיד'],
'32a:12':['אמר להן בעינא','אמרו ליה','אמר להן לא סגיא','אלא מאי'],
'32a:13':['אמרו ליה אייתי חמרי','ואייתי'],
'32a:14':['עבד הכי','בעי למיעבד','אמרו ליה אי קטלת','אי קטילנא','אמר להן אייתו','אייתו ליה'],
'32b:1':['אמר להו','אמרו ליה','כי נפיק']}
# Each semantic unit has independently chosen textual voice and discourse function.
V={}; Q={}; modes={}; cond={}; un={}; summaries={}
def voices(ref, values): V[ref]=values.split('|')
def questions(ref, *indices): Q[ref]=indices
voices('29b:5','anonymous objection quoting a baraita|anonymous explanatory answer')
voices('29b:6','baraita question|anonymous baraita authority|anonymous baraita authority|רבי אליעזר')
voices('29b:7','anonymous analysis of first baraita authority|anonymous analysis of רבי אליעזר')
voices('29b:8','anonymous challenge to Rav Aha bar Yaakov rationale')
voices('29b:9','anonymous defense of Rav Aha bar Yaakov|anonymous defense of Rav Aha bar Yaakov')
voices('29b:10','anonymous question|רחבה reported by anonymous voice')
voices('30a:1','רחבה continuation|רחבה continuation|רחבה continuation')
voices('30a:2','Mishnah lemma|anonymous question|one of רב הונא and רב חסדא, unidentified|other of רב הונא and רב חסדא, unidentified')
voices('30a:3','anonymous objection quoting teaching|anonymous defense of ignition explanation')
voices('30a:8','הממונה|הרואה|מתיא בן שמואל|unspecified respondent')
voices('30b:6','anonymous Mishnah|anonymous Mishnah|anonymous Mishnah|anonymous Mishnah|יש אומרים anonymous alternative')
voices('30b:7','anonymous Mishnah|רבי אלעזר בן דגלאי')
voices('31b:4','anonymous tannaitic teaching')
voices('31b:5','Mishnah lemma|anonymous question|one of רב הונא and רב חסדא, unidentified|other of רב הונא and רב חסדא, unidentified')
voices('31b:6','anonymous question|anonymous explanation|anonymous alternative example')
voices('31b:11','anonymous premise|anonymous challenge|anonymous proposed alternative|anonymous proposed alternative|רבי שמואל בר רב יצחק via רבי אסי via רב חיננא')
voices('31b:12','Mishnah lemma with compass discrepancy|anonymous question|רב חסדא')
voices('31b:13','baraita|baraita hypothetical alternative|baraita rejection of alternative|baraita conclusion')
voices('31b:15','anonymous narrator')
voices('32a:1','אלכסנדרוס מוקדון|זקני הנגב|זקני הנגב')
voices('32a:2','חכמים|scriptural proof cited for חכמים|anonymous explanation of חכמים proof|anonymous objection|anonymous answer for חכמים')
voices('32a:3','אלכסנדרוס מוקדון|זקני הנגב|זקני הנגב scriptural proof')
voices('32a:4','אלכסנדרוס מוקדון|זקני הנגב|anonymous objection')
voices('32a:5','anonymous explanation of elders reasoning')
voices('32a:6','anonymous objection|anonymous explanation of initial reasoning|anonymous explanation of later reasoning')
voices('32a:7','אלכסנדרוס מוקדון|זקני הנגב|אלכסנדרוס מוקדון|זקני הנגב|אלכסנדרוס מוקדון|זקני הנגב')
voices('32a:8','אלכסנדרוס מוקדון|זקני הנגב|אלכסנדרוס מוקדון|זקני הנגב|אלכסנדרוס מוקדון|זקני הנגב|אלכסנדרוס מוקדון')
voices('32a:9','אלכסנדרוס מוקדון|זקני הנגב|זקני הנגב')
voices('32a:10','אלכסנדרוס מוקדון|זקני הנגב|זקני הנגב|אלכסנדרוס מוקדון|זקני הנגב')
voices('32a:11','אלכסנדרוס מוקדון|זקני הנגב|anonymous narrator')
voices('32a:12','אלכסנדרוס מוקדון|זקני הנגב|אלכסנדרוס מוקדון|אלכסנדרוס מוקדון')
voices('32a:13','זקני הנגב|זקני הנגב')
voices('32a:14','anonymous narrator|anonymous narrator|women of the city|women of the city|אלכסנדרוס מוקדון|anonymous narrator')
voices('32b:1','אלכסנדרוס מוקדון|women of the city|anonymous narrator quoting Alexander inscription')
for ref,ii in [('29b:6',(0,)),('29b:8',(0,)),('29b:9',(0,)),('29b:10',(0,)),('30a:2',(1,)),('31b:5',(1,)),('31b:6',(0,)),('31b:11',(1,)),('31b:12',(1,)),('31b:13',(1,)),('32a:1',(0,)),('32a:2',(3,)),('32a:3',(0,)),('32a:4',(0,2)),('32a:6',(0,)),('32a:7',(0,2,4)),('32a:8',(0,2,4)),('32a:9',(0,)),('32a:10',(0,3)),('32a:12',(3,)),('32b:1',(0,1))]:questions(ref,*ii)
for ref, i, m in [('29b:5',0,'challenged'),('29b:7',0,'conditional'),('29b:7',1,'conditional'),('29b:9',1,'reconciled'),('30a:3',0,'challenged'),('30a:3',1,'reconciled'),('31b:11',2,'hypothetical'),('31b:11',3,'hypothetical'),('31b:13',2,'rejected'),('31b:13',3,'asserted')]: modes[(ref,i)]=m
cond.update({('29b:7',0):['Wood smokes externally although not internally'],('29b:7',1):['Wood does not smoke internally although it smokes externally'],('29b:9',1):['Fig and palm trees do not bear fruit'],('30a:8',1):['Time for slaughter has arrived'],('30b:1',1):['Even though previously inspected in the evening'],('30b:4',1):['Slaughter waits until great gate is heard opening'],('30b:6',4):['High priest pronounces the Name on Yom Kippur'],('30b:10',0):['Two east-west lamps found burning'],('30b:10',1):['The two lamps found extinguished; kindle them from burning lamps before clearing remainder'],('30b:14',0):['Morning offering'],('30b:14',1):['Afternoon offering'],('31b:6',1):['Binding in silk'],('31b:6',2):['Alternatively binding with golden material'],('31b:14',0):['Morning offering'],('31b:14',1):['Afternoon offering'],('32a:6',1):['Initial question thought incidental'],('32a:6',2):['Repeated inquiry raises concern about forbidden cosmological questions'],('32a:14',2):['Alexander kills women'],('32a:14',3):['Women kill Alexander']})
un.update({'30a:2':['No continuation identifies which named sage holds which explanation.'], '31b:5':['Do not assign the two explanations by name order; no identifying conclusion in reviewed continuation.'],'31b:6':['Silk/gold cases distinguish disgrace from gentile custom; the direction of applicability is inferred, not explicitly assigned to named sages.'],'31b:12':['This lemma says morning northeast, whereas 30b:14 and 31b:14 say morning northwest. Preserve source inconsistency without silent correction.'],'30a:8':['The identity of the final respondent and exact dialogic division is not explicit.'],'32a:10':['סטנא נצח retained literally; precise referent and interpretation uncertain.'],'32a:8':['Life/death sayings are paradoxical; do not flatten to a practical instruction.'],'32a:4':['אין לה פתר is the elders response; 32a:5–6 explains strategic withholding, not proof of intrinsic unknowability.']})
# Explicit local source paraphrases for otherwise misleading clauses.
summaries.update({('29b:5',0):'Baraita objects to the smoke rationale by requiring wood readily converted to fire; this is an objection, not an endorsed rejection of all other wood.',('29b:5',1):'The described wood has no knots producing internal smoke.',('29b:7',0):'On the smoke explanation the first authority excludes wood that smokes externally even without internal smoke.',('29b:7',1):'On that explanation Rabbi Eliezer permits externally smoking wood if it lacks internal smoke.',('29b:9',1):'Non-fruit-bearing figs and palms reconcile permitted fuel with settlement concerns.',('30a:2',2):'One unidentified member of Rav Huna/Rav Hisda explains the opening as allowing wind to blow into the pyre.',('30a:2',3):'The other unidentified member explains the opening as the place for kindling.',('30a:3',1):'The ignition explanation is defended by positing several ignition locations.',('31b:5',2):'One unidentified member of Rav Huna/Rav Hisda prohibits tying on account of disgrace to sacred offerings.',('31b:5',3):'The other unidentified member prohibits tying on account of following gentile customs.',('31b:11',4):'Metal tables would heat the meat; answer transmitted by Rav Hinena in the name of Rabbi Asi, and Rabbi Asi in the name of Rabbi Shmuel bar Rav Yitzhak.',('31b:13',2):'The interpretation as merely daily obligation is rejected because the following verse already specifies morning and afternoon obligation.',('32a:4',1):'The elders decline to solve the light-or-darkness priority question.',('32a:5',0):'The anonymous explanation attributes their refusal to concern over further inquiries into what is above, below, before and after.',('32a:8',6):'Alexander counters that befriending rulers while benefiting people is preferable to hating kingship.',('32b:1',2):'Alexander inscribes an acknowledgment that the women taught him counsel.'})
records=[]; coverage=[]; units={}; structs={}
def add(layer,e,content,origin='source_paraphrase',uncertainty=None,links=None):
 id='r162.'+layer+'.'+str(sum(r['layer']==layer for r in records)+1)
 records.append(dict(id=id,layer=layer,evidence=e,content=content,origin=origin,uncertainty=uncertainty or [],links=links or [])); return id
def ev(ref,a,b):return dict(segment_id=ref,start_char=a,end_char=b,quote=texts[ref][a:b])
for full in j['core_refs']:
 ref=full.split()[1]; t=texts[full]; starts=D[ref]; e=[ev(full,0,len(t))]
 boundary='open_left' if ref=='29b:5' else 'closed'
 if ref in ['29b:10','30a:10','31b:15']:boundary='open_right'
 if ref in ['30a:1','30b:1','32a:1']:boundary='open_left'
 structs[ref]=add('structure',e,dict(title='Original source segment '+full,primary=True,boundary=boundary,legacy_ids=[]))
 if not starts:continue
 assert t.startswith(starts[0]),(ref,starts[0])
 offsets=[]
 for x in starts: offsets.append(t.index(x, offsets[-1]+1 if offsets else 0))
 offsets.append(len(t)); assert offsets==sorted(offsets),(ref,offsets)
 for i,(a,b) in enumerate(zip(offsets,offsets[1:])):
  ee=[ev(full,a,b)]; voice=V.get(ref,['anonymous Mishnah procedural narrator']*len(starts))[i]
  if ref.startswith('31b:') and ref not in V:voice='quoted anonymous Mishnah'
  role='explicit_question' if i in Q.get(ref,[]) else ('objection' if modes.get((ref,i))=='challenged' else 'statement')
  u=add('utterances',ee,dict(textual_voice=voice,discourse_role=role,composition='composite' if len(ee[0]['quote'])>100 else 'atomic'),uncertainty=un.get(ref,[]))
  question=i in Q.get(ref,[])
  if question:
   c=add('questions',ee,dict(formulation=ee[0]['quote'],question_origin='explicit',conditions=cond.get((ref,i),[]),answer_set_status='partial'),origin='literal',links=[u],uncertainty=un.get(ref,[]))
  else:
   c=add('claims',ee,dict(proposition=summaries.get((ref,i),ee[0]['quote']),conditions=cond.get((ref,i),[]),scope=full+' local clause; source description, not later halachic decision',assertion_mode=modes.get((ref,i),'asserted')),origin='source_paraphrase' if (ref,i) in summaries else 'literal',links=[u],uncertainty=un.get(ref,[]))
   add('positions',ee,dict(holder_candidates=[voice],claim_id=c,question_id=None,conditions=cond.get((ref,i),[]),local_status=modes.get((ref,i),'asserted')+' in local source only'),links=[c,u],uncertainty=un.get(ref,[]))
  chain=['רב חיננא','רבי אסי','רבי שמואל בר רב יצחק'] if (ref,i)==('31b:11',4) else []
  roleattr='anonymous' if 'anonymous' in voice or 'unidentified' in voice else 'speaker'
  add('attributions',ee,dict(surface=voice,role=roleattr,candidates=['רב הונא','רב חסדא'] if 'unidentified' in voice else [voice],scope=full+' clause '+str(i),transmission_chain=chain),links=[c,u],uncertainty=un.get(ref,[]))
  units[(ref,i)]=c
# Necessary pre-core context is annotated without expanding the sample denominator.
full='Tamid 29b:4'; t=texts[full]; structs['29b:4']=add('structure',[ev(full,0,len(t))],dict(title='Context: two explanations for excluding olive and vine wood',primary=True,boundary='closed',legacy_ids=[]))
for i,(start,voice) in enumerate([('רב פפא','רב פפא'),('רב אחא בר יעקב','רב אחא בר יעקב')]):
 a=t.index(start); b=t.index('רב אחא בר יעקב') if i==0 else len(t); e=[ev(full,a,b)]
 c=add('claims',e,dict(proposition=t[a:b],conditions=[],scope='Context only: olive and vine fuel',assertion_mode='asserted'),origin='literal'); units[('29b:4',i)]=c
 add('attributions',e,dict(surface=voice,role='position_holder',candidates=[voice],scope='context rationale',transmission_chain=[]),links=[c])
def edge(sr,tr,rel,explicit=True,evidence=None):
 a=structs[sr] if rel=='continuation' else units[sr]; b=structs[tr] if rel=='continuation' else units[tr]
 e=evidence or next(r['evidence'] for r in records if r['id']==a)
 add('edges',e,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),links=[a,b],origin='source_paraphrase' if explicit else 'editorial_inference')
for a,b in [('29b:10','30a:1'),('30a:5','30a:6'),('30a:10','30b:1'),('31a:8','31a:9'),('31b:9','31b:10'),('31b:15','32a:1'),('32a:4','32a:5'),('32a:12','32a:13'),('32a:14','32b:1')]:edge(a,b,'continuation')
E=[(('29b:5',0),('29b:4',0),'objection'),(('29b:6',1),('29b:6',0),'answer'),(('29b:6',3),('29b:6',1),'qualification'),(('29b:8',0),('29b:4',1),'objection'),(('29b:9',1),('29b:8',0),'answer'),(('29b:10',1),('29b:10',0),'answer'),(('30a:2',2),('30a:2',1),'answer'),(('30a:2',3),('30a:2',1),'answer'),(('30a:3',0),('30a:2',3),'objection'),(('30a:3',1),('30a:3',0),'answer'),(('31b:5',2),('31b:5',1),'answer'),(('31b:5',3),('31b:5',1),'answer'),(('31b:6',1),('31b:6',0),'answer'),(('31b:6',2),('31b:6',0),'answer'),(('31b:11',4),('31b:11',1),'answer'),(('31b:12',2),('31b:12',1),'answer'),(('31b:13',0),('31b:12',2),'support'),(('31b:13',2),('31b:13',1),'objection'),(('31b:13',3),('31b:13',0),'local_resolution'),(('32a:1',1),('32a:1',0),'answer'),(('32a:1',2),('32a:1',1),'support'),(('32a:2',0),('32a:1',1),'objection'),(('32a:2',1),('32a:2',0),'support'),(('32a:2',2),('32a:2',0),'support'),(('32a:2',4),('32a:2',3),'answer'),(('32a:3',1),('32a:3',0),'answer'),(('32a:3',2),('32a:3',1),'support'),(('32a:4',1),('32a:4',0),'answer'),(('32a:4',2),('32a:4',1),'objection'),(('32a:5',0),('32a:4',2),'answer'),(('32a:6',0),('32a:5',0),'objection'),(('32a:6',1),('32a:6',0),'answer'),(('32a:6',2),('32a:6',0),'answer'),(('32a:8',6),('32a:8',5),'objection'),(('32a:9',1),('32a:9',0),'answer'),(('32a:9',2),('32a:9',1),'support'),(('32a:10',1),('32a:10',0),'answer'),(('32a:10',2),('32a:10',1),'support'),(('32a:10',4),('32a:10',3),'answer'),(('32a:11',1),('32a:11',0),'objection'),(('32a:13',0),('32a:12',3),'answer'),(('32a:13',1),('32a:12',3),'answer'),(('32a:14',2),('32a:14',1),'objection'),(('32a:14',3),('32a:14',1),'objection'),(('32b:1',1),('32b:1',0),'answer')]
for a,b,r in E:edge(a,b,r)
for ref in ['32a:7','32a:8']:
 for i in [0,2,4]:edge((ref,i+1),(ref,i),'answer')
# Reconciliation pass: all 70 originals reread against the manual unit list. Composite ritual lists are retained;
# atomic semantic exhaustion is explicitly not claimed.
for full in j['core_refs']:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  rr=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']==full for e in r['evidence'])]
  title=full in ['Tamid 30a:4','Tamid 30b:12']
  completed=layer=='structure' or title
  rationale=('Exact primary source partition, including spaces and markup.' if layer=='structure' else ('Chapter closing formula, no propositional argument content.' if title else 'Source-based clause pass; composite ritual details and embedded proofs may admit finer atomization. No exhaustive semantic completion asserted.'))
  if layer=='reconciliation': rationale='Original reread against unit list: preserved duplicate song occurrence, compass inconsistency, unnamed alternatives, paradoxes, conditional lamp states and transmission chain. Composite atomization remains provisional.'
  coverage.append(dict(segment_id=full,layer=layer,extraction_state='completed' if completed else 'in_progress',extraction_result='records_found' if rr else ('not_applicable' if title else ('none_found_after_pass' if layer in ['questions','edges'] else None)),record_ids=rr,rationale=rationale))
out=dict(schema_version='2.0.0-production',tractate='Tamid',owner='source_only_reader162_not_production_owner',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/reader_tamid162',model_id=None),records=records,coverage=coverage,open_tails=['Core starts amid wood discussion; original 29b:4 read and annotated separately.','Alexander narrative continues beyond core through 32b:4; original 32b:2–7 read separately but not exhaustively annotated.','Composite ritual and narrative clauses retain finer atomic extraction uncertainty.'])
(O/'reading.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
exp=dict(job_id=j['job_id'],core_refs=j['core_refs'],context_refs_read=contexts,context_annotation_refs=['Tamid 29b:4'],context_reason='29b:4 supplies named rationales; 29b:1–3 inspected neighboring boundary. 32b:2–7 inspected original narrative continuation and chapter boundary. No full-context completeness credit claimed.',producer_exposure=False,prior_reader_exposure=False,blind_scope=j['core_refs'],source_metadata={k:v for k,v in src.items() if k!='text'},read_dependencies=[str(B/'jobs/bavli_tamid_census162.json')]+[d['path'] for d in j['common_documents']]+[j['source']['path'],j['original_source_schema']['path']],not_read=['AGENT_HANDOFF.md (blindness override)','producer artifacts','prior independent readers','frozen plan contents (hash supplied by neutral job only)'],status='AI provisional source-only reading, no production comparison, promotion, ownership, replay, eligibility or human certification',limitations=['Semantic layers remain in_progress: bounded clause review is not exhaustive atomic extraction.','owner/epoch are schema envelope placeholders only; no production ownership assertion.'],initial_failures=[dict(attempt='build_v2.py',failure='Manual clause boundary בית המטבחיים matched an earlier mention in 30b:8, detected by monotonicity assertion before artifacts were written',correction='build_v3.py locates manually specified starts sequentially; initial scripts retained'),dict(attempt='build.py',failure='UnicodeEncodeError printing source metadata under cp1252 console after successful hashes',correction='build_v2.py sets stdout UTF-8; initial script retained unchanged')])
(O/'exposure.json').write_text(json.dumps(exp,ensure_ascii=False,indent=2),encoding='utf-8')
print('written',len(records),'records')

