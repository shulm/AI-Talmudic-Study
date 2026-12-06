from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;parent=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ap=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/SOTAH_CYCLE4_DETACHED_AUTHORIZATION.json');assert r.sha(ap.read_bytes())=="036b41da7f776d46f3aed27d000fd5b467e0fce71e511a3cff762f313ba7db97";auth=r.read(ap);ready=r.read(parent/'READINESS_001.json');scope=r.read(parent/'PROPOSED_SCOPE.json')
assert r.sha((parent/'READINESS_001.json').read_bytes())==auth['readiness_sha256'];assert r.sha((parent/'PROPOSED_SCOPE.json').read_bytes())==ready['proposed_scope_sha256'];assert r.sha((parent/'SOURCE_PACKET.json').read_bytes())==ready['source_packet_sha256']
assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256']
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};R=[];prefix='sot.c4.'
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
# 6a1 already has valid evidence-bearing context records, never completed coverage.
reused=[x for x in base['records'] if x['release_state']=='valid' and any(e['segment_id']==byref['Sotah 6a:1']['id'] for e in x['evidence'])]
assert {x['id'] for x in reused}=={'sot.c3.q45','sot.c3.uq45','sot.c3.aq45','sot.c3.u45','sot.c3.c45','sot.c3.a45','sot.c3.p45','sot.c3.e45'}
claim('01','6a:2','הכתוב קראו אחר שאין בן זוגו של ראשון','בגרסה שלישית רב יוסף דורש אחר: אינו בן זוגו של הראשון.','רב יוסף',status='Third alternative report, not retraction',unc=['Distinct reported version retained alongside first two.'])
claim('02','6a:2','שזה הוציא רשעה מביתו וזה הכניס רשעה לתוך ביתו','הראשון הוציא רשעה מביתו והאחר הכניס אותה; זה מסביר את הכינוי אחר.','רב יוסף',status='Paired moral contrast within reported explanation');row('u02')['content']['composition']='composite';edge('02','6a:2','c02','c01','support')
q('03','6a:2','ואת אמרת תתיבם נמי יבומי','וכיצד מציעים שתתייבם גם, נוכח דרשת אחר?','רב יוסף',conds=['אותה סוטה לאחר מות בעלה'])
edge('01','6a:2','c01','sot.c3.q38','answer');row('p01')['content']['question_id']='sot.c3.q38';row('p01')['links'].append('sot.c3.q38');edge('version01','6a:2','c01','sot.c3.c43','distinction')
q('04','6a:3','אלא מעתה נשאת לאחר ומת בלא בנים לא תתיבם דהכתוב קראו אחר','לפי דרשת אחר, אם נשאת לאחר ומת בלא בנים, האם גם אז לא תתייבם?','אביי',conds=['נשאת לאחר','האחר מת בלא בנים','לפי דרשת אחר']);edge('04','6a:3','q04','c01','objection')
claim('04','6a:3','גביה דהאי מיהא בשם טוב הוה קיימא','אצל בעל זה, השני, הייתה עומדת בשם טוב.','anonymous reply',conds=['נשאת לאחר','הנדון הוא מיתת הבעל השני'],status='Reply distinguishing the second marriage case; speaker not named',question='q04',unc=['Reply unnamed; do not force Yosef as explicit surface speaker.']);edge('reply04','6a:3','c04','q04','answer')
claim('05','6a:4','ק"ו אם נאסרה במותר לה באסור לה לא כל שכן','רבא מציע קל וחומר: אם נאסרה במותר לה, כל שכן באסור לה.','רבא',conds=['הסוטה נאסרה במותר לה'],status='Alternative a-fortiori explanation for exclusion from yibbum');row('p05')['content']['question_id']='sot.c3.q38';row('p05')['links'].append('sot.c3.q38');edge('05','6a:4','c05','sot.c3.q38','answer');edge('different05','6a:4','c05','c01','distinction')
q('06','6a:5','אלא מעתה כ"ג שקידש את האלמנה ומת ויש לו אח כהן הדיוט לא תתיבם אם נאסרה במותר לה באסור לה לא כל שכן','לפי הקל וחומר, כוהן גדול שקידש אלמנה ומת ואחיו כוהן הדיוט: מדוע לא תופקע מייבום?','אביי',conds=['כוהן גדול קידש אלמנה ומת','אח כוהן הדיוט','יישום מוצע של הקל וחומר']);edge('06','6a:5','q06','c05','objection')
claim('07','6a:6','נאסרה הא אסירא וקיימא','אין זו נאסרה מחדש: האלמנה הייתה אסורה כבר.','anonymous reply',conds=['מקרה כוהן גדול ואלמנה'],question='q06')
claim('08','6a:6','מותר לה אסור לה הוא','הכוהן הגדול אינו מותר לה אלא אסור לה.','anonymous reply',conds=['מקרה כוהן גדול ואלמנה'],question='q06')
edge('07','6a:6','c07','q06','answer');edge('08','6a:6','c08','q06','answer')
q('09','6a:7','אלא אשת כהן שנאנסה ומת ויש לו אח חלל לא תתיבם אם נאסרה במותר לה באסור לה לא כל שכן','במקום זה: אשת כוהן שנאנסה ובעלה מת ויש לו אח חלל, האם הקל וחומר ימנע ייבום?','אביי inferred continuation',conds=['אשת כוהן נאנסה','בעלה מת','אח חלל'],);row('aq09')['content']['surface']='אלא — continued objection';row('aq09')['content']['candidates']=['אביי'];row('aq09')['uncertainty']=['Continuation of named Abaye objection; no name repeated in this clause.'];row('uq09')['uncertainty']=row('aq09')['uncertainty'][:];edge('09','6a:7','q09','c05','objection');edge('replace09','6a:7','q09','q06','correction')
claim('10','6a:8','אונס בישראל מישרא שרי','אונס בישראל מותר.','anonymous reply',conds=['אונס ולא רצון','מסגרת ישראל שבמענה'],status='Answer restricted to rape case; not blanket permission',question='q09')
claim('11','6a:8','וגבי דהאי (מיהא) ליכא איסורא','אצל זה, האח החלל שבמקרה, אין אותו איסור.','anonymous reply',conds=['האח החלל במקרי אשת כוהן שנאנסה'],question='q09',unc=['Referent inferred from immediately preceding case; parenthetical מיהא preserved.']);edge('10','6a:8','c10','q09','answer');edge('11','6a:8','c11','q09','answer');edge('reason11','6a:8','c10','c11','support')
for k,quote,condition in [('12','האומרת טמאה אני לך','האישה אומרת טמאה אני לך'),('13','ושבאו עדים שהיא טמאה','באו עדים שהיא טמאה'),('14','והאומרת איני שותה','אומרת איני שותה'),('15','ושבעלה אינו רוצה להשקותה','בעלה אינו רוצה להשקותה'),('16','ושבעלה בא עליה בדרך','בעלה בא עליה בדרך')]:
 claim(k,'6a:9',quote,'אסורה לאכול בתרומה כאשר '+condition+'.','anonymous Mishnah',conds=[condition],status='One of five separately preserved Mishnah cases');row('c'+k)['evidence'].insert(0,ev('6a:9','ואלו אסורות מלאכול בתרומה'))
claim('17','6a:10','סוטה שיש לה עדים במדינת הים אין המים בודקין אותה','סוטה שיש לה עדים במדינת הים אין המים בודקין אותה.','רב ששת',conds=['יש לה עדים במדינת הים'],status='Reported teaching later disputed; no final consensus claim')
add('t17','attributions','6a:10',dict(surface='רב עמרם',role='transmitter',candidates=['רב עמרם'],scope=prefix+'c17',transmission_chain=['רב עמרם','רב ששת']),'אמר רב עמרם הא מילתא אמר לן רב ששת',[prefix+'c17'])
add('report17','utterances','6a:10',dict(textual_voice='רב עמרם',discourse_role='Reports Sheshet teaching and illumination from Mishnah',composition='atomic'),'האמילתא' if False else 'הא מילתא אמר לן רב ששת ואנהר לן עיינין ממתניתין',[prefix+'c17'])
q('18','6a:10','מ"ט','מה הטעם שאין המים בודקים כשיש עדים במדינת הים?',conds=['טענת רב ששת'])
claim('18','6a:10','דאמר קרא (במדבר ה, יג) ונסתרה והיא נטמאה ועד אין בה','ועד אין בה הוא הפסוק לטעם האמור.','anonymous explanatory voice',status='Verse warrant for Sheshet teaching',question='q18')
claim('19','6a:10','דליכא דידע בה לאפוקי הא דהא איכא דידע בה','הפסוק עוסק כשאין מי שיודע; מוציא מקרה זה שבו יש יודעים.','anonymous explanatory voice',conds=['פירוש ועד אין בה','עדים במדינת הים יודעים'],question='q18');edge('18','6a:10','c18','c19','support');edge('19','6a:10','c19','c17','support');edge('answer19','6a:10','c19','q18','answer')
claim('20','6a:11','דקתני ושבאו לה עדים שהיא טמאה','המשנה מונה אישה שבאו לה עדים שהיא טמאה.','anonymous quotation of Mishnah',status='Quoted clause used to illuminate Sheshet rule');edge('quote20','6a:11','c20','c13','quotation')
q('21','6a:11','דאתו עדים אימת','מתי באו העדים שבמשנה?')
claim('21','6a:11','אי נימא מקמי דתשתי זונה היא','אם באו לפני השתייה, היא זונה; מסגרת זו אינה מסבירה את חידוש המשנה.','anonymous inference',conds=['עדים באו לפני שתייה'],mode='hypothetical',status='Initial timing proposal rejected in favor of after-drinking',question='q21',unc=['Why redundant is explanatory inference from זונה היא; not additional quoted words.'])
claim('22','6a:12','אלא לבתר דשתאי','העמדת המשנה היא בעדים שבאו לאחר ששתתה.','anonymous inference',conds=['עדים באים לאחר שתייה'],status='Replacement timing interpretation',question='q21');edge('22','6a:12','c22','q21','answer');edge('replace22','6a:12','c22','c21','correction')
claim('23','6a:12','אי אמרת בשלמא אין המים בודקין אותה שפיר','אם אין המים בודקים אותה, המשנה מתיישבת.','anonymous inference',conds=['עדים באו לאחר שתייה','לפי אין המים בודקין'],mode='conditional');edge('23','6a:12','c23','c17','support')
claim('24','6a:12','אלא אי אמרת מים בודקין אותה תיגלי מילתא למפרע דסהדי שקרי נינהו','אם המים בודקים, לכאורה יתגלה למפרע שהעדים שקרנים.','anonymous inference',conds=['עדים באו לאחר שתייה','לפי מים בודקין','אי פגיעת המים שעליה נשענת הקושיה'],mode='hypothetical',status='Proposed objection answered by Yosef merit delay',unc=['Survival/non-effect is implied by argument, not independently narrated event.']);edge('24','6a:12','c24','c17','support')
claim('25','6a:13','לעולם אימא לך מים בודקין אותה','רב יוסף משיב שאפשר לומר שהמים בודקים אותה.','רב יוסף',conds=['גם במקרי עדים במדינת הים'],status='Counterproposal to Sheshet proof')
claim('26','6a:13','והא אימור זכות תולה לה','אפשר שזכות תולה לה את העונש.','רב יוסף',conds=['אפשרות זכות המעכבת עונש לאחר שתייה'],mode='hypothetical',status='Possible explanation, not asserted personal merit');edge('26','6a:13','c26','c25','support');edge('reply26','6a:13','c26','c24','objection');edge('dispute25','6a:13','c25','c17','objection')
q('27','6a:14','במאי קמיפלגי','במה נחלקו רב ששת ורב יוסף?')
claim('27','6a:14','במתנוונה דרבי','המחלוקת מתבארת במתנוונה של רבי.','anonymous explanatory voice',question='q27',status='Framework clarified in following core');edge('27','6a:14','c27','q27','answer')
claim('28','6a:14','רבי אומר זכות תולה במים המרים','רבי אומר שזכות תולה במים המרים.','רבי',status='Quoted Mishnah authority, not anonymous position')
claim('29','6a:14','ואינה יולדת ואינה משבחת','בעת תליית הזכות אינה יולדת ואינה משבחת.','רבי',conds=['זכות תולה'],status='Paired limitations retained');row('u29')['content']['composition']='composite'
claim('30','6a:14','אלא מתנוונה והולכת','היא מתנוונה והולכת.','רבי',conds=['זכות תולה'])
claim('31','6a:14','לסוף שהיא מתה באותה מיתה','לבסוף מתה באותה מיתה.','רבי',conds=['זכות תולה','לאחר התנוונות'],status='Delayed outcome, not immunity')
for k in ['28','29','30','31']:row('a'+k)['content']['role']='quoted_authority'
claim('32','6a:15','רב ששת סבר בין לרבי ובין לרבנן הויא מתנוונה','לרב ששת, גם לרבי וגם לרבנן היא מתנוונה.','רב ששת',conds=['זכות תולה','בין לרבי בין לרבנן'],question='q27')
claim('33','6a:15','ורב יוסף סבר לרבי הויא מתנוונה','לרב יוסף, לפי רבי היא מתנוונה.','רב יוסף',conds=['זכות תולה','לפי רבי'],question='q27')
claim('34','6a:15','לרבנן לא הויא מתנוונה','לרב יוסף, לפי רבנן אינה מתנוונה.','רב יוסף',conds=['זכות תולה','לפי רבנן'],question='q27')
for k in ['32','33','34']:edge(k,'6a:15','c'+k,'q27','answer')
edge('diff34','6a:15','c34','c32','distinction');edge('qual33','6a:15','c33','c34','distinction')
claim('35','6a:16',"ר' שמעון אומר אין זכות תולה במים המרים",'רבי שמעון אומר שאין זכות תולה במים המרים.','רבי שמעון',status='Quoted authority in Shimi objection');row('a35')['content']['role']='quoted_authority'
claim('36','6a:16','ואם אתה אומר זכות תולה במים המרים מדחה אתה את המים בפני כל הנשים השותות','אם אומרים שזכות תולה, מדחים את המים בפני כל הנשים השותות.','רבי שמעון',conds=['ההצעה שזכות תולה'],mode='conditional',status='Quoted conditional consequence, not adopted merit delay');row('a36')['content']['role']='quoted_authority'
claim('37','6a:16','ואתה מוציא שם רע על הטהורות ששתו והן אומרים טמאות היו אלא שתלה להן זכות','ההצעה מוציאה שם רע על הטהורות: יאמרו שטמאות היו ורק זכות תלתה להן.','רבי שמעון',conds=['ההצעה שזכות תולה','נשים טהורות ששתו'],mode='conditional',status='Imagined defamatory explanation not asserted fact');row('a37')['content']['role']='quoted_authority';edge('36','6a:16','c36','c35','support');edge('37','6a:16','c37','c35','support')
u=add('objection38','utterances','6a:16',dict(textual_voice='רב שימי בר אשי',discourse_role='Objection quoting Shimon, continued next core',composition='composite'),'מתיב רב שימי בר אשי',[prefix+'c35'])
add('speaker38','attributions','6a:16',dict(surface='רב שימי בר אשי',role='speaker',candidates=['רב שימי בר אשי'],scope=u['id'],transmission_chain=[]),'מתיב רב שימי בר אשי',[u['id']])
claim('38','6a:17','ואם איתא יש לה עדים במדינת הים נמי אתה מוציא שם רע על הטהורות ששתו והן אומרים טמאות היו אלא שיש להן עדים במדינת הים','אם עדים במדינת הים מונעים בדיקה, גם אז ייצא שם רע על טהורות: יאמרו שטמאות היו ויש להן עדים.','רב שימי בר אשי inferred continuation',conds=['לפי אי בדיקה כשיש עדים במדינת הים','חשש שם רע של רבי שמעון'],mode='conditional',status='Continued objection, not assertion women were impure',unc=['Shimi named in preceding core; continuation carries his objection.']);row('a38')['content']['candidates']=['רב שימי בר אשי'];row('p38')['content']['holder_candidates']=['רב שימי בר אשי'];row('a38')['evidence'].insert(0,ev('6a:16','מתיב רב שימי בר אשי'));edge('38','6a:17','c38','c17','objection');edge('link38','6a:17','c38','c37','analogy')
q('39','6a:18',"לר' שמעון קאמרת",'האם הקושיה היא לשיטת רבי שמעון?',conds=['קושיית שם רע'])
claim('39','6a:18',"לר' שמעון מדזכות לא תליא עדים נמי לא תלו",'לרבי שמעון, כשם שזכות אינה תולה כך גם עדים אינם תולים.','anonymous reply',conds=['לשיטת רבי שמעון'],status='Scoped reply; not unconditional withdrawal of Sheshet rule',question='q39');edge('39','6a:18','c39','c38','answer')
claim('40','6b:1','האומרת טמאה אני','האומרת טמאה אני נמנית בין שמנחותיהן נשרפות.','anonymous quoted Mishnah',conds=['אומרת טמאה אני'],status='Quoted offering rule introduced by Rav objection in6a19')
claim('41','6b:1','ושבאו לה עדים שהיא טמאה','כשבאו לה עדים שהיא טמאה מנחתה נשרפת.','anonymous quoted Mishnah',conds=['באו עדים שהיא טמאה'],status='Quoted offering rule under challenge, continuation distinguishes arrival timing')
for k in ['40','41']:
 for l in ['u','c','a','p']:row(l+k)['evidence'].insert(0,ev('6a:19','ואלו שמנחותיהן נשרפות'))
u=add('objection42','utterances','6a:19',dict(textual_voice='רב',discourse_role='Explicit objection using quoted burnt-offering list; reasoning continues6b2–4',composition='composite'),'מתיב רב',[prefix+'c40',prefix+'c41'])
add('speaker42','attributions','6a:19',dict(surface='רב',role='speaker',candidates=['רב'],scope=u['id'],transmission_chain=[]),'מתיב רב',[u['id']],['Preserve printed רב exactly; no chronological emendation or expansion to another authority.'])
edge('42','6a:19','c41','c17','objection');row('e42')['evidence']=[ev('6a:19'),ev('6b:1'),ev('6b:4')];row('e42')['uncertainty']=['Objection reasoning completed in context6b4; later answers6b5–13 and supporting baraita6b14–7a2 read, not credited as covered cores.']
edge('warrant27','6a:14','c30','c27','support')
for k in ['32','33','34']:row('u'+k)['content']['textual_voice']='anonymous Gemara reporting '+row('a'+k)['content']['surface']
for k,quote,names in [('32','רב ששת סבר בין לרבי ובין לרבנן הויא מתנוונה',['רבי','רבנן']),('33','ורב יוסף סבר לרבי הויא מתנוונה',['רבי']),('34','לרבנן לא הויא מתנוונה',['רבנן'])]:
 add('reported_authorities'+k,'attributions','6a:15',dict(surface=' / '.join(names),role='quoted_authority',candidates=names,scope=prefix+'c'+k+'; authorities whose positions are interpreted, not co-speakers of the interpreting claim',transmission_chain=[]),quote,[prefix+'c'+k])
groups=[('s1',['6a:'+str(i) for i in range(1,9)],'Completion of yibbum discussion: third Yosef report and Rava counterexamples','open_left'),('s2',['6a:9'],'Mishnah five terumah exclusions','closed'),('s3',['6a:'+str(i) for i in range(10,20)]+['6b:1'],'Distant witnesses, merit/deterioration and offering objections; continues through7a2','open_right')]
for k,refs,title,boundary in groups:
 add(k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]));R[-1]['evidence']=[ev(ref) for ref in refs]
e=edge('previous','6a:1','sot.c3.s3','s1','continuation');e['origin']='editorial_inference';e['content']['explicitness']='editorial_reconstruction';e['uncertainty']=['Same discourse crosses prior core boundary; existing open structure and context reply records retained.']
notes={
'6a:1':'Prior eight valid sot.c3 reply records reused unchanged for newly completed core passes: literal rhetorical reply, dialogue-inferred Yosef, conditional other-man answer and edge. Zero previous core completion; no duplicate utterance or claim generated.',
'6a:2':'Third alternative Yosef report explains אחר via first man removing and second admitting wickedness; rhetorical yibbum challenge and shared original question binding retained. No retraction of first two reports.',
'6a:3':'Abaye counterexample is remarriage and second husband dying childless; unnamed response distinguishes good reputation with that husband. Proposed prohibition stays a question, not adopted law.',
'6a:4':'Rava a-fortiori compares newly prohibited permitted partner and forbidden partner; answers existing yibbum question. Rava not Rav, no fabricated numeric or psychological premise.',
'6a:5':'Abaye tests high-priest/widow betrothal, death and ordinary-priest brother. Consequence posed as objection only, with all case conditions.',
'6a:6':'Unnamed reply distinguishes already prohibited from newly prohibited, and denies high priest was permitted to widow. Both logical premise failures preserved.',
'6a:7':'Alternative counterexample replaces widow with raped priest-wife and halal brother. Abaye inferred from preceding objection, not newly named; hypothetical bar is not accepted ruling.',
'6a:8':'Reply preserves rape permitted in Israel and no corresponding prohibition for this halal brother; contextual referent and parenthetical מיהא retained.',
'6a:9':'Five Mishnah exclusions from terumah separately retained: confession, witnesses, refusal to drink, husband refusal to give drink, husband intercourse en route. Literal source HTML remains in primary evidence; no practical ruling generalized.',
'6a:10':'Amram transmits Sheshet distant-witness non-testing claim and illumination report. Explicit reason question, ועד אין בה verse and knowers exclusion retained; anonymous explanation distinguished from named chain.',
'6a:11':'Quoted Mishnah witness clause and when-arrival question; pre-drinking proposal rejected because already zonah. Explanatory redundancy inference labeled, not inserted as source quote.',
'6a:12':'After-drinking replacement, consistency with non-testing and contrary hypothetical exposure of false witnesses retained. Implicit non-effect premise marked; later Yosef merit answer read.',
'6a:13':'Yosef counters that waters may test and merit may delay; personal merit only a possibility. Two claims and their support/objection edges preserve scope.',
'6a:14':'Explicit disagreement question; deterioration of Rabbi framework. Quoted Rabbi merit delay, no birth/improvement, deterioration and eventual same death preserved; no immunity conclusion.',
'6a:15':'Anonymous report distinguishes Sheshet both Rabbi/rabbis deterioration from Yosef Rabbi yes/rabbis no; holders and interpreted authorities structured, common explicit question bound.',
'6a:16':'Shimi objection quotes Shimon no merit delay and two conditional consequences: undermining waters and defamatory explanations about pure drinkers. Alleged impurity is imagined speech, not asserted fact.',
'6a:17':'Shimi continuation analogizes distant witnesses to same bad-name concern. Conditional objection, not assertion pure women were impure; preceding named Shimi evidence included.',
'6a:18':'Anonymous query whether objection is under Shimon, then scoped response neither merit nor witnesses delay for him. Does not silently retract Sheshet for all views. Later rare-witness answer7a2 read as continuation.',
'6a:19':'Printed Rav introduces burnt-offering objection and quote completed6b1. Retain Rav as printed, no expansion/emendation. Actual timing reasoning6b2–4 read and edge evidence6b4 retained, no extra completed cores.',
'6b:1':'Two quoted burnt-offering cases confession/witnesses separately represented with preceding heading. Continuation distinguishes timing, later impurity, rabbinic decree and false witnesses; supporting baraita favors Sheshet with different reason6b14–17, Shimon rarity reply7a2 remains context only.'}
zero={'questions':'No distinct explicit question in this exact core; assertions/quoted rules/conditional challenge preserved without invented interrogative.','claims':'No new asserted proposition in this question-only counterexample; suggested consequence stays in its explicit question.','positions':'No asserted claim position in this question-only counterexample; conditions and stance remain in question/attribution/edge.','edges':'No evidence-supported directed relation beyond listed rulings in this standalone Mishnah list; membership is not fabricated disagreement.'}
coverage=[];cells=[];allrows=R+reused
for core in scope['cores']:
 sid=core['id'];assert S[sid]['text_sha256']==core['text_sha256'];assert all(not(c['segment_id']==sid and c['extraction_state']=='completed') for c in base['coverage']);ref=S[sid]['ref'];short=ref.removeprefix('Sotah ')
 for layer in r.LAYERS:
  items=[x for x in allrows if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])];ids=[x['id'] for x in items];result='records_found' if items else 'none_found_after_pass'
  if layer=='reconciliation':detail=notes[short]+' Source omission reread checked attribution versus transmission, all explicit conditions, quoted authorities, hypothetical objections, revisions and continuity against linked records.'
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
assert state==base
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph]
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160 and all(n==181 for n in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(x==newrows[x['id']] for x in base['records'])
obs=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],scope_sha256=ready['proposed_scope_sha256'],source_sha256=J['source_sha256'],observer='/root/sanhedrin',independent_review=False,cells=cells,context_read=ready['context_refs'],extra_context_coverage=False,prospective_gate211='Producer exact-cell observations only; independent comparison/admission separate.')
baseids={x['id'] for x in base['records']};newids={x['id'] for x in R};dependencies=[]
for x in R:
 deps=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in baseids|newids:deps.add(v)
 assert deps<=baseids|newids
 dependencies.append(dict(record_id=x['id'],new_dependencies=sorted(deps&newids),accepted_base_dependencies=sorted(deps&baseids)))
oldreceipt=Path('F:/Sefaria_QA/readiness_20261202_cycle3/L02_sotah/promoted/ACTUAL_PROMOTION_RECEIPT.json');oldauth=oldreceipt.parent/'AUTHORIZATION_008.json'
inventory=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],dependencies=dependencies,reused_context_records=[dict(id=x['id'],record_sha256=r.sha(r.encoded(x))) for x in reused],reused_core_ref='Sotah 6a:1',prior_completed_cells_for_reused_core=0,new_completed_cells_for_reused_core=8,equivalent_new_records_created=0,base_records_unchanged=len(base['records']),native_supersessions=[],prior_qualification_provenance=[dict(path=str(oldreceipt),sha256=r.sha(oldreceipt.read_bytes())),dict(path=str(oldauth),sha256=r.sha(oldauth.read_bytes()))],policy='All accepted prior records/301 judgments/008 qualifications remain immutable. No broader admission; later310 qualification retained by coordinator provenance, not overwritten or re-adjudicated.')
exposure=dict(actual_preparer='/root/sanhedrin',current20_independent_labels_seen=False,current_method='Original source/neutral packet only; no327 or independent comparison contents accessed.',prior_history=['Previous bounded233/265/301 repair requests and008 authorization qualification exposure retained'],canonical_writes=False)
for name,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('dependency_inventory.json',inventory),('review_exposure.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'] and r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
receipt=dict(status='DETACHED_SOURCE_PREPARED_NOT_PROMOTED',actual_preparer='/root/sanhedrin',owner=dict(owner='/root/sanhedrin',epoch=4),base_snapshot_sha256=auth['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),dependency_inventory_sha256=r.sha(r.encoded(inventory)),scope_sha256=ready['proposed_scope_sha256'],source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],authorization_sha256=r.sha(ap.read_bytes()),base_replay_pass=True,native_detached_apply_pass=True,old_records_unchanged=len(base['records']),new_records=len(R),reused_accepted_context_records=len(reused),exact_cores=20,exact_cells=160,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_review_completed=False,ml_eligible=False,next_unprocessed='Sotah 6b:2',unresolved_record_ids=[x['id'] for x in R if x['uncertainty']],reproduction='Run build_candidate.py from pinned production worktree; immutable same bytes or fail. No canonical submit/replay/export.',files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print('RESULT',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],receipt['dependency_inventory_sha256'],r.sha((out/'DRAFT_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(coverage),len(reused))
