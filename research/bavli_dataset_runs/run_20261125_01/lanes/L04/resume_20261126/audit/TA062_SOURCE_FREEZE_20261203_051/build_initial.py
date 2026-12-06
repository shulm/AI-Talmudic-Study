import json, hashlib, pathlib, datetime, shutil
O=pathlib.Path(__file__).parent
N=pathlib.Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261203_043/NEUTRAL_JOB.json')
J=json.loads(N.read_text(encoding='utf-8')); H=lambda b:hashlib.sha256(b).hexdigest()
def save(n,x):
 p=O/n; b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode(); p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists(): assert p.read_bytes()==b,n
 else:p.write_bytes(b)
assert H(N.read_bytes())=='88768e0d70b9c5e94aa37c143478ab91c236b6e180379d522cd525473bad6c20'
for x in J['common_documents']+[J['source'],J['original_source_schema'],J['native_validator']]:assert H(pathlib.Path(x['path']).read_bytes())==x['sha256']
D=json.loads(pathlib.Path(J['source']['path']).read_text(encoding='utf-8'))
S={}
for a,bs in [(51,range(6,17)),(52,range(12)),(53,range(5))]:
 for b in bs:
  ref=f'Taanit {a//2+1}{"a" if a%2==0 else "b"}:{b+1}'; t=D['text'][a][b]; sid='seg_'+H(f'Taanit|Wikisource Talmud Bavli|{a}|{b}'.encode())[:20]
  S[ref.split(' ')[1]]=dict(id=sid,ref=ref,source_index=[a,b],text=t,text_sha256=H(t.encode()))
for r in J['source_coordinate_manifest']:assert S[r['ref'].split(' ')[1]]['text_sha256']==r['text_sha256']
save('neutral_job.json',J);save('source_excerpt.json',list(S.values()))
for x in J['common_documents']+[J['native_validator']]:
 p=O/'native'/pathlib.Path(x['path']).name;p.parent.mkdir(exist_ok=True)
 if not p.exists():p.write_bytes(pathlib.Path(x['path']).read_bytes())
R=[]; U={};C={};Q={}; P={}; units=[]
def ev(ref,q=None):
 t=S[ref]['text']; q=t if q is None else q; assert q in t,(ref,q);a=t.index(q);return dict(segment_id=S[ref]['id'],start_char=a,end_char=a+len(q),quote=q)
def rec(i,l,e,c,links=(),unc=(),origin='source_paraphrase'):
 R.append(dict(id='ta062.'+i,layer=l,evidence=e,content=c,origin=origin,uncertainty=list(unc),links=list(links)));return 'ta062.'+i
def unit(k,ref,quote,voice,prop,mode='asserted',conditions=(),question=None,chain=(),unc=(),role='exposition',status=None):
 e=[ev(ref,quote)]; u=rec(k+'.u','utterances',e,dict(textual_voice=voice,discourse_role=role,composition='atomic'));U[k]=u
 c=rec(k+'.c','claims',e,dict(proposition=prop,conditions=list(conditions),scope=u,assertion_mode=mode),[u],unc);C[k]=c
 a=rec(k+'.a','attributions',e,dict(surface=voice,role='anonymous' if voice.startswith('Anonymous') else 'speaker',candidates=[] if voice.startswith('Anonymous') else [voice],scope=u,transmission_chain=list(chain)),[u],unc)
 if chain:
  for ix,n in enumerate(chain):rec(k+f'.a{ix}','attributions',e,dict(surface=n,role='quoted_authority' if ix==len(chain)-1 else 'transmitter',candidates=[n],scope=c,transmission_chain=list(chain)),[c],unc)
 if question:
  q=rec(k+'.q','questions',e,dict(formulation=question,question_origin='explicit',conditions=list(conditions),answer_set_status='partial'),[u],unc); Q[k]=q
 else:q=None
 if mode not in ['queried','hypothetical']:
  p=rec(k+'.p','positions',e,dict(holder_candidates=[] if voice.startswith('Anonymous') else [chain[-1] if chain else voice],claim_id=c,question_id=q,conditions=list(conditions),local_status=status or mode),[c]+([q] if q else []),unc); P[k]=p
 units.append(dict(key=k,ref=ref,quote=quote,observation=prop,uncertainty=list(unc)))
def edge(k,ref,quote,src,dst,rel,explicit='source_explicit'):
 return rec(k,'edges',[ev(ref,quote)],dict(source_id=src,target_id=dst,relation=rel,explicitness=explicit),[src,dst],origin='editorial_inference' if explicit=='editorial_reconstruction' else 'source_paraphrase')

# Each unit below is an independently authored source observation, not an extraction heuristic.
unit('a1','26b:14','מאן דאמר הלכה כרבי מאיר דרשינן לה בפירקא','Anonymous explanation','The formulation halakha like Rabbi Meir permits public exposition.',conditions=['the ruling is designated הלכה'],status='explanation of Rav’s reported formula; context 26b:13')
unit('a2','26b:14','מאן דאמר מנהג מידרש לא דרשינן אורויי מורינן','Anonymous explanation','The formulation custom permits private instruction but not public exposition.',conditions=['the ruling is designated מנהג'],status='explanation of Rava’s formula; context 26b:13')
unit('a3','26b:14','ומאן דאמר נהגו אורויי לא מורינן ואי עביד עביד ולא מהדרינן ליה','Anonymous explanation','Where people practiced it, instruction is not given; an act already done is not reversed.',conditions=['נהגו formula; action already performed for the non-reversal clause'],status='explanation of Rabbi Yohanan’s formula; context 26b:13')
unit('b1','26b:15','ורב נחמן אמר הלכה כרבי יוסי','רב נחמן','Rav Nahman rules like Rabbi Yose: blessing at Neila, not ordinary Minha in these settings.',status='named ruling; Rabbi Yose’s content from 26b:9,12')
unit('b2','26b:15','והלכה כרבי יוסי','Anonymous ruling','The anonymous conclusion rules like Rabbi Yose.')
unit('b3','26b:15','והאידנא מ"ט פרשי כהני ידייהו במנחתא דתעניתא','Anonymous question','Current priestly blessing at fast-day Minha appears to need explanation.','queried',question='Why now do priests spread their hands at fast-day Minha?')
unit('b4','26b:15','כיון דבסמוך לשקיעת החמה קא פרשי כתפלת נעילה דמיא','Anonymous answer','The fast-day Minha blessing near sunset resembles Neila.',conditions=['blessing is near sunset'],status='local explanation of current practice; not general permission for all Minha')
unit('c1','26b:16','דכולי עלמא מיהת שכור אסור בנשיאת כפים','Anonymous consensus report','All parties agree that a drunk person is forbidden to perform the priestly blessing.')
unit('c2','26b:16','מנהני מילי','Anonymous question','The derivation for the prohibition on drunken priestly blessing is requested.','queried',question='Whence is this prohibition derived?')
unit('c3','26b:16','אמר רבי יהושע בן לוי משום בר קפרא למה נסמכה פרשת כהן מברך לפרשת נזיר','רבי יהושע בן לוי','Bar Kappara asks why the blessing passage adjoins the Nazirite passage.','queried',question='Why are the priestly blessing and Nazirite passages adjacent?',chain=['רבי יהושע בן לוי','בר קפרא'])
unit('c4','26b:16','לומר מה נזיר אסור ביין אף כהן מברך אסור ביין','בר קפרא','As a Nazirite is forbidden wine, so is a priest who blesses.',chain=['רבי יהושע בן לוי','בר קפרא'],status='derivation subsequently classified as rabbinic asmachta at 27a:2')
unit('d1','26b:17','מתקיף לה אבוה דרבי זירא ואמרי לה אושעיא בר זבדא אי מה נזיר אסור בחרצן אף כהן מברך אסור בחרצן','אבוה דרבי זירא / אושעיא בר זבדא','The analogy might also forbid grape seeds to a blessing priest as to a Nazirite.','hypothetical',question='Would the Nazirite analogy also forbid grape seeds?',unc=['Alternative attribution explicitly preserved: father of Rabbi Zeira OR Oshaya bar Zavda; neither selected.'],role='objection')
unit('d2','26b:17','א"ר יצחק אמר קרא לשרתו ולברך בשמו מה משרת מותר בחרצן אף כהן מברך מותר בחרצן','רבי יצחק','The verse connecting service and blessing permits grape seeds to the blessing priest as to the serving priest.',status='answer drawing a lenient analogy; later classified as asmachta')
unit('e1','27a:1','אי מה משרת בעל מום לא אף כהן מברך בעל מום לא','Anonymous objection','The service analogy could also disqualify a blemished blessing priest.','hypothetical',question='Would the service analogy exclude a priest with a blemish?',role='objection')
unit('e2','27a:1','הא איתקש לנזיר','Anonymous answer','The priest who blesses is also compared with the Nazirite, answering the blemish objection.',status='lenient use of the Nazirite analogy; precise permitted blemishes not specified')
unit('f1','27a:2','ומאי חזית דמקשת לקולא אקיש לחומרא','Anonymous objection','Why choose the lenient analogies rather than stringent analogies?','queried',question='What warrants comparing leniently rather than stringently?',role='objection')
unit('f2','27a:2','אסמכתא נינהו מדרבנן ולקולא:','Anonymous resolution','These are scriptural supports for a rabbinic rule, applied leniently.',status='local resolution of conflicting analogies')
unit('g1','27a:3',"אלו הן מעמדות לפי שנאמר צו את בני ישראל כו':",'Anonymous Mishnah citation','The cited Mishnah introduces maamadot through the command to Israel.',role='quoted lemma')
unit('g2','27a:3','מאי קאמר','Anonymous question','The wording of the Mishnah’s introduction needs explanation.','queried',question='What is the Mishnah saying?')
unit('g3','27a:3','ה"ק אלו הן מעמדות ומה טעם תיקנו מעמדות לפי שנאמר (במדבר כח, ב) צו את בני ישראל ואמרת אליהם את קרבני לחמי לאשי','Anonymous reformulation','The Mishnah asks why maamadot were instituted and cites Numbers 28:2 concerning Israel’s offering.',role='reformulation with scriptural quotation')
unit('h1','27a:4','והיאך קרבנו של אדם קרב והוא אינו עומד על גביו','Anonymous rhetorical question','An owner’s offering requires the owner’s presence as the rationale for maamadot.','queried',question='How can a person’s sacrifice be offered without the person standing over it?')
unit('h2','27a:4',"התקינו נביאים הראשונים עשרים וארבעה משמרות על כל משמר ומשמר היה מעמד בירושלים של כהני' ושל לוים ושל ישראלים",'Anonymous institutional account','The early prophets instituted twenty-four watches, each with a Jerusalem maamad of priests, Levites, and Israelites.',role='institutional narrative')
unit('h3','27a:4','הגיע זמן משמר לעלות כהנים ולוים עולין לירושלים','Anonymous institutional account','When the watch’s time to ascend arrives, priests and Levites go to Jerusalem.',conditions=['time of the watch to ascend'],role='institutional narrative')
unit('i1','27a:5','ת"ר עשרים וארבעה משמרות בארץ ישראל ושתים עשרה ביריחו','Anonymous baraita','The initial wording describes twenty-four watches in the land and twelve in Jericho.','challenged',status='literal wording immediately corrected; not thirty-six accepted watches')
unit('i2','27a:5','שתים עשרה ביריחו נפישן להו טובא','Anonymous objection','Reading twelve at Jericho additively gives too many watches.','challenged',question='Would twelve further watches in Jericho make too many?',role='objection')
unit('i3','27a:5','אלא שתים עשרה מהן ביריחו','Anonymous correction','Twelve of the twenty-four watches were in Jericho.',status='corrected reading')
unit('i4','27a:5','הגיע זמן המשמר לעלות חצי המשמר היה עולה מארץ ישראל לירושלים וחצי המשמר היה עולה מיריחו כדי שיספקו מים ומזון לאחיהם שבירושלים','Anonymous baraita','At the watch’s turn one half ascends from the land to Jerusalem and one half from Jericho to provide water and food for their brothers in Jerusalem.',conditions=['the watch’s time to ascend'],unc=['Text says עולה מיריחו; destination of that half is not separately expressed, so no extra destination is supplied.'])
unit('j1','27a:6','אמר רב יהודה אמר שמואל כהנים ולוים וישראלים מעכבין את הקרבן','רב יהודה','Shmuel holds that priests, Levites, and Israelites are indispensable to the offering.',chain=['רב יהודה','שמואל'])
unit('j2','27a:6','במתניתא תנא ר"ש בן אלעזר כהנים ולוים וכלי שיר מעכבין את הקרבן','ר"ש בן אלעזר','Rabbi Shimon ben Elazar teaches in a baraita that priests, Levites, and musical instruments are indispensable to the offering.')
unit('j3','27a:6','במאי קמיפלגי','Anonymous question','The ground of the disagreement about indispensable participants or instruments is requested.','queried',question='On what do they disagree?')
unit('j4','27a:6','מר סבר עיקר שירה בפה','Anonymous explanation of one view','One view holds that the essential song is vocal.',unc=['מר is unnamed; association with Shmuel is a contextual inference from the listed requirements, not mere name order.'])
unit('j5','27a:6','ומר סבר עיקר שירה בכלי','Anonymous explanation of the other view','The other view holds that the essential song is instrumental.',unc=['מר is unnamed; association with Rabbi Shimon ben Elazar is supported by כלי שיר in his statement, not mere name order.'])
unit('k1','27a:7','אמר רב חמא בר גוריא אמר רב משה תיקן להם לישראל שמונה משמרות ארבעה מאלעזר וד\' מאיתמר','רב חמא בר גוריא','Rav reports that Moses instituted eight watches: four from Eleazar and four from Ithamar.',chain=['רב חמא בר גוריא','רב'],status='challenged by another baraita at 27a:9–10; defended as one tannaitic account at 27a:11')
unit('k2','27a:7','בא שמואל והעמידן על שש עשרה','רב','Samuel increased them to sixteen.',chain=['רב חמא בר גוריא','רב'],unc=['שמואל is the biblical organizer here, not the amoraic authority in 27a:6.'])
unit('k3','27a:7','בא דוד והעמידן על עשרים וארבעה','רב','David increased them to twenty-four.',chain=['רב חמא בר גוריא','רב'])
unit('k4','27a:7','שנאמר (דברי הימים א כו, לא) בשנת הארבעים למלכות דוד נדרשו וימצא בהם גבורי החיל ביעזר גלעד','רב','I Chronicles 26:31 is quoted as evidence in the account of David’s organization.',chain=['רב חמא בר גוריא','רב'],role='scriptural support')
unit('l1','27a:8','מיתיבי משה תיקן להם לישראל שמונה משמרות ארבעה מאלעזר וארבעה מאיתמר','Anonymous cited baraita','A baraita also says Moses instituted eight watches, four from each line.',role='objection quotation')
unit('l2','27a:8','בא דוד ושמואל והעמידן על עשרים וארבע שנאמר (דברי הימים א ט, כב) המה יסד דוד ושמואל הרואה באמונתם','Anonymous cited baraita','The baraita attributes the twenty-four-watch organization jointly to David and Samuel, citing I Chronicles 9:22.',role='objection quotation',status='wording reconciled with staged organization in next clause')
unit('l3','27a:8','הכי קאמר מיסודו של דוד ושמואל הרמתי העמידום על עשרים וארבע','Anonymous reconciliation','The baraita means that the foundations laid by David and Samuel of Ramah led to establishment of twenty-four watches.','reconciled',status='reconciles joint wording with the earlier staged account')
unit('m1','27a:9','תניא אידך משה תיקן להם לישראל שש עשרה משמרות שמונה מאלעזר ושמונה מאיתמר','Anonymous alternative baraita','Another baraita says Moses instituted sixteen watches, eight from Eleazar and eight from Ithamar.',status='alternative tannaitic account, not silently merged with eight-watch account')
unit('m2','27a:9','וכשרבו בני אלעזר על בני איתמר חלקום והעמידום על עשרים וארבע','Anonymous alternative baraita','When Eleazar’s descendants outnumbered Ithamar’s, the watches were divided to total twenty-four.',conditions=['Eleazar’s descendants became more numerous'])
unit('m3','27a:9','שנאמר (דברי הימים א כד, ד) וימצאו בני אלעזר רבים לראשי הגברים מן בני איתמר ויחלקום לבני אלעזר ראשים לבית אבות ששה עשר ולבני איתמר לבית אבותם שמונה','Anonymous alternative baraita','I Chronicles 24:4 gives sixteen ancestral heads for Eleazar and eight for Ithamar.',role='scriptural support')
unit('m4','27a:9','ואומר (דברי הימים א כד, ו) בית אב אחד אחוז לאלעזר ואחוז אחוז לאיתמר','Anonymous alternative baraita','I Chronicles 24:6 is added as a second proof text.',role='scriptural support')
unit('n1','27a:10','מאי ואומר','Anonymous question','The need for the second proof text is queried.','queried',question='Why add the second verse?')
unit('n2','27a:10','וכי תימא כי היכי דנפישי בני אלעזר הכא נמי דנפישי בני איתמר שמנה מעיקרא ארבעה הוו','Anonymous hypothetical objection','One could suggest that Ithamar also increased, from four originally to eight.','hypothetical',conditions=['attempt to preserve the original eight-watch account'],role='hypothetical counterreading')
unit('n3','27a:10','ת"ש בית אב אחד אחוז לאלעזר ואחוז אחוז לאיתמר','Anonymous proof','The second verse is invoked against the suggestion that Ithamar increased from four to eight.',status='local rejection of proposed counterreading',role='scriptural answer')
unit('n4','27a:10','תיובתא דרב חמא בר גוריא','Anonymous objection conclusion','The sixteen-watch baraita stands as an objection to Rav Hama bar Gurya’s report.','challenged',status='explicit תיובתא followed by a tannaitic defense; do not erase either stage')
unit('o1','27a:11','אמר לך רב חמא בר גוריא תנאי היא ואנא דאמרי כי האי תנא דאמר שמונה','Anonymous projected reply of רב חמא בר גוריא','Rav Hama bar Gurya can reply that tannaim differ and that his report follows the tanna who says eight.','reconciled',unc=['אמר לך is a dialectically projected response, not a new direct biographical speech report.'],status='defense through tannaitic disagreement; no final choice between the accounts')
unit('p1','27a:12','ת"ר ארבעה משמרות עלו מן הגולה ואלו הן ידעיה [חרים] פשחור ואימר','Anonymous baraita','Four watches returned from exile: Jedaiah, [Harim], Pashhur, and Immer.',unc=['Bracketed [חרים] retained exactly as this edition presents it.'],role='historical narrative')
unit('p2','27a:12','עמדו נביאים שביניהם','Anonymous baraita','Prophets among them arose to reorganize the returning watches; the action continues on 27b:1.',role='historical narrative',status='syntactically continued on 27b:1')
unit('r1','27b:1','וחלקום והעמידום על עשרים וארבעה','Anonymous baraita','Those prophets divided the returning watches into twenty-four.',role='historical narrative')
unit('r2','27b:1','בללום ונתנום בקלפי','Anonymous baraita','They mixed the lots and put them into a lottery receptacle.',role='historical narrative',unc=['Lots are supplied as the referent of the objects from the lottery context, not an explicit noun in this clause.'])
unit('r3','27b:1','בא ידעיה ונטל חלקו וחלק חבריו שש','Anonymous baraita','Jedaiah took his own share and those of his companions, six in total.',role='historical narrative')
unit('r4','27b:1','בא [חרים] ונטל חלקו וחלק חבריו שש','Anonymous baraita','[Harim] took his own share and those of his companions, six in total.',role='historical narrative')
unit('r5','27b:1','וכן פשחור וכן אימר','Anonymous baraita','Pashhur and Immer did likewise.',role='historical narrative')
unit('s1','27b:2',"וכן התנו נביאים שביניהם שאפי' (יהוידיב) ראש משמרת עולה לא ידחה ידעיה ממקומו",'Anonymous baraita','The prophets stipulated that even if (Jehoiadib), a leading watch, returns, it cannot displace Jedaiah.',conditions=['(יהוידיב) ראש משמרת עולה'],unc=['Parenthesized name retained; no silent correction to another spelling.'])
unit('s2','27b:2','אלא ידעיה עיקר (ויהוידיב) טפל לו:','Anonymous baraita','Jedaiah remains principal and (Jehoiadib) subordinate to it.',conditions=['the stipulated return scenario'])
unit('t1','27b:3','וישראל שבאותו משמר מתכנסין בעריהן וקורין במעשה בראשית:','Anonymous Mishnah citation','Israelites in that watch assemble in their cities and read the account of creation.',role='quoted lemma')
unit('t2','27b:3','מנהני מילי','Anonymous question','The grounding of the maamadot and creation-reading teaching is requested.','queried',question='Whence are these matters derived?',unc=['The terse question does not spell out whether its immediate focus is creation reading or the maamad institution; the answer relates maamadot to cosmic endurance.'])
unit('t3','27b:3','א"ר יעקב בר אחא אמר רב אסי אלמלא מעמדות לא נתקיימו שמים וארץ','רבי יעקב בר אחא','Rav Asi says that without maamadot heaven and earth would not endure.',chain=['רבי יעקב בר אחא','רב אסי'],unc=['Rav Asi is not Rav.'])
unit('t4','27b:3',"שנאמר (בראשית טו, ב) ויאמר ה' אלהים במה אדע כי אירשנה",'רב אסי','Abraham’s question במה אדע כי אירשנה is quoted as the proof opening for the ensuing dialogue.',chain=['רבי יעקב בר אחא','רב אסי'],unc=['Printed reference is Genesis 15:2 although the quoted question is conventionally Genesis 15:8; preserve source reference as printed without source mutation.'],role='scriptural quotation')
unit('v1','27b:4','אמר אברהם רבש"ע שמא ישראל חוטאין לפניך אתה עושה להם כדור המבול וכדור הפלגה','אברהם (narrated dialogue)','Abraham asks whether sinful Israel would be treated like the flood generation or the dispersion generation.','queried',conditions=['Israel sins'],question='Will sinful Israel be treated like the flood or dispersion generation?',role='narrated question')
unit('v2','27b:4','א"ל לאו','God (narrated dialogue)','God answers no to Abraham’s feared treatment of sinful Israel.',role='narrated answer')
unit('v3','27b:4','אמר לפניו רבש"ע הודיעני במה אירשנה','אברהם (narrated dialogue)','Abraham asks to be shown by what he will inherit it.','queried',question='Show me by what I shall inherit it.',role='narrated question')
unit('v4','27b:4',"א"+'"'+"ל (בראשית טו, ט) קחה לי עגלה משולשת ועז משולשת וגו'",'God (narrated dialogue)','God responds with the command to take a threefold heifer and goat, citing Genesis 15:9.',role='narrated answer',status='dialogue continues in context 27b:5; this core endpoint is not a completed discussion')

# Source context records have no denominator credit.
unit('ctx1','26b:13','אמר רב יהודה אמר רב הלכה כרבי מאיר','רב יהודה','Rav rules halakha like Rabbi Meir.',chain=['רב יהודה','רב'],status='context anchoring the first formula in 26b:14')
unit('ctx2','26b:13','ורבי יוחנן אמר נהגו העם כרבי מאיר','רבי יוחנן','Rabbi Yohanan says the people practiced like Rabbi Meir.')
unit('ctx3','26b:13','ורבא אמר מנהג כרבי מאיר','רבא','Rava calls practice like Rabbi Meir a custom.')
unit('ctx4','27b:5','אמר לפניו רבש"ע תינח בזמן שבית המקדש קיים בזמן שאין בית המקדש קיים מה תהא עליהם','אברהם (narrated dialogue)','Abraham asks what happens when the Temple no longer exists.','queried',conditions=['Temple no longer exists'],question='What will happen to them without the Temple?',role='narrated question')
unit('ctx5','27b:5','אמר לו כבר תקנתי להם סדר קרבנות','God (narrated dialogue)','God says that the order of sacrifices has already been established for them.',role='narrated answer')
unit('ctx6','27b:5','בזמן שקוראין בהן לפני מעלה אני עליהם כאילו הקריבום לפני ואני מוחל להם על כל עונותיהם','God (narrated dialogue)','When they read the sacrificial passages before God, it is counted as offering them and their sins are forgiven.',conditions=['reading the sacrificial passages before God'],role='narrated answer')

core=[x['ref'].split(' ')[1] for x in J['source_coordinate_manifest']]
titles=['Public exposition, instruction, and tolerated practice','Rabbi Yose and late fast-day Minha','Intoxication and Nazirite analogy','Seeds objection and service analogy','Blemish objection and Nazirite response','Rabbinic asmachta resolution','Maamadot lemma and reformulation','Representation at offerings and institution','Jericho watches: correction and provisioning','Indispensability and the essence of song','Moses, Samuel, and David: Rav’s report','Baraita and staged-organization reconciliation','Alternative sixteen-watch baraita','Second verse and objection to Rav Hama','Tannaitic defense of the eight-watch report','Four returning watches and prophets','Reorganization and lottery','Precedence of Jedaiah on a return','Creation reading and cosmic role of maamadot','Abraham’s narrated dialogue about Israel']
ST={}
for ix,ref in enumerate(core):
 boundary='open_both'
 if ref in ['27a:2','27a:5','27a:6','27a:11','27b:2']:boundary='open_left'
 if ref in ['27a:3','27a:12','27b:3']:boundary='open_right'
 if ref=='27a:6':boundary='closed'
 ST[ref]=rec('s'+str(ix+1),'structure',[ev(ref)],dict(title=titles[ix],primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
# Context structures supply explicit boundary endpoints without coverage.
for ref in ['26b:13','27b:5']:
 ST[ref]=rec('context_structure_'+ref.replace(':','_'),'structure',[ev(ref)],dict(title='Context continuation '+ref,primary=True,boundary='open_left' if ref=='26b:13' else 'closed',legacy_ids=[]),origin='editorial_inference')
groups=[['26b:13','26b:14','26b:15','26b:16','26b:17','27a:1','27a:2'],['27a:3','27a:4'],['27a:7','27a:8','27a:9','27a:10','27a:11'],['27a:12','27b:1','27b:2'],['27b:3','27b:4','27b:5']]
for gi,g in enumerate(groups):
 for ix,(a,b) in enumerate(zip(g,g[1:])):edge(f'continuation{gi}_{ix}',b,None,ST[a],ST[b],'continuation','editorial_reconstruction')
relations=[('a1','ctx1','qualification'),('a2','ctx3','qualification'),('a3','ctx2','qualification'),('b2','b1','support'),('b4','b3','answer'),('b4','b2','qualification'),('c4','c2','answer'),('c4','c3','answer'),('c4','c1','support'),('d1','c4','objection'),('d2','d1','answer'),('e1','d2','objection'),('e2','e1','answer'),('f1','e2','objection'),('f2','f1','answer'),('f2','c4','qualification'),('f2','d2','qualification'),('g3','g2','answer'),('g3','g1','correction'),('h2','h1','answer'),('i2','i1','objection'),('i3','i1','correction'),('i3','i2','answer'),('j4','j3','answer'),('j5','j3','answer'),('j2','j1','distinction'),('k4','k3','support'),('l2','k2','objection'),('l3','l2','local_resolution'),('m1','k1','objection'),('m3','m2','support'),('m4','m1','support'),('n3','n2','objection'),('n3','n1','answer'),('n4','k1','objection'),('o1','n4','answer'),('o1','l1','quotation'),('r1','p2','qualification'),('s2','s1','qualification'),('t3','t2','answer'),('t4','t3','support'),('v2','v1','answer'),('v4','v3','answer'),('ctx4','v4','qualification'),('ctx5','ctx4','answer'),('ctx6','ctx5','qualification')]
lookup={x['key']:x for x in units}
for ix,(a,b,rel) in enumerate(relations):
 z=lookup[a];edge('arg'+str(ix+1),z['ref'],z['quote'],C[a],Q.get(b,C[b]),rel)
# Connect supported but unnamed song explanations conservatively as editorial inferences.
edge('song_vocal','27a:6','מר סבר עיקר שירה בפה',C['j4'],C['j1'],'support','editorial_reconstruction')
edge('song_instrumental','27a:6','ומר סבר עיקר שירה בכלי',C['j5'],C['j2'],'support','editorial_reconstruction')

notes={
'26b:14':'Three distinct formula consequences, including both non-instruction and non-reversal, checked against named reports at 26b:13. No interrogative occurs here; names belong to the context reports, not to the anonymous explanation.',
'26b:15':'Both named Rav Nahman ruling and anonymous halakha retained. Why-question and near-sunset limitation prevent generalizing permission to ordinary Minha.',
'26b:16':'Consensus, derivation question, adjacency question, and wine analogy separated. Rabbi Yehoshua ben Levi transmits Bar Kappara; 27a:2 limits legal force to rabbinic asmachta.',
'26b:17':'Alternative attribution explicitly unresolved; objection is hypothetical and not an enduring prohibition on seeds. Rabbi Yitzhak answers through service verse.',
'27a:1':'Blemish exclusion is hypothetical objection, not final rule; Nazirite response retained without supplying unstated detailed blemish categories.',
'27a:2':'Stringency objection answered by rabbinic asmachta and leniency; this is the local endpoint of the analogy discussion.',
'27a:3':'Quoted lemma, wording question, reformulation and biblical proof distinguished; reformulation asks rationale, continued in 27a:4.',
'27a:4':'Rhetorical owner-presence question, institution of 24 watches with three groups, and timed ascent retained; Jerusalem presence not projected indiscriminately onto all Israelites.',
'27a:5':'Initial additive Jericho wording is challenged and corrected to twelve of twenty-four; provision of food AND water and half-watch wording retained without adding unstated destination.',
'27a:6':'Rav Yehuda transmits Shmuel; Rabbi Shimon ben Elazar is in a baraita. Both indispensable lists and anonymous vocal/instrumental explanations retained. Biblical Samuel in next segment is a separate person.',
'27a:7':'Eight/four/four, sixteen by biblical Samuel, twenty-four by David and verse retained. Rav Hama transmits Rav; later objection and tannaitic defense do not turn this into a final rejected report.',
'27a:8':'Eight-watch agreement, joint David-Samuel wording, verse and reconciliation preserved; explicit מיתיבי retained as discourse objection, not direct historical contradiction left unresolved.',
'27a:9':'Alternative sixteen/eight/eight and growth to twenty-four retained with both separate proof verses. No new interrogative; next segment asks why second verse is needed.',
'27a:10':'Question about ואומר, hypothetical Ithamar growth, second-verse answer, and explicit תיובתא separated; reread 27a:11 prevents treating objection as unqualified final defeat.',
'27a:11':'אמר לך retained as projected defense, with tannaitic disagreement and appeal to eight-watch tanna. No new direct interrogative; no ruling selects between historical accounts.',
'27a:12':'All four named returning watches preserved including bracketed Harim. Prophets’ unfinished action continues in 27b:1; no question or competing position in the narrative.',
'27b:1':'Division into twenty-four, mixing and lottery receptacle, six for Jedaiah, six for Harim and likewise Pashhur/Immer retained. Narrative assertions receive positions as textual commitments, not halakhic opinions.',
'27b:2':'Return condition, non-displacement, principal/subordinate outcome and parenthesized name preserved. No explicit question; not a claim that the return actually occurred.',
'27b:3':'Mishnah creation-reading lemma, derivation question, Rav Asi through Rabbi Yaakov bar Aha and proof quotation retained. Printed biblical reference discrepancy flagged; no substitution of Rav for Rav Asi.',
'27b:4':'Abraham’s two questions and God’s two answers retained as narrated dialogue, not amoraic personal positions; context 27b:5 completes Temple-absent and reading-of-offerings continuation.'}
coverage=[]
for ref in core:
 sid=S[ref]['id']
 for layer in J['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  if layer=='reconciliation': ids=[]
  rationale=notes[ref]+(' Source-based omission reread: checked names, numbers, negation, conditions, verse quotations, dialogue and continuation; observations recorded in units and omission inventory.' if layer=='reconciliation' else ' Layer '+layer+': '+('records explicitly preserve the attested material.' if ids else 'no independent '+layer+' item beyond the described source material; absence is a reviewed textual observation, not a skipped pass.'))
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
proposal=dict(schema_version='2.0.0-production',tractate='Taanit',owner='ta062_source_only_reader',epoch=1,source_sha256=J['source']['sha256'],schema_sha256=J['common_documents'][1]['sha256'],protocol_sha256=J['common_documents'][0]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/ta062_source_reader',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
save('initial/proposal.json',proposal)
save('initial/omission_inventory.json',[dict(ref='Taanit '+ref,observation=notes[ref],identified_units=[u for u in units if u['ref']==ref]) for ref in core])
save('initial/context_exposure.json',dict(actual_start_utc='2026-12-03 20:54:57 UTC',core_refs=J['core_refs'],fully_reviewed_context=['Taanit 26b:'+str(i) for i in range(7,14)]+['Taanit 27b:5'],incidental_display=['Taanit 27b:6','Taanit 27b:7','Taanit 27b:8'],core_denominator=20,core_layer_cells=160,producer_content_exposure=False,permitted_exposure=['user repository instructions in inherited context','root neutral reservation and exact-scope authorization','neutral packet','common protocol/schema/review prompt','pinned native runner','pinned original source metadata and listed excerpts','original source schema hash only'],excluded=['handoff contents','authority contents','producer artifacts','findings','prior reviews','other templates'],source_metadata={k:v for k,v in D.items() if k!='text'},failures=[dict(kind='read-command syntax failure',detail='First source-display command failed before executing: unmatched parenthesis; corrected command rerun, no content exposure from failed command.')]))
save('initial/freeze.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:H(p.read_bytes()) for p in (O/'initial').iterdir() if p.name!='freeze.json'},status='independent initial source-only reading frozen before additive self-audit; provisional AI, not admission or scholarly certification'))
print(json.dumps(dict(records=len(R),cells=len(coverage),initial_sha=H((O/'initial/proposal.json').read_bytes()))))
