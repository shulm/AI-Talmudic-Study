"""Detached exact-scope authoring; never submits, locks or writes canonical job."""
from pathlib import Path
import sys,json,copy
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
OUT=Path(__file__).resolve().parent
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
AUTH=r.read(OUT/'AUTHORIZATION_028.json')
BASE=AUTH['base_snapshot_sha256']
j,ss=r.load(JOB)
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
assert r.read(JOB/'OWNER.json')==AUTH['owner']
base=r.current(JOB)
assert r.sha(r.encoded(base))==BASE
ix={s['ref'].removeprefix('Taanit '):s for s in ss.values()}
contract=r.read(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')
assert r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'
for path,h in contract['production_files'].items():assert r.sha((ROOT/path).read_bytes())==h,path
for key in ['capacity','neutral_job','verification']:
 d=AUTH[key];assert r.sha(Path(d['path']).read_bytes())==d['sha256'],key
neutral=r.read(AUTH['neutral_job']['path'])
for d in neutral['common_documents']+[neutral['source'],neutral['original_source_schema'],neutral['native_validator']]:assert r.sha(Path(d['path']).read_bytes())==d['sha256']
for d in AUTH['core_coordinates']:
 s=ss[d['id']];assert all(s[k]==v for k,v in d.items())
assert len(AUTH['core_coordinates'])==20
assert set(r.report(base,ss)['completed_by_layer'].values())=={741}
# Replay raw accepted bytes, not recanonicalized inputs; no canonical lock or write.
history=r.empty()
for h in base['proposals']:
 raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h
 previous=history['proposals'];history=r.validate_apply(history,json.loads(raw),ss,j);history['proposals']=previous+[h]
assert r.encoded(history)==r.encoded(base)
P={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}
P.update(owner=AUTH['owner']['owner'],epoch=3,execution=dict(route='interactive_agent',agent_id='/root/ta060_writer',model_id=None),records=[],coverage=[],open_tails=list(base['open_tails']))
active={x['id']:x for x in base['records'] if x['release_state']=='valid'}
def ev(ref,text=None):
 s=ix[ref];text=s['text'] if text is None else text
 assert s['text'].count(text)==1,(ref,text)
 a=s['text'].index(text);return dict(segment_id=s['id'],start_char=a,end_char=a+len(text),quote=text)
def add(key,layer,ref,content,text=None,links=(),unc=(),origin='source_paraphrase'):
 ident='ta.det060.'+key
 P['records'].append(dict(id=ident,layer=layer,evidence=[ev(ref,text)],content=content,links=list(links),uncertainty=list(unc),origin=origin));return ident
def row(ident):return next(x for x in P['records'] if x['id']==ident)
def attr(key,ref,target,who,text=None,role=None,chain=(),surface=None):
 return add(key,'attributions',ref,dict(surface=surface or who or 'anonymous Mishnah/Gemara',role=role or ('speaker' if who else 'anonymous'),candidates=[who] if who else [],scope=target,transmission_chain=list(chain)),text,[target])
def c(key,ref,text,prop,who=None,conditions=(),mode='asserted',voice=None,status='Source-local assertion; not an independently adjudicated ruling',unc=(),composition='atomic',position=True,role=None):
 ident=add(key,'claims',ref,dict(proposition=prop,conditions=list(conditions),scope='Taanit '+ref+' local occurrence',assertion_mode=mode),text,unc=unc)
 add(key+'.u','utterances',ref,dict(textual_voice=voice or who or 'anonymous Mishnah/Gemara',discourse_role='narrative' if not position else mode,composition=composition),text,[ident],unc)
 attr(key+'.a',ref,ident,who,text,role=role)
 if position:add(key+'.p','positions',ref,dict(holder_candidates=[who] if who else [],claim_id=ident,question_id=None,conditions=list(conditions),local_status=status),text,[ident],unc)
 return ident
def q(key,ref,text,prop,who=None,status='partial',conditions=()):
 ident=add(key,'questions',ref,dict(formulation=prop,question_origin='explicit',conditions=list(conditions),answer_set_status=status),text,unc=['Local source question; no exhaustive mutually comparable answer-set eligibility inferred.'])
 add(key+'.u','utterances',ref,dict(textual_voice=who or 'anonymous Mishnah/Gemara',discourse_role='question',composition='atomic'),text,[ident]);attr(key+'.a',ref,ident,who,text);return ident
def edge(key,ref,text,a,b,relation='support',explicitness='source_explicit'):
 return add(key,'edges',ref,dict(source_id=a,target_id=b,relation=relation,explicitness=explicitness),text,[a,b])
def extra(ident,ref,text=None,family=True):
 for x in P['records']:
  if x['id']==ident or (family and x['id'] in [ident+'.u',ident+'.a',ident+'.p']):x['evidence'].append(ev(ref,text))
def scripture(key,ref,text,prop):return c(key,ref,text,prop,who='Scripture',voice='quoted Scripture',role='quoted_authority',status='Cited scriptural language, not a named amora ruling')
# Maamad reading mechanics, with the later explicit parsing kept as context qualification.
a=c('reading.large','26a:8','פרשה גדולה קורין אותה בשנים','A large passage is read by two readers.',conditions=['maamad Creation readings','large passage'])
b=c('reading.small','26a:8','והקטנה ביחיד','A small passage is read by one reader.',conditions=['maamad Creation readings','small passage'])
d=c('reading.times','26a:8','בשחרית במוסף ובמנחה נכנסין וקורין על פיהן כקורין את שמע','The Mishnah lists Shacharit, Musaf and Mincha and oral reading like the Shema; the syntactic attachment of the times is clarified in 28a:2–3.',composition='composite',unc=['Unpunctuated surface does not by itself resolve whether Musaf is oral. Retain later explicit alternatives and baraita.'])
f=c('reading.friday','26a:8','ערב שבת במנחה לא היו נכנסין','On Friday at Mincha they did not enter for the maamad reading.',conditions=['Friday Mincha'])
fwhy=c('reading.friday.reason','26a:8','מפני כבוד השבת','Sabbath honor is the reason for omitting Friday Mincha entry.',conditions=['Friday Mincha']);edge('reading.friday.support','26a:8','ערב שבת במנחה לא היו נכנסין מפני כבוד השבת',fwhy,f)
ctxq=q('context.reading.parse','28a:2','איבעיא להו היכי קאמר','The discussion asks how to parse the times and written versus oral reading.')
c1=c('context.reading.first','28a:2','בשחרית ובמוסף קורין אותה בספר ובמנחה קורין אותה על פה כקורין את שמע','First proposed parsing: Shacharit and Musaf from a book, Mincha orally like Shema.',mode='hypothetical',conditions=['first syntactic interpretation'],composition='composite')
c2=c('context.reading.second','28a:2','או דלמא הכי קתני בשחרית קורין אותה בספר ובמוסף ובמנחה קורין אותה על פה כקורין את שמע','Alternative parsing: Shacharit from a book, Musaf and Mincha orally.',mode='hypothetical',conditions=['alternative syntactic interpretation'],composition='composite')
c3=c('context.reading.baraita','28a:3','בשחרית ובמוסף נכנסין לבית הכנסת וקורין כדרך שקורין כל השנה','The cited baraita has Shacharit and Musaf read in the synagogue as throughout the year.',conditions=['Shacharit and Musaf'],voice='anonymous cited baraita')
c4=c('context.reading.individual','28a:3','ובמנחה יחיד קורא אותה על פה','The initial baraita formulation assigns oral Mincha reading to an individual.',voice='anonymous cited baraita',status='Formulation challenged by Yosi')
cq=q('context.reading.yosi.q','28a:3','וכי יחיד יכול לקרות דברי תורה על פה בצבור','Can an individual read Torah orally in public?','Rabbi Yosi')
c5=c('context.reading.collective','28a:3','אלא כולן נכנסין וקורין אותה על פה כקורין את שמע','Yosi says all enter and read orally as they read Shema.','Rabbi Yosi',conditions=['Mincha oral reading'])
edge('context.reading.proof','28a:3',ix['28a:3']['text'],c3,c1);edge('context.reading.answer','28a:3',ix['28a:3']['text'],c3,ctxq,'answer');edge('context.reading.yosi.correction','28a:3',ix['28a:3']['text'],c5,c4,'correction');edge('context.reading.yosi.answer','28a:3',ix['28a:3']['text'],c5,cq,'answer');edge('context.reading.qualifies','28a:3',ix['28a:3']['text'],c3,d,'qualification')

ah=c('akiva.hallel','26a:9','כל יום שיש בו הלל אין מעמד בשחרית','Akiva teaches that a day with Hallel has no Shacharit maamad.','Rabbi Akiva',conditions=['day with Hallel','Shacharit'])
am=c('akiva.musaf.initial','26a:9','קרבן מוסף אין בנעילה','Akiva initially assigns the omission due to a Musaf offering to Neila.','Rabbi Akiva',conditions=['Musaf offering','Neila'],status='Initial teaching retracted in26a10')
aw=c('akiva.wood.initial','26a:9','קרבן עצים אין במנחה','Akiva initially assigns the omission due to a wood offering to Mincha.','Rabbi Akiva',conditions=['wood offering','Mincha'],status='Initial teaching retracted in26a10')
bm=c('yehoshua.musaf','26a:10','קרבן מוסף אין במנחה','Ben Azzai reports Yehoshua teaching that a Musaf offering excludes the Mincha maamad.','Rabbi Yehoshua',conditions=['Musaf offering','Mincha'])
bw=c('yehoshua.wood','26a:10','קרבן עצים אין בנעילה','Ben Azzai reports Yehoshua teaching that a wood offering excludes the Neila maamad.','Rabbi Yehoshua',conditions=['wood offering','Neila'])
for z in [bm,bw]:
 extra(z,'26a:10','אמר לו בן עזאי כך היה רבי יהושע שונה')
 row(z+'.a')['content'].update(role='quoted_authority',surface='רבי יהושע',transmission_chain=['Ben Azzai','Rabbi Yehoshua'])
 attr(z.split('ta.det060.')[1]+'.reporter','26a:10',z,'Ben Azzai','אמר לו בן עזאי כך היה רבי יהושע שונה','transmitter',['Ben Azzai','Rabbi Yehoshua'],surface='בן עזאי')
ar=c('akiva.retraction','26a:10','חזר רבי עקיבא להיות שונה כבן עזאי','Akiva changes his teaching to match Ben Azzai’s report.',who='Rabbi Akiva',voice='anonymous Mishnah narrator',role='position_holder',status='Explicit change of teaching; earlier assignments preserved',mode='retracted')
attr('akiva.retraction.narrator','26a:10',ar+'.u',None,'חזר רבי עקיבא להיות שונה כבן עזאי')
for key,old,new in [('musaf',am,bm),('wood',aw,bw)]:
 edge('akiva.'+key+'.retract','26a:10',ix['26a:10']['text'],ar,old,'retraction');edge('akiva.'+key+'.adopt','26a:10',ix['26a:10']['text'],ar,new,'local_resolution')

# Nine calendar occurrences; clan labels are recipients, not invented speaking authorities.
c('wood.count','26a:11','זמן עצי כהנים והעם תשעה','There are nine appointed wood-offering times for priests and the people.')
wood=[('nisan','26a:11','באחד בניסן בני ארח בן יהודה','1 Nisan','בני ארח בן יהודה'),('tammuz','26a:11','בעשרים בתמוז בני דוד בן יהודה','20 Tammuz','בני דוד בן יהודה'),('av5','26a:11','בחמשה באב בני פרעוש בן יהודה','5 Av','בני פרעוש בן יהודה'),('av7','26a:11','בשבעה בו בני יונדב בן רכב','7 Av','בני יונדב בן רכב'),('av10','26a:11','בעשרה בו בני סנאה בן בנימן','10 Av','בני סנאה בן בנימן'),('av15','26a:11','בחמשה עשר בו בני זתוא בן יהודה','15 Av','בני זתוא בן יהודה'),('av20','26a:13','בעשרים בו בני פחת מואב בן יהודה','20 Av','בני פחת מואב בן יהודה'),('elul','26a:13','בעשרים באלול בני עדין בן יהודה','20 Elul','בני עדין בן יהודה'),('tevet','26a:13','באחד בטבת שבו בני פרעוש שניה','1 Tevet','בני פרעוש')]
for key,ref,quote,day,family in wood:
 c('wood.'+key,ref,quote,day+': wood offering by '+family+(' for their second turn.' if key=='tevet' else '.'),conditions=['appointed wood offering',day],unc=['Source clan label retained without resolving later disputed genealogical identifications.'])
for key,quote,prop in [('priests','כהנים','Priests join the 15 Av group.'),('levites','ולוים','Levites join the 15 Av group.'),('uncertain','וכל מי שטעה בשבטו','Anyone uncertain about their tribe joins the 15 Av group.'),('pestles','ובני גונבי עלי','Benei Gonevei Eli join the 15 Av group.'),('figs','ובני קוצעי קציעות','Benei Qotzei Qetziot join the 15 Av group.')]:
 z=c('wood.join.'+key,'26a:12',quote,prop,conditions=['15 Av; ועמהם continues the prior group']);extra(z,'26a:11','בחמשה עשר בו בני זתוא בן יהודה')
none=c('tevet.no.maamad','26a:13','באחד בטבת לא היה בו מעמד','On 1 Tevet there was no maamad.',conditions=['1 Tevet'])
why=c('tevet.reason','26a:13','שהיה בו הלל וקרבן מוסף וקרבן עצים','The absence is explained by Hallel, a Musaf offering and a wood offering occurring together.',conditions=['1 Tevet'],composition='composite');edge('tevet.support','26a:13','באחד בטבת לא היה בו מעמד שהיה בו הלל וקרבן מוסף וקרבן עצים',why,none)
ctxn=c('context.hallel.roshchodesh','28b:5','אמר רבא זאת אומרת הלילא דבריש ירחא לאו דאורייתא','Rava infers that Rosh Chodesh Hallel is not a Torah obligation.','Rava',unc=['Drawn from why 1 Nisan is not listed as a parallel no-maamad day; no claim that all Hallel occasions are equal.'])
edge('context.hallel.qualifies','28b:5',ix['28b:5']['text'],ctxn,ah,'qualification',explicitness='editorial_reconstruction')

# Calamities: five items each; the source occurrence is not an externally verified chronology.
count=c('calamity.count','26a:14','חמשה דברים אירעו את אבותינו בשבעה עשר בתמוז וחמשה בתשעה באב','The Mishnah lists five calamities on 17 Tammuz and five on 9 Av.',position=False,composition='composite')
for key,quote,prop in [('tablets','נשתברו הלוחות','The tablets were broken.'),('tamid','ובטל התמיד','The daily offering ceased.'),('breach','והובקעה העיר','The city was breached.'),('scroll','ושרף אפוסטמוס את התורה','Apostomos burned the Torah.'),('image','והעמיד צלם בהיכל','An image was set up in the Sanctuary.')]:
 z=c('tammuz.'+key,'26b:1',quote,prop,conditions=['17 Tammuz per heading26a14'],position=False,unc=['Event list attribution; not modern historical certification.']+(['The subject of והעמיד is not independently named; do not force Apostomos as image installer.'] if key=='image' else []));extra(z,'26a:14','בשבעה עשר בתמוז' if False else ix['26a:14']['text'])
for key,quote,prop in [('decree','נגזר על אבותינו שלא יכנסו לארץ','The ancestors were decreed not to enter the Land.'),('first','וחרב הבית בראשונה','The Temple was destroyed the first time.'),('second','ובשניה','The Temple was destroyed the second time.'),('betar','ונלכדה ביתר','Betar was captured.'),('plough','ונחרשה העיר','The city was ploughed.')]:
 z=c('av.'+key,'26b:2',quote,prop,conditions=['9 Av'],position=False)
 if key=='second':extra(z,'26b:2','וחרב הבית בראשונה')
ct=c('context.breach.date','28b:13','דתניא בראשונה הובקעה העיר בתשעה בתמוז בשניה בשבעה עשר בו','The cited baraita distinguishes the first breach on 9 Tammuz and the second on 17 Tammuz.',voice='cited baraita',composition='composite');edge('context.breach.qualifies','28b:13',ix['28b:13']['text'],ct,'ta.det060.tammuz.breach','qualification')
cf=c('context.fire.start','29a:10','ותשיעי סמוך לחשכה הציתו בו את האור והיה דולק והולך כל היום כולו','The fire was set near nightfall on the ninth and continued burning through the following day.',composition='composite',voice='cited baraita');edge('context.fire.qualifies','29a:10',ix['29a:10']['text'],cf,'ta.det060.av.first','qualification')
joy=c('av.joy','26b:3','משנכנס אב ממעטין בשמחה','When Av begins, joy is reduced.',conditions=['from the start of Av'])
hair=c('av.hair','26b:3','אסור מלספר','Haircutting is prohibited in the week containing 9 Av.',conditions=['week containing9Av'])
laundry=c('av.laundry','26b:3','ומלכבס','Laundering is prohibited in the week containing 9 Av.',conditions=['week containing9Av'])
thursday=c('av.thursday','26b:3','ובחמישי מותרין מפני כבוד השבת','The Mishnah permits on Thursday for Sabbath honor.',conditions=['Thursday within the stated week','Sabbath honor'],unc=['Later discussion limits the calendar scenario; this is not blanket permission on every Thursday.'])
edge('av.thursday.limit','26b:3',ix['26b:3']['text'],thursday,laundry,'qualification')
for key,quote,prop in [('dishes','לא יאכל אדם שני תבשילין','One may not eat two cooked dishes.'),('meat','לא יאכל בשר','One may not eat meat.'),('wine','ולא ישתה יין','One may not drink wine.')]:
 c('av.meal.'+key,'26b:3',quote,prop,conditions=['eve of9Av; later delimited to final meal after noon'],unc=['Local Mishnah prohibition; later conditions retained separately.'])
change=c('av.change','26b:3','רבן שמעון בן גמליאל אומר ישנה','Rabban Shimon ben Gamliel says one should change the usual meal.','Rabban Shimon ben Gamliel',conditions=['eve of9Av'],unc=['ישנה is not itself a quantitative menu; later illustrations do not turn this brief wording into a universal exact ration.'])
bed=c('av.bed.yehuda','26b:3','רבי יהודה מחייב בכפיית המטה','Yehuda requires overturning the bed.','Rabbi Yehuda',conditions=['mourning setting of9Av'],status='Requirement not accepted by the Sages in this Mishnah')
bedno=c('av.bed.sages','26b:3','ולא הודו לו חכמים','The Sages did not agree to Yehuda’s bed-overturning requirement.','Sages',role='collective',conditions=['Yehuda bed-overturning requirement'])
edge('av.bed.disagreement','26b:3','רבי יהודה מחייב בכפיית המטה ולא הודו לו חכמים',bedno,bed,'objection')
mealctx=c('context.meal.conditions','30a:4',ix['30a:4']['text'],'Rav Yehuda limits the meal restrictions to after six hours and to the meal with which one stops eating; before six hours or a non-final meal is permitted.','Rav Yehuda',conditions=['eve of9Av','both restrictions read leniently per30a5'],composition='composite')
for key in ['dishes','meat','wine']:edge('context.meal.'+key,'30a:4',ix['30a:4']['text'],mealctx,'ta.det060.av.meal.'+key,'qualification')
weekctx=c('context.week.limit','29b:8','אמר רב לא שנו אלא לפניו אבל לאחריו מותר','Rav limits the prohibition to days before9Av and permits afterward.','Rav',conditions=['week containing9Av'],unc=['Shmuel disagrees in the same continuation; later Rava gives combined lenient rulings at30a2–3.'])
weekother=c('context.week.shmuel','29b:8','ושמואל אמר אפילו לאחריו נמי אסור','Shmuel says days afterward are also prohibited.','Shmuel',conditions=['same week after9Av'],status='Challenged in continuation; subsequently defended as a tannaitic dispute')
weekr=c('context.week.rava','30a:2','אמר רבא הלכה כרשב"ג ואמר רבא הלכה כרבי מאיר ותרוייהו לקולא','Rava rules like Rabban Shimon ben Gamliel and Meir, both leniently.','Rava',composition='composite',unc=['30a2–3 explains the combined result: only that week and not afterward; no contradiction forced.'])
for z in [hair,laundry]:edge('context.week.qualifies.'+z.split('.')[-1],'29b:8',ix['29b:8']['text'],weekctx,z,'qualification')
bedctx=c('context.bed.rava','30b:7','אמר רבא הלכתא כתנא דידן ולא הודו לו חכמים כל עיקר','Rava rules like the Mishnah’s tanna: the Sages did not agree at all.','Rava',status='Local ruling preserving difference from baraita partial-agreement version');edge('context.bed.qualifies','30b:7',ix['30b:7']['text'],bedctx,bedno,'support')

fest=c('festival.rank','26b:4','לא היו ימים טובים לישראל כחמשה עשר באב וכיוה"כ','Rabban Shimon ben Gamliel says Israel had no festive days like15Av and Yom Kippur.','Rabban Shimon ben Gamliel',conditions=['15Av and Yom Kippur'])
clothes=c('festival.clothes','26b:4','שבהן בנות ירושלים יוצאות בכלי לבן שאולין','On these days the daughters of Jerusalem went out in borrowed white garments.',voice='Rabban Shimon ben Gamliel report',position=False,conditions=['15Av and Yom Kippur'],composition='composite');attr('festival.clothes.reporter','26b:4',clothes,'Rabban Shimon ben Gamliel','אמר רבן שמעון בן גמליאל','transmitter')
shame=c('festival.shame','26b:4','שלא לבייש את מי שאין לו','Borrowing avoids shaming one who has none.',conditions=['borrowed white garments']);edge('festival.reason','26b:4',ix['26b:4']['text'],shame,clothes)
imm=c('festival.immersion','26b:4','כל הכלים טעונין טבילה','All these garments require immersion.',conditions=['garments used in this festival practice'],unc=['Anonymous clause: scope after the named opening is retained without forcing independent historical speaker resolution.'])
dance=c('festival.dance','26b:5','ובנות ירושלים יוצאות וחולות בכרמים','The daughters of Jerusalem go out and dance in the vineyards.',position=False,conditions=['festival practice'],voice='Mishnah narrator')
speechq=q('festival.speech.q','26b:5','ומה היו אומרות','What did they say?')
for key,quote,prop in [('choose','בחור שא נא עיניך וראה מה אתה בורר לך','Young man, raise your eyes and consider what you choose.'),('beauty','אל תתן עיניך בנוי','Do not set your eyes on beauty.'),('family','תן עיניך במשפחה','Set your eyes on family.')]:
 z=c('festival.speech.'+key,'26b:5',quote,prop,'daughters of Jerusalem',role='collective',status='Reported exhortation, not a narrator-imposed legal decision');edge('festival.speech.answer.'+key,'26b:5',quote,z,speechq,'answer')
pv=scripture('festival.proverbs1','26b:5',"(משלי לא, ל) שקר החן והבל היופי אשה יראת ה' היא תתהלל",'Proverbs31:30: grace is deceptive, beauty vain, and a God-fearing woman is praised.')
pv2=scripture('festival.proverbs2','26b:5','ואומר (משלי לא, לא) תנו לה מפרי ידיה ויהללוה בשערים מעשיה','Proverbs31:31: give her the fruit of her hands and let her deeds praise her at the gates.')
edge('festival.verse.reason','26b:5',ix['26b:5']['text'],pv,'ta.det060.festival.speech.beauty');edge('festival.verse.append','26b:5',ix['26b:5']['text'],pv2,pv,'quotation')
song=scripture('festival.song','26b:6','וכן הוא אומר (שיר השירים ג, יא) צאינה וראינה בנות ציון במלך שלמה בעטרה שעטרה לו אמו ביום חתונתו וביום שמחת לבו','Song3:11 summons Zion’s daughters to see King Solomon’s crown on his wedding day and day of heart’s joy.')
torah=c('festival.wedding','26b:6','ביום חתונתו זה מתן תורה','The wedding day is interpreted as the giving of Torah.',status='Homiletic interpretation in Mishnah, not literal historical identification')
temple=c('festival.heart','26b:6','וביום שמחת לבו זה בנין בית המקדש','The day of heart’s joy is interpreted as the building of the Temple.',status='Homiletic interpretation')
pray=c('festival.prayer','26b:6','שיבנה במהרה בימינו','The text expresses the wish that the Temple be built speedily in our days.',status='Prayer/wish, not prediction',voice='Mishnah prayer')
for key,z in [('wedding',torah),('heart',temple)]:edge('festival.interpret.'+key,'26b:6',ix['26b:6']['text'],song,z)
famctx=c('context.festival.families','31a:8',ix['31a:8']['text'],'The later baraita distinguishes beautiful, well-born and unattractive groups and reports different appeals: beauty, family and choice for Heaven with adornment.',composition='composite',voice='cited baraita',unc=['Different reported groups are preserved, not merged into a single universal speech or silently substituted into the Mishnah.'])
edge('context.festival.qualifies','31a:8',ix['31a:8']['text'],famctx,'ta.det060.festival.speech.family','qualification')

# 26b7–9 reuse exact active058 context records. The new core pass adds missing units only.
add('gemara.lemma','utterances','26b:7',dict(textual_voice='quoted Mishnah lemma',discourse_role='citation',composition='atomic'),"בשלשה פרקים בשנה כהנים נושאין את כפיהם כו':")
sm=c('sages.morning','26b:8','אבל חכמים אומרים שחרית ומוסף יש בהן נשיאת כפים','The Sages permit priestly blessing at Shacharit and Musaf.','Sages',conditions=['listed fast occasions','Shacharit and Musaf'],role='collective',composition='composite',unc=['26b9 identifies this Sages position with Yehuda.'])
sa=c('sages.afternoon','26b:8','מנחה ונעילה אין בהן נשיאת כפים','The Sages prohibit priestly blessing at Mincha and Neila.','Sages',conditions=['listed fast occasions','Mincha and Neila'],role='collective',composition='composite',unc=['26b9 identifies this Sages position with Yehuda.'])
for z in [sm,sa]:
 attr(z.split('ta.det060.')[1]+'.nachman','26b:8',z,'Rav Nachman','א"ר נחמן אמר רבה בר אבוה','transmitter',['Rav Nachman','Rabbah bar Avuha']);attr(z.split('ta.det060.')[1]+'.rabbah','26b:8',z,'Rabbah bar Avuha','א"ר נחמן אמר רבה בר אבוה','transmitter',['Rav Nachman','Rabbah bar Avuha'])
whoq=q('sages.identity.q','26b:9','מאן חכמים','Who are the Sages in the preceding report?')
ident=c('sages.identity','26b:9',"ר' יהודה היא",'The anonymous discussion identifies the Sages as Rabbi Yehuda.');edge('sages.identity.answer','26b:9',"מאן חכמים ר' יהודה היא",ident,whoq,'answer')
for key,z in [('morning',sm),('afternoon',sa)]:attr('sages.identity.'+key,'26b:9',z,'Rabbi Yehuda',"ר' יהודה היא",'position_holder');edge('sages.identifies.'+key,'26b:9',"מאן חכמים ר' יהודה היא",ident,z,'qualification')
meir=c('baraita.meir','26b:9','שחרית ומוסף מנחה ונעילה כולן יש בהן נשיאת כפים דברי ר"מ','Meir allows priestly blessing at all four listed prayers.','Rabbi Meir',conditions=['listed fast occasions','all four prayers'],composition='composite',status='Tannaitic position; not final local ruling')
ym=c('baraita.yehuda.morning','26b:9','ר"י אומר שחרית ומוסף יש בהן נשיאת כפים','Yehuda allows blessing at Shacharit and Musaf.','Rabbi Yehuda',conditions=['Shacharit and Musaf'],composition='composite')
ya=c('baraita.yehuda.afternoon','26b:9','מנחה ונעילה אין בהן נשיאת כפים','Yehuda disallows blessing at Mincha and Neila.','Rabbi Yehuda',conditions=['Mincha and Neila'],composition='composite')
edge('baraita.identification.proof','26b:9',ix['26b:9']['text'],ym,ident)
disq=q('blessing.dispute.q','26b:10','במאי קמיפלגי','On what do these positions differ?')
whyq=q('meir.reason.q','26b:10','כל יומא טעמא מאי לא פרשי כהני ידייהו במנחתא','Why do priests not bless at Mincha on ordinary days?',conditions=['ordinary days Mincha'])
ordinary=c('meir.ordinary','26b:10','משום שכרות','The ordinary-day omission is because of drunkenness.','Rabbi Meir',voice='anonymous explanation of Meir',role='position_holder',conditions=['ordinary-day Mincha'],status='Reason reconstructed by Gemara for Meir, not direct quoted speech')
fast=c('meir.fast','26b:10','האידנא ליכא שכרות','On the fast occasion drunkenness is absent.','Rabbi Meir',voice='anonymous explanation of Meir',role='position_holder',conditions=['fast occasion'],status='Reason reconstructed by Gemara for Meir')
for key,z in [('ordinary',ordinary),('fast',fast)]:attr('meir.'+key+'.narrator','26b:10',z+'.u',None,'רבי מאיר סבר')
edge('meir.why.answer','26b:10',ix['26b:10']['text'],ordinary,whyq,'answer');edge('meir.support','26b:10',ix['26b:10']['text'],fast,meir);edge('meir.dispute.answer','26b:10',ix['26b:10']['text'],fast,disq,'answer')
yr1=c('yehuda.morning.reason','26b:11','שחרית ומוסף דכל יומא לא שכיח שכרות לא גזרו בהו רבנן','For Yehuda, the Sages imposed no decree on Shacharit and Musaf because drunkenness is uncommon then ordinarily.','Rabbi Yehuda',voice='anonymous explanation of Yehuda',role='position_holder',conditions=['Shacharit and Musaf'],composition='composite',status='Gemara explanation of position')
yr2=c('yehuda.afternoon.reason','26b:11','מנחה ונעילה דכל יומא שכיחא שכרות גזרו בהו רבנן','For Yehuda, the Sages decreed against Mincha and Neila because drunkenness is common at the corresponding ordinary-day time.','Rabbi Yehuda',voice='anonymous explanation of Yehuda',role='position_holder',conditions=['Mincha and Neila time'],composition='composite',status='Gemara explanation of position',unc=['This does not assert that an actual Neila prayer exists every ordinary day;26b12 explicitly distinguishes that.'])
for key,z,target in [('morning',yr1,ym),('afternoon',yr2,ya)]:attr('yehuda.'+key+'.narrator','26b:11',z+'.u',None,'רבי יהודה סבר');edge('yehuda.'+key+'.support','26b:11',ix['26b:11']['text'],z,target);edge('yehuda.'+key+'.answer','26b:11',ix['26b:11']['text'],z,disq,'answer')
yos1=c('yosi.mincha.reason','26b:12','מנחה דאיתה בכל יומא גזרו בה רבנן','For Yosi, the Sages decreed against Mincha because it exists every day.','Rabbi Yosi',voice='anonymous explanation of Yosi',role='position_holder',conditions=['Mincha'],status='Gemara explanation of position')
yos2=c('yosi.neila.reason','26b:12','נעילה דליתה בכל יומא לא גזרו בה רבנן','For Yosi, the Sages did not decree against Neila because it does not occur every day.','Rabbi Yosi',voice='anonymous explanation of Yosi',role='position_holder',conditions=['Neila'],status='Gemara explanation of position')
for key,z in [('mincha',yos1),('neila',yos2)]:attr('yosi.'+key+'.narrator','26b:12',z+'.u',None,'רבי יוסי סבר');edge('yosi.'+key+'.support','26b:12',ix['26b:12']['text'],z,'ta.det058.context.yosi');edge('yosi.'+key+'.answer','26b:12',ix['26b:12']['text'],z,disq,'answer')
rav=c('ruling.rav','26b:13','אמר רב יהודה אמר רב הלכה כרבי מאיר','Rav, reported by Rav Yehuda, says halakha follows Meir.','Rav',status='Named local ruling; subsequent anonymous conclusion favors Yosi instead')
row(rav+'.a')['content'].update(surface='רב',role='quoted_authority',transmission_chain=['Rav Yehuda','Rav'])
attr('ruling.rav.transmitter','26b:13',rav,'Rav Yehuda','אמר רב יהודה אמר רב','transmitter',['Rav Yehuda','Rav'],surface='רב יהודה')
yoh=c('ruling.yohanan','26b:13','ורבי יוחנן אמר נהגו העם כרבי מאיר','Yohanan says the people practiced like Meir (נהגו העם).','Rabbi Yohanan',status='Reported practice; not equivalent to halakha or an instruction to act')
rava=c('ruling.rava','26b:13','ורבא אמר מנהג כרבי מאיר','Rava says the custom is like Meir (מנהג).','Rava',status='Custom formulation;26b14 distinguishes from הלכה and נהגו')
for key,z in [('rav',rav),('yohanan',yoh),('rava',rava)]:edge('ruling.'+key+'.meir','26b:13',row(z)['evidence'][0]['quote'],z,meir,'support')
for key,quote,prop,target in [('halakha','מאן דאמר הלכה כרבי מאיר דרשינן לה בפירקא','The halakha formulation permits public teaching at the discourse.',rav),('custom','מאן דאמר מנהג מידרש לא דרשינן אורויי מורינן','The custom formulation permits instruction but not public exposition.',rava),('practiced','ומאן דאמר נהגו אורויי לא מורינן ואי עביד עביד ולא מהדרינן ליה','The practiced formulation gives no instruction, but an act performed is not reversed.',yoh)]:
 z=c('context.ruling.'+key,'26b:14',quote,prop,conditions=[key+' formulation'],composition='composite' if key!='halakha' else 'atomic');edge('context.ruling.'+key+'.qualifies','26b:14',quote,z,target,'qualification')
# Existing058 local ruling/practice remains exact and independently unqualified.
for key,z in [('rav',rav),('yohanan',yoh),('rava',rava)]:edge('context.yosi.final.'+key,'26b:15',ix['26b:15']['text'],'ta.det058.context.local.ruling',z,'qualification')
# Full-character primary partitions and explicit continuation links, without revising inherited scope.
core=[d['ref'].removeprefix('Taanit ') for d in AUTH['core_coordinates']]
groups=[('reading',['26a:8'],'open_left'),('maamad.exclusions',['26a:9','26a:10'],'closed'),('wood.calendar',['26a:11','26a:12','26a:13'],'closed'),('calamities',['26a:14','26b:1','26b:2'],'closed'),('mourning',['26b:3'],'closed'),('festival',['26b:4','26b:5','26b:6'],'closed'),('blessing',['26b:'+str(n) for n in range(7,14)],'open_right')]
for key,refs,boundary in groups:
 z=add('structure.'+key,'structure',refs[0],dict(title=key+' source unit',primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference');row(z)['evidence']=[ev(ref) for ref in refs]
 if boundary!='closed':P['open_tails'].append(z)
edge('structure.incoming','26a:8',ix['26a:8']['text'],'ta.det058.structure.mishnah','ta.det060.structure.reading','continuation')
cs=add('structure.context.continuation','structure','26b:14',dict(title='Status distinctions and final local ruling through26b15, context only',primary=False,boundary='closed',legacy_ids=[]),origin='editorial_inference');row(cs)['evidence']=[ev('26b:14'),ev('26b:15')]
edge('structure.outgoing','26b:14',ix['26b:14']['text'],'ta.det060.structure.blessing',cs,'continuation')
# Reported retraction is an asserted event; only the earlier assignments lose standing.
row(ar)['content']['assertion_mode']='asserted'
row(ar+'.u')['content']['discourse_role']='narrated retraction'

notes={
'26a:8':'Large/two and small/one reader; unpunctuated times/oral scope retained, resolved by28a2–3 context; Friday Mincha omission and Sabbath-honor reason.',
'26a:9':'Three conditional maamad exclusions; Akiva initial Musaf/Neila and wood/Mincha assignments are retracted in26a10, while Hallel/Shacharit is not explicitly retracted.',
'26a:10':'Ben Azzai reports Yehoshua, not his own invented independent ruling; Musaf/Mincha and wood/Neila assignments; explicit Akiva change of teaching.',
'26a:11':'Nine times heading and six date/clan entries through15Av. Named clans are offering groups, not speaking sages.15Av membership continues26a12; remaining dates in26a13.',
'26a:12':'Five membership categories join15Av: priests, Levites, uncertain tribe, pestle group and fig-cutters. Antecedent15Av supplied by26a11; no extra tenth date.',
'26a:13':'Three remaining calendar entries; second Parosh turn on1Tevet; no-maamad day and three co-occurring reasons. Later genealogical alternatives are not resolved by calendar order.',
'26a:14':'Five/five heading and17Tammuz lead-in; item list continues26b1 and9Av list26b2. Heading evidence is shared for date scope; not ten additional duplicate events.',
'26b:1':'Five17Tammuz events separately retained; installer of image is not forced from prior name.28b13 distinguishes first/second breach dates. No speaker-holder position invented for narrated calamities.',
'26b:2':'Five9Av events separately retained; first and second Temple destruction are separate list items.29a10 fire timing qualifies the date. No source-invented interrogative or named doctrinal holder.',
'26b:3':'Av joy reduction, week haircut/laundry prohibition, Thursday exception, three meal restrictions, Shimon ben Gamliel change, Yehuda overturned bed and Sages disagreement. Later meal/time, week and bed qualifications recorded.',
'26b:4':'Shimon ben Gamliel festive-day statement, borrowed white garments, shame-avoidance reason, immersion rule. Reported custom kept distinct from doctrinal command and anonymous tail attribution.',
'26b:5':'Vineyard dance narrative, explicit speech-introduction question, three collective exhortations, both Proverbs citations.31a8 differentiated group speeches remain context, not substituted for Mishnah.',
'26b:6':'Song3:11 citation, wedding/Torah and joy/Temple interpretations, and rebuilding prayer retained; wish is not a prediction. Mishnah ends here.',
'26b:7':'Gemara marker/lemma, Musaf objection and חסורי מיחסרא reconstruction. Existing058 exact question/claim/attribution/position/edge records reused, plus missing citation utterance; not new occurrences.',
'26b:8':'Existing058 Rav Nachman→Rabbah bar Avuha report identifying Meir reused; Sages morning permission and afternoon prohibition added, with transmission distinct from holders.',
'26b:9':'Explicit Sages-identity question and Yehuda answer; separate baraita occurrence of Meir and Yehuda rules; existing058 composite Yosi Neila/Mincha claim reused.',
'26b:10':'Dispute-ground question plus ordinary-Mincha reason question; Gemara reconstructs Meir ordinary drunkenness concern versus fast-day absence, not direct Meir quotation.',
'26b:11':'Yehuda morning/Musaf no decree and afternoon/Neila decree reasons separately; ordinary-day timing does not assert daily Neila prayer. Anonymous explanatory voice distinct from position holder.',
'26b:12':'Yosi daily-Mincha decree versus non-daily-Neila no decree; both reasons linked to exact inherited composite position; anonymous explanatory voice distinguished.',
'26b:13':'Rav via Rav Yehuda says halakha; Yohanan says people practiced; Rava says custom.26b14 differentiates instruction/public teaching;26b15 final Yosi conclusion retained without harmonizing named views.'}
zeroq={'26a:8':'Instructions and reason only; the explicit syntactic question is28a2 context, not silently relocated here.','26a:9':'Conditional rules, no interrogative; later reversal is preserved without inventing a question.','26a:10':'Transmission and retraction, no source question.','26a:11':'Date/clan inventory, no interrogative.','26a:12':'Membership continuation, no question.','26a:13':'Calendar and causal explanation, no explicit question in core.','26a:14':'Numerical heading, not an interrogative.','26b:1':'Narrated list; later מנלן questions are outside this core.','26b:2':'Narrated list; later chronological questions are not relocated.','26b:3':'Rules and explicit disagreement, no interrogative here.','26b:4':'Reported practices and stated reason, no explicit question.','26b:6':'Citation, interpretation and prayer, no question.','26b:8':'Report with Sages contrast; identity question occurs26b9.','26b:11':'Reasoned answer continuing26b10; no new question.','26b:12':'Reasoned answer continuing26b10; no new question.','26b:13':'Three reported status formulations, not a new question.'}
zeroedge={'26a:9':'Three conditional exclusions are juxtaposed, not an argument; explicit retraction edges are evidenced26a10, not relocated into this segment.','26a:11':'Dates and heading provide inventory, not inferential argument; no edge invented from proximity.','26a:12':'Additive membership continuation has no independent proof/objection relation; shared antecedent evidence retains scope.','26a:14':'List heading provides date scope; no proof/answer edge warranted.','26b:1':'Calamity conjunctions are list succession, not causal edges; context qualification lives28b13.','26b:2':'Calamity conjunctions are list succession, not a derived argument; context fire qualification lives29a10.'}
allactive=list(active.values())+P['records']
for ref in core:
 sid=ix[ref]['id']
 for layer in r.LAYERS:
  ids=[x['id'] for x in allactive if x['layer']==layer and any(e['segment_id']==sid for e in x['evidence'])]
  if layer=='reconciliation':
   rationale='Source-based omission reread completed: '+notes[ref]+' Rechecked core against continuation and all seven typed layers; no separate reconciliation-record type exists in the pinned schema. Remaining uncertainty stays in records and scope notes, not erased by this completed pass.'
  elif not ids:
   reason=zeroq.get(ref) if layer=='questions' else zeroedge.get(ref) if layer=='edges' else 'Narrated calamities are retained as claims and utterances; no independent position-holder relationship is asserted.' if layer=='positions' else None
   assert reason,(ref,layer)
   rationale='Completed '+layer+' pass. '+reason+' Omission reread: '+notes[ref]
  else:
   lens={'structure':'Checked all raw characters including markup, with incoming/outgoing continuation endpoints and partial-window boundaries.','utterances':'Checked literal voiced units, quoted material and narrative framing; source statement and paraphrase are distinct.','claims':'Checked individual propositions, negation, conditions and continuation limits against source.','attributions':'Checked holder, reporter, quoted authority and anonymous voice; names in an inventory are not speakers.','questions':'Retained only explicit source questions and their actual premises; no invented alternatives.','positions':'Checked holder/claim scope and local status without forcing legal decisions or answer alternatives.','edges':'Checked directed argument or continuation relation, endpoint types and source support; no mere-proximity edges.'}
   rationale=lens[layer]+' Omission reread: '+notes[ref]
   reused=[x for x in ids if x in active]
   if reused:rationale+=' Reuses exact active accepted-base records (base '+BASE+'); no new textual occurrence is inferred.'
  P['coverage'].append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
assert len(P['coverage'])==160
# Native full-base graph and exact partitions plus stricter detached scope/reverse closure.
state=r.validate_apply(base,P,ss,j)
assert set(r.report(state,ss)['completed_by_layer'].values())=={761}
assert set(r.report(state,ss)['next_unprocessed_by_layer'].values())=={'Taanit 26b:14'}
assert set((z['segment_id'],z['layer']) for z in P['coverage'])=={(x['id'],layer) for x in AUTH['core_coordinates'] for layer in r.LAYERS}
for x in P['records']:
 if x['layer']=='attributions':
  assert x['content']['scope'] in {z['id'] for z in allactive}
  assert x['content']['scope'] in x['links']
for cv in P['coverage']:
 if cv['layer']!='reconciliation':assert set(cv['record_ids'])=={x['id'] for x in allactive if x['layer']==cv['layer'] and any(e['segment_id']==cv['segment_id'] for e in x['evidence'])}
state['proposals']=base['proposals']+[r.sha(r.encoded(P))]
reused_ids=sorted({i for cv in P['coverage'] for i in cv['record_ids'] if i in active})
receipt=dict(status='PASS_DETACHED_NATIVE_FULL_BASE_PLUS_PROPOSAL',base_snapshot_sha256=BASE,accepted_proposals=len(base['proposals']),full_history_replay='PASS',proposal_sha256=r.sha(r.encoded(P)),candidate_sha256=r.sha(r.encoded(state)),new_records=len(P['records']),reused_active_record_count=len(reused_ids),reused_active_records=[dict(id=i,record_sha256=r.sha(r.encoded(active[i])),base_snapshot_sha256=BASE) for i in reused_ids],new_core_segments=20,core_cells=160,context_coverage=0,completed_each_pass=761,next_unprocessed='Taanit 26b:14',checks=['actual source/schema/protocol/native pins','all61accepted raw-byte proposal replay','full-base native typed graph validation','typed attribution scope FKs for new records','exact20core160cell scope','reverse coverage of every active record evidenced in core','primary full-character partition','open-tail set matches active structures','continuation typed endpoints','unchanged canonical pointer/owner'],ml_eligible=False,admission=False,independent_review='pending')
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
assert r.read(JOB/'OWNER.json')==AUTH['owner']
outputs={'proposal.json':r.encoded(P),'detached_snapshot.json':r.encoded(state),'VALIDATION.json':r.encoded(receipt)}
if '--verify-only' in sys.argv:
 for name,data in outputs.items():assert (OUT/name).read_bytes()==data,name
 freeze=r.read(OUT/'FREEZE.json');assert freeze['author_sha256']==r.sha(Path(__file__).read_bytes())
 for name,data in outputs.items():assert freeze['artifacts'][name]==r.sha(data)
 print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',proposal_sha256=receipt['proposal_sha256'],candidate_sha256=receipt['candidate_sha256'],core_cells=160,new_records=len(P['records']),canonical_unchanged=True)))
else:
 from datetime import datetime,timezone
 for name,data in outputs.items():r.immutable(OUT/name,data)
 freeze=dict(status='INDEPENDENT_PRODUCER_FROZEN_DETACHED_ONLY',frozen_at_utc=datetime.now(timezone.utc).isoformat(),start_at_utc='2026-12-03T20:02:19+00:00',author_sha256=r.sha(Path(__file__).read_bytes()),authorization_sha256=r.sha((OUT/'AUTHORIZATION_028.json').read_bytes()),base_snapshot_sha256=BASE,artifacts={name:r.sha(data) for name,data in outputs.items()},core_refs=core,core_cells=160,new_core_count=20,projected_completed_each_pass=761,canonical_completed_each_pass=741,context_coverage=0,context_policy='Displayed26a1–31a10; fully examined relevant continuations listed below, selected context annotations only. No context segment receives extraction coverage.',context_fully_examined=['26a3–7','26b14–15','28a2–4','28a13–17','28b1–7','28b12–16','29a8–12','29b3–13','30a1–9','30b5–7','31a5–8'],context_incidental='Other displayed passages26a1–31a10 did not receive a complete eight-layer pass. A terminal attempted page31b was absent; display ended31a10, no source mutation or semantic fallback.',open_tails=P['open_tails'],boundary_note='Inherited058Mishnah open_right and060reading open_left are physical proposal boundaries explicitly joined.060blessing open_right joins nonprimary closed context26b14–15; historical primary structures are not silently rewritten. No whole-tractate completion.',exposure='Producer handoff/contracts, prior accepted production and historical qualifications, pinned source; no060fresh-reader or comparator outputs accessed before freeze.',independent_review='pending',inherited_qualifications='All prior restrictions preserved;405publication engineering PASS is not semantic admission; legacy ML eligibility remains false.',ml_eligible=False,admission=False,canonical_unchanged=True)
 r.immutable(OUT/'FREEZE.json',r.encoded(freeze))
 print(json.dumps(dict(status='FROZEN',new_records=len(P['records']),proposal_sha256=receipt['proposal_sha256'],candidate_sha256=receipt['candidate_sha256'],freeze_sha256=r.sha((OUT/'FREEZE.json').read_bytes()))))
