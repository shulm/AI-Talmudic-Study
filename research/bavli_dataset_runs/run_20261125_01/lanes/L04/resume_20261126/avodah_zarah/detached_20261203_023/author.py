"""Manual source annotation, exact detached authorization 025. No submit calls."""
import sys,json,hashlib,importlib.util,copy,datetime,traceback
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[7]
# Resolve project by the pinned runner, without changing any canonical files.
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'research/bavli_production_v1/runner.py').exists())
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('production_runner',ROOT/'research/bavli_production_v1/runner.py'); R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah')
A=R.read(OUT/'AUTHORIZATION_025.json'); assert R.sha((OUT/'AUTHORIZATION_025.json').read_bytes())=='b51c40441f9c81adf53305b4a5e18509146fe6f9b74cb259787992c4e90fe97a'
ready=R.read(OUT.parent.parent/'audit/AZ_NEXT20_READINESS_20261203_012/READINESS.json')
for path,h in ready['actual_production_files'].items(): assert R.sha((ROOT/path).read_bytes())==h,path
assert R.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())==ready['contract_sha256']
j,ss=R.load(JOB); base=R.current(JOB); assert R.sha(R.encoded(base))==A['base_snapshot_sha256'];assert R.read(JOB/'OWNER.json')==A['owner']
core=[ss[c['id']] for c in A['core_coordinates']]; byref={r['ref'].replace('Avodah Zarah ',''):r for r in ss.values()}
for c,r in zip(A['core_coordinates'],core): assert all(r[k]==v for k,v in c.items())
assert all(n==195 for n in R.report(base,ss)['completed_by_layer'].values())
records=[]; known={}; notes={}; seq={}
def ev(ref,quote=None):
 r=byref[ref];t=r['text']; q=t if quote is None else quote;a=t.index(q);return dict(segment_id=r['id'],start_char=a,end_char=a+len(q),quote=q)
def add(key,layer,ref,quote,content,links=(),uncertainty=(),origin='source_paraphrase'):
 rid='az025.'+key; assert rid not in known
 evidence=[ev(ref,quote)] if isinstance(ref,str) else [ev(f,q) for f,q in zip(ref,quote)]
 row=dict(id=rid,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=list(uncertainty),links=[known[x]['id'] if x in known else x for x in links]);records.append(row);known[key]=row;return key
def u(key,ref,quote,voice,role,composition='atomic',uncertainty=()):return add(key,'utterances',ref,quote,dict(textual_voice=voice,discourse_role=role,composition=composition),uncertainty=uncertainty)
def c(key,ref,quote,proposition,conditions=(),scope='',mode='asserted',links=(),uncertainty=()):return add(key,'claims',ref,quote,dict(proposition=proposition,conditions=list(conditions),scope=scope or ref,assertion_mode=mode),links,uncertainty)
def a(key,ref,quote,surface,role,scope,candidates=None,chain=()):return add(key,'attributions',ref,quote,dict(surface=surface,role=role,candidates=[surface] if candidates is None else candidates,scope=known[scope]['id'],transmission_chain=list(chain)),[scope])
def q(key,ref,quote,formulation,conditions=(),status='partial'):return add(key,'questions',ref,quote,dict(formulation=formulation,question_origin='explicit',conditions=list(conditions),answer_set_status=status))
def p(key,claim,holder,question=None,status='Locally asserted; no broader halakhic decision inferred.'):
 cr=known[claim]; r=copy.deepcopy(cr); rid='az025.'+key;r.update(id=rid,layer='positions',content=dict(holder_candidates=holder,claim_id=cr['id'],question_id=known[question]['id'] if question else None,conditions=cr['content']['conditions'],local_status=status),links=[cr['id']]+([known[question]['id']] if question else []));records.append(r);known[key]=r

def e(key,ref,quote,src,dst,relation,explicit='source_explicit',uncertainty=()):return add(key,'edges',ref,quote,dict(source_id=known[src]['id'],target_id=known[dst]['id'],relation=relation,explicitness=explicit),[src,dst],uncertainty,origin='editorial_inference' if explicit=='editorial_reconstruction' else 'source_paraphrase')
def st(key,refs,title,boundary='closed',primary=True):return add(key,'structure',refs,[None]*len(refs),dict(title=title,primary=primary,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
st('s_mishnah',['8a:5'],'Festival catalogue, royal deaths and private celebrations')
st('s_calendar',['8a:6','8a:7','8a:8','8a:9'],'Calendar festivals and Adam seasonal-origin narrative')
st('s_sunset',['8a:10','8a:11'],'Adam first sunset, dawn and offered ox')
st('s_dependents',['8a:12','8a:13','8a:14','8a:15','8a:16'],'Festival prohibition for Rome and dependent towns; corroborating sources')
st('s_feast',['8a:17','8a:18','8b:1','8b:2','8b:3'],'Invitation to a gentile wedding feast: derivation, time limits and distinguished guest')
st('s_rome',['8b:4','8b:5','8b:6'],'Kartesim and Roman ascendancy: two conquests and narrative opening','open_right')
# 8a:5: distinguish catalogue, death-dispute and private-day limitation.
u('u5','8a:5',None,'Mishnah: R. Meir, Sages and unattributed concluding rule','Composite festival catalogue and qualified prohibition','composite')
c('c5_catalog','8a:5','ואלו אידיהן של עובדי כוכבים קלנדא וסטרנורא וקרטיסים ויום גנוסיא של מלכיהם ויום הלידה ויום המיתה דברי רבי מאיר','R. Meir lists Kalenda, Saturnura, Kartesim, royal genusia, birth and death days as festivals.',scope='Mishnah festival list; precise scope of דברי רבי מאיר over earlier list not independently resolved.')
c('c5_burn','8a:5','כל מיתה שיש בה שריפה יש בה עבודת כוכבים','The Sages associate a death with idolatry when it involves burning.',['מיתה שיש בה שריפה'])
c('c5_noburn','8a:5','ושאין בה שריפה אין בה עבודת כוכבים','A death without burning lacks the idolatry classification in the Sages rule.',['מיתה שאין בה שריפה'])
c('c5_private','8a:5','אבל יום תגלחת זקנו ובלוריתו ויום שעלה בו מן הים ויום שיצא מבית האסורין ועובד כוכבים שעשה משתה לבנו אינו אסור אלא אותו היום ואותו האיש בלבד','Shaving beard/forelock, coming from sea, leaving prison and making a feast for a son prohibit only that day and that individual.',['one of the enumerated personal celebrations'],scope='Concluding Mishnah rule; restriction applies both to time and person.')
a('a5_meir','8a:5','דברי רבי מאיר','רבי מאיר','position_holder','c5_catalog')
a('a5_sages','8a:5','וחכמים אומרים','חכמים','collective','c5_burn');a('a5_sages2','8a:5','וחכמים אומרים','חכמים','collective','c5_noburn')
a('a5_anon','8a:5','אבל יום תגלחת','unattributed Mishnah voice','anonymous','c5_private',[])
p('p5_meir','c5_catalog',['רבי מאיר']);p('p5_burn','c5_burn',['חכמים']);p('p5_noburn','c5_noburn',['חכמים']);p('p5_private','c5_private',[])
e('e5','8a:5','וחכמים אומרים כל מיתה שיש בה שריפה יש בה עבודת כוכבים ושאין בה שריפה אין בה עבודת כוכבים','c5_noburn','c5_catalog','qualification',uncertainty=['The opposition is specifically the death-day condition; no dispute assigned to all festival names.'])
# 8a:6
u('u6','8a:6',None,'רב חנן בר רבא, followed by mnemonic','Calendar identification and scriptural mnemonic','composite')
c('c6_after','8a:6',"קלנדא ח' ימים אחר תקופה",'Kalenda occupies eight days after the solstice.')
c('c6_before','8a:6',"סטרנורא ח' ימים לפני תקופה",'Saturnura occupies eight days before the solstice.')
c('c6_sign','8a:6',"וסימנך (תהלים קלט, ה) אחור וקדם צרתני וגו'",'אחור וקדם is supplied as a mnemonic for after/before.',scope='Mnemonic, not an independent legal proof.')
a('a6','8a:6','אמר רב חנן בר רבא','רב חנן בר רבא','speaker','u6');p('p6a','c6_after',['רב חנן בר רבא']);p('p6b','c6_before',['רב חנן בר רבא'])
e('e6a','8a:6','וסימנך','c6_sign','c6_after','support','editorial_reconstruction');e('e6b','8a:6','וסימנך','c6_sign','c6_before','support','editorial_reconstruction')
# 8a:7-9 seasonal account
u('u7_n','8a:7','ת"ר לפי שראה אדם הראשון יום שמתמעט והולך','Baraita narrator','Introduces Adam seeing shorter days')
u('u7_a','8a:7','אמר אוי לי שמא בשביל שסרחתי עולם חשוך בעדי וחוזר לתוהו ובוהו וזו היא מיתה שנקנסה עלי מן השמים','Adam within narrated baraita','Fear expressed as possibility, not narrator-endorsed cosmology','composite')
c('c7_fear','8a:7','שמא בשביל שסרחתי עולם חשוך בעדי וחוזר לתוהו ובוהו וזו היא מיתה שנקנסה עלי מן השמים','Adam fears shortening days signal the world darkening and returning to chaos because of his sin, as his sentenced death.',mode='hypothetical',scope='Adam reported initial interpretation; corrected at 8a:8.')
c('c7_fast','8a:7',"עמד וישב ח' ימים בתענית [ובתפלה]",'Adam responds with eight days of fasting [and prayer].',uncertainty=['Bracketed [ובתפלה] retained without textual-witness adjudication.'])
a('a7_n','8a:7','ת"ר','Baraita narrator','anonymous','u7_n',[]);a('a7_adam','8a:7','אדם הראשון','אדם הראשון','speaker','u7_a');p('p7','c7_fear',['אדם הראשון'],status='Narrated initial fear, corrected by seasonal observation in 8a:8; not final teaching.')
e('e7','8a:7',"עמד וישב ח' ימים בתענית [ובתפלה]",'c7_fast','c7_fear','support','editorial_reconstruction', ['Narrative response to fear; support means evidence of his enacted response, not proof his fear is true.'])
u('u8','8a:8',None,'Baraita narrator with Adam quoted','Discovery, annual commemoration and contrasting religious intention','composite')
c('c8_nature','8a:8','כיון שראה תקופת טבת וראה יום שמאריך והולך אמר מנהגו של עולם הוא','At the Tevet solstice Adam sees lengthening days and recognizes the natural seasonal pattern.')
c('c8_eight','8a:8','הלך ועשה שמונה ימים טובים','Adam then makes eight festive days.')
c('c8_year','8a:8','לשנה האחרת עשאן לאלו ולאלו ימים טובים','In the following year Adam marks both sets of days as festivals.')
c('c8_intent','8a:8','הוא קבעם לשם שמים והם קבעום לשם עבודת כוכבים','Adam establishes them for Heaven, whereas they establish them for idolatry.',scope='Contrast of founders/intention; הם remains collective in the source.')
a('a8_adam','8a:8','אמר מנהגו של עולם הוא','אדם הראשון','speaker','c8_nature');a('a8_n','8a:8','הוא קבעם לשם שמים והם קבעום לשם עבודת כוכבים','Baraita narrator','anonymous','c8_intent',[])
p('p8','c8_nature',['אדם הראשון'],status='Narrated corrected seasonal understanding; replaces initial fear.')
e('e8_correct','8a:8','אמר מנהגו של עולם הוא','c8_nature','c7_fear','correction');e('e8_contrast','8a:8','הוא קבעם לשם שמים והם קבעום לשם עבודת כוכבים','c8_intent','c8_year','qualification')
u('u9','8a:9',None,'Anonymous dialectical voice','Creation-season objection and answer','composite')
q('q9','8a:9','אלא למ"ד בניסן נברא העולם הא חזא ליה יומי זוטי ויומי אריכי','If creation was in Nisan, had Adam not already seen short and long days?',['creation in Nisan'])
c('c9_tishri','8a:9','בשלמא למ"ד בתשרי נברא העולם יומי זוטי חזא יומי אריכי אכתי לא חזא','Creation in Tishri explains seeing short days before long ones.',['creation in Tishri'],mode='conditional')
c('c9_nisan','8a:9','הא חזא ליה יומי זוטי ויומי אריכי','On Nisan creation Adam had seen both short and long days.',['creation in Nisan'],mode='challenged')
c('c9_answer','8a:9','דהוי זוטי כולי האי לא חזא','He had not seen days as short as these.',scope='Anonymous answer to Nisan-creation challenge.')
a('a9','8a:9',None,'Anonymous dialectical voice','anonymous','u9',[])
p('p9','c9_answer',[],'q9',status='Local answer preserves the seasonal narrative without choosing a creation date.')
e('e9_ob','8a:9','הא חזא ליה יומי זוטי ויומי אריכי','q9','c7_fear','objection');e('e9_ans','8a:9','דהוי זוטי כולי האי לא חזא','c9_answer','q9','answer')
# 8a:10-11 first sunset and ox
u('u10','8a:10',None,'Baraita narrator quoting Adam','First-night fear, Eve alongside, dawn recognition and sacrifice','composite')
c('c10_fear','8a:10','אמר אוי לי שבשביל שסרחתי עולם חשוך בעדי ויחזור עולם לתוהו ובוהו וזו היא מיתה שנקנסה עלי מן השמים','At his first sunset Adam interprets darkness as punishment for his sin and return to chaos.',scope='Reported initial belief, corrected at dawn; unlike 8a:7 no שמא is printed.')
c('c10_fast','8a:10','היה יושב בתענית ובוכה כל הלילה וחוה בוכה כנגדו','Adam fasts and weeps all night; Eve weeps opposite him.',scope='Eve has no reported speech or fasting here.')
c('c10_dawn','8a:10','כיון שעלה עמוד השחר אמר מנהגו של עולם הוא','At dawn Adam recognizes the natural daily pattern.')
c('c10_ox','8a:10','עמד והקריב שור שקרניו קודמין לפרסותיו','Adam offers an ox whose horns precede its hooves.')
c('c10_verse','8a:10',"שנאמר (תהלים סט, לב) ותיטב לה' משור פר מקרין מפריס",'Psalm 69:32 is cited for the offered ox and horns preceding hooves.',scope='Source-explicit proof quotation.')
a('a10_adam','8a:10','אמר אוי לי','אדם הראשון','speaker','c10_fear');a('a10_dawn','8a:10','אמר מנהגו של עולם הוא','אדם הראשון','speaker','c10_dawn');a('a10_n','8a:10','ת"ר','Baraita narrator','anonymous','u10',[])
p('p10_f','c10_fear',['אדם הראשון'],status='Initial narrated interpretation corrected at dawn.');p('p10_d','c10_dawn',['אדם הראשון'])
e('e10_cor','8a:10','כיון שעלה עמוד השחר אמר מנהגו של עולם הוא','c10_dawn','c10_fear','correction');e('e10_proof','8a:10',"שנאמר (תהלים סט, לב) ותיטב לה' משור פר מקרין מפריס",'c10_verse','c10_ox','support')
u('u11_s','8a:11','ואמר רב יהודה אמר שמואל שור שהקריב אדם הראשון קרן אחת היתה [לו] במצחו שנאמר ותיטב לה\' משור פר מקרין מפריס','Rav Yehuda transmitting Shmuel','One-horn account with verse','composite')
c('c11_one','8a:11','שור שהקריב אדם הראשון קרן אחת היתה [לו] במצחו','Adam offered an ox with one horn on its forehead.',uncertainty=['[לו] preserved as printed.'])
q('q11','8a:11','מקרין תרתי משמע','Does מקרין not imply two horns?')
c('c11_two','8a:11','מקרין תרתי משמע','The cited word seems to mean two horns.',mode='challenged')
c('c11_written','8a:11','אמר רב נחמן בר יצחק מקרן כתיב','Rav Nahman bar Yitzhak answers that the written form is מקרן.',scope='Local orthographic answer; no unprovided manuscript claim.')
a('a11_trans','8a:11','רב יהודה אמר שמואל','רב יהודה','transmitter','c11_one',chain=['רב יהודה','שמואל']);a('a11_holder','8a:11','אמר שמואל','שמואל','position_holder','c11_one');a('a11_anon','8a:11','מקרין תרתי משמע','Anonymous objector','anonymous','q11',[]);a('a11_ans','8a:11','אמר רב נחמן בר יצחק','רב נחמן בר יצחק','speaker','c11_written')
p('p11_one','c11_one',['שמואל'],status='Shmuel reported by Rav Yehuda; orthographic objection answered locally.');p('p11_written','c11_written',['רב נחמן בר יצחק'],'q11')
e('e11_ob','8a:11','מקרין תרתי משמע','q11','c11_one','objection');e('e11_ans','8a:11','מקרן כתיב','c11_written','q11','answer')
# 8a:12-16: dependent towns, explicit competing positions and proofs.
u('u12_m','8a:12','אמר רב מתנה רומי שעשתה קלנדא וכל העיירות הסמוכות לה משתעבדות לה אותן עיירות אסורות או מותרות','רב מתנה','Presents dependent-town question')
q('q12','8a:12','רומי שעשתה קלנדא וכל העיירות הסמוכות לה משתעבדות לה אותן עיירות אסורות או מותרות','Are towns subordinate to Rome prohibited when Rome observes Kalenda?',['Rome celebrates Kalenda','nearby towns are subordinate'],status='unreviewed_alternatives')
u('u12_jbl','8a:12','רבי יהושע בן לוי אמר קלנדא אסורה לכל היא','רבי יהושע בן לוי','Broad prohibition')
u('u12_j','8a:12','רבי יוחנן אמר אין אסורה אלא לעובדיה בלבד','רבי יוחנן','Restricts prohibition to observers')
c('c12_all','8a:12','קלנדא אסורה לכל היא','Kalenda is prohibited for all in the question concerning dependent towns.',['Rome celebrates Kalenda'],scope='R. Yehoshua ben Levi answer to Rav Matna question; no extension to unrelated localities inferred.')
c('c12_only','8a:12','אין אסורה אלא לעובדיה בלבד','Prohibition is limited to those who observe it.',['Kalenda observance'],scope='R. Yohanan answer about Rome and dependent towns.')
a('a12_m','8a:12','אמר רב מתנה','רב מתנה','speaker','q12');a('a12_jbl','8a:12','רבי יהושע בן לוי אמר','רבי יהושע בן לוי','position_holder','c12_all');a('a12_j','8a:12','רבי יוחנן אמר','רבי יוחנן','position_holder','c12_only')
p('p12_all','c12_all',['רבי יהושע בן לוי'],'q12',status='Explicit broad alternative; subsequent support favors R. Yohanan without an explicit final universal pesak.');p('p12_only','c12_only',['רבי יוחנן'],'q12',status='Restricted alternative supported by baraita and Rav Ashi inference in following segments.')
e('e12_all','8a:12','רבי יהושע בן לוי אמר קלנדא אסורה לכל היא','c12_all','q12','answer');e('e12_only','8a:12','רבי יוחנן אמר אין אסורה אלא לעובדיה בלבד','c12_only','q12','answer')
u('u13','8a:13',None,'Anonymous framing and cited baraita','Explicit corroboration of R. Yohanan','composite')
c('c13','8a:13','אע"פ שאמרו רומי עשתה קלנדא וכל עיירות הסמוכות לה משתעבדות לה היא עצמה אינה אסורה אלא לעובדיה בלבד','The cited baraita limits even Rome itself to its actual observers despite surrounding subordinate towns.',['Rome celebrates Kalenda','surrounding towns subordinate'])
a('a13','8a:13','תנא כוותיה דר\' יוחנן','Anonymous baraita citation','anonymous','c13',[]);p('p13','c13',[],'q12',status='Baraita explicitly introduced as support for R. Yohanan.')
e('e13','8a:13','תנא כוותיה דר\' יוחנן','c13','c12_only','support')
u('u14','8a:14',None,'Continuation of cited baraita','Public-festival timing and private-feast limit','composite')
c('c14_public','8a:14','סטרנליא וקרטסים ויום גנוסיא של מלכיהם ויום שהומלך בו מלך לפניו אסור אחריו מותר','For the listed public/royal festivals, before is prohibited and after permitted.',scope='Saturnalia, Kartesim, royal genusia and accession; duration not restated here.')
c('c14_private','8a:14','ועובד כוכבים שעשה (בו) משתה לבנו אין אסור אלא אותו היום ואותו האיש','A gentile son feast prohibits only the day and the individual.',['feast for son'],uncertainty=['Parenthetical (בו) retained as source reading.'])
a('a14_public','8a:14','סטרנליא וקרטסים','Unattributed baraita','anonymous','c14_public',[]);a('a14_private','8a:14','ועובד כוכבים שעשה (בו) משתה לבנו','Unattributed baraita','anonymous','c14_private',[])
p('p14_public','c14_public',[]);p('p14_private','c14_private',[])
u('u15','8a:15',None,'רב אשי quoting Mishnah','Mishnah corroboration of personal restriction','composite')
c('c15','8a:15','דקתני יום תגלחת זקנו ובלוריתו ויום שעלה בו מן הים ויום שיצא בו מבית האסורין אין אסור אלא אותו היום בלבד ואותו האיש','The Mishnah personal-event list limits prohibition to that day and that person.')
a('a15_s','8a:15','אמר רב אשי','רב אשי','speaker','u15');a('a15_q','8a:15','דקתני','Unattributed Mishnah','quoted_authority','c15',[])
p('p15','c15',[],status='Quoted Mishnah premise used by Rav Ashi; detailed exclusion in 8a:16.')
e('e15','8a:15','אף אנן נמי תנינא','c15','c12_only','support')
u('u16','8a:16',None,'Anonymous formulation continuing Rav Ashi proof','Interprets day/person exclusions','composite',uncertainty=['Argument belongs to Rav Ashi introduced proof; immediate words are not newly speaker-tagged.'])
c('c16_day','8a:16','בשלמא אותו היום לאפוקי לפניו ולאחריו','That day excludes the preceding and following days.')
q('q16','8a:16','אלא אותו האיש לאפוקי מאי','What does that person exclude?')
c('c16_person','8a:16','לאו לאפוקי משעבדיו ש"מ','The exclusion is his dependents; the text confirms the inference with שמע מינה.')
a('a16','8a:16','בשלמא אותו היום','Anonymous continuation of Rav Ashi proof','anonymous','u16',[])
p('p16','c16_person',[],'q16',status='Locally confirmed inference (שמע מינה); dependence alone does not prohibit.')
e('e16_ans','8a:16','לאו לאפוקי משעבדיו ש"מ','c16_person','q16','answer');e('e16_proof','8a:16','לאו לאפוקי משעבדיו ש"מ','c16_person','c12_only','support');e('e16_day','8a:16','לאפוקי לפניו ולאחריו','c16_day','c15','qualification')
# 8a:17-8b:3: invitation, temporal conditions and guest exception.
u('u17','8a:17',None,'Baraita citing רבי ישמעאל','Provocative characterization, explanation and scriptural support','composite')
c('c17_label','8a:17','ישראל שבחוצה לארץ עובדי עבודת כוכבים בטהרה הן','R. Ishmael characterizes Israelites abroad as serving idolatry in purity.',scope='Explained immediately by attendance at a gentile son feast, not a categorical inference about every diaspora Jew.')
q('q17','8a:17','כיצד','How is the phrase serving idolatry in purity exemplified?')
c('c17_feast','8a:17','עובד כוכבים שעשה משתה לבנו וזימן כל היהודים שבעירו אע"פ שאוכלין משלהן ושותין משלהן ושמש שלהן עומד לפניהם מעלה עליהם הכתוב כאילו אכלו מזבחי מתים','At an invitation to a gentile son feast, Scripture treats the Jews as eating dead sacrifices even when food, drink and attendant are their own.',['gentile makes feast for son and invites city Jews','own food, own drink and own attendant'],scope='כאילו comparison retained; actual consumption of pagan sacrifice not asserted.')
c('c17_verse','8a:17','שנאמר (שמות לד, טו) וקרא לך ואכלת מזבחו','Exodus 34:15 is cited: invitation and eating of his sacrifice.')
a('a17','8a:17','תניא רבי ישמעאל אומר','רבי ישמעאל','quoted_authority','u17');a('a17_holder','8a:17','רבי ישמעאל אומר','רבי ישמעאל','position_holder','c17_feast')
p('p17','c17_feast',['רבי ישמעאל'],'q17',status='Baraita characterization with retained כאילו scope; next objection questions eating threshold.')
e('e17_explain','8a:17','כיצד','c17_feast','q17','answer');e('e17_verse','8a:17','שנאמר (שמות לד, טו) וקרא לך ואכלת מזבחו','c17_verse','c17_feast','support')
u('u18_ob','8a:18','ואימא עד דאכיל','Anonymous objection','Suggests actual eating as threshold')
q('q18','8a:18','ואימא עד דאכיל','Perhaps the rule applies only once he eats?')
c('c18_eat','8a:18','ואימא עד דאכיל','Actual eating might be required.',mode='hypothetical')
u('u18_r','8a:18','אמר רבא אם כן נימא קרא ואכלת מזבחו מאי וקרא לך משעת קריאה הלכך','רבא','Verse-based reply leading across page break','composite')
c('c18_extra','8a:18','אם כן נימא קרא ואכלת מזבחו מאי וקרא לך','If eating alone sufficed, the verse could omit וקרא לך.',['if actual eating alone were threshold'],mode='conditional')
q('q18_text','8a:18','מאי וקרא לך','Why does the verse include וקרא לך?')
c('c18_invite','8a:18','משעת קריאה','The relevant point is the invitation itself.',scope='Rava interpretation; הלכך introduces temporal consequences at 8b:1.')
a('a18_ob','8a:18','ואימא עד דאכיל','Anonymous objector','anonymous','q18',[]);a('a18_r','8a:18','אמר רבא','רבא','speaker','u18_r');p('p18','c18_invite',['רבא'],'q18',status='Local textual answer; alternative actual-eating threshold not adopted.')
e('e18_ob','8a:18','ואימא עד דאכיל','q18','c17_feast','objection');e('e18_text','8a:18','אם כן נימא קרא ואכלת מזבחו מאי וקרא לך','c18_extra','c18_invite','support');e('e18_ans','8a:18','משעת קריאה','c18_invite','q18','answer');e('e18_ans2','8a:18','משעת קריאה','c18_invite','q18_text','answer')
u('ub1','8b:1',None,'Anonymous temporal inference following Rava reply','Thirty-day rule and subsequent conditional rule','composite')
c('cb1_30','8b:1','כל תלתין יומין בין א"ל מחמת הלולא ובין לא א"ל מחמת הלולא אסור','Throughout thirty days, prohibited whether or not the invitation says it is for the wedding.',['within thirty days'],scope='Post-wedding interval inferred from continuation; source gives כל תלתין יומין.')
c('cb1_yes','8b:1','מכאן ואילך אי א"ל מחמת הלולא אסור','Afterward, prohibited if he specifies the wedding.',['after thirty days','explicit wedding reason'],scope='Upper limit supplied in 8b:2.')
c('cb1_no','8b:1','ואי לא אמר ליה מחמת הלולא שרי','Afterward, permitted if he does not specify the wedding.',['after thirty days','no explicit wedding reason'])
a('ab1','8b:1',None,'Anonymous inference following Rava','anonymous','ub1',[])
p('pb1_30','cb1_30',[]);p('pb1_yes','cb1_yes',[],status='Conditional rule later bounded at twelve months; distinguished-person exception follows.');p('pb1_no','cb1_no',[])
e('eb1','8b:1',None,'cb1_30','c18_invite','qualification','editorial_reconstruction')
u('ub2','8b:2',None,'Anonymous questions and Rav Pappa answers','Upper duration and earliest preparatory threshold','composite')
q('qb2_end','8b:2','וכי א"ל מחמת הלולא עד אימת','Until when is the invitation prohibited when wedding is specified?',['explicit wedding reason'])
c('cb2_end','8b:2','אמר רב פפא עד תריסר ירחי שתא','Rav Pappa sets the upper duration at twelve months.',['explicit wedding reason'],scope='General wedding duration; exception for distinguished guest at 8b:3.')
q('qb2_start','8b:2','ומעיקרא מאימת אסור','From when is prohibition effective beforehand?')
c('cb2_start','8b:2','אמר רב פפא משמיה דרבא מכי רמו שערי באסינתי','Rav Pappa reports Rava: from putting barley in the vats.',['wedding preparations at barley-in-vats stage'],scope='Preparation marker retained without adding a brewing timetable.')
a('ab2_anon','8b:2','וכי א"ל מחמת הלולא עד אימת','Anonymous questioner','anonymous','qb2_end',[]);a('ab2_anon2','8b:2','ומעיקרא מאימת אסור','Anonymous questioner','anonymous','qb2_start',[])
a('ab2_p','8b:2','אמר רב פפא עד תריסר ירחי שתא','רב פפא','position_holder','cb2_end');a('ab2_t','8b:2','אמר רב פפא משמיה דרבא','רב פפא','transmitter','cb2_start',chain=['רב פפא','רבא']);a('ab2_r','8b:2','משמיה דרבא','רבא','position_holder','cb2_start')
p('pb2_end','cb2_end',['רב פפא'],'qb2_end');p('pb2_start','cb2_start',['רבא'],'qb2_start')
e('eb2_end','8b:2','עד תריסר ירחי שתא','cb2_end','qb2_end','answer');e('eb2_bound','8b:2','עד תריסר ירחי שתא','cb2_end','cb1_yes','qualification');e('eb2_start','8b:2','מכי רמו שערי באסינתי','cb2_start','qb2_start','answer')
u('ub3','8b:3',None,'Anonymous challenge using Rav Yitzhak bar Rav Mesharshiya episode, then distinction','Narrative counterexample and distinguished-person qualification','composite')
q('qb3','8b:3','ולבתר תריסר ירחי שתא שרי','Is it permitted after twelve months?')
c('cb3_event','8b:3','והא רב יצחק בריה דרב משרשיא איקלע לבי ההוא עובד כוכבים לבתר תריסר ירחי שתא ושמעיה דאודי ופירש ולא אכל','After twelve months Rav Yitzhak son of Rav Mesharshiya visited a gentile, heard him give thanks, withdrew and did not eat.',scope='Reported conduct; no direct quotation from Rav Yitzhak or named object of thanks printed.')
c('cb3_dist','8b:3','שאני רב יצחק בריה דרב משרשיא דאדם חשוב הוא','Rav Yitzhak son of Rav Mesharshiya differs because he is a distinguished person.',scope='Exception resolving narrative challenge; exact further time limit is not supplied.')
a('ab3','8b:3',None,'Anonymous narrator and dialectical voice','anonymous','ub3',[])
p('pb3','cb3_dist',[],'qb3',status='Local distinction preserves general twelve-month limit; important-person case remains exceptional without stated maximum.')
e('eb3_obj','8b:3','והא רב יצחק בריה דרב משרשיא איקלע לבי ההוא עובד כוכבים לבתר תריסר ירחי שתא ושמעיה דאודי ופירש ולא אכל','cb3_event','cb2_end','objection');e('eb3_dist','8b:3','שאני רב יצחק בריה דרב משרשיא דאדם חשוב הוא','cb3_dist','cb3_event','distinction');e('eb3_ans','8b:3','שאני רב יצחק בריה דרב משרשיא דאדם חשוב הוא','cb3_dist','qb3','answer')
# 8b:4-6: definition, separate conquests, treaty and unfinished diplomatic analogy.
u('ub4','8b:4',None,'Anonymous question, Rav Yehuda reporting Shmuel, baraita objection and Rav Yosef','Definition and two-conquest resolution','composite')
q('qb4_def','8b:4','מאי קרטסים','What is Kartesim?')
c('cb4_sh','8b:4','אמר רב יהודה אמר שמואל יום שתפסה בו רומי מלכות','Shmuel, reported by Rav Yehuda, identifies Kartesim as the day Rome took kingship.')
c('cb4_bar','8b:4','והתניא קרטסים ויום שתפסה בו רומי מלכות','A baraita lists Kartesim and the day Rome took kingship separately.',scope='Objection by apparent two-item enumeration.')
q('qb4_ob','8b:4','והתניא קרטסים ויום שתפסה בו רומי מלכות','How can Kartesim equal taking kingship if the baraita lists both?')
c('cb4_two','8b:4','אמר רב יוסף שתי תפיסות תפסה רומי אחת בימי קלפטרא מלכתא ואחת שתפסה בימי יונים','Rav Yosef distinguishes two Roman acquisitions: one in Cleopatra queen days, another in Greek days.',scope='Source historical report; no modern chronological identification or assignment of festival names to the two added.')
a('ab4_trans','8b:4','אמר רב יהודה אמר שמואל','רב יהודה','transmitter','cb4_sh',chain=['רב יהודה','שמואל']);a('ab4_sh','8b:4','אמר שמואל','שמואל','position_holder','cb4_sh');a('ab4_y','8b:4','אמר רב יוסף','רב יוסף','speaker','cb4_two');a('ab4_anon','8b:4','והתניא','Anonymous baraita citation','anonymous','cb4_bar',[]);a('ab4_q','8b:4','מאי קרטסים','Anonymous questioner','anonymous','qb4_def',[])
p('pb4_sh','cb4_sh',['שמואל'],'qb4_def',status='Definition challenged by enumeration and reconciled via two conquests.');p('pb4_y','cb4_two',['רב יוסף'],'qb4_ob',status='Local distinction; modern chronology not certified.')
e('eb4_def','8b:4','אמר רב יהודה אמר שמואל יום שתפסה בו רומי מלכות','cb4_sh','qb4_def','answer');e('eb4_ob','8b:4','והתניא קרטסים ויום שתפסה בו רומי מלכות','cb4_bar','cb4_sh','objection');e('eb4_ans','8b:4','שתי תפיסות תפסה רומי','cb4_two','qb4_ob','answer');e('eb4_dist','8b:4','אחת בימי קלפטרא מלכתא ואחת שתפסה בימי יונים','cb4_two','cb4_sh','distinction')
u('ub5_d','8b:5','דכי אתא רב דימי אמר תלתין ותרין קרבי עבדו רומאי בהדי יונאי ולא יכלו להו עד דשתפינהו לישראל בהדייהו','רב דימי','Reports Roman-Greek battles and alliance')
u('ub5_t','8b:5','והכי אתנו בהדייהו אי מינן מלכי מנייכו הפרכי אי מנייכו מלכי מינן הפרכי','Romans and Israel within Rav Dimi report','Reciprocal treaty terms','composite')
c('cb5_war','8b:5','תלתין ותרין קרבי עבדו רומאי בהדי יונאי ולא יכלו להו עד דשתפינהו לישראל בהדייהו','Romans fought thirty-two battles against Greeks without prevailing until allying with Israel.',scope='Reported narrative, not independently verified historical count.')
c('cb5_ifrome','8b:5','אי מינן מלכי מנייכו הפרכי','If kings are from us, governors are from you.',['kings from Roman side'],scope='Reported alliance clause; Roman first-person reference inferred from narrative orientation.',mode='conditional',uncertainty=['The treaty is narrated as reciprocal; first-person national mapping is contextual.'])
c('cb5_ifisrael','8b:5','אי מנייכו מלכי מינן הפרכי','If kings are from you, governors are from us.',['kings from Israel side'],scope='Reciprocal reported alliance clause.',mode='conditional',uncertainty=['The treaty is narrated as reciprocal; second-person national mapping is contextual.'])
a('ab5_d','8b:5','דכי אתא רב דימי אמר','רב דימי','speaker','ub5_d');a('ab5_coll','8b:5','והכי אתנו בהדייהו','Romans and Israel as narrated treaty parties','collective','ub5_t',candidates=['רומאי','ישראל'])
p('pb5_rome','cb5_ifrome',['רומאי','ישראל'],status='Reported mutual treaty condition, not rabbinic legal decision.');p('pb5_israel','cb5_ifisrael',['רומאי','ישראל'],status='Reciprocal treaty condition; continuation later reports abandonment of faith after twenty-six years.')
e('eb5','8b:5','דכי אתא רב דימי אמר','cb5_war','cb4_two','support',uncertainty=['Supports the Greek-period episode only; Cleopatra episode not independently detailed here.'])
u('ub6_r','8b:6','ושלחו להו רומאי ליונאי עד האידנא עבידנא בקרבא השתא נעביד בדינא מרגלית ואבן טובה איזו מהן יעשה בסיס לחבירו','Romans addressing Greeks in reported narrative','Moves from war to judgment and poses jewel hierarchy question','composite')
u('ub6_g','8b:6','שלחו להו מרגלית לאבן טובה','Greeks replying to Romans in narrative','Answers first hierarchy question')
c('cb6_method','8b:6','עד האידנא עבידנא בקרבא השתא נעביד בדינא','Romans propose replacing battle with adjudication.',scope='Reported diplomatic proposal; does not establish actual judicial procedure.')
q('qb6','8b:6','מרגלית ואבן טובה איזו מהן יעשה בסיס לחבירו','Which serves as a base for the other: a pearl or a precious stone?',status='partial')
c('cb6_answer','8b:6','שלחו להו מרגלית לאבן טובה','Greeks reply that pearl serves as base for precious stone.',scope='First step of continuing hierarchy analogy; Torah and political conclusion occur only in context 8b:7-8.')
a('ab6_rome','8b:6','ושלחו להו רומאי ליונאי','רומאי','collective','ub6_r');a('ab6_greek','8b:6','שלחו להו מרגלית לאבן טובה','יונאי','collective','ub6_g')
p('pb6_method','cb6_method',['רומאי'],status='Narrated proposal to shift argument method.');p('pb6_answer','cb6_answer',['יונאי'],'qb6',status='First narrative answer only; extended analogy and political outcome outside exact core.')
e('eb6_answer','8b:6','שלחו להו מרגלית לאבן טובה','cb6_answer','qb6','answer')
# Source-omission pass adds separately voiced material missed by broad composites.
u('u7_response','8a:7',"עמד וישב ח' ימים בתענית [ובתפלה]",'Baraita narrator','Reports Adam fasting and bracketed prayer')
u('u11_ob','8a:11','מקרין תרתי משמע','Anonymous objector','Challenges one-horn reading')
u('u11_ans','8a:11','אמר רב נחמן בר יצחק מקרן כתיב','רב נחמן בר יצחק','Orthographic answer')
a('a7_response','8a:7',"עמד וישב ח' ימים בתענית [ובתפלה]",'Baraita narrator','anonymous','u7_response',[])
# Remove an overbroad tentative causal-support encoding before any artifact freeze.
# Fasting is a narrated response, not evidence supporting the truth of Adam's fear.
records=[r for r in records if r['id']!='az025.e7'];known.pop('e7')
reconcile={
'8a:5':'Re-read full Mishnah including markup, R. Meir catalogue, both positive/negative burning clauses and the four private-event categories. Preserved paired day/person limitation; 8a:15-16 later explains dependent exclusion. No question manufactured from the catalogue and no inferred dispute over every festival name.',
'8a:6':'Checked both eight-day sides of the solstice and retained Psalms as a mnemonic rather than halakhic proof. רב חנן בר רבא is a full personal name, not Rav or Rava. Adjacent Adam narrative supplies seasonal context but does not add a second speaker to this statement.',
'8a:7':'Checked initial seasonal shortening, Adam quoted שמא fear, heavenly-sentence wording and eight-day fast with [ובתפלה]. Added the narrator response utterance separately. At 8a:8 Adam corrects his fear; initial uncertainty is not converted into a final cosmological assertion. Narrated fasting does not prove the feared interpretation.',
'8a:8':'Checked Tevet turning point, first eight festivities, following-year celebration of both periods and contrast לשם שמים / לשם עבודת כוכבים. Preserved the unspecified collective הם; seasonal correction links to prior fear, not to the separate first-night narrative.',
'8a:9':'Checked both Tishri and Nisan premises, the explicit challenge and the comparative-shortness answer. Names of creation-date holders are absent here and not imported. Answer preserves narrative without selecting either creation date; no unresolved text is forced into a historical decision.',
'8a:10':'Re-read new ת"ר first-sunset narrative separately from annual shortening. Retained Adam fasting/crying and Eve crying only, dawn correction, ox horns-before-hooves and exact Psalm citation. Did not ascribe Adam speech or fasting to Eve or merge this narrative into the preceding seasonal episode.',
'8a:11':'Checked Rav Yehuda transmitter versus Shmuel holder, bracketed [לו], one horn on forehead, plural-word objection and Rav Nahman bar Yitzhak written-form answer. Added separate objection and answer utterances. No dispute assigned to Rav and Shmuel, and no manuscript witness invented.',
'8a:12':'Checked Rav Matna question with dependent-town condition and the two explicit named alternatives. Rav Matna is question speaker, not assigned either ruling. R. Yohanan limited-observer position is supported in 8a:13-16, while R. Yehoshua ben Levi broad alternative remains preserved, not silently erased.',
'8a:13':'Checked explicit תנא כוותיה and the stronger היא עצמה wording: even Rome is limited to actual observers. Baraita identity remains anonymous; R. Yohanan is beneficiary of corroboration rather than automatically its original speaker. Next paragraph continues the cited material.',
'8a:14':'Checked all four public/royal occasions, before-prohibited/after-permitted contrast and separate private son-feast limit. Preserved (בו). No numerical before-period supplied and no argumentative edge invented solely because the two rules are adjacent.',
'8a:15':'Checked Rav Ashi אף אנן נמי תנינא introduction and the precise personal-event Mishnah quotation. Distinguished named speaker from anonymous quoted Mishnah authority. The exclusion argument is completed only in next segment; omitted son-feast category is not silently inserted into this quote.',
'8a:16':'Checked that-day excludes before/after, explicit that-person question, dependent exclusion and שמע מינה. Immediate voice remains anonymous continuation of Rav Ashi proof, without an invented new speaker. Both local inference and support of limited-observer position are represented.',
'8a:17':'Checked R. Ishmael phrase against its own כיצד explanation; retained own food, own drink and own servant concessions plus כאילו comparison and Exodus proof. No actual sacrifice consumption asserted from the comparison. Subsequent eating-threshold objection and invitation answer retained in 8a:18.',
'8a:18':'Checked anonymous actual-eating proposal, Rava explicit answer, counterfactual shorter verse, rhetorical מאי וקרא לך and משעת קריאה. הלכך crosses into 8b:1; did not close the inference at the page break or transfer anonymous temporal wording into a new named ruling.',
'8b:1':'Checked first thirty days irrespective of stated wedding reason, then two separate conditional branches after thirty days. Twelve-month cap occurs next and important-person exception after that. The implicit post-wedding anchor is identified as context, not added as literal source words.',
'8b:2':'Checked both duration questions separately: Rav Pappa directly supplies twelve months; Rav Pappa transmits Rava for barley-in-vats preparatory threshold. No shared transmitter chain imposed on the first answer; no unstated number of pre-wedding days added.',
'8b:3':'Checked challenge to permission after twelve months, Rav Yitzhak son of Rav Mesharshiya visit, hearing thanks, withdrawal and not eating, then אדם חשוב distinction. Conduct is not fabricated direct speech. Exception has no specified additional upper limit and does not repeal the general duration.',
'8b:4':'Checked lemma, definitional question, Rav Yehuda reporting Shmuel, baraita two-item objection and Rav Yosef two-conquest distinction. Cleopatra and Greek-period details remain source reports; no modern identification, name inversion or assignment of each festival name to one conquest introduced.',
'8b:5':'Checked Rav Dimi arrival/report, thirty-two failed battles, Israel alliance and both reciprocal treaty branches. The first-person national mapping is explicitly contextual. Subsequent twenty-six-year fidelity and later subjection were read in 8b:8-9 and chronological corroboration through 9a:2, without claiming their coverage.',
'8b:6':'Checked Romans sending to Greeks, proposed battle-to-adjudication shift, pearl/stone question and Greek reply. Read continuing hierarchy and Torah political conclusion at 8b:7-8, ensuing fidelity/subjection and chronology through 9a:2. Kept source structure open at exact core end; no later conclusion counted as new core or silently attributed to this first comparison.'}
zero_questions={
'8a:5':'The Mishnah enumerates festivals and conditional restrictions; it prints no interrogative or request for resolution.',
'8a:6':'Rav Hanan bar Rava supplies dates and a mnemonic; neither is framed as a question.',
'8a:7':'Adam says שמא as an anxious possibility about sin and darkness, not a question with an offered answer set; captured as hypothetical claim.',
'8a:8':'Adam recognizes seasonal regularity and the narrator contrasts intentions; no question appears in this segment.',
'8a:10':'Adam first-night fear and dawn recognition are narrated assertions; the ox verse supports the narrative without an interrogative.',
'8a:13':'תנא כוותיה introduces corroboration and the baraita restricts observance; no new question is posed.',
'8a:14':'The baraita states before/after and day/person restrictions directly; it poses no question.',
'8a:15':'Rav Ashi quotes the Mishnah as additional support; the exclusion question itself is in 8a:16, not here.',
'8b:1':'Thirty-day and afterward branches give temporal rules; the duration question appears in 8b:2, not this paragraph.',
'8b:5':'Rav Dimi reports battles and a two-branch treaty; conditional אי clauses are treaty terms, not unanswered questions.'}
zero_edges={
'8a:7':'Adam fear and resulting fast are narrated in sequence. Fasting is an action, not an argument proving his fear; the explicit correction is evidenced in 8a:8.',
'8a:14':'Public-festival timing and private-feast limitations are juxtaposed rules in a baraita, without an explicit proof, objection or answer relation between them.'}
coverage=[]
def summary(r):
 ct=r['content']; return next((ct[k] for k in ['proposition','formulation','title','discourse_role','local_status'] if k in ct),None) or (ct.get('role','')+': '+ct.get('surface','')) if r['layer']!='edges' else ct['relation']+' '+ct['source_id']+' -> '+ct['target_id']
for row in core:
 ref=row['ref'].replace('Avodah Zarah ','')
 for layer in R.LAYERS:
  rs=[r for r in records if r['layer']==layer and any(e['segment_id']==row['id'] for e in r['evidence'])]
  if layer=='reconciliation': rationale=reconcile[ref];ids=[];result='none_found_after_pass'
  elif rs:
   rationale='Source pass '+ref+': '+' | '.join(summary(r) for r in rs);ids=[r['id'] for r in rs];result='records_found'
  else:
   rationale=({'questions':zero_questions,'edges':zero_edges}[layer])[ref];ids=[];result='none_found_after_pass'
  coverage.append(dict(segment_id=row['id'],layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=rationale))
proposal=dict(schema_version=R.VERSION,tractate=j['tractate'],owner=A['owner']['owner'],epoch=A['owner']['epoch'],source_sha256=j['source_sha256'],protocol_sha256=j['protocol_sha256'],schema_sha256=j['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/az_capacity_writer_20261203',model_id=None),records=records,coverage=coverage,open_tails=base['open_tails']+['az025.s_rome'])

def verify(p,candidate):
 assert len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160
 assert {c['segment_id'] for c in p['coverage']}=={r['id'] for r in core}
 rec={r['id']:r for r in candidate['records']}; cells={(c['segment_id'],c['layer']):c for c in p['coverage']}
 for r in p['records']:
  assert r['id'] in rec and rec[r['id']]['release_state']=='valid'
  for evd in r['evidence']:
   assert evd['segment_id'] in {x['id'] for x in core},'context annotations not authorized'
   assert r['id'] in cells[evd['segment_id'],r['layer']]['record_ids'],'reverse evidence coverage'
  ct=r['content']
  if r['layer']=='attributions': assert ct['scope'] in rec and ct['scope'] in r['links'],'typed attribution scope/link closure'
  if r['layer']=='positions': assert ct['claim_id'] in r['links'] and (not ct['question_id'] or ct['question_id'] in r['links'])
  if r['layer']=='edges': assert ct['source_id'] in r['links'] and ct['target_id'] in r['links']
 assert all(v==215 for v in R.report(candidate,ss)['completed_by_layer'].values())
 assert all(v=='Avodah Zarah 8b:7' for v in R.report(candidate,ss)['next_unprocessed_by_layer'].values())
 assert R.sha(R.encoded(R.current(JOB)))==A['base_snapshot_sha256'] and R.read(JOB/'OWNER.json')==A['owner']
 return dict(native_schema=True,native_validate_apply=True,typed_foreign_keys=True,attribution_scope_links=True,dependency_link_closure=True,reverse_evidence_coverage=True,exact160cells=True,exact20core=True,context_no_coverage=True,primary_partitions=True,open_tails_exact=True,canonical_unchanged=True)

if __name__=='__main__':
 try:
  # Persist the exact first execution proposal before validation, preserving any failed attempt.
  raw=R.encoded(proposal);ph=R.sha(raw);R.immutable(OUT/'attempts'/f'{ph}.json',raw)
  candidate=R.validate_apply(copy.deepcopy(base),proposal,ss,j);candidate['proposals']=base['proposals']+[ph]
  checks=verify(proposal,candidate)
  # Full native replay in memory; never invoke replay's canonical lock or submit.
  replay=R.empty()
  for h in base['proposals']:
   b=(JOB/'proposals'/f'{h}.json').read_bytes();assert R.sha(b)==h
   prev=replay['proposals'];replay=R.validate_apply(replay,json.loads(b),ss,j);replay['proposals']=prev+[h]
  assert R.encoded(replay)==R.encoded(base)
  again=R.validate_apply(replay,proposal,ss,j);again['proposals']=base['proposals']+[ph];assert R.encoded(again)==R.encoded(candidate)
  R.immutable(OUT/'proposal.json',raw);R.immutable(OUT/'candidate.json',R.encoded(candidate))
  receipt=dict(status='DETACHED_PRODUCER_FROZEN_VERIFY_ONLY',authorized_by='AUTHORIZATION_025.json',authorization_sha256=R.sha((OUT/'AUTHORIZATION_025.json').read_bytes()),base_snapshot_sha256=A['base_snapshot_sha256'],proposal_sha256=ph,candidate_sha256=R.sha(R.encoded(candidate)),author_sha256=R.sha(Path(__file__).read_bytes()),execution=proposal['execution'],owner=A['owner'],source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],production_files=ready['actual_production_files'],core_count=20,first_ref='Avodah Zarah 8a:5',last_ref='Avodah Zarah 8b:6',next_ref='Avodah Zarah 8b:7',new_records_by_layer={l:sum(r['layer']==l for r in records) for l in R.LAYERS[:-1]},coverage_cells=160,coverage=R.report(candidate,ss),checks=checks,full_history_proposals_replayed=len(base['proposals']),context_read=['Avodah Zarah 7b:1-18','Avodah Zarah 8a:1-4','Avodah Zarah 8b:7-19','Avodah Zarah 9a:1-9'],relevant_continuation_closure='Roman twenty-six-year chronology clarified at 9a:2; later 9a:3-9 read as additional context only.',open_boundary='az025.s_rome remains open_right at 8b:6; 8b:7 onward not counted.',inherited_open_tails_preserved=base['open_tails'],prefreeze_editorial_correction='Removed tentative fasting-support edge before execution: fasting is narrative response, not proof of feared cosmology.',prefreeze_execution_errors=[p.name for p in (OUT/'errors').glob('*.json')] if (OUT/'errors').exists() else [],review_state='unreviewed',ml_eligible=False,admission=False,promotion_authorized=False,canonical_writes=False,frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  R.immutable(OUT/'RECEIPT.json',R.encoded(receipt))
  manifest={name:R.sha((OUT/name).read_bytes()) for name in ['AUTHORIZATION_025.json','author.py','proposal.json','candidate.json','RECEIPT.json']}
  R.immutable(OUT/'FREEZE.json',R.encoded(dict(status='FROZEN',files=manifest)))
  print(json.dumps(dict(receipt=receipt,freeze_sha256=R.sha((OUT/'FREEZE.json').read_bytes())),ensure_ascii=False,indent=2))
 except Exception as exc:
  err=dict(error=repr(exc),traceback=traceback.format_exc(),author_sha256=R.sha(Path(__file__).read_bytes()),proposal_sha256=R.sha(R.encoded(proposal)),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  R.immutable(OUT/'errors'/(R.sha(R.encoded(err))+'.json'),R.encoded(err));R.immutable(OUT/'errors'/('author_'+err['author_sha256']+'.py'),Path(__file__).read_bytes());raise
