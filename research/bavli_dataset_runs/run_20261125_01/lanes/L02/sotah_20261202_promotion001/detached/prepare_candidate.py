from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path('F:/Sefaria_QA/readiness_20261202/L02_sotah/detached');job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
scopefile=Path('F:/Sefaria_QA/readiness_20261202/bavli_sotah_SCOPE.json');assert r.sha(scopefile.read_bytes())=='5481a7d66c04f9e177530ead9d58ca9ae387c9890bc9e11e2d1dca4b15bf6782';scope=r.read(scopefile)
j,ss=r.load(job);rows=list(ss.values());basepath=job/'snapshots'/(scope['base_snapshot_sha256']+'.json');assert r.sha(basepath.read_bytes())==scope['base_snapshot_sha256'];base=r.read(basepath);assert r.read(job/'OWNER.json')==scope['owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==scope['base_snapshot_sha256']
for x in scope['cores']:assert ss[x['id']]['text_sha256']==x['text_sha256']
R=[]
def ev(n,q=None):
 s=rows[n-1];t=s['text'];a=0 if q is None else t.index(q);q=t if q is None else q;return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def add(k,l,n,c,q=None,links=None,unc=None):
 rid='sot.d1202.'+k;R.append(dict(id=rid,layer=l,evidence=[ev(n,q)],content=c,origin='source_paraphrase',uncertainty=unc or [],links=links or []));return rid
def c(k,n,q,p,h='anonymous Gemara',cond=None,mode='asserted',status='local source assertion; no later practical adjudication',unc=None):
 u=add('u'+k,'utterances',n,dict(textual_voice=h,discourse_role=status,composition='atomic'),q,unc=unc)
 cl=add('c'+k,'claims',n,dict(proposition=p,conditions=cond or [],scope=rows[n-1]['ref'],assertion_mode=mode),q,[u],unc)
 add('a'+k,'attributions',n,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'position_holder',candidates=[] if h.startswith('anonymous') else [h],scope=cl,transmission_chain=[]),q,[cl],unc)
 add('p'+k,'positions',n,dict(holder_candidates=[] if h.startswith('anonymous') else [h],claim_id=cl,question_id=None,conditions=cond or [],local_status=status),q,[cl],unc);return cl
def q(k,n,quote,form,h='anonymous Gemara',cond=None,unc=None):
 z=add('q'+k,'questions',n,dict(formulation=form,question_origin='explicit',conditions=cond or [],answer_set_status='unreviewed_alternatives'),quote,unc=unc)
 add('uq'+k,'utterances',n,dict(textual_voice=h,discourse_role='explicit question',composition='composite'),quote,[z],unc)
 add('aq'+k,'attributions',n,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'speaker',candidates=[] if h.startswith('anonymous') else [h],scope=z,transmission_chain=[]),quote,[z],unc);return z
def edge(k,n,a,b,rel,quote=None):return add('e'+k,'edges',n,dict(source_id=a if a.startswith('sot.') else 'sot.d1202.'+a,target_id=b if b.startswith('sot.') else 'sot.d1202.'+b,relation=rel,explicitness='source_explicit'),quote,[a if a.startswith('sot.') else 'sot.d1202.'+a,b if b.startswith('sot.') else 'sot.d1202.'+b])
def transmit(k,n,quote,surface,authority,target):
 return add('t'+k,'attributions',n,dict(surface=surface,role='transmitter',candidates=[surface],scope='sot.d1202.c'+target,transmission_chain=[surface,authority]),quote,['sot.d1202.c'+target])
q('01',102,'בעי רב אשי חזרה ברוח כי היכי דאזיל והדר אתי או דילמא כי היכי דאזיל ואתי והדר קאי בדוכתיה','האם חזרה ברוח היא דאזיל והדר אתי או דאזיל ואתי והדר קאי בדוכתיה?','רב אשי',unc=['Exact motion alternatives preserved literally, no measurement selected.'])
c('01',102,'תיקו','שאלת שיעור חזרת הדקל ברוח נשארת בתיקו.',mode='unresolved',unc=['Neither motion alternative decided.'])
edge('01',102,'c01','q01','unresolved_outcome','תיקו')
c('02',103,'התם אמר ר"א כדי מזיגת הכוס הכא כדי חזרת דקל','שתי מסורות רבי אליעזר נותנות מזיגת הכוס וחזרת דקל.',status='Reported apparent discrepancy, not two final independent rulings')
c('03',103,'אידי ואידי חד שיעורא הוא','מזיגת הכוס וחזרת דקל הם שיעור אחד.',mode='reconciled',status='Anonymous local harmonization of Eliezer measures')
edge('03',103,'c03','c02','answer')
c('04',104,'התם א"ר יהושע כדי לשתותו הכא אמר כדי מזיגת הכוס','ברבי יהושע מובאים שתייה ומזיגה בשתי המסורות.',status='Initial discrepancy preserved')
c('05',104,'אימא כדי למזוג ולשתות','יש לפרש את שיעור רבי יהושע כדי למזוג ולשתות.',mode='reconciled',status='Anonymous corrected reading; not new direct quotation of Joshua')
q('06',104,'ולימא אידי ואידי חד שיעורא הוא','מדוע לא לומר שמזיגה ושתייה הן אותו שיעור?')
c('06',104,'א"כ היינו ר"א','אם היו אותו שיעור, היה רבי יהושע זהה לרבי אליעזר.',cond=['הנחת שוויון מזיגה ושתייה'],status='Objection rejecting proposed equality')
edge('05',104,'c05','c04','correction');edge('06',104,'c06','q06','answer','א"כ היינו ר"א')
c('07',105,'התם אמר בן עזאי כדי לצלות ביצה הכא אמר כדי לשתותו','בבן עזאי מובאים צליית ביצה ושתיית הכוס.',status='Initial discrepancy')
c('08',105,'אידי ואידי חד שיעורא הוא','צליית ביצה ושתיית הכוס הן שיעור אחד.',mode='reconciled')
edge('08',105,'c08','c07','answer','אידי ואידי חד שיעורא הוא')
c('09',106,'התם אמר רבי עקיבא כדי לגומעה הכא אמר כדי לצלות ביצה','ברבי עקיבא מובאים גמיעת הביצה וצלייתה.',status='Initial discrepancy')
c('10',106,'אימא כדי לצלות ביצה ולגומעה','יש לפרש את השיעור כצליית ביצה וגמיעתה.',mode='reconciled')
q('11',106,'ולימא אידי ואידי חד שיעורא הוא','מדוע לא לומר שצלייה וגמיעה הן אותו שיעור?')
c('11',106,'אם כן היינו בן עזאי','אילו היו שוות היה זה שיעור בן עזאי.',cond=['הצעת שוויון צלייה וגמיעה'],status='Rejection of equality proposal')
edge('10',106,'c10','c09','correction');edge('11',106,'c11','q11','answer','אם כן היינו בן עזאי')
c('12',107,'התם א"ר יהודה בן בתירא כדי לגמוע שלש ביצים זו אחר זו הכא אמר כדי לגומעה','ביהודה בן בתירא מובאות גמיעת שלוש ביצים זו אחר זו וגמיעה בלבד.',status='Apparent discrepancy, second formulation read relative to Akiva')
c('13',107,'לדבריו דרבי עקיבא קאמר דקאמר משערין בצליאה ובגמיעה אימא שיעור גמיעה לחודה כדי לגמע שלש ביצים זו אחר זו דהיינו צליאה וגמיעה','האמירה פונה לרבי עקיבא: במקום צלייה וגמיעה, שיעור גמיעה בלבד של שלוש ביצים זו אחר זו שקול לצלייה וגמיעה.',mode='reconciled',cond=['תגובה לשיעור רבי עקיבא','שלוש ביצים בזו אחר זו'])
edge('13',107,'c13','c12','answer')
c('14',108,'ר"א בן ירמיה אומר כדי שיקשור גרדי נימא','השיעור כדי שיקשור גרדי נימה.','ר"א בן ירמיה',unc=['Given-name abbreviation preserved; not independently resolved.'])
q('15',108,'בעי רב אשי דמרחק או דמקרב','האם השיעור הוא דמרחק או דמקרב?','רב אשי',unc=['Object of distance retained as textual ambiguity; no tool location invented.'])
c('15',108,'תיקו','שאלת מרחק או קרבה נשארת בתיקו.',mode='unresolved',unc=['Distance alternative unresolved.']);edge('15',108,'c15','q15','unresolved_outcome','תיקו')
c('16',109,'חנין בן פנחס אומר כדי שתושיט ידה לתוך פיה ליטול קיסם','השיעור כדי שתושיט ידה לפיה ליטול קיסם.','חנין בן פנחס')
q('17',109,'בעי רב אשי דמהדק או דלא מהדק','האם מדובר בקיסם מהודק או לא מהודק?','רב אשי')
c('17',109,'תיקו','שאלת הידוק הקיסם נשארת בתיקו.',mode='unresolved',unc=['Neither tightness condition resolved.']);edge('17',109,'c17','q17','unresolved_outcome','תיקו')
c('18',110,'פלימו אומר כדי שתושיט ידה לסל ליטול ככר','השיעור כדי שתושיט ידה לסל ליטול כיכר.','פלימו')
q('19',110,'בעי רב אשי דמהדק או דלא מהדק בחדתא או בעתיקא בחמימא או בקרירא','האם מהודק או לא, חדש או ישן, חם או קר?','רב אשי',unc=['Referents of every adjective not forced beyond source wording. Question continues on next folio.'])
q('20',111,'בדחטי או בדשערי ברכיכא או באקושא','האם חיטים או שעורים, רך או קשה?','רב אשי',unc=['Continuation of preceding Rav Ashi question, not new speaker.'])
c('20',111,'תיקו','כל שאלות מאפייני הכיכר נשארות בתיקו.',mode='unresolved',unc=['Both folio parts covered by unresolved conclusion.'])
edge('20a',111,'c20','q19','unresolved_outcome','תיקו');edge('20b',111,'c20','q20','unresolved_outcome','תיקו')
c('21',112,'כל אחד ואחד בעצמו שיער','כל אחד שיער בעצמו.','רבי יוחנן',status='Reported explanation of measures, challenged regarding Ben Azzai')
transmit('21',112,'א"ר יצחק בר (רב) יוסף א"ר יוחנן','רבי יצחק בר (רב) יוסף','רבי יוחנן','21')
q('22',112,'והאיכא בן עזאי דלא נסיב','הרי בן עזאי לא נשא אשה; כיצד שיער בעצמו?')
edge('22',112,'q22','c21','objection','והאיכא בן עזאי דלא נסיב')
c('23',113,'איבעית אימא נסיב ופירש הוה','אפשר שנשא ופירש.',mode='hypothetical',status='First alternative reply; no historical assertion that this occurred')
c('24',113,'ואיבעית אימא מרביה שמיע ליה','אפשר ששמע מרבו.',mode='hypothetical',status='Second alternative; teacher unnamed')
c('25',113,"ואיבעית אימא (תהלים כה, יד) סוד ה' ליראיו",'אפשר להסביר בסוד ה׳ ליראיו.',mode='hypothetical',status='Third alternative invoking verse; not historical resolution')
for k in ['23','24','25']:edge(k,113,'c'+k,'q22','answer')
c('26',114,'כל האוכל לחם בלא נטילת ידים כאילו בא על אשה זונה','האוכל לחם ללא נטילת ידיים כאילו בא על אשה זונה.','unresolved quoted authority: רבי אמי / רבי אסי',cond=['לחם בלא נטילת ידיים'],status='Rav Avira alternately transmits in Ami and Asi names; challenged by Rava',unc=['Alternative reported authorities preserved; not jointly asserted and not resolved by order.'])
add('t26','attributions',114,dict(surface='רב עוירא',role='transmitter',candidates=['רב עוירא'],scope='sot.d1202.c26',transmission_chain=['רב עוירא']), 'דרש רב עוירא זמנין אמר לה משמיה דרבי אמי וזמנין אמר לה משמיה דרבי אסי',['sot.d1202.c26'],['Alternative chains Rav Avira→Rabbi Ami and Rav Avira→Rabbi Asi; neither selected.'])
# Replace synthetic holder label with unresolved candidate set inside this still-unfrozen draft.
for x in R:
 if x['id']=='sot.d1202.a26':x['content']['candidates']=['רבי אמי','רבי אסי'];x['content']['role']='quoted_authority'
 if x['id']=='sot.d1202.p26':x['content']['holder_candidates']=['רבי אמי','רבי אסי']
c('27',114,'שנאמר (משלי ו, כו) כי בעד אשה זונה עד ככר לחם','בעד אשה זונה עד ככר לחם מובא לדרשת האכילה ללא נטילה.',status='Proof attached to transmitted teaching; speaker alternative not resolved')
edge('27',114,'c27','c26','support')
q('28',115,'האי בעד אשה זונה עד ככר לחם בעד ככר לחם עד אשה זונה מיבעי ליה','לפי הדרשה הקודמת היה צריך להיות בעד ככר לחם עד אשה זונה, והפסוק הפוך.','רבא')
c('29',115,'אלא אמר רבא כל הבא על אשה זונה לסוף מבקש ככר לחם','הבא על אשה זונה סופו מבקש כיכר לחם.','רבא',status='Replacement interpretation following textual objection; not erasing prior teaching')
edge('28',115,'q28','c26','objection');edge('29',115,'c29','c26','correction')
c('30',116,'כל המזלזל בנטילת ידים נעקר מן העולם','המזלזל בנטילת ידיים נעקר מן העולם.','ר"א',unc=['Abbreviated authority after Rabbi Zerika retained; no expansion by proximity.'])
transmit('30',116,'א"ר זריקא אמר ר"א','רבי זריקא','ר"א','30')
c('31',116,'מים ראשונים צריך שיגביה ידיו למעלה','במים ראשונים צריך להגביה ידיו למעלה.','רב',cond=['מים ראשונים'])
c('32',116,'מים אחרונים צריך שישפיל ידיו למטה','במים אחרונים צריך להשפיל ידיו למטה.','רב',cond=['מים אחרונים'])
for k in ['31','32']:transmit(k,116,'אמר רב חייא בר אשי אמר רב','רב חייא בר אשי','רב',k)
c('33',116,'תניא נמי הכי הנוטל ידיו צריך שיגביה ידיו למעלה','ברייתא תומכת בחובת הגבהת הידיים.','anonymous cited baraita',status='Quoted source supports first-waters rule, not both directions')
c('34',116,'שמא יצאו המים חוץ לפרק ויחזרו ויטמאו את הידים','חשש שהמים יצאו חוץ לפרק וישובו ויטמאו הידיים.','anonymous cited baraita',mode='hypothetical',status='Express risk explaining elevation requirement')
edge('33',116,'c33','c31','support','תניא נמי הכי הנוטל ידיו צריך שיגביה ידיו למעלה');edge('34',116,'c34','c33','support','שמא יצאו המים חוץ לפרק ויחזרו ויטמאו את הידים')
c('35',117,'כל האוכל פת בלא ניגוב ידים כאילו אוכל לחם טמא','האוכל פת בלא ניגוב ידיים כאילו אוכל לחם טמא.','רבי אבהו',cond=['פת ללא ניגוב ידיים'])
c('36',117,"שנאמר (יחזקאל ד, יג) ויאמר ה' ככה יאכלו בני ישראל את לחמם טמא וגו'",'לחמם טמא מובא כראיה לדימוי פת ללא ניגוב.','רבי אבהו')
edge('36',117,'c36','c35','support')
q('37',118,'ומאי (משלי ו, כו) ואשת איש נפש יקרה תצוד','מה פירוש ואשת איש נפש יקרה תצוד?')
c('37',118,'כל אדם שיש בו גסות הרוח לבסוף נכשל באשת איש','בעל גסות הרוח סופו נכשל באשת איש.','רבי יוחנן',cond=['גסות הרוח'],status='Transmitted interpretation challenged by Rava; retained as initial reading')
transmit('37',118,'אמר רבי חייא בר אבא א"ר יוחנן','רבי חייא בר אבא','רבי יוחנן','37')
c('38',118,"שנא' ואשת איש נפש יקרה תצוד",'נפש יקרה תצוד מובא לדרשה על גסות הרוח.','רבי יוחנן')
edge('37',118,'c37','q37','answer');edge('38',118,'c38','c37','support')
q('39',119,'האי נפש יקרה נפש גבוהה מיבעי ליה','לפי הפירוש לגסות הרוח היה צריך לכתוב נפש גבוהה.','רבא')
q('40',119,'ועוד היא תצוד מיבעי ליה','לפי הפירוש הקודם היה צריך לכתוב היא תצוד.','רבא',unc=['Grammatical objection preserved; no emendation of source pronouns.'])
c('41',119,'אלא אמר רבא כל הבא על אשת איש אפילו למד תורה דכתיב בה (משלי ג, טו) יקרה היא מפנינים מכהן גדול שנכנס לפני ולפנים היא תצודנו לדינה של גיהנם','הבא על אשת איש, אפילו למד תורה שיקרה מפנינים ומכהן גדול הנכנס לפנים, היא תצודנו לדין גיהנם.','רבא',cond=['בא על אשת איש','אפילו למד תורה'],status='Replacement reading retaining learning exception and inner-sanctuary comparison')
edge('39',119,'q39','c37','objection');edge('40',119,'q40','c37','objection');edge('41',119,'c41','c37','correction')
c('42',120,'כל אדם שיש בו גסות הרוח כאילו עובד עבודת כוכבים','בעל גסות הרוח כאילו עובד עבודה זרה.','ר"ש בן יוחי',cond=['גסות הרוח'])
transmit('42',120,'א"ר יוחנן משום ר"ש בן יוחי','רבי יוחנן','ר"ש בן יוחי','42')
c('43',120,"כתי' הכא (משלי טז, ה) תועבת ה' כל גבה לב וכתיב התם (דברים ז, כו) ולא תביא תועבה אל ביתך",'תועבת בגבה לב ותועבה בעבודה זרה תומכות בהשוואה.','ר"ש בן יוחי',status='Reported textual analogy, not attribution to Yohanan as original holder')
edge('43',120,'c43','c42','support')
c('44',121,"ורבי יוחנן דידיה אמר כאילו כפר בעיקר",'רבי יוחנן עצמו אומר שבעל גסות הרוח כאילו כפר בעיקר.','רבי יוחנן',cond=['גסות הרוח'],status='Explicit own saying distinguished from prior transmission in Shimon ben Yohai name')
c('45',121,"שנאמר (דברים ח, יד) ורם לבבך ושכחת את ה' אלהיך וגו'",'ורם לבבך ושכחת משמש ראיה לדימוי כופר בעיקר.','רבי יוחנן')
edge('45',121,'c45','c44','support')
# Primary partition is exact core only; existing left segment stays intact.
for k,ns,title,bound in [('s1',range(102,114),'המשך שיעורי סתירה: יישוב מסורות, תיקו ובן עזאי','open_left'),('s2',[114,115],'כיכר לחם וזונה: דרשת רב עוירא ותיקון רבא','closed'),('s3',[116,117],'נטילת ידיים, כיוונן וניגובן','closed'),('s4',[118,119],'נפש יקרה: פירוש רבי יוחנן ותיקון רבא','closed'),('s5',[120,121],'דרשות גסות הרוח: מסירת רשב״י ודברי רבי יוחנן עצמו','open_right')]:
 add(k,'structure',list(ns)[0],dict(title=title,primary=True,boundary=bound,legacy_ids=[]));R[-1]['origin']='editorial_inference';R[-1]['evidence']=[ev(n) for n in ns]
edge('seam',102,'sot.open.s21','s1','continuation')
# Append context-bearing evidence to seam, not coverage, so continuation is inspectable.
next(x for x in R if x['id']=='sot.d1202.eseam')['evidence'].insert(0,ev(101))
# Exact-source observations authored after rereading each core and continuation.
obs={
102:dict(reading='Rav Ashi tests two formulations of wind return; explicit תיקו selects neither.',zero=['positions'],risk='Do not invent which portion of oscillation is meant.',question='Motion alternatives and asker kept; outcome is anonymous unresolved claim.'),
103:dict(reading='Eliezer cup-mixing and palm-return discrepancy resolved by same duration.',zero=['questions'],risk='Apparent report difference is not an independently adopted dispute.',question='No interrogative question reconstructed from repeated התם/הכא.'),
104:dict(reading='Joshua mixing and drinking combined; equality alternative rejected because it duplicates Eliezer.',zero=[],risk='Preserve correction and rejected equality, not just final combined measure.',question='ולימא asks equality; אם כן is answer rejecting it.'),
105:dict(reading='Ben Azzai roasting an egg equals drinking the cup in the two reports.',zero=['questions'],risk='Do not add mixing to this equality; Joshua is distinct.',question='No independent explicit question despite apparent discrepancy.'),
106:dict(reading='Akiva roasting plus swallowing replaces separate formulations; equality would duplicate Ben Azzai.',zero=[],risk='Do not merge Akiva and Ben Azzai under same-duration suggestion.',question='Equality question and rejection retained.'),
107:dict(reading='Judah ben Beteira speaks relative to Akiva; three successive eggs in swallowing alone equal roasting and swallowing.',zero=['questions'],risk='Three eggs and succession are operative; relative reply is not contradiction erased.',question='No standalone explicit question reconstructed.'),
108:dict(reading='Weaver tying thread measure restated; Rav Ashi distant/near query ends unresolved.',zero=[],risk='Abbreviated authority and object of distance remain uncertain.',question='Both distance alternatives kept; תיקו is no chosen answer.'),
109:dict(reading='Splinter removal measure restated; Rav Ashi asks tight versus loose, תיקו.',zero=[],risk='Do not infer a selected physical condition from order.',question='Tight/loose query and unresolved outcome.'),
110:dict(reading='Peleimo bread measure restated; Rav Ashi asks tight/loose,new/old,hot/cold.',zero=[],risk='Question crosses page; attachment of modifiers not forced beyond text.',question='First three paired alternatives; final outcome resides 4b:1.'),
111:dict(reading='Wheat/barley and soft/hard continue same question; final תיקו applies to combined sequence.',zero=[],risk='No new named speaker at page break; Rav Ashi from preceding core.',question='Remaining two paired alternatives retained; no resolved condition.'),
112:dict(reading='Yohanan each measured personally, transmitted by Isaac bar (Rav) Yosef; objection Ben Azzai unmarried.',zero=[],risk='Parenthetic name preserved; transmitter not holder; unmarried premise not settled biography.',question='Explicit objection challenges general explanation.'),
113:dict(reading='Three איבעית אימא alternatives: married then separated, heard teacher, divine secret.',zero=['questions'],risk='No alternative privileged; no invented teacher identity or asserted biography.',question='Replies to previous question, no new question.'),
114:dict(reading='Rav Avira alternates reporting Ami/Asi; no-washing bread simile and verse proof.',zero=['questions'],risk='Distinct alternative authority chains, not Ami and Asi jointly agreeing.',question='No explicit question; Rava challenge belongs next core.'),
115:dict(reading='Rava challenges verse order and replaces interpretation with prostitution leading to bread need.',zero=[],risk='Initial saying retained; replacement is interpretation not erasure.',question='Expected reversed word order is actual objection.'),
116:dict(reading='Zerika→abbreviated RA warning; Hiyya bar Ashi→Rav initial/final water directions; baraita supports elevation with return-water risk.',zero=['questions'],risk='Rav distinguished from Rav Hiyya bar Ashi; quoted baraita supports elevation only; RA unresolved.',question='No explicit question; hypothetical water risk is rationale.'),
117:dict(reading='Abbahu undried-hands bread simile plus Ezekiel proof.',zero=['questions'],risk='No-wiping distinct from preceding no-washing; simile not literal laboratory impurity assertion.',question='No explicit question found after reread.'),
118:dict(reading='Verse question, Hiyya bar Abba→Yohanan pride/adultery interpretation and proof.',zero=[],risk='Reporter not holder; interpretation challenged by ensuing Rava.',question='ומאי explicit verse question retained.'),
119:dict(reading='Rava raises two wording objections and replaces interpretation: adultery captures even Torah learner for Gehinnom.',zero=[],risk='Keep even-Torah condition and inner-sanctuary comparison; no overwrite of first reading.',question='Two separate objections; not a fabricated binary choice.'),
120:dict(reading='Yohanan transmits Shimon ben Yohai pride/idolatry simile with shared abomination wording.',zero=['questions'],risk='Yohanan is reporter here; own saying begins next core.',question='No explicit question; proof is stated parallel wording.'),
121:dict(reading='Yohanan דידיה explicitly own pride/denial-of-root saying with high-heart/forgetting proof.',zero=['questions'],risk='Do not attach own saying to prior Shimon ben Yohai; series continues4b12 onward.',question='No explicit question; no closure of entire pride discussion claimed.')}
# A no-position scan on a query-only interpretation is unnecessary here: retained unresolved outcome is a position;
# zero lists are descriptive question checks only and final cell results are derived from the actually authored records.
obs[102]['zero']=[]
cov=[];cells=[]
for n in range(102,122):
 sid=rows[n-1]['id'];local=[x for x in R if any(e['segment_id']==sid for e in x['evidence'])]
 for layer in r.LAYERS:
  selected=[x for x in local if x['layer']==layer or layer=='reconciliation'];ids=[x['id'] for x in selected]
  result='records_found' if ids else 'none_found_after_pass'
  detail={
   'structure':'Exact primary partition of this raw segment including punctuation; continuation/boundary disposition recorded in primary structure.',
   'utterances':'Separated quoted sayings, anonymous replies, explicit questions and textual proof according to this core wording.',
   'claims':'Retained source propositions, hypothetical premises or unresolved outcomes; no resolved alternative fabricated.',
   'attributions':'Checked explicit local names, carried dialogue scope and transmission versus position roles against adjacent source.',
   'questions':obs[n]['question'],
   'positions':'Each authored proposition links to local holder or anonymous candidates with status and conditions; no eligibility implied.',
   'edges':'Read source connectives and proofs for directed relationships; '+('evidence-bound relations recorded.' if ids else 'no distinct argument or proof edge asserted in this core after pass.'),
   'reconciliation':'Second source-based omission reading: '+obs[n]['risk']
  }[layer]
  rationale=obs[n]['reading']+' '+detail
  cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=rationale))
  cells.append(dict(ref=rows[n-1]['ref'],segment_id=sid,source_text_sha256=rows[n-1]['text_sha256'],layer=layer,producer='/root/sanhedrin',observation=rationale,core_evidence=[ev(n)],produced_record_ids=ids,observed_result=result,uncertainty=[u for x in selected for u in x['uncertainty']],source_only_reconciliation=layer=='reconciliation',independent_gate=False))
p={k:j[k] for k in ['schema_version','tractate','source_sha256','protocol_sha256','schema_sha256']};p.update(owner=scope['owner']['owner'],epoch=scope['owner']['epoch'],execution=dict(route='interactive_agent',agent_id='/root/sanhedrin',model_id=None),records=R,coverage=cov,open_tails=base['open_tails']+['sot.d1202.s1','sot.d1202.s5'])
# In-memory schema/source/link validation only; never call submit, replay, export, handoff or mutate canonical job.
state=r.validate_apply(base,p,ss,j)
assert {x['segment_id'] for x in cov}=={x['id'] for x in scope['cores']}
assert len(cov)==160
for layer in r.LAYERS:assert sum(x['layer']==layer for x in cov)==20
assert r.read(job/'OWNER.json')==scope['owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==scope['base_snapshot_sha256']
r.immutable(out/'candidate_native.json',r.encoded(p));r.immutable(out/'exact_cell_observations.json',r.encoded(dict(producer='/root/sanhedrin',scope_sha256=r.sha(scopefile.read_bytes()),candidate_sha256=r.sha(r.encoded(p)),cells=cells,gate211='Prospective producer evidence only. Independent exact-cell gate observations and coordinator authorization remain required; no promotion implied.')))
r.immutable(out/'EXPOSURE_HISTORY.json',r.encoded(dict(actual_preparer='/root/sanhedrin',prior_producer_context=True,prior_review_exposure='On 2026-11-26 an overbroad directory search exposed partial frozen reviewer annotations for Sotah3b15–4a1; historical coverage recorded this. No reviewer labels for current20 read in this detached preparation.',current_core_reader_labels_seen=False,independence='Producer preparation, not independent blind reviewer.',context_read='Sotah4a1–5a10 original source; only4a13–4b11 earns proposed core coverage.')))
receipt=dict(status='DETACHED_DRAFT_NOT_PROMOTED',actual_preparer='/root/sanhedrin',canonical_owner_metadata_only=scope['owner'],base_snapshot_sha256=scope['base_snapshot_sha256'],scope_sha256=r.sha(scopefile.read_bytes()),source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],core_refs=[x['ref'] for x in scope['cores']],core_count=20,record_count=len(R),coverage_cells=160,native_in_memory_validation='PASS',candidate_sha256=r.sha(r.encoded(p)),hypothetical_result_without_proposal_chain_sha256=r.sha(r.encoded(state)),canonical_unchanged_at_validation=True,promotion_authorized=False,independent_review=False,eligibility=False,next_after_authorized_promotion='Sotah4b12',open_tails=p['open_tails'],files={f.name:r.sha(f.read_bytes()) for f in out.iterdir() if f.is_file() and f.name!='DETACHED_RECEIPT.json'})
r.immutable(out/'DETACHED_RECEIPT.json',r.encoded(receipt));print('records',len(R),'candidate',r.sha(r.encoded(p)),'receipt',r.sha((out/'DETACHED_RECEIPT.json').read_bytes()))
