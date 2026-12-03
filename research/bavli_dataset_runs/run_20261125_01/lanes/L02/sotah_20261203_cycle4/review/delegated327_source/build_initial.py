import json, hashlib, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
BASE=Path(__file__).resolve().parent
JOB=BASE.parent/'jobs/bavli_sotah_next327.json'
j=json.loads(JOB.read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(JOB.read_bytes())=='403a0cd39a4045da11ea0d169b9d986cb244831f3926163ee2861b26e367475f'
for doc in j['common_documents']: assert sha(Path(doc['path']).read_bytes())==doc['sha256']
assert sha(Path(j['source']['path']).read_bytes())==j['source']['sha256']
s=json.loads(Path(j['source']['path']).read_text(encoding='utf-8'))
def coord(ref):
 p,n=ref.split()[1].split(':');return [(int(p[:-1])-1)*2+(p[-1]=='b'),int(n)-1]
def txt(ref):
 i,k=coord(ref);return s['text'][i][k]
def sid(ref):
 i,k=coord(ref);return 'seg_'+sha('|'.join(['Sotah',s['versionTitle'],str(i),str(k)]).encode())[:20]
for c in j['source_coordinates']:
 assert coord(c['ref'])==c['source_index'];assert sha(txt(c['ref']).encode())==c['text_sha256']
records=[]; counter={}; names={}
def ev(ref,quote=None):
 t=txt(ref);q=t if quote is None else quote;start=t.index(q)
 assert t.count(q)==1,(ref,q)
 return {'segment_id':sid(ref),'start_char':start,'end_char':start+len(q),'quote':q}
def add(layer,ref,content,quote=None,links=None,uncertainty=None,origin='source_paraphrase',key=None,evidence=None):
 counter[layer]=counter.get(layer,0)+1;rid='s327.'+layer+'.'+str(counter[layer])
 records.append(dict(id=rid,layer=layer,evidence=evidence or [ev(ref,quote)],content=content,origin=origin,uncertainty=uncertainty or [],links=links or [],supersedes=None))
 if key:names[key]=rid
 return rid
def claim(key,ref,quote,proposition,holder='anonymous discussion',mode='asserted',conditions=None,status=None,uncertainty=None):
 c=add('claims',ref,dict(proposition=proposition,conditions=conditions or [],scope=ref,assertion_mode=mode),quote,uncertainty=uncertainty,key=key)
 add('positions',ref,dict(holder_candidates=[holder],claim_id=c,question_id=None,conditions=conditions or [],local_status=status or mode),quote,[c],uncertainty)
 return c
def question(key,ref,quote,formulation,conditions=None):
 return add('questions',ref,dict(formulation=formulation,question_origin='explicit',conditions=conditions or [],answer_set_status='partial'),quote,key=key)
def edge(a,b,rel,ref,quote=None,extra=None,explicit=True):
 aa=names.get(a,a);bb=names.get(b,b)
 evidence=[ev(ref,quote)]+(extra or [])
 return add('edges',ref,dict(source_id=aa,target_id=bb,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),links=[aa,bb],evidence=evidence,origin='source_paraphrase' if explicit else 'editorial_inference')
# Primary structural ownership is the exact original segment; boundaries indicate discussion continuation, not independent sugyot.
titles=['Reply to alternative Rav Yosef version','Another Rav Yosef version','Abaye objection and anonymous response','Rava kal vachomer','Abaye widow counterexample','Rejection of widow analogy','Revised rape counterexample','Response distinguishing Israelite permission','Mishnah: terumah exclusions','Rav Amram reports Rav Sheshet','Mishnah proof: witness timing','Post-drinking proof dilemma','Rav Yosef merit counterproposal','Dispute framed through Rabbi','Interpretations of deterioration','Rav Shimi bar Ashi cites R. Shimon','Objection from overseas witnesses','R. Shimon-specific answer','Rav introduces offering objection','Continuation of quoted offering cases']
for i,ref in enumerate(j['core_refs']):
 boundary='closed' if i==8 else ('open_right' if i in [1,3,9,18] else 'open_left' if i in [0,7,17] else 'open_both')
 add('structure',ref,dict(title=titles[i],primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference',key='st'+str(i+1))
# Deliberate utterance segmentation preserves composite quoted turns; no name-order inference.
turns={
'6a:1':[(None,'Rav Yosef (inherited from 5b:10–12)','answer','atomic')],
'6a:2':[(None,'Rav Yosef, in another version','alternative explanation','atomic')],
'6a:3':[('אמר ליה אביי אלא מעתה נשאת לאחר ומת בלא בנים לא תתיבם דהכתוב קראו אחר','Abaye','objection','atomic'),('גביה דהאי מיהא בשם טוב הוה קיימא','anonymous answer','answer','atomic')],
'6a:4':[(None,'Rava','alternative derivation','atomic')],
'6a:5':[(None,'Abaye','counterexample','composite')],
'6a:6':[(None,'anonymous discussion','rejects premises of counterexample','composite')],
'6a:7':[(None,'anonymous reformulation of Abaye objection','revised counterexample','composite')],
'6a:8':[(None,'anonymous discussion','distinguishing answer','atomic')],
'6a:9':[(None,'anonymous Mishnah','law list','composite')],
'6a:10':[(None,'Rav Amram reporting Rav Sheshet','report with biblical rationale','composite')],
'6a:11':[(None,'reported Mishnah proof, introduced by Rav Amram','timing question and rejected option','composite')],
'6a:12':[(None,'reported Mishnah proof','conditional proof','composite')],
'6a:13':[(None,'Rav Yosef','counterproposal','composite')],
'6a:14':[('במאי קמיפלגי במתנוונה דרבי','anonymous discussion','frames disagreement','composite'),('דתנן רבי אומר זכות תולה במים המרים ואינה יולדת ואינה משבחת אלא מתנוונה והולכת לסוף שהיא מתה באותה מיתה','Rabbi in quoted Mishnah','quoted law','composite')],
'6a:15':[('רב ששת סבר בין לרבי ובין לרבנן הויא מתנוונה','anonymous report of Rav Sheshet','position attribution','atomic'),('ורב יוסף סבר לרבי הויא מתנוונה לרבנן לא הויא מתנוונה','anonymous report of Rav Yosef','position attribution','composite')],
'6a:16':[(None,'Rav Shimi bar Ashi citing R. Shimon','objection quotation','composite')],
'6a:17':[(None,'anonymous continuation of Rav Shimi bar Ashi objection','objection application','composite')],
'6a:18':[(None,'anonymous discussion','answer restricted to R. Shimon','atomic')],
'6a:19':[(None,'Rav','objection introduction','atomic')],
'6b:1':[(None,'anonymous quoted teaching within Rav objection','quoted cases','composite')]}
for short,ts in turns.items():
 ref='Sotah '+short
 for q,voice,role,comp in ts:
  u=add('utterances',ref,dict(textual_voice=voice,discourse_role=role,composition=comp),q)
  add('attributions',ref,dict(surface=(q or txt(ref)),role='anonymous' if voice.startswith('anonymous') else 'speaker',candidates=[voice],scope=u,transmission_chain=[]),q,[u],origin='editorial_inference' if 'inherited' in voice or 'reformulation' in voice else 'source_paraphrase')
claim('c1','Sotah 6a:1',None,'A later husband is not compelled to marry her; this distinguishes remarriage from imposing yibbum.','Rav Yosef','asserted',status='reply within second reported version',uncertainty=['Speaker inherited through 5b:12; original segment contains no name.'])
claim('c2a','Sotah 6a:2','הכתוב קראו אחר שאין בן זוגו של ראשון','Scripture calls the later man other because he is not the counterpart of the first.','Rav Yosef',status='third local version')
claim('c2b','Sotah 6a:2','שזה הוציא רשעה מביתו וזה הכניס רשעה לתוך ביתו','The first removed a wicked woman and the later man brings her in.','Rav Yosef',status='rationale within alternate report')
question('q2','Sotah 6a:2','ואת אמרת תתיבם נמי יבומי','How can yibbum be proposed given this appraisal?')
claim('c3a','Sotah 6a:3','נשאת לאחר ומת בלא בנים לא תתיבם','The explanation would also prevent yibbum after the later husband dies childless.','Abaye','hypothetical',['She remarried; later husband died childless'],'objection, not maintained ruling')
question('q3','Sotah 6a:3','אלא מעתה נשאת לאחר ומת בלא בנים לא תתיבם דהכתוב קראו אחר','Would the same exclusion apply following the second marriage?')
claim('c3b','Sotah 6a:3','גביה דהאי מיהא בשם טוב הוה קיימא','In relation to this later husband she stood in good repute.',status='local answer to second-marriage objection')
claim('c4','Sotah 6a:4',None,'If forbidden to her permitted husband, all the more to the otherwise forbidden brother.','Rava','conditional',['Sotah forbidden to husband'],'alternative kal vachomer for no yibbum')
claim('c5','Sotah 6a:5','כ"ג שקידש את האלמנה ומת ויש לו אח כהן הדיוט לא תתיבם','Applying that inference would prohibit yibbum of a widow betrothed to a high priest by his ordinary-priest brother.','Abaye','hypothetical',['High priest betrothed widow and died; brother ordinary priest'],'counterexample; premises rejected in next segment')
question('q5','Sotah 6a:5',None,'Would the inference exclude the widow from yibbum to the ordinary-priest brother?')
claim('c6a','Sotah 6a:6','נאסרה הא אסירא וקיימא','The widow was already forbidden, rather than newly becoming forbidden.',status='rejection of analogy premise')
claim('c6b','Sotah 6a:6','מותר לה אסור לה הוא','The high priest was forbidden to her, not a permitted husband.',status='second rejection of analogy premise')
claim('c7','Sotah 6a:7',None,'The inference would prohibit yibbum to a chalal brother after a priest’s wife was raped and her husband died.','anonymous reformulation','hypothetical',['Priest wife raped; priest died; brother chalal'],'revised objection, answered next')
question('q7','Sotah 6a:7',None,'Would the inference bar yibbum of the raped priest’s wife to a chalal?')
claim('c8a','Sotah 6a:8','אונס בישראל מישרא שרי','Rape does not forbid a wife to an Israelite husband.',status='distinguishing premise')
claim('c8b','Sotah 6a:8','וגבי דהאי (מיהא) ליכא איסורא','In relation to this chalal there is no such prohibition.',status='local answer; no general halachic certification')
for k,q,cond in [('a','האומרת טמאה אני לך','She admits defilement to husband'),('b','ושבאו עדים שהיא טמאה','Witnesses testify she is defiled'),('c','והאומרת איני שותה','She refuses to drink'),('d','ושבעלה אינו רוצה להשקותה','Husband refuses to administer drinking'),('e','ושבעלה בא עליה בדרך','Husband had intercourse with her en route')]:
 claim('c9'+k,'Sotah 6a:9',q,'She is forbidden to eat terumah.','anonymous Mishnah','conditional',[cond],status='Mishnah rule; condition distinct per case')
claim('c10a','Sotah 6a:10','סוטה שיש לה עדים במדינת הים אין המים בודקין אותה','The water does not test a sotah with witnesses overseas.','Rav Sheshet','conditional',['Witnesses overseas know her defilement'],'reported by Rav Amram; later baraita supports outcome not rationale')
claim('c10b','Sotah 6a:10','דאמר קרא (במדבר ה, יג) ונסתרה והיא נטמאה ועד אין בה דליכא דידע בה לאפוקי הא דהא איכא דידע בה','The verse is read as requiring no one knows; witnesses overseas exclude this case.','Rav Sheshet',status='reported rationale; baraita later differs in rationale')
question('q10','Sotah 6a:10','מ"ט','What is the basis for no water test when overseas witnesses exist?')
add('attributions','Sotah 6a:10',dict(surface='אמר רב עמרם הא מילתא אמר לן רב ששת',role='transmitter',candidates=['Rav Amram'],scope=names['c10a'],transmission_chain=['Rav Sheshet','Rav Amram']),'אמר רב עמרם הא מילתא אמר לן רב ששת',[names['c10a'],names['c10b']])
add('attributions','Sotah 6a:10',dict(surface='רב ששת',role='position_holder',candidates=['Rav Sheshet'],scope=names['c10a'],transmission_chain=['Rav Sheshet','Rav Amram']),'רב ששת',[names['c10a']])
question('q11','Sotah 6a:11','דאתו עדים אימת','When did the witnesses arrive?')
claim('c11','Sotah 6a:11','אי נימא מקמי דתשתי זונה היא','If witnesses arrived before drinking, her status as a zonah already explains the prohibition.','reported Mishnah proof','hypothetical',['Witnesses arrive before drinking'],'option dismissed as explanatory reading')
claim('c12a','Sotah 6a:12','אלא לבתר דשתאי','The proof instead places witness arrival after drinking.','reported Mishnah proof','asserted',status='proposed interpretation')
claim('c12b','Sotah 6a:12','אי אמרת בשלמא אין המים בודקין אותה שפיר','No test in witness cases explains the post-drinking testimony.','reported Mishnah proof','conditional',['Water does not test when overseas witnesses exist'],'support for Rav Sheshet')
claim('c12c','Sotah 6a:12','אלא אי אמרת מים בודקין אותה תיגלי מילתא למפרע דסהדי שקרי נינהו','If water did test her, survival would retrospectively discredit the witnesses.','reported Mishnah proof','hypothetical',['Water tests despite overseas witnesses'],'challenged by merit-delay counterproposal')
question('q12','Sotah 6a:12','אלא אי אמרת מים בודקין אותה תיגלי מילתא למפרע דסהדי שקרי נינהו','Would successful testing expose the witnesses as false?')
claim('c13a','Sotah 6a:13','לעולם אימא לך מים בודקין אותה','One may still say the water tests her.','Rav Yosef','asserted',status='counterproposal to proof, not indiscriminate universal ruling')
claim('c13b','Sotah 6a:13','והא אימור זכות תולה לה','Merit may suspend punishment.','Rav Yosef','hypothetical',['Defiled woman survives after drinking'],'possibility defeats inference to false witnesses')
question('q14','Sotah 6a:14','במאי קמיפלגי','On what do Rav Sheshet and Rav Yosef disagree?')
claim('c14a','Sotah 6a:14','במתנוונה דרבי','Their difference concerns deterioration in Rabbi’s teaching.',status='editorial framing explained in 6a:15')
for k,q,p in [('b','זכות תולה במים המרים','Merit suspends punishment by the bitter water.'),('c','ואינה יולדת','She does not bear children during the suspension.'),('d','ואינה משבחת','She does not improve during the suspension.'),('e','אלא מתנוונה והולכת','She progressively deteriorates.'),('f','לסוף שהיא מתה באותה מיתה','She finally dies that same death.')]:claim('c14'+k,'Sotah 6a:14',q,p,'Rabbi','conditional',['Merit suspends the bitter-water punishment'],'quoted teaching; interpretation disputed')
claim('c15a','Sotah 6a:15','רב ששת סבר בין לרבי ובין לרבנן הויא מתנוונה','Both Rabbi and the Sages require deterioration during merit suspension.','Rav Sheshet',status='reported interpretive position')
claim('c15b','Sotah 6a:15','ורב יוסף סבר לרבי הויא מתנוונה','Rabbi requires deterioration during suspension.','Rav Yosef',status='reported interpretation of Rabbi')
claim('c15c','Sotah 6a:15','לרבנן לא הויא מתנוונה','The Sages do not require deterioration during suspension.','Rav Yosef',status='reported interpretation of Sages')
claim('c16a','Sotah 6a:16','אין זכות תולה במים המרים','Merit does not suspend punishment by the bitter water.','R. Shimon',status='quoted by Rav Shimi bar Ashi as objection source')
claim('c16b','Sotah 6a:16','מדחה אתה את המים בפני כל הנשים השותות','Allowing merit suspension undermines the water in the eyes of all women drinking.','R. Shimon','conditional',['If merit suspends punishment'],'rationale against suspension')
claim('c16c','Sotah 6a:16','ואתה מוציא שם רע על הטהורות ששתו והן אומרים טמאות היו אלא שתלה להן זכות','It slanders innocent women who drank: people might allege defilement concealed by merit.','R. Shimon','conditional',['If merit suspends punishment'],'rationale against suspension')
add('attributions','Sotah 6a:16',dict(surface='מתיב רב שימי בר אשי ר\' שמעון אומר',role='quoted_authority',candidates=['R. Shimon'],scope=names['c16a'],transmission_chain=['R. Shimon','Rav Shimi bar Ashi']),'מתיב רב שימי בר אשי ר\' שמעון אומר',[names['c16a'],names['c16b'],names['c16c']])
claim('c17','Sotah 6a:17',None,'Exemption from testing due to overseas witnesses would likewise permit slander of innocent women.','Rav Shimi bar Ashi objection continued','conditional',['If overseas witnesses prevent testing'],'challenge to Rav Sheshet, answered by restricting R. Shimon')
question('q17','Sotah 6a:17',None,'Would overseas witnesses similarly undermine the reputation of innocent drinkers?')
claim('c18','Sotah 6a:18','לר\' שמעון מדזכות לא תליא עדים נמי לא תלו','For R. Shimon, as merit does not suspend, witnesses likewise do not suspend.','anonymous discussion','conditional',['According to R. Shimon'],'local qualification; 7a:2 explains rarity when baraita challenges')
question('q18','Sotah 6a:18','לר\' שמעון קאמרת','Is the objection made from R. Shimon?')
claim('c19','Sotah 6a:19','ואלו שמנחותיהן נשרפות','A cited teaching lists women whose meal offerings are burned.','anonymous teaching quoted by Rav',status='quotation introduction; cases and argument continue across folio')
for k,q,cond in [('a','האומרת טמאה אני','She admits defilement'),('b','ושבאו לה עדים שהיא טמאה','Witnesses of defilement arrive')]:claim('c20'+k,'Sotah 6b:1',q,'Her meal offering is burned.','anonymous teaching quoted by Rav','conditional',[cond],'quoted rule; timing challenged in continuation')
# Context-only records carry zero core credit. They preserve the responses and local endpoint, without claiming eight-pass context coverage.
context=[('ctxA','Sotah 5b:11',None,'Abaye objects that the second version should also forbid remarriage to another man.','Abaye','hypothetical'),('ctxB','Sotah 5b:10',None,'Rav Yosef in another version reads remarriage as avoiding destruction of the former household and objects to yibbum.','Rav Yosef','asserted'),('ctx2','Sotah 6b:2',None,'Witnesses arriving before consecration would require the offering to revert to unconsecrated status.','anonymous continuation of Rav objection','hypothetical'),('ctx3','Sotah 6b:3',None,'If the water tests her, consecration was initially valid and burning after witnesses arrive is intelligible.','anonymous continuation of Rav objection','conditional'),('ctx4','Sotah 6b:4',None,'If water cannot test her, consecration appears mistaken and the offering should revert to unconsecrated status.','anonymous continuation of Rav objection','hypothetical'),('ctx5','Sotah 6b:5',None,'Rav Yehuda of Diskarta answers that she committed adultery in the Temple court after valid consecration.','Rav Yehuda of Diskarta','asserted'),('ctx6a','Sotah 6b:6','מתקיף לה רב משרשיא והלא פירחי כהונה מלוין אותה','Rav Mesharshiya objects that priestly youths accompany her.','Rav Mesharshiya','challenged'),('ctx6b','Sotah 6b:6','שזינתה מפירחי כהונה עצמן','The reply posits intercourse with the priestly attendants themselves.','anonymous reply','hypothetical'),('ctx7','Sotah 6b:7',None,'Rav Ashi posits her need to relieve herself, when attendants do not keep her under that supervision.','Rav Ashi','hypothetical'),('ctx8','Sotah 6b:8',None,'Rav Pappa returns to the original case: burning is rabbinic lest people say sacred-vessel contents are released to the profane.','Rav Pappa','asserted'),('ctx12a','Sotah 6b:12','באו לה עדים שהיא טמאה מנחתה נשרפת','The cited teaching says testimony of defilement leads to burning.','teaching in Rav Mari objection','asserted'),('ctx12b','Sotah 6b:12','נמצאו עדיה זוממין מנחתה חולין','When her witnesses are found zomemim the offering is unconsecrated.','teaching in Rav Mari objection','asserted'),('ctx13','Sotah 6b:13',None,'The response distinguishes zomemim witnesses because their discrediting is publicized.','anonymous reply','asserted'),('ctx14','Sotah 6b:14',None,'A baraita supports Rav Sheshet’s result but not his reason.','anonymous discussion','asserted'),('ctx15','Sotah 6b:15',None,'The baraita derives exclusion of overseas-witness cases from טהורה.','baraita','asserted'),('ctx16','Sotah 6b:16',None,'The baraita derives exclusion of merit-suspension cases from וטהורה.','baraita','asserted'),('ctx17','Sotah 6b:17',None,'The baraita excludes cases discussed by women spinning in moonlight through היא.','baraita','asserted'),('ctx18','Sotah 6b:18',None,'Even if R. Shimon does not expound the vav, an exclusion remains to explain.','anonymous discussion','queried'),('ctx71','Sotah 7a:1',None,'The continuing objection specifically raises women with overseas witnesses.','anonymous discussion','queried'),('ctx72','Sotah 7a:2',None,'The reply is that this situation is uncommon.','anonymous reply','asserted')]
for key,ref,q,p,h,m in context:claim(key,ref,q,p,h,m,status='context-only local argument; zero core credit')
for a,b,r,ref,q in [
 ('c1','ctxA','answer','Sotah 6a:1',None),('c2b','c2a','support','Sotah 6a:2',None),('c3a','c2a','objection','Sotah 6a:3',None),('c3b','q3','answer','Sotah 6a:3',None),('c5','c4','objection','Sotah 6a:5',None),('c6a','c5','objection','Sotah 6a:6',None),('c6b','c5','objection','Sotah 6a:6',None),('c7','c4','objection','Sotah 6a:7',None),('c8a','c7','distinction','Sotah 6a:8',None),('c8b','q7','answer','Sotah 6a:8',None),('c10b','q10','answer','Sotah 6a:10',None),('c10b','c10a','support','Sotah 6a:10',None),('c11','q11','answer','Sotah 6a:11',None),('c12a','q11','answer','Sotah 6a:12',None),('c12b','c10a','support','Sotah 6a:12',None),('c12c','c10a','support','Sotah 6a:12',None),('c13b','c12c','objection','Sotah 6a:13',None),('c13b','c13a','support','Sotah 6a:13',None),('c14a','q14','answer','Sotah 6a:14',None),('c15a','c14a','qualification','Sotah 6a:15',None),('c15b','c14a','qualification','Sotah 6a:15',None),('c15c','c14a','qualification','Sotah 6a:15',None),('c16b','c16a','support','Sotah 6a:16',None),('c16c','c16a','support','Sotah 6a:16',None),('c17','c10a','objection','Sotah 6a:17',None),('c18','q17','answer','Sotah 6a:18',None),('c18','c10a','qualification','Sotah 6a:18',None),('c20a','c19','quotation','Sotah 6b:1',None),('c20b','c19','quotation','Sotah 6b:1',None),('ctx4','c10a','objection','Sotah 6b:4',None),('ctx5','ctx4','answer','Sotah 6b:5',None),('ctx6a','ctx5','objection','Sotah 6b:6',None),('ctx6b','ctx6a','answer','Sotah 6b:6',None),('ctx7','ctx6a','answer','Sotah 6b:7',None),('ctx8','ctx4','answer','Sotah 6b:8',None),('ctx12b','ctx8','objection','Sotah 6b:12',None),('ctx13','ctx12b','distinction','Sotah 6b:13',None),('ctx14','c10a','support','Sotah 6b:14',None),('ctx15','c10b','distinction','Sotah 6b:15',None),('ctx71','c18','objection','Sotah 7a:1',None),('ctx72','ctx71','answer','Sotah 7a:2',None)]:edge(a,b,r,ref,q)
for a,b in [(1,2),(2,3),(4,5),(5,6),(6,7),(7,8),(10,11),(11,12),(12,13),(13,14),(14,15),(15,16),(16,17),(17,18),(19,20)]:
 edge('st'+str(a),'st'+str(b),'continuation',j['core_refs'][a-1],extra=[ev(j['core_refs'][b-1])],explicit=False)
# Reconciliation was a reread against source: explicit findings and zero rationales, never automatic semantic certification.
notes=[
'Inherited Rav Yosef reply checked against 5b:10–12; not a fresh unnamed maxim.',
'Third version kept distinct; אחר appraisal and rhetorical question separated.',
'Abaye hypothesis separated from anonymous good-repute answer.',
'Rava is not Rav; kal vachomer retained with its conditional scope.',
'Widow counterexample is hypothetical and not Abaye maintained prohibition.',
'Two rejected analogy premises preserved separately.',
'Revised rape/chalal example retained as objection, not final rule.',
'Israelite permission and application to chalal distinguished.',
'All five Mishnah terumah conditions represented individually; markup owned by structure.',
'Rav Amram transmitter and Rav Sheshet holder distinguished; verse rationale retained.',
'Witness timing query and pre-drinking dismissed option retained.',
'Post-drinking reading and two conditional branches separated; later merit reply checked.',
'Rav Yosef possibility of merit retained as counterproposal, not proof of merit in this case.',
'Question, deterioration framing, and five quoted Rabbi consequences separately retained.',
'Rav Sheshet both-authorities view and Rav Yosef Rabbi/Sages split preserved.',
'Rav Shimi bar Ashi questioner distinct from R. Shimon quoted authority; both harms retained.',
'Overseas-witness argument attached to Rav Shimi objection, not settled universal result.',
'Answer restricted to R. Shimon; 6b:18–7a:2 rarity reply read; no forced harmonization.',
'Literal Rav attribution retained without expanding identity; offering list opens across folio.',
'Two burn-offering cases retained; 6b:2–13 responses and distinctions read as context.'
]
coverage=[]
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
for ref,note in zip(j['core_refs'],notes):
 for layer in layers:
  ids=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']==sid(ref) for e in r['evidence'])]
  rationale=note if layer=='reconciliation' else ('Exact primary ownership of all original characters.' if layer=='structure' else 'Source-based '+layer+' pass: '+note)
  if not ids and layer!='reconciliation': rationale+=' No distinct '+layer+' item appears in this segment after source/context review; no inferred record added merely to fill the layer.'
  if layer=='reconciliation': rationale+=' Omission reread completed; no additional unrecorded core item identified. Context is separately inventoried and has zero core credit.'
  coverage.append(dict(segment_id=sid(ref),layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Sotah',owner='delegated327_source',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_sotah327',model_id=None),records=records,coverage=coverage,open_tails=[r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'])
def write(name,obj):
 path=BASE/name
 with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
write('initial_reading.json',p)
write('exposure_declaration.json',dict(artifact_kind='self_report_not_platform_telemetry',scope=j['core_refs'],read_inputs=[str(JOB)]+[d['path'] for d in j['common_documents']]+[j['source']['path']],producer_or_comparator_access=False,history_access=False,handoff_access=False,context_inherited='Neutral task, user AGENTS instructions and environment; no producer labels or prior reviews supplied to this reader.',blindness='source-only to best knowledge within this context; declaration is not platform telemetry',limitations=['No platform audit of exposure.','No production commit, owner epoch or run contract inspected; epoch 1 is local proposal metadata, not authorization to submit.','No producer comparison or eligibility determination.','AI provisional and unreviewed; ml_eligible=false.']))
write('read_inventory.json',dict(actual_read=[dict(ref=r,segment_id=sid(r),source_index=coord(r),text_sha256=sha(txt(r).encode()),classification='core_full_eight_pass' if r in j['core_refs'] else 'context_only',core_credit=1 if r in j['core_refs'] else 0) for r in j['minimum_context_refs']],core_count=20,full_eight_pass_core_count=20,context_only_count=len(j['minimum_context_refs'])-20,context_eight_pass_credit=0,cohort=j['cohort'],edition=dict(versionTitle=s['versionTitle'],versionSource=s.get('versionSource'),license=s.get('license')),source_uncertainties=['6a:7 revised objection is anonymous in the literal segment; connection to Abaye is editorial continuity.','6a:11–12 report framing does not independently establish the voice of every explanatory sentence.','6a:19 prints Rav without further identification; retained literally.','R. Shimon rarity reply at 7a:2 is local; no practical halachic conclusion inferred.']))
# Independent mechanical checks against the neutral contract.
import jsonschema
jsonschema.Draft202012Validator(json.loads(Path(j['common_documents'][1]['path']).read_text())).validate(p)
byid={r['id']:r for r in records};assert len(byid)==len(records)
sourcebyid={sid(r):txt(r) for r in j['minimum_context_refs']}
for r in records:
 for e in r['evidence']:assert sourcebyid[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for link in r['links']:assert link in byid
 if r['layer']=='positions':
  assert byid[r['content']['claim_id']]['layer']=='claims'
  if r['content']['question_id']:assert byid[r['content']['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  allowed=['structure'] if r['content']['relation']=='continuation' else ['claims','utterances','questions','positions']
  for key in ['source_id','target_id']:assert byid[r['content'][key]]['layer'] in allowed
for c in coverage:
 for rid in c['record_ids']:
  r=byid[rid];assert r['layer']==c['layer'] or c['layer']=='reconciliation';assert any(e['segment_id']==c['segment_id'] for e in r['evidence'])
for ref in j['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in records if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid(ref))
 pos=0
 for start,end in spans:assert start==pos;pos=end
 assert pos==len(txt(ref))
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160
assert len(p['open_tails'])==len(set(p['open_tails']))
assert set(p['open_tails'])=={r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'}
write('validation.json',dict(passed=True,checks=['Job/source/four common-document SHA256','20 core text hashes and indices','Draft 2020-12 schema','Unicode codepoint original-string evidence','Unique active IDs and links','Typed position foreign keys','Edge endpoint types','Exact primary core partitions including markup','160 unique core-layer coverage cells','Coverage active/layer/evidence membership','Exact unique open-tail IDs'],counts=dict(records=len(records),cores=20,coverage_cells=len(coverage),context_only_read=len(j['minimum_context_refs'])-20),limitations=['Standalone equivalent checks; pinned production runner was not read or executed.','No runner submit, replay, export, ownership epoch or production run-contract validation.','Mechanical integrity does not establish scholarly correctness, omissions, independence telemetry, or task eligibility.']))
write('freeze_manifest.json',dict(artifact_kind='precomparison_initial_freeze',comparison_exposure=False,files=[dict(path=f.name,sha256=sha(f.read_bytes())) for f in sorted(BASE.iterdir()) if f.is_file()],immutability='Write-once files created with exclusive mode; corrections must be additive new files. Hashes provide detection, not filesystem tamper prevention.'))
print(json.dumps(dict(files=[dict(path=str(f),sha256=sha(f.read_bytes())) for f in sorted(BASE.iterdir()) if f.is_file()],records=len(records),coverage_cells=len(coverage)),ensure_ascii=False))
