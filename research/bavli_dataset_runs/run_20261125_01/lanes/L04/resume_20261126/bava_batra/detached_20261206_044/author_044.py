"""BB044 bounded source-authored continuation; no canonical mutation."""
from helper_044 import *

def inferred(*ids):
 for x in rows:
  if x['id'] in ids or any(x['id'].startswith(z.rsplit('.',1)[0]+'.') for z in ids):
   x['origin']='editorial_inference'
   x['uncertainty'].append('Attribution or interpretive connection inferred from local dialogue; not explicitly named direct speech.')

def proof(key,ref,quote,text,target):
 z=c(key,ref,quote,text,scope='Anonymous presentation of scriptural proof; not automatically a direct utterance of the preceding named authority')
 e(key+'_supports',z,target,'support',ref,quote)
 return z

structure('parable_end',['15a:16'],'Continuation and last name/place objection in Job-parable dialogue','open_left')
e('parable_continuation','bb.d042.jobparable','bb.d044.parable_end','continuation','15a:16',editorial=True)
structure('chronology',['15a:17','15b:1','15b:2','15b:3','15b:4','15b:5','15b:6','15b:7','15b:8'],'Job chronology and Israelite/gentile status alternatives','open_left')
e('chronology_continuation','bb.d042.jobdate','bb.d044.chronology','continuation','15a:17',editorial=True)
structure('generation',['15b:9','15b:10'],'Job generation and the generation judging its judges')
structure('sheba',['15b:11'],'Interpretation of מלכת שבא as kingdom of Sheba')
structure('trial',['15b:12','15b:13','15b:14','15b:15','15b:16','15b:17','16a:1'],'First Job trial narrative and interpretations of prior blessings','open_right')
#15a:16 semantic rows already exist as context in43; reuse without duplicating occurrence.
#An explicit answer edge completes the local question/parable relation.
e('lamb_answer','bb.d042.lamb_parable.c','bb.d042.lamb_counterq.q','answer','15a:16','אלא משל בעלמא הכא נמי משל בעלמא')

ret=c('returnee','15a:17','איוב מעולי גולה היה','Job was among those ascending from exile.','רבי יוחנן ורבי אלעזר','רבי יוחנן ורבי אלעזר',[ev('15a:17','רבי יוחנן ורבי אלעזר דאמרי תרוייהו')],role='collective',scope='Joint amoraic chronology claim, challenged by following traditions')
academy=c('academy','15a:17','ובית מדרשו בטבריא היה','Job’s study house was in Tiberias.','רבי יוחנן ורבי אלעזר','רבי יוחנן ורבי אלעזר',[ev('15a:17','רבי יוחנן ורבי אלעזר דאמרי תרוייהו')],role='collective',scope='Joint report, distinct from the date claim')
for x in rows:
 if x['id'] in ['bb.d044.returnee.a','bb.d044.academy.a']:x['content']['candidates']=['רבי יוחנן','רבי אלעזר (amoraic joint report)']
 if x['id'] in ['bb.d044.returnee.p','bb.d044.academy.p']:x['content']['holder_candidates']=['רבי יוחנן','רבי אלעזר (amoraic joint report)']
lifespan=c('lifespan','15a:17','ימי שנותיו של איוב משעה שנכנסו ישראל למצרים ועד שיצאו','Job’s lifespan is stated as from Israel’s entry into Egypt until its departure.',scope='Anonymous cited tradition in objection; duration reformulation follows15b:1')
lq=q('lifespan_q','15a:17','מיתיבי ימי שנותיו של איוב משעה שנכנסו ישראל למצרים ועד שיצאו','How can the returnee chronology stand against the lifespan tradition?')
e('lifespan_objection',lq,ret,'objection','15a:17','מיתיבי ימי שנותיו של איוב משעה שנכנסו ישראל למצרים ועד שיצאו')
e('lifespan_basis',lifespan,lq,'quotation','15a:17',editorial=True)
duration=c('duration','15b:1','אימא כמשעה שנכנסו ישראל למצרים ועד [שעה] שיצאו','Read the lifespan as equal in duration to the interval from entry into Egypt to departure.',scope='Anonymous proposed comparative reading; no precise number of years supplied',question=lq,mode='reconciled')
e('duration_answer',duration,lq,'answer','15b:1');e('duration_qualifies',duration,lifespan,'qualification','15b:1')
seven=c('seven','15b:2','שבעה נביאים נתנבאו לאומות העולם ואלו הן בלעם ואביו ואיוב אליפז התימני ובלדד השוחי וצופר הנעמתי ואליהוא בן ברכאל הבוזי','Seven prophets prophesied to the nations: Balaam, his father, Job, Eliphaz the Temanite, Bildad the Shuhite, Zophar the Naamathite, Elihu son of Barachel the Buzite.',scope='Anonymous cited list; addressees of prophecy not identical to prophets’ ethnicity',composite=True)
sevenq=q('seven_q','15b:2','מיתיבי שבעה נביאים נתנבאו לאומות העולם','Does Job’s inclusion among prophets to the nations challenge the Israelite implication of the returnee claim?')
e('seven_objection',sevenq,ret,'objection','15b:2','מיתיבי שבעה נביאים נתנבאו לאומות העולם');e('seven_basis',seven,sevenq,'quotation','15b:2',editorial=True)
eliq=q('elihu_q','15b:2','וליטעמיך אליהוא בן ברכאל לאו מישראל הוה','By your reasoning, was Elihu son of Barachel not an Israelite?')
elip=c('elihu_ram','15b:2','והא כתיב ממשפחת רם','The verse describes Elihu as from the family of Ram.',scope='Anonymous lineage evidence for Elihu’s Israelite identity; no extra genealogy supplied')
e('elihu_counter',eliq,sevenq,'objection','15b:2','וליטעמיך אליהוא בן ברכאל לאו מישראל הוה');e('ram_support',elip,eliq,'support','15b:2','והא כתיב ממשפחת רם')
eli=c('elihu_nations','15b:3','אלא אינבוי אינבי לאומות העולם','Rather, Elihu prophesied to the nations.',scope='Anonymous response concerning preceding Elihu, not a statement that he was gentile',question=eliq)
jobn=c('job_nations','15b:3','ה"נ איוב אינבוי אינבי [לאומות העולם]','Likewise Job prophesied to the nations.',scope='Analogy preserves possible Israelite identity and explains inclusion in list',question=sevenq)
allq=q('allprophets_q','15b:3','אטו כולהו נביאי מי לא אינבוי לאומות העולם','Did not all the prophets also prophesy to the nations?')
isr=c('main_israel','15b:3','התם עיקר נביאותייהו לישראל','For the other prophets the principal prophecy was to Israel.',scope='Anonymous response distinguishing principal audience',question=allq)
nat=c('main_nations','15b:3','הכא עיקר נביאותייהו לאומות העולם','For the seven listed prophets the principal prophecy was to the nations.',scope='Anonymous distinction of principal audience, not ethnic origin',question=allq)
e('elihu_answer',eli,eliq,'answer','15b:3','אלא אינבוי אינבי לאומות העולם');e('job_answer',jobn,sevenq,'answer','15b:3','ה"נ איוב אינבוי אינבי [לאומות העולם]');e('job_analogy',jobn,eli,'analogy','15b:3','ה"נ איוב אינבוי אינבי [לאומות העולם]');e('all_objection',allq,jobn,'objection','15b:3','אטו כולהו נביאי מי לא אינבוי לאומות העולם');e('isr_answer',isr,allq,'answer','15b:3','התם עיקר נביאותייהו לישראל');e('nat_answer',nat,allq,'answer','15b:3','הכא עיקר נביאותייהו לאומות העולם');e('audience_distinction',nat,isr,'distinction','15b:3')
gent=c('gentile_pious','15b:4','חסיד היה באומות העולם ואיוב שמו','A pious man among the nations was named Job.',scope='Anonymous cited tradition, explicitly challenged against Israelite chronology; not final consensus')
purpose=c('job_rewardpurpose','15b:4','ולא בא לעולם אלא כדי לקבל שכרו','He came into the world only to receive his reward.',scope='Purpose attributed by the cited aggadic tradition')
suffer=c('job_suffering','15b:4','הביא הקב"ה עליו יסורין','God brought suffering upon him.',scope='Narrative sequence within cited tradition')
blaspheme=c('job_blaspheme','15b:4','התחיל מחרף ומגדף','He began to revile and blaspheme.',scope='Cited tradition’s response to suffering; not a free-standing endorsement',composite=True)
double=c('job_double','15b:4','כפל לו הקב"ה שכרו בעוה"ז [כדי] לטרדו מן העולם הבא','God doubled his reward in this world in order to expel him from the world to come.',scope='Cited aggadic explanation, including bracketed purpose marker; not universally endorsed',composite=True)
gq=q('gentile_q','15b:4','מיתיבי חסיד היה באומות העולם ואיוב שמו','How can Israelite Job be maintained against the explicit pious-gentile tradition?')
e('gentile_objection',gq,ret,'objection','15b:4','מיתיבי חסיד היה באומות העולם ואיוב שמו');e('gentile_basis',gent,gq,'quotation','15b:4',editorial=True)
for key,a,b in [('suffering_sequence',suffer,purpose),('blasphemy_sequence',blaspheme,suffer),('double_sequence',double,blaspheme)]:e(key,a,b,'qualification','15b:4',editorial=True)
tann=c('tannaitic_disagreement','15b:5','תנאי היא','The issue depends on differing tannaitic traditions.',scope='Anonymous reconciliation of conflict; later list plus15b:7-8 explains ethnicity implication',question=gq,mode='reconciled')
e('tann_answer',tann,gq,'answer','15b:5','תנאי היא')
judges=c('judges_date','15b:5','איוב בימי שפוט השופטים היה','Job lived in the time of the judging of the judges.','רבי אלעזר (tannaitic baraita)','רבי אלעזר',[ev('15b:5','דתניא רבי אלעזר אומר')],scope='Tannaitic Rabbi Eleazar in baraita; not automatically identical with amora in15a:17')
jv=proof('judges_verse','15b:5','הן אתם כולכם חזיתם ולמה זה הבל תהבלו','Job27:12 asks why all who have seen act vainly.',judges)
jq=q('vanity_generation_q','15b:5','איזה דור שכולו הבל','Which generation is entirely vanity?')
jans=c('vanity_generation','15b:5','הוי אומר זה דורו של שפוט השופטים','It is the generation of the judging of the judges.',scope='Explanatory voice in tannaitic proof; no independently explicit repeated speaker',question=jq)
e('judges_answer',jans,jq,'answer','15b:5','הוי אומר זה דורו של שפוט השופטים');e('judges_date_support',jans,judges,'support','15b:5',editorial=True);e('judges_tann_example',judges,tann,'support','15b:5',editorial=True)
ach=c('ahasuerus_date','15b:6','איוב בימי אחשורוש היה','Job lived in Ahasuerus’ time.','רבי יהושע בן קרחה','רבי יהושע בן קרחה',[ev('15b:6','רבי יהושע בן קרחה אומר')],scope='Tannaitic chronological alternative')
av=proof('daughters_beauty','15b:6','ולא נמצא נשים יפות כבנות איוב בכל הארץ','No women as beautiful as Job’s daughters were found in all the land.',ach)
aq=q('beauty_generation_q','15b:6','איזהו דור שנתבקשו בו נשים יפות','In which generation were beautiful women sought?')
aans=c('beauty_generation','15b:6','הוי אומר זה דורו של אחשורוש','It was Ahasuerus’ generation.',scope='Explanation associated with preceding Rabbi Yehoshua ben Korha opinion; explanatory voice not repeated by name',question=aq)
e('beauty_answer',aans,aq,'answer','15b:6','הוי אומר זה דורו של אחשורוש');e('beauty_date_support',aans,ach,'support','15b:6',editorial=True)
dq=q('david_date_q','15b:6','ואימא בימי דוד','Perhaps Job lived in David’s time?')
dv=proof('david_search','15b:6','דכתיב (מלכים א א, ג) ויבקשו נערה יפה','A beautiful young woman was sought in the David narrative.',dq)
geo=c('geography','15b:6','התם בכל גבול ישראל הכא בכל הארץ','There the search was within Israel’s borders, whereas here it is throughout all the land.',scope='Anonymous geographical distinction answering David alternative; not direct Rabbi Yehoshua speech',question=dq,composite=True)
e('david_objection',dq,ach,'objection','15b:6','ואימא בימי דוד');e('geography_answer',geo,dq,'answer','15b:6','התם בכל גבול ישראל הכא בכל הארץ');e('ahasuerus_alternative',ach,judges,'distinction','15b:6',editorial=True)
sheba=c('sheba_date','15b:7','איוב בימי מלכות שבא היה','Job lived in the time of the kingdom of Sheba.','רבי נתן','רבי נתן',[ev('15b:7','רבי נתן אומר')],scope='Tannaitic dating alternative')
sv=proof('sheba_raid','15b:7','ותפל שבא ותקחם','Sheba fell upon them and took them.',sheba)
chald=c('chaldean_date','15b:7','איוב בימי כשדים היה','Job lived in the time of the Chaldeans.','חכמים','חכמים',[ev('15b:7','וחכמים אומרים')],role='collective',scope='Collective tannaitic dating alternative')
cv=proof('chaldean_raid','15b:7','כשדים שמו שלשה ראשים','The Chaldeans formed three companies.',chald)
jac=c('jacob_date','15b:7','איוב בימי יעקב היה','Job lived in Jacob’s time.','יש אומרים','יש אומרים',[ev('15b:7','ויש אומרים')],role='collective',scope='Unnamed tannaitic alternative; identities unresolved')
dinah=c('dinah_marriage','15b:7','ודינה בת יעקב נשא','Job married Dinah daughter of Jacob.','יש אומרים','יש אומרים',[ev('15b:7','ויש אומרים')],role='collective',scope='Same anonymous opinion; not narrator consensus')
nv=proof('nevalot_comparison','15b:7','כתיב הכא (איוב ב, י) כדבר אחת הנבלות תדברי וכתיב התם (בראשית לד, ז) כי נבלה עשה בישראל','The argument compares נבלות in Job with נבלה in the Dinah narrative.',dinah)
for key,z in [('sheba',sheba),('chaldeans',chald),('jacob',jac)]:e(key+'_alternative',z,ach,'distinction','15b:7',editorial=True)
e('dinah_jacob_support',dinah,jac,'support','15b:7',editorial=True)
eth=c('all_israel_except','15b:7','וכולהו תנאי סבירא להו דאיוב מישראל הוה לבר מיש אומרים','All the cited tannaim regard Job as an Israelite, except the “some say” opinion.',scope='Anonymous deduction; exception does not assert that some say held Job gentile',conditions=['the cited tannaim with post-Moses dating; exception is Jacob-era opinion'])
e('ethnicity_explains',eth,tann,'support','15b:7','וכולהו תנאי סבירא להו דאיוב מישראל הוה לבר מיש אומרים',editorial=True)
postq=q('postmoses_q','15b:8','דאי ס"ד מאומות העולם הוה בתר דשכיב משה מי שריא שכינה על עובדי כוכבים','If he were of the nations, did the Divine Presence rest on gentiles after Moses died?',conditions=['Job after Moses; Job assumed gentile for reductio'])
mosreq=c('moses_request','15b:8','בקש משה שלא תשרה שכינה על עובדי כוכבים ונתן לו','Moses requested that the Divine Presence not rest upon gentiles, and the request was granted.',scope='Anonymous citation introduced אמר מר; Moses is reported petitioner, not transmitting sage',composite=True)
mv=proof('distinguished_verse','15b:8','ונפלינו אני ועמך','“I and Your people shall be distinguished” is cited for Moses’ granted request.',mosreq)
e('request_basis',mosreq,postq,'support','15b:8','והא אמר מר בקש משה שלא תשרה שכינה על עובדי כוכבים ונתן לו');e('postmoses_support',postq,eth,'support','15b:8',editorial=True);e('jacob_exception',jac,eth,'qualification','15b:8',extra=[ev('15b:7','לבר מיש אומרים')],editorial=True)

immoral=c('immoral_generation','15b:9','דורו של איוב שטוף בזמה היה','Job’s generation was immersed in sexual immorality.','רבי יוחנן','ר יוחנן',[ev('15b:9','א"ר יוחנן')])
vis=proof('vision_comparison','15b:9','שנאמר הן אתם כולכם חזיתם ולמה זה הבל תהבלו וכתיב (שיר השירים ז, א) שובי שובי השולמית שובי שובי ונחזה בך','The proof compares חזיתם in Job with ונחזה in Song of Songs.',immoral)
propq=q('prophecy_q','15b:9','אימא בנבואה','Perhaps the seeing refers to prophecy?')
pv=proof('isaiah_vision','15b:9','חזון ישעיהו בן אמוץ','The vision of Isaiah son of Amoz provides an alternative prophetic meaning.',propq)
vanq=q('vanity_phrase_q','15b:9','א"כ למה זה הבל תהבלו למה לי','If so, why is “why do you act vainly” needed?')
e('prophecy_objection',propq,immoral,'objection','15b:9','אימא בנבואה');e('vanity_counter',vanq,propq,'objection','15b:9','א"כ למה זה הבל תהבלו למה לי');e('vanity_defense',vanq,immoral,'support','15b:9',editorial=True)
judq=q('judging_q','15b:10','מאי דכתיב (רות א, א) ויהי בימי שפוט השופטים','What does “in the days of the judging of the judges” mean?','רבי יוחנן','ר יוחנן',[ev('15b:10','וא"ר יוחנן')])
judgen=c('judging_generation','15b:10','דור ששופט את שופטיו','The generation judged its own judges.','רבי יוחנן','ר יוחנן',[ev('15b:10','וא"ר יוחנן')],question=judq)
e('judging_answer',judgen,judq,'answer','15b:10','דור ששופט את שופטיו')
# Anonymous illustrative dialogue within Rabbi Yohanan exposition, not named historical speaker records.
for key,quote,txt in [('splinter','אומר לו טול קיסם מבין (עיניך)','One tells another to remove a splinter from his eyes.'),('beam','אומר לו טול קורה מבין עיניך','The reply tells him to remove a beam from his eyes.'),('silver','כספך היה לסיגים','One rebukes with the verse “your silver has become dross.”'),('wine','סבאך מהול במים','The retort is “your wine is diluted with water.”')]:
 z=c('rebuke_'+key,'15b:10',quote,txt,scope='Illustrative embedded dialogue in Rabbi Yohanan exposition; speakers not separately named',holder=[])
 e('example_'+key,z,judgen,'support','15b:10',quote,editorial=True)
e('beam_counter','bb.d044.rebuke_beam.c','bb.d044.rebuke_splinter.c','objection','15b:10','אומר לו טול קורה מבין עיניך',editorial=True);e('wine_counter','bb.d044.rebuke_wine.c','bb.d044.rebuke_silver.c','objection','15b:10','סבאך מהול במים',editorial=True)
wrong=c('sheba_notwoman','15b:11','כל האומר מלכת שבא אשה היתה אינו אלא טועה','Anyone who says מלכת שבא was a woman is mistaken.','רבי יונתן','ר יונתן',[ev('15b:11','א"ר שמואל בר נחמני א"ר יונתן')],scope='Rabbi Yonatan interpretation transmitted by Rabbi Shmuel bar Nahmani; not an independent historical verification')
attr('sheba_transmitter','bb.d044.sheba_notwoman.u','ר שמואל בר נחמני',['רבי שמואל בר נחמני'],'transmitter',[ev('15b:11','א"ר שמואל בר נחמני א"ר יונתן')],chain=['רבי שמואל בר נחמני','רבי יונתן'])
sq=q('sheba_meaning_q','15b:11','מאי מלכת שבא','What does מלכת שבא mean?')
kingdom=c('sheba_kingdom','15b:11','מלכותא דשבא','It means the kingdom of Sheba.',scope='Anonymous explanatory continuation of transmitted Rabbi Yonatan interpretation; attribution not independently repeated',question=sq)
e('kingdom_answer',kingdom,sq,'answer','15b:11','מלכותא דשבא');e('kingdom_explains',kingdom,wrong,'support','15b:11',editorial=True)

assembly=c('heavenly_assembly','15b:12',"ויהי היום ויבאו בני האלהים להתיצב על ה' ויבא גם השטן בתוכם",'The heavenly beings come to stand before God, and Satan comes among them.',scope='Quoted Job1:6 narrative; characters are embedded, not Talmudic narrators',composite=True)
where=q('satan_where_q','15b:12','ויאמר ה\' אל השטן מאין תבא','God asks Satan where he comes from.',who='ה׳ (biblical dialogue)',surface="ה'",anchor=[ev('15b:12',"ויאמר ה' אל השטן מאין תבא")])
attr('where_quoted','bb.d044.satan_where_q.u',"ה'",['ה׳'],'quoted_authority',[ev('15b:12',"ויאמר ה' אל השטן מאין תבא")])
roam=c('satan_roam','15b:12','שטתי בכל העולם כולו','Satan reports roaming throughout the world.','השטן (embedded narrative)','השטן',[ev('15b:12',"ויאמר ה' אל השטן מאין תבא ויען השטן")],role='quoted_authority',scope='Anonymous aggadic expansion of Satan’s reply; not an amora’s direct position',question=where)
faith=c('abraham_faithful','15b:12','ולא מצאתי נאמן כעבדך אברהם','Satan says he found none as faithful as God’s servant Abraham.','השטן (embedded narrative)','השטן',[ev('15b:12',"ויאמר ה' אל השטן מאין תבא ויען השטן")],role='quoted_authority',scope='Embedded Satan speech in anonymous exposition')
land=c('abraham_land','15b:12','קום התהלך בארץ לארכה ולרחבה כי לך אתננה','God told Abraham to walk the land because it would be given to him.','ה׳ (quoted within Satan speech)',"שאמרת לו",[ev('15b:12','שאמרת לו')],role='quoted_authority',scope='Genesis13:17 embedded in Satan’s retelling; land promise not a Talmudic property ruling')
burial=c('abraham_burial','15b:12','בשעה שלא מצא מקום לקבור את שרה [עד שקנה בד\' מאות שקל כסף] לא הרהר אחר מדותיך','When Abraham lacked a burial place for Sarah until buying it for four hundred silver shekels, he did not question God’s ways.','השטן (embedded narrative)','השטן',[ev('15b:12',"ויאמר ה' אל השטן מאין תבא ויען השטן")],role='quoted_authority',scope='Anonymous aggadic expansion with bracketed purchase detail retained',composite=True)
e('roam_answer',roam,where,'answer','15b:12','אמר לפניו רבש"ע שטתי בכל העולם כולו');e('faith_answer',faith,where,'answer','15b:12','ולא מצאתי נאמן כעבדך אברהם',editorial=True);e('burial_faith',burial,faith,'support','15b:12','ואפילו הכי בשעה שלא מצא מקום לקבור את שרה [עד שקנה בד\' מאות שקל כסף] לא הרהר אחר מדותיך');e('land_burial_contrast',burial,land,'distinction','15b:12',editorial=True)
jobattention=q('job_attention_q','15b:13','השמת לבך אל עבדי איוב','Have you paid attention to my servant Job?','ה׳ (biblical dialogue)',"ה'",[ev('15b:13',"ויאמר ה' אל השטן")],status='none')
unique=c('job_unique','15b:13','כי אין כמוהו בארץ','There is none like Job in the land.','ה׳ (biblical dialogue)',"ה'",[ev('15b:13',"ויאמר ה' אל השטן")],role='quoted_authority',scope='Quoted divine commendation in Job narrative')
greater=c('job_greaterwords','15b:13','גדול הנאמר באיוב יותר ממה שנאמר באברהם','What is said about Job exceeds what is said about Abraham.','רבי יוחנן','ר יוחנן',[ev('15b:13','א"ר יוחנן')],scope='Comparison of scriptural wording, not blanket ranking of persons in every respect')
abv=proof('abraham_praise','15b:13','כי עתה ידעתי כי ירא אלהים אתה','Abraham is described as fearing God.',greater)
jbv=proof('job_praise','15b:13','איש תם וישר ירא אלהים [וסר מרע]','Job is described as blameless, upright, fearing God and turning from evil.',greater)
e('praise_comparison',jbv,abv,'distinction','15b:13',editorial=True)
avq=q('avoidevil_q','15b:14','מאי וסר מרע','What is meant by turning from evil?')
generous=c('job_generous','15b:14','איוב וותרן בממונו היה','Job was yielding with his own money.','רבי אבא בר שמואל','ר אבא בר שמואל',[ev('15b:14','א"ר אבא בר שמואל')],question=avq)
half=c('halfcoin','15b:14','מנהגו של עולם נותן חצי פרוטה לחנוני','The usual practice described concerns giving a half perutah to a shopkeeper.',scope='Compressed source wording retained without specifying a disputed commercial mechanism')
waive=c('job_waive','15b:14','איוב ויתרה משלו','Job gave up the amount from his own money.',scope='Illustration of generosity; precise half-perutah mechanism not expanded')
e('generosity_answer',generous,avq,'answer','15b:14','איוב וותרן בממונו היה');e('waive_support',waive,generous,'support','15b:14','איוב ויתרה משלו');e('waive_contrast',waive,half,'distinction','15b:14',editorial=True)
freeq=q('job_free_q','15b:15','החנם ירא איוב אלהים','Does Job fear God for nothing?','השטן','השטן',[ev('15b:15',"ויען השטן את ה' ויאמר")],status='none')
protect=c('job_protected','15b:15','הלא אתה סכת בעדו ובעד ביתו','You have hedged him and his household about.','השטן','השטן',[ev('15b:15',"ויען השטן את ה' ויאמר")],role='quoted_authority',scope='Satan’s rhetorical claim; grounds for testing, not a maintained amoraic position')
blq=q('blessedwork_q','15b:15','מאי מעשה ידיו ברכת','What does blessing the work of his hands mean?')
coin=c('coin_blessing','15b:15','כל הנוטל פרוטה מאיוב מתברך','Anyone receiving a perutah from Job is blessed.','רבי שמואל בר רב יצחק','ר שמואל בר רב יצחק',[ev('15b:15','א"ר שמואל בר רב יצחק')],question=blq,conditions=['receiving a perutah from Job'])
e('protection_basis',protect,freeq,'support','15b:15','הלא אתה סכת בעדו ובעד ביתו',editorial=True);e('coin_answer',coin,blq,'answer','15b:15','כל הנוטל פרוטה מאיוב מתברך')
stockq=q('stock_q','15b:16','מאי (איוב א, י) ומקנהו פרץ בארץ','What does his livestock breaking forth in the land mean?')
breaklaw=c('stock_break','15b:16','מקנהו של איוב פרצו גדרו של עולם','Job’s livestock broke the normal boundaries of the world.','רבי יוסי בר חנינא','ר יוסי בר חנינא',[ev('15b:16','א"ר יוסי בר חנינא')],question=stockq)
wolves=c('wolves_normal','15b:16','מנהגו של עולם זאבים הורגים העזים','Ordinarily wolves kill goats.',scope='Explanatory continuation of Rabbi Yose bar Hanina’s interpretation, not a new named statement')
goats=c('goats_reverse','15b:16','מקנהו של איוב עזים הורגים את הזאבים','Among Job’s livestock the goats killed the wolves.',scope='Aggadic reversal of ordinary pattern in interpretation')
e('stock_answer',breaklaw,stockq,'answer','15b:16','מקנהו של איוב פרצו גדרו של עולם');e('goats_support',goats,breaklaw,'support','15b:16','מקנהו של איוב עזים הורגים את הזאבים');e('goats_contrast',goats,wolves,'distinction','15b:16',editorial=True)
test=c('satan_test','15b:17','ואולם שלח נא ידך וגע בכל אשר לו אם לא על פניך יברכך','Satan asks that Job’s possessions be touched, predicting “יברכך” to God’s face.',who='השטן (continued biblical dialogue)',surface='השטן',anchor=[ev('15b:15',"ויען השטן את ה' ויאמר")],role='quoted_authority',mode='conditional',conditions=['if God touches all Job possesses'],scope='Continuation of Satan speech; יברכך is preserved as source euphemism, commonly understood as curse, not a blessing prediction',composite=True)
permit=c('trial_permission','15b:17','הנה כל אשר לו בידך רק אליו אל תשלח ידך','God places all Job’s possessions in Satan’s power but forbids touching Job himself.','ה׳ (biblical dialogue)',"ה'",[ev('15b:17',"ויאמר ה' אל השטן")],role='quoted_authority',conditions=['possessions only; do not touch Job himself'],scope='First trial limit, not later16a:7 permission concerning body',composite=True)
feast=c('children_feast','15b:17','ויהי היום ובניו ובנותיו אוכלים ושותים יין בבית אחיהם הבכור','Job’s sons and daughters eat and drink wine at their eldest brother’s house.',scope='Quoted narrative before calamities, not a moral judgment',composite=True)
msg=c('messenger','15b:17','ומלאך בא אל איוב ויאמר הבקר היו חורשות','A messenger reports to Job that the cattle were plowing.',scope='Quoted report; מלאך rendered messenger in narrative, no extra angel identity')
plowq=q('plowing_q','15b:17','מאי הבקר היו חורשות והאתונות רועות על ידיהם','What does cattle plowing with donkeys grazing beside them teach?')
#One claim/utterance spans the source boundary: do not give16a:1 an invented independent speaker.
world=c('world_to_come','15b:17','מלמד שהטעימו הקב"ה לאיוב','God gave Job a taste of the world to come.','רבי יוחנן','ר יוחנן',[ev('15b:17','א"ר יוחנן')],scope='Statement completes at16a:1; no expansion of mechanism beyond this wording',question=plowq)
for x in rows:
 if x['id'].startswith('bb.d044.world_to_come.'):
  x['evidence'].append(ev('16a:1'))
e('world_answer',world,plowq,'answer','15b:17','מלמד שהטעימו הקב"ה לאיוב',extra=[ev('16a:1')]);e('permission_answer',permit,test,'answer','15b:17','הנה כל אשר לו בידך רק אליו אל תשלח ידך');e('messenger_question',msg,plowq,'quotation','15b:17','ומלאך בא אל איוב ויאמר הבקר היו חורשות',editorial=True)
#Embedded biblical question voices are quoted authorities, not historical rabbinic speakers.
for x in rows:
 if x['id'] in ['bb.d044.satan_where_q.a','bb.d044.job_attention_q.a','bb.d044.job_free_q.a']:x['content']['role']='quoted_authority'
notes.update({
'15a:16':'Re-read entire lamb analogy and name/place counterquestion with15a:15. Reuse active042/043 context records and preserve F04 inferred dialogue/unnamed identity qualifications. Add explicit answer relation; no duplicate occurrence or consensus inferred. Primary continuation marks open left.',
'15a:17':'Reread joint Rabbi Yohanan/Rabbi Eleazar returnee and Tiberias claims separately, lifespan tradition and objection. Collective names not name-order assignment. Amoraic context distinct from tannaitic Eleazar15b:5. Comparative answer follows15b:1.',
'15b:1':'Reread אימא and comparative כמשעה, including bracketed שעה. Answer changes dating to equal duration, without importing number of years. No fresh question or separate chronology consensus.',
'15b:2':'Reread all seven names, objection and Elihu/Ram counterargument. Prophecy audience distinguished from ethnic origin. Father of Balaam remains unnamed; no conflation of Elihu and Job or attribution to a current named amora.',
'15b:3':'Reread Elihu explanation, Job analogy, all-prophets objection and principal-audience distinction. Both sides of distinction retained; no claim that other prophets never address nations.',
'15b:4':'Reread pious gentile premise, purpose, suffering, blasphemy, doubled earthly reward and exclusion from next world. These are one cited tradition challenged in context, not final consensus or later halakha.',
'15b:5':'Reread תנאי היא reconciliation, Rabbi Eleazar date, verse and generation question/answer. Anonymous proof/explanation voice is not promoted to explicitly named direct speech. Chronology alternatives remain partial.',
'15b:6':'Reread Rabbi Yehoshua ben Korha date, beautiful daughters proof, generation question/answer, David alternative and full geographical distinction. Rejected David proposal is a question, not the sage’s maintained view.',
'15b:7':'Reread Rabbi Nathan, sages and some-say opinions, three proof relations, Dinah marriage and anonymous all-except deduction. Exception permits non-Israelite reading but does not assert gentile ethnicity. Anonymous some-say not assigned names.',
'15b:8':'Reread hypothetical gentile/post-Moses question, quoted אמר מר request and grant and ונפלינו proof. Moses is narrated petitioner, not Talmudic transmitter. Proof conditioned on post-Moses date; Jacob-era exception preserved.',
'15b:9':'Reread Rabbi Yohanan immorality claim, Job/Song comparison, prophecy alternative/Isaiah verse and vanity counterquestion. Retain argumentative questions and anonymous proofs; no lexical identity beyond supplied comparison.',
'15b:10':'Reread Ruth question and judging-judges interpretation plus both paired retorts (splinter/beam and silver/wine). Illustrative embedded speakers kept anonymous; no literal historical persons or personal attribution inferred.',
'15b:11':'Reread exact Shmuel bar Nahmani -> Yonatan transmission, woman rejection, meaning question and kingdom answer. Explicit transmitter separately typed; no Rav/Shmuel pair manufactured or external historical adjudication.',
'15b:12':'Reread scriptural assembly, God’s question, Satan’s roaming and Abraham faithfulness account, nested land promise, bracketed400shekel detail and no-questioning response. Embedded speakers distinguished from anonymous Talmud exposition; source narrative not independently verified.',
'15b:13':'Reread divine Job question/commendation and Rabbi Yohanan comparison with both full descriptions. What is said is greater; do not infer unrestricted superiority of Job. Verses carry anonymous presentation and quoted-authority context.',
'15b:14':'Reread וסר מרע question, Rabbi Abba bar Shmuel generosity, usual half-perutah transaction and Job’s concession. No unsupported economic reconstruction; this is not Shmuel himself.',
'15b:15':'Reread Satan’s disinterested-fear challenge and protection premise, blessing question and Rabbi Shmuel bar Rav Yitzhak perutah answer. Blessing condition explicit. Speaker is not amora Shmuel; separate biblical from rabbinic voices.',
'15b:16':'Reread stock lemma/question, Rabbi Yose bar Hanina interpretation and both predator/prey orientations. Ordinary wolves-kill-goats and exceptional goats-kill-wolves not inverted; explanation voice not invented named quote.',
'15b:17':'Reread Satan’s conditional challenge, God’s possessions-only restriction, feast and messenger reports, plowing/grazing question and Rabbi Yohanan answer continuing16a:1. Retain יברכך euphemism qualification.16a:2-13 shows continuing trials rather than reversal of this local blessing exposition.',
'16a:1':'Reread מעין העולם הבא with15b:17 opening and Rabbi Yohanan attribution. Single cross-segment utterance/claim/position, not independent speech.16a:2 starts calamities narrative; broad Job-exegesis tail remains open.'})
zeros.update({
('15b:7','questions'):'This segment lists three tannaitic dates, Dinah marriage, proofs and all-except ethnic deduction. No interrogative; the post-Moses challenge starts15b:8.',
('15b:1','questions'):'אימא כמשעה reformulates the prior lifespan tradition as duration. No new interrogative;15a:17 objection is answered here.',
('16a:1','questions'):'מעין העולם הבא only completes Rabbi Yohanan’s prior answer. The explicit plowing/grazing question is15b:17, not repeated here.'})
finish()
