from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;parent=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ap=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/SOTAH_BLOCK02_ACTIVATION.json');auth=r.read(ap)
assert r.sha(ap.read_bytes())=='e939c10e3147d9b214e68603aa8458e9fa3f35d533892ce55838391c67070935'
ready=r.read(parent.parent/'READINESS_001.json');packet=r.read(Path(auth['neutral_packet']['path']));assert r.sha(Path(auth['neutral_packet']['path']).read_bytes())==auth['neutral_packet']['sha256']
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};R=[];prefix='sot.r2.'
assert r.sha(r.encoded(base))==auth['base_snapshot_sha256'];assert r.read(job/'OWNER.json')==auth['owner']
scope=dict(cores=packet['core']);assert [s['id'] for s in scope['cores']]==auth['core_ids']
for x in packet['core']+packet['read_only_context']:assert S[x['id']]['text']==x['text'] and S[x['id']]['text_sha256']==x['text_sha256']
def ev(ref,q=None):
 s=byref['Sotah '+ref];q=s['text'] if q is None else q;a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def add(k,l,ref,c,q=None,links=None,unc=None):
 x=dict(id=prefix+k,layer=l,evidence=[ev(ref,q)],content=c,origin='source_paraphrase',links=links or [],uncertainty=unc or []);R.append(x);return x
def claim(k,ref,q,prop,h='anonymous Gemara',conds=None,status='asserted source statement',mode='asserted',candidates=None,question=None,unc=None):
 holders=([h] if not h.startswith('anonymous') else []) if candidates is None else candidates
 u=add('u'+k,'utterances',ref,dict(textual_voice=h,discourse_role=status,composition='atomic'),q,unc=unc)
 c=add('c'+k,'claims',ref,dict(proposition=prop,conditions=conds or [],scope='Sotah '+ref,assertion_mode=mode),q,[u['id']],unc)
 add('a'+k,'attributions',ref,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'position_holder',candidates=holders,scope=c['id'],transmission_chain=[]),q,[c['id']],unc)
 add('p'+k,'positions',ref,dict(holder_candidates=holders,claim_id=c['id'],question_id=prefix+question if question else None,conditions=conds or [],local_status=status),q,[c['id']]+([prefix+question] if question else []),unc)
 return c
def q(k,ref,quote,text,h='anonymous Gemara',conds=None):
 x=add('q'+k,'questions',ref,dict(formulation=text,question_origin='explicit',conditions=conds or [],answer_set_status='unreviewed_alternatives'),quote)
 add('uq'+k,'utterances',ref,dict(textual_voice=h,discourse_role='explicit question or objection',composition='atomic'),quote,[x['id']])
 add('aq'+k,'attributions',ref,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'speaker',candidates=[] if h.startswith('anonymous') else [h],scope=x['id'],transmission_chain=[]),quote,[x['id']]);return x
def edge(k,ref,a,b,rel,quote=None):
 a=prefix+a if not a.startswith('sot.') else a;b=prefix+b if not b.startswith('sot.') else b
 return add('e'+k,'edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),quote,[a,b])
def row(k):return next(x for x in R if x['id']==prefix+k)
def carry(k,refs):
 for l in ['u','c','a','p']:row(l+k)['evidence']=[ev(ref) for ref in refs]

coreids=set(auth['core_ids']);reused=[x for x in base['records'] if x['release_state']=='valid' and any(e['segment_id'] in coreids for e in x['evidence'])];assert not reused
claim('01','7b:2','וכל הרוצה לראות בא לראות','כל הרוצה לראות רשאי לבוא לראות.','anonymous Mishnah',unc=['8b8–10 challenges apparent men/women tension; Abaye women-only proposal is objected to, Rava retains both sexes and interprets women as obligated. Literal Mishnah permission not silently rewritten.'])
claim('02','7b:2','חוץ מעבדיה ושפחותיה','עבדיה ושפחותיה יוצאים מכלל הרשות לראות.','anonymous Mishnah',conds=['עבדיה ושפחותיה']);edge('02','7b:2','c02','c01','qualification')
claim('03','7b:2','מפני שלבה גס בהן','הטעם להוצאת עבדיה ושפחותיה הוא שלבה גס בהם.','anonymous Mishnah');edge('03','7b:2','c03','c02','support')
claim('04','7b:2','וכל הנשים מותרות לראותה','כל הנשים מותרות לראותה לפי לשון המשנה.','anonymous Mishnah',unc=['Rava8b10 reads an obligation for women; preserve literal source wording and contextual interpretation separately.'])
claim('05','7b:2','שנאמר (יחזקאל כג, מח) ונוסרו כל הנשים ולא תעשינה כזמתכנה','ונוסרו כל הנשים ולא תעשינה כזמתכנה הוא הפסוק המובא.','anonymous Mishnah');edge('05','7b:2','c05','c04','support')
q('06','7b:3','מנהני מילי','מניין הדין המצריך בית דין הגדול?')
claim('06','7b:3','אתיא תורה תורה','לומדים בגזרה שווה תורה תורה.','רבי יוסי בר חנינא',question='q06',status='Reported derivation via Hiyya bar Gamda')
claim('07','7b:3','כתיב הכא (במדבר ה, ל) ועשה לה הכהן את כל התורה','בסוטה כתוב ועשה לה הכהן את כל התורה.','רבי יוסי בר חנינא')
claim('08','7b:3','וכתיב התם (דברים יז, יא) על פי התורה אשר יורוך','במקור האחר כתוב על פי התורה אשר יורוך.','רבי יוסי בר חנינא')
claim('09','7b:3','מה להלן בשבעים ואחד אף כאן בשבעים ואחד','כשם ששם בשבעים ואחד, כך כאן בשבעים ואחד.','רבי יוסי בר חנינא',question='q06')
add('t06','attributions','7b:3',dict(surface="רבי חייא בר גמדא",role='transmitter',candidates=['רבי חייא בר גמדא'],scope='sot.r2.c06-c09 reported derivation',transmission_chain=['רבי חייא בר גמדא','רבי יוסי בר חנינא']), 'א"ר חייא בר גמדא א"ר יוסי בר\' חנינא',[prefix+'c'+k for k in ['06','07','08','09']])
for k in ['07','08']:edge(k,'7b:3','c'+k,'c06','support')
edge('09','7b:3','c09','q06','answer');edge('derive09','7b:3','c06','c09','support')
edge('prior09','7b:3','c09','sot.r1.c26','support')
q('10','7b:4','ורמינהו כדרך שמאיימין עליה שלא תשתה כך מאיימין עליה שתשתה','כיצד מתיישב האיום שלא תשתה עם הברייתא המאיימת גם שתשתה?')
claim('10','7b:4','כדרך שמאיימין עליה שלא תשתה כך מאיימין עליה שתשתה','כשם שמאיימים שלא תשתה, כך מאיימים שתשתה.','anonymous quoted baraita',status='Quoted apparent tension, resolved by timing in7b5')
claim('11','7b:4','אומרים לה בתי אם ברור לך הדבר שטהורה את עמדי על בורייך ושתי','אם ברור לה שטהורה היא, אומרים לה לעמוד על בוריה ולשתות.','anonymous quoted baraita',conds=['ברור לך שטהורה את'])
claim('12','7b:4','לפי שאין מים המרים דומין אלא לסם יבש שמונח על בשר חי','מי המרים מדומים לסם יבש המונח על בשר חי.','anonymous quoted baraita',status='Analogy, not pharmacological claim')
claim('13','7b:4','אם יש שם מכה מחלחל ויורד','במשל, אם יש שם מכה הסם מחלחל ויורד.','anonymous quoted baraita',conds=['במשל הסם','יש מכה'])
claim('14','7b:4','אין שם מכה אינו מועיל כלום','במשל, כשאין מכה הסם אינו פועל כלום.','anonymous quoted baraita',conds=['במשל הסם','אין מכה'])
edge('12','7b:4','c12','c11','support');edge('13','7b:4','c13','c12','qualification');edge('14','7b:4','c14','c12','qualification');edge('challenge10','7b:4','q10','sot.r1.c27','objection')
claim('15','7b:5','לא קשיא כאן קודם שנמחקה מגילה כאן לאחר שנמחקה מגילה','אין קושיה: מבחינים בין קודם מחיקת המגילה לאחר מחיקתה.','anonymous reply',conds=['לפני מחיקת המגילה לעומת לאחר מחיקתה'],question='q10',status='Timing resolution',unc=['Clause pairs כאן...כאן without restating each warning. Context aligns discouragement before erasure and encouragement after; retain this as contextual alignment, not verbatim restatement.']);edge('15','7b:5','c15','q10','answer');edge('qual15','7b:5','c15','c10','qualification')
claim('16','7b:6','אומר לפניה דברים של הגדה ומעשים שאירעו בכתובים הראשונים','אומרים לפניה דברי אגדה ומעשים שאירעו בכתובים הראשונים.','anonymous quoted baraita',status='Content specification of earlier exhortation');edge('16','7b:6','c16','sot.r1.c30','qualification')
claim('17','7b:6','כגון (איוב טו, יח) אשר חכמים יגידו ולא כחדו מאבותם','אשר חכמים יגידו ולא כחדו מאבותם מובא כדוגמה.','anonymous quoted baraita');edge('17','7b:6','c17','c16','support')
claim('18','7b:7','יהודה הודה ולא בוש','יהודה הודה ולא בוש.','anonymous quoted exposition')
q('19','7b:7','מה היה סופו','מה היה סופו של יהודה?','anonymous quoted exposition')
claim('19','7b:7','נחל חיי העולם הבא','יהודה נחל חיי העולם הבא.','anonymous quoted exposition',question='q19');edge('19','7b:7','c19','q19','answer')
claim('20','7b:7','ראובן הודה ולא בוש','ראובן הודה ולא בוש.','anonymous quoted exposition')
q('21','7b:7','ראובן הודה ולא בוש מה היה סופו','מה היה סופו של ראובן?','anonymous quoted exposition')
claim('21','7b:7','ראובן הודה ולא בוש מה היה סופו נחל חיי העולם הבא','ראובן נחל חיי העולם הבא.','anonymous quoted exposition',question='q21');edge('21','7b:7','c21','q21','answer')
q('22','7b:7','ומה שכרן','מה שכרם של יהודה וראובן?')
q('23','7b:7','מה שכרן כדקא אמרינן','מדוע שואלים מה שכרם, והרי כבר נאמר?')
q('24','7b:7','אלא מה שכרן בעולם הזה','מה שכרם בעולם הזה, לאחר תיקון ניסוח השאלה?')
edge('23','7b:7','q23','q22','objection');edge('24','7b:7','q24','q22','correction')
claim('24','7b:7','(איוב טו, יט) להם לבדם נתנה הארץ ולא עבר זר בתוכם','להם לבדם נתנה הארץ ולא עבר זר בתוכם משיב על השכר בעולם הזה.',question='q24');edge('answer24','7b:7','c24','q24','answer')
claim('25','7b:8','בשלמא ביהודה אשכחן דאודי דכתיב (בראשית לח, כו) ויכר יהודה ויאמר צדקה ממני','הודאת יהודה נתמכת בוויכר יהודה ויאמר צדקה ממני.');edge('25','7b:8','c25','c18','support')
q('26','7b:8','אלא ראובן מנלן דאודי','מניין שראובן הודה?')
q('27','7b:9','מאי דכתיב (דברים לג, ו) יחי ראובן ואל ימות (דברים לג, ז) וזאת ליהודה','מה נדרש מסמיכות יחי ראובן ואל ימות אל וזאת ליהודה?','רבי יוחנן')
add('t27','attributions','7b:9',dict(surface='רבי שמואל בר נחמני',role='transmitter',candidates=['רבי שמואל בר נחמני'],scope='sot.r2.q27 and ensuing exposition7b10-11',transmission_chain=['רבי שמואל בר נחמני','רבי יוחנן']),'דא"ר שמואל בר נחמני אמר ר\' יוחנן',[prefix+'q27'])
claim('28','7b:10','כל אותן שנים שהיו ישראל במדבר היו עצמותיו. של יהודה מגולגלין בארון','כל שנות ישראל במדבר היו עצמות יהודה מגולגלות בארון.','רבי יוחנן',status='Reported aggadic exposition, not narrator identity collapsed')
claim('29','7b:10','עד שעמד משה ובקש עליו רחמים','משה עמד וביקש עליו רחמים.','רבי יוחנן')
q('30','7b:10','מי גרם לראובן שהודה','מי גרם לראובן שיודה?','משה',conds=['בתפילת משה המדווחת בדרשת רבי יוחנן'])
claim('30','7b:10','מי גרם לראובן שהודה יהודה','יהודה גרם לראובן שיודה.','משה',question='q30',status='Quoted prayer within reported exposition');edge('30','7b:10','c30','q30','answer');edge('reuven30','7b:10','c30','q26','answer')
claim('31','7b:10','וזאת ליהודה','וזאת ליהודה נקרא במסגרת הבקשה על יהודה.','משה',status='Scriptural appeal in reported prayer');edge('31','7b:10','c31','q27','answer')
for k,quote,prop,h,status in [
('32',"מיד (דברים לג, ז) שמע ה' קול יהודה",'שמע ה קול יהודה מובא בשלב הראשון של הבקשה.','משה','Scriptural prayer clause as expounded'),
('33','על איבריה לשפא','איבריו חזרו למקומם.','רבי יוחנן','Reported response within exposition'),
('34','ולא הוה קא מעיילין ליה למתיבתא דרקיעא','לא הכניסוהו למתיבתא דרקיעא.','רבי יוחנן','Unresolved intermediate condition'),
('35','(דברים לג, ז) ואל עמו תביאנו','ואל עמו תביאנו הוא נוסח הבקשה הבא.','משה','Scriptural prayer for next need'),
('36','ולא הוה קא ידע משקל ומטרח בשמעתא בהדי רבנן','לא ידע לשאת ולתת בשמועה עם החכמים.','רבי יוחנן','Next intermediate deficiency'),
('37','(דברים לג, ז) ידיו רב לו','ידיו רב לו הוא נוסח הבקשה הבא.','משה','Scriptural prayer for next need'),
('38','לא הוה קא סלקא ליה שמעתא אליבא דהילכתא','לא עלתה לו השמועה אליבא דהלכתא.','רבי יוחנן','Next intermediate deficiency'),
('39','(דברים לג, ז) ועזר מצריו תהיה','ועזר מצריו תהיה מסיים את הבקשה.','משה','Final quoted prayer; no invented explicit final outcome')]:claim(k,'7b:11',quote,prop,h,status=status)
edge('33','7b:11','c32','c33','support');edge('35','7b:11','c35','c34','answer');edge('37','7b:11','c37','c36','answer');edge('39','7b:11','c39','c38','answer')
# Reported-authority and Moses quote layers remain distinct; dialogue inference is explicit.
for k in ['28','29','33','34','36','38']:
 row('a'+k)['content']['role']='quoted_authority';row('a'+k)['uncertainty']=['R. Yohanan attribution carried from7b9 through uninterrupted exposition; name not repeated in this core.'];row('a'+k)['evidence'].append(ev('7b:9','דא"ר שמואל בר נחמני אמר ר\' יוחנן'));row('a'+k)['links'].append(prefix+'t27')
for k in ['31','32','35','37','39']:
 row('a'+k)['content']['role']='quoted_authority';row('a'+k)['uncertainty']=['Moses prayer role inferred from explicit אמר לפניו in7b10 and sequence; not a new direct historical transcript.'];row('a'+k)['evidence'].append(ev('7b:10','עד שעמד משה ובקש עליו רחמים אמר לפניו'))
claim('40','7b:12','בשלמא יהודה דאודי כי היכי דלא תישרף תמר','הודאת יהודה מובנת כדי שתמר לא תישרף.')
q('41','7b:12','אלא ראובן למה ליה דאודי','מדוע ראובן הודה?')
claim('41','7b:12','והאמר רב ששת חציף עלי (בר ישראל) דמפריט חטאיה','רב ששת אמר שחצוף בעיניו מי שמפרט חטאיו.','רב ששת',conds=['מפרט חטאיו'],status='Quoted norm motivating question, not Rav himself');edge('41','7b:12','c41','q41','support')
claim('42','7b:12','כי היכי דלא ליחשדו אחוהי','ראובן הודה כדי שלא יחשדו באחיו.','anonymous reply',question='q41',status='Local justification, not blanket repeal of Rav Sheshet norm');edge('42','7b:12','c42','q41','answer');edge('exception42','7b:12','c42','c41','qualification')
q('43','7b:13','שמעת מינה כותבין שובר','האם מכאן שכותבים שובר?')
claim('43','7b:13','שמעת מינה כותבין שובר','מוצעת מסקנה שכותבים שובר מן הלשון שוברת.','anonymous Gemara',mode='hypothetical',status='Initial inference, not established conclusion',question='q43');edge('43','7b:13','sot.r1.c31','q43','support')
claim('44','7b:14','אמר אביי תני מקרעת','אביי מציע לשנות מקרעת.','אביי',question='q43',status='Initial textual proposal, objected to by Rava');edge('44','7b:14','c44','q43','answer')
q('45','7b:14','א"ל רבא והא שוברת קתני','והרי שנויה הלשון שוברת, כנגד הצעת מקרעת?','רבא');edge('45','7b:14','q45','c44','objection')
claim('46','7b:14','אלא אמר רבא במקום שאין כותבין כתובה עסקינן','רבא מעמיד במקום שאין כותבים כתובה.','רבא',conds=['מקום שאין כותבים כתובה'],question='q43',status='Revised local explanation, preserves literal שוברת');edge('46','7b:14','c46','q43','answer');edge('revision46','7b:14','c46','c44','correction');edge('prior46','7b:14','c46','sot.r1.c31','qualification')
q('47','7b:15','מעלין אותה','מה מקום להעלות אותה, והרי היא כבר עומדת שם?');row('q47')['evidence'].append(ev('8a:1','התם קיימא'));row('uq47')['evidence']=row('q47')['evidence'].copy();row('aq47')['evidence']=row('q47')['evidence'].copy()
claim('47','8a:1','התם קיימא','היא כבר עומדת שם.','anonymous Gemara',status='Premise of cross-folio question');edge('47','8a:1','c47','q47','support')
claim('48','8a:1','דמסקינן לה ומחתינן לה','מעלים ומורידים אותה.','anonymous reply',question='q47');edge('48','8a:1','c48','q47','answer')
claim('49','8a:1','כדי לייגעה','התנועה נועדה לייגעה.','anonymous reply');edge('49','8a:1','c49','c48','support')
claim('50','8a:1','דתניא רבי שמעון בן אלעזר אומר בית דין מסיעין את העדים ממקום למקום','רבי שמעון בן אלעזר אומר שבית דין מסיעים את העדים ממקום למקום.','רבי שמעון בן אלעזר',status='Quoted analogous witness procedure')
claim('51','8a:1','כדי שתטרף דעתן עליהן','המטרה שתיטרף דעתם עליהם.','רבי שמעון בן אלעזר')
claim('52','8a:1','ויחזרו בהן','המטרה שיחזרו בהם.','רבי שמעון בן אלעזר');edge('51','8a:1','c51','c50','support');edge('52','8a:1','c52','c50','support');edge('analogy50','8a:1','c50','c48','analogy')
claim('53','8a:2',"בשלמא סוטות דכתיב (במדבר ה, יח) והעמיד הכהן את האשה לפני ה'",'העמדת סוטות מוסברת בפסוק והעמיד הכהן את האשה לפני ה.')
claim('54','8a:2','מצורעין נמי דכתיב (ויקרא יד, יא) והעמיד הכהן המטהר וגו\'','העמדת מצורעים מוסברת בפסוק והעמיד הכהן המטהר.');edge('53','8a:2','c53','sot.r1.c33','support');edge('54','8a:2','c54','sot.r1.c33','support')
q('55','8a:2','אלא יולדת מאי טעמא','מה הטעם להעמדת יולדת שם?')
claim('55','8a:3','אילימא משום דאתיין וקיימין אקורבנייהו','מוצע שהיולדות באות ועומדות על קורבנן.','anonymous proposed explanation',mode='hypothetical',question='q55',status='Proposed reason, ensuing challenge expands included cases')
claim('56','8a:3','דתניא אין קרבנו של אדם קרב אלא אם כן עומד על גביו','אין קורבנו של אדם קרב אלא אם כן עומד על גביו.','anonymous quoted baraita',conds=['הקרבת קורבנו']);edge('56','8a:3','c56','c55','support')
q('57','8a:3','אי הכי זבין וזבות נמי','אם כך, האם גם זבים וזבות צריכים להיכלל?')
claim('57','8a:3','אה"נ','אכן גם זבים וזבות נכללים.','anonymous reply',question='q57',status='Accepts extension, does not reject standing-by-offering reason');edge('57','8a:3','c57','q57','answer')
claim('58','8a:3','ותנא חדא מינייהו נקט','התנא נקט אחת מהדוגמאות.','anonymous reply',question='q57');edge('58','8a:3','c58','q57','answer');edge('55','8a:3','c55','q55','answer')
claim('59','8a:4','ת"ר אין משקין שתי סוטות כאחת','אין משקים שתי סוטות כאחת.','anonymous baraita first tanna',conds=['שתי סוטות כאחת'],unc=['8a5 identifies first tanna as R. Shimon;8a6 trembling distinction remains subject to8a7–9 bundling restriction.'])
claim('60','8a:4','כדי שלא יהא לבה גס בחבירתה','הטעם שלא יהא לבה גס בחברתה.','anonymous baraita first tanna');edge('60','8a:4','c60','c59','support')
claim('61','8a:4','רבי יהודה אומר לא מן השם הוא זה','רבי יהודה דוחה טעם זה.','רבי יהודה',status='Disputes rationale, not the basic prohibition');edge('61','8a:4','c61','c60','objection')
claim('62','8a:4','אלא אמר קרא (במדבר ה, טז) אותה לבדה','רבי יהודה לומד אותה לבדה מן הפסוק.','רבי יהודה');edge('62','8a:4','c62','c59','support')
q('63','8a:5','ות"ק הכתיב אותה','כיצד התנא הראשון מתייחס לפסוק אותה?')
claim('63','8a:5','ת"ק ר"ש היא','התנא הראשון הוא רבי שמעון.','anonymous interpreter',question='q63',status='Explicit retrospective identification; source says R. Shimon without patronymic')
claim('64','8a:5','דדריש טעם דקרא','רבי שמעון דורש טעם המקרא.','anonymous interpreter',question='q63',status='Anonymous characterization of named authority');edge('64','8a:5','c64','c63','support')
q('65','8a:5','מה טעם אותה לבדה','מה הטעם לאותה לבדה לפי פירוש דברי התנא הראשון?','anonymous interpretation of first tanna')
claim('65','8a:5','כדי שלא יהא לבה גס בחבירתה','הטעם לאותה לבדה הוא שלא יהא לבה גס בחברתה.','רבי שמעון',question='q65',status='Reported reasoning identified by anonymous narrator');edge('65','8a:5','c65','q65','answer');edge('63','8a:5','c63','q63','answer');edge('answer65','8a:5','c65','q63','answer')
add('ident63','attributions','8a:5',dict(surface='ת"ק ר"ש היא',role='quoted_authority',candidates=['רבי שמעון'],scope='sot.r2.c59/c60 first-tanna rule and reason',transmission_chain=[]),'ת"ק ר"ש היא',[prefix+'c59',prefix+'c60'],['Retrospective explicit identification by anonymous narrator; no patronymic silently assigned.'])
q('66','8a:6','מאי בינייהו','מה ההבדל המעשי בין הטעמים?')
claim('66','8a:6','איכא בינייהו רותתת','ההבדל הוא ברותתת.','anonymous reply',conds=['רותתת'],question='q66',status='Local distinction, not unrestricted final permission',unc=['Names are not repeated in this clause. Reason-based inference: trembling removes comfort rationale while Judah verse rationale remains; this alignment is inferential.8a7 objects from prohibition of bundling mitzvot;8a9 reports Abaye or alternatively Rav Kahana distinguishing one priest/two priests. Do not convert into unrestricted permission.']);edge('66','8a:6','c66','q66','answer');edge('dist66','8a:6','c60','c62','distinction')
# Complete named speaker/report-role distinction for quoted source occurrences.
for k in ['06','07','08','09','41','50','51','52','61','62','65']:row('a'+k)['content']['role']='quoted_authority'
#7b10 report marker supports Moses attribution without collapsing the reporting chain.
row('a30')['content']['role']='quoted_authority';row('a30')['evidence'].append(ev('7b:10','עד שעמד משה ובקש עליו רחמים אמר לפניו'))
row('aq30')['content']['role']='quoted_authority'
# q27 is a reported question, not an anonymous new voice.
row('aq27')['content']['role']='quoted_authority'

# Use the actual repeated question marker, not the first lemma occurrence.
s47=byref['Sotah 7b:15'];i47=s47['text'].rindex('מעלין אותה');ev47=dict(segment_id=s47['id'],start_char=i47,end_char=i47+len('מעלין אותה'),quote='מעלין אותה')
for k in ['q47','uq47','aq47']:row(k)['evidence'][0]=ev47
# No new claim is imposed on quoted questions or lemma-only cores.
groups=[('s1',['7b:2'],'Mishnah viewing and exclusions; inherited beginning','open_left'),('s2',['7b:3'],'Derivation of great court by Torah comparison','closed'),('s3',['7b:4','7b:5'],'Warning contradiction and erasure timing resolution','closed'),('s4',['7b:'+str(i) for i in range(6,13)],'Confession exempla, reported exposition, and Reuven justification','closed'),('s5',['7b:13','7b:14'],'Receipt inference, Abaye proposal and Rava revision','closed'),('s6',['7b:15','8a:1'],'Cross-folio ascent question and tiring movement analogy','closed'),('s7',['8a:2','8a:3'],'Location rationales and additional offering cases','closed'),('s8',['8a:4','8a:5','8a:6'],'Two-women prohibition, rival rationales and qualified trembling difference','open_right')]
for k,refs,title,boundary in groups:
 add(k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]));R[-1]['evidence']=[ev(ref) for ref in refs]
e=edge('previous','7b:2','sot.r1.s3','s1','continuation');e['origin']='editorial_inference';e['content']['explicitness']='editorial_reconstruction'
notes={
'7b:2':'Mishnah viewer permission, slave/maid exclusion, comfort rationale, women wording and admonitory verse separately retained.8b8 challenges apparent women-only reading; Abaye proposal and Rava objection/revision read through8b10. Literal מותרות remains; Rava contextual חייבות not silently substituted. No prior context-evidence rows overlap core; prior observation context is not prior core completion.',
'7b:3':'Question of great-court basis; Hiyya bar Gamda transmits Yosei bar Hanina, not anonymous derivation or Hiyya own position. Both תורה verses and71-person analogy retained; links prior Jerusalem-court claim.',
'7b:4':'Anonymous contradiction juxtaposes warning against drinking and quoted baraita encouragement. If certain of purity is an explicit condition. Dry-remedy analogy and wound/no-wound branches separate; no literal medical prescription. Timing resolved next core.',
'7b:5':'Anonymous לא קשיא resolves by before/after scroll erasure. כאן clauses do not restate warnings; contextual alignment labeled in uncertainty. No invented named speaker or rejection of either conditioned warning.',
'7b:6':'Quoted baraita specifies aggadah and scriptural events with Job18 verse. Link to earlier Mishnah speech; following Judah/Reuven examples retained in succeeding cores.',
'7b:7':'Separate Judah/Reuven confession and world-to-come outcomes with explicit rhetorical outcome questions. What reward question, objection already said, and revision to this-world question retained separately; Job19 answer follows. Source occurrences not merged and first question not erased.',
'7b:8':'Judah confession verse supplies support; explicit question asks source for Reuven confession. No forced scriptural quotation of Reuven confession absent in core.',
'7b:9':'Shmuel bar Nahmani transmits Yohanan, whose explicit juxtaposition question launches exposition. Continued attributions carry this evidence and qualify inference from uninterrupted report. No independent assertion invented for question-only verse citation.',
'7b:10':'Reported Yohanan exposition: Judah bones rolling, Moses intervention, quoted causal question and Judah answer, scriptural appeal. Moses quoted role distinct from Yohanan report and Shmuel transmission. Reuven confession source question linked. No inferred final outcome beyond source.',
'7b:11':'Prayer clauses and staged consequences/deficiencies retained atomically: bones reassemble, nonentry, inability to debate, failure to reach halakhah, each succeeding prayer. Attribution to Moses prayer is qualified from7b10; Yohanan report from7b9. Final prayer not converted into unstated success.',
'7b:12':'Judah confession saves Tamar; question why Reuven confessed invokes Rav Sheshet criticism of detailing sins. Anonymous reply prevents suspicion of brothers. Preserve local exception rather than blanket rejection of norm; Rav Sheshet not Rav.',
'7b:13':'Explicit inference-question proposes writing receipt from literal שוברת, linked to prior canonical Mishnah c31. Not treated as settled because7b14 supplies Abaye proposal and Rava revision.',
'7b:14':'Abaye מקרעת proposal, Rava explicit objection שוברת, and Rava alternative unwritten-ketubah setting retained. No silent replacement of original wording or collapsing proposals into accepted final law.',
'7b:15':'Repeated מעלין אותה is question marker, joined to8a1 התם קיימא across folio. Lemma does not create a duplicate procedural claim. Question utterance and anonymous attribution have exact two-core evidence.',
'8a:1':'Cross-folio premise already there, up/down movement and fatigue purpose separate. Shimon ben Elazar quoted witness movement, disturbed mind and retraction purposes are distinct; analogy supports procedure without equating witnesses with sotah or manufacturing personal motive.',
'8a:2':'Sotah and leper standing verses distinct support for prior location list; postpartum rationale explicitly questioned. Source does not here state a new named authority.',
'8a:3':'Offering-attendance proposal and quoted attendance rule; challenge includes both zavin and zavot. Reply yes and tanna one-example selection retained; initial proposal not erased or falsely declared rejected.',
'8a:4':'Anonymous first-tanna no-two-women rule, comfort reason, Judah rejection of reason and אותה לבדה scriptural warrant separate. Shared surface prohibition is not itself disagreement; reason is. Following narrator identifies first tanna as R. Shimon.',
'8a:5':'Question first tanna versus אותה; anonymous explicit R. Shimon identification and reason-of-verse characterization distinct from quoted authority. Explanatory מה טעם question preserved with comfort answer. No patronymic forced; retrospective authority occurrence linked to original rule/reason.',
'8a:6':'Explicit practical-difference question and trembling answer. Names not repeated: reason-based alignment is inference only.8a7–9 objection from bundling mitzvot and alternative Abaye/Rav Kahana one/two-priest resolution read; no unrestricted permission or forced report identity. Structural tail remains open; successor cores earn no coverage.'}
zero={
('7b:2','questions'):'Rule, exceptions, rationale and supporting verse are declarative here; the apparent wording tension is raised only in8b8, not converted into a core question.',
('7b:5','questions'):'לא קשיא is an answer to7b4; no new explicit interrogative in before/after distinction.',
('7b:6','questions'):'תנו רבנן introduces a speech-content instruction and example verse; no source interrogative in this core.',
('7b:9','claims'):'מאי דכתיב frames the paired verses as a question; substantive exposition begins7b10. Continued attribution evidence does not create a new core proposition.',
('7b:9','positions'):'The core poses the reported Yohanan scriptural question; no independent answer-position before continuation.',
('7b:9','edges'):'Reported question and transmitter chain are represented; the answer relation requires ensuing exposition, not an invented directed relation here.',
('7b:11','questions'):'Prayer requests and narrated staged deficiencies are not explicit interrogatives; their petition/response roles remain in utterances/claims/edges.',
('7b:15','claims'):'Mishnah lemma repeated as a question, completed by התם קיימא8a1; no independent new assertion beyond earlier canonical location rule.',
('7b:15','positions'):'Cross-folio question has no new answer-position in this core; next core contains anonymous reply.',
('7b:15','edges'):'Question premise and reply evidence occur8a1; no separate directed edge invented from repeated lemma.',
('8a:4','questions'):'First tanna and Judah assert competing rationales; לא מן השם הוא זה is a declarative rejection, not a separate interrogative. Explicit challenge appears8a5.'}
coverage=[];cells=[]
for core in scope['cores']:
 sid=core['id'];assert S[sid]['text_sha256']==core['text_sha256'];assert not any(c['segment_id']==sid and c['extraction_state']=='completed' for c in base['coverage']);ref=S[sid]['ref'];short=ref.removeprefix('Sotah ')
 for layer in r.LAYERS:
  items=[x for x in R if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])];ids=[x['id'] for x in items];result='records_found' if items else 'none_found_after_pass'
  if not items:assert (short,layer) in zero,(short,layer)
  detail=notes[short]+(' Omission reread matched each source clause, rhetorical/proposed questions, conditions, named report roles, anonymous voices and revisions; necessary continuation checked without extra core credit.' if layer=='reconciliation' else (' '+layer+' source findings: '+' | '.join(str(x['content']) for x in items) if items else ' '+layer+' zero rationale: '+zero[(short,layer)]))
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=detail))
  cells.append(dict(segment_id=sid,ref=ref,layer=layer,source_text_sha256=S[sid]['text_sha256'],observed_result=result,produced_record_ids=ids,observation=detail,evidence=[ev(short)],findings=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==sid]) for x in items],uncertainty=[u for x in items for u in x['uncertainty']],observer='/root/sanhedrin',independent_review=False))
p=dict(schema_version=r.VERSION,tractate=J['tractate'],owner='/root/sanhedrin',epoch=4,source_sha256=J['source_sha256'],protocol_sha256=J['protocol_sha256'],schema_sha256=J['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/sanhedrin',model_id=None),records=R,coverage=coverage,open_tails=base['open_tails']+[prefix+'s1',prefix+'s8'])
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
state=r.empty()
try:
 for h in base['proposals']:
  path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
 assert state==base and len(base['proposals'])==15
 ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph]
except Exception as exc:
 failure=dict(error=repr(exc),candidate_sha256=r.sha(r.encoded(p)));r.immutable(out/('NATIVE_FAILURE_'+failure['candidate_sha256']+'.json'),r.encoded(failure));r.immutable(out/('FAILED_CANDIDATE_'+failure['candidate_sha256']+'.json'),r.encoded(p));raise
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160 and all(n==241 for n in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(x==newrows[x['id']] for x in base['records'])
obs=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],authority_sha256=r.sha(ap.read_bytes()),neutral_packet_sha256=auth['neutral_packet']['sha256'],source_sha256=J['source_sha256'],observer='/root/sanhedrin',independent_review=False,cells=cells,context_read_current=['Sotah 7b:1']+['Sotah 8a:'+str(i) for i in range(7,15)]+['Sotah 8b:'+str(i) for i in range(1,19)]+['Sotah 9a:'+str(i) for i in range(1,16)],prior_context_read='6b2–7b1 in preceding producer cycles; complete neutral packet verified bytewise.9b continuation packet rows not needed for current20 and not claimed newly read.',extra_context_coverage=False)
baseids={x['id'] for x in base['records']};newids={x['id'] for x in R};deps=[]
for x in R:
 d=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in baseids|newids:d.add(v)
 assert d<=baseids|newids;deps.append(dict(record_id=x['id'],new_dependencies=sorted(d&newids),accepted_base_dependencies=sorted(d&baseids)))
inventory=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],dependencies=deps,reused_context_records=[],prior_completed_cells_for_reused_cores=0,base_records_unchanged=len(base['records']),native_supersessions=[],policy='Earlier context observations are not accepted evidence records or core completion. No overlap evidence rows found; existing canonical targets reused by links, never recreated. All prior qualified/revised history remains unchanged; block3 inactive.')
exposure=dict(actual_preparer='/root/sanhedrin',session_id=None,current20_independent_labels_seen=False,current_method='Original source and neutral packet only; no current independent reader/comparator output accessed.',prior_history='Block1 bounded frozen comparison and repairs plus prior continuation source exposure; all earlier qualification chronology remains visible. Independent fresh reader remains separate.',canonical_writes=False)
for name,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('dependency_inventory.json',inventory),('review_exposure.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'] and r.read(job/'OWNER.json')==auth['owner']
from datetime import datetime,timezone
receipt=dict(status='DETACHED_BLOCK02_FROZEN_NOT_PROMOTED',utc_freeze=datetime.now(timezone.utc).isoformat(),owner=auth['owner'],base_snapshot_sha256=auth['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),dependency_inventory_sha256=r.sha(r.encoded(inventory)),source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],authority_sha256=r.sha(ap.read_bytes()),neutral_packet_sha256=auth['neutral_packet']['sha256'],base_replay_pass=True,historical_proposals_replayed=15,native_detached_apply_pass=True,old_records_unchanged=len(base['records']),new_records=len(R),reused_accepted_context_records=0,exact_cores=20,exact_cells=160,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_review_completed=False,ml_eligible=False,qualification=False,next_unprocessed='Sotah 8a:7',successors_active=False,token_usage=None,cost=None,files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
if (out/'DRAFT_RECEIPT.json').exists():receipt['utc_freeze']=r.read(out/'DRAFT_RECEIPT.json')['utc_freeze']
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print('HASHES',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],receipt['dependency_inventory_sha256'],r.sha((out/'DRAFT_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(coverage))
