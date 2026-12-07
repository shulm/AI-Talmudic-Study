from pathlib import Path
import json,importlib.util,datetime
R=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');O=Path('F:/Sefaria_QA/horayot_cycle7_20261203');O.mkdir(exist_ok=True);J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
spec=importlib.util.spec_from_file_location('runner',R/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r);j,ss=r.load(J);base=r.current(J);bh=r.sha(r.encoded(base));assert bh=='865dcf793fef013072c5d21c0aa11ab2d5f9f3f06e797193a7163c29bdbd8316';assert r.read(J/'OWNER.json')=={'owner':'/root/horayot_prepare_20261130','epoch':3}
A=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/HORAYOT_CYCLE7_DETACHED_AUTHORIZATION_020.json');assert r.sha(A.read_bytes())=='3236bcd813d65c598869c9bf6252a7ad2d7e5fdfd0c3c6d7055fc042a6d90694';auth=r.read(A);refs=[x.split()[1] for x in auth['core_refs']];byref={x['ref'].split()[1]:x for x in ss.values()}
p={k:j[k] for k in ['schema_version','tractate','source_sha256','protocol_sha256','schema_sha256']};p.update(owner='/root/horayot_prepare_20261130',epoch=3,execution={'route':'interactive_agent','agent_id':'/root/horayot_repair_20261203','model_id':None},records=[],coverage=[],open_tails=base['open_tails'][:]);known={x['id']:x for x in base['records']};ix={}
def ev(ref,q=None):
 t=byref[ref]['text'];q=q or t;start=t.index(q);return {'segment_id':byref[ref]['id'],'quote':q,'start_char':start,'end_char':start+len(q)}
def put(ref,key,layer,content,q=None,links=None,unc=None,origin='source_paraphrase'):
 rid='hor20261203c7_'+key;assert rid not in known;x={'id':rid,'layer':layer,'content':content,'evidence':[ev(ref,q)],'links':links or [],'uncertainty':unc or [],'origin':origin,'supersedes':None};p['records'].append(x);known[rid]=x;ix[key]=rid;return rid
def C(ref,key,q,meaning,voice=None,mode='asserted',note='קביעה מקומית',unc=None,composition='atomic'):
 u=put(ref,key+'_u','utterances',{'textual_voice':voice or 'סתמא','discourse_role':note,'composition':composition},q,unc=unc)
 c=put(ref,key,'claims',{'proposition':meaning,'conditions':[note],'scope':'Horayot '+ref,'assertion_mode':mode},q,[u],unc)
 put(ref,key+'_a','attributions',{'surface':voice or 'סתמא','role':'position_holder' if voice else 'anonymous','candidates':[voice] if voice else [],'scope':meaning,'transmission_chain':[]},q,[c],unc)
 put(ref,key+'_p','positions',{'holder_candidates':[voice] if voice else [],'claim_id':c,'question_id':None,'conditions':[note],'local_status':mode},q,[c],unc);return c
def Q(ref,key,q,meaning,voice=None,unc=None):
 u=put(ref,key+'_u','utterances',{'textual_voice':voice or 'סתמא','discourse_role':'שאלה או קושיה','composition':'atomic'},q,unc=unc)
 put(ref,key+'_a','attributions',{'surface':voice or 'סתמא','role':'speaker' if voice else 'anonymous','candidates':[voice] if voice else [],'scope':meaning,'transmission_chain':[]},q,[u],unc)
 return put(ref,key,'questions',{'formulation':meaning,'question_origin':'explicit','conditions':[],'answer_set_status':'partial'},q,[u],unc)
def E(ref,key,a,b,relation,explicit='source_explicit'):
 a=ix.get(a,a);b=ix.get(b,b);return put(ref,key,'edges',{'source_id':a,'target_id':b,'relation':relation,'explicitness':explicit},None,[a,b],origin='source_paraphrase' if explicit=='source_explicit' else 'editorial_inference')
def T(ref,key,q,holder,reporter,targets,unc=None):
 for name,role in [(holder,'quoted_authority'),(reporter,'transmitter')]:
  put(ref,key+'_'+role,'attributions',{'surface':name,'role':role,'candidates':[name],'scope':'דיבור מדווח; מחזיק הדעה והמדווח אינם אותו תפקיד','transmission_chain':[reporter,holder]},q,[ix[x] for x in targets],unc)
for key,rs,title,bound in [('service',refs[:3],'סיום מעשה הספינה: חכמה, עוני ושררה כעבדות','open_left'),('prince',refs[3:5],'אשרי הדור ודיוק אשר נשיא יחטא','closed'),('worlds',refs[5:8],'שכר הצדיקים בעולם הזה ושתי דרשות','closed'),('lot',refs[8:16],'ישרים דרכי ה׳: משלים, לוט וכוונת עבירה','closed'),('intention',refs[16:],'עבירה לשמה ושלא לשמה: תמר, יעל ובלק','open_right')]:
 rid=put(rs[0],key,'structure',{'title':title,'primary':True,'boundary':bound,'legacy_ids':[]},origin='editorial_inference');known[rid]['evidence']=[ev(x) for x in rs]
 if bound!='closed':p['open_tails'].append(rid)
E('10a:20','service_cont','hor20261202c6_10a_18_s_service','service','continuation','editorial_reconstruction')
Q('10a:20','q_sail','כל כך בידך ואתה עולה בספינה','כיצד בעל חכמה זו נזקק להפלגה?','רבן גמליאל', ['השם והוראת התמיהה מוסקים מדיאלוג10a19; המקור כאן אמר ליה בלבד'])
C('10a:20','two_scholars','רבי אלעזר חסמא ורבי יוחנן בן גודגדא שיודעין לשער כמה טפות יש בים','רבי אלעזר חסמא ורבי יוחנן בן גודגדא יודעים לשער כמה טפות יש בים','רבי יהושע',note='תשובה מדווחת בסיפור; לא אימות כמותי',unc=['ייחוס המשיב לפי הדיאלוג, לא שם חדש ליד א״ל'],composition='composite')
C('10a:20','poverty','ואין להם פת לאכול ולא בגד ללבוש','לשני התלמידים אין פת לאכול ולא בגד ללבוש','רבי יהושע',note='מצוקת שני התלמידים, לא תיאור כלל החכמים',unc=['ייחוס המשיב מתוך ההקשר'],composition='composite')
C('10a:20','appointment','נתן דעתו להושיבם בראש','רבן גמליאל החליט להושיב את שני התלמידים בראש',note='החלטה נרטיבית',unc=['רבן גמליאל נושא המשפט מההקשר; מספר אנונימי'])
E('10a:20','scholars_answer','two_scholars','q_sail','answer');E('10a:20','poverty_answer','poverty','q_sail','answer');E('10a:20','poverty_motivation','poverty','appointment','support','editorial_reconstruction')
C('10a:21','summons','כשעלה שלח להם ולא באו חזר ושלח ובאו','לאחר עלייתו שלח להם; לא באו, שלח שוב ובאו',note='שני משלוחים ותוצאותיהם נשמרים',composition='composite')
Q('10a:21','q_authority','כמדומין אתם ששררה אני נותן לכם','האם אתם סבורים שאני נותן לכם שררה?','רבן גמליאל', ['דובר מוסק מהסיפור; השאלה נשלמת בניגוד בעמוד הבא'])
C('10b:1','service_given','עבדות אני נותן לכם','אני נותן לכם עבדות','רבן גמליאל',note='תשובה לניגוד שררה בסוף10a21',unc=['דובר מן הרצף, לא שם מפורש במקום זה'])
C('10b:1','service_verse','אם היום תהיה עבד לעם הזה','הפסוק מציג היות עבד לעם',note='ציטוט למלכים א יב ז; מסגרת וידברו אליו נשמרת')
E('10b:1','service_answer','service_given','q_authority','answer');E('10b:1','verse_service','service_verse','service_given','support');E('10b:1','service_prior','service_given','hor20261202c6_10a_18_service_inference','analogy','editorial_reconstruction')
C('10b:2','fortunate_prince','אשרי הדור שהנשיא שלו מביא קרבן על שגגתו','אשרי הדור שנשיאו מביא קרבן על שגגתו','ריב״ז',note='דרשת אשר נשיא יחטא; ראשי התיבות לא מורחבים לזהות מחקרית')
Q('10b:2','q_lay','אם נשיא שלו מביא קרבן צריך אתה לומר מהו הדיוט','אם הנשיא מביא קרבן, מה צריך לומר על הדיוט?','ריב״ז')
Q('10b:2','q_deliberate','ואם על שגגתו מביא קרבן צריך אתה לומר מהו זדונו','אם מביא על שגגה, מה צריך לומר על זדונו?','ריב״ז')
E('10b:2','lay_inference','fortunate_prince','q_lay','support');E('10b:2','deliberate_inference','fortunate_prince','q_deliberate','support')
Q('10b:3','q_ashrei','הכי נמי דאשרי הדור הוא','האם גם אשר חטא בקודש ובירבעם פירושו אשרי הדור?','רבא בריה דרבה')
C('10b:3','other_asher','אלא מעתה דכתי\' (ויקרא ה, טז) ואת אשר חטא מן הקדש ישלם ובירבעם בן נבט דכתיב ביה (מלכים א יד, טז) אשר חטא ואשר החטיא','גם בחטא מן הקודש ובירבעם כתוב אשר חטא','רבא בריה דרבה',note='שני כתובים כקושיה על דרשה כללית',composition='composite')
C('10b:3','wording_diff','שאני הכא דשני קרא בדבוריה','כאן שינה הכתוב בדיבורו',note='תשובה אנונימית המייחדת אשר נשיא יחטא')
E('10b:3','other_support_question','other_asher','q_ashrei','support');E('10b:3','ashrei_objection','q_ashrei','fortunate_prince','objection');E('10b:3','wording_answer','wording_diff','q_ashrei','answer')
C('10b:4','rnh_good','אשריהם לצדיקים שמגיע אליהם כמעשה הרשעים של עולם הבא בעולם הזה','אשרי הצדיקים שמגיע אליהם בעולם הזה כמעשה הרשעים של עולם הבא','רב נחמן בר רב חסדא',mode='challenged',note='דרשה ראשונה; רבא מציע אחרת בהמשך')
C('10b:4','rnh_bad','אוי להם לרשעים שמגיע אליהם כמעשה הצדיקים של עולם הבא בעולם הזה','אוי לרשעים שמגיע אליהם בעולם הזה כמעשה הצדיקים של עולם הבא','רב נחמן בר רב חסדא',mode='challenged',note='הצלע השנייה בדרשה הראשונה')
Q('10b:4','q_vanity','מאי דכתיב','מה משמעות יש הבל אשר נעשה על הארץ?','רב נחמן בר רב חסדא');E('10b:4','rnh_good_answer','rnh_good','q_vanity','answer');E('10b:4','rnh_bad_answer','rnh_bad','q_vanity','answer')
Q('10b:5','q_two_worlds','אטו צדיקי אי אכלי תרי עלמי מי סני להו','האם רע לצדיקים ליהנות משני עולמות?','רבא')
C('10b:5','rava_good','אשריהם לצדיקים שמגיע אליהם כמעשה הרשעים של עולם הזה בעולם הזה','אשרי הצדיקים שמגיע אליהם בעולם הזה כמעשה הרשעים של עולם הזה','רבא',note='דרשה חלופית אחרי הקושיה')
C('10b:5','rava_bad','אוי להם לרשעים שמגיע אליהם כמעשה הצדיקים של עולם הזה בעולם הזה','אוי לרשעים שמגיע אליהם בעולם הזה כמעשה הצדיקים של עולם הזה','רבא',note='הצלע השנייה בדרשה החלופית')
E('10b:5','two_worlds_objects','q_two_worlds','rnh_good','objection');E('10b:5','rava_good_answer','rava_good','q_vanity','answer');E('10b:5','rava_bad_answer','rava_bad','q_vanity','answer')
Q('10b:6','q_study','אוקימתון מסכתא פלן ומסכתא פלן','האם העמדתם מסכת פלונית ומסכת פלונית?','רבא')
C('10b:6','studied','אמרו ליה אין','רב פפא ורב הונא בריה דרב יהושע השיבו הן לשאלת הלימוד','רב פפא ורב הונא בריה דרב יהושע',note='תשובה משותפת לפי פתיחת המעשה',unc=['אין להסיק מחלוקת או שתי תשובות עצמאיות'])
Q('10b:6','q_wealth','איעתריתו פורתא','האם התעשרתם מעט?','רבא')
C('10b:6','land','אמרו ליה אין דזבנן קטינא דארעא','השיבו הן, שקנינו חלקת קרקע קטנה','רב פפא ורב הונא בריה דרב יהושע',note='תשובה משותפת והנמקתה',composition='composite')
C('10b:6','rava_application','קרי עלייהו אשריהם לצדיקים שמגיע אליהם כמעשה הרשעים שבעולם הזה בעולם הזה','רבא החיל עליהם את דרשת אשרי הצדיקים בעולם הזה','רבא',note='התרחשות חוזרת של הדרשה, לא נושא חדש')
E('10b:6','study_answer','studied','q_study','answer');E('10b:6','wealth_answer','land','q_wealth','answer');E('10b:6','wealth_application','land','rava_application','support');E('10b:6','repeat_rava','rava_application','rava_good','quotation')
Q('10b:7','q_paths','מאי דכתיב','כיצד ישרים דרכי ה׳ וצדיקים ילכו בם ופושעים יכשלו בם?','רבי יוחנן', ['דווח על ידי רבה בר בר חנה'])
C('10b:7','pesach_good','זה שאכלו לשום מצוה צדיקים ילכו בם','אוכל פסח לשם מצוה מדגים צדיקים ילכו בם','רבי יוחנן',mode='challenged',note='המשל הראשון נדחה כמשל מתאים בהמשך; לא שלילת ערך אכילה לשם מצוה')
C('10b:7','pesach_bad','זה שאכלו לשום אכילה גסה ופושעים יכשלו בם','אוכל פסח לשם אכילה גסה מוצע כפושעים יכשלו בם','רבי יוחנן',mode='rejected',note='ריש לקיש דוחה כינוי רשע למשל זה')
T('10b:7','report_yohanan','אמר רבה בר בר חנה אמר רבי יוחנן','רבי יוחנן','רבה בר בר חנה',['pesach_good','pesach_bad','q_paths'])
E('10b:7','pesach_good_answer','pesach_good','q_paths','answer');E('10b:7','pesach_bad_answer','pesach_bad','q_paths','answer')
Q('10b:8','q_wicked','רשע קרית ליה','האם אתה קורא לו רשע?','ריש לקיש')
C('10b:8','still_pesach','נהי דלא עביד מצוה מן המובחר פסח מי לא קאכיל','אף שלא עשה מצוה מן המובחר, הרי אכל פסח','ריש לקיש',note='נימוק לדחיית הכינוי פושע, לא שלילת כל מצוה',composition='composite')
C('10b:8','wife_example','זה שנזדמנה לו אשתו צדיקים ילכו בם','מי שנזדמנה לו אשתו מוצע כצדיקים ילכו בם','ריש לקיש',mode='challenged',note='משל חלופי נדחה כשני דרכים ולא דרך אחת',unc=['המשך אלא מיוחס לריש לקיש לפי הרצף'])
C('10b:8','sister_example','וזה שנזדמנה לו אחותו ופושעים יכשלו בם','מי שנזדמנה לו אחותו מוצע כפושעים יכשלו בם','ריש לקיש',mode='challenged',note='דחיית התאמת המשל אינה הכרעה חדשה במעמד האיש',unc=['ייחוס המשך לריש לקיש לפי הרצף'])
E('10b:8','wicked_objects','q_wicked','pesach_bad','objection');E('10b:8','still_support','still_pesach','q_wicked','support');E('10b:8','wife_answer','wife_example','q_paths','answer');E('10b:8','sister_answer','sister_example','q_paths','answer')
Q('10b:9','q_one_path','מי דמי','האם משל אשתו ואחותו דומה לדרך אחת?')
C('10b:9','two_paths','אנן קאמרינן חדא דרך והכא שני דרכים','הפסוק עניינו דרך אחת, ואילו המשל שני דרכים',note='דחיית התאמת המשל הקודם',composition='composite')
C('10b:9','daughters_intent','הן שנתכוונו לשם מצוה צדיקים ילכו בם','בנות לוט שנתכוונו לשם מצוה מדגימות צדיקים ילכו בם',note='המשל השלישי; כוונה מיוחסת במקור ולא כלל היתר')
C('10b:9','lot_intent','הוא שנתכוון לשם עבירה ופושעים יכשלו בם','לוט שנתכוון לשם עבירה מדגים ופושעים יכשלו בם',note='כוונתו נבחנת בקושיות10–12',unc=['הדובר של ההצעה השלישית אינו מזוהה במפורש'])
E('10b:9','two_paths_reason','two_paths','q_one_path','support');E('10b:9','two_paths_objects','q_one_path','wife_example','objection');E('10b:9','two_paths_objects2','q_one_path','sister_example','objection');E('10b:9','daughters_answer','daughters_intent','q_paths','answer');E('10b:9','lot_answer','lot_intent','q_paths','answer')
Q('10b:10','q_lot_good','ודלמא הוא נמי לשם מצוה הוא מכוין','שמא גם לוט התכוון למצוה?')
C('10b:10','verse_evil','כל הפסוק הזה לשם עבירה נאמר','כל הפסוק הזה נאמר לשם עבירה','רבי יוחנן',note='נימוק דרשני לכוונת לוט; פרטי ההשוואות בפסוק הבא')
E('10b:10','lot_good_objects','q_lot_good','lot_intent','objection');E('10b:10','evil_answer','verse_evil','q_lot_good','answer')
# Preserve every distinct verbal analogy and the received citation anomaly.
for k,q,meaning in [('lift','וישא לוט (בראשית לט, ז) ותשא אשת אדניו את עיניה','וישא לוט נקשר לותשא אשת אדוניו את עיניה'),('eyes','את עיניו (בראשית לד, ד) ויאמר שמשון [וגו\'] אותה קח לי כי היא ישרה בעיני','את עיניו נקשר לדברי שמשון כי היא ישרה בעיני'),('see','וירא (בראשית לד, ב) וירא אותה שכם בן חמור','וירא נקשר לוירא אותה שכם'),('loaf','את כל ככר הירדן (משלי ו, כו) כי בעד אשה זונה עד ככר לחם','ככר הירדן נקשר לככר לחם בדרשת אשה זונה'),('drink','כי כלה משקה (הושע ב, ז) אלכה אחרי מאהבי נותני לחמי ומימי צמרי ופשתי שמני ושקויי','כלה משקה נקשר לרשימת נותני מאהבי בהושע')]:
 C('10b:11','analogy_'+k,q,meaning,note='צירוף לשונות הדרשה, לא זהות אירועים היסטורית',unc=['ציטוט שמשון מסומן במקור בראשית לד ד; לא תוקן בשקט','ייחוס פירוט הפסוקים לרבי יוחנן מהמשך10 בלבד; קול מפרש אינו שם מפורש'],composition='composite');E('10b:11','support_'+k,'analogy_'+k,'verse_evil','support')
Q('10b:12','q_coerced','והא מינס אניס','והרי לוט היה אנוס?')
C('10b:12','awareness','שבשכבה לא ידע אבל בקומה ידע','בשכבה לא ידע, אבל בקומה ידע','רבי יוסי בר רבי חוני',note='פירוש הניקוד על וי״ו שבקומה של הבכירה',composition='composite')
T('10b:12','reciter','תנא משום רבי יוסי בר רבי חוני','רבי יוסי בר רבי חוני','תנא',['awareness'],['תנא הוא תפקיד מדווח לא שם חכם מזוהה'])
Q('10b:12','q_done','ומאי ה"ל למעבד מאי דהוה הוה','מה היה לו לעשות, מה שהיה היה?')
C('10b:12','no_second_drink','דלפניא אחרינא לא איבעי ליה למישתי','לערב הבא לא היה לו לשתות',note='תשובה ממקדת אחריות בלילה הבא, לא ידיעה בשכיבה הראשונה')
E('10b:12','coerced_objects','q_coerced','lot_intent','objection');E('10b:12','awareness_answers','awareness','q_coerced','answer');E('10b:12','done_objects','q_done','awareness','objection');E('10b:12','second_answer','no_second_drink','q_done','answer')
Q('10b:13','q_brother','מאי דכתיב','מה פירוש אח נפשע מקרית עוז ומדינים כבריח ארמון?','רבה')
C('10b:13','lot_left','זה לוט שפירש מאברהם','אח נפשע מקרית עוז הוא לוט שפירש מאברהם','רבה')
C('10b:13','strife','שהטיל מדינים בין ישראל לעמון','לוט הטיל מדינים בין ישראל לעמון','רבה',note='פירוש ומדינים כבריח ארמון')
C('10b:13','ammon_verse',"לא יבא עמוני ומואבי בקהל ה'",'הכתוב אוסר ביאת עמוני ומואבי בקהל ה׳',note='מקור מובא לדרשת מדינים; לא הרחבת פרטי הדין')
E('10b:13','lot_left_answer','lot_left','q_brother','answer');E('10b:13','strife_answer','strife','q_brother','answer');E('10b:13','ammon_support','ammon_verse','strife','support')
Q('10b:14','q_separate','מאי דכתיב','מה פירוש לתאוה יבקש נפרד ובכל תושיה יתגלע?',unc=['דרש רבא ואיתימא רבי יצחק; אין הכרעת זהות הדורש'])
C('10b:14','desire_lot','לתאוה יבקש נפרד זה לוט שנפרד מאברהם','לתאוה יבקש נפרד הוא לוט שנפרד מאברהם',note='דרשה בשם רבא ואיתימא רבי יצחק',unc=['שתי חלופות ייחוס ולא שני אומרים מוסכמים'])
C('10b:14','shame','שנתגלה קלונו בבתי כנסיות ובבתי מדרשות','קלונו של לוט מתגלה בבתי כנסיות ובבתי מדרשות',note='פירוש בכל תושיה יתגלע',unc=['נוסח (ובכל) [בכל] נשמר; רבא ואיתימא רבי יצחק'],composition='composite')
C('10b:14','ammon_forever','עמוני ומואבי אסורין איסור עולם','עמוני ומואבי אסורים איסור עולם',note='משנה מצוטטת כטעם גילוי הקלון',composition='composite')
for k in ['q_separate','desire_lot','shame']:
 put('10b:14','variant_'+k,'attributions',{'surface':"רבא ואיתימא ר' יצחק",'role':'speaker','candidates':['רבא','רבי יצחק'],'scope':'חלופות מסירת הדרשה; לא הכרעה ולא אמירה משותפת','transmission_chain':[]},"דרש רבא ואיתימא ר' יצחק",[ix[k]],['ייחוס חלופי לא מוכרע'])
E('10b:14','desire_answer','desire_lot','q_separate','answer');E('10b:14','shame_answer','shame','q_separate','answer');E('10b:14','forever_support','ammon_forever','shame','support')
C('10b:15','tamar','תמר זנתה יצאו ממנה מלכים ונביאים','תמר זנתה ויצאו ממנה מלכים ונביאים','עולא',note='דוגמת תוצאה בסוגיית הכוונה',composition='composite')
C('10b:15','zimri','זימרי זינה נפלו כמה רבבות מישראל','זימרי זינה ונפלו כמה רבבות מישראל','עולא',note='ניגוד תוצאות לתמר',composition='composite')
C('10b:15','greater','גדולה עבירה לשמה ממצוה שלא לשמה','מוצע שעבירה לשמה גדולה ממצוה שלא לשמה','רב נחמן בר יצחק',mode='rejected',note='ניסוח גדולה מתוקן לכמצוה ב16; לא מחיקת כל הרעיון')
C('10b:15','yael_verse','תבורך מנשים יעל אשת חבר הקיני מנשים באהל תבורך','יעל מבורכת מנשים באהל',note='פסוק ראיה לטענה המושווית בהמשך; אין פסק היתר כללי')
Q('10b:15','q_tents','מאן נינהו נשים באהל','מיהן נשים באהל?')
C('10b:15','matriarchs','שרה רבקה רחל ולאה','נשים באהל הן שרה רבקה רחל ולאה',note='תשובת זיהוי אנונימית',composition='composite')
E('10b:15','tamar_zimri','tamar','zimri','analogy','editorial_reconstruction');E('10b:15','yael_support','yael_verse','greater','support');E('10b:15','matriarchs_answer','matriarchs','q_tents','answer')
Q('10b:16','q_greater','איני','האם עבירה לשמה גדולה ממצוה שלא לשמה?')
C('10b:16','rav_practice','לעולם יעסוק אדם בתורה ובמצות אפילו שלא לשמה','לעולם יעסוק אדם בתורה ובמצוות אפילו שלא לשמה','רב',note='מובא על ידי רב יהודה; אינו רב יהודה כמחזיק הדעה')
C('10b:16','rav_motive','שמתוך שלא לשמה בא לשמה','מתוך שלא לשמה בא לשמה','רב',note='נימוק ההנחיה')
T('10b:16','rav_chain','רב יהודה אמר רב','רב','רב יהודה',['rav_practice','rav_motive'])
C('10b:16','equal','אימא כמצוה שלא לשמה','יש לומר שעבירה לשמה כמצוה שלא לשמה',note='תיקון השוואה מגדולה לכמצוה; קול מתקן אנונימי')
E('10b:16','motive_support','rav_motive','rav_practice','support');E('10b:16','rav_objects','rav_practice','greater','objection');E('10b:16','question_objects','q_greater','greater','objection');E('10b:16','equal_answer','equal','q_greater','answer');E('10b:16','equal_replaces','equal','greater','qualification')
C('10b:17','seven','שבע בעילות בעל אותו רשע באותה שעה','אותו רשע בעל שבע בעילות באותה שעה','רבי יוחנן',note='דיווח דרשני על סיסרא לפי ההקשר, לא אימות היסטורי',unc=['סיסרא אינו נקוב כאן בשמו'])
C('10b:17','fell_verse','בין רגליה כרע נפל שכב וגו\'','בפסוק נאמר בין רגליה כרע נפל שכב וגו׳',note='ראיה למניין הדרשני, וגו׳ אינו הוספת לשון שלא במקור')
Q('10b:17','q_benefit','והא קא מיתהניא מעבירה','והרי היא נהנית מן העבירה?')
C('10b:17','evil_good','אפילו טובתם של רשעים רעה היא אצל צדיקים','אפילו טובתם של רשעים רעה אצל צדיקים','רבי שמעון בן יוחאי',note='דווח על ידי רבי יוחנן; תשובה לקושיית ההנאה')
T('10b:17','yohanan_rashbi','אמר רבי יוחנן משום רבי שמעון בן יוחאי','רבי שמעון בן יוחאי','רבי יוחנן',['evil_good'])
E('10b:17','fell_support','fell_verse','seven','support');E('10b:17','benefit_objects','q_benefit','equal','objection','editorial_reconstruction');E('10b:17','evil_benefit_answer','evil_good','q_benefit','answer')
C('10b:18','rav_practice_repeat','לעולם יעסוק אדם בתורה ובמצות אפילו שלא לשמה','לעולם יעסוק אדם בתורה ובמצוות אפילו שלא לשמה','רב',note='התרחשות שנייה נפרדת מן הציטוט16')
C('10b:18','rav_motive_repeat','שמתוך שלא לשמה בא לשמה','מתוך שלא לשמה בא לשמה','רב',note='התרחשות נימוק חוזרת')
C('10b:18','balak_reward','שבשכר מ"ב קרבנות שהקריב בלק הרשע זכה ויצתה ממנו רות','בשכר ארבעים ושניים קרבנות שהקריב בלק הרשע יצאה ממנו רות','רב',note='נימוק מדווח בהמשך המימרה, לא אימות גנאלוגי')
T('10b:18','rav_chain_repeat','אמר רב יהודה אמר רב','רב','רב יהודה',['rav_practice_repeat','rav_motive_repeat','balak_reward'],['ייחוס נימוק בלק לפי רצף המימרה'])
C('10b:18','ruth_descent','רות בת בנו של עגלון בן בנו של בלק מלך מואב','רות בת בנו של עגלון בן בנו של בלק מלך מואב','רבי יוסי ברבי חנינא',note='ייחוס גנאלוגי כפי שנמסר, לא דילוג של דורות',composition='composite')
E('10b:18','practice_repeat','rav_practice_repeat','rav_practice','quotation');E('10b:18','motive_repeat','rav_motive_repeat','rav_motive','quotation');E('10b:18','motive_support_repeat','rav_motive_repeat','rav_practice_repeat','support');E('10b:18','balak_support','balak_reward','rav_practice_repeat','support');E('10b:18','genealogy_support','ruth_descent','balak_reward','support')
NOTES={
'10a:20':'דיאלוג נמשך10a19. השמות ליד אמר ליה מוסקים מרצף הדיאלוג; אין אימות מספר טיפות. שני חכמים ועוני משותף, לא מחלוקת ביניהם. החלטת המינוי היא קול המספר.',
'10a:21':'שני משלוחים נשמרים. כמדומין שאלה רטורית הנשלמת בעבדות10b1; אין ניתוק בגבול העמוד.',
'10b:1':'עבדות כניגוד לשררה, ופסוק ראיה. זה סיום המעשה שהחל10a19; המבנה open_left שומר קשר למבנה קודם בלי שכתוב עבר.',
'10b:2':'ריב״ז ראשי תיבות לא הורחבו. שני קל וחומר רטוריים נשמרים כשאלות ולא יוחס להם דין קרבן זדון שלא כתוב.',
'10b:3':'רבא בריה דרבה אינו רבא בלי הפטרונימיקון. שתי מובאות אשר הן קושיה, שינוי לשון הוא תשובה אנונימית.',
'10b:4':'הבחנת עולם הבא ועולם הזה נשמרת בכל צלע. הדרשה הראשונה מאותגרת בהמשך; לא נפסקה כעיקר ללא קריאת5.',
'10b:5':'רבא מקשה על מניעת שני עולמות ומציע דרשה חלופית. צדיק ורשע ושני מופעי עולם הזה אינם הוחלפו.',
'10b:6':'שתי שאלות ושתי תשובות. אין הראשון נבחר בקיזוז הנכון; אין השני בתוך דזבנן אינו מוחלף. רב פפא ורב הונא בריה דרב יהושע עונים יחד ואין מחלוקת.',
'10b:7':'רבה בר בר חנה מדווח בשם רבי יוחנן. המשל הראשון נדחה בהתאמת כינוי פושע, לא בהכחשת מצות אוכל לשמה.',
'10b:8':'ריש לקיש דוחה רשע משום שפסח אכל אף לא מן המובחר. המשל השני נפרך9 על שתי דרכים; אין להסיק פסק אחריות חדש למשל אחותו.',
'10b:9':'מי דמי דוחה את התאמת המשל הקודם. אין שם מפורש לדובר המשל השלישי; בנות לוט ולוט מובחנים בכוונה ונבחנים10–12.',
'10b:10':'ספק כוונת לוט אינו מסקנה. רבי יוחנן משיב כל הפסוק לשם עבירה; ההשוואות הלשוניות מובאות11.',
'10b:11':'חמש השוואות מילוליות נפרדות נשמרות. מראה מקום בראשית לד ד ליד שמשון הוא כפי המקור, ללא תיקון. פרטי ההשוואות אינם זהות היסטורית של האירועים.',
'10b:12':'אנוס מול ידיעה בקימה; ניקוד וי״ו בבכירה. התשובה האחרונה נוגעת להימנעות משתייה בלילה הבא ולא לידיעה בשכיבה הראשונה. תנא הוא מדווח בלתי מזוהה.',
'10b:13':'רבה, לא רבא. שני חלקי דרשה וראיית עמוני ומואבי; אין הרחבת דין קהל מעבר ללשון.',
'10b:14':'רבא ואיתימא רבי יצחק חלופות לא אמירה משותפת ולא זהות מוכרעת; (ובכל) [בכל] נשמר. המשנה מקור גילוי קלון.',
'10b:15':'עולא ותמר/זמרי אינם רב נחמן בר יצחק ויעל. גדולה היא הצעה המתוקנת16; נשים באהל מזוהות בתשובה נפרדת, ללא פסק היתר עבירה כללי.',
'10b:16':'רב יהודה מדווח בשם רב, לא מחזיק חלופי של הדעה. אימא כמצוה מתקן גדולה ממצוה. ההנחיה לעסוק שלא לשמה והנימוק נשמרים בנפרד.',
'10b:17':'רבי יוחנן עצמו דורש מניין שבע; תשובת הנאה בשם רבי שמעון בן יוחאי. אין ערבוב מחזיק ודובר. המקור אותו רשע; זיהוי סיסרא הקשרי בלבד.',
'10b:18':'חזרה נפרדת על אמר רב יהודה אמר רב16, לא מחיקה כדופליקט. מ״ב קרבנות ושרשרת רות בת בנו של עגלון בן בנו של בלק נשמרים.19–11a2 ממשיכים שכר כוונה; אין להם קרדיט ליבה.'}
ZEROS={('10a:21','edges'):'המעברים הנרטיביים אינם קשתות טיעון נוספות; קשת תשובה לשאלת השררה נרשמת עם תשובתה10b1.',('10b:1','questions'):'עבדות והפסוק משיבים לשאלה10a21; אין שאלה חדשה בגוף המקור כאן.',('10b:11','questions'):'רשימת השוואות פסוקים משיבה להנחה10; אין ניסוח שאלה חדש בפסוק זה.',('10b:18','questions'):'מימרה, נימוק קרבנות וגנאלוגיה בלא לשון שאלה חדשה; לא שוחזרה שאלה מלאכותית.'}
obs=[]
for ref in refs:
 sid=byref[ref]['id'];passes=[]
 for layer in r.LAYERS:
  found=[x for x in p['records'] if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])]
  ids=[x['id'] for x in found]
  if not ids:assert (ref,layer) in ZEROS,(ref,layer)
  rationale=(('נבדקו '+layer+': '+ '; '.join((x['content'].get('proposition') or x['content'].get('formulation') or x['content'].get('title') or x['content'].get('textual_voice') or x['content'].get('surface') or x['content'].get('local_status') or x['content'].get('relation') or '') for x in found)) if ids else ZEROS[(ref,layer)])+' '+NOTES[ref]
  cell={'segment_id':sid,'layer':layer,'extraction_state':'completed','extraction_result':'records_found' if ids else 'none_found_after_pass','record_ids':ids,'rationale':rationale};p['coverage'].append(cell)
  passes.append({'layer':layer,'record_ids':ids,'result':cell['extraction_result'],'observation':rationale,'evidence_quotes':list(dict.fromkeys(e['quote'] for x in found for e in x['evidence'] if e['segment_id']==sid)),'independent_review':False})
 obs.append({'ref':'Horayot '+ref,'segment_id':sid,'text_sha256':byref[ref]['text_sha256'],'source_evidence':[ev(ref)],'observation':NOTES[ref],'passes':passes,'provenance':'Producer original-source review; not fresh reader380 output'})
assert len(p['coverage'])==160
# Preserve uncertainty across argument edges, without invented identity resolutions.
for rec in p['records']:
 if rec['layer']=='edges':rec['uncertainty']=list(dict.fromkeys(rec['uncertainty']+[u for k in ['source_id','target_id'] for u in known[rec['content'][k]]['uncertainty']]))
candidate=r.validate_apply(base,p,ss,j);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph];ch=r.sha(r.encoded(candidate));assert set(r.report(candidate,ss)['completed_by_layer'].values())=={321}
s=r.empty()
for h in base['proposals']:
 raw=(J/'proposals'/f'{h}.json').read_bytes();assert r.sha(raw)==h;old=s['proposals'];s=r.validate_apply(s,json.loads(raw),ss,j);s['proposals']=old+[h]
assert len(base['proposals'])==18 and r.encoded(s)==r.encoded(base)
replayed=r.validate_apply(s,p,ss,j);replayed['proposals']=s['proposals']+[ph];assert r.encoded(replayed)==r.encoded(candidate)
assert all(x in candidate['records'] for x in base['records']) and all(x in candidate['coverage'] for x in base['coverage'])
source=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nezikin/Horayot/Hebrew/Wikisource Talmud Bavli.json');assert r.sha(source.read_bytes())==j['source_sha256'];src=r.read(source)
for coord in auth['source_coordinates']:
 page,num=coord['source_index'];t=src['text'][page][num];seg=byref[coord['ref'].split()[1]];assert t==seg['text'] and r.sha(t.encode())==coord['text_sha256']
oldmap={x['id']:x for x in base['records']};deps=[]
for rec in p['records']:
 content=rec['content'];targets=set(rec['links'])|{v for k,v in content.items() if k in ['source_id','target_id','question_id','claim_id'] and v};deps.append({'id':rec['id'],'dependencies':sorted(targets),'external':[{'id':x,'record_sha256':r.sha(r.encoded(oldmap[x]))} for x in sorted(targets) if x in oldmap]})
findings=[{'id':'HC7-U1','restriction':'Dialogue speakers Gamliel/Joshua inferred from10a19; not independent historical attribution. Ocean-drop claim and star context are reported narrative, not scientific verification.'},{'id':'HC7-U2','restriction':'ריב״ז acronym not expanded; רבא בריה דרבה distinct from רבא, רבה distinct from רבא. Rav Yehuda transmits Rav; no Rav/Shmuel dispute inferred.'},{'id':'HC7-U3','restriction':'Rejected parable fit and rejected superiority wording do not erase retained propositions. גדולה→כמצוה preserved; no practical permission for transgression generalized.'},{'id':'HC7-U4','restriction':'Rava or Rabbi Isaac alternate attribution retained. Samson verse citation anomaly preserved literally. Anonymous continuations and named reported authority remain distinct; no historical source-chain completeness claimed.'},{'id':'HC7-U5','restriction':'Grouped statements explicitly composite; chronology and theology narrative not externally certified. Every16/18 repeated Rav occurrence preserved. Context10b19–11a20 earns no extra core credit.'},{'id':'HC7-U6','restriction':'Inherited open_right structure retained historically; new open_left continuation records its local closure without rewriting earlier structure. Current intention unit open_right because19–11a2 continues reward theme.'}]
for name,value in [('proposal.json',p),('candidate_snapshot.json',candidate),('source_pass_observations.json',obs),('dependency_closure.json',deps),('findings.json',findings),('SCOPE.json',{'core_refs':auth['core_refs'],'core_count':20,'read_context':'Horayot10a18–11a20','context_credit':0,'source_sha256':j['source_sha256'],'source_coordinates':auth['source_coordinates']}),('DETACHED_REPLAY.json',{'pass_exact':True,'historical_proposals':18,'detached_proposals':1,'base':bh,'proposal_sha256':ph,'candidate_sha256':ch,'canonical_writes':0,'completed_by_layer':r.report(candidate,ss)['completed_by_layer']})]:r.immutable(O/name,r.encoded(value))
r.immutable(O/'AUTHORIZATION.json',A.read_bytes());qual=Path('F:/Sefaria_QA/horayot_cycle6_20261202/v2/promoted/AUTHORIZATION.json');r.immutable(O/'INHERITED_QUALIFICATIONS.json',qual.read_bytes())
receipt={'status':'DETACHED_FROZEN_AWAITING_READER380_AND_COMPARATOR','frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'producer':p['execution'],'owner':p['owner'],'epoch':3,'base':bh,'proposal_sha256':ph,'candidate_sha256':ch,'source_sha256':j['source_sha256'],'schema_sha256':j['schema_sha256'],'protocol_sha256':j['protocol_sha256'],'runner_sha256':r.sha((R/'research/bavli_production_v1/runner.py').read_bytes()),'authority_sha256':r.sha(A.read_bytes()),'records':len(p['records']),'coverage_cells':160,'observations':20,'actual_completed':301,'candidate_completed':321,'canonical_mutations':0,'git_mutations':0,'reader_materials_accessed':False,'new_source_credit':0,'ml_eligible':False,'admission':False};r.immutable(O/'PREPARATION_RECEIPT.json',r.encoded(receipt));r.immutable(O/'build.py',Path(__file__).read_bytes());r.immutable(O/'hash_manifest.json',r.encoded({x.name:r.sha(x.read_bytes()) for x in O.iterdir() if x.is_file()}));assert r.sha(r.encoded(r.current(J)))==bh;print(json.dumps(receipt,ensure_ascii=False,indent=2));print('MANIFEST',r.sha((O/'hash_manifest.json').read_bytes()))
