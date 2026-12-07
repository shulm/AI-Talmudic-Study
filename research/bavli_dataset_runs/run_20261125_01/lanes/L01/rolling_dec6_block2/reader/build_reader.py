import json,hashlib,sys,importlib.util,datetime
from pathlib import Path
OUT=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/rolling_dec6_block2/reader')
BASE=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
NP=Path('F:/Sefaria_QA/resume_20261206/wave_queues/Bekhorot/block_02/NEUTRAL_SOURCE_JOB.json')
SP=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Kodashim/Bekhorot/Hebrew/Wikisource Talmud Bavli.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
n=json.loads(NP.read_text(encoding='utf-8-sig')); source=json.loads(SP.read_text(encoding='utf-8-sig'))
rows={}
for i,page in enumerate(source['text']):
 for j,t in enumerate(page):
  sid='seg_'+sha('|'.join(['Bekhorot',source['versionTitle'],str(i),str(j)]).encode())[:20]
  rows[sid]=dict(id=sid,ref=f'Bekhorot {i//2+1}{"a" if i%2==0 else "b"}:{j+1}',source_index=[i,j],text=t,text_sha256=sha(t.encode()))
byref={r['ref'].split(' ')[1]:r for r in rows.values()}
for r in n['core']+n['read_only_context']: assert r==rows[r['id']]
R=[]; counts={}; refs={}
def ev(ref,quote=None):
 r=byref[ref]; t=r['text']; quote=t if quote is None else quote; a=t.index(quote)
 return dict(segment_id=r['id'],start_char=a,end_char=a+len(quote),quote=quote)
def add(layer,ref,content,quote=None,links=[],origin='source_paraphrase',unc=[]):
 counts[layer]=counts.get(layer,0)+1; rid=f'br2.{layer}.{counts[layer]:03}'
 R.append(dict(id=rid,layer=layer,evidence=[ev(ref,quote)],content=content,origin=origin,uncertainty=unc,links=list(links)))
 refs[rid]=ref; return rid
def claim(ref,q,p,holder='סתם הגמרא',mode='asserted',conds=[],status=None,chain=[]):
 c=add('claims',ref,dict(proposition=p,conditions=conds,scope=ref,assertion_mode=mode),q)
 u=add('utterances',ref,dict(textual_voice=holder,discourse_role=mode,composition='atomic'),q,[c])
 a=add('attributions',ref,dict(surface=holder,role='anonymous' if holder.startswith('סתם') else 'position_holder',candidates=[holder],scope=c,transmission_chain=chain),q,[c],origin='editorial_inference' if holder.startswith('סתם') else 'source_paraphrase')
 po=add('positions',ref,dict(holder_candidates=[holder],claim_id=c,question_id=None,conditions=conds,local_status=status or mode),q,[c,a])
 return c

def question(ref,q,p): return add('questions',ref,dict(formulation=p,question_origin='explicit',conditions=[],answer_set_status='unreviewed_alternatives'),q)
def edge(ref,a,b,rel,q=None): return add('edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),q,[a,b])
def struct(title,rr,boundary='closed'):
 rid=add('structure',rr[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
 R[-1]['evidence']=[ev(r) for r in rr]; return rid
core=[r['ref'].split(' ')[1] for r in n['core']]
struct('משנה: תאומי בכור, חלוקה, מתנות ומיתת אחד',core[:3])
struct('אפשר לצמצם: שאלת רבנן, ראיות דחויות ומסקנה',core[3:16])
struct('טעם ר טרפון בברירת היפה',core[16:17])
struct('פירוש משמנין: הראיה מן הסיפא',core[17:19])
struct('מתנות בספק בכור: טעם החיוב והפטור וגבולותיהם',[core[19]]+[f'18a:{i}' for i in range(11,16)]+[f'18b:{i}' for i in range(1,7)])
struct('חזרת ר טרפון וגבולות מחלוקת בתפיסה',[f'18b:{i}' for i in range(7,13)])
# Mishnah, preserve individual rulings and explicit conditions.
a=claim('17a:21',"רבי יוסי הגלילי אומר שניהן לכהן",'שני הזכרים לכהן','רבי יוסי הגלילי',conds=['רחל שלא ביכרה','שני ראשים יצאו כאחת'])
b=claim('17a:21',"שנאמר (שמות יג, יב) הזכרים לה'",'לשון הזכרים מסייעת למסירת שני הזכרים לכהן','רבי יוסי הגלילי');edge('17a:21',b,a,'support')
c=claim('17a:21','וחכ"א אי אפשר לצמצם','אי אפשר לצמצם את לידת שני הראשים','חכמים');d=claim('17a:21','אלא אחד לו ואחד לכהן','אחד לבעלים ואחד לכהן','חכמים',conds=['תאומי זכרים']);edge('17a:21',c,d,'support')
tar=claim('17a:22','ר"ט אומר הכהן בורר לו את היפה','הכהן בורר את היפה','רבי טרפון',status='עמדה ראשונה; חזרה מפורשת ב18b:7')
ak=claim('17a:22','ר"ע אומר משמנין ביניהן','משמנין ביניהם; פירושו יתברר ב18a:9','רבי עקיבא')
claim('17a:22','והשני ירעה עד שיסתאב','השני ירעה עד שיפול בו מום','סתם המשנה',conds=['השני מספק בכור'])
gift=claim('17b:1','וחייב במתנות','השני חייב במתנות','סתם המשנה (מזוהה כרבי מאיר ב18a:10)',conds=['נשחט לאחר שנפל בו מום'])
yos=claim('17b:1','ורבי יוסי פוטר','השני פטור מן המתנות','רבי יוסי',conds=['חליפיו ביד כהן; מתברר בהמשך'])
dead=claim('17b:1','מת אחד מהן ר"ט אומר יחלוקו','יחלוקו את החי לאחר מיתת אחד','רבי טרפון',conds=['מת אחד מהתאומים'])
proof=claim('17b:1','ר"ע אומר המוציא מחבירו עליו הראיה','המוציא מחברו עליו הראיה','רבי עקיבא',conds=['מת אחד מן התאומים'])
claim('17b:1','זכר ונקבה אין כאן לכהן כלום','אין לכהן כלום','סתם המשנה',conds=['ילדה זכר ונקבה'])
# Precision discussion
claim('17b:2','לרבי יוסי הגלילי שמעינן ליה דאמר אפשר לצמצם בידי שמים וכ"ש בידי אדם','רבי יוסי הגלילי סובר אפשר לצמצם בידי שמים וכל שכן בידי אדם','רבי יוסי הגלילי',chain=['דבי רבי ינאי'])
claim('17b:2','ורבנן בידי שמים אי אפשר לצמצם','לרבנן אי אפשר לצמצם בידי שמים','חכמים',chain=['דבי רבי ינאי'])
qprec=question('17b:2','בידי אדם מאי','האם רבנן מאפשרים צמצום בידי אדם?')
add('attributions','17b:2',dict(surface='אמרי דבי רבי ינאי',role='collective',candidates=['דבי רבי ינאי'],scope=qprec,transmission_chain=[]),'אמרי דבי רבי ינאי',[qprec])
p=claim('17b:3','חוט של סיקרא חוגרו באמצע להבדיל בין דמים העליונים ובין דמים התחתונים','חוט סיקרא מבדיל דמים עליונים ותחתונים','מקור תנאי אנונימי')
q=question('17b:3','ואי אמרת אי אפשר לצמצם בידי אדם זימנין דקא יהיב עליונים למטה ותחתונים למעלה','אם אין צמצום בידי אדם, כיצד נמנע ערבוב תחומי מתן הדמים?')
a=claim('17b:3','דמרווח בה פורתא','מרחיב מעט את תחום ההפרדה ולכן אין ראיה לצמצום',mode='reconciled');edge('17b:3',a,q,'answer');edge('17b:3',p,qprec,'support')
p=claim('17b:4','תא שמע ממדת כלים ממדת מזבח','מידות הכלים והמזבח מוצעות כראיה לצמצום בידי אדם',mode='hypothetical')
a=claim('17b:4','שאני התם דרחמנא אמר עביד ובכל היכי דמצית למיעבד ניחא ליה','בכלים ובמזבח די במה שיכול לעשות לפי הציווי; אין מכאן הוכחה לצמצום',mode='reconciled');edge('17b:4',a,p,'distinction')
v=claim('17b:4',"(דברי הימים א כח, יט) הכל בכתב מיד ה' עלי השכיל",'הפסוק הכל בכתב מובא בהקשר עשיית המידות');edge('17b:4',v,a,'quotation')
p=claim('17b:5','חלקו לשנים והן שוין שניהן טמאים לפי שאי אפשר לצמצם','שני חצאי כלי שנראים שווים טמאים משום אי אפשר לצמצם','מקור תנאי אנונימי',chain=['רב קטינא'])
a=claim('17b:5','שאני כלי חרס הואיל ויש בו גומות','כלי חרס חריג משום גומותיו; אינו מוכיח שאין צמצום בכל מעשה אדם','רב כהנא',mode='reconciled');edge('17b:5',a,p,'distinction')
add('attributions','17b:5',dict(surface='אמר רב קטינא',role='transmitter',candidates=['רב קטינא'],scope=p,transmission_chain=['רב קטינא']),'אמר רב קטינא',[p])
el=claim('17b:6','נמצא מכוון בין שתי עיירות שתיהן מביאות שתי עגלות דברי ר"א','שתי העיירות מביאות שתי עגלות','רבי אליעזר',conds=['חלל נמצא מכוון ביניהן'])
q=question('17b:6','מ"ט','מה טעמו של רבי אליעזר?')
h=claim('17b:7','לאו משום דקסבר בידי אדם אפשר לצמצם וקרובה ואפילו קרובות','מוצע שרבי אליעזר מאפשר צמצום בידי אדם ודורש קרובה אפילו קרובות','רבי אליעזר',mode='hypothetical',status='הראיה לדין רבנן נדחית ב17b:8–18a:1');edge('17b:7',h,q,'answer')
rej=claim('17b:8',"לא ר' אליעזר",'דחיית ההוכחה: רבי אליעזר נידון כבעל שיטת רבי יוסי הגלילי',mode='reconciled')
r=claim('18a:1','סבר לה כרבי יוסי הגלילי דאמר אפשר לצמצם בידי שמים וכל שכן בידי אדם','רבי אליעזר סובר כרבי יוסי הגלילי המאפשר צמצום אף בידי שמים','רבי אליעזר',mode='reconciled');edge('18a:1',r,h,'qualification');edge('17b:8',rej,h,'objection')
# Mark source-page continuation through a nested, nonprimary structural pair.
s1=add('structure','17b:8',dict(title='לא רבי אליעזר — משפט חוצה דף',primary=False,boundary='closed',legacy_ids=[]),origin='editorial_inference')
s2=add('structure','18a:1',dict(title='המשך: סבר לה כרבי יוסי הגלילי',primary=False,boundary='closed',legacy_ids=[]),origin='editorial_inference');edge('18a:1',s1,s2,'continuation')
tk=claim('18a:2','נמצא מכוון בין שתי עיירות לא היו עורפין','אין עורפים כאשר החלל מכוון בין שתי עיירות','תנא קמא')
el2=claim('18a:2',"ר' אליעזר אומר שתיהן מביאות שתי עגלות",'שתי העיירות מביאות שתי עגלות','רבי אליעזר')
q=question('18a:2','מאי לאו בהא קמיפלגי','האם מחלוקת התנאים היא באפשר לצמצם?')
h1=claim('18a:2','דתנא קמא סבר אי אפשר לצמצם','מוצע שתנא קמא סובר אי אפשר לצמצם','תנא קמא',mode='rejected')
h2=claim('18a:2','ורבי אליעזר סבר אפשר לצמצם','מוצע שרבי אליעזר סובר אפשר לצמצם','רבי אליעזר',mode='hypothetical')
q2=question('18a:3','אמאי לא היו עורפים','אם תנא קמא שולל צמצום, למה לא יערפו?')
a=claim('18a:3','יביאו עגלה אחת בשותפות ויתנו','בהנחת אי אפשר לצמצם ראוי להביא עגלה אחת בשותפות ובתנאי',mode='conditional',conds=['אי אפשר לצמצם']);edge('18a:3',a,h1,'objection')
a=claim('18a:4','דכולי עלמא אפשר לצמצם','שני התנאים בברייתא זו מאפשרים צמצום','תנא קמא ורבי אליעזר',mode='reconciled');edge('18a:4',a,q,'answer');edge('18a:4',a,h1,'correction')
c1=claim('18a:4','דתנא קמא סבר קרובה ולא קרובות','קרובה ולא קרובות','תנא קמא',mode='reconciled');c2=claim('18a:4',"ורבי אליעזר סבר קרובה ואפי' קרובות",'קרובה אפילו קרובות','רבי אליעזר',mode='reconciled');edge('18a:4',c1,tk,'support');edge('18a:4',c2,el2,'support')
question('18a:5','מאי הוי עלה','מה מסקנת השאלה על צמצום בידי אדם?')
el3=claim('18a:5',"ר' אליעזר אומר שתיהן מביאות שתי עגלות",'שתי עגלות מובאות','רבי אליעזר',conds=['נמצא מכוון בין שתי עיירות'],chain=['רב חייא בר אבין','רב עמרם'])
rab=claim('18a:5','וחכמים אומרים יביאו עגלה אחת בשותפות ויתנו','מביאים עגלה אחת בשותפות ובתנאי','חכמים',conds=['נמצא מכוון בין שתי עיירות'],chain=['רב חייא בר אבין','רב עמרם'])
for name in ['רב חייא בר אבין','רב עמרם']:
 add('attributions','18a:5',dict(surface=name,role='transmitter',candidates=[name],scope=rab,transmission_chain=['רב חייא בר אבין','רב עמרם']),name,[rab])
q=question('18a:6','מאי קסברי רבנן','מה הנחת החכמים המחייבים עגלה אחת?')
x=claim('18a:6',"אי קסברי רבנן דאפשר לצמצם וקרובה ואפי' קרובות לייתי תרתי",'אם צמצום אפשרי וקרובות בכלל, יש להביא שתיים',mode='conditional',conds=['אפשר לצמצם','קרובה ואפילו קרובות'])
y=claim('18a:6','ואי קרובה ולא קרובות אפי\' חדא לא לייתי','אם צמצום אפשרי וקרובות מוחרגות, אין להביא אף אחת',mode='conditional',conds=['אפשר לצמצם','קרובה ולא קרובות'])
con=claim('18a:6','קסברי רבנן אי אפשר לצמצם ואפילו בידי אדם שמע מינה','רבנן סוברים אי אפשר לצמצם אפילו בידי אדם','חכמים',mode='asserted',status='מסקנת שמע מינה המקומית');edge('18a:6',con,qprec,'local_resolution');edge('18a:6',x,con,'support');edge('18a:6',y,con,'support');edge('18a:6',rab,con,'support')
# Subsequent Mishnah explanations.
tarre=claim('18a:7',"ר' טרפון אומר [הכהן] בורר לו את היפה",'הכהן בורר את היפה','רבי טרפון',status='ציטוט עמדה ראשונה; חזרה ב18b:7')
question('18a:7','מאי טעמא דרבי טרפון','מדוע רבי טרפון מעניק לכהן את היפה?')
treason=claim('18a:7','קא סבר ההוא דבריא נפק ברישא','הבריא יוצא ראשון','רבי טרפון',status='טעם העמדה שממנה חזר ב18b:7');edge('18a:7',treason,tarre,'support')
lean=claim('18a:8','הכהן נוטל כחושה','הכהן נוטל את הכחושה','רבי יוחנן',chain=['רבי חייא בר אבא'],conds=['פירוש דברי רבי עקיבא'])
q=question('18a:8','והא אנן משמנין ביניהן תנן','כיצד נטילת כחושה מתיישבת עם משמנין ביניהן?')
add('attributions','18a:8',dict(surface='רבי חייא בר אבא',role='speaker',candidates=['רבי חייא בר אבא'],scope=q,transmission_chain=[]),'אמר ליה רבי חייא בר אבא לרבי יוחנן',[q])
add('attributions','18a:8',dict(surface='אמר רבי חייא בר אבא אמר ר\' יוחנן',role='transmitter',candidates=['רבי חייא בר אבא'],scope=lean,transmission_chain=['רבי חייא בר אבא','רבי יוחנן']),"אמר רבי חייא בר אבא אמר ר' יוחנן",[lean])
answer=claim('18a:8','אמר ליה עד דאכלת כפנייתא בבבל תרגימנא מסיפא','רבי יוחנן משיב שכבר פירש מהסיפא','רבי יוחנן');edge('18a:8',answer,q,'answer')
d2=claim('18a:9',"מת אחד מהן רבי טרפון אומר יחלוקו",'במיתת אחד, רבי טרפון מחלק את הנשאר','רבי טרפון',conds=['מת אחד'])
a2=claim('18a:9',"ר' עקיבא אומר המוציא מחבירו עליו הראיה",'במיתת אחד רבי עקיבא דורש ראיה מן המוציא','רבי עקיבא',conds=['מת אחד'])
h=claim('18a:9','ואי סלקא דעתך משמנין ביניהן דכי הדדי פליגי הכי נמי ליפלגי גבי הדדי','אילו משמנין פירושו חלוקה שווה היה צריך לחלק בשווה גם כשמת אחד','רבי יוחנן',mode='conditional',conds=['פירוש משמנין כחלוקה שווה; נדחה'])
interpret=claim('18a:9','אלא מאי משמנין שומן יהא ביניהן','הפרש השומן יישאר בין הבהמות, והכהן נוטל כחושה','רבי יוחנן',mode='reconciled')
prove=claim('18a:9','דאמר ליה לכהן אייתי ראיה דבכור הוא ושקיל','על הכהן להביא ראיה שהיפה הוא הבכור כדי ליטלו','בעל הבהמה (טענה משוחזרת בדברי רבי יוחנן)',conds=['תביעה ליפה']);edge('18a:9',a2,h,'objection');edge('18a:9',interpret,ak,'qualification');edge('18a:9',interpret,lean,'support');edge('18a:9',prove,interpret,'support')
gift2=claim('18a:10','והשני ירעה עד שיסתאב וחייב במתנות','השני ירעה עד מום וחייב במתנות','רבי מאיר (זיהוי הגמרא לסתם המשנה)')
yos2=claim('18a:10','ורבי יוסי פוטר','רבי יוסי פוטר מן המתנות','רבי יוסי')
q=question('18a:10','מאי טעמא דרבי מאיר','מה טעם רבי מאיר המחייב מתנות?')
two=claim('18a:10',"אמר ר' יוחנן הואיל וכהן בא עליו משני צדדין",'הכהן תובע ממה נפשך','רבי יוחנן',conds=['טעם רבי מאיר'])
cb=claim('18a:10','אי בכור הוא כוליה דידי הוא','אם בכור הוא כולו של הכהן','כהן (טענה משוחזרת בדברי רבי יוחנן)',mode='conditional',conds=['אם בכור'])
cn=claim('18a:10','אי לא בכור הוא הב לי מתנות מיניה','אם אינו בכור מגיעות לכהן המתנות','כהן (טענה משוחזרת בדברי רבי יוחנן)',mode='conditional',conds=['אם לא בכור']);edge('18a:10',two,q,'answer');edge('18a:10',cb,two,'support');edge('18a:10',cn,two,'support');edge('18a:10',gift2,gift,'qualification')
# Context qualifications without coverage credit.
yreason=claim('18a:11','עשו שאינו זוכה כזוכה','רבי יוסי מחשיב כהן שטרם זכה כאילו זכה ומכר לישראל במום','רבא',conds=['חליפין ביד כהן']);edge('18a:11',yreason,yos,'support')
cl=claim('18a:12','הכל מודים בספק בכור שאין חליפין ביד כהן שחייב במתנות','גם רבי יוסי מחייב מתנות כאשר אין חליפין ביד כהן','רבי אלעזר',conds=['ספק בכור','אין חליפין ביד כהן']);edge('18a:12',cl,yos,'qualification')
cl2=claim('18a:14','מהו דתימא טעמא דרבי יוסי דקסבר דאי מחייבת ליה במתנות אתי ליה לידי גיזה ועבודה אע"ג דאין חליפין ביד כהן קא משמע לן','נדחית אפשרות שפטור רבי יוסי חל אף בלא חליפין מפני חשש גיזה ועבודה',mode='rejected');edge('18a:14',cl,cl2,'correction')
ct=claim('18b:1','כל שחליפיו ביד כהן פטור מן המתנות ורבי מאיר מחייב','הברייתא תוחמת פטור רבי יוסי לחליפיו ביד כהן ומציינת חיוב רבי מאיר');edge('18b:1',ct,yos,'qualification')
ma=claim('18b:3','הכל מודים בספק מעשר שפטור מן המתנות','גם רבי מאיר פוטר ספק מעשר מן המתנות','רב פפא',conds=['ספק מעשר']);edge('18b:3',ma,gift,'distinction')
ma2=claim('18b:4','מהו דתימא טעמא דר\' מאיר דלא תשתכח תורת מתנות אפילו ספק מעשר נמי קא משמע לן','נדחית האפשרות לחייב ספק מעשר כדי שלא תשתכח תורת מתנות',mode='rejected');edge('18b:4',ma,ma2,'correction')
ret=claim('18b:7',"אמר [רבי] אמי חזר בו ר' טרפון",'רבי טרפון חזר בו מברירת היפה','רבי אמי',status='חזרה מפורשת; שם אמי כולל תוספת רבי בסוגריים במהדורה');edge('18b:7',ret,tar,'retraction');edge('18b:7',ret,tarre,'retraction');edge('18b:7',ret,treason,'retraction')
common=claim('18b:10','הכל מודים בשנים שהפקידו אצל רועה שמניח רועה ביניהם ומסתלק ובאחד שהפקיד אצל בעל הבית שהמוציא מחבירו עליו הראיה','הכול מודים בדיני שני מפקידים אצל רועה ובמפקיד יחיד אצל בעל הבית','רבא או רב פפא',mode='reconciled')
R[-4]['uncertainty']=['המקור: אמר רבא ואיתימא רב פפא; אין הכרעה בין המסורות']
holder=claim('18b:11','רבי טרפון סבר אקנויי קא מקני ליה בחצירו','בעל החצר מקנה מקום לרועה הכהן מפני רצונו במצווה; זה כשני מפקידים אצל רועה','רבי טרפון',conds=['חצר בעל הבית','רועה כהן']);edge('18b:11',holder,dead,'qualification')
holder2=claim('18b:12','כיון דאית ליה פסידא לא מקני ליה מידעם','מפני הפסדו בעל הבית אינו מקנה דבר; דין מפקיד אצל בעל הבית','רבי עקיבא',conds=['חצר בעל הבית','רועה כהן']);edge('18b:12',holder2,proof,'qualification')
# Explicit questions within rejected proposals and the final interpretation.
question('17b:7','לאו משום דקסבר בידי אדם אפשר לצמצם וקרובה ואפילו קרובות','האם טעם רבי אליעזר הוא צמצום בידי אדם וקרובה אפילו קרובות?')
question('18a:9','אלא מאי משמנין','מה פירוש משמנין לאחר דחיית חלוקה שווה?')
# Split lexical proposition components while preserving the original inferential unit.
claim('17b:7','בידי אדם אפשר לצמצם','אפשר לצמצם בידי אדם','רבי אליעזר',mode='hypothetical',status='רכיב בהצעת ראיה; ההמשך מונע הכרעה מכאן בדעת חכמים')
claim('17b:7','וקרובה ואפילו קרובות','קרובה כוללת גם קרובות','רבי אליעזר',mode='hypothetical')
claim('17b:2','וכ"ש בידי אדם','כל שכן שאפשר לצמצם בידי אדם','רבי יוסי הגלילי',chain=['דבי רבי ינאי'])
claim('18a:10','והשני ירעה עד שיסתאב','השני ירעה עד שייפול בו מום','סתם המשנה')
# The alternative transmission remains unknown, including derived attribution and position.
for record in R:
 if record['id']==common or common in record['links']:
  record['uncertainty']=['ב18b:10: אמר רבא ואיתימא רב פפא; אין הכרעה בין המסורות.']
# Segment-specific source-based omission observations, composed independently.
notes=[
'תנאי רחל שלא ביכרה ויציאת שני ראשים כאחת נשמרו; רבי יוסי הגלילי נבדל מרבי יוסי של מתנות. פסוק הזכרים ראייתו, וחכמים שוללים צמצום.',
'שלושה דינים נפרדו: ברירת היפה, משמנין, רעייה עד מום. אין לפרש משמנין כחלוקה שווה אחרי 18a:9; חזרת טרפון ב18b:7 נשמרה.',
'מתנות, מיתת אחד, וזכר ונקבה אינם דין יחיד. סתם חיוב המתנות מזוהה מאוחר יותר כרבי מאיר; אין לייחס אותו לרבי טרפון.',
'דבי רבי ינאי מציגים שיטת רבי יוסי הגלילי ושאלת חכמים; בידי שמים נבדל מבידי אדם. אין כאן דובר בשם רב עצמו.',
'ראיית חוט הסיקרא אינה מסקנה: הרחבת ההפרדה משיבה לחשש דמים עליונים ותחתונים. אין דובר אמורא מפורש.',
'מידות הכלים והמזבח אינן מכריעות: ניחא ליה בכל היכי דמצית הוא חילוק; פסוק הכל בכתב נשמר כהבאה.',
'רב קטינא מביא מקור, רב כהנא מייחד כלי חרס בגומות. שניהם אינם רב. שוויון נצפה אינו ודאות צמצום.',
'דברי ר״א זוהו כרבי אליעזר באמצעות ההמשך, לא רבי אלעזר. נשמרה שאלת הטעם; אין הכרעת רבנן כאן.',
'לאו משום הוא ניסיון הסבר בלבד; המשך דוחה שימוש בשיטת רבי אליעזר להכרעת רבנן. שני רכיביו נשמרו.',
'לא רבי אליעזר אינו משפט שלם: סבר לה בהמשך הדף משלים אותו. נשמרה קשת המשך מבנית ולא עמדת שלילה מוחלטת.',
'המשך המשפט מייחס לרבי אליעזר את שיטת רבי יוסי הגלילי; אין זה ייחוס לחכמים. קל וחומר בידי אדם מפורש.',
'ציטוט שתי דעות נבדל מן השערת מחלוקת בצמצום. ייחוס אי אפשר לתנא קמא נדחה בהמשך; לא להציגו כמסקנה.',
'ותיסברא תוקף את הפירוש, לא את דין התנא: אילו אין צמצום היה צריך שיתוף ותנאי. תנאי ההיסק נשמר.',
'מסקנה מקומית לשני תנאי הברייתא: שניהם מאפשרים צמצום; המחלוקת קרובה ולא קרובות לעומת אפילו קרובות.',
'רב חייא בר אבין ורב עמרם מוסרים מקור, רבי אליעזר וחכמים מחזיקים בדעות. אין לייחס עגלה אחת למוסרים עצמם.',
'שני ענפים מותנים של אפשר לצמצם מובילים לשתיים או אפס; עגלה אחת מוכיחה אי אפשר אפילו בידי אדם. שמע מינה מסיים.',
'טעם הבריא יוצא ראשון מבאר ברירת היפה אך אין למחוק את חזרת רבי טרפון בהמשך. שאלת הטעם מפורשת.',
'רבי חייא בר אבא מוסר רבי יוחנן וגם מקשה עליו; רבי יוחנן משיב מהסיפא. עלבון הכפניות נשמר בהיגד התשובה ואינו דין.',
'סיפא על מיתת אחד משמשת ראיה נגד חלוקה שווה; פירוש שומן יהא ביניהן ודרישת ראיה ליפה נשמרו. ציטוט אינו מחלוקת חדשה.',
'רבי מאיר מזוהה כבעל חיוב המשנה; רבי יוחנן מסביר ממה נפשך. שני הענפים של טענת הכהן נשמרו; ההמשך מגביל את הפטור לחליפין ואת החיוב לספק בכור.'
]
C=[]
for ref,note in zip(core,notes):
 sid=byref[ref]['id']
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  rr=[r['id'] for r in R if (layer=='reconciliation' or r['layer']==layer) and any(e['segment_id']==sid for e in r['evidence'])]
  rationale=note
  if not rr:
   rationale+= {'questions':' אין שאלה מפורשת נוספת בקטע זה; לא הומצאה שאלת מחקר מתוך עצם המחלוקת.','edges':' אין יחס טיעוני נוסף המעוגן בקטע עצמו מעבר לרשומות; הקשרים שבהמשך מעוגנים שם.'}.get(layer,' אין רשומה נוספת לאחר בדיקת הקטע.')
  if layer=='reconciliation': rationale='בדיקת השמטות מול המקור וההמשך: '+note
  C.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if rr else 'none_found_after_pass',record_ids=rr,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Bekhorot',owner='independent_reader_L01_Bekhorot_block2',epoch=1,source_sha256=sha(SP.read_bytes()),protocol_sha256=sha((BASE/'PROTOCOL.md').read_bytes()),schema_sha256=sha((BASE/'schema.json').read_bytes()),execution=dict(route='interactive_agent',agent_id='/root/bek_block2_reader',model_id=None),records=R,coverage=C,open_tails=[])
assert len(C)==160
spec=importlib.util.spec_from_file_location('native',BASE/'runner.py'); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
state=mod.validate_apply(mod.empty(),p,rows,p)
enc=lambda x:(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
(OUT/'INDEPENDENT_PROPOSAL.json').write_bytes(enc(p))
(OUT/'VALIDATION.json').write_bytes(enc(dict(status='PASS',method='common runner.validate_apply against empty graph and inventory reconstructed from original native source',core_segments=20,coverage_cells=160,context_coverage_cells=0,records=len(R),records_by_layer=counts,open_tails=[],source_sha256=p['source_sha256'],neutral_sha256=sha(NP.read_bytes()),schema_sha256=p['schema_sha256'],protocol_sha256=p['protocol_sha256'],runner_sha256=sha((BASE/'runner.py').read_bytes()),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),review_state='unreviewed',ml_eligible=False)))
print(json.dumps(dict(records=len(R),by_layer=counts,cells=len(C),status='PASS')))
