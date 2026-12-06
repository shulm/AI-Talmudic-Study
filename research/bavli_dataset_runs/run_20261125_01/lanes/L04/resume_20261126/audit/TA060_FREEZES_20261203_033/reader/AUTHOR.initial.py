import json,hashlib,pathlib,datetime
OUT=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20b_20261203')
JP=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261203_018/NEUTRAL_JOB.json')
j=json.loads(JP.read_text()); src=json.loads(pathlib.Path(j['source']['path']).read_text(encoding='utf-8-sig')); rows={}
for i,p in enumerate(src['text']):
 for k,t in enumerate(p):
  ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'; sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20]
  if ref in j['core_refs'] or ref in ['Taanit 26b:14','Taanit 26b:15']: rows[ref]=dict(id=sid,ref=ref,source_index=[i,k],text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest())
for r in j['source_coordinate_manifest']: assert all(rows[r['ref']][k]==v for k,v in r.items())
R=[]; ids={}
def ev(ref,q=None):
 t=rows['Taanit '+ref]['text']; q=t if q is None else q; a=t.index(q)
 return dict(segment_id=rows['Taanit '+ref]['id'],start_char=a,end_char=a+len(q),quote=q)
def add(key,layer,ref,q,content,links=[],unc=[],origin='source_paraphrase'):
 rid='ta060.ind.'+key; assert rid not in ids
 x=dict(id=rid,layer=layer,evidence=[ev(ref,q)],content=content,origin=origin,uncertainty=unc,links=list(links),supersedes=None); R.append(x);ids[rid]=x;return rid
def claim(k,ref,q,p,holder='anonymous Mishnah',cond=[],mode='asserted',role='anonymous',chain=[],unc=[]):
 c=add('c.'+k,'claims',ref,q,dict(proposition=p,conditions=cond,scope='Taanit '+ref,assertion_mode=mode),unc=unc)
 u=add('u.'+k,'utterances',ref,q,dict(textual_voice=holder,discourse_role='source proposition; linked claim carries local status',composition='atomic'),[c],unc)
 a=add('a.'+k,'attributions',ref,q,dict(surface=holder,role=role,candidates=[] if role=='anonymous' else [holder],scope=c,transmission_chain=chain),[c,u],unc)
 add('p.'+k,'positions',ref,q,dict(holder_candidates=[] if role=='anonymous' else [holder],claim_id=c,question_id=None,conditions=cond,local_status=mode+'; local text only, not later practical adjudication'),[c,a],unc)
 return c
def question(k,ref,q,p): return add('q.'+k,'questions',ref,q,dict(formulation=p,question_origin='explicit',conditions=[],answer_set_status='topic_inventory'))
def edge(k,ref,q,s,t,rel,explicit=True): return add('e.'+k,'edges',ref,q,dict(source_id=s,target_id=t,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),[s,t],origin='source_paraphrase' if explicit else 'editorial_inference')
def C(k): return 'ta060.ind.c.'+k
def Q(k): return 'ta060.ind.q.'+k
claim('a8.large','26a:8','פרשה גדולה קורין אותה בשנים','A long creation passage is read by two readers.',cond=['maamad reading schedule inherited from 26a:6–7'])
claim('a8.small','26a:8','והקטנה ביחיד','A short passage is read by one reader.',cond=['maamad reading schedule'])
claim('a8.times','26a:8','בשחרית במוסף ובמנחה נכנסין וקורין על פיהן כקורין את שמע','The text lists Shacharit and Musaf, then describes entering at Mincha and reading orally like Shema.',cond=['maamad readings'],unc=['Unpunctuated sequence: attachment of בשחרית במוסף to preceding division versus oral-reading clause unresolved here; do not infer oral reading at every service.'])
claim('a8.friday','26a:8','ערב שבת במנחה לא היו נכנסין מפני כבוד השבת','They did not enter at Friday Mincha, because of Shabbat honor.',cond=['Friday Mincha'])
claim('a9.hallel','26a:9','כל יום שיש בו הלל אין מעמד בשחרית','On a day with Hallel there is no maamad at Shacharit.','רבי עקיבא',['day with Hallel'],role='position_holder')
claim('a9.musaf','26a:9','קרבן מוסף אין בנעילה','For a Musaf offering there is no maamad at Neila.','רבי עקיבא',['Musaf offering'],mode='retracted',role='position_holder',unc=['Explicit retraction in 26a:10; historical occurrence preserved.'])
claim('a9.wood','26a:9','קרבן עצים אין במנחה','For a wood offering there is no maamad at Mincha.','רבי עקיבא',['wood offering'],mode='retracted',role='position_holder')
claim('a10.musaf','26a:10','קרבן מוסף אין במנחה','For a Musaf offering there is no maamad at Mincha.','רבי יהושע',['Musaf offering'],role='position_holder',chain=['בן עזאי','רבי יהושע'])
claim('a10.wood','26a:10','קרבן עצים אין בנעילה','For a wood offering there is no maamad at Neila.','רבי יהושע',['wood offering'],role='position_holder',chain=['בן עזאי','רבי יהושע'])
claim('a10.report','26a:10','אמר לו בן עזאי כך היה רבי יהושע שונה','Ben Azzai tells Rabbi Akiva that Rabbi Yehoshua taught the ensuing formulation.')
claim('a10.retract','26a:10','חזר רבי עקיבא להיות שונה כבן עזאי','Rabbi Akiva changed his teaching to match Ben Azzai’s transmitted formulation.')
for k in ['musaf','wood']:
 add('a.a10.transmit.'+k,'attributions','26a:10','אמר לו בן עזאי כך היה רבי יהושע שונה',dict(surface='בן עזאי',role='transmitter',candidates=['בן עזאי'],scope=C('a10.'+k),transmission_chain=['בן עזאי','רבי יהושע']),[C('a10.'+k)])
 add('p.a10.adopt.'+k,'positions','26a:10','חזר רבי עקיבא להיות שונה כבן עזאי',dict(holder_candidates=['רבי עקיבא'],claim_id=C('a10.'+k),question_id=None,conditions=['revised formulation'],local_status='adopted after explicit retraction'),[C('a10.'+k),C('a10.retract')])
 edge('a10.retraction.'+k,'26a:10','חזר רבי עקיבא להיות שונה כבן עזאי',C('a10.retract'),C('a9.'+k),'retraction')
 edge('a10.correction.'+k,'26a:10','כך היה רבי יהושע שונה',C('a10.'+k),C('a9.'+k),'correction')
claim('a11.nine','26a:11','זמן עצי כהנים והעם תשעה','There are nine appointed times for the wood of priests and people.')
for k,q,p in [('nisan','באחד בניסן בני ארח בן יהודה','On 1 Nisan: descendants of Arah son of Judah.'),('tammuz','בעשרים בתמוז בני דוד בן יהודה','On 20 Tammuz: descendants of David son of Judah.'),('av5','בחמשה באב בני פרעוש בן יהודה','On 5 Av: descendants of Parosh son of Judah.'),('av7','בשבעה בו בני יונדב בן רכב','On 7 Av: descendants of Jonadab son of Rechab.'),('av10','בעשרה בו בני סנאה בן בנימן','On 10 Av: descendants of Senaah son of Benjamin.'),('av15','בחמשה עשר בו בני זתוא בן יהודה','On 15 Av: descendants of Zattu son of Judah.')]:
 claim('a11.'+k,'26a:11',q,p,cond=['wood-offering schedule; בו refers to Av where present'])
for k,q,p in [('priests','כהנים','Priests join the 15 Av group.'),('levites','ולוים','Levites join the 15 Av group.'),('unknown','וכל מי שטעה בשבטו','Anyone mistaken about their tribal affiliation joins the 15 Av group.'),('pestles','ובני גונבי עלי','The descendants of the pestle stealers join that group.'),('figs','ובני קוצעי קציעות','The descendants of the fig cutters join that group.')]:
 claim('a12.'+k,'26a:12',q,p,cond=['ועמהם refers back to 15 Av group in 26a:11'])
for k,q,p in [('av20','בעשרים בו בני פחת מואב בן יהודה','On 20 Av: descendants of Pahath-moab son of Judah.'),('elul','בעשרים באלול בני עדין בן יהודה','On 20 Elul: descendants of Adin son of Judah.'),('tevet','באחד בטבת שבו בני פרעוש שניה','On 1 Tevet the descendants of Parosh returned a second time.')]: claim('a13.'+k,'26a:13',q,p,cond=['wood-offering schedule'])
claim('a13.none','26a:13','באחד בטבת לא היה בו מעמד שהיה בו הלל וקרבן מוסף וקרבן עצים','There was no maamad on 1 Tevet, since it had Hallel, a Musaf offering and a wood offering.',cond=['1 Tevet'])
claim('a14.tammuz','26a:14','חמשה דברים אירעו את אבותינו בשבעה עשר בתמוז','Five calamities befell our ancestors on 17 Tammuz.',cond=['heading enumerated in 26b:1'])
claim('a14.av','26a:14','וחמשה בתשעה באב','Five calamities befell our ancestors on 9 Av.',cond=['heading enumerated in 26b:2'])
for k,q,p in [('tablets','נשתברו הלוחות','The tablets were broken.'),('offering','ובטל התמיד','The daily offering ceased.'),('breach','והובקעה העיר','The city was breached.'),('burn','ושרף אפוסטמוס את התורה','Apostomus burned the Torah.'),('image','והעמיד צלם בהיכל','An image was set up in the Sanctuary.')]:
 claim('b1.'+k,'26b:1',q,p,cond=['17 Tammuz inherited from 26a:14'],unc=['והעמיד lacks independently repeated subject; no external identification added.'] if k=='image' else [])
 edge('b1.enumeration.'+k,'26b:1',q,C('b1.'+k),C('a14.tammuz'),'support',False)
for k,q,p in [('decree','נגזר על אבותינו שלא יכנסו לארץ','It was decreed that our ancestors would not enter the Land.'),('first','וחרב הבית בראשונה','The Temple was destroyed the first time.'),('second','ובשניה','The Temple was destroyed the second time.'),('betar','ונלכדה ביתר','Betar was captured.'),('plow','ונחרשה העיר','The city was plowed.')]:
 claim('b2.'+k,'26b:2',q,p,cond=['9 Av'])
 edge('b2.enumeration.'+k,'26b:2',q,C('b2.'+k),C('a14.av'),'support',False)
claim('b3.joy','26b:3','משנכנס אב ממעטין בשמחה','With the beginning of Av, joy is reduced.',cond=['Av'])
claim('b3.hair','26b:3','שבת שחל תשעה באב להיות בתוכה אסור מלספר','Haircutting is forbidden in the week containing 9 Av.',cond=['week containing 9 Av'])
claim('b3.laundry','26b:3','ומלכבס','Laundering is forbidden in that week.',cond=['week containing 9 Av; shared prohibition אסור'])
claim('b3.thursday','26b:3','ובחמישי מותרין מפני כבוד השבת','On Thursday permission is granted because of Shabbat honor.',cond=['Thursday in that week'],unc=['Exact practical calendar scope not expanded beyond Mishnah wording.'])
claim('b3.two','26b:3','ערב תשעה באב לא יאכל אדם שני תבשילין','On the eve of 9 Av a person must not eat two cooked dishes.',cond=['eve of 9 Av; meal/time details not supplied here'])
claim('b3.meat','26b:3','לא יאכל בשר','A person must not eat meat.',cond=['eve of 9 Av'])
claim('b3.wine','26b:3','ולא ישתה יין','A person must not drink wine.',cond=['eve of 9 Av'])
claim('b3.change','26b:3','רבן שמעון בן גמליאל אומר ישנה','Rabban Shimon ben Gamliel says one should make a change.','רבן שמעון בן גמליאל',['eve of 9 Av'],role='position_holder',unc=['ישנה does not specify exact change here; not expanded by conjecture.'])
claim('b3.bed','26b:3','רבי יהודה מחייב בכפיית המטה','Rabbi Yehuda requires overturning the bed.','רבי יהודה',['9 Av mourning'],mode='challenged',role='position_holder')
claim('b3.disagree','26b:3','ולא הודו לו חכמים','The sages did not agree with Rabbi Yehuda about overturning the bed.','חכמים',['bed overturning'],role='collective')
edge('b3.bed.objection','26b:3','ולא הודו לו חכמים',C('b3.disagree'),C('b3.bed'),'objection')
for k in ['hair','laundry']: edge('b3.thursday.'+k,'26b:3','ובחמישי מותרין מפני כבוד השבת',C('b3.thursday'),C('b3.'+k),'qualification')
claim('b4.festivals','26b:4','אמר רבן שמעון בן גמליאל לא היו ימים טובים לישראל כחמשה עשר באב וכיוה"כ','Rabban Shimon ben Gamliel says Israel had no festivals like 15 Av and Yom Kippur.','רבן שמעון בן גמליאל',role='speaker')
claim('b4.white','26b:4','שבהן בנות ירושלים יוצאות בכלי לבן שאולין','On those days the daughters of Jerusalem went out in borrowed white garments.','רבן שמעון בן גמליאל',['15 Av and Yom Kippur'],role='speaker')
claim('b4.shame','26b:4','שלא לבייש את מי שאין לו','Borrowing garments served to avoid shaming someone who did not have them.','רבן שמעון בן גמליאל',['borrowed garments'],role='speaker')
claim('b4.immerse','26b:4','כל הכלים טעונין טבילה','All the garments required immersion.','רבן שמעון בן גמליאל',['garments of this practice'],role='speaker')
edge('b4.purpose','26b:4','שלא לבייש את מי שאין לו',C('b4.shame'),C('b4.white'),'support')
claim('b5.dance','26b:5','ובנות ירושלים יוצאות וחולות בכרמים','The daughters of Jerusalem went out and danced in the vineyards.','Mishnah narrative continuing Rabban Shimon ben Gamliel',role='speaker',unc=['Continuation of preceding named speech; no new attribution formula.'])
question('b5.speech','26b:5','ומה היו אומרות','What did the daughters of Jerusalem say?')
claim('b5.choose','26b:5','בחור שא נא עיניך וראה מה אתה בורר לך','They address the young man: lift your eyes and consider whom you choose.','בנות ירושלים',role='collective')
claim('b5.beauty','26b:5','אל תתן עיניך בנוי','Do not direct your eyes toward beauty.','בנות ירושלים',role='collective')
claim('b5.family','26b:5','תן עיניך במשפחה','Direct your eyes toward family.','בנות ירושלים',role='collective')
claim('b5.vanity','26b:5','שקר החן והבל היופי','The quoted verse declares charm deceptive and beauty vain.','משלי לא, ל',role='quoted_authority')
claim('b5.fear','26b:5',"אשה יראת ה' היא תתהלל",'The quoted verse says a woman who fears the Lord is to be praised.','משלי לא, ל',role='quoted_authority')
claim('b5.fruit','26b:5','תנו לה מפרי ידיה','The quoted verse calls for giving her the fruit of her hands.','משלי לא, לא',role='quoted_authority')
claim('b5.praise','26b:5','ויהללוה בשערים מעשיה','The quoted verse calls for her deeds to praise her in the gates.','משלי לא, לא',role='quoted_authority')
for k in ['choose','beauty','family']: edge('b5.answer.'+k,'26b:5','ומה היו אומרות',C('b5.'+k),Q('b5.speech'),'answer')
edge('b5.proverb','26b:5','שקר החן והבל היופי',C('b5.vanity'),C('b5.beauty'),'support',False)
claim('b6.verse','26b:6','צאינה וראינה בנות ציון במלך שלמה בעטרה שעטרה לו אמו ביום חתונתו וביום שמחת לבו','The Song verse summons Zion’s daughters to see Solomon with the crown his mother crowned him with on his wedding day and day of gladness.','שיר השירים ג, יא',role='quoted_authority')
claim('b6.torah','26b:6','ביום חתונתו זה מתן תורה','“On his wedding day” is interpreted as the giving of Torah.')
claim('b6.temple','26b:6','וביום שמחת לבו זה בנין בית המקדש','“On the day of his heart’s gladness” is interpreted as building the Temple.')
claim('b6.prayer','26b:6','שיבנה במהרה בימינו','The Mishnah expresses the wish that the Temple be built speedily in our days.',unc=['Optative prayer, not historical completion or predictive date.'])
for k in ['torah','temple']: edge('b6.interpret.'+k,'26b:6','ביום חתונתו זה מתן תורה וביום שמחת לבו זה בנין בית המקדש',C('b6.'+k),C('b6.verse'),'qualification')
question('b7.musaf','26b:7','תעניות ומעמדות מי איכא מוסף','Do fasts and maamadot have Musaf?')
claim('b7.challenge','26b:7','תעניות ומעמדות מי איכא מוסף','The objection challenges counting Musaf among services of fasts and maamadot.','anonymous Gemara',mode='challenged')
claim('b7.reformulation','26b:7','חסורי מיחסרא והכי קתני','The Gemara says the Mishnah is missing wording and supplies a reformulation.','anonymous Gemara')
claim('b7.all','26b:7','בשלשה פרקים כהנים נושאין את כפיהן כל זמן שמתפללין','At the three periods, priests bless every time prayer is said.','anonymous Gemara',['three named periods; proposed Mishnah reading'])
claim('b7.some','26b:7','ויש מהן ארבעה פעמים ביום שחרית ומוסף מנחה ונעילת שערים','Some of those occasions have four services: Shacharit, Musaf, Mincha and Neila.','anonymous Gemara',['some, not all, occasions'])
claim('b7.periods','26b:7','ואלו הן שלשה פרקים תעניות ומעמדות ויום הכפורים','The three periods are fasts, maamadot and Yom Kippur.','anonymous Gemara')
edge('b7.answer','26b:7','ויש מהן ארבעה פעמים ביום',C('b7.some'),Q('b7.musaf'),'answer')
edge('b7.qualify','26b:7','ויש מהן ארבעה פעמים ביום',C('b7.some'),C('b7.all'),'qualification')
claim('b8.meir','26b:8','זו דברי רבי מאיר','Rav Nachman in Rabba bar Avuha’s name identifies the preceding teaching as Rabbi Meir’s.','רבה בר אבוה',role='speaker',chain=['רב נחמן','רבה בר אבוה'])
claim('b8.sages.yes','26b:8','אבל חכמים אומרים שחרית ומוסף יש בהן נשיאת כפים','The sages allow priestly blessing at Shacharit and Musaf.','חכמים',['three periods'],role='collective',chain=['רב נחמן','רבה בר אבוה'],unc=['26b:9 identifies these sages as Rabbi Yehuda.'])
claim('b8.sages.no','26b:8','מנחה ונעילה אין בהן נשיאת כפים','The sages disallow priestly blessing at Mincha and Neila.','חכמים',['three periods'],role='collective',chain=['רב נחמן','רבה בר אבוה'],unc=['26b:9 identifies these sages as Rabbi Yehuda.'])
for k in ['meir','sages.yes','sages.no']:
 add('a.b8.transmit.'+k,'attributions','26b:8','א"ר נחמן אמר רבה בר אבוה',dict(surface='רב נחמן',role='transmitter',candidates=['רב נחמן'],scope=C('b8.'+k),transmission_chain=['רב נחמן','רבה בר אבוה']),[C('b8.'+k)])
edge('b8.link','26b:8','זו דברי רבי מאיר',C('b8.meir'),C('b7.all'),'qualification')
question('b9.identity','26b:9','מאן חכמים','Who are the sages?')
claim('b9.identity','26b:9',"ר' יהודה היא",'The Gemara identifies the sages as Rabbi Yehuda.','anonymous Gemara')
edge('b9.answer','26b:9',"ר' יהודה היא",C('b9.identity'),Q('b9.identity'),'answer')
claim('b9.meir','26b:9','שחרית ומוסף מנחה ונעילה כולן יש בהן נשיאת כפים דברי ר"מ','Rabbi Meir allows priestly blessing at all four services.','רבי מאיר',['three periods'],role='position_holder')
claim('b9.yehuda.yes','26b:9','ר"י אומר שחרית ומוסף יש בהן נשיאת כפים','Rabbi Yehuda allows priestly blessing at Shacharit and Musaf.','רבי יהודה',['three periods'],role='position_holder')
claim('b9.yehuda.no','26b:9','מנחה ונעילה אין בהן נשיאת כפים','Rabbi Yehuda disallows priestly blessing at Mincha and Neila.','רבי יהודה',['three periods'],role='position_holder')
claim('b9.yosi.yes','26b:9','רבי יוסי אומר נעילה יש בה נשיאת כפים','Rabbi Yose allows priestly blessing at Neila.','רבי יוסי',['three periods'],role='position_holder')
claim('b9.yosi.no','26b:9','מנחה אין בה נשיאת כפים','Rabbi Yose disallows priestly blessing at Mincha.','רבי יוסי',['three periods'],role='position_holder')
edge('b9.proof','26b:9','דתניא',C('b9.yehuda.no'),C('b9.identity'),'support')
for k in ['yes','no']: edge('b9.identify.'+k,'26b:9',"ר' יהודה היא",C('b9.identity'),C('b8.sages.'+k),'qualification')
question('b10.dispute','26b:10','במאי קמיפלגי','What underlies their disagreement?')
question('b10.daily','26b:10','כל יומא טעמא מאי לא פרשי כהני ידייהו במנחתא','Why do priests not bless at Mincha on ordinary days?')
claim('b10.intox','26b:10','משום שכרות','Omission of priestly blessing at ordinary Mincha is due to intoxication.','רבי מאיר',['ordinary Mincha; Gemara explanation of reasoning'],role='position_holder')
claim('b10.today','26b:10','האידנא ליכא שכרות','On the occasions now discussed there is no intoxication.','רבי מאיר',['fast setting; Gemara explanation'],role='position_holder')
edge('b10.reason','26b:10','משום שכרות',C('b10.intox'),Q('b10.daily'),'answer')
edge('b10.support','26b:10','האידנא ליכא שכרות',C('b10.today'),C('b9.meir'),'support')
edge('b10.dispute','26b:10','רבי מאיר סבר',C('b10.today'),Q('b10.dispute'),'answer')
claim('b11.early.fact','26b:11','שחרית ומוסף דכל יומא לא שכיח שכרות','Intoxication is uncommon at ordinary Shacharit and Musaf.','רבי יהודה',['Gemara explanation of reasoning'],role='position_holder')
claim('b11.early.rule','26b:11','לא גזרו בהו רבנן','The rabbis made no decree concerning Shacharit and Musaf.','רבי יהודה',['intoxication uncommon at corresponding ordinary services'],role='position_holder')
claim('b11.late.fact','26b:11','מנחה ונעילה דכל יומא שכיחא שכרות','For Mincha and Neila, intoxication is common in the corresponding ordinary-day setting.','רבי יהודה',['Gemara explanation'],role='position_holder',unc=['Do not infer daily Neila: 26b:12 expressly denies it; wording concerns intoxication rationale/time comparison.'])
claim('b11.late.rule','26b:11','גזרו בהו רבנן','The rabbis decreed against priestly blessing at Mincha and Neila.','רבי יהודה',['ordinary-day intoxication rationale'],role='position_holder')
for rec in R:
 if rec['id'] in ['ta060.ind.'+p+'.b11.late.rule' for p in ['c','u','a','p']]:
  t=rows['Taanit 26b:11']['text'];q='גזרו בהו רבנן';a=t.rindex(q);rec['evidence']=[dict(segment_id=rows['Taanit 26b:11']['id'],start_char=a,end_char=a+len(q),quote=q)]
for k in ['early','late']:
 edge('b11.reason.'+k,'26b:11',None,C('b11.'+k+'.fact'),C('b11.'+k+'.rule'),'support')
 edge('b11.outcome.'+k,'26b:11',None,C('b11.'+k+'.rule'),C('b9.yehuda.'+('yes' if k=='early' else 'no')),'support')
edge('b11.dispute','26b:11','רבי יהודה סבר',C('b11.late.rule'),Q('b10.dispute'),'answer')
claim('b12.mincha.fact','26b:12','מנחה דאיתה בכל יומא','Mincha occurs daily.','רבי יוסי',['Gemara explanation'],role='position_holder')
claim('b12.mincha.rule','26b:12','גזרו בה רבנן','The rabbis decreed against priestly blessing at Mincha.','רבי יוסי',['Mincha occurs daily'],role='position_holder')
claim('b12.neila.fact','26b:12','נעילה דליתה בכל יומא','Neila does not occur daily.','רבי יוסי',['Gemara explanation'],role='position_holder')
claim('b12.neila.rule','26b:12','לא גזרו בה רבנן','The rabbis made no such decree for Neila.','רבי יוסי',['Neila not daily'],role='position_holder')
for k in ['mincha','neila']:
 edge('b12.reason.'+k,'26b:12',None,C('b12.'+k+'.fact'),C('b12.'+k+'.rule'),'support')
 edge('b12.outcome.'+k,'26b:12',None,C('b12.'+k+'.rule'),C('b9.yosi.'+('yes' if k=='neila' else 'no')),'support')
edge('b12.dispute','26b:12','רבי יוסי סבר',C('b12.neila.rule'),Q('b10.dispute'),'answer')
claim('b13.rav','26b:13','אמר רב יהודה אמר רב הלכה כרבי מאיר','Rav, transmitted by Rav Yehuda, states: halakha follows Rabbi Meir.','רב',role='position_holder',chain=['רב יהודה','רב'],unc=['Rav Yehuda is transmitter; later local conclusion in 26b:15 follows Rabbi Yose.'])
add('a.b13.transmitter','attributions','26b:13','אמר רב יהודה אמר רב',dict(surface='רב יהודה',role='transmitter',candidates=['רב יהודה'],scope=C('b13.rav'),transmission_chain=['רב יהודה','רב']),[C('b13.rav')])
claim('b13.yochanan','26b:13','ורבי יוחנן אמר נהגו העם כרבי מאיר','Rabbi Yochanan says: the people practiced according to Rabbi Meir.','רבי יוחנן',role='position_holder',unc=['נהגו distinguished from מנהג and הלכה in 26b:14.'])
claim('b13.rava','26b:13','ורבא אמר מנהג כרבי מאיר','Rava says: custom follows Rabbi Meir.','רבא',role='position_holder',unc=['מנהג distinguished from נהגו and הלכה in 26b:14.'])
claim('ctx14.halakha','26b:14','מאן דאמר הלכה כרבי מאיר דרשינן לה בפירקא','For “halakha follows Rabbi Meir,” one teaches it publicly.','anonymous Gemara',['הלכה formulation'])
claim('ctx14.minhag','26b:14','מאן דאמר מנהג מידרש לא דרשינן אורויי מורינן','For “minhag,” one does not teach publicly but does issue instructions accordingly.','anonymous Gemara',['מנהג formulation'])
claim('ctx14.nahagu','26b:14','ומאן דאמר נהגו אורויי לא מורינן ואי עביד עביד ולא מהדרינן ליה','For “nahagu,” one does not issue instructions; if someone acts accordingly, it stands and one does not reverse it.','anonymous Gemara',['נהגו formulation'])
for k,t in [('halakha','rav'),('minhag','rava'),('nahagu','yochanan')]: edge('ctx14.'+k,'26b:14',None,C('ctx14.'+k),C('b13.'+t),'qualification')
claim('ctx15.nachman','26b:15','ורב נחמן אמר הלכה כרבי יוסי','Rav Nachman says halakha follows Rabbi Yose.','רב נחמן',role='position_holder')
claim('ctx15.conclusion','26b:15','והלכה כרבי יוסי','The anonymous local conclusion states halakha follows Rabbi Yose.','anonymous Gemara')
question('ctx15.practice','26b:15','והאידנא מ"ט פרשי כהני ידייהו במנחתא דתעניתא','Why do priests now bless at fast-day Mincha?')
claim('ctx15.near','26b:15','כיון דבסמוך לשקיעת החמה קא פרשי כתפלת נעילה דמיא','Because the blessing is performed close to sunset, that prayer resembles Neila.','anonymous Gemara',['fast Mincha near sunset'])
edge('ctx15.answer','26b:15','כיון דבסמוך לשקיעת החמה קא פרשי כתפלת נעילה דמיא',C('ctx15.near'),Q('ctx15.practice'),'answer')
edge('ctx15.resolution','26b:15','והלכה כרבי יוסי',C('ctx15.conclusion'),C('ctx15.nachman'),'local_resolution')
for k in ['rav','yochanan','rava']: edge('ctx15.later.'+k,'26b:15','והלכה כרבי יוסי',C('ctx15.conclusion'),C('b13.'+k),'local_resolution')
edge('ctx15.qualify','26b:15','כתפלת נעילה דמיא',C('ctx15.near'),C('b9.yosi.no'),'qualification')
notes={
'26a:8':'Maamad reading: two readers for long portion, one for short; oral reading/service attachment uncertain; Friday Mincha omission for Shabbat honor. No interrogative or named speaker.',
'26a:9':'Akiva: Hallel suppresses Shacharit maamad; original Musaf/Neila and wood/Mincha assignments retracted next segment; Hallel clause not changed.',
'26a:10':'Ben Azzai transmits Yehoshua: Musaf/Mincha and wood/Neila; narrative Akiva adoption separately retained. No named-order inference.',
'26a:11':'Nine wood dates announced; six dates and each family retained. בו refers to Av.',
'26a:12':'Five supplementary groups join last 15 Av group: priests, Levites, uncertain tribe, pestle thieves, fig cutters. Groups are not speakers.',
'26a:13':'Remaining three dates, second Parosh turn, no-maamad 1 Tevet with three reasons. No new question or dispute.',
'26a:14':'Two numerical calamity headings; final בשבעה עשר בתמוז opens list at 26b:1. Headings not substituted for events.',
'26b:1':'Five 17 Tammuz events; Apostomus explicitly burns Torah; image erection subject uncertain. Date inherited from preceding heading.',
'26b:2':'Five 9 Av events: decree, two Temple destructions separately, Betar, plowing. Narrative counts as claims.',
'26b:3':'Joy reduction; haircut/laundry; Thursday; eve restrictions; RSBG ישנה; Yehuda bed obligation; sages disagreement. Meal detail and ישנה unexpanded.',
'26b:4':'RSBG comparison, borrowed white clothes, anti-shame purpose, immersion separately retained; narrative claims included.',
'26b:5':'Dancing, reported-speech question, three exhortations, both Proverbs verses. Scripture distinct from narrator/girls.',
'26b:6':'Song verse, Torah interpretation, Temple interpretation, prayer; optative not prediction. Ends Mishnah.',
'26b:7':'Musaf objection; חסורי מיחסרא repair; every prayer versus some occasions four services; all three periods. Opening 26a:3 fully read as context.',
'26b:8':'Nachman transmits Rabba bar Avuha; Meir identification; sages two allowed/two barred services; next segment identifies Yehuda.',
'26b:9':'Identity question/answer; baraita Meir/Yehuda/Yose outcomes; no invented Yose early-service rule.',
'26b:10':'Two questions; Meir intoxication rationale and absence now. סבר is Gemara explanation, not direct historical quotation.',
'26b:11':'Yehuda ordinary intoxication facts versus decrees; no inference of daily Neila. Final positive גזרו distinguished from preceding לא גזרו.',
'26b:12':'Yose daily Mincha/decree versus non-daily Neila/no decree. No new interrogative; responds to preceding dispute question.',
'26b:13':'Rav via Yehuda הלכה, Yochanan נהגו, Rava מנהג. Context 14 distinguishes teaching/instruction/non-reversal; 15 concludes Yose and explains near-sunset Mincha.'}
left={'26a:8','26a:12','26a:13','26b:1','26b:2','26b:5','26b:6','26b:8','26b:9','26b:10','26b:11','26b:12','26b:13','26b:14','26b:15'}
right={'26a:9','26a:11','26a:12','26a:14','26b:1','26b:4','26b:5','26b:7','26b:8','26b:9','26b:10','26b:11','26b:12','26b:13','26b:14'}
for full in rows:
 ref=full.removeprefix('Taanit '); b='open_both' if ref in left and ref in right else 'open_left' if ref in left else 'open_right' if ref in right else 'closed'
 add('s.'+ref.replace(':','.'),'structure',ref,None,dict(title=notes.get(ref,'Immediate priestly-blessing continuation').split('.')[0],primary=True,boundary=b,legacy_ids=[]),origin='editorial_inference',unc=['Open labels indicate textual continuity; context receives no core credit.'] if b!='closed' else [])
for a,b in [('26a:9','26a:10'),('26a:11','26a:12'),('26a:12','26a:13'),('26a:14','26b:1'),('26b:1','26b:2'),('26b:4','26b:5'),('26b:5','26b:6')]+[('26b:'+str(x),'26b:'+str(x+1)) for x in range(7,15)]:
 edge('continuation.'+a.replace(':','.')+'.'+b.replace(':','.'),b,None,'ta060.ind.s.'+a.replace(':','.'),'ta060.ind.s.'+b.replace(':','.'),'continuation')
coverage=[]
for ref in j['core_refs']:
 short=ref.removeprefix('Taanit '); sid=rows[ref]['id']
 for layer in j['required_layers']:
  found=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  if layer=='reconciliation': rationale='Source-only omission reread: '+notes[short]+' Checked narrative/anonymous propositions, conditions, voices, local continuation against all seven layers; no producer comparison. Later chapter expansions not claimed reviewed.'
  elif found: rationale=layer+' records anchored to source. '+notes[short]
  else: rationale=({'questions':'No explicit interrogative after rereading; no fabricated question for a rule or narrative.','edges':'No further explicit argument edge; descriptive lists and conditions retained in claims; structural edge may be evidenced at its target.'}.get(layer,'No separate record warranted on reread.'))+' '+notes[short]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if found else 'none_found_after_pass',record_ids=found,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Taanit',owner='independent_source_only_ta060',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/ta060_fresh_reader',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
def write(name,x):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f: json.dump(x,f,ensure_ascii=False,sort_keys=True,indent=2); f.write('\n')
write('READING.initial.json',p)
write('OMISSION_INVENTORY.initial.json',dict(kind='source-derived inventory separate from records',core_notes=notes,core_claim_ids=[r['id'] for r in R if r['layer']=='claims' and any(e['segment_id'] in {rows[ref]['id'] for ref in j['core_refs']} for e in r['evidence'])],context_claim_ids=[r['id'] for r in R if r['layer']=='claims' and not any(e['segment_id'] in {rows[ref]['id'] for ref in j['core_refs']} for e in r['evidence'])],uncertainty=[dict(id=r['id'],uncertainty=r['uncertainty']) for r in R if r['uncertainty']],comparison_performed=False))
write('FREEZE.initial.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in ['PLAN.initial.json','AUTHOR.initial.py','READING.initial.json','OMISSION_INVENTORY.initial.json']},record_count=len(R),core_cells=len(coverage),no_producer_exposure=True))
print(json.dumps(dict(records=len(R),core_cells=len(coverage),initial_reading_sha256=hashlib.sha256((OUT/'READING.initial.json').read_bytes()).hexdigest())))
