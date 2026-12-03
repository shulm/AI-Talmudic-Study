import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(r'F:\Sefaria_QA\bavli_production_run_20261125_01\L06\review_megillah_cycle3_20261203')
B=Path(r'C:\Users\David\.codex\worktrees\bavli-l06-production\AI Talmudic Study\research\bavli_production_v1')
S=Path(r'F:\Sefaria-Export-master\json\Talmud\Bavli\Seder Moed\Megillah\Hebrew\Wikisource Talmud Bavli.json')
J=O.parent/'megillah_cycle3_readiness_20261203'/'NEUTRAL_SOURCE_JOB.json'
h=lambda b:hashlib.sha256(b).hexdigest()
def save(n,x):
 p=O/n; assert not p.exists(),n;p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert h(J.read_bytes())=='16c8063f8bf13f3774bb5416d633ec19f4a03ca7a858a8b70f9918bd532a01e3'
j=json.loads(J.read_bytes());assert h(S.read_bytes())==j['source']['sha256']
for x in j['common_format_inputs']: assert h(Path(x['path']).read_bytes())==x['sha256']
d=json.loads(S.read_bytes());inv={}
for i in range(19,24):
 for k,t in enumerate(d['text'][i]):
  if i==23 and k>0:break
  ref=f'{i//2+1}{"a" if i%2==0 else "b"}:{k+1}'; sid='seg_'+h('|'.join(['Megillah',d['versionTitle'],str(i),str(k)]).encode())[:20]
  inv[ref]=dict(id=sid,ref='Megillah '+ref,source_index=[i,k],text=t,text_sha256=h(t.encode()),scope='context_only')
core=[x['ref'].split(' ',1)[1] for x in j['core_coordinates']]
for x in j['core_coordinates']:
 z=inv[x['ref'].split(' ',1)[1]]
 for key in ['id','ref','source_index','text_sha256']:assert z[key]==x[key]
 z['scope']='core'
R=[];D={};N={};U={};A={};C={};P={};Q={}
def ev(ref,q=None):
 t=inv[ref]['text'];a=0 if q is None else t.index(q);b=len(t) if q is None else a+len(q)
 return dict(segment_id=inv[ref]['id'],start_char=a,end_char=b,quote=t[a:b])
def add(layer,ref,content,q=None,origin='source_paraphrase',links=(),unc=(),evidence=None):
 N[layer]=N.get(layer,0)+1;rid=f'fresh3.{layer}.{N[layer]:03d}'
 r=dict(id=rid,layer=layer,evidence=evidence or [ev(ref,q)],content=content,origin=origin,uncertainty=list(unc),links=list(links));R.append(r);D[rid]=r;return rid
def st(title,refs):return add('structure',refs[0],dict(title=title,primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference',evidence=[ev(x) for x in refs])
st('ריב״ל: שמחה במפלת רשעים וקושיה ופתרון',['10b:24','10b:25','10b:26','10b:27'])
for title,refs in [('פתיחת רבי אבא בר כהנא',['10b:28']),('פתיחת רבה בר עופרן',['10b:29']),('פתיחת רב דימי בר יצחק משני עברי העמוד',['10b:30','11a:1']),('פתיחת רבי חנינא בר פפא',['11a:2']),('פתיחת רבי יוחנן',['11a:3']),('פתיחת ריש לקיש והוראת רב יוסף המשובצת',['11a:4','11a:5']),('פתיחת רבי אלעזר',['11a:6']),('פתיחת רב נחמן בר יצחק',['11a:7']),('פתיחת רבא',['11a:8']),('פתיחות רב מתנה ורב אשי',['11a:9']),('ויהי בימי אחשורוש וסדרת פתיחות עד רבי חייא',['11a:10','11a:11','11a:12','11a:13','11a:14'])]:st(title,refs)
def u(ref,key,voice,role,q=None,composition='composite',unc=()):
 U[key]=add('utterances',ref,dict(textual_voice=voice,discourse_role=role,composition=composition),q,unc=unc);return U[key]
def a(ref,key,surface,holder,scope,role='speaker',q=None,chain=(),unc=(),evidence=None):
 A[key]=add('attributions',ref,dict(surface=surface,role=role,candidates=[holder],scope=scope,transmission_chain=list(chain)),q or surface,origin='editorial_inference' if unc else 'literal',unc=unc,evidence=evidence);return A[key]
u('10b:24','ctx','רבי יהושע בן לוי','פתיחה בדברים כח סג')
a('10b:24','ctx',"ר' יהושע בן לוי",'רבי יהושע בן לוי','הפסוק שעליו מקשים ב10b:25')
u('10b:25','25q','סתם התלמוד','קושיה', 'ומי חדי הקב"ה במפלתן של רשעים','atomic')
u('10b:25','25j','רבי יוחנן כפי שמוסר התלמוד','הודאת החלוץ וחסרון כי טוב')
a('10b:25','25','וא"ר יוחנן','רבי יוחנן','חסרון כי טוב והעדר שמחה במפלת רשעים')
u('10b:26','26j','רבי יוחנן','שאלת פסוק וסיפור בקשת מלאכים')
a('10b:26','26','רבי יוחנן','רבי יוחנן','פירוש ולא קרב ושירת מלאכים')
u('10b:26','26god','הקב״ה בדברי רבי יוחנן','דיבור מצוטט רטורי','אמר הקב"ה מעשה ידי טובעין בים ואתם אומרים שירה','atomic')
a('10b:26','26god','הקב"ה','הקב״ה','תגובה לשירת מלאכים','quoted_authority','אמר הקב"ה',['רבי יוחנן'])
a('10b:26','26angels','מלאכי השרת','מלאכי השרת','בקשה לומר שירה; אין נוסח שירה מצוטט','collective')
u('10b:27','27','רבי אלעזר','הבחנה ותירוץ','אמר רבי אלעזר הוא אינו שש אבל אחרים משיש','atomic')
a('10b:27','27','רבי אלעזר','רבי אלעזר','אינו שש ואחרים משיש')
u('10b:27','27proof','קול מסירה לא מסומן','דיוק ישיש ולא ישוש','ודיקא נמי דכתיב כן ישיש ולא כתיב ישוש ש"מ','atomic',unc=['אין דובר חדש מפורש; אין ודאות שהדיוק עצמו דברי רבי אלעזר.'])
a('10b:27','27proof','ודיקא נמי','סתם התלמוד או המשך רבי אלעזר','הדיוק הלשוני','anonymous',unc=['הטקסט אינו מכריע בין קול סתמי להמשך הדיבור.'])
for ref,key,holder,surface,role in [('10b:28','28','רבי אבא בר כהנא','רבי אבא בר כהנא','פתיחה וזיהויי קהלת'),('10b:29','29','רבה בר עופרן','רבה בר עופרן','פתיחה וזיהויי ירמיהו'),('10b:30','30','רב דימי בר יצחק','רב דימי בר יצחק','הכרזת פתיחה ללא תוכן הפסוק עדיין'),('11a:2','2','רבי חנינא בר פפא','רבי חנינא בר פפא','אש מים ורוויה'),('11a:3','3','רבי יוחנן','רבי יוחנן','שאלת זמן ראיית הישועה'),('11a:6','6','רבי אלעזר',"ר' אלעזר",'עצלות התורה וביאורי מך ומקרה'),('11a:7','7','רב נחמן בר יצחק','רב נחמן בר יצחק','אדם ולא מלך'),('11a:8','8','רבא','רבא','צדיקים ורשע וראיות משושן'),('11a:10','10','רב','אמר רב','דרשת ויי והי'),('11a:11','11','שמואל','ושמואל אמר','מיפוי חמש תקופות'),('11a:12','12','ברייתא אנונימית','במתניתא תנא','מיפוי תקופות והצלתן'),('11a:13','13','רבי לוי','רבי לוי','פתיחה במדבר לג נה'),('11a:14','14','רבי חייא','רבי חייא','פתיחה במדבר לג נו')]:
 u(ref,key,holder,role);a(ref,key,surface,holder,role,'anonymous' if key=='12' else 'speaker')
u('11a:1','1','המשך פתיחת רב דימי בר יצחק','עזרא ושאלת אימתי ותשובתה',unc=['השם נמצא ב10b:30.'])
a('11a:1','1','רב דימי בר יצחק ... אימתי','רב דימי בר יצחק','המשך פתיחת 10b:30',unc=['ייחוס מכוח ההכרזה הקודמת.'],evidence=[ev('10b:30','רב דימי בר יצחק'),ev('11a:1')])
u('11a:4','4','ריש לקיש','פתיחה וזיהוי אריה ודוב',inv['11a:4']['text'].split(' ותני רב יוסף')[0]);a('11a:4','4','ריש לקיש','ריש לקיש','פתיחה הנמשכת ל11a:5')
u('11a:4','4ry','רב יוסף','מסירת הוראה על הפרסיים','ותני רב יוסף'+inv['11a:4']['text'].split('ותני רב יוסף')[1]);a('11a:4','4ry','ותני רב יוסף','רב יוסף','הוראת הדימוי לפרסיים; מחבר תנאי לא נקוב','transmitter')
u('11a:5','5','המשך מסגרת ריש לקיש','מושל רשע ועם דל',unc=['רב יוסף מופיע קודם בראיית הדוב; לא ברור במפורש קול המסירה כאן.'])
a('11a:5','5','ריש לקיש ... מושל רשע','ריש לקיש','המשך הפסוק במסגרת פתיחתו',unc=['אין לייחס אוטומטית את כל ההמשך לרב יוסף.'],evidence=[ev('11a:4','ריש לקיש'),ev('11a:5')])
for key,name,q in [('9m','רב מתנה',inv['11a:9']['text'].split(' רב אשי')[0]),('9a','רב אשי','רב אשי'+inv['11a:9']['text'].split(' רב אשי')[1])]:u('11a:9',key,name,'הצעת פסוק לפתיחה',q);a('11a:9',key,name,name,'פסוק פתיחה עצמאי')
def c(ref,key,prop,q,holder=None,ak=None,uk=None,cond=(),mode='asserted',unc=()):
 links=([A[ak]] if ak else [])+([U[uk]] if uk else [])
 C[key]=add('claims',ref,dict(proposition=prop,conditions=list(cond),scope='פירוש מקומי: מגילה '+ref,assertion_mode=mode),q,links=links,unc=unc)
 if holder:P[key]=add('positions',ref,dict(holder_candidates=[holder],claim_id=C[key],question_id=None,conditions=list(cond),local_status='פירוש או טענה מקומית; אין מכאן הכרעת הלכה'),q,links=[C[key]]+([A[ak]] if ak else []),unc=unc)
 return C[key]
def qu(ref,key,form,q):Q[key]=add('questions',ref,dict(formulation=form,question_origin='explicit',conditions=[],answer_set_status='partial'),q);return Q[key]
def ed(ref,src,tgt,rel,q=None,ex='source_explicit',evidence=None):return add('edges',ref,dict(source_id=src,target_id=tgt,relation=rel,explicitness=ex),q,origin='source_paraphrase' if ex=='source_explicit' else 'editorial_inference',evidence=evidence)
c('10b:24','ctx','הפתיחה מקבילה שש להיטיב לישיש להרע',"והיה כאשר שש ה' עליכם להיטיב אתכם כן ישיש להרע אתכם",'רבי יהושע בן לוי','ctx','ctx')
qu('10b:25','25outer','האם הקב״ה שמח במפלת רשעים?','ומי חדי הקב"ה במפלתן של רשעים')
qu('10b:25','25inner','מדוע חסר כי טוב בהודאה זו?','מפני מה לא נאמר כי טוב בהודאה זו')
c('10b:25','25omit','בהודאה זו חסרות המילים כי טוב','מפני מה לא נאמר כי טוב בהודאה זו','רבי יוחנן','25','25j')
c('10b:25','25nojoy','אין הקב״ה שמח במפלת רשעים','לפי שאין הקב"ה שמח במפלתן של רשעים','רבי יוחנן','25','25j')
ed('10b:25',Q['25outer'],C['ctx'],'objection',evidence=[ev('10b:25','ומי חדי הקב"ה במפלתן של רשעים'),ev('10b:24')])
ed('10b:25',C['25nojoy'],Q['25inner'],'answer','לפי שאין הקב"ה שמח במפלתן של רשעים')
ed('10b:25',C['25nojoy'],Q['25outer'],'support',ex='editorial_reconstruction')
qu('10b:26','26verse','מה נדרש מן ולא קרב זה אל זה כל הלילה?','מאי דכתיב (שמות יד, כ) ולא קרב זה אל זה כל הלילה')
qu('10b:26','26god','כיצד אתם אומרים שירה כאשר מעשה ידי טובעים בים?','מעשה ידי טובעין בים ואתם אומרים שירה')
c('10b:26','26angels','מלאכי השרת ביקשו לומר שירה','בקשו מלאכי השרת לומר שירה','רבי יוחנן','26','26j')
c('10b:26','26drown','הדיבור האלוהי המצוטט מעמיד טביעת מעשה ידיו כנגד אמירת שירה','מעשה ידי טובעין בים ואתם אומרים שירה','הקב״ה','26god','26god',cond=['בעת טביעת מעשה ידיו בים'],unc=['תגובה רטורית מקומית; לא כלל הלכתי לכל שירה.'])
ed('10b:26',C['26angels'],Q['26verse'],'answer','בקשו מלאכי השרת לומר שירה')
ed('10b:26',Q['26god'],C['26angels'],'objection','אמר הקב"ה מעשה ידי טובעין בים ואתם אומרים שירה')
ed('10b:26',U['26j'],U['26god'],'quotation','אמר הקב"ה מעשה ידי טובעין בים ואתם אומרים שירה')
ed('10b:26',C['26drown'],C['25nojoy'],'support',ex='editorial_reconstruction',evidence=[ev('10b:26'),ev('10b:25','לפי שאין הקב"ה שמח במפלתן של רשעים')])
c('10b:27','27not','הוא עצמו אינו שש','הוא אינו שש','רבי אלעזר','27','27',mode='reconciled')
c('10b:27','27others','הוא גורם לאחרים לשוש','אבל אחרים משיש','רבי אלעזר','27','27',mode='reconciled')
c('10b:27','27form','בפסוק כתוב ישיש ולא ישוש','דכתיב כן ישיש ולא כתיב ישוש',uk='27proof')
ed('10b:27',C['27not'],Q['25outer'],'answer','הוא אינו שש')
ed('10b:27',C['27others'],C['ctx'],'distinction',evidence=[ev('10b:27','אבל אחרים משיש'),ev('10b:24')])
ed('10b:27',C['27form'],C['27others'],'support','ודיקא נמי דכתיב כן ישיש ולא כתיב ישוש ש"מ')
ed('10b:27',C['27others'],Q['25outer'],'local_resolution','אמר רבי אלעזר הוא אינו שש אבל אחרים משיש')
def batch(ref,holder,key,rows):
 for ck,prop,q in rows:c(ref,ck,prop,q,holder,key,key)
batch('10b:28','רבי אבא בר כהנא','28',[
('28m','לאדם שטוב לפניו שנתנו לו חכמה דעת ושמחה הוא מרדכי הצדיק','לאדם שטוב לפניו נתן חכמה ודעת ושמחה זה מרדכי הצדיק'),
('28h','החוטא שאוסף וכונס הוא המן','ולחוטא נתן ענין לאסוף ולכנוס זה המן'),
('28me','לטוב לפני האלהים הם מרדכי ואסתר','לתת לטוב לפני האלהים זה מרדכי ואסתר'),
('28house','אסתר שמה את מרדכי על בית המן','ותשם אסתר את מרדכי על בית המן')])
ed('10b:28',C['28house'],C['28me'],'support','דכתיב ותשם אסתר את מרדכי על בית המן')
batch('10b:29','רבה בר עופרן','29',[('29king','מלך מזוהה עם ושתי','מלך זו ושתי'),('29princes','שרים מזוהים עם המן ועשרת בניו','ושרים זה המן ועשרת בניו')])
c('11a:1','1time','החסד המצוטט בעזרא התקיים בזמן המן','אימתי בזמן המן','רב דימי בר יצחק','1','1',cond=['במסגרת הפסוק כי עבדים אנחנו...לפני מלכי פרס'])
qu('11a:1','1time','מתי התקיים החסד המצוטט לפני מלכי פרס?','אימתי בזמן המן')
ed('11a:1',C['1time'],Q['1time'],'answer','בזמן המן')
ed('11a:1',U['30'],U['1'],'quotation',ex='editorial_reconstruction',evidence=[ev('10b:30'),ev('11a:1')])
batch('11a:2','רבי חנינא בר פפא','2',[('2fire','באש מיושם בימי נבוכדנצר הרשע','באש בימי נבוכדנצר הרשע'),('2water','במים מיושם בימי פרעה','ובמים בימי פרעה'),('2relief','ותוציאנו לרויה מיושם בימי המן','ותוציאנו לרויה בימי המן')])
qu('11a:3','3time','מתי ראו כל אפסי ארץ את ישועת אלהינו?','אימתי ראו כל אפסי ארץ את ישועת אלהינו')
c('11a:3','3time','כל אפסי הארץ ראו את הישועה בימי מרדכי ואסתר','בימי מרדכי ואסתר','רבי יוחנן','3','3')
ed('11a:3',C['3time'],Q['3time'],'answer','בימי מרדכי ואסתר')
batch('11a:4','ריש לקיש','4',[('4lion','ארי נוהם הוא נבוכדנצר הרשע','ארי נוהם זה נבוכדנצר הרשע'),('4bear','דוב שוקק הוא אחשורוש','דוב שוקק זה אחשורוש'),('4lionverse','מובא בנבוכדנצר הפסוק עלה אריה מסובכו','דכתיב ביה (ירמיהו ד, ז) עלה אריה מסובכו'),('4bearverse','מובא הפסוק על החיה השניה הדומה לדוב','דכתיב ביה (דניאל ז, ה) וארו חיוה אחרי תניינה דמיה לדוב')])
ed('11a:4',C['4lionverse'],C['4lion'],'support','דכתיב ביה (ירמיהו ד, ז) עלה אריה מסובכו')
ed('11a:4',C['4bearverse'],C['4bear'],'support','דכתיב ביה (דניאל ז, ה) וארו חיוה אחרי תניינה דמיה לדוב')
batch('11a:4','הוראה שמוסר רב יוסף','4ry',[('4persians','הדימוי מזהה את הפרסיים','ותני רב יוסף אלו פרסיים'),('4eat','הפרסיים מתוארים כאוכלים ושותים כדוב','שאוכלין ושותין כדוב'),('4flesh','הפרסיים מתוארים כמסורבלי בשר כדוב','ומסורבלין בשר כדוב'),('4hair','הפרסיים מתוארים כמגדלי שער כדוב','ומגדלין שער כדוב'),('4rest','הפרסיים מתוארים כחסרי מנוחה כדוב','ואין להם מנוחה כדוב')])
ed('11a:4',C['4persians'],C['4bearverse'],'support','ותני רב יוסף אלו פרסיים',ex='editorial_reconstruction')
batch('11a:5','ריש לקיש','5',[('5haman','מושל רשע הוא המן','מושל רשע זה המן'),('5israel','עם דל הם ישראל','על עם דל אלו ישראל'),('5poor','ישראל מתוארים כדלים מן המצוות','שהם דלים מן המצות')])
ed('11a:5',C['5poor'],C['5israel'],'support','שהם דלים מן המצות')
c('11a:6','6cause','עצלות ישראל שלא עסקו בתורה היא טעם לדרשת נעשה שונאו של הקב״ה מך','בשביל עצלות שהיה להם לישראל שלא עסקו בתורה נעשה שונאו של הקב"ה מך','רבי אלעזר','6','6',cond=['עצלות ישראל באי עיסוק בתורה'],unc=['שונאו של הקב״ה נשמר כלשונו ככינוי/סגי נהור; אין להמירו בטענה תאולוגית מילולית בלתי מסויגת.'])
batch('11a:6','רבי אלעזר','6',[('6poor','מך מפורש עני','ואין מך אלא עני'),('6roof','מקרה מפורש הקב״ה','ואין מקרה אלא הקב"ה'),('6poorverse','ואם מך הוא מערכך מובא כראיה לפירוש מך','שנאמר (ויקרא כז, ח) ואם מך הוא מערכך'),('6roofverse','המקרה במים עליותיו מובא כראיה לפירוש מקרה','שנאמר (תהלים קד, ג) המקרה במים עליותיו')])
ed('11a:6',C['6poorverse'],C['6poor'],'support','שנאמר (ויקרא כז, ח) ואם מך הוא מערכך')
ed('11a:6',C['6roofverse'],C['6roof'],'support','שנאמר (תהלים קד, ג) המקרה במים עליותיו')
ed('11a:6',C['6poor'],C['6cause'],'support','ואין מך אלא עני',ex='editorial_reconstruction')
ed('11a:6',C['6roof'],C['6cause'],'support','ואין מקרה אלא הקב"ה',ex='editorial_reconstruction')
c('11a:7','7man','בקום עלינו אדם נדרש אדם ולא מלך','אדם ולא מלך','רב נחמן בר יצחק','7','7',unc=['אין שם המן מפורש כאן; אין לרשום זיהוי זה כטענה מפורשת.'])
batch('11a:8','רבא','8',[('8good','ברבות צדיקים ישמח העם הם מרדכי ואסתר','ברבות צדיקים ישמח העם זה מרדכי ואסתר'),('8bad','במשול רשע יאנח עם הוא המן','ובמשול רשע יאנח עם זה המן'),('8joy','שמחת שושן מובאת כראיה לצדיקים','והעיר שושן צהלה ושמחה'),('8confused','מבוכת שושן מובאת כראיה לשלטון המן','והעיר שושן נבוכה')])
ed('11a:8',C['8joy'],C['8good'],'support','דכתיב והעיר שושן צהלה ושמחה')
ed('11a:8',C['8confused'],C['8bad'],'support','דכתיב והעיר שושן נבוכה')
c('11a:9','9m','רב מתנה מציע את כי מי גוי גדול אשר לו אלהים קרובים אליו',inv['11a:9']['text'].split(' רב אשי')[0],'רב מתנה','9m','9m')
c('11a:9','9a','רב אשי מציע את או הנסה אלהים וגו׳','רב אשי'+inv['11a:9']['text'].split(' רב אשי')[1],'רב אשי','9a','9a')
c('11a:10','10woe','רב דורש ויהי בלשון ויי והי','אמר רב ויי והי','רב','10','10')
c('11a:10','10verse','רב מצרף את פסוק ההתמכרות לאויבים לעבדים ולשפחות',"הדא דכתיב (דברים כח, סח) והתמכרתם שם לאויביך לעבדים ולשפחות וגו'",'רב','10','10')
ed('11a:10',C['10verse'],C['10woe'],'support',"הדא דכתיב (דברים כח, סח) והתמכרתם שם לאויביך לעבדים ולשפחות וגו'")
batch('11a:11','שמואל','11',[('11greek','לא מאסתים בימי יוונים','לא מאסתים בימי יוונים'),('11neb','לא געלתים בימי נבוכדנצר','ולא געלתים בימי נבוכדנצר'),('11haman','לכלותם בימי המן','לכלותם בימי המן'),('11persia','להפר בריתי אתם בימי פרסיים','להפר בריתי אתם בימי פרסיים'),('11gog','כי אני ה׳ אלהיהם בימי גוג ומגוג',"כי אני ה' אלהיהם בימי גוג ומגוג")])
batch('11a:12','ברייתא אנונימית','12',[('12chaldean','לא מאסתים בימי כשדים','לא מאסתים בימי כשדים'),('12daniel','בימי כשדים הועמדו דניאל חנניה מישאל ועזריה','שהעמדתי להם דניאל חנניה מישאל ועזריה'),('12greek','לא געלתים בימי יוונים','ולא געלתים בימי יוונים'),('12hasm','בימי יוונים הועמדו שמעון הצדיק וחשמונאי ובניו ומתתיה כהן גדול','שהעמדתי להם שמעון הצדיק וחשמונאי ובניו ומתתיה כה"ג'),('12haman','לכלותם בימי המן','לכלותם בימי המן'),('12me','בימי המן הועמדו מרדכי ואסתר','שהעמדתי להם מרדכי ואסתר'),('12persia','להפר בריתי אתם בימי פרסיים','להפר בריתי אתם בימי פרסיים'),('12rabbi','בימי פרסיים הועמדו של בית רבי וחכמי דורות','שהעמדתי להם של בית רבי וחכמי דורות'),('12future','כי אני ה׳ אלהיהם לעתיד לבוא',"כי אני ה' אלהיהם לעתיד לבוא")])
c('11a:12','12rule','אין כל אומה ולשון יכולה לשלוט בהם לעתיד לבוא','שאין כל אומה ולשון יכולה לשלוט בהם','ברייתא אנונימית','12','12',cond=['לעתיד לבוא'])
for x,y,q in [('12daniel','12chaldean','שהעמדתי להם דניאל חנניה מישאל ועזריה'),('12hasm','12greek','שהעמדתי להם שמעון הצדיק וחשמונאי ובניו ומתתיה כה"ג'),('12me','12haman','שהעמדתי להם מרדכי ואסתר'),('12rabbi','12persia','שהעמדתי להם של בית רבי וחכמי דורות'),('12rule','12future','שאין כל אומה ולשון יכולה לשלוט בהם')]:ed('11a:12',C[x],C[y],'support',q)
c('11a:13','13','רבי לוי מציע את ואם לא תורישו את יושבי הארץ',inv['11a:13']['text'],'רבי לוי','13','13')
c('11a:14','14','רבי חייא מציע את והיה כאשר דמיתי לעשות להם אעשה לכם',inv['11a:14']['text'],'רבי חייא','14','14')
for ck,qk in [('25nojoy','25inner'),('26angels','26verse'),('27not','25outer'),('27others','25outer'),('1time','1time'),('3time','3time')]:D[P[ck]]['content']['question_id']=Q[qk]
# Source-only reconciliation corrections before native validation/freeze.
D[U['25j']]['evidence']=[ev('10b:25',inv['10b:25']['text'].split('וא"ר יוחנן')[1].join(['וא"ר יוחנן','']))]
u('10b:25','25verse','סתם התלמוד המצטט דברי הימים','פסוק ראיה לקושיה',"והא כתיב (דברי הימים ב כ, כא) בצאת לפני החלוץ ואומרים הודו לה' כי לעולם חסדו",'atomic')
D[A['27proof']]['content']['candidates']=['סתם התלמוד','המשך דברי רבי אלעזר']
for ck in ['5haman','5israel','5poor']:
 for rid in [C[ck],P[ck]]:D[rid]['uncertainty'].append('ייחוס למסגרת ריש לקיש מהמשך הפסוק; הטקסט אינו מציין מחדש דובר לאחר הוראת רב יוסף.')
notes={
'10b:25':('קושיה על שמחת ה׳ ורבי יוחנן על חסרון כי טוב.','נשמרו שתי שאלות שונות והפסוק מדברי הימים; תלות בפתיחת ריב״ל ב10b:24. אין להפוך את ההודאה לדברי רבי יוחנן עצמו.'),
'10b:26':('רבי יוחנן על בקשת מלאכים והתגובה האלוהית.','נשמרו מאי דכתיב והתגובה הרטורית; מלאכים הם מבקשי שירה ולא בעלי נוסח שירה מצוטט. ההקבלה לאי-שמחה היא הסקה מסומנת.'),
'10b:27':('רבי אלעזר מבחין בין שש למשיש; דיוק ישיש ולא ישוש.','אין שאלה חדשה אלא תירוץ והוכחה; הדיוק אנונימי או המשך רבי אלעזר ולא ודאות ייחוס. הראיות הקודמות אינן מבוטלות.'),
'10b:28':('פתיחת רבי אבא בר כהנא: מרדכי, המן, מרדכי ואסתר.','שלושה זיהויים נפרדים ופסוק בית המן נשמרו. הפתיחה הצהרתית ללא שאלה מפורשת.'),
'10b:29':('פתיחת רבה בר עופרן: מלך ושתי ושרים המן ועשרת בניו.','השם נשמר בדיוק. שני זיהויים בהצהרה ללא שאלה או יחס טיעוני נוסף; אין סמיכות שמות יוצרת מחלוקת.'),
'10b:30':('הכרזת פתיחת רב דימי בר יצחק בלבד.','אין טענה בעלת תוכן דרשני, עמדה עצמאית או שאלה מעבר להכרזת פתיחה בסגמנט; הפסוק ותשובת אימתי מופיעים ב11a:1. התלות חוצה עמוד נשמרת.'),
'11a:1':('עזרא ותשובת בזמן המן לשאלת אימתי.','הייחוס תלוי ב10b:30; מבנה ראשי יחיד מכסה את שני עברי העמוד ולא מסמן סיום כוזב.'),
'11a:2':('אש נבוכדנצר; מים פרעה; רוויה המן.','שלושת המיפויים נשמרו לפי הסדר; אין שאלה או קושיה/תשובה ביניהם ואין להמציא מהם כרונולוגיה.'),
'11a:3':('רבי יוחנן: ראיית ישועה בימי מרדכי ואסתר.','שאלת אימתי ותשובתה נשמרו בנפרד; שם רבי יוחנן אינו מועבר מהפתיחה הקודמת.'),
'11a:4':('ריש לקיש: אריה נבוכדנצר ודוב אחשורוש; רב יוסף מוסר על פרסיים.','שני פסוקי הראיה וארבע תכונות הדוב נשמרו. רב יוסף מסומן כמוסר הוראה ולא כחולק. אין שאלה מפורשת.'),
'11a:5':('מושל המן; עם ישראל; דלים במצוות.','המשך פסוק ריש לקיש עם אי ודאות קול המסירה אחרי רב יוסף. אין שאלה. ההסבר דלות במצוות נשמר כטענה נפרדת.'),
'11a:6':('עצלות תורה, מך עני, מקרה הקב״ה.','נשמר שונאו של הקב״ה עם סייג כינוי/סגי נהור. שני הפסוקים תומכים בשני ביאורים נבדלים. אין שאלה מפורשת.'),
'11a:7':('רב נחמן בר יצחק: אדם ולא מלך.','אין שם המן מפורש ולכן לא נוסף כטענה. הצמצום אינו תשובה לשאלה או התנגדות לטענה קודמת; אין קשת מלאכותית.'),
'11a:8':('רבא: צדיקים מרדכי ואסתר ורשע המן.','שושן צהלה ושמחה ושושן נבוכה ראיות נבדלות; אין שאלה מפורשת ואין איחוד שני האירועים.'),
'11a:9':('רב מתנה דברים ד ז; רב אשי דברים ד לד.','שתי פתיחות בלי שלילה, שאלה או קשר התנגדות; מהכא אינו מאי. לא הושלם וגו׳ ולא נוצרה מחלוקת.'),
'11a:10':('רב: ויי והי ופסוק התמכרות לאויבים.','הדא דכתיב הוא ראיה, לא שאלה; שמואל הבא אינו משויך לסגמנט זה. אין תיוג אוטומטי כמחלוקת.'),
'11a:11':('שמואל: יוונים, נבוכדנצר, המן, פרסיים, גוג ומגוג.','כל חמשת המיפויים נשמרו; אין שאלה, תיקון או הכרעת מחלוקת מפורשים. אין החלת נוסח הברייתא לאחור.'),
'11a:12':('ברייתא: כשדים, יוונים, המן, פרסיים, לעתיד לבוא והמצילים.','נשמרו רשימת החשמונאים כלשונה ושל בית רבי וחכמי דורות; אין תיקון היסטורי מבחוץ. אין שאלה. העדר שלטון אומות לעתיד נשמר נפרד.'),
'11a:13':('רבי לוי: ואם לא תורישו את יושבי הארץ.','פתיחה הצהרתית; אין שאלה, קושיה או יחס הכרעה מול רבי חייא. הפסוק החלקי אינו מושלם מהזיכרון.'),
'11a:14':('רבי חייא: והיה כאשר דמיתי לעשות להם אעשה לכם.','פתיחה עצמאית ללא שאלה או התנגדות מפורשת; 11a:15 מתחיל אחשורוש ומאשר גבול מקומי. ההקשר הבא אינו זוכה לכיסוי ליבה.')}
coverage=[]
for ref in core:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in R if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==inv[ref]['id'] for e in r['evidence'])]
  rationale=('מעבר השמטות עצמאי מול המקור וההמשך: ' if layer=='reconciliation' else ('נמצאו פריטי '+layer+': ' if ids else 'לא נמצא פריט עצמאי לשכבת '+layer+' לאחר קריאה: '))+notes[ref][0]+' '+notes[ref][1]
  coverage.append(dict(segment_id=inv[ref]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Megillah',owner='independent-source-reader-cycle3-only',epoch=1,source_sha256=j['source']['sha256'],schema_sha256=h((B/'schema.json').read_bytes()),protocol_sha256=h((B/'PROTOCOL.md').read_bytes()),execution=dict(route='interactive_agent',agent_id='/root/megillah_cycle3_readiness_20261203',model_id=None),records=R,coverage=coverage,open_tails=[])
spec=importlib.util.spec_from_file_location('native_reader_validator',B/'runner.py');runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
snapshot=runner.validate_apply(runner.empty(),p,{x['id']:x for x in inv.values()},p)
assert len(coverage)==len({(x['segment_id'],x['layer']) for x in coverage})==160
assert set(x['segment_id'] for x in coverage)==set(inv[x]['id'] for x in core)
save('SOURCE_INVENTORY.json',dict(source_sha256=p['source_sha256'],edition_metadata={k:v for k,v in d.items() if k!='text'},core_count=20,context_only_count=len(inv)-20,read_extent=list(inv),segments=list(inv.values()),credit_rule='Only 20 core segments receive coverage; context is not extra core credit.'))
save('TYPED_RECORDS.json',p)
save('OBSERVATIONS.json',dict(segment_observations=[dict(ref='Megillah '+ref,reading=notes[ref][0],reconciliation=notes[ref][1],zero_passes=[x for x in coverage if x['segment_id']==inv[ref]['id'] and x['extraction_result']=='none_found_after_pass']) for ref in core],alternatives=[dict(refs=['Megillah 11a:11','Megillah 11a:12'],description='Shmuel maps lo meastim to Greeks and lo gealtim to Nebuchadnezzar; baraita maps them to Chaldeans and Greeks. Final phrase Gog/Magog versus future. Both retained; no correction, retraction or harmonization asserted.'),dict(refs=['Megillah 11a:9','Megillah 11a:13','Megillah 11a:14'],description='Opening alternatives are separately attributed occurrences without assumed dispute.')],uncertainties=[dict(id=r['id'],uncertainty=r['uncertainty']) for r in R if r['uncertainty']],repeated_occurrences='Repeated Leviticus mappings remain separate records; no unique-topic count inferred.',corrections=[dict(stage='source-only pre-validation reconciliation',change='Narrowed Rabbi Yohanan utterance 10b:25 to his explicit reported words and separately encoded the anonymous biblical citation; first in-memory draft used overly broad segment evidence.'),dict(stage='source-only pre-validation reconciliation',change='Split anonymous-or-Eleazar attribution candidates into two candidates; propagated 11a:5 inherited-speaker uncertainty into claims and positions.')]))
save('DEPENDENCIES.json',dict(context_only_typed=[dict(ref='Megillah 10b:24',record_ids=[r['id'] for r in R if any(e['segment_id']==inv['10b:24']['id'] for e in r['evidence'])],reason='Antecedent opening for objection and resolution; zero context coverage credit.')],cross_core=[dict(refs=['Megillah 10b:30','Megillah 11a:1'],reason='Attribution and intro cross page to quotation and temporal answer',record_ids=[A['1'],U['30'],U['1'],C['1time']]),dict(refs=['Megillah 11a:4','Megillah 11a:5'],reason='Resh Lakish frame continues after embedded Rav Joseph teaching',record_ids=[A['5'],U['4'],U['4ry'],U['5']])],boundary_checks=[dict(ref='Megillah 11a:15',role='New lemma Ahashverosh confirms closure; no typed core credit.'),dict(ref='Megillah 12b:1',role='Completes last context sentence from 12a:19; no core credit.')],open_tails=[],tail_semantics='All primary local units include required ends/context and are closed; cross-segment units use a single spanning structure record rather than fabricated self-continuation edges.'))
save('VALIDATION.json',dict(status='PASS',validator='Pinned runner.validate_apply on empty synthetic state and own original-source inventory',runner_sha256=h((B/'runner.py').read_bytes()),canonical_job_read=False,canonical_mutation=False,coverage_cells=160,core_segments=20,record_counts=N,checks=['schema','contract hashes','exact original source evidence with Python Unicode code-point offsets','links and position foreign keys','native edge endpoint typing','active dependencies','exact complete primary partitions','exact active open-tail set','core-only 20x8 coverage'],qualification='AI provisional; no comparison, admission, or scholarly certification.'))
access=[dict(path=str(J),sha256=h(J.read_bytes()),access='neutral job full read'),dict(path=str(S),sha256=h(S.read_bytes()),access='hashed and parsed; declared context/core extent displayed and read')]+[dict(path=str(B/n),sha256=h((B/n).read_bytes()),access='common contract full read; runner imported only for synthetic validation') for n in ['schema.json','PROTOCOL.md','runner.py']]
for name in ['AGENTS.md','AGENT_HANDOFF.md']:
 path=B.parent.parent/name;access.append(dict(path=str(path),sha256=h(path.read_bytes()),access='required instructions read during readiness; historical handoff exposure disclosed'))
save('EXPOSURE.json',dict(agent_id=p['execution']['agent_id'],model_id=None,authority=dict(detached_authorization='019',sha256='483feb7e523beaaac2325d468aa8d50751e8a27f545d166efeec4755df3c7827',basis='Parent-delivered hash-only activation; full authority file not opened; supersedes neutral job NOT_AUTHORIZED status'),accessed_inputs=access,own_artifacts_accessed=['FIRST_READING.json','author_reader.py'],prohibited_content_accessed=False,prior_exposure='Required handoff historical summaries including Megillah 8b:13 outside core; no producer/comparator/canonical/prior lane review accessed.',freshness='Parent reports fork:none; self-reported access only, not telemetry-certified independence.',freeze_rule='Artifacts prepared before comparison or qualification-bearing records.'))
save('EXECUTION_HISTORY.json',dict(events=[dict(event='Original readiness',result='Source hash only and contracts verified; no extraction.'),dict(event='Authorization019 received',result='Neutral job verified and original source minimum context 10b-12a plus 12b:1 read.'),dict(event='First large script-write attempt',result='FAILED before execution: Windows CreateProcess filename/extension too long (os error 206). No script written and no source labels derived by that attempted execution.'),dict(event='Split script authoring',result='Succeeded in three bounded writes; independently authored literal spans and typed semantics.'),dict(event='Source-only reconciliation',result='Corrections disclosed in OBSERVATIONS; first reading preserved.'),dict(event='Native synthetic validate_apply',result='PASS on first executed validation; no canonical runner init/submit/handoff used.')] ))
print(json.dumps(dict(status='PASS',records=len(R),counts=N,coverage=160,context=len(inv)-20),ensure_ascii=False))
