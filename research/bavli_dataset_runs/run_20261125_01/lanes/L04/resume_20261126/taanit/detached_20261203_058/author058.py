"""Manually authored exact20 detached proposal. Never submits or changes CURRENT."""
from pathlib import Path
import sys, json, hashlib
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
OUT=Path(__file__).parent
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
BASE='13b774a3766f6b05e5f389181b3c07eebd62a4f48698a95c300b80f64a6d20b9'
j,ss=r.load(JOB)
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
assert r.read(JOB/'OWNER.json')==dict(owner='L04/taanit_resume_20261126',epoch=3)
base=r.read(JOB/'snapshots'/(BASE+'.json'))
ix={s['ref'].removeprefix('Taanit '):s for s in ss.values()}
P={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}
P.update(owner='L04/taanit_resume_20261126',epoch=3,execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=[],coverage=[],open_tails=[])
def ev(ref,text=None):
 s=ix[ref];text=s['text'] if text is None else text
 assert s['text'].count(text)==1,(ref,text)
 a=s['text'].index(text)
 return dict(segment_id=s['id'],start_char=a,end_char=a+len(text),quote=text)
def add(key,layer,ref,content,text=None,links=(),unc=(),origin='source_paraphrase'):
 ident='ta.det058.'+key
 P['records'].append(dict(id=ident,layer=layer,evidence=[ev(ref,text)],content=content,links=list(links),uncertainty=list(unc),origin=origin))
 return ident
def row(ident):return next(x for x in P['records'] if x['id']==ident)
def attr(key,ref,target,who,text,role=None,chain=()):
 return add(key,'attributions',ref,dict(surface=who or 'anonymous',role=role or ('speaker' if who else 'anonymous'),candidates=[who] if who else [],scope=target,transmission_chain=list(chain)),text,[target])
def c(key,ref,text,proposition,who=None,conditions=(),mode='asserted',voice=None,status=None,unc=(),composition='atomic'):
 ident=add(key,'claims',ref,dict(proposition=proposition,conditions=list(conditions),scope='Taanit '+ref+' local source occurrence',assertion_mode=mode),text,unc=unc)
 add(key+'.u','utterances',ref,dict(textual_voice=voice or who or 'anonymous discussion',discourse_role=mode,composition=composition),text,[ident],unc)
 attr(key+'.a',ref,ident,who,text)
 add(key+'.p','positions',ref,dict(holder_candidates=[who] if who else [],claim_id=ident,question_id=None,conditions=list(conditions),local_status=status or 'Source-local assertion; no general halakhic adjudication inferred'),text,[ident],unc)
 return ident
def n(key,ref,text,proposition,**kw):return c(key,ref,text,proposition,voice='anonymous narrative',status='Narrative assertion, not a normative decision',**kw)
def q(key,ref,text,formulation,who=None):
 ident=add(key,'questions',ref,dict(formulation=formulation,question_origin='explicit',conditions=[],answer_set_status='partial'),text)
 add(key+'.u','utterances',ref,dict(textual_voice=who or 'anonymous discussion',discourse_role='question',composition='atomic'),text,[ident]);attr(key+'.a',ref,ident,who,text)
 return ident
def edge(key,ref,text,a,b,relation='support',explicitness='source_explicit'):
 return add(key,'edges',ref,dict(source_id=a,target_id=b,relation=relation,explicitness=explicitness),text,[a,b])
def multi(ident,refs):
 for z in P['records']:
  if z['id'] in [ident,ident+'.u',ident+'.a',ident+'.p']:z['evidence']=[ev(x) for x in refs]
def scripture(key,ref,text,proposition):
 z=c(key,ref,text,proposition,voice='quoted Scripture');row(z+'.a')['content'].update(surface='quoted Scripture',role='quoted_authority');return z

# Two distinct Eliezer episodes; narrator, petitioners and heavenly explanation remain separate.
a=n('eliezer13','25b:4','מעשה ברבי אליעזר שגזר שלש עשרה תעניות על הצבור ולא ירדו גשמים','Eliezer decrees thirteen public fasts without rainfall.',composition='composite')
b=n('depart','25b:4','באחרונה התחילו הצבור לצאת','At the last fast the public begins to leave.')
g=q('graves.q','25b:4','אמר להם תקנתם קברים לעצמכם','Eliezer asks whether they have prepared graves for themselves.','Rabbi Eliezer')
row(g)['uncertainty'].append('Rhetorical warning, not a request for factual grave inventory; no verbal answer supplied.')
row(g)['content']['answer_set_status']='none'
d=n('weep.rain','25b:4','געו כל העם בבכיה וירדו גשמים','The people burst into tears and rain falls.',composition='composite')
e1=n('eliezer24','25b:5',"שוב מעשה בר' אליעזר שירד לפני התיבה ואמר עשרים וארבע ברכות ולא נענה",'In another episode Eliezer leads twenty-four blessings without being answered.',composition='composite')
e2=n('akiva.leads','25b:5','ירד רבי עקיבא אחריו','Akiva leads after Eliezer.')
e3=c('akiva.king','25b:5','אבינו מלכנו אין לנו מלך אלא אתה','Akiva addresses God: our Father, our King, we have no king but You.','Rabbi Akiva')
e4=c('akiva.mercy','25b:5','אבינו מלכנו למענך רחם עלינו','Akiva petitions: our Father, our King, for Your sake have mercy on us.','Rabbi Akiva',mode='asserted',status='Petition, not a legal ruling')
e5=n('akiva.rain','25b:5','וירדו גשמים הוו מרנני רבנן','Rain falls and the rabbis murmur.',composition='composite',unc=['Content of the murmuring is not stated; no invented quoted criticism.'])
e6=c('voice.no.ranking','25b:5','לא מפני שזה גדול מזה','The heavenly voice denies that the response is because one is greater than the other.',voice='bat qol',unc=['Relative reference follows the narrative, not an independent ranking of the sages.'])
e7=c('voice.forbearance','25b:5','אלא שזה מעביר על מדותיו וזה אינו מעביר על מדותיו','The heavenly voice distinguishes the one who yields his personal claims from the one who does not.',voice='bat qol',composition='composite',unc=['Context identifies Akiva as the successful petitioner; retain source demonstratives and do not turn this explanation into a blanket character judgment.'])
for z in [e6,e7]:row(z+'.a')['content'].update(surface='בת קול',role='quoted_authority')
edge('voice.correction','25b:5','לא מפני שזה גדול מזה אלא שזה מעביר על מדותיו וזה אינו מעביר על מדותיו',e7,e6,'distinction')

tq=q('rain.depth.q','25b:6','עד מתי יהו הגשמים יורדין והצבור פוסקין מתעניתם','How much rain must fall for the public to cease its fast?')
tm=c('depth.meir','25b:6','כמלא ברך המחרישה דברי רבי מאיר','Meir sets the threshold at the full knee/bend of the plough.','Rabbi Meir',conditions=['rainfall threshold for ending the public fast'],unc=['Agricultural measure ברך המחרישה retained; no unsupported modern unit conversion.'])
depth=[]
for key,quote,prop in [('dry','בחרבה טפח','In dry land, one handbreadth.'),('ordinary','בבינונית טפחיים','In intermediate land, two handbreadths.'),('worked','בעבודה שלשה טפחים','In worked land, three handbreadths.')]:
 z=c('depth.'+key,'25b:6',quote,'The Sages set the rain penetration threshold: '+prop,voice='Sages',conditions=['public fast ending threshold',key+' land']);row(z+'.a')['content'].update(surface='חכמים',role='collective');depth.append(z)
for i,z in enumerate([tm]+depth):edge('depth.answer'+str(i),'25b:6',ix['25b:6']['text'],z,tq,'answer');row(z+'.p')['content']['question_id']=tq;row(z+'.p')['links'].append(tq)
u=c('deep.three','25b:7','תניא רבי שמעון בן אלעזר אומר אין לך טפח מלמעלה שאין תהום יוצא לקראתו שלשה טפחים','Shimon ben Elazar says each handbreadth from above is met by three handbreadths from the deep.','Rabbi Shimon ben Elazar')
uq=q('deep.two.q','25b:7','והא תניא טפחיים','But does another baraita not say two handbreadths?')
u2=c('deep.two','25b:7','והא תניא טפחיים','The cited conflicting baraita gives two handbreadths.',voice='anonymous cited baraita')
edge('deep.objection','25b:7','והא תניא טפחיים',u2,u,'objection')
u3=c('deep.distinction','25b:7','לא קשיא כאן בעבודה כאן בשאינה עבודה','The anonymous reply distinguishes worked from unworked land.',composition='composite',unc=['The local text does not explicitly attach each numeric statement to a named soil category; no order-only assignment is imposed.'])
edge('deep.answer','25b:7','לא קשיא כאן בעבודה כאן בשאינה עבודה',u3,uq,'answer');edge('deep.distinguishes','25b:7',ix['25b:7']['text'],u3,u,'distinction')
v=c('waterlibation','25b:8','א"ר אלעזר כשמנסכין את המים בחג תהום אומר לחבירו אבע מימיך קול שני ריעים אני שומע','Elazar describes the deep telling its fellow to pour forth water when water is libated at the festival: I hear the voice of two friends.','Rabbi Elazar',conditions=['water libation at the festival'],composition='composite',unc=['Personified speech retained as source imagery; no external physical or angelological claim added.'])
v2=scripture('deep.psalm','25b:8',"שנאמר (תהלים מב, ח) תהום אל תהום קורא לקול צנוריך וגו'",'The Psalm is cited: deep calls to deep at the sound of Your channels, etc.');edge('deep.psalm.proof','25b:8',ix['25b:8']['text'],v2,v)
w=c('rabbah.ridya','25b:9','אמר רבה לדידי חזי לי האי רידיא דמי לעיגלא (תלתא) ופירסא שפוותיה וקיימא בין תהומא תתאה לתהומא עילאה','Rabbah reports personally seeing Ridya resembling a calf, with parted lips, standing between the lower and upper deeps.','Rabbah',composition='composite',unc=['Parenthetical תלתא preserved in evidence; its exact animal-age gloss is not asserted. Ridya is the source designation, not a supplied external taxonomy.'])
w1=c('ridya.upper','25b:9','לתהומא עילאה א"ל חשור מימיך','Ridya tells the upper deep to release its waters.',voice='Ridya speech reported by Rabbah')
w2=c('ridya.lower','25b:9','לתהומא תתאה א"ל אבע מימיך','Ridya tells the lower deep to pour forth its waters.',voice='Ridya speech reported by Rabbah')
for z in [w1,w2]:row(z+'.a')['content'].update(surface='Rabbah reporting Ridya',role='transmitter',candidates=['Rabbah'],transmission_chain=['Rabbah']);attr(z.removeprefix('ta.det058.')+'.voice','25b:9',z,'Ridya',row(z)['evidence'][0]['quote'],'quoted_authority')
w3=scripture('flowers.verse','25b:9',"שנא' (שיר השירים ב, יב) הנצנים נראו בארץ וגו'",'The Song of Songs verse about flowers appearing in the land is cited, with its continuation abbreviated.');edge('ridya.proof','25b:9',ix['25b:9']['text'],w3,w)

# Rain timing preserves six conditional rulings, not an invented universal decision.
add('timing.lemma','utterances','25b:10',dict(textual_voice='quoted mishnah lemma',discourse_role='citation',composition='atomic'),'היו מתענין וירדו גשמים קודם הנץ החמה כו\':')
rules=[]
for key,ref,quote,who,bound,complete in [('meir.before','25b:10','קודם הנץ החמה לא ישלימו','Rabbi Meir','before sunrise',False),('meir.after','25b:10','לאחר הנץ החמה ישלימו','Rabbi Meir','after sunrise',True),('yehuda.before','25b:10','קודם חצות לא ישלימו','Rabbi Yehuda','before noon',False),('yehuda.after','25b:10','לאחר חצות ישלימו','Rabbi Yehuda','after noon',True),('yosi.before','25b:11',"קודם ט' שעות לא ישלימו",'Rabbi Yosi','before nine hours',False),('yosi.after','25b:11',"לאחר ט' שעות ישלימו",'Rabbi Yosi','after nine hours',True)]:
 rules.append(c('timing.'+key,ref,quote,who+' says '+('complete' if complete else 'do not complete')+' the fast if rain falls '+bound+'.',who,conditions=['already fasting','rain falls '+bound]))
yc=c('ahab.fast','25b:11','שכן מצינו באחאב מלך ישראל שהתענה מתשע שעות ולמעלה','Yosi adduces Ahab king of Israel fasting from nine hours onward.','Rabbi Yosi',conditions=['argument for the nine-hour threshold'])
ys=scripture('ahab.verse','25b:11',"שנאמר (מלכים א כא, כט) הראית כי נכנע אחאב וגו'",'The verse about Ahab humbling himself is cited.');edge('ahab.proof','25b:11',ix['25b:11']['text'],ys,yc);edge('yosi.reason','25b:11',ix['25b:11']['text'],yc,rules[-1])
y0=n('nesia.rain','25b:12','ר\' יהודה נשיאה גזר תעניתא וירדו להם גשמים לאחר הנץ החמה','Yehuda Nesia decrees a fast, and rain falls after sunrise.',composition='composite')
y1=c('nesia.intends','25b:12','סבר לאשלומינהו','Yehuda Nesia intends to have the fast completed.','Rabbi Yehuda Nesia',mode='hypothetical',status='Proposed action corrected by Ami',conditions=['rain after sunrise'])
y2=c('ami.noon','25b:12','א"ל רבי אמי קודם חצות ואחר חצות שנינו','Ami replies that the teaching distinguishes before noon and after noon.','Rabbi Ami');edge('ami.correction','25b:12','סבר לאשלומינהו א"ל רבי אמי קודם חצות ואחר חצות שנינו',y2,y1,'correction')
s0=n('small.early','25b:12','שמואל הקטן גזר תעניתא וירדו להם גשמים קודם הנץ החמה','Shmuel HaKatan decrees a fast, and rain falls before sunrise.',composition='composite')
s1=c('people.early.praise','25b:12','כסבורין העם לומר שבחו של צבור הוא','The people suppose the early rain praises the public.',voice='public supposition',mode='hypothetical',status='Supposition challenged by ensuing parable')
s2=c('early.parable','25b:13','לעבד שמבקש פרס מרבו','Shmuel HaKatan compares the public to a servant seeking a gift from his master.','Shmuel HaKatan',mode='hypothetical',status='Illustrative parable, not a separate historical event')
s3=c('early.master','25b:13','אמר להם תנו לו ואל אשמע קולו','In the parable the master orders: give him and let me not hear his voice.',voice='master in Shmuel HaKatan parable',mode='hypothetical',status='Quoted illustrative speech')
edge('early.analogy','25b:13',ix['25b:13']['text'],s2,s1,'analogy');edge('early.correction','25b:13',ix['25b:13']['text'],s3,s1,'correction')
s4=n('small.late','25b:14','שוב שמואל הקטן גזר תעניתא וירדו להם גשמים לאחר שקיעת החמה','In another fast decreed by Shmuel HaKatan rain falls after sunset.',composition='composite')
s5=c('people.late.praise','25b:14','כסבורים העם לומר שבחו של צבור הוא','The people suppose the late rain praises the public.',voice='public supposition',mode='hypothetical',status='Supposition explicitly rejected')
s6=c('late.denial','25b:14','אמר להם שמואל לא שבח של צבור הוא','Shmuel HaKatan says this is not praise of the public.','Shmuel HaKatan');edge('late.rejection','25b:14',ix['25b:14']['text'],s6,s5,'correction')
s7=c('late.parable','25b:14','לעבד שמבקש פרס מרבו ואמר להם המתינו לו עד שיתמקמק ויצטער ואחר כך תנו לו','He compares it to a servant whose master delays the gift until the servant languishes and suffers.','Shmuel HaKatan',mode='hypothetical',status='Illustrative parable',composition='composite');edge('late.analogy','25b:14',ix['25b:14']['text'],s7,s5,'analogy');edge('late.reason','25b:14',ix['25b:14']['text'],s7,s6)
sq=q('praise.q','25b:15','ולשמואל הקטן שבחו של צבור היכי דמי','For Shmuel HaKatan, what would constitute praise of the public?')
s8=c('praise.wind','25b:15','אמר משיב הרוח ונשב זיקא','The answer illustrates saying He makes the wind blow and wind immediately blowing.',conditions=['praise according to Shmuel HaKatan'],status='Illustrative criterion, not asserted new historical episode')
s9=c('praise.rain','25b:15','אמר מוריד הגשם ואתא מיטרא','It likewise illustrates saying He brings down rain and rain arriving.',conditions=['praise according to Shmuel HaKatan'],status='Illustrative criterion, not asserted new historical episode')
edge('praise.wind.answer','25b:15',ix['25b:15']['text'],s8,sq,'answer');edge('praise.rain.answer','25b:15',ix['25b:15']['text'],s9,sq,'answer')

add('lod.lemma','utterances','25b:16',dict(textual_voice='quoted mishnah lemma',discourse_role='citation',composition='atomic'),"מעשה וגזרו תענית בלוד כו':")
hq=q('hallel.first.q','25b:16','ונימא הלל מעיקרא','Why not say Hallel first?')
h=c('hallel.full','25b:16','אביי ורבא דאמרי תרווייהו לפי שאין אומרים הלל','Abaye and Rava jointly explain that Hallel is said only with a satisfied soul and full belly.',voice='Abaye and Rava jointly',conditions=['ordinary order after ending the fast']);multi(h,['25b:16','26a:1']);row(h+'.a')['content'].update(surface='אביי ורבא דאמרי תרווייהו',role='collective',candidates=['Abaye','Rava']);row(h+'.p')['content']['holder_candidates']=['Abaye','Rava'];edge('hallel.answer','25b:16',ix['25b:16']['text'],h,hq,'answer')
h2q=q('pappa.exception.q','26a:1','איני והא רב פפא איקלע לבי כנישתא דאבי גובר וגזר תענית וירדו להם גשמים עד חצות ואמר הלל ואחר כך אכלו ושתו','Does Rav Pappa’s saying Hallel before eating after the rain not contradict this order?')
h2=n('pappa.narrative','26a:1','רב פפא איקלע לבי כנישתא דאבי גובר וגזר תענית וירדו להם גשמים עד חצות ואמר הלל ואחר כך אכלו ושתו','Rav Pappa visits the synagogue of Abi Govar, decrees a fast, and after rain by noon says Hallel before the people eat and drink.',composition='composite');edge('pappa.objection','26a:1',ix['26a:1']['text'],h2,h,'objection')
h3=c('mehoza.exception','26a:1','שאני בני מחוזא דשכיחי בהו שכרות','The answer distinguishes the people of Mehoza, among whom drunkenness is common.',conditions=['people of Mehoza'],unc=['Local exception retained; no universal reversal of Hallel order.']);edge('mehoza.answer','26a:1',ix['26a:1']['text'],h3,h2q,'answer');edge('mehoza.qualifies','26a:1',ix['26a:1']['text'],h3,h,'qualification')
add('colophon','utterances','26a:2',dict(textual_voice='chapter colophon',discourse_role='chapter boundary',composition='atomic'),origin='literal',unc=['Printed completion formula is retained as textual paratext, not a halakhic proposition.'])

# New mishnah, with explicitly selected downstream qualifications; no context coverage.
m=c('four.blessings','26a:3',ix['26a:3']['text'],'The Mishnah states priestly blessing at the four named prayers in the three occasions: fasts, maamadot and Yom Kippur.',voice='anonymous Mishnah',composition='composite',conditions=['listed occasions; service-specific scope clarified in26b7'],unc=['Literal wording is not a rule that every fast or maamad has musaf: the downstream Gemara reconstructs it. Later attribution and ruling are recorded separately.'])
mq=q('offering.presence.q','26a:4','וכי היאך קרבנו של אדם קרב והוא אינו עומד על גביו','How can a person’s offering be offered while the person is not standing over it?')
mv=scripture('offering.command','26a:4','לפי שנאמר (במדבר כח, ב) צו את בני ישראל את קרבני לחמי','The command to Israel concerning My offering, My food is cited.');edge('offering.basis','26a:4',ix['26a:4']['text'],mv,mq)
mw=c('watches24','26a:5','התקינו נביאים הראשונים עשרים וארבעה משמרות','The early prophets instituted twenty-four watches.',voice='anonymous Mishnah',unc=['Mishnah summary; later historical watch-count traditions are not silently collapsed into a single chronology.'])
ms=c('maamad.members','26a:5','על כל משמר ומשמר היה מעמד בירושלים של כהנים של לוים ושל ישראלים','Each watch had a maamad in Jerusalem comprising priests, Levites and Israelites.',voice='anonymous Mishnah',conditions=['each watch'],composition='composite');edge('maamad.answer','26a:5',ix['26a:5']['text'],ms,mq,'answer')
m1=c('watch.ascends','26a:6','הגיע זמן המשמר לעלות כהנים ולוים עולים לירושלים','When its watch’s time arrives, priests and Levites ascend to Jerusalem.',voice='anonymous Mishnah',conditions=['watch’s assigned time'])
m2=c('israel.reads','26a:6','וישראל שבאותו משמר מתכנסין לעריהן וקוראין במעשה בראשית','Israelites of that watch assemble in their towns and read the account of Creation.',voice='anonymous Mishnah',conditions=['Israelites of the watch'],composition='composite')
m3=c('fast.days','26a:6','ואנשי המעמד היו מתענין ארבעה ימים בשבוע מיום ב\' ועד יום חמישי','The parenthetical passage says maamad members fast four days, Monday through Thursday.',voice='parenthetical Mishnah text',conditions=['maamad members'],unc=['Parenthetical source formatting preserved.'])
m4=c('no.friday','26a:6','ולא היו מתענין ערב שבת מפני כבוד השבת','They do not fast on Friday because of Sabbath honor.',voice='parenthetical Mishnah text',conditions=['Friday'])
m5=c('no.sunday','26a:6','ולא באחד בשבת כדי שלא יצאו ממנוחה ועונג ליגיעה ותענית וימותו','They do not fast Sunday, lest transition from rest and pleasure to toil and fasting cause death.',voice='parenthetical Mishnah text',conditions=['Sunday'],unc=['This stated reason is preserved; later discussion offers multiple named explanations, not a single silently substituted cause.'])
readings=[('first','ביום הראשון בראשית ויהי רקיע','Sunday','Bereshit and Yehi raqia'),('second','בשני יהי רקיע ויקוו המים','Monday','Yehi raqia and Yiqavu hamayim'),('third','בשלישי יקוו המים ויהי מאורות','Tuesday','Yiqavu hamayim and Yehi meorot'),('fourth','ברביעי יהי מאורות וישרצו המים','Wednesday','Yehi meorot and Yishretzu hamayim'),('fifth','בחמישי ישרצו המים ותוצא הארץ','Thursday','Yishretzu hamayim and Totze haaretz'),('sixth','בששי ותוצא הארץ ויכלו השמים','Friday','Totze haaretz and Vayekhulu hashamayim')]
for key,quote,day,parts in readings:c('reading.'+key,'26a:7',quote,'On '+day+' the passages are '+parts+'.',voice='anonymous Mishnah',conditions=[day],composition='composite',unc=['Passage incipits, not reconstructed full biblical passages.'])

# Context records are selected only to keep core wording from becoming an unqualified ruling.
cq=q('context.musaf.q','26b:7','תעניות ומעמדות מי איכא מוסף','Do fasts and maamadot have musaf?')
cr=c('context.reconstruction','26b:7','חסורי מיחסרא והכי קתני בשלשה פרקים כהנים נושאין את כפיהן כל זמן שמתפללין ויש מהן ארבעה פעמים ביום שחרית ומוסף מנחה ונעילת שערים ואלו הן שלשה פרקים תעניות ומעמדות ויום הכפורים','The Gemara reconstructs the Mishnah: on the three occasions they bless whenever they pray; some of these occasions have four prayers.',composition='composite',status='Explicit חסורי מיחסרא reconstruction; not alteration of original Mishnah text');edge('context.reconstructs','26b:7',ix['26b:7']['text'],cr,m,'correction');edge('context.musaf.answer','26b:7',ix['26b:7']['text'],cr,cq,'answer')
ca=c('context.meir.attribution','26b:8','א"ר נחמן אמר רבה בר אבוה זו דברי רבי מאיר','Rav Nachman reports Rabbah bar Avuha identifying this teaching as Meir’s.','Rabbah bar Avuha',unc=['Speaker/transmitter Rav Nachman is separate from identifying authority Rabbah bar Avuha and original teaching-holder Meir.']);row(ca+'.a')['content'].update(transmission_chain=['Rav Nachman','Rabbah bar Avuha']);attr('context.nachman.transmitter','26b:8',ca,'Rav Nachman','א"ר נחמן אמר רבה בר אבוה זו דברי רבי מאיר','transmitter',['Rav Nachman','Rabbah bar Avuha']);attr('context.meir.holder','26b:8',m,'Rabbi Meir','זו דברי רבי מאיר','position_holder');edge('context.attrib.qualifies','26b:8',ix['26b:8']['text'],ca,m,'qualification')
cy=c('context.yosi','26b:9','רבי יוסי אומר נעילה יש בה נשיאת כפים מנחה אין בה נשיאת כפים','Yosi permits priestly blessing at Neila but not Mincha.','Rabbi Yosi',conditions=['Neila versus Mincha'],composition='composite')
cl=c('context.local.ruling','26b:15','ורב נחמן אמר הלכה כרבי יוסי והלכה כרבי יוסי','Rav Nachman rules like Yosi, and the anonymous conclusion also states the law follows Yosi.','Rav Nachman',composition='composite',status='Named ruling plus explicit anonymous local conclusion; not agreement inferred from proximity');attr('context.anonymous.ruling','26b:15',cl,None,'והלכה כרבי יוסי');edge('context.ruling','26b:15',ix['26b:15']['text'],cl,cy,'support');edge('context.core.limit','26b:15',ix['26b:15']['text'],cl,m,'qualification')
ce=c('context.late.mincha','26b:15','כיון דבסמוך לשקיעת החמה קא פרשי כתפלת נעילה דמיא','The later practice of blessing at fast-day Mincha is explained by its proximity to sunset, resembling Neila.',conditions=['fast-day Mincha near sunset']);edge('context.practice.qualifies','26b:15',ix['26b:15']['text'],ce,cy,'qualification')
for key,ref,quote,prop,who in [('sunday.yohanan','27b:8','אמר ר\' יוחנן מפני הנוצרים','Yohanan explains Sunday non-fasting by reference to the Christians.','Rabbi Yohanan'),('sunday.creation','27b:8','ר\' שמואל בר נחמני אמר מפני שהוא שלישי ליצירה','Shmuel bar Nahmani explains it as the third day of creation.','Rabbi Shmuel bar Nahmani'),('sunday.soul','27b:9','ריש לקיש אמר מפני נשמה יתירה','Resh Lakish explains it by the additional soul.','Resh Lakish')]:
 z=c('context.'+key,ref,quote,prop,who,conditions=['Sunday non-fasting']);edge('context.'+key+'.scope',ref,quote,z,m5,'qualification',explicitness='editorial_reconstruction')

core=[x['ref'].removeprefix('Taanit ') for x in r.read(OUT/'AUTHORIZATION_017.json')['core_coordinates']]
groups=[('eliezer13',['25b:4'],'closed'),('akiva',['25b:5'],'closed'),('depth',['25b:6','25b:7'],'closed'),('deeps',['25b:8','25b:9'],'closed'),('timing',['25b:10','25b:11'],'closed'),('narratives',['25b:12','25b:13','25b:14','25b:15'],'closed'),('hallel',['25b:16','26a:1'],'closed'),('colophon',['26a:2'],'closed'),('mishnah',['26a:3','26a:4','26a:5','26a:6','26a:7'],'open_right')]
for key,refs,boundary in groups:
 z=add('structure.'+key,'structure',refs[0],dict(title=key+' source unit',primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference');row(z)['evidence']=[ev(x) for x in refs]
 if boundary!='closed':P['open_tails'].append(z)
notes={'25b:4':'Thirteen failed fasts, departure, rhetorical grave warning, tears and rain; no invented verbal response.','25b:5':'Separate petitions and narrator outcomes; heavenly non-ranking/forbearance distinction, no invented murmuring content.','25b:6':'Explicit threshold question;Meir measure and three separate soil-dependent Sages thresholds.','25b:7':'Three-vs-two handbreadth objection and worked/unworked distinction; numeric mapping not assigned by order.','25b:8':'Elazar water-libation imagery and Psalm basis, not physical certification.','25b:9':'Rabbah testimony, Ridya imagery and two different directives, abbreviated Scripture retained.','25b:10':'Quoted lemma and four sunrise/noon conditional rulings with distinct Meir/Yehuda holders.','25b:11':'Two Yosi nine-hour branches, Ahab argument and quoted verse.','25b:12':'Yehuda Nesia intended completion corrected by Ami; distinct early Shmuel HaKatan event and public supposition.','25b:13':'Early servant/master parable answers public interpretation; illustrative not historical.','25b:14':'Late event, public supposition, explicit denial and different delayed-gift parable.','25b:15':'Explicit praise criterion question and immediate wind/rain illustrations.','25b:16':'Lemma, Hallel-order question and jointly attributed Abaye/Rava answer continuing26a1.','26a:1':'Completion of answer; Rav Pappa narrative objection; Mehoza drunkenness exception.','26a:2':'Only chapter colophon/markup: no doctrinal claim, named authority, question, position or argument edge warranted.','26a:3':'Mishnah occasion/prayer inventory; downstream reconstruction and Yosi local ruling qualify literal breadth.','26a:4':'Quoted offering command and explicit attendance question; institution follows.','26a:5':'Twenty-four watches and three constituent groups; no conflated later historical timeline.','26a:6':'Priest/Levite ascent, Israelite assembly/readings, parenthetical weekday fasts and Friday/Sunday exceptions/reasons; later named reasons separate.','26a:7':'Six day/paired-passage assignments retained as separate conditional claims; reading mechanics continue outside core.'}
for ref in core:
 for layer in r.LAYERS:
  ids=[x['id'] for x in P['records'] if x['layer']==layer and any(e['segment_id']==ix[ref]['id'] for e in x['evidence'])]
  rationale=('Source-based omission reread: ' if layer=='reconciliation' else '')+notes[ref]
  if not ids:rationale+=' After source pass, no distinct '+layer+' record is warranted; this zero is not an unperformed pass.'
  P['coverage'].append(dict(segment_id=ix[ref]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
assert len(P['coverage'])==160
for x in P['records']:
 if x['layer']=='questions' and x['content']['answer_set_status']=='partial':x['uncertainty'].append('Represented local answers only; no exhaustive or mutually comparable choice-set eligibility inferred.')
state=r.validate_apply(base,P,ss,j)
assert set(r.report(state,ss)['completed_by_layer'].values())=={741}
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
if '--verify-only' in sys.argv:
 assert (OUT/'proposal.json').read_bytes()==r.encoded(P)
 print(json.dumps(dict(status='PASS',records=len(P['records']),core_cells=160,canonical_unchanged=True)))
else:
 r.immutable(OUT/'proposal.json',r.encoded(P))
 state['proposals']=base['proposals']+[r.sha(r.encoded(P))]
 r.immutable(OUT/'detached_snapshot.json',r.encoded(state))
 r.immutable(OUT/'FREEZE.json',r.encoded(dict(status='DETACHED_NATIVE_VALIDATION_PASS_NOT_PROMOTED',base_snapshot_sha256=BASE,proposal_sha256=r.sha(r.encoded(P)),detached_snapshot_sha256=r.sha(r.encoded(state)),author_sha256=r.sha(Path(__file__).read_bytes()),core_refs=core,core_cells=160,new_records=len(P['records']),projected_coverage=741,canonical_coverage=721,canonical_unchanged=True,open_tails=P['open_tails'],context_coverage=0,context_note='Selected downstream qualifications only; displayed context not a full semantic pass.',context_displayed=['25b:1–3','26a:8–14','26b:1–17','27a:1–12','27b:1–15','28a:1–3'],independent_review='pending',ml_eligible=False)))
 print('FROZEN',len(P['records']),r.sha(r.encoded(P)))
