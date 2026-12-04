from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path('F:/Sefaria_QA/readiness_20261202_cycle2/L02_sotah/detached');parent=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
authpath=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/SOTAH_CYCLE2_DETACHED_AUTHORIZATION.json');auth=r.read(authpath);ready=r.read(parent/'READINESS_001.json');assert r.sha((parent/'READINESS_001.json').read_bytes())==auth['producer_readiness_sha256'];assert r.sha((parent/'SOURCE_PACKET.json').read_bytes())==ready['source_packet_sha256'];scopepath=Path(auth['scope_path']);assert r.sha(scopepath.read_bytes())==auth['scope_sha256'];scope=r.read(scopepath);J,S=r.load(job);byref={x['ref']:x for x in S.values()};assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'];base=r.read(job/'snapshots'/(auth['base_snapshot_sha256']+'.json'));assert r.sha(r.encoded(base))==auth['base_snapshot_sha256']
for c in scope['cores']:assert S[c['id']]['text_sha256']==c['text_sha256']
R=[];prefix='sot.c2.'
def ev(ref,quote=None):
 ref='Sotah '+ref if not ref.startswith('Sotah') else ref;s=byref[ref];t=s['text'];q=t if quote is None else quote;a=t.index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def add(k,l,ref,c,quote=None,links=None,unc=None):
 row=dict(id=prefix+k,layer=l,evidence=[ev(ref,quote)],content=c,origin='source_paraphrase',links=links or [],uncertainty=unc or []);R.append(row);return row['id']
def claim(k,ref,quote,prop,h='anonymous Gemara',conditions=None,mode='asserted',status='Source assertion, AI provisional',unc=None):
 u=add('u'+k,'utterances',ref,dict(textual_voice=h,discourse_role=status,composition='atomic'),quote,unc=unc);c=add('c'+k,'claims',ref,dict(proposition=prop,conditions=conditions or [],scope='Sotah '+ref,assertion_mode=mode),quote,[u],unc)
 add('a'+k,'attributions',ref,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'position_holder',candidates=[] if h.startswith('anonymous') else [h],scope=c,transmission_chain=[]),quote,[c],unc);add('p'+k,'positions',ref,dict(holder_candidates=[] if h.startswith('anonymous') else [h],claim_id=c,question_id=None,conditions=conditions or [],local_status=status),quote,[c],unc);return c
def question(k,ref,quote,form,h='anonymous Gemara',conditions=None,unc=None):
 q=add('q'+k,'questions',ref,dict(formulation=form,question_origin='explicit',conditions=conditions or [],answer_set_status='unreviewed_alternatives'),quote,unc=unc);add('uq'+k,'utterances',ref,dict(textual_voice=h,discourse_role='explicit question/objection',composition='atomic'),quote,[q],unc);add('aq'+k,'attributions',ref,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'speaker',candidates=[] if h.startswith('anonymous') else [h],scope=q,transmission_chain=[]),quote,[q],unc);return q
def edge(k,ref,src,tgt,rel,quote=None):
 src=src if src.startswith('sot.') else prefix+src;tgt=tgt if tgt.startswith('sot.') else prefix+tgt;return add('e'+k,'edges',ref,dict(source_id=src,target_id=tgt,relation=rel,explicitness='source_explicit'),quote,[src,tgt])
def trans(k,ref,quote,reporter,authority,target):return add('t'+k,'attributions',ref,dict(surface=reporter,role='transmitter',candidates=[reporter],scope=prefix+'c'+target,transmission_chain=[reporter,authority]),quote,[prefix+'c'+target])
def alt(k,candidates):
 for x in R:
  if x['id']==prefix+'a'+k:x['content']['candidates']=candidates
  if x['id']==prefix+'p'+k:x['content']['holder_candidates']=candidates
claim('01','4b:12',"ר' חמא בר חנינא אמר כאילו בא על כל העריות",'בעל גסות הרוח כאילו בא על כל העריות.','רבי חמא בר חנינא',conditions=['גסות הרוח — נושא מן הרצף הקודם'])
claim('02','4b:12',"כתי' הכא תועבת ה' כל גבה לב וכתי' התם (ויקרא יח, כז) כי את כל התועבות האל וגו'",'תועבה בגבה לב ותועבות בעריות הן ראיית ההשוואה.','רבי חמא בר חנינא');edge('02','4b:12','c02','c01','support')
claim('03','4b:13','עולא אמר כאילו בנה במה','בעל גסות הרוח כאילו בנה במה.','עולא',conditions=['גסות הרוח מן הרצף'])
claim('04','4b:13','שנאמר (ישעיהו ב, כב) חדלו לכם מן האדם אשר נשמה באפו כי במה נחשב הוא אל תיקרי במה אלא במה','דרשת אל תקרי במה אלא במה תומכת בהשוואה לבניית במה.','עולא',unc=['Unpointed source repeats same letters; vocalization contrast not silently supplied as original text.']);edge('04','4b:13','c04','c03','support')
question('05','4b:14','מאי יד ליד לא ינקה','מה פירוש יד ליד לא ינקה?')
claim('05','4b:14','אמר רב כל הבא על אשת איש אפי\' הקנהו להקב"ה שמים וארץ כאברהם אבינו','הבא על אשת איש לא יינקה מדין גיהנם אף אם הקנה להקב״ה שמים וארץ כאברהם.','רב',conditions=['בא על אשת איש','אפילו הקנה שמים וארץ כאברהם'],status='Initial verse interpretation challenged by school of Shila')
# Conclusion at end is needed for exact claim evidence.
next(x for x in R if x['id']==prefix+'c05')['evidence'].append(ev('4b:14','לא ינקה מדינה של גיהנם'))
claim('06','4b:14',"דכתיב ביה (בראשית יד, כב) הרימותי ידי אל ה' אל עליון קונה שמים וארץ",'הרימותי ידי וקונה שמים וארץ באברהם מובא להסברת יד בדרשת רב.','רב');edge('06','4b:14','c06','c05','support');edge('05','4b:14','c05','q05','answer')
question('07','4b:15','האי יד ליד לא ינקה ידי מיבעי ליה','לפי דרשת רב היה צריך לכתוב ידי, ולא יד ליד.','דבי רבי שילא');edge('07','4b:15','q07','c05','objection')
claim('08','4b:16','אלא אמרי דבי רבי שילא אפילו קיבל תורה כמשה רבינו','הנידון לא יינקה מדין גיהנם אף אם קיבל תורה כמשה.','דבי רבי שילא',conditions=['אפילו קיבל תורה כמשה','המשך דיון יד ליד לא ינקה'],status='Replacement interpretation; offense not repeated in this clause',unc=['Antecedent follows preceding adultery interpretation within pride discussion; no new universal statement that Torah acceptance itself causes punishment.'])
next(x for x in R if x['id']==prefix+'c08')['evidence'].append(ev('4b:16','לא ינקה מדינה של גיהנם'))
claim('09','4b:16','דכתיב ביה (דברים לג, ב) מימינו אש דת למו','מימינו אש דת למו מובא לראיית התורה בדרשת דבי רבי שילא.','דבי רבי שילא');edge('09','4b:16','c09','c08','support');edge('08','4b:16','c08','c05','correction')
question('10','4b:17',"האי יד ליד יד מיד מיבעיא ליה",'לפי פירוש קבלת התורה היה צריך לכתוב יד מיד, ולא יד ליד.','רבי יוחנן');edge('10','4b:17','q10','c08','objection')
claim('11','5a:1','אפילו עושה צדקה בסתר','הנידון לא יינקה מדין גיהנם אפילו עושה צדקה בסתר.','רבי יוחנן',conditions=['אפילו עושה צדקה בסתר','המשך פירוש יד ליד לא ינקה'],status='Replacement interpretation introduced by אלא א״ר יוחנן before folio break',unc=['Offense not repeated in this clause; retain contextual antecedent without extending rule to all charitable people.'])
for x in R:
 if x['id'] in [prefix+k+'11' for k in ['u','c','a','p']]:x['evidence']=[ev('4b:18'),ev('5a:1')]
claim('12','5a:1',"דכתיב (משלי כא, יד) מתן בסתר יכפה אף וגו'",'מתן בסתר יכפה אף מובא לדרשת הצדקה בסתר.','רבי יוחנן');edge('12','5a:1','c12','c11','support');edge('11','4b:18','c11','c08','correction');R[-1]['evidence'].append(ev('5a:1'))
question('13','5a:2','אזהרה לגסי הרוח מנין','מניין אזהרה לגסי הרוח?')
claim('13','5a:2','אמר רבא אמר זעירי (ירמיהו יג, טו) שמעו והאזינו אל תגבהו','אל תגבהו הוא מקור האזהרה לגסי הרוח.','זעירי');trans('13','5a:2','אמר רבא אמר זעירי','רבא','זעירי','13');edge('13','5a:2','c13','q13','answer')
claim('14','5a:2',"רב נחמן בר יצחק אמר מהכא (דברים ח, יד) ורם לבבך ושכחת וכתיב (דברים ח, יא) השמר לך פן תשכח את ה' אלהיך",'ורם לבבך ושכחת בצירוף השמר לך פן תשכח הוא מקור האזהרה לגסי הרוח.','רב נחמן בר יצחק');edge('14','5a:2','c14','q13','answer')
claim('15','5a:3','כל מקום שנאמר השמר פן ואל אינו אלא בלא תעשה','השמר, פן ואל מציינים לא תעשה.','רבי אילעא');trans('15','5a:3','דאמר רבי אבין אמר רבי אילעא','רבי אבין','רבי אילעא','15');edge('15','5a:3','c15','c14','support')
claim('16','5a:4','כל אדם שיש בו גסות הרוח לסוף מתמעט','בעל גסות הרוח סופו מתמעט.','unresolved רב אסי / רב אמי',conditions=['גסות הרוח'],unc=['Rav Avira alternates transmitting Asi/Ami; neither assigned as unique authority.']);alt('16',['רב אסי','רב אמי'])
add('t16','attributions','5a:4',dict(surface='רב עוירא',role='transmitter',candidates=['רב עוירא'],scope=prefix+'c16',transmission_chain=['רב עוירא']),'דרש רב עוירא זמנין אמר לה משמיה דרב אסי וזמנין אמר לה משמיה דרב אמי',[prefix+'c16'],['Alternative chains to Rav Asi or Rav Ami; not jointly agreed saying.'])
claim('17','5a:4','שנאמר (איוב כד, כד) רומו מעט','רומו מעט מובא כראיה להתמעטות.',status='Proof in alternating transmitted discourse');edge('17','5a:4','c17','c16','support')
question('18','5a:4','ושמא תאמר ישנו בעולם','האם למרות ההתמעטות הוא נשאר בעולם?',conditions=['גסות הרוח; האפשרות המוצעת'])
claim('18','5a:4','ת"ל ואיננו','ואיננו דוחה את ההצעה שהוא נשאר בעולם.',status='Local reply within transmitted exposition');edge('18','5a:4','c18','q18','answer')
claim('19','5a:5','ואם חוזר בו נאסף בזמנו כאברהם אבינו','אם חוזר בו, נאסף בזמנו כאברהם.','unresolved רב אסי / רב אמי',conditions=['חוזר בו מגסות הרוח'],mode='conditional',status='Continuation of Rav Avira transmitted exposition; alternatives unresolved');alt('19',['רב אסי','רב אמי'])
claim('20','5a:5','שנאמר (איוב כד, כד) והומכו ככל יקפצון כאברהם יצחק ויעקב דכתיב בהו (בראשית כד, א) בכל (בראשית כז, לג) מכל (בראשית לג, יא) כל','ככל נקשר לבכל,מכל,כל באברהם יצחק ויעקב כתמיכה באסיפה בזמנה.',status='Scriptural word association, not new historical chronology');edge('20','5a:5','c20','c19','support')
claim('21','5a:5','ואם לאו (איוב כד, כד) וכראש שבולת ימלו','אם אינו חוזר בו, וכראש שבולת ימלו.','unresolved רב אסי / רב אמי',conditions=['אינו חוזר בו'],mode='conditional',status='Opposite condition preserved without choosing subsequent sheaf interpretation');alt('21',['רב אסי','רב אמי']);edge('19','5a:5','c19','c16','qualification');edge('21','5a:5','c21','c19','distinction')
question('22','5a:6','מאי וכראש שבולת','מה פירוש וכראש שבולת?')
claim('22','5a:6','חד אמר כי סאסא דשיבלתא','אחת הדעות מפרשת כסאסא דשיבלתא.','unresolved רב הונא / רב חסדא',unc=['חד אמר not assigned by name order; source phrase retained rather than precise botanical translation.']);alt('22',['רב הונא','רב חסדא'])
claim('23','5a:6','וחד אמר כשיבולת עצמה','הדעה האחרת מפרשת כשיבולת עצמה.','unresolved רב הונא / רב חסדא',unc=['No name-order assignment; alternative linked to same unresolved pair.']);alt('23',['רב הונא','רב חסדא'])
for k in ['22','23']:next(x for x in R if x['id']==prefix+'a'+k)['evidence'].insert(0,ev('5a:6','רב הונא ורב חסדא'));edge(k,'5a:6','c'+k,'q22','answer')
claim('24','5a:6','בשלמא למאן דאמר כי סאסא דשיבלתא היינו דכתיב וכראש שבולת','הפירוש כסאסא מתאים ללשון ראש שבולת.',conditions=['לפי פירוש סאסא'],status='Anonymous evaluation, not evidence assigning named holder')
question('25','5a:6','אלא למאן דאמר כי שובלתא עצמה מאי וכראש שבולת','למפרש כשיבולת עצמה, מה מוסיפה המילה ראש?',conditions=['לפי פירוש שיבולת עצמה'])
claim('25','5a:6','משל לאדם שנכנס לתוך שדהו גבוהה גבוהה הוא מלקט','כמו אדם המלקט בשדה את הגבוהות תחילה, כך מתפרש ראש.','רב אסי',status='Answer also taught in school of Rabbi Ishmael')
add('also25','attributions','5a:6',dict(surface='תנא דבי רבי ישמעאל',role='collective',candidates=['תנא דבי רבי ישמעאל'],scope=prefix+'c25',transmission_chain=[]),'אמר רב אסי וכן תנא דבי רבי ישמעאל',[prefix+'c25']);edge('25','5a:6','c25','q25','answer')
claim('26','5a:7','חד אמר אתי דכא','אחת הדעות דורשת אתי דכא.','unresolved רב הונא / רב חסדא',unc=['Interpretive formula kept; name order does not identify speaker.']);alt('26',['רב הונא','רב חסדא'])
claim('27','5a:7','וחד אמר אני את דכא','השנייה דורשת אני את דכא.','unresolved רב הונא / רב חסדא',unc=['Named holder remains unresolved even though continuation prefers this interpretation.']);alt('27',['רב הונא','רב חסדא'])
for k in ['26','27']:next(x for x in R if x['id']==prefix+'a'+k)['evidence'].insert(0,ev('5a:7','רב הונא ורב חסדא'))
claim('28','5a:8','ומסתברא כמ"ד אני את דכא','מסתבר כפירוש אני את דכא.',status='Anonymous preference for content, no named-holder resolution')
claim('29','5a:8','שהרי הקב"ה הניח כל הרים וגבעות והשרה שכינתו על הר סיני ולא גבה הר סיני למעלה','השראת השכינה בסיני ללא עליית ההר תומכת באני את דכא.',status='Express proof preserves descent versus ascent distinction');edge('29','5a:8','c29','c28','support');edge('28','5a:8','c28','c27','support')
claim('30','5a:9','לעולם ילמד אדם מדעת קונו','ילמד אדם מדעת קונו.','רב יוסף')
claim('31','5a:9','שהרי הקב"ה הניח כל הרים וגבעות והשרה שכינתו על הר סיני','העדפת סיני על ההרים והגבעות היא ראיה ללימוד מדעת קונו.','רב יוסף');edge('31','5a:9','c31','c30','support')
claim('32','5a:9','(והניח כל אילנות טובות והשרה שכינתו בסנה)','גם העדפת הסנה על האילנות הטובים מובאת במוסגר.','רב יוסף',unc=['Parentheses preserved as source typography; no silent deletion or manuscript claim.']);edge('32','5a:9','c32','c30','support')
claim('33','5a:10','כל אדם שיש בו גסות הרוח ראוי לגדעו כאשירה','בעל גסות הרוח ראוי לגדעו כאשירה.','רבי אלעזר',conditions=['גסות הרוח'],status='Textual homiletic assertion; no invented practical command')
claim('34','5a:10',"כתיב הכא (ישעיהו י, לג) ורמי הקומה גדועים וכתיב התם (דברים ז, ה) ואשיריהם תגדעון",'גדועים ברמי הקומה ותגדעון באשירה הם בסיס ההשוואה.','רבי אלעזר');edge('34','5a:10','c34','c33','support')
claim('35','5a:11','כל אדם שיש בו גסות הרוח אין עפרו ננער','בעל גסות הרוח אין עפרו ננער.','רבי אלעזר',conditions=['גסות הרוח'])
claim('36','5a:11',"שנא' (ישעיהו כו, יט) הקיצו ורננו שכני עפר שכבי בעפר לא נאמר אלא שכני עפר מי שנעשה שכן לעפר בחייו",'שכני עפר ולא שכבי בעפר נדרש על מי שנעשה שכן לעפר בחייו.','רבי אלעזר',status='Literal lexical contrast and lifetime condition retained');edge('36','5a:11','c36','c35','support')
claim('37','5a:12','כל אדם שיש בו גסות הרוח שכינה מיללת עליו','השכינה מיללת על בעל גסות הרוח.','רבי אלעזר',conditions=['גסות הרוח'])
claim('38','5a:12','שנאמר (תהלים קלח, ו) וגבוה ממרחק יידע','וגבוה ממרחק יידע מובא כראיה.','רבי אלעזר',unc=['No unstated etymological mechanism added.']);edge('38','5a:12','c38','c37','support')
claim('39','5a:13','מדת בשר ודם גבוה רואה את הגבוה ואין גבוה רואה את השפל','במידת בשר ודם גבוה רואה גבוה ולא שפל.','unresolved רב עוירא / רבי אלעזר',status='Homiletic human/divine comparison, not universal empirical sight claim',unc=['ואיתימא preserves alternate speaker reports.']);alt('39',['רב עוירא','רבי אלעזר'])
claim('40','5a:13','אבל מדת הקב"ה אינו כן הוא גבוה ורואה את השפל','הקב״ה גבוה ורואה את השפל.','unresolved רב עוירא / רבי אלעזר',unc=['Alternative attribution unresolved.']);alt('40',['רב עוירא','רבי אלעזר'])
for k in ['39','40']:next(x for x in R if x['id']==prefix+'a'+k)['evidence'].insert(0,ev('5a:13','דרש רב עוירא ואיתימא רבי אלעזר'))
claim('41','5a:13',"שנא' (תהלים קלח, ו) כי רם ה' ושפל יראה",'כי רם ה׳ ושפל יראה תומך בהבחנה האלוהית.',status='Proof inside alternatively attributed homily');edge('41','5a:13','c41','c40','support');edge('40','5a:13','c40','c39','distinction')
# Source rereading: proofs and anticipated objection remain inside the transmitted sermon.
for k in ['17','18','20']:
 for x in R:
  if x['id']==prefix+'a'+k:x['content'].update(surface='רב אסי / רב אמי via רב עוירא',role='quoted_authority',candidates=['רב אסי','רב אמי'],transmission_chain=['רב עוירא']);x['uncertainty'].append('Continuation of alternately transmitted sermon; no unique authority chosen.')
  if x['id']==prefix+'p'+k:x['content']['holder_candidates']=['רב אסי','רב אמי']
  if x['id']==prefix+'u'+k:x['content']['textual_voice']='Transmitted exposition via רב עוירא; רב אסי / רב אמי unresolved'
for k in ['16','17','18','19','20','21']:
 next(x for x in R if x['id']==prefix+'a'+k)['evidence'].insert(0,ev('5a:4','דרש רב עוירא זמנין אמר לה משמיה דרב אסי וזמנין אמר לה משמיה דרב אמי'))
next(x for x in R if x['id']==prefix+'aq18')['content'].update(surface='anticipated objection within transmitted sermon',role='anonymous',scope=prefix+'q18',candidates=[])
next(x for x in R if x['id']==prefix+'a41')['content'].update(surface='רב עוירא / רבי אלעזר',role='quoted_authority',candidates=['רב עוירא','רבי אלעזר'])
next(x for x in R if x['id']==prefix+'p41')['content']['holder_candidates']=['רב עוירא','רבי אלעזר']
next(x for x in R if x['id']==prefix+'u41')['content']['textual_voice']='רב עוירא / רבי אלעזר unresolved'
next(x for x in R if x['id']==prefix+'a41')['evidence'].insert(0,ev('5a:13','דרש רב עוירא ואיתימא רבי אלעזר'))
# Preserve proposed alternatives explicitly; neither preference identifies Huna or Hisda.
edge('sheaf_alternatives','5a:6','c23','c22','distinction')
edge('lowly_alternatives','5a:7','c27','c26','distinction')
groups=[('s1',['4b:12','4b:13'],'Further pride comparisons continuing the preceding named sayings','open_left'),('s2',['4b:14','4b:15','4b:16','4b:17','4b:18','5a:1'],'יד ליד: initial interpretation, objections and replacements across folio','closed'),('s3',['5a:2','5a:3'],'Sources of warning and negative-command rule','closed'),('s4',['5a:4','5a:5','5a:6'],'Diminution, conditional return and sheaf interpretations','closed'),('s5',['5a:7','5a:8','5a:9'],'Lowly dwelling interpretations, anonymous preference and Creator example','closed'),('s6',['5a:10','5a:11','5a:12','5a:13'],'Further pride and humility homilies, continuing after core','open_right')]
for k,refs,title,boundary in groups:
 add(k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]));R[-1]['evidence']=[ev(ref) for ref in refs]
assert any(x['id']=='sot.d1202.s5' for x in base['records'])
edge('continuation','4b:12','sot.d1202.s5','s1','continuation');R[-1]['content']['explicitness']='editorial_reconstruction';R[-1]['origin']='editorial_inference';R[-1]['uncertainty']=['Boundary grouping inferred from same pride-saying sequence; previous immutable open structure retained.']
notes={
'4b:12':'Hama bar Hanina compares pride to all forbidden relations; two תועבה verse occurrences supply proof. Pride antecedent comes from preceding context; no literal act is alleged.',
'4b:13':'Ulla compares pride to building a bamah. Exact unpointed אל תקרי במה אלא במה retained; vocalization not invented.',
'4b:14':'Explicit מאי יד ליד question; Rav initially interprets adulterer not cleansed even with Abraham-like dedication; Abraham verse and punishment conclusion both retained. Later challenges do not erase this proposal.',
'4b:15':'School of Shila objects that ידי would be expected under Rav interpretation. This is interrogative objection, no separate asserted ruling or position atom.',
'4b:16':'School of Shila replaces interpretation with even receiving Torah like Moses; proof and punishment conclusion retained. Offense antecedent not repeated; contextual scope explicitly limited.',
'4b:17':'Yohanan objects that יד מיד would be expected under Torah-reception interpretation. No separate asserted claim/position is manufactured from the objection.',
'4b:18':'אלא א״ר יוחנן introduces replacement continued in 5a1; single cross-folio utterance/claim/position/attribution, not a contentless new verdict.',
'5a:1':'Completion of Yohanan replacement: even secret charity does not cleanse the contextual offender; מתן בסתר proof retained, speaker carried from4b18.',
'5a:2':'Explicit source-of-warning question, Zeiri through Rava and Nahman bar Yitzhak offer distinct verse answers. Transmission separated from authority; no invented personal dispute.',
'5a:3':'Abin transmits Ilaa rule for השמר פן ואל negative commandments; supports previous Nahman source. Repeated formula preserved in literal context, not a duplicate position.',
'5a:4':'Avira alternates Asi/Ami authority; diminution proof, proposed continued existence and ואיננו reply separately represented. No unique authority chosen; rhetorical objection not a new named speaker.',
'5a:5':'If returns, timely gathering; if not, sheaf cutting. Patriarchs and בכל מכל כל proof preserved, conditions separate; alternately transmitted discourse continues.',
'5a:6':'Sheaf question has unassigned Huna/Hisda answers, anonymous acceptance of first wording and objection to whole-sheaf reading; Asi and school Ishmael give tall-first harvest parable. No botanical or name-order resolution.',
'5a:7':'Two interpretations אתי דכא / אני את דכא attributed to unresolved Huna/Hisda alternatives; content distinction recorded, no explicit question invented.',
'5a:8':'Anonymous preference for אני את דכא supported by Shekhinah at Sinai without mountain ascent. Preference resolves interpretation locally but not named holder.',
'5a:9':'Yosef directs learning from Creator; Sinai proof and parenthetical bush proof separately preserved. Parentheses not evidence of rejection.',
'5a:10':'Eleazar pride-Asherah cutting comparison; גדועים/תגדעון proof separate. Homily not converted into an operational violence rule.',
'5a:11':'Eleazar dust-not-shaken statement and שכני versus שכבי derivation retained with lifetime lowliness condition.',
'5a:12':'Eleazar Shekhinah lament assertion with גבוה ממרחק יידע proof. No unstated etymology supplied.',
'5a:13':'Avira, alternatively Eleazar, contrasts human high-sees-high with divine high-sees-low; verse proof and distinction preserved. Alternative speaker, not dual agreement. Pride homilies continue through5b3;5b4 begins Mishnah.'}
zero={
'questions':'This core supplies the stated saying/proof/answer, without a separate explicit interrogative; no editorial question is needed for the represented content.',
'claims':'Only the interrogative challenge is asserted as discourse here; its suggested wording is retained in the question and objection edge, not recast as an independent substantive claim.',
'positions':'No asserted claim atom in this objection-only core; interrogator role and challenged prior claim remain in attribution/question/edge rows.',
'edges':'No further supported directed relation beyond recorded local content was found in this exact core.'}
coverage=[];cells=[]
for core in scope['cores']:
 sid=core['id'];ref=S[sid]['ref'];short=ref.removeprefix('Sotah ');note=notes[short]
 for layer in r.LAYERS:
  items=[x for x in R if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])]
  findings=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==sid]) for x in items]
  if layer=='reconciliation':detail='Source omission reread: '+note+' Checked anonymous voice, exact scope, conditions, transmission, proposed/revised interpretations and continued discourse against these linked records.'
  elif items:detail=note+' '+layer+' pass: '+' | '.join(str(x['content'].get('proposition',x['content'].get('formulation',x['content'].get('title',x['content'])))) for x in items)
  else:detail=note+' '+layer+' zero finding: '+zero[layer]
  result='records_found' if items else 'none_found_after_pass';ids=[x['id'] for x in items]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=detail))
  cells.append(dict(segment_id=sid,ref=ref,layer=layer,source_text_sha256=S[sid]['text_sha256'],observed_result=result,produced_record_ids=ids,observation=detail,evidence=[ev(ref)],findings=findings,uncertainty=[u for x in items for u in x['uncertainty']],observer='/root/sanhedrin',independent_review=False))
p=dict(schema_version=r.VERSION,tractate=J['tractate'],owner='/root/sanhedrin',epoch=4,source_sha256=J['source_sha256'],protocol_sha256=J['protocol_sha256'],schema_sha256=J['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/sanhedrin',model_id=None),records=R,coverage=coverage,open_tails=base['open_tails']+[prefix+'s1',prefix+'s6'])
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert r.encoded(state)==r.encoded(base)
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph]
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160
assert all(n==141 for n in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(r.encoded(x)==r.encoded(newrows[x['id']]) for x in base['records'])
obs=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],scope_sha256=auth['scope_sha256'],source_sha256=J['source_sha256'],observer='/root/sanhedrin',independent_review=False,cells=cells,context_read=ready['context_refs'],extra_context_coverage=False,prospective_gate211='Substantive per-cell producer observations only; independent comparison and eligibility are separate prerequisites.')
exposure=dict(current20_independent_labels_seen=False,current_method='Original corpus/neutral source packet; no independent reviewer artifacts accessed before freeze.',prior_history=['Nov26 partial older3b15–4a1 reviewer exposure from overbroad search','Prior cycle bounded233 findings for4a13–4b11 corrections; independent readings not opened'],actual_preparer='/root/sanhedrin',canonical_writes=False)
for name,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('review_exposure.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'];assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
receipt=dict(status='DETACHED_SOURCE_PREPARED_NOT_PROMOTED',actual_preparer='/root/sanhedrin',owner=dict(owner='/root/sanhedrin',epoch=4),base_snapshot_sha256=auth['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),scope_sha256=auth['scope_sha256'],source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],authorization_sha256=r.sha(authpath.read_bytes()),base_replay_pass=True,native_detached_apply_pass=True,old_records_unchanged=len(base['records']),new_records=len(R),exact_cores=20,exact_cells=160,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_review_completed=False,ml_eligible=False,next_unprocessed='Sotah 5a:14',unresolved_record_ids=[x['id'] for x in R if x['uncertainty']],reproduction='From production worktree run python F:/Sefaria_QA/readiness_20261202_cycle2/L02_sotah/detached/build_candidate.py; immutable same bytes or fail. Does not call submit/replay/export or write canonical job.',files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print('RESULT',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],r.sha((out/'DRAFT_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(coverage))
