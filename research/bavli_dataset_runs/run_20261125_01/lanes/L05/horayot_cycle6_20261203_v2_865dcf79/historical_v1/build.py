from pathlib import Path
import json,importlib.util,datetime
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');OUT=Path('F:/Sefaria_QA/horayot_cycle6_20261202');JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=mod('runner',ROOT/'research/bavli_production_v1/runner.py');j,ss=r.load(JOB);state=r.current(JOB);base=r.sha(r.encoded(state));assert base=='56ff06916a963ebe9675d4e96df2e888b939a632bf4f87881115933deaded4f6';assert r.read(JOB/'OWNER.json')==dict(owner='/root/horayot_prepare_20261130',epoch=3)
ct=r.read(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')
for path,h in ct['production_files'].items():assert r.sha((ROOT/path).read_bytes())==h
AUTH=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/HORAYOT_CYCLE6_DETACHED_AUTHORIZATION_20261202.json');assert r.sha(AUTH.read_bytes())=='1a857b7572cc2f313b41fd9c2e81934053eb923787167c6aa3e367aa2b254ef9'
byref={s['ref'].split()[1]:s for s in ss.values()};refs=['9b:12']+[f'10a:{n}' for n in range(1,20)];assert len(refs)==20
p={k:j[k] for k in ['schema_version','tractate','source_sha256','protocol_sha256','schema_sha256']};p.update(owner='/root/horayot_prepare_20261130',epoch=3,execution=dict(route='interactive_agent',agent_id='/root/horayot_prepare_20261130',model_id=None),records=[],coverage=[],open_tails=state['open_tails'][:]);idx={};known={x['id']:x for x in state['records']}
def ev(ref,quote=None):
 s=byref[ref];q=s['text'] if quote is None else quote;a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def put(ref,key,layer,content,quote=None,links=None,unc=None,origin='source_paraphrase'):
 rid='hor20261202c6_'+ref.replace(':','_')+'_'+key;assert rid not in known
 x=dict(id=rid,layer=layer,evidence=[ev(ref,quote)],content=content,origin=origin,uncertainty=unc or [],links=links or [],supersedes=None);p['records'].append(x);known[rid]=x;idx[key]=rid;return rid
def Q(ref,key,quote,question,conditions=[],voice='סתמא',reconstructed=False,unc=None):
 u=put(ref,key+'_u','utterances',dict(textual_voice=voice,discourse_role='שאלה או קושיה מקומית',composition='atomic'),quote,unc=unc)
 a=put(ref,key+'_a','attributions',dict(surface=voice,role='anonymous' if voice=='סתמא' else 'speaker',candidates=[] if voice=='סתמא' else [voice],scope=question,transmission_chain=[]),quote,[u],unc)
 return put(ref,key,'questions',dict(formulation=question,question_origin='editorial_reconstruction' if reconstructed else 'explicit',conditions=conditions,answer_set_status='partial'),quote,[u,a],unc,origin='editorial_inference' if reconstructed else 'source_paraphrase')
def C(ref,key,quote,prop,holder,mode,conditions,status,q=None,voice=None,unc=None):
 voice=voice or holder or 'סתמא';u=put(ref,key+'_u','utterances',dict(textual_voice=voice,discourse_role=status,composition='atomic'),quote,unc=unc)
 c=put(ref,key,'claims',dict(proposition=prop,conditions=conditions,scope='Horayot '+ref,assertion_mode=mode),quote,[u],unc)
 put(ref,key+'_a','attributions',dict(surface=holder or voice,role='position_holder' if holder else 'anonymous',candidates=[holder] if holder else [],scope=prop,transmission_chain=[]),quote,[c],unc)
 put(ref,key+'_p','positions',dict(holder_candidates=[holder] if holder else [],claim_id=c,question_id=q,conditions=conditions,local_status=status),quote,[c]+([q] if q else []),unc)
 return c
def E(ref,key,src,tar,rel,quote=None,explicit='source_explicit'):
 return put(ref,key,'edges',dict(source_id=src,target_id=tar,relation=rel,explicitness=explicit),quote,[src,tar],origin='source_paraphrase' if explicit=='source_explicit' else 'editorial_inference')
for key,rs,title,boundary in [('s_retirement',refs[:5],'ייתור המשנה ומקורות חיוב משיח ונשיא לאחר העברה','closed'),('s_mishnah',refs[5:7],'חטא לפני המינוי והגדרת נשיא','closed'),('s_prior',refs[7:13],'שתי דרשות קודמות: ניסיונות קל וחומר ופירכות','closed'),('s_decree',refs[13:18],'לכשיחטא ולא גזרה; בירור נגעי אונסין','closed'),('s_service',refs[18:],'נשיא שנצטרע ועבדות השררה; מעשה הספינה נמשך','open_right')]:
 rid=put(rs[0],key,'structure',dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference');known[rid]['evidence']=[ev(x) for x in rs]
 if boundary!='closed':p['open_tails'].append(rid)
E('9b:12','continue_retirement','hor20261202c5_9b_11_s_retirement',idx['s_retirement'],'continuation',explicit='editorial_reconstruction')
# The question straddles the folio boundary; both source fragments remain evidence.
q=Q('9b:12','q_redundancy',None,'אם משיח שעבר ואחר כך חטא מביא פר, למה צריך לומר שחטא ואחר כך עבר מביא פר?',['הפתיחה ב9b12 והשלמת השאלה ב10a1; ארבעת מקרי המשנה9b11'])
for rid in [q,q+'_u',q+'_a']:known[rid]['evidence'].append(ev('10a:1','ואח"כ חטא מביא פר חטא ואח"כ עבר ממשיחותו צריכא למימר'))
a=C('10a:1','retired_priest_premise','ואח"כ חטא מביא פר','משיח שעבר ממשיחותו ואחר כך חטא מביא פר',None,'asserted',['עבר קודם החטא; תחילת המשפט9b12'],'דין המשנה המשמש הנחה לשאלת הייתור',q)
for rid in [a,a+'_u',a+'_a',a+'_p']:known[rid]['evidence'].insert(0,ev('9b:12','השתא יש לומר עבר ממשיחותו'))
b=C('10a:1','prince_order_reason','משום דקתני גבי נשיא דכי עבר מנשיאותו ואח"כ חטא כהדיוט מייתי','אצל הנשיא נשנה שעבר ואחר כך חטא מביא כהדיוט',None,'asserted',['הבחנת סדר הזמנים אצל נשיא היא נימוק לעריכת המשנה'],'נימוק לתשובת הייתור, לא ביטול אחד מדיני המשיח',q)
c=C('10a:1','paired_teaching','אהכי תני גבי משיח [חטא ואח"כ עבר] מביא פר','לכן נשנה אצל המשיח שגם חטא ואחר כך עבר מביא פר',None,'asserted',['הקבלה לנשיא בעריכת המשנה; השלמת הסוגריים נשמרת'],'תשובה מקומית לשאלת ייתור',q)
E('10a:1','premise_support_question',a,q,'support');E('10a:1','prince_support_answer',b,c,'support');E('10a:1','paired_answer',c,q,'answer');E('10a:1','premise_matches_previous','hor20261202c5_9b_11_priest_retire_then_sin',a,'quotation')
q=Q('10a:2','q_retirement_source','מנא ה"מ','מנין הדין שמשיח מביא חטאתו משעבר?',['הדין במי שעבר ואחר כך חטא לפי הקשר המשנה'])
a=C('10a:2','priest_retirement_verse','דתנו רבנן (ויקרא ד, ג) והקריב על חטאתו מלמד שמביא חטאתו משעבר','ברייתא דורשת והקריב על חטאתו לרבות חטאת המשיח משעבר',None,'asserted',['משיח לאחר העברה; לא השוואת נשיא בכל סדר זמנים'],'מקור מפורש; הצורך בדרשה מתבאר3',q,voice='ברייתא אנונימית')
E('10a:2','verse_answers',a,q,'answer');E('10a:2','verse_support_previous',a,'hor20261202c5_9b_11_priest_retire_then_sin','support')
a=C('10a:3','prince_act_premise','ומה נשיא שמביא בשגגת מעשה אין מביא חטאתו משעבר','נשיא מביא בשגגת מעשה ואינו מביא חטאת נשיא כאשר חטא משעבר',None,'asserted',['השוואה לצורך קל וחומר; אינו פטור מכל קרבן כהדיוט'],'הנחת קל וחומר, אינה נדחית עם תוצאתו',voice='ברייתא אנונימית')
b=C('10a:3','priest_instruction_premise','משיח שאין מביא בשגגת מעשה אלא על העלם דבר עם שגגת מעשה','משיח אינו מביא על שגגת מעשה לבדה אלא בהעלם דבר עם שגגת מעשה',None,'asserted',['תנאי חטאת משיח המושווה לנשיא'],'הנחת קל וחומר נשמרת',voice='ברייתא אנונימית')
c=C('10a:3','exclude_retired_hypothesis','משיח שאין מביא בשגגת מעשה אלא על העלם דבר עם שגגת מעשה [לא] כ"ש','אפשר היה ללמוד בקל וחומר שמשיח לא יביא חטאתו משעבר',None,'rejected',['תוצאת קל וחומר אלמלא ריבוי הכתוב; [לא] נשמר'],'תוצאה שנשללת על ידי והקריב, לא הנחותיה',voice='ברייתא אנונימית')
d=C('10a:3','priest_verse_rebuttal','תלמוד לומר והקריב על חטאתו מלמד שמביא על חטאתו משעבר','והקריב על חטאתו מלמד שמשיח מביא חטאתו משעבר',None,'asserted',['ריבוי בניגוד לתוצאת קל וחומר המוצעת'],'סיום דרשת הברייתא',idx['q_retirement_source'],voice='ברייתא אנונימית')
E('10a:3','prince_support_kal',a,c,'support');E('10a:3','priest_support_kal',b,c,'support');E('10a:3','verse_rejects_exclusion',d,c,'objection');E('10a:3','repeat_answers',d,idx['q_retirement_source'],'answer')
q=Q('10a:4','q_prince_retired','ונייתי נמי נשיא מק"ו','האם נלמד גם שנשיא מביא חטאתו משעבר בקל וחומר?',['היפוך ההשוואה אחרי ריבוי המשיח'])
a=C('10a:4','priest_inclusion_premise','ומה משיח שאין מביא בשגגת מעשה מביא חטאת משעבר','משיח שאין מביא בשגגת מעשה לבדה מביא חטאת משעבר',None,'asserted',['הנחת הקל וחומר ההפוך'],'דין מוסכם המשמש בסיס להצעה',q)
b=C('10a:4','prince_act_second','נשיא שמביא חטאת בשגגת מעשה','נשיא מביא חטאת בשגגת מעשה',None,'asserted',['הנחה שנייה לקל וחומר ההפוך'],'הבדל בתנאי החיוב, נשמר לאחר דחיית ההצעה',q)
c=C('10a:4','prince_retired_hypothesis','אינו דין שמביא חטאתו משעבר','מוצע שנשיא יביא חטאת נשיא גם משעבר',None,'rejected',['מסקנת קל וחומר המוגבלת בכתוב'],'הצעה שנשללת, לא פסק',q)
d=C('10a:4','prince_verse_limit','תלמוד לומר (ויקרא ד, כב) אשר נשיא יחטא כשהוא נשיא אין כשהוא הדיוט לא','אשר נשיא יחטא מחייב חטאת נשיא כשחטא בנשיאות ולא כשחטא כהדיוט',None,'asserted',['החטא לאחר ההעברה; אין שלילת חיוב כהדיוט'],'תשובה וסייג מפורש לקל וחומר',q)
E('10a:4','priest_support_prince',a,c,'support');E('10a:4','act_support_prince',b,c,'support');E('10a:4','limit_rejects',d,c,'objection');E('10a:4','limit_answers',d,q,'answer');E('10a:4','limit_support_previous',d,'hor20261202c5_9b_11_prince_retire_then_sin','support')
a=C('10a:5','before_appointment','חטאו עד שלא נתמנו ואח"כ נתמנו הרי אלו כהדיוטות','מי שחטאו לפני המינוי ואחר כך נתמנו דינם כהדיוטות',None,'conditional',['משיח ונשיא לפי הקשר המשנה; חטא לפני המינוי'],'דעת המשנה האנונימית לפני דברי רבי שמעון',voice='משנה אנונימית')
b=C('10a:5','shimon_known_before','ר"ש אומר אם נודע להם עד שלא נתמנו חייבים','רבי שמעון מחייב אם נודע להם לפני המינוי','רבי שמעון','conditional',['חטא לפני המינוי וגם ידיעה לפני המינוי'],'חלופת ידיעה ראשונה בדעת רבי שמעון',voice='משנה המצטטת רבי שמעון')
c=C('10a:5','shimon_known_after','ומשנתמנו פטורים','רבי שמעון פוטר אם נודע להם לאחר שנתמנו','רבי שמעון','conditional',['חטא לפני המינוי, ידיעה לאחר המינוי; המשך אמר ר״ש'],'חלופת ידיעה שנייה; אין פטור גורף מחטא לאחר מינוי',voice='המשך דברי רבי שמעון במשנה')
E('10a:5','shimon_qualifies',c,a,'qualification');E('10a:5','knowledge_distinction',b,c,'distinction')
q=Q('10a:6','q_prince_definition','איזהו נשיא','איזהו נשיא במשנה?',['לענין חטאת נשיא'])
a=C('10a:6','prince_is_king','זה מלך','הנשיא כאן הוא מלך',None,'asserted',['הגדרת נשיא לחטאת'],'מענה מפורש להגדרת המשנה',q,voice='משנה אנונימית')
b=C('10a:6','king_no_superior',"שנאמר (ויקרא ד, כב) מכל מצות ה' אלהיו שאין על גביו אלא ה' אלהיו",'נשיא הוא מי שאין על גביו אלא ה׳ אלהיו',None,'asserted',['דרשת ה׳ אלהיו להגדרת המלך'],'מקור ההגדרה; אין ייחוס למלך מסוים',q,voice='משנה אנונימית')
E('10a:6','king_answers',a,q,'answer');E('10a:6','criterion_support_king',b,a,'support')
q=Q('10a:7','q_prior_source','מה"מ','מנין שאין חיוב המשרה על חטאים שקדמו למינוי?',['מקור הדין הקודם; אינו הסבר מלא לתנאי ידיעה של רבי שמעון'])
a=C('10a:7','priest_prior_verse','דתנו רבנן (ויקרא ד, ג) אם הכהן המשיח יחטא (לאשמת) פרט לקודמות','אם הכהן המשיח יחטא מוציא חטאים שקדמו למינוי',None,'asserted',['חטאת משיח מיוחדת ולא מחיקת דין כהדיוט'],'פתיחת דרשת הברייתא; הצורך בכתוב מתבאר8–9',q,voice='ברייתא אנונימית')
E('10a:7','prior_verse_answers',a,q,'answer');E('10a:7','prior_support_mishnah',a,idx['before_appointment'],'support')
a=C('10a:8','prince_no_prior_premise','ומה נשיא שמביא בשגגת מעשה אין מביא על הקודמות','נשיא מביא בשגגת מעשה ואינו מביא חטאת נשיא על קודמות',None,'asserted',['הנחת השוואה למשיח'],'הנחה נשמרת אף שניסיון ההוכחה נפרך',voice='ברייתא אנונימית')
b=C('10a:8','priest_no_act_premise','משיח שאין מביא אלא על העלם דבר עם שגגת מעשה','משיח מביא רק על העלם דבר עם שגגת מעשה',None,'asserted',['הנחה שנייה בהשוואה לקודמות'],'הבדל תנאי החיוב נשמר',voice='ברייתא אנונימית')
c=C('10a:8','priest_prior_kal','אינו דין שלא יביא על הקודמות','מוצע ללמוד בקל וחומר שמשיח אינו מביא על קודמות',None,'challenged',['המסקנה נכונה לפי הכתוב; תוקף לימודה מקל וחומר נפרך9'],'ניסיון הוכחה שאינו מספיק, לא דין שנדחה',voice='ברייתא אנונימית')
E('10a:8','prince_prior_support',a,c,'support');E('10a:8','priest_condition_support',b,c,'support')
a=C('10a:9','retirement_difference','לא אם אמרת בנשיא שכן אין מביא חטאתו משעבר תאמר במשיח שמביא חטאתו משעבר','יש לפרוך: נשיא אינו מביא חטאתו משעבר, ואילו משיח מביא',None,'asserted',['הבדל הפוגע בקל וחומר של8'],'פירכה לטיעון, לא שלילת המסקנה ההלכתית',voice='ברייתא אנונימית')
b=C('10a:9','priest_prior_possible','הואיל ומביא חטאתו משעבר יביא על הקודמות','אלמלא הכתוב היה אפשר שמשיח המביא משעבר יביא גם על קודמות',None,'rejected',['אפשרות בעקבות פירכת הקל וחומר'],'אפשרות נשללת בדרשת המשיח יחטא',voice='ברייתא אנונימית')
c=C('10a:9','priest_prior_final','תלמוד לומר המשיח יחטא חטא כשהוא משיח מביא כשהוא הדיוט אינו מביא','חיוב חטאת משיח הוא כשחטא כשהוא משיח ולא כשהיה הדיוט',None,'asserted',['מעמד בעת החטא; דיני הידיעה של רבי שמעון לא הוכרעו כאן'],'מסקנת הכתוב אחרי פירכת ההוכחה',idx['q_prior_source'],voice='ברייתא אנונימית')
E('10a:9','difference_objects_kal',a,idx['priest_prior_kal'],'objection');E('10a:9','difference_support_possibility',a,b,'support');E('10a:9','verse_rejects_prior',c,b,'objection');E('10a:9','final_answers_prior',c,idx['q_prior_source'],'answer')
a=C('10a:10','prince_prior_verse','ותניא נמי גבי נשיא כה"ג (ויקרא ד, כב) אשר נשיא יחטא פרט לקודמות','ברייתא מקבילה דורשת אשר נשיא יחטא להוציא קודמות',None,'asserted',['חטאת נשיא על חטא לפני המינוי'],'פתיחת דרשה מקבילה בנשיא',idx['q_prior_source'],voice='ברייתא אנונימית')
E('10a:10','parallel_priest',a,idx['priest_prior_verse'],'analogy');E('10a:10','prince_prior_answers',a,idx['q_prior_source'],'answer')
a=C('10a:11','priest_retired_prior_premise','ומה משיח שמביא חטאתו משעבר אינו מביא על הקודמות','משיח מביא משעבר ואינו מביא על קודמות',None,'asserted',['הנחת קל וחומר לנשיא'],'הנחה הנשמרת בפירכה הבאה',voice='ברייתא אנונימית')
b=C('10a:11','prince_retired_no_premise','נשיא שאין מביא חטאתו משעבר','נשיא אינו מביא חטאת נשיא משעבר',None,'asserted',['הנחה שנייה בהוכחת קודמות לנשיא'],'דין בחטאת המשרה; אינו פטור מקרבן כהדיוט',voice='ברייתא אנונימית')
c=C('10a:11','prince_prior_kal','אינו דין שלא יביא על הקודמות','מוצע ללמוד בקל וחומר שנשיא אינו מביא על קודמות',None,'challenged',['תוקף ההוכחה נפרך12; המסקנה נשארת מהכתוב'],'ניסיון הוכחה שנזקק לכתוב',voice='ברייתא אנונימית')
E('10a:11','priest_prior_support_kal',a,c,'support');E('10a:11','prince_retired_support_kal',b,c,'support')
a=C('10a:12','act_difference','מה למשיח שכן אין מביא בשגגת מעשה תאמר בנשיא שמביא בשגגת מעשה','פירכה: משיח אינו מביא בשגגת מעשה לבדה ונשיא מביא',None,'asserted',['הבדל בתנאי החיוב הפוגע בהוכחת11'],'פירכה להוכחה ולא למסקנת הכתוב',voice='ברייתא אנונימית')
b=C('10a:12','prince_prior_possible','הואיל ומביא בשגגת מעשה יביא על הקודמות','אפשר היה שנשיא המביא בשגגת מעשה יביא גם על קודמות',None,'rejected',['הצעה בעקבות פירכת הקל וחומר'],'אפשרות שנשללת בכתוב אשר נשיא יחטא',voice='ברייתא אנונימית')
c=C('10a:12','prince_prior_final','תלמוד לומר אשר נשיא יחטא שחטא והרי הוא נשיא ולא שחטא ועודהו הדיוט','אשר נשיא יחטא מחייב חטאת נשיא על חטא בנשיאות ולא חטא בהדיוטותו',None,'asserted',['קודם המינוי; אין מחיקת חיוב כהדיוט'],'מסקנת דרשת קודמות לנשיא',idx['q_prior_source'],voice='ברייתא אנונימית')
E('10a:12','act_objects_kal',a,idx['prince_prior_kal'],'objection');E('10a:12','act_supports_possible',a,b,'support');E('10a:12','verse_rejects_possible',c,b,'objection');E('10a:12','prince_final_answers',c,idx['q_prior_source'],'answer')
q=Q('10a:13','q_decree','יכול גזרה','האם אשר נשיא יחטא משמע גזרה שיחטא?',['אפשרות דרשנית הנשללת בברייתא'],voice='סתמא')
a=C('10a:13','decree_hypothesis','יכול גזרה','מוצעת קריאת הכתוב כגזרה שיחטא',None,'rejected',['אפשרות ולא קביעה שנגזר עליו לחטוא'],'הנחה נשללת; טעם העלאתה נשאל14',q,voice='ברייתא אנונימית')
b=C('10a:13','conditional_priest','ת"ל אם הכהן המשיח יחטא','אם הכהן המשיח יחטא משמש מקור לקריאה מותנית',None,'asserted',['אם מורה לכשיחטא בהשוואה זו'],'מקור התשובה',q,voice='ברייתא אנונימית')
c=C('10a:13','conditional_prince','מה להלן לכשיחטא אף כאן לכשיחטא','כשם שבמשיח הכתוב אומר לכשיחטא כך בנשיא לכשיחטא',None,'asserted',['אין גזרת חטא מן הלשון אשר'],'מסקנת ההשוואה, לא פטור מאחריות',q,voice='ברייתא אנונימית')
E('10a:13','conditional_analogy',b,c,'analogy');E('10a:13','conditional_answer',c,q,'answer');E('10a:13','conditional_objects_decree',c,a,'objection')
q=Q('10a:14','q_why_decree','אמר מר יכול גזרה גזרה מהיכא תיתי','מהיכן תעלה האפשרות של גזרה?',['שאלה על ההוה אמינא, לא חזרה לקבלתה'])
E('10a:14','why_targets_hypothesis',q,idx['decree_hypothesis'],'qualification')
a=C('10a:15','judah_tidings','אמרי אין אשכחן דכתיב (ויקרא יד, לד) ונתתי נגע צרעת בבית ארץ אחוזתכם בשורה היא להם שנגעים באים עליהם דברי רבי יהודה','רבי יהודה דורש ונתתי נגע צרעת כבשורה שנגעים באים עליהם','רבי יהודה','asserted',['דברי רבי יהודה בברייתת נגעי בתים'],'דעה מובאת כמקור לאפשרות גזרה; לא פסיקת הדובר בשם רבי יהודה',idx['q_why_decree'],voice='סתמא המצטטת ברייתא ורבי יהודה')
b=C('10a:15','shimon_oness','רבי שמעון אומר פרט לנגעי אונסין','רבי שמעון דורש פרט לנגעי אונסין','רבי שמעון','asserted',['משמעות אונסין נבחנת16 ומתפרשת בשתי חלופות17'],'דעה מצוטטת שאינה נדחית; היקפה דורש בירור',voice='סתמא המצטטת ברייתא ורבי שמעון')
c=C('10a:15','decree_analogy_reason','לאו אמר רבי יהודה בשורה הכא נמי אימא גזרה היא','כמו שרבי יהודה אומר בשורה היה מקום לומר כאן גזרה',None,'hypothetical',['נימוק להוה אמינא בלבד; אינו חזרה ממסקנת לכשיחטא'],'מסביר מדוע נצרך אם',idx['q_why_decree'])
d=C('10a:15','if_required','הלכך כתיב אם','לכן נכתב אם לשלול את קריאת הגזרה',None,'asserted',['סיום תשובה לשאלת מקור ההוה אמינא'],'מסקנה מקומית השומרת על התנאי',idx['q_why_decree'])
E('10a:15','judah_analogy_reason',a,c,'analogy');E('10a:15','reason_answers_why',c,idx['q_why_decree'],'answer');E('10a:15','reason_support_if',c,d,'support');E('10a:15','if_preserves_conditional',d,idx['conditional_prince'],'support')
q=Q('10a:16','q_oness','ולרבי שמעון נגעי אונסין מי לא מטמו','וכי לרבי שמעון נגעי אונסין אינם מטמאים?',['בירור היקף פרט לנגעי אונסין מול ברייתא'])
E('10a:16','oness_question_targets',q,idx['shimon_oness'],'qualification')
a=C('10a:16','negaim_from_speech','והא תניא (ויקרא יג, ב) אדם כי יהיה מן הדבור ואילך','ברייתא דורשת אדם כי יהיה לטומאת נגעים מן הדיבור ואילך',None,'asserted',['הברייתא מובאת כדי להגיע להנחת נגעים מטמאים באונס17'],'דין הזמן אינו נדחה עם ההוכחה המוצעת',voice='ברייתא אנונימית מצוטטת')
b=C('10a:16','both_impurities','טמא בזב וטמא בנגעים','טימא בזב וטימא בנגעים',None,'asserted',['בסיס ההשוואה בין תחומי הטומאה'],'הנחת ההיקש המוצע',voice='ברייתא אנונימית מצוטטת')
c=C('10a:16','zav_from_speech','מה זב מן הדבור ואילך','טומאת זב היא מן הדיבור ואילך',None,'asserted',['דין הזב כהנחה להעברת גבול הזמן'],'הנחה נשמרת לאחר הפירכה',voice='ברייתא אנונימית מצוטטת')
d=C('10a:16','time_analogy','אף נגעים מן הדבור ואילך','מוצע ללמוד מזב שגם נגעים מן הדיבור ואילך',None,'challenged',['הוכחת דין הזמן בדרך השוואה; נפרכת17'],'הדין נשאר מן הפסוק אף שההיקש אינו מספיק',voice='ברייתא אנונימית מצוטטת')
E('10a:16','both_support_analogy',b,d,'support');E('10a:16','zav_time_analogy',c,d,'analogy')
a=C('10a:17','zav_no_oness','לא אם אמרת בזב שכן אין מטמא באונס','זב אינו מטמא באונס',None,'asserted',['הנחת הפירכה ללימוד נגעים מזב'],'דין המבחין בין התחומים',voice='ברייתא אנונימית מצוטטת')
b=C('10a:17','negaim_oness','תאמר בנגעים שמטמאין באונס','נגעים מטמאים באונס',None,'asserted',['הנחת הפירכה וגם מקור קושיית רבי שמעון; הגבלות רוחות וכשפים בהמשך'],'אינו מבטל כל קריאת אונסין של רבי שמעון',idx['q_oness'],voice='ברייתא אנונימית מצוטטת')
c=C('10a:17','time_final','תלמוד לומר אדם כי יהיה מן הדבור ואילך','אדם כי יהיה מלמד נגעים מן הדיבור ואילך',None,'asserted',['אחרי פירכת ההשוואה לזב'],'דין זמן מסקנת הכתוב',voice='ברייתא אנונימית מצוטטת')
d=C('10a:17','rava_spirits','רבא אמר פרט לנגעי רוחות','רבא מפרש שהמיעוט הוא נגעי רוחות','רבא','asserted',['פירוש נגעי אונסין בדברי רבי שמעון'],'תשובה ראשונה; אינה שלילת כל נגע שנגרם באונס',idx['q_oness'])
e=C('10a:17','pappa_sorcery','רב פפא אמר פרט לנגעי כשפים','רב פפא מפרש שהמיעוט הוא נגעי כשפים','רב פפא','asserted',['פירוש נגעי אונסין בדברי רבי שמעון'],'תשובה שנייה; אין הכרעה או זהות כפויה בין כשפים ורוחות',idx['q_oness'])
E('10a:17','zav_objects_time',a,idx['time_analogy'],'objection');E('10a:17','negaim_objects_time',b,idx['time_analogy'],'objection');E('10a:17','oness_supports_question',b,idx['q_oness'],'support');E('10a:17','time_verse_supports',c,idx['negaim_from_speech'],'support');E('10a:17','rava_answers',d,idx['q_oness'],'answer');E('10a:17','pappa_answers',e,idx['q_oness'],'answer');E('10a:17','rava_limits_shimon',d,idx['shimon_oness'],'qualification');E('10a:17','pappa_limits_shimon',e,idx['shimon_oness'],'qualification')
a=C('10a:18','illness_initial','תנו רבנן אשר נשיא יחטא פרט לחולה','ברייתא אומרת אשר נשיא יחטא פרט לחולה',None,'challenged',['לשון חולה טעונה צמצום לנשיא שנצטרע'],'ציטוט ראשוני שהיקפו מתברר; לא קביעה שכל מחלה מדיחה',voice='ברייתא אנונימית')
q=Q('10a:18','q_illness','משום דהוה ליה חולה אידחי ליה מנשיאותיה','האם עצם מחלתו מדיחה אותו מן הנשיאות?',['קושיה על קריאה רחבה של פרט לחולה'])
b=C('10a:18','leprous_prince','אמר רב אבדימי בר חמא פרט לנשיא שנצטרע','רב אבדימי בר חמא מפרש פרט לנשיא שנצטרע','רב אבדימי בר חמא','asserted',['צרעת דווקא בביאור החולה; אין זיהוי הדובר כרב'],'תשובה מצמצמת לברייתא',q)
c=C('10a:18','king_leprosy_verse',"שנאמר (מלכים ב טו, ה) וינגע ה' את המלך ויהי מצורע עד יום מותו וישב בבית החפשית ויותם בן המלך על הבית",'הכתוב מספר שהמלך היה מצורע עד יום מותו, ישב בבית החפשית ויותם בנו על הבית','רב אבדימי בר חמא','asserted',['פסוק מובא כראיה למקרה נשיא שנצטרע'],'ראיית הפסוק בתשובת רב אבדימי בר חמא',q,voice='רב אבדימי בר חמא המצטט פסוק')
d=C('10a:18','service_inference','מדקאמר בבית החפשית מכלל דעד השתא עבד הוה','מן בית החפשית מסיקים שעד עתה היה עבד',None,'asserted',['ביאור אחר ציטוט הפסוק; המשך סיפור הספינה10a19–10b1 מבהיר שירות ציבורי'],'הסקה מדרשית אנונימית; אינה עבדות קניינית של המלך')
E('10a:18','illness_question_objects',q,a,'objection');E('10a:18','leprosy_answers',b,q,'answer');E('10a:18','leprosy_limits',b,a,'qualification');E('10a:18','verse_supports_leprosy',c,b,'support');E('10a:18','verse_supports_service',c,d,'support')
a=C('10a:19','voyage_provisions',"כי הא דר' גמליאל ורבי יהושע הוו אזלי בספינתא בהדי דר' גמליאל הוה פיתא בהדי רבי יהושע הוה פיתא וסולתא שלים פיתיה דר' גמליאל סמך אסולתיה דרבי יהושע",'בסיפור רבי גמליאל ורבי יהושע נסעו בספינה; לגמליאל לחם וליהושע לחם וסולת; כשכלה לחם גמליאל נסמך על סולת יהושע',None,'asserted',['דיווח סיפורי, לא הוראה הלכתית; הקדמה להמחשת שירות הציבור בהמשך'],'פתיחת מעשה שנמשך מעבר לגבול הכיסוי',voice='מספר אנונימי')
q=Q('10a:19','q_provisions','אמר ליה מי הוה ידעת דהוה לן עכובא כולי האי דאיתית סולתא','האם ידעת שיהיה לנו עיכוב כזה ולכן הבאת סולת?',['גמליאל שואל ליהושע לפי רצף המזון בסיפור; השם אינו חוזר באמר ליה'],voice='רבי גמליאל',unc=['ייחוס השואל מתוך רצף הסיפור, לא שם מפורש ליד אמר ליה'])
b=C('10a:19','star_report','אמר ליה כוכב אחד לשבעים שנה עולה ומתעה את (הספינות) [הספנים]','יהושע משיב שכוכב עולה אחת לשבעים שנה ומתעה את הספינות/הספנים','רבי יהושע','asserted',['דברי הדמות המסופרת; שתי צורות הטקסט נשמרות; אין זיהוי אסטרונומי'],'מענה סיפורי לשאלה, לא אימות מדעי של המחזור',q,unc=['ייחוס המשיב מתוך רצף אמר ליה; נוסח הספינות/הספנים אינו מוכרע'])
c=C('10a:19','possible_star','ואמרתי שמא יעלה ויתעה [אותנו]','יהושע אומר שחשב שמא יעלה הכוכב ויתעה אותנו','רבי יהושע','hypothetical',['חשש מוקדם אפשרי המסביר הכנת סולת, לא ידיעה שהאירוע אכן יקרה'],'שמא נשמר כאפשרות פנימית בתוך תשובת הדמות',q,unc=['ייחוס המשיב מתוך ההקשר; [אותנו] תוספת מסומנת במקור'])
E('10a:19','star_answers',b,q,'answer');E('10a:19','possibility_answers',c,q,'answer');E('10a:19','star_supports_precaution',b,c,'support');E('10a:19','story_illustrates_service',a,idx['service_inference'],'analogy',explicit='editorial_reconstruction')
# Explicitly retain the interpretation limit on the unfinished illustrative edge.
known[idx['story_illustrates_service']]['uncertainty']=['כי הא פותח המחשה; זיקת עבדות מתבררת רק10a20–10b1. הספינה כשלעצמה אינה הוכחת המסקנה.']
NOTES={
'9b:12':'פתיחת השתא יש לומר נקטעת בגבול הדף; השאלה והנחת עבר ממשיחותו נשמרות עם ראיות10a1 ולא מומצא מענה במקטע הקצר. אין חלוקת דוברים בגלל מעבר הדף. מבנה ממשיך את ארבעת מקרי9b11.',
'10a:1':'נבדקו הנחת עבר ואז חטא, שאלת ייתור חטא ואז עבר, מקרה הנשיא כהדיוט ונימוק ההקבלה במשנה. ההסבר עריכתי ומשאיר את כל ארבעת הדינים. [חטא ואח״כ עבר] נשמר כטקסט מסומן, לא השלמה סמויה.',
'10a:2':'מנא הני מילי מובחן מן הברייתא; והקריב על חטאתו מחייב משיח משעבר לפי סדר הזמנים9b11. אין שלילה של כהדיוט אצל הנשיא ואין העברת דרשה זו לכל קודם מינוי. דרשת3 חוזרת כהופעה נפרדת.',
'10a:3':'שתי הנחות הוקלדו: נשיא בשגגת מעשה ואינו בחטאת משרתו משעבר; משיח בהעלם דבר עם שגגת מעשה. רק תוצאת הקל וחומר לפטור משיח משעבר נדחית; והקריב הוא תשובת הכתוב. [לא] אינו נמחק.',
'10a:4':'הקל וחומר ההפוך נשען על חיוב משיח משעבר ועל שגגת מעשה בנשיא. המסקנה המוצעת נדחית באשר נשיא יחטא. כשהוא הדיוט לא הוא שלילת חטאת נשיא, לא פטור מוחלט; כיוון ההשוואה נשמר.',
'10a:5':'הדעה האנונימית כהדיוטות נבדלה משתי חלופות רבי שמעון לפי זמן הידיעה. פטור לאחר מינוי מותנה בחטא קודם מינוי. דרשות7–12 אינן פותרות כאן את מלוא דין הידיעה של רבי שמעון.',
'10a:6':'איזהו נשיא היא שאלה מפורשת במשנה, זה מלך תשובה, ואין על גביו אלא ה׳ אלהיו הוא קריטריון הפסוק. אין זיהוי למלך היסטורי או ייחוס לחכם נקוב.',
'10a:7':'מה״מ ופתיחת ברייתת המשיח מובחנות. פרט לקודמות פוטר מחטאת המשרה בחטא קודם מינוי, לא מוחק דין כהדיוט. נבדקה ההמשך8–9 המצריכה פסוק למרות ניסיון קל וחומר.',
'10a:8':'הנחות נשיא בשגגת מעשה ואינו על הקודמות ומשיח רק בהעלם דבר הוקלדו בנפרד. ניסיון ההוכחה מסומן מאותגר ולא דין הפטור עצמו כדחוי;9 פורכת את ההשוואה.',
'10a:9':'הבדל משעבר פורֵך את ההוכחה של8 ומאפשר הוה אמינא של חיוב משיח על קודמות. זו נדחית בפסוק; אין ביטול ההבדל עצמו. כל שלושת שלבי הטיעון מקושרים.',
'10a:10':'ותניא נמי פותח הופעה מקבילה בנשיא, לא המשך מילולי של דרשת המשיח. קשת האנלוגיה מציינת מקבילות דרשנית בלבד; אין ייחוס היסטורי או מסירה בין תנאים.',
'10a:11':'הנחות משיח מביא משעבר ואינו על קודמות ונשיא אינו משעבר הוקלדו. הוכחת פטור קודמות לנשיא נפרכת12 אך הדין נשאר מן הכתוב. אין החלפת כיוון ההשוואה של8.',
'10a:12':'שגגת מעשה מפריכה את הקל וחומר של11 ומעלה אפשרות חיוב קודמות. אשר נשיא יחטא שולל את האפשרות ולא את הנחת ההבדל. סיום יחידת קודמות, בלי הכרע חדש בדין ידיעה של5.',
'10a:13':'יכול גזרה נשמר כהוה אמינא שנשללת, ואם הכהן משמש מקור לכשיחטא בנשיא. שלוש יחידות וטיעון האנלוגיה נפרדים; אין אמירה שנגזר חטא על נשיא.',
'10a:14':'אמר מר חוזר על ההוה אמינא ושואל מנין להעלות גזרה. אין טענה הלכתית חדשה או תשובה עד15; הקשת מכוונת להנחה של13 ולא לשלילת התנאי הסופית.',
'10a:15':'רבי יהודה בעל דרשת בשורה ורבי שמעון בעל מיעוט אונסין נפרדים מן סתמא המסבירה למה צריך אם. ההשוואה לבשורה מסבירה אפשרות בלבד ולא חוזרת לקבלת גזרה. קושיית16 נוגעת להיקף אונסין.',
'10a:16':'נבדקו קושיית רבי שמעון, דין מן הדיבור, טומאת שני התחומים, זמן הזב וניסיון העברת זמן לנגעים. מקור התמיהה הוא ההנחה בנגעים מטמאים באונס שב17; דין הזמן אינו נדחה עם ההיקש.',
'10a:17':'אין מטמא באונס בזב ומטמאים באונס בנגעים הם שני צדדי פירכה, והשני תומך בקושיה16. הכתוב מחזיר דין מן הדיבור. רבא ורב פפא מציעים רוחות וכשפים בהתאמה; אין שיבוץ כרב, זהות כפויה או יישוב לא פליגי.',
'10a:18':'פרט לחולה בקריאה רחבה מאותגר. רב אבדימי בר חמא מצמצם לצרעת עם פסוק המלך ויותם; אינו רב עצמו. מדקאמר הוא קול הסקה שלא נכפה לשם החכם, ועבדות כאן מתבארת בשירות הציבור בהמשך10b1.',
'10a:19':'פרטי המזון וההסתמכות, שאלת גמליאל ותשובת יהושע נבדקו מול רצף הסיפור. השמות באמר ליה משוחזרים מההקשר; שמא נשמר כאפשרות בתוך תשובה. הספינות/הספנים ו[אותנו] נשמרים; אין זיהוי כוכב. המחשת עבדות נשלמת10b1 בלי כיסוי נוסף.'}
ZERO_NOTES={
('10a:3','questions'):'הברייתא מציעה שיכול והלא דין ולא שאלה עצמאית חדשה מעבר מנא ה״מ2; ההנחה והמסקנה נדחית מוקלדות כטענות.',
('10a:5','questions'):'משנה פוסקת כהדיוטות ותנאי ידיעה של רבי שמעון; אין לשון שאלה ולא הוכנסה שאלת דין משוחזרת.',
('10a:8','questions'):'אינו דין מסיים ניסיון קל וחומר מוקלד כטענה מאותגרת; אין שאלת שואל עצמאית נוספת.',
('10a:9','questions'):'לא אם אמרת ופירכת משעבר מוקלדות כפירכה וטענות, והפסוק מחובר לשאלת המקור7; אין שאלה נוספת.',
('10a:10','questions'):'ותניא נמי היא ברייתא מקבילה ולא שאלה; התשובה מחוברת לשאלת המקור7.',
('10a:11','questions'):'אינו דין הוא הצעת הוכחה משפטית; הוקלדה כטענה מאותגרת ולא כהתרחשות שאלה נוספת.',
('10a:12','questions'):'מה למשיח היא פירכת ההשוואה וההצעה, מוקלדת בטענות וקשתות; אינה שאלה נוספת נפרדת משאלת המקור.',
('10a:14','claims'):'גזרה מהיכא תיתי שואלת על אפשרות קודמת; אין כאן טענה חיובית או מסקנה עצמאית חדשה.',
('10a:14','positions'):'אין קביעה נוספת מעבר לשאלה על הוה אמינא; אין יצירת עמדת גזרה חדשה כאילו התקבלה.',
('10a:15','questions'):'אמרי משיב לשאלה14 ומצטט שתי דעות; לאו אמר רבי יהודה הוא נימוק לתשובה, לא שאלה עצמאית נוספת.',
('10a:17','questions'):'הפירכה, הכתוב ושני פירושי אונסין הם תשובות וטענות; השאלה שאליה הם משיבים נמצאת16.'}
# Do not promote inferred voices to named historical transmission chains.
for record in p['records']:
 if record['layer']=='edges':record['uncertainty']=list(dict.fromkeys(record['uncertainty']+[u for k in ['source_id','target_id'] for u in known.get(record['content'][k],{}).get('uncertainty',[])]))
observations=[]
for ref in refs:
 sid=byref[ref]['id'];recs=[x for x in p['records'] if any(e['segment_id']==sid for e in x['evidence'])];passes=[]
 for layer in r.LAYERS:
  selected=[x for x in recs if layer=='reconciliation' or x['layer']==layer];found=[x['id'] for x in selected]
  details={
   'structure':lambda: 'גבולות המבנה שנבדקו: '+'; '.join(x['content']['title']+' / '+x['content']['boundary'] for x in selected),
   'utterances':lambda:'קולות ותפקידים מקומיים: '+'; '.join(x['content']['textual_voice']+': '+x['content']['discourse_role'] for x in selected),
   'claims':lambda:'הטענות נבדקו בתנאיהן ובשלבן: '+'; '.join(x['content']['proposition']+' ['+x['content']['assertion_mode']+']' for x in selected),
   'attributions':lambda:'ייחוס שנבדק: '+'; '.join(x['content']['surface']+' / '+x['content']['role']+' / '+','.join(x['content']['candidates']) for x in selected),
   'questions':lambda:'שאלות שנמצאו: '+'; '.join(x['content']['formulation'] for x in selected),
   'positions':lambda:'מעמד מקומי ותנאים: '+'; '.join(x['content']['local_status']+'; '+','.join(x['content']['conditions']) for x in selected),
   'edges':lambda:'נבדקו כיוון וקצות הקשתות: '+'; '.join(x['content']['source_id']+' '+x['content']['relation']+' '+x['content']['target_id'] for x in selected),
   'reconciliation':lambda:'בדיקת השמטות, התאמת הראיות, הייחוסים והמעמד אחרי המשך המקור: '+NOTES[ref]
  }
  rationale=details[layer]() if found else ZERO_NOTES.get((ref,layer))
  assert rationale,(ref,layer,'Need actual zero observation')
  if layer!='reconciliation':rationale+=' '+NOTES[ref]
  p['coverage'].append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if found else 'none_found_after_pass',record_ids=found,rationale=rationale))
  passes.append(dict(layer=layer,record_ids=found,result='records_found' if found else 'none_found_after_pass',evidence_quotes=list(dict.fromkeys(e['quote'] for x in selected for e in x['evidence'] if e['segment_id']==sid)),observation=rationale,independent_review=False))
 observations.append(dict(ref='Horayot '+ref,segment_id=sid,text_sha256=byref[ref]['text_sha256'],source_evidence=[ev(ref)],observation=NOTES[ref],passes=passes,provenance='Producer original-source examination and reconciliation; not source-reader349 review'))
assert len(p['coverage'])==160
candidate=r.validate_apply(state,p,ss,j);ph=r.sha(r.encoded(p));candidate['proposals']=state['proposals']+[ph]
gate=ROOT/'research/bavli_integration_release_v2/admission.py';assert r.sha(gate.read_bytes())=='85f4deb9c8a7b4c4a08f386dd680d1610441cdcdd922e50e008e633f6ea2c9e3';a=mod('admission',gate);check=a.check_prerequisites(candidate['coverage'],list(ss));scopecheck=a.check_prerequisites(p['coverage'],[byref[x]['id'] for x in refs]);assert check['pass'] and scopecheck['extraction_complete'] and len(check['completed_intersection'])==301
s=r.empty()
for h in state['proposals']:
 raw=(JOB/'proposals'/f'{h}.json').read_bytes();assert r.sha(raw)==h;prev=s['proposals'];s=r.validate_apply(s,json.loads(raw),ss,j);s['proposals']=prev+[h]
assert r.encoded(s)==r.encoded(state);replayed=r.validate_apply(s,p,ss,j);replayed['proposals']=s['proposals']+[ph];assert r.encoded(replayed)==r.encoded(candidate)
oldmap={x['id']:x for x in state['records']};newmap={x['id']:x for x in candidate['records']};assert all(newmap[k]==v for k,v in oldmap.items())
oldcov={(x['segment_id'],x['layer']):x for x in state['coverage']};newcov={(x['segment_id'],x['layer']):x for x in candidate['coverage']};assert all(newcov[k]==v for k,v in oldcov.items())
SOURCE=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nezikin/Horayot/Hebrew/Wikisource Talmud Bavli.json');assert r.sha(SOURCE.read_bytes())==j['source_sha256'];original=r.read(SOURCE)
for ref in refs:
 page,num=ref.split(':');pageidx=(int(page[:-1])-1)*2+(page[-1]=='b');assert original['text'][pageidx][int(num)-1]==byref[ref]['text']
occurrences=[]
for x in p['records']:
 for evidence in x['evidence']:
  text=ss[evidence['segment_id']]['text'];quote=evidence['quote'];starts=[];start=0
  while True:
   start=text.find(quote,start)
   if start<0:break
   starts.append(start);start+=1
  assert evidence['start_char'] in starts
  occurrences.append(dict(record_id=x['id'],layer=x['layer'],segment_id=evidence['segment_id'],quote=quote,selected_start=evidence['start_char'],selected_end=evidence['end_char'],all_matching_starts=starts,semantic_target=x['content'],context_window=text[max(0,evidence['start_char']-50):evidence['end_char']+50]))
# Manual audit focus: repeated temporal clauses have full distinctive prefixes;
# 9b12/10a1 evidence spans split sentences and no other occurrence is substituted.
findings=[dict(id='HC6-U1',refs=['Horayot 9b:12','Horayot 10a:1'],restriction='One question crosses folio; both exact fragments retained. Bracketed chronology preserved. No artificial speaker change at folio boundary.'),dict(id='HC6-U2',refs=['Horayot 10a:5','Horayot 10a:7','Horayot 10a:12'],restriction='Prior-offense verse discussion does not settle all Shimon knowledge-time reasoning here. No forced anonymous Mishnah attribution to Shimon.'),dict(id='HC6-S1',refs=['Horayot 10a:8','Horayot 10a:9','Horayot 10a:11','Horayot 10a:12'],restriction='Rejected proof route distinguished from retained legal conclusion; both premises and objection edges preserved in each reverse comparison.'),dict(id='HC6-U3',refs=['Horayot 10a:15','Horayot 10a:17'],restriction='Judah and Shimon quoted holders distinct from anonymous explanatory voice. Rava spirits and Pappa sorcery remain alternative explanations without forced identity, conflict or reconciliation.'),dict(id='HC6-U4',refs=['Horayot 10a:18','Horayot 10a:19'],restriction='Rav Avdimi bar Hama is not Rav. Service inference speaker left anonymous. Story illustrates service only with10a20–10b1 continuation; no independent claim that the opening voyage proves it.'),dict(id='HC6-U5',refs=['Horayot 10a:19'],restriction='Dialogue speaker mapping contextual; star cycle reported by Joshua only, no astronomy verification or star identity; nested shema and textual variants retained.'),dict(id='HC6-P1',restriction='All287/305/331/345 and earlier qualifications remain binding; originalwrong-occurrencev1 and direct-base repair lineage are not rewritten. Five readerzero omissions remain; no blindagreement or independentzero certification.'),dict(id='HC6-P2',restriction='Source349 premature source exposure and pause/resume chronology preserved by signed rootauthorization. No349 annotations/comparison accessed; producer notes are not independent review.'),dict(id='HC6-L1',restriction='Rhetorical proof formulations are claims/edges rather than additional question objects where source has no independent question turn; zero cells disclose that representation choice. Typed graph does not claim complete historical transmission.' )]
qual=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126/research/bavli_dataset_runs/run_20261125_01/lanes/L05/horayot_cycle5_20261202_v2_56ff0691/QUALIFICATION_INSTRUCTIONS.json');assert r.sha(qual.read_bytes())=='042453f2d940a3d39e18e40abde43ff52e57b4e4ae9339bca67df63e5b4ddaaf';r.immutable(OUT/'INHERITED_QUALIFICATION_INSTRUCTIONS.json',qual.read_bytes());r.immutable(OUT/'DETACHED_AUTHORIZATION.json',AUTH.read_bytes())
scopefile=Path('F:/Sefaria_QA/readiness_20261202_cycle6/L05_horayot/SCOPE.json');assert r.sha(scopefile.read_bytes())=='3b6ce052d8c25a2c33b79bc126f8b260d2fb1533b0e38aaeb7ec783c2a921ec3'
deps=sorted({d for x in p['records'] for d in x['links'] if d in oldmap})
for name,value in [('proposal.json',p),('candidate_snapshot.json',candidate),('source_pass_observations.json',observations),('findings.json',findings),('source_occurrence_semantic_audit.json',dict(checked_original_source_sha256=j['source_sha256'],method='Exact text equality and offsets plus manual comparison of authored propositions/conditions with displayed context; string equality alone cannot certify semantics',repeated_quote_rows=[x for x in occurrences if len(x['all_matching_starts'])>1],all_evidence_rows=occurrences,independent_review=False)),('prerequisites_candidate.json',check),('prerequisites_scope.json',scopecheck),('DETACHED_REPLAY.json',dict(pass_exact=True,historical_proposals=len(state['proposals']),detached_proposals=1,base=base,proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(candidate)),canonical_writes=0)),('SCOPE.json',r.read(scopefile)),('dependency_closure.json',dict(new_only=True,supersedes=[],old_records_preserved=len(oldmap),all_old_coverage_unchanged=True,old_open_tails_preserved=True,new_external_dependencies=deps,external_dependency_records=[oldmap[d] for d in deps],context_read='Original9b1–10b19; reread9b11–10b2 directly;10a20–10b1 completes final story with no new core credit',open_boundary='Horayot10a19 story remains open_right through10b1'))]:r.immutable(OUT/name,r.encoded(value))
receipt=dict(status='DETACHED_FROZEN_PROMOTION_NOT_AUTHORIZED',frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),producer=p['execution']['agent_id'],owner=p['owner'],epoch=3,base=base,proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(candidate)),source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],production_commit=ct['production_git_commit'],run_contract_sha256=r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes()),authorization_sha256=r.sha(AUTH.read_bytes()),core_count=20,core_start='Horayot 9b:12',core_end='Horayot 10a:19',records=len(p['records']),coverage_cells=160,zero_cells=[dict(ref=next(x['ref'] for x in ss.values() if x['id']==c['segment_id']),layer=c['layer'],rationale=c['rationale']) for c in p['coverage'] if not c['record_ids']],candidate_intersection=301,actual_intersection=281,next_candidate='Horayot 10a:20',reader349_outputs_accessed=False,provenance='Manual producer source reading and eight-layer extraction; not independent review.',canonical_mutations=0,git_mutations=0,admission_hold=True,ml_eligible=False,files={x.name:r.sha(x.read_bytes()) for x in OUT.glob('*.json')})
r.immutable(OUT/'PREPARATION_RECEIPT.json',r.encoded(receipt));assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==base;print(json.dumps({k:v for k,v in receipt.items() if k not in ['zero_cells','files']},ensure_ascii=False,indent=2))
