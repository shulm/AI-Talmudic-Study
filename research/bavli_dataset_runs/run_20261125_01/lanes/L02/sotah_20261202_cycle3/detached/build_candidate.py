from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;parent=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ap=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/SOTAH_CYCLE3_DETACHED_AUTHORIZATION.json');auth=r.read(ap);ready=r.read(parent/'READINESS_001.json');scope=r.read(parent/'PROPOSED_SCOPE.json')
assert r.sha((parent/'READINESS_001.json').read_bytes())==auth['producer_readiness_sha256'];assert r.sha((parent/'PROPOSED_SCOPE.json').read_bytes())==auth['scope_sha256'];assert r.sha((parent/'SOURCE_PACKET.json').read_bytes())==ready['source_packet_sha256']
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256']
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};R=[];prefix='sot.c3.'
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
alts=['רב חסדא','מר עוקבא']
claim('01','5a:14','כל אדם שיש בו גסות הרוח אמר הקב"ה אין אני והוא יכולין לדור בעולם','על בעל גסות הרוח נאמר שאין הקב״ה והוא יכולים לדור בעולם.','רב חסדא / מר עוקבא',conds=['גסות הרוח'],candidates=alts,unc=['ואיתימא preserves alternative speaker, not joint authorship.'])
row('a01')['evidence'].insert(0,ev('5a:14','אמר רב חסדא ואיתימא מר עוקבא'))
add('quoted01','attributions','5a:14',dict(surface='הקב״ה',role='quoted_authority',candidates=['הקב״ה'],scope=prefix+'c01',transmission_chain=[]),'אמר הקב"ה אין אני והוא יכולין לדור בעולם',[prefix+'c01'])
claim('02','5a:14',"שנא' (תהלים קא, ה) מלשני בסתר רעהו אותו אצמית גבה עינים ורחב לבב אותו לא אוכל אל תקרי אותו אלא אתו לא אוכל",'אותו לא אוכל נדרש אתו לא אוכל כתמיכה באי הדירה עם גבה לב.','רב חסדא / מר עוקבא',candidates=alts,unc=['Alternative speaker inherited from opening.']);edge('02','5a:14','c02','c01','support')
claim('03','5a:14',"איכא דמתני לה אמספרי לשון הרע שנא' מלשני בסתר רעהו אותו אצמית",'יש השונים את האמירה על מספרי לשון הרע, עם ראיית מלשני בסתר רעהו.','anonymous variant reporter',conds=['מספרי לשון הרע — גרסת יעד חלופית'],status='Alternative target of same reported teaching',unc=['Variant reporter anonymous; speaker alternatives in opening not resolved.'])
edge('03','5a:14','c03','c01','distinction','איכא דמתני לה אמספרי לשון הרע')
claim('04','5a:15','כל אדם שיש בו גסות הרוח אפילו רוח קימעא עוכרתו','בעל גסות הרוח אפילו רוח מועטת עוכרתו.','רבי אלכסנדרי',conds=['גסות הרוח'])
claim('05','5a:15','שנאמר (ישעיהו נז, כ) והרשעים כים נגרש','הרשעים כים נגרש הוא בסיס דימוי האדם לים.','רבי אלכסנדרי');edge('05','5a:15','c05','c04','support')
claim('06','5a:15','ומה ים שיש בו כמה רביעיות רוח קימעא עוכרתו אדם שאין בו אלא רביעית אחת עאכ"ו','קל וחומר מן הים שיש בו רביעיות רבות ונעכר מרוח מועטת לאדם שיש בו רביעית אחת.','רבי אלכסנדרי',status='Source homiletic a-fortiori warrant, not modern physiological assertion');edge('06','5a:15','c06','c04','support')
claim('07','5a:16','ת"ח צריך שיהא בו אחד משמונה בשמינית','תלמיד חכם צריך אחד משמונה בשמינית מן הגסות שבדיון.','רב',conds=['תלמיד חכם'],status='Initial limited-measure saying; later counterstatement retained')
add('trans07','attributions','5a:16',dict(surface='רבי חייא בר אשי',role='transmitter',candidates=['רבי חייא בר אשי'],scope=prefix+'c07',transmission_chain=['רבי חייא בר אשי','רב']),'א"ר חייא בר אשי אמר רב',[prefix+'c07'])
claim('08','5a:16','ומעטרא ליה כי סאסא לשבולתא','המידה מעטרת את תלמיד החכם כסאסא לשבולת.','רב הונא בריה דרב יהושע',conds=['אותה מידה בתלמיד חכם'],unc=['Botanical expression retained without forced identification.']);edge('08','5a:16','c08','c07','support','א"ר הונא בריה דרב יהושע ומעטרא ליה כי סאסא לשבולתא')
claim('09','5a:16','בשמתא דאית ביה','רבא אומר בשמתא למי שיש בו.','רבא',conds=['גסות הרוח בהקשר תלמיד חכם'],status='First arm of paired statement',unc=['No unstated numeric threshold added to paired curse.'])
claim('10','5a:16','ובשמתא דלית ביה','רבא אומר בשמתא גם למי שאין בו.','רבא',conds=['אין בו מן המידה בהקשר תלמיד חכם'],status='Second arm retained with first',unc=['Tension retained; no unsupported dose-based reconciliation.']);edge('10','5a:16','c10','c09','distinction')
claim('11','5a:17','לא מינה ולא מקצתה','רב נחמן בר יצחק שולל את הגסות ואף מקצתה.','רב נחמן בר יצחק',status='Counterstatement to limited allowance; no retraction assigned to Rav')
q('12','5a:17',"מי זוטר דכתיב ביה (משלי טז, ה) תועבת ה' כל גבה לב",'וכי קל הדבר שנאמר בו תועבת ה׳ כל גבה לב?','רב נחמן בר יצחק')
claim('12','5a:17',"דכתיב ביה (משלי טז, ה) תועבת ה' כל גבה לב",'תועבת ה׳ כל גבה לב הוא טעם לשלילת אף מקצת גסות.','רב נחמן בר יצחק');edge('12','5a:17','c12','c11','support');edge('11','5a:17','c11','c07','objection')
claim('13','5a:18','אין תפלתו של אדם נשמעת אא"כ משים לבו כבשר','תפילת אדם נשמעת רק אם משים לבו כבשר.','חזקיה',conds=['משים לבו כבשר'])
claim('14','5a:18',"שנא' (ישעיהו סו, כג) והיה מדי חדש בחדשו [וגו'] יבא כל בשר להשתחוות וגו'",'יבא כל בשר להשתחוות הוא ראיית דרשת הלב כבשר.','חזקיה');edge('14','5a:18','c14','c13','support')
claim('15','5a:19','בשר כתיב ביה (ויקרא יג, יח) ונרפא','בבשר כתוב ונרפא.','רבי זירא',status='Lexical scriptural observation')
claim('16','5a:19','אדם לא כתיב ביה ונרפא','באדם לא כתוב ונרפא.','רבי זירא',status='Negative lexical counterpart, not medical prognosis');edge('16','5a:19','c16','c15','distinction')
claim('17','5a:20','אד"ם א"פר ד"ם מ"רה','אדם נדרש כראשי תיבות אפר דם מרה.','רבי יוחנן',status='Letter homily')
claim('18','5a:20','בש"ר ב"ושה ס"רוחה ר"מה','בשר נדרש בושה סרוחה רמה.','רבי יוחנן',status='Initial letter homily')
claim('19','5a:20','איכא דאמרי שאול דכתיב בשין','גרסה חלופית אומרת שאול משום הכתיב בשין.','anonymous variant reporter',status='Alternative middle item retained',unc=['No named reporter or rejection of initial version inferred.']);edge('19','5a:20','c19','c18','correction','איכא דאמרי שאול דכתיב בשין')
claim('20','5a:21','כל אדם שיש בו גסות הרוח לסוף נפחת','בעל גסות הרוח סופו נפחת.','רב אשי',conds=['גסות הרוח'],status='Claim followed by proof after folio break')
claim('21','5b:1','(ויקרא יד, נו) ולשאת ולספחת','ולשאת ולספחת הוא הפסוק לדרשת נפחת מן הגסות.','רב אשי');row('a21')['evidence'].insert(0,ev('5a:21','א"ר אשי'));edge('21','5b:1','c21','c20','support');row('e21')['evidence'].insert(0,ev('5a:21'))
claim('22','5b:1',"ואין שאת אלא לשון גבוה שנא' (ישעיהו ב, יד) ועל [כל] ההרים הרמים ועל [כל] הגבעות הנשאות",'שאת נדרש כלשון גובה עם ראיית הגבעות הנשאות.','רב אשי',status='Continuation of Ashi proof');edge('22','5b:1','c22','c21','support')
claim('23','5b:1','ואין ספחת אלא טפילה שנאמר (שמואל א ב, לו) ספחני נא אל אחת הכהונות לאכל פת לחם','ספחת נדרש כטפילה עם ראיית ספחני נא.','רב אשי',status='Continuation of Ashi proof');edge('23','5b:1','c23','c21','support')
claim('24','5b:2','שבשעה שבית המקדש קיים אדם מקריב עולה שכר עולה בידו מנחה שכר מנחה בידו','בזמן המקדש, מקריב עולה מקבל שכר עולה ומקריב מנחה שכר מנחה.','רבי יהושע בן לוי',conds=['בית המקדש קיים'],status='Paired baseline for homiletic contrast')
claim('25','5b:2','אבל מי שדעתו שפלה מעלה עליו הכתוב כאילו הקריב כל הקרבנות כולם','מי שדעתו שפלה נחשב כאילו הקריב כל הקרבנות.','רבי יהושע בן לוי',conds=['דעתו שפלה']);edge('25','5b:2','c25','c24','distinction')
claim('26','5b:2','שנאמר (תהלים נא, יט) זבחי אלהים רוח נשברה','זבחי אלהים רוח נשברה הוא ראיית כל הקרבנות.','רבי יהושע בן לוי');edge('26','5b:2','c26','c25','support')
claim('27','5b:2','ולא עוד אלא שאין תפלתו נמאסת','תפילת מי שדעתו שפלה אינה נמאסת.','רבי יהושע בן לוי',conds=['דעתו שפלה'])
claim('28','5b:2','שנאמר (תהלים נא, יט) לב נשבר ונדכה אלהים לא תבזה','לב נשבר ונדכה לא תבזה הוא ראיית קבלת תפילתו.','רבי יהושע בן לוי');edge('28','5b:2','c28','c27','support')
claim('29','5b:3','כל השם אורחותיו בעולם הזה זוכה ורואה בישועתו של הקב"ה','השם אורחותיו בעולם הזה זוכה לראות בישועת הקב״ה.','רבי יהושע בן לוי',conds=['שם אורחותיו בעולם הזה'],unc=['Expanded ריב״ל from immediately preceding explicit name; precise vocalization not copied into unpointed original.'])
claim('30','5b:3','שנאמר (תהלים נ, כג) ושם דרך אראנו בישע אלהים אל תקרי ושם אלא ושם דרך','ושם דרך ואל תקרי הם ראיית האמירה.','רבי יהושע בן לוי',unc=['Unpointed ושם repeated; interpretive vocalization difference remains unspecified in exact quotation.']);edge('30','5b:3','c30','c29','support')
q('31','5b:4','הא גופא קשיא','כיצד מתיישבים חלקי המשנה בדיבור עם אותו איש?');row('q31')['evidence'].append(ev('5b:5'))
claim('31','5b:4','אמרת אמר לה בפני שנים אל תדברי עם איש פלוני זה','הרישא מובאת כאומר לה בפני שניים אל תדברי עם איש פלוני.','anonymous quotation of Mishnah',conds=['אמירה בפני שניים'],status='Quoted wording that generates initial inference')
claim('32','5b:4','אלמא דבור סתירה הוא','הנחת הקושיה: דיבור נחשב כאן סתירה.',mode='hypothetical',status='Initial inference challenged by next clause, replaced by Abaye explanation');edge('32','5b:4','c32','c31','support')
claim('33','5b:5','דיברה עמו עדיין מותרת לביתה ומותרת לאכול בתרומה','בסיפא דיברה עמו ועדיין מותרת לביתה ובתרומה.','anonymous quotation of Mishnah',conds=['דיברה עמו'],status='Quoted counter-clause')
claim('34','5b:5','אלמא דבור לא כלום הוא','מן הסיפא מוסק שדיבור אינו כלום לעניין זה.',status='Opposing inference inside question');edge('34','5b:5','c33','c32','objection');edge('34proof','5b:5','c33','c34','support')
claim('35','5b:6','אל תדברי ודברה אל תדברי ונסתרה (ולא כלום)','באומר אל תדברי: בין דיברה בין נסתרה, ולא כלום.','אביי',conds=['אמר אל תדברי','דיברה או נסתרה'],status='Replacement reading of Mishnah; parenthetical wording retained',question='q31',unc=['(ולא כלום) appears parenthetically in source and is retained, not silently discarded.'])
claim('36','5b:6','אל תסתרי ודברה עמו עדיין מותרת לביתה ומותרת לאכול בתרומה','אם אמר אל תסתרי ורק דיברה, עדיין מותרת לביתה ובתרומה.','אביי',conds=['אמר אל תסתרי','דיברה עמו בלבד'],question='q31')
claim('37','5b:6','נכנסה עמו לבית הסתר ושהתה כדי טומאה אסורה לביתה ואסורה לאכול בתרומה','אם נכנסה לבית הסתר ושהתה כדי טומאה, אסורה לביתה ובתרומה.','אביי',conds=['לאחר אל תסתרי','נכנסה עמו לבית הסתר','שהתה כדי טומאה'],question='q31')
for k in ['35','36','37']:edge(k,'5b:6','c'+k,'q31','answer')
edge('correction35','5b:6','c35','c32','correction');edge('dist37','5b:6','c37','c36','distinction')
claim('38','5b:7','ואם מת חולצת','אם מת הבעל, חולצת.','anonymous quotation of Mishnah',conds=['מת הבעל','הסוטה שבמשנה'],status='Mishnah lemma, not new anonymous legislation')
q('38','5b:7','אמאי תתייבם נמי יבומי','מדוע חולצת ולא תתייבם גם?',conds=['מת הבעל','אותה סוטה'])
claim('39','5b:8','לאיש אחר ולא ליבם','לאיש אחר נדרש ולא ליבם.','רב יוסף',conds=['אותה סוטה לאחר מות הבעל'],status='First reported explanation for exclusion from yibbum',question='q38')
claim('40','5b:8','אמר קרא (דברים כד, ב) ויצאה מביתו והלכה והיתה לאיש אחר','ויצאה והיתה לאיש אחר הוא הפסוק לדרשת רב יוסף.','רב יוסף');edge('40','5b:8','c40','c39','support');edge('39','5b:8','c39','q38','answer')
q('41','5b:9','אלא מעתה חליצה נמי לא תיבעי','אם היא מופקעת מן היבם, אף חליצה לא תצטרך?','אביי',conds=['לפי דרשת לאיש אחר ולא ליבם']);edge('41','5b:9','q41','c39','objection')
q('42','5b:9','אילו איתיה לבעל מי לא בעיא גט','אם הבעל היה חי, האם לא הייתה צריכה גט?','רב יוסף',conds=['אילו הבעל חי'])
claim('42','5b:9','השתא נמי תיבעי חליצה','גם עתה צריכה חליצה, בדומה לצורך בגט אילו היה הבעל חי.','רב יוסף',conds=['מת הבעל','כמו צורך בגט בחיי הבעל'],status='Reply to Abaye in first report',question='q41');row('c42')['evidence'].insert(0,ev('5b:9','אילו איתיה לבעל מי לא בעיא גט'));edge('42','5b:9','c42','q41','answer');edge('42proof','5b:9','q42','c42','support')
claim('43','5b:10','רחמנא אמר ויצאה מביתו והלכה והיתה לאיש אחר דלא ליסתריה לביתיה','בגרסה אחרת רב יוסף מפרש העברתה לאחר כדי שלא תסתור את ביתו.','רב יוסף',conds=['אותה סוטה'],status='Second report of Yosef argument; referent kept within text',unc=['Alternative report, not retraction of first; no invented motive beyond דלא ליסתריה לביתיה.'])
q('43','5b:10','ואת אמרת תתייבם נמי יבומי','וכיצד מציעים שתתייבם, בניגוד לטעם דלא ליסתריה לביתיה?','רב יוסף',conds=['טעם הגרסה השנייה']);edge('43','5b:10','c43','q38','answer');edge('version43','5b:10','c43','c39','distinction')
q('44','5b:11','אלא מעתה לאחר לא תינשא דלא תיסתריה לביתיה','לפי זה לא תינשא גם לאחר, שלא תסתור את ביתו?','אביי',conds=['טעם דלא ליסתריה לביתיה']);edge('44','5b:11','q44','c43','objection')
q('45','6a:1','מי קא רמינן לה עליה בעל כרחיה','האם כופים אותה על האחר בעל כורחו?','רב יוסף',conds=['נישואין לאחר, כתגובה לקושיית אביי']);
for k in ['q45','uq45','aq45']:row(k)['evidence'].insert(0,ev('5b:12'))
claim('45','6a:1','מי קא רמינן לה עליה בעל כרחיה','אין מטילים אותה על האחר בעל כורחו; זהו המענה לקושיית הנישואין לאחר.','רב יוסף',conds=['האחר שאליו תינשא','תשובה לגרסה השנייה'],status='Propositional force of rhetorical reply across folio, speaker inferred from dialogue',question='q44',unc=['אמר ליה in5b12 has no repeated name; Yosef inferred from exchange with Abaye, not new explicit name.'])
carry('45',['5b:12','6a:1']);edge('45','5b:12','c45','q44','answer');row('e45')['evidence'].append(ev('6a:1'))
# Mark source-discourse inferences honestly, while preserving the literal reply.
row('c45')['origin']='source_paraphrase';row('a45')['uncertainty'].append('Identity supplied by dialogue continuity.');row('aq45')['uncertainty'].append('Reply speaker inferred from dialogue continuity.')
row('e32')['content'].update(source_id=prefix+'c31',target_id=prefix+'c32');row('e32')['links']=[prefix+'c31',prefix+'c32']
for k in ['24','35']:row('u'+k)['content']['composition']='composite'
add('variant03authority','attributions','5a:14',dict(surface='רב חסדא ואיתימא מר עוקבא',role='quoted_authority',candidates=alts,scope=prefix+'c03',transmission_chain=[]),'אמר רב חסדא ואיתימא מר עוקבא',[prefix+'c03'],['Anonymous target-variant report continues preceding authority alternatives; no new uniquely named variant reporter.'])
# All original cores receive a primary interval; adjacent context supplies evidence only.
groups=[('s1',['5a:'+str(i) for i in range(14,22)]+['5b:1','5b:2','5b:3'],'Continuation and conclusion of pride/humility homilies','open_left'),('s2',['5b:4','5b:5','5b:6'],'Apparent Mishnah contradiction and Abaye conditional reconstruction','closed'),('s3',['5b:'+str(i) for i in range(7,13)],'Widow chalitzah/yibbum explanations, alternative reports continue into6a','open_right')]
for k,refs,title,boundary in groups:
 add(k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]));R[-1]['evidence']=[ev(ref) for ref in refs]
assert any(x['id']=='sot.c2.s6' for x in base['records'])
e=edge('previous','5a:14','sot.c2.s6','s1','continuation');e['origin']='editorial_inference';e['content']['explicitness']='editorial_reconstruction';e['uncertainty']=['Same pride/humility homily sequence; prior open boundary immutable.']
notes={
'5a:14':'Hasda/Mar Ukva alternative speaker, quoted divine inability to dwell with pride, אותו/אתו verse warrant and alternative lashon-hara target all retained. Anonymous variant reporter separated from authority candidates; no assignment forced.',
'5a:15':'Alexandri assertion preserves even slight wind, sea verse and quantitative a-fortiori contrast many reviit/one reviit. Homily not silently converted to physiology.',
'5a:16':'Hiyya bar Ashi transmits Rav limited scholar measure; Huna son of Joshua supplies ear metaphor. Rava both curse arms retained without invented dosage reconciliation or confusing him with Rav.',
'5a:17':'Nahman bar Yitzhak rejects even part; rhetorical מי זוטר and תועבת proof preserved as challenge to allowance, not a retraction by earlier speaker.',
'5a:18':'Hezekiah prayer condition requires heart as flesh; יבא כל בשר verse separately supports it. No unconditional promise inferred.',
'5a:19':'Zeira lexical pair flesh has ונרפא/person does not; no invented medical outcome or separate question.',
'5a:20':'Yohanan Adam and Basar letter expansions retained separately; anonymous שאול variant linked as alternative correction, not named retraction.',
'5a:21':'Ashi pride leads to diminution claim introduces proof across folio; speaker applies to5b1 derivations. No folio-induced truncation.',
'5b:1':'ולשאת ולספחת proof continues Ashi; שאת as height and ספחת as attachment each have separate quoted verse warrant. No new anonymous authority inserted at folio break.',
'5b:2':'Joshua b Levi greatness of lowly: Temple offering/reward pair versus lowly as all offerings; broken-spirit proof, additional nonrejected prayer and broken-heart proof retained distinctly.',
'5b:3':'Same Joshua b Levi continuation: assessing ways in this world and salvation reward, verse and unpointed al-tiqrei retained without fabricated vocalized quote.',
'5b:4':'Explicit Mishnah contradiction begins with quoted warning before two and tentative inference speech is seclusion. Initial proposal retained, not asserted as final law.',
'5b:5':'Second quoted clause permits wife/home and terumah after speech; inference speech has no consequence opposes preceding assumption. Question remains open until Abaye.',
'5b:6':'Abaye differentiates warning against speech (speaks or secludes, no effect), warning against seclusion followed only by speech (permitted), and seclusion for defilement duration (both prohibited). Parenthetical ולא כלום and all conditions retained.',
'5b:7':'Mishnah lemma if husband dies she performs chalitzah retained; actual why-not-yibbum question separate. No new inferred alternatives beyond source.',
'5b:8':'First Yosef report derives other man not yavam from verse, explicitly answers existing question. Warrant and exclusion separate.',
'5b:9':'Abaye asks why require chalitzah under exclusion; Yosef rhetorical live-husband/get analogy answers that chalitzah is still needed. Both interlocutor roles and counterfactual condition retained.',
'5b:10':'Second reported Yosef explanation uses house-destruction wording and rhetorical challenge to yibbum. Alternative transmission, not overwrite or retraction of first.',
'5b:11':'Abaye objects that same house-destruction argument should prohibit marriage to another. Objection remains a question, not adopted prohibition.',
'5b:12':'אמר ליה introduces reply completed6a1: no forced imposition on the other man. Cross-folio question, claim, attribution and answer edge carry both spans; Yosef inferred from dialogue, no fabricated explicit name. Later third report and Rava alternatives6a2–8 read as context, not covered.'}
zero={'questions':'No separate explicit question in this saying, warrant or conditional reply; no editorial question fabricated.','claims':'This core contains Abaye interrogative objection only; proposed consequence not adopted as an asserted rule.','positions':'No asserted claim position added to this objection-only core; explicit question/attribution/edge retain its role.','edges':'No additional directed relation is supported by this core beyond retained statements.'}
coverage=[];cells=[]
for core in scope['cores']:
 sid=core['id'];assert S[sid]['text_sha256']==core['text_sha256'];ref=S[sid]['ref'];short=ref.removeprefix('Sotah ')
 for layer in r.LAYERS:
  items=[x for x in R if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])]
  ids=[x['id'] for x in items];result='records_found' if items else 'none_found_after_pass'
  if layer=='reconciliation':detail=notes[short]+' Source-based omission pass checked all quoted proofs, conditions, anonymous inferences, named/transmission variants, original and replacement views against linked rows and full continuation.'
  elif items:detail=notes[short]+' '+layer+' findings: '+' | '.join(str(x['content']) for x in items)
  else:detail=notes[short]+' '+layer+' zero rationale: '+zero[layer]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=detail))
  cells.append(dict(segment_id=sid,ref=ref,layer=layer,source_text_sha256=S[sid]['text_sha256'],observed_result=result,produced_record_ids=ids,observation=detail,evidence=[ev(short)],findings=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==sid]) for x in items],uncertainty=[u for x in items for u in x['uncertainty']],observer='/root/sanhedrin',independent_review=False))
p=dict(schema_version=r.VERSION,tractate=J['tractate'],owner='/root/sanhedrin',epoch=4,source_sha256=J['source_sha256'],protocol_sha256=J['protocol_sha256'],schema_sha256=J['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/sanhedrin',model_id=None),records=R,coverage=coverage,open_tails=base['open_tails']+[prefix+'s1',prefix+'s3'])
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert r.encoded(state)==r.encoded(base)
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph]
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160
assert all(n==161 for n in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(r.encoded(x)==r.encoded(newrows[x['id']]) for x in base['records'])
obs=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],scope_sha256=auth['scope_sha256'],source_sha256=J['source_sha256'],observer='/root/sanhedrin',independent_review=False,cells=cells,context_read=ready['context_refs'],extra_context_coverage=False,prospective_gate211='Producer exact-cell findings/zeros only; independent comparison and qualification remain separate prerequisites.')
exposure=dict(actual_preparer='/root/sanhedrin',current20_independent_labels_seen=False,current_method='Original source and neutral packet only; independent285 outputs not accessed.',prior_history=['Older partial3b15–4a1 review exposure','Cycle1 bounded233 findings and cycle2 bounded265 repair requests; preserved separately'],canonical_writes=False)
for name,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('review_exposure.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'];assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
receipt=dict(status='DETACHED_SOURCE_PREPARED_NOT_PROMOTED',actual_preparer='/root/sanhedrin',owner=dict(owner='/root/sanhedrin',epoch=4),base_snapshot_sha256=auth['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),scope_sha256=auth['scope_sha256'],source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],authorization_sha256=r.sha(ap.read_bytes()),base_replay_pass=True,native_detached_apply_pass=True,old_records_unchanged=len(base['records']),new_records=len(R),exact_cores=20,exact_cells=160,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_review_completed=False,ml_eligible=False,next_unprocessed='Sotah 6a:1',unresolved_record_ids=[x['id'] for x in R if x['uncertainty']],reproduction='Run this build_candidate.py from pinned production worktree; immutable same bytes or fail. No canonical submit/replay/export called.',files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print('RESULT',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],r.sha((out/'DRAFT_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(coverage))
