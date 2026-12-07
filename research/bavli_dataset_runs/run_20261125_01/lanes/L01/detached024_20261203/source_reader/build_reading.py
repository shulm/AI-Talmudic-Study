import json,hashlib,pathlib,datetime,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
OUT=pathlib.Path(__file__).parent
JOB=OUT.parent/'NEUTRAL_JOB.json';job=json.loads(JOB.read_text('utf-8'));src=pathlib.Path(job['source']['path']);raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()==job['source']['sha256'];doc=json.loads(raw)
common=pathlib.Path(job['allowed_common_files_root']);schema=json.loads((common/'schema.json').read_text('utf-8'))
T={};SID={x['ref'].replace('Bekhorot ',''):x['segment_id'] for x in job['core_segments']};core=list(SID)
for i,ss in enumerate(doc['text']):
 for j,t in enumerate(ss):T[f'{(i+2)//2}{"a" if i%2==0 else "b"}:{j+1}']=t
for x in job['core_segments']:assert hashlib.sha256(T[x['ref'].replace('Bekhorot ','')].encode()).hexdigest()==x['text_sha256']
context=['16a:6','16a:7','16a:8','17a:1','17a:2','17a:3']
for r in context:SID[r]='ctx_bek_'+r.replace(':','_')
R=[];ids={}
def ev(r,q=None):
 t=T[r];q=t if q is None else q;a=t.index(q);return dict(segment_id=SID[r],start_char=a,end_char=a+len(q),quote=q)
def add(layer,key,r,content,q=None,links=None,unc=None,extra=None,origin='source_paraphrase'):
 assert key not in ids,key
 evidence=[ev(r,q)]+[ev(*x) for x in (extra or [])];i='sr024.'+key;ids[key]=i;R.append(dict(id=i,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=unc or [],links=[ids[x] for x in (links or [])],supersedes=None));return key
def u(k,r,q,voice,role,comp='atomic',unc=None):return add('utterances',k,r,dict(textual_voice=voice,discourse_role=role,composition=comp),q,unc=unc,origin='literal')
def c(k,r,q,p,mode='asserted',conds=None,scope=None,unc=None,extra=None):return add('claims',k,r,dict(proposition=p,conditions=conds or [],scope=scope or 'Local discussion in Bekhorot '+r,assertion_mode=mode),q,unc=unc,extra=extra)
def a(k,r,q,name,role,targets,chain=None,unc=None):return add('attributions',k,r,dict(surface=q,role=role,candidates=[name] if name else [],scope='; '.join(ids[x] for x in targets),transmission_chain=chain or []),q,links=targets,unc=unc)
def qu(k,r,q,p,conds=None,unc=None,extra=None):return add('questions',k,r,dict(formulation=p,question_origin='explicit',conditions=conds or [],answer_set_status='partial'),q,unc=unc,extra=extra)
def p(k,r,q,cl,holders,question=None,status='Locally asserted; no inference of final practical halakha',conds=None,unc=None,extra=None):
 inherited=next(x['content']['conditions'] for x in R if x['id']==ids[cl])
 return add('positions',k,r,dict(holder_candidates=holders,claim_id=ids[cl],question_id=ids[question] if question else None,conditions=inherited if conds is None else conds,local_status=status),q,links=[cl]+([question] if question else []),unc=unc,extra=extra)
def e(k,r,q,fr,to,rel,explicit='source_explicit',extra=None):return add('edges',k,r,dict(source_id=ids[fr],target_id=ids[to],relation=rel,explicitness=explicit),q,links=[fr,to],extra=extra)
groups=[(['16a:6','16a:7','16a:8']+core[:6],'Post-redemption substitution and derivation of death'),(['16a:15','16b:1'],'Mishnah: iron sheep arrangement and descendants'),(['16b:2'],'Mishnah: species divergence and partial maternal signs'),([f'16b:{i}' for i in range(3,9)],'Iron sheep: ownership, interest, and gentile security interest'),([f'16b:{i}' for i in range(9,14)]+['17a:1','17a:2','17a:3'],'Generations of descendants: Rav Huna and Rav Yehuda')]
for refs,title in groups:
 for z,r in enumerate(refs):
  b='closed' if len(refs)==1 else ('open_right' if z==0 else 'open_left' if z==len(refs)-1 else 'open_both')
  add('structure','s'+r.replace(':','_'),r,dict(title=title,primary=True,boundary=b,legacy_ids=[]))
 for prev,r in zip(refs,refs[1:]):e('cont'+r.replace(':','_'),r,None,'s'+prev.replace(':','_'),'s'+r.replace(':','_'),'continuation')
u('uL6','16a:6',None,'Rav Nahman reporting Rabbah bar Avuha, followed by anonymous reasoning','report and rationale','composite')
c('cL6','16a:6','ותמורתו לאחר פדיונו מתה','A substitution made after redemption of the disqualified consecrated animal is left to die.',conds=['Substitution after redemption'])
c('cL6a','16a:6','ליקרביה מכח קדושה דחויה קאתיא','It cannot be offered because it derives from rejected sanctity.')
c('cL6b','16a:6','ליפרקה לא אלימא למיתפס פדיונה','Its sanctity is insufficient to attach redemption value.')
a('aL6n','16a:6','ר"נ','Rav Nahman','transmitter',['cL6'],['Rav Nahman','Rabbah bar Avuha'])
a('aL6r','16a:6','רבה בר אבוה','Rabbah bar Avuha','quoted_authority',['cL6'],['Rav Nahman','Rabbah bar Avuha'])
u('uL7','16a:7',None,'Rav Amram quoting a mishnah','objection','composite')
qu('qL7','16a:7','ותיתכיל במומה לבעלים וכי מה בין זו לתמורת בכור ומעשר','Why not permit owners to eat this substitute when blemished, as with substitutes of firstborn and tithe?')
c('cL7','16a:7','תמורת בכור ומעשר הן וולדן וולד ולדן עד סוף כל העולם הרי הן כבכור ומעשר ויאכלו במומן לבעלים','Substitutes of firstborn and tithe and all their descendants may be eaten by owners with a blemish.')
a('aL7','16a:7','רב עמרם','Rav Amram','speaker',['uL7','qL7'])
u('uL8','16a:8',None,'Abaye','distinction: first limb','composite')
c('cL8','16a:8','זה כולו תמורת בכור ומעשר מיקריא מה בכור ומעשר במומן מיתאכלן לבעלים אף תמורתן מיתאכלא','The firstborn/tithe substitute retains its source-category name and its permission to be eaten blemished by the owners.')
a('aL8','16a:8','אביי','Abaye','speaker',['uL8','cL8'])
e('eL7','16a:7','מתקיף לה','qL7','cL6','objection');e('eL8','16a:8','אמר ליה אביי','cL8','qL7','answer')
u('u09','16a:9',None,'Abaye continuing the speech begun at 16a:8','second limb of distinction and obstacle','composite')
c('c09a','16a:9','וזה שם אמו עליו תמורת קדשים מיקריא','This substitute retains its source-category name: a substitute of consecrated offerings.')
c('c09b','16a:9','מה קדשים לא מיתכלי אלא בפדיון אף תמורתן נמי לא מיתכלי אלא בפדיון','Like consecrated offerings, their substitute cannot be eaten without redemption.')
c('c09c','16a:9','והא לא אלימא למיתפס פדיונה','This substitute cannot attach redemption value.',conds=['Post-redemption substitution in the preceding report'])
a('a09','16a:9','וזה שם אמו עליו','Abaye','speaker',['u09','c09a','c09b','c09c'],unc=['Name inherited from אמר ליה אביי at 16a:8.'])
for k in ['a','b','c']:p('p09'+k,'16a:9',None,'c09'+k,['Abaye'],question='qL7')
e('e09a','16a:9',None,'c09b','cL8','distinction');e('e09b','16a:9',None,'c09c','qL7','answer');e('e09c','16a:9',None,'c09b','cL6','support')
u('u10a','16a:10','תניא כוותיה דרב נחמן מנין לתמורת פסולי המוקדשין שמתה תלמוד לומר (ויקרא יא, ד) ממעלי הגרה טמא','Anonymous narrator introducing baraita','supportive quotation','composite')
u('u10b','16a:10','האי מיבעי ליה לחמש חטאות מתות','Anonymous dialectic','objection')
u('u10c','16a:10','ההוא (ויקרא יא, ד) ממפריסי הפרסה טמא נפקא','Anonymous dialectic','answer')
qu('q10a','16a:10','מנין לתמורת פסולי המוקדשין שמתה','What is the source that the substitute of disqualified consecrated offerings dies?')
c('c10a','16a:10','מנין לתמורת פסולי המוקדשין שמתה תלמוד לומר (ויקרא יא, ד) ממעלי הגרה טמא','The baraita derives death of the substitute of disqualified offerings from ממעלי הגרה טמא.',unc=['Scope understood with the preceding post-redemption discussion, not an unqualified ruling for all substitutions.'])
c('c10b','16a:10','האי מיבעי ליה לחמש חטאות מתות','The phrase is needed for the five sin offerings that die.','challenged')
c('c10c','16a:10','ההוא (ויקרא יא, ד) ממפריסי הפרסה טמא נפקא','The five sin offerings can instead be derived from ממפריסי הפרסה טמא.')
a('a10','16a:10','תניא','Unnamed baraita','quoted_authority',['c10a'])
a('a10n','16a:10','רב נחמן','Rav Nahman','quoted_authority',['u10a'],unc=['Narrator calls this support for Rav Nahman; left context reports his statement in Rabbah bar Avuha’s name.'])
p('p10','16a:10',None,'c10a',['Unnamed baraita'],'q10a')
e('e10a','16a:10','תניא כוותיה דרב נחמן','c10a','cL6','support');e('e10b','16a:10','האי מיבעי ליה לחמש חטאות מתות','c10b','c10a','objection');e('e10c','16a:10','ההוא (ויקרא יא, ד) ממפריסי הפרסה טמא נפקא','c10c','c10b','answer')
u('u11a','16a:11','תניא נמי הכי מנין לחמש חטאות מתות תלמוד לומר ממפריסי הפרסה טמא','Anonymous narrator quoting baraita','supportive quotation','composite')
u('u11b','16a:11','חמש חטאות מתות הילכתא גמירי לה','Anonymous dialectic','objection')
u('u11c','16a:11','אלא כי אתא קרא לתמורת אשם','Anonymous dialectic','proposed reinterpretation')
qu('q11','16a:11','מנין לחמש חטאות מתות','What is the source for the five sin offerings that die?')
c('c11a','16a:11','מנין לחמש חטאות מתות תלמוד לומר ממפריסי הפרסה טמא','A baraita derives the five sin offerings that die from ממפריסי הפרסה טמא.')
c('c11b','16a:11','חמש חטאות מתות הילכתא גמירי לה','The death of the five sin offerings is received as halakhic tradition.')
c('c11c','16a:11','אלא כי אתא קרא לתמורת אשם','The verse is proposed instead for the substitute of a guilt offering.','rejected',unc=['Rejected by 16a:12–13.'])
a('a11','16a:11','תניא נמי הכי','Unnamed baraita','quoted_authority',['c11a'])
p('p11a','16a:11',None,'c11a',['Unnamed baraita'],'q11');p('p11c','16a:11','אלא כי אתא קרא לתמורת אשם','c11c',['Anonymous dialectic'],status='Proposed interpretation then rejected; not a maintained named position')
e('e11a','16a:11','תניא נמי הכי','c11a','c10c','support');e('e11b','16a:11','חמש חטאות מתות הילכתא גמירי לה','c11b','c11a','objection');e('e11c','16a:11','אלא כי אתא קרא לתמורת אשם','c11c','c11b','answer')
u('u12','16a:12',None,'Anonymous dialectic','objection using received rule','composite')
c('c12a','16a:12','תמורת אשם נמי הילכתא היא','The treatment of a guilt-offering substitute is likewise known from tradition.')
c('c12b','16a:12','כל שבחטאת מתה באשם רועה','Where a sin offering dies, the corresponding guilt offering grazes.')
a('a12','16a:12',T['16a:12'],None,'anonymous',['u12','c12a','c12b']);p('p12','16a:12',None,'c12b',['Received anonymous rule'])
e('e12a','16a:12',None,'c12a','c11c','objection');e('e12b','16a:12','כל שבחטאת מתה באשם רועה','c12b','c12a','support')
u('u13','16a:13',None,'Anonymous dialectic','restored interpretation with complementary functions','composite')
c('c13a','16a:13','אלא לעולם חמש חטאות מתות ואצטריך קרא ואצטריך הילכתא','The verse concerns the five sin offerings after all; both verse and tradition are needed.','reconciled')
c('c13b','16a:13','דאי מקרא הוה אמינא לרעייה','From the verse alone one might have inferred grazing.','hypothetical')
c('c13c','16a:13','קמ"ל הילכתא למיתה','The tradition teaches death rather than grazing.')
c('c13d','16a:13','ואי מהילכתא הוה אמינא היכא דעבד איקרי ואכל מהני חמש חטאות איסורא איכא לאו ליכא','From tradition alone one might think eating these offerings is prohibited without a negative commandment.','hypothetical',conds=['If one happened to eat one of these five sin offerings'])
c('c13e','16a:13','קמשמע לן דאיכא לאו','The verse establishes a negative commandment against eating them.')
a('a13','16a:13',T['16a:13'],None,'anonymous',['u13','c13a','c13b','c13c','c13d','c13e'])
for k in ['a','c','e']:p('p13'+k,'16a:13',None,'c13'+k,['Anonymous dialectic'],status='Local resolution followed by alternative explanation at 16a:14')
e('e13a','16a:13','אלא לעולם חמש חטאות מתות','c13a','c11c','correction');e('e13b','16a:13','ואצטריך קרא ואצטריך הילכתא','c13a','c12a','answer');e('e13c','16a:13','קמ"ל הילכתא למיתה','c13c','c13b','correction');e('e13d','16a:13','קמשמע לן דאיכא לאו','c13e','c13d','correction')
u('u14','16a:14',None,'Anonymous alternative explanation','alternative linkage of two expressions')
c('c14','16a:14',None,'Alternatively, the verse links what is derived from מעלי גרה to what is derived from מפריסי הפרסה: as the latter dies, so does the former.',unc=['Implicit referents are reconstructed from 16a:10–13: substitute of disqualified offerings and five sin offerings.'])
a('a14','16a:14','ואיבעית אימא',None,'anonymous',['u14','c14']);p('p14','16a:14',None,'c14',['Anonymous alternative explanation'],status='Alternative local explanation, not attributed by name')
e('e14a','16a:14',None,'c14','c10a','support');e('e14b','16a:14','ואיבעית אימא','c14','c13a','distinction',explicit='editorial_reconstruction')
u('u15','16a:15',None,'Anonymous Mishnah','transaction heading continuing onto 16b:1')
u('uB1a','16b:1','ולדותיהן פטורין ולדי ולדותיהן חייבין','Anonymous first tanna','first generation rules','composite')
u('uB1b','16b:1','העמיד ולדותיהן תחת אמותיהן ולדי ולדות פטורין וולדי וולדי וולדות חייבים','Anonymous first tanna','replacement rule','composite')
u('uB1c','16b:1','רשב"ג אומר אפילו עד עשרה פטורים שאחריותן לעובד כוכבים','Rabban Shimon ben Gamliel','extended exemption and rationale','composite')
c('cB1a','16b:1','ולדותיהן פטורין','Offspring of iron sheep received from a gentile are exempt from firstborn obligations.',conds=['מקבל צאן ברזל מן העובד כוכבים'],extra=[('16a:15',None)],unc=['Generational referent disputed at 16b:9–17a:3; preserve surface wording rather than resolve by fiat.'])
c('cB1b','16b:1','ולדי ולדותיהן חייבין','Offspring of their offspring are obligated in the Mishnah’s surface wording.',conds=['מקבל צאן ברזל מן העובד כוכבים'],extra=[('16a:15',None)],unc=['Generational counting is the subject of the following Rav Huna/Rav Yehuda discussion.'])
c('cB1c','16b:1','העמיד ולדותיהן תחת אמותיהן ולדי ולדות פטורין','When offspring replace their mothers in the arrangement, offspring of offspring are exempt.',conds=['העמיד ולדותיהן תחת אמותיהן'])
c('cB1d','16b:1','וולדי וולדי וולדות חייבים','In that replacement case the next generation is obligated.',conds=['העמיד ולדותיהן תחת אמותיהן'])
c('cB1e','16b:1','אפילו עד עשרה פטורים','Rabban Shimon ben Gamliel exempts even up to ten generations.',unc=['Rav Huna at 17a:1 applies this to the replacement case; distinguish that interpretation from surface Mishnah.'])
c('cB1f','16b:1','שאחריותן לעובד כוכבים','The extended exemption is explained by the gentile’s continuing financial responsibility/interest.',unc=['אחריות preserved as a legal relation; not resolved into a broader ownership theory.'])
a('a15','16a:15','מתני׳','Anonymous Mishnah','collective',['u15','cB1a','cB1b'])
a('aB1t','16b:1','ולדותיהן פטורין','Anonymous first tanna','position_holder',['cB1a','cB1b','cB1c','cB1d'])
a('aB1g','16b:1','רשב"ג','Rabban Shimon ben Gamliel','position_holder',['cB1e','cB1f'])
for k in ['a','b','c','d']:p('pB1'+k,'16b:1',None,'cB1'+k,['Anonymous first tanna'],extra=[('16a:15',None)] if k in ['a','b'] else None)
for k in ['e','f']:p('pB1'+k,'16b:1',None,'cB1'+k,['Rabban Shimon ben Gamliel'])
e('eB1','16b:1','שאחריותן לעובד כוכבים','cB1f','cB1e','support')
u('uB2','16b:2',None,'Anonymous Mishnah','species divergence rule and exception','composite')
c('cB2a','16b:2','רחל שילדה מין עז ועז שילדה מין רחל פטורה מן הבכורה','A ewe producing goat-kind or a goat producing sheep-kind is exempt from firstborn obligations.',conds=['רחל שילדה מין עז','or עז שילדה מין רחל'])
c('cB2b','16b:2','ואם יש בו מקצת סימנין חייב','If it has some maternal signs, firstborn obligation applies.',conds=['מקצת סימנין'],unc=['Maternal referent is contextual interpretation; the sentence itself says only some signs.'])
a('aB2','16b:2',T['16b:2'],'Anonymous Mishnah','collective',['uB2','cB2a','cB2b'])
for k in ['a','b']:p('pB2'+k,'16b:2',None,'cB2'+k,['Anonymous Mishnah'])
e('eB2','16b:2','ואם יש בו מקצת סימנין חייב','cB2b','cB2a','qualification')
u('uB3','16b:3',None,'Anonymous Gemara','inference put under examination')
c('cB3','16b:3','דכיון דלא נקט מרא זוזי ברשותא דמרא קיימא','The initial inference is that until the owner receives his money the animals remain in his domain.','challenged')
qu('qB3','16b:3','למימרא דכיון דלא נקט מרא זוזי ברשותא דמרא קיימא','Does the Mishnah imply that until paid the owner retains the animals in his domain?')
a('aB3','16b:3','למימרא',None,'anonymous',['uB3','cB3','qB3']);p('pB3','16b:3',None,'cB3',['Anonymous dialectic'],'qB3',status='Initial challenged inference; Rava later explains exemption through gentile recourse')
u('uB4','16b:4',None,'Anonymous dialectic quoting a teaching','contradiction','composite')
c('cB4a','16b:4','אין מקבלין צאן ברזל מישראל מפני שהוא רבית','One may not receive iron sheep from an Israelite because the arrangement constitutes interest.')
c('cB4b','16b:4','אלמא ברשותא דמקבל קיימא','That interest prohibition implies the animals are in the recipient’s domain.',scope='Dialectical inference against 16b:3')
qu('qB4','16b:4',None,'How can the owner-domain inference coexist with the prohibition as interest implying recipient domain?')
a('aB4','16b:4','ורמינהו',None,'anonymous',['uB4','cB4b','qB4']);a('aB4t','16b:4','אין מקבלין צאן ברזל מישראל','Unnamed cited teaching','quoted_authority',['cB4a'])
p('pB4','16b:4',None,'cB4a',['Unnamed cited teaching'])
e('eB4a','16b:4',None,'qB4','cB3','objection');e('eB4b','16b:4','אלמא ברשותא דמקבל קיימא','cB4a','cB4b','support')
u('uB5','16b:5',None,'Abaye','proposed allocation of cases')
c('cB5','16b:5','לא קשיא הא דקביל עליה אונסא וזולא והא דלא קביל עליה אונסא וזולא','Abaye distinguishes a case with accepted accident/depreciation risk from one without it.','challenged',unc=['Actor and mapping are elliptical. Context suggests the owner accepts risk in the exempt case; record the ellipsis rather than calling this explicit.'])
a('aB5','16b:5','אביי','Abaye','speaker',['uB5','cB5']);p('pB5','16b:5',None,'cB5',['Abaye'],'qB4',status='Proposed reconciliation challenged by Rava at 16b:6–7 and replaced at 16b:8')
e('eB5','16b:5','לא קשיא','cB5','qB4','answer')
u('uB6','16b:6',None,'Rava addressing Abaye','two objections','composite')
qu('qB6a','16b:6','דקביל עליה אונסא וזולא צאן ברזל קרית ליה','If accident/depreciation risk was accepted, is this properly called iron sheep?')
qu('qB6b','16b:6','ועוד מאי פסקא','What warrants assigning the two teachings to these different cases?')
a('aB6','16b:6','רבא','Rava','speaker',['uB6','qB6a','qB6b'])
e('eB6a','16b:6','דקביל עליה אונסא וזולא צאן ברזל קרית ליה','qB6a','cB5','objection');e('eB6b','16b:6','ועוד מאי פסקא','qB6b','cB5','objection')
u('uB7','16b:7',None,'Rava continuing from 16b:6','third objection from omitted internal distinction','composite')
c('cB7a','16b:7','אבל מקבלין צאן ברזל מן העובד כוכבים','The cited teaching’s latter clause permits receiving iron sheep from a gentile.')
c('cB7b','16b:7','בד"א דלא קביל עליה אונסא וזולא אבל קביל עליה אונסא וזולא שפיר דמי','Under Abaye’s distinction the Israelite case itself should permit the arrangement when the relevant risk is accepted.','hypothetical',unc=['Counterfactual wording used as objection, not an independent maintained ruling; risk-bearing actor implicit.'])
qu('qB7','16b:7',None,'Why distinguish gentile from Israelite instead of distinguishing acceptance of risk within the Israelite case?')
a('aB7','16b:7','ועוד','Rava','speaker',['uB7','qB7','cB7b'],unc=['Inherited from אמר ליה רבא at 16b:6.']);a('aB7t','16b:7','אדתני סיפא','Unnamed cited teaching','quoted_authority',['cB7a'])
p('pB7','16b:7','אבל מקבלין צאן ברזל מן העובד כוכבים','cB7a',['Unnamed cited teaching'])
e('eB7','16b:7',None,'qB7','cB5','objection')
u('uB8','16b:8',None,'Rava','replacement resolution with recourse rationale','composite')
c('cB8a','16b:8','אידי ואידי דלא קביל עליה אונסא וזולא','Both teachings concern a case without the relevant acceptance of accident/depreciation risk.','reconciled',unc=['The unexpressed risk-bearing actor is not named; interpretive contrast follows 16b:5–7.'])
c('cB8b','16b:8','דאילו אתי עובד כוכבים בעי זוזי ולא יהיב ליה תפיס לה לבהמה','If the gentile demands money and is not paid, he can seize the animal.',conds=['Gentile demands payment and recipient does not pay'])
c('cB8c','16b:8','ואי לא משכח לה לבהמה תפיס ולדות דידה','If he cannot find the animal, the gentile can seize her offspring.',conds=['Animal unavailable'])
c('cB8d','16b:8','והרי יד עובד כוכבים באמצע','This recourse leaves a gentile interest in the animals.')
c('cB8e','16b:8','וכל יד עובד כוכבים באמצע פטורה מן הבכורה','Any intervening gentile interest exempts from firstborn obligations.')
a('aB8','16b:8','רבא','Rava','speaker',['uB8','cB8a','cB8b','cB8c','cB8d','cB8e'])
for k in ['a','b','c','d','e']:p('pB8'+k,'16b:8',None,'cB8'+k,['Rava'],'qB4',status='Local replacement resolution')
e('eB8a','16b:8','אלא אמר רבא','cB8a','cB5','correction');e('eB8b','16b:8',None,'cB8e','qB4','answer');e('eB8c','16b:8','והרי יד עובד כוכבים באמצע','cB8c','cB8d','support');e('eB8d','16b:8','וכל יד עובד כוכבים באמצע פטורה מן הבכורה','cB8d','cB1a','support')
u('uB9a','16b:9','העמיד ולדותיהן תחת אמותיהן ולדי ולדות פטורים:','Quoted Mishnah lemma','topic heading')
u('uB9h','16b:9','א"ר הונא ולדות פטורין וולדי ולדותיהן חייבין','Rav Huna','generational interpretation','composite')
u('uB9j','16b:9','ורב יהודה אמר ולדי ולדות נמי פטורין וולדי ולדי ולדות חייבין','Rav Yehuda','alternative generational interpretation','composite')
c('cB9h1','16b:9','ולדות פטורין','Rav Huna exempts ולדות.',scope='Interpretation of the Mishnah’s iron-sheep generation counting',unc=['Do not infer the lemma’s replacement condition governs this entire dispute: 16b:10 tests the non-replacement case.'])
c('cB9h2','16b:9','וולדי ולדותיהן חייבין','Rav Huna obligates וולדי ולדותיהן.',scope='Generational counting in the iron-sheep arrangement')
c('cB9j1','16b:9','ולדי ולדות נמי פטורין','Rav Yehuda also exempts ולדי ולדות.',scope='Generational counting in the iron-sheep arrangement')
c('cB9j2','16b:9','וולדי ולדי ולדות חייבין','Rav Yehuda obligates וולדי ולדי ולדות.',scope='Generational counting in the iron-sheep arrangement')
a('aB9h','16b:9','ר הונא','Rav Huna','position_holder',['uB9h','cB9h1','cB9h2'],unc=['Surface is א"ר הונא; identify as Rav Huna from continuation רב הונא, not Rav himself.'])
a('aB9j','16b:9','רב יהודה','Rav Yehuda','position_holder',['uB9j','cB9j1','cB9j2'])
for k,h in [('h1','Rav Huna'),('h2','Rav Huna'),('j1','Rav Yehuda'),('j2','Rav Yehuda')]:p('pB9'+k,'16b:9',None,'cB9'+k,[h],status='Named interpretation tested through 17a:3; both versions preserved')
e('eB9','16b:9','ורב יהודה אמר ולדי ולדות נמי פטורין','cB9j1','cB9h2','distinction')
u('uB10','16b:10',None,'Anonymous dialectic','objection from replacement qualification','composite')
c('cB10a','16b:10','טעמא דהעמיד הא לא העמיד לא','The challenger infers offspring-of-offspring are exempt only when replacements were appointed, not otherwise.','challenged')
qu('qB10','16b:10',None,'Does the Mishnah’s replacement condition refute Rav Yehuda’s exemption without replacement?')
a('aB10','16b:10','תנן',None,'anonymous',['uB10','cB10a','qB10'])
p('pB10','16b:10',None,'cB10a',['Anonymous challenger'],status='Proposed restrictive inference answered at 16b:11–12')
e('eB10','16b:10','תיובתא דרב יהודה','qB10','cB9j1','objection')
u('uB11','16b:11',None,'Anonymous reconstructed reply for Rav Yehuda','reply beginning','composite')
c('cB11a','16b:11','הוא הדין אע"ג דלא העמיד','Rav Yehuda can answer that the same exemption applies even without appointing replacements.','reconciled')
c('cB11b','16b:11','והא קמ"ל אפילו העמיד נמי','The Mishnah teaches that the exemption applies even after appointing replacements.')
a('aB11','16b:11','אמר לך רב יהודה','Rav Yehuda','position_holder',['cB11a','cB11b'],unc=['אמר לך is a reconstructed defense by the dialectic, not necessarily an independently transmitted direct utterance.'])
for k in ['a','b']:p('pB11'+k,'16b:11',None,'cB11'+k,['Rav Yehuda'],'qB10',status='Reconstructed defense introduced אמר לך')
e('eB11','16b:11',None,'cB11a','qB10','answer')
u('uB12','16b:12',None,'Continuation of reconstructed reply for Rav Yehuda','rationale and generation outcomes','composite')
c('cB12a','16b:12','דאורחיה דעובד כוכבים למיתפס בנה','It is the gentile’s practice to seize her offspring.',unc=['Pronoun referent not explicitly repeated; surface formulation preserved.'])
c('cB12b','16b:12','והוי כמי דלא העמיד','The replacement arrangement is consequently treated like one without replacement.')
c('cB12c','16b:12','ולדי ולדות פטורין','Offspring-of-offspring are exempt in that reconstruction.')
c('cB12d','16b:12','וולדי ולדי ולדות חייבין','The next generation is obligated in that reconstruction.')
a('aB12','16b:12',T['16b:12'],'Rav Yehuda','position_holder',['cB12a','cB12b','cB12c','cB12d'],unc=['Inherited reconstructed defense from 16b:11.'])
for k in ['a','b','c','d']:p('pB12'+k,'16b:12',None,'cB12'+k,['Rav Yehuda'],'qB10',status='Continuation of reconstructed defense')
e('eB12a','16b:12','דאורחיה דעובד כוכבים למיתפס בנה','cB12a','cB11b','support');e('eB12b','16b:12','והוי כמי דלא העמיד','cB12b','cB11b','answer')
u('uB13','16b:13',None,'Anonymous dialectic quoting Rabban Shimon ben Gamliel','comparative challenge beginning, completed 17a:1','composite')
c('cB13a','16b:13',"רבן שמעון בן גמליאל אומר אפי' עד עשרה דורות פטורין שאחריותן לעובד כוכבים",'Rabban Shimon ben Gamliel exempts even ten generations because of the gentile’s continuing interest.',unc=['Parallel quoted occurrence of 16b:1 preserved, not counted as a new unique topic.'])
c('cB13b','16b:13','בשלמא לרב יהודה דאמר נחית תנא קמא לדרי','Rav Yehuda’s reading makes the first tanna address generations and therefore fits Rabban Shimon ben Gamliel’s even-ten-generations response.',extra=[('17a:1','היינו דאמר ליה רבן שמעון בן גמליאל אפילו עד עשרה דורות פטורין')])
a('aB13g','16b:13','רבן שמעון בן גמליאל','Rabban Shimon ben Gamliel','quoted_authority',['cB13a']);a('aB13j','16b:13','רב יהודה','Rav Yehuda','quoted_authority',['cB13b'],unc=['The anonymous argument characterizes his reading; not his direct speech.'])
p('pB13','16b:13',None,'cB13a',['Rabban Shimon ben Gamliel'])
qu('qR1','17a:1','אלא לרב הונא דאמר לא נחית תנא קמא לדרי מאי אפילו עד עשרה דורות','On Rav Huna’s reading, where the first tanna does not descend through generations, what does even up to ten generations mean?',extra=[('16b:13','בשלמא לרב יהודה דאמר נחית תנא קמא לדרי')])
e('eB13','16b:13','בשלמא לרב יהודה דאמר נחית תנא קמא לדרי','cB13b','cB9j1','support')
u('uR1','17a:1',None,'Anonymous dialectic and reconstructed Rav Huna reply','challenge and answer','composite')
c('cR1','17a:1','אמר לך רב הונא רבן שמעון בן גמליאל אהעמיד קאי דנחית לדרי','Rav Huna can answer that Rabban Shimon ben Gamliel addresses the replacement clause, where generations are indeed distinguished.','reconciled')
a('aR1','17a:1','אמר לך רב הונא','Rav Huna','position_holder',['cR1'],unc=['Reconstructed reply, not unmarked direct speech.'])
p('pR1','17a:1',None,'cR1',['Rav Huna'],'qR1',status='Local defense of Rav Huna’s reading')
e('eR1a','17a:1','אלא לרב הונא דאמר לא נחית תנא קמא לדרי מאי אפילו עד עשרה דורות','qR1','cB9h2','objection');e('eR1b','17a:1','אמר לך רב הונא','cR1','qR1','answer')
u('uR2','17a:2',None,'Anonymous dialectic and reconstructed Rav Yehuda reply','baraita challenge and proposed wording','composite')
c('cR2a','17a:2','המקבל צאן ברזל מן העובד כוכבים ולדות פטורין וולדי ולדות לא','The first cited version exempts offspring but not offspring-of-offspring.')
qu('qR2','17a:2','תיובתא דרב יהודה','Does this first baraita wording refute Rav Yehuda?')
c('cR2b','17a:2','אמר לך רב יהודה אימא הן וולדותיהן','Rav Yehuda can read the teaching as they and their offspring.','reconciled',unc=['Proposed wording preserved; antecedents beyond the local dispute not certain.'])
a('aR2','17a:2','אמר לך רב יהודה','Rav Yehuda','position_holder',['cR2b']);p('pR2','17a:2',None,'cR2b',['Rav Yehuda'],'qR2',status='Reconstructed defense in first version')
e('eR2a','17a:2','תיובתא דרב יהודה','qR2','cB9j1','objection');e('eR2b','17a:2','אימא הן וולדותיהן','cR2b','qR2','answer')
u('uR3','17a:3',None,'Anonymous alternative version and reconstructed Rav Huna reply','alternative baraita wording and defense','composite')
c('cR3a','17a:3','איכא דאמרי הן וולדותיהן פטורין','The alternative version quotes they and their offspring are exempt.')
qu('qR3','17a:3','תיובתא דרב הונא','Does the alternative wording refute Rav Huna?')
c('cR3b','17a:3','אמר לך רב הונא אימא הן וולדות פטור וולדי ולדות חייב','Rav Huna can read: they and offspring are exempt, offspring-of-offspring obligated.','reconciled')
a('aR3','17a:3','אמר לך רב הונא','Rav Huna','position_holder',['cR3b']);p('pR3','17a:3',None,'cR3b',['Rav Huna'],'qR3',status='Reconstructed defense in alternative version; neither named view declared finally refuted')
e('eR3a','17a:3','תיובתא דרב הונא','qR3','cB9h2','objection');e('eR3b','17a:3','אימא הן וולדות פטור וולדי ולדות חייב','cR3b','qR3','answer');e('eR3c','17a:3','איכא דאמרי','cR3a','cR2a','distinction')
# Reconciliation adds repeated quoted propositions and anonymous turns without collapsing occurrences.
c('cB9lemma','16b:9','העמיד ולדותיהן תחת אמותיהן ולדי ולדות פטורים','The quoted Mishnah lemma exempts offspring-of-offspring when offspring replace their mothers.',conds=['העמיד ולדותיהן תחת אמותיהן'])
a('aB9lemma','16b:9','העמיד ולדותיהן תחת אמותיהן ולדי ולדות פטורים','Anonymous first tanna','quoted_authority',['uB9a','cB9lemma'])
e('eB9quote','16b:9','העמיד ולדותיהן תחת אמותיהן ולדי ולדות פטורים','cB9lemma','cB1c','quotation')
c('cB10quote','16b:10','תנן העמיד ולדות תחת אמותיהן ולדי ולדות פטורין','The cited Mishnah exempts offspring-of-offspring when offspring replace their mothers.',conds=['העמיד ולדות תחת אמותיהן'])
a('aB10quote','16b:10','תנן','Anonymous first tanna','quoted_authority',['cB10quote'])
e('eB10quote','16b:10','תנן העמיד ולדות תחת אמותיהן ולדי ולדות פטורין','cB10quote','cB1c','quotation')
e('eB13quote','16b:13',"רבן שמעון בן גמליאל אומר אפי' עד עשרה דורות פטורין",'cB13a','cB1e','quotation')
a('a10anon','16a:10','האי מיבעי ליה לחמש חטאות מתות ההוא (ויקרא יא, ד) ממפריסי הפרסה טמא נפקא',None,'anonymous',['u10b','u10c','c10b','c10c'])
a('a11anon','16a:11','חמש חטאות מתות הילכתא גמירי לה אלא כי אתא קרא לתמורת אשם',None,'anonymous',['u11b','u11c','c11b','c11c'])
e('eB3','16b:3','למימרא דכיון דלא נקט מרא זוזי ברשותא דמרא קיימא','cB1a','cB3','support')
zero={('16a:9','questions'):'Continuation of Abaye’s answer; no fresh interrogative beyond context question 16a:7.',('16a:12','questions'):'Assertive objection using a received rule, not an explicit interrogative; no invented question record.',('16a:13','questions'):'Complementary rationale contains counterfactual assertions, not a new explicit question.',('16a:14','questions'):'Alternative explanation with no explicit question.',('16a:15','questions'):'Mishnah transaction heading; no question.',('16a:15','edges'):'Heading starts a new structure group. Cross-page legal condition is retained as claim/position evidence; no separate relation wholly evidenced in this fragment.',('16b:1','questions'):'Mishnah rulings and rationale; no question.',('16b:2','questions'):'Mishnah rule and exception; no question.',('16b:5','questions'):'Abaye’s answer proposes case distinction; no new question.',('16b:6','claims'):'Two rhetorical challenges recorded as questions; no separately asserted atomic proposition extracted.',('16b:6','positions'):'Rava objects here; objections are not converted to a positive maintained legal position.',('16b:8','questions'):'Rava supplies replacement resolution; no new explicit question.',('16b:9','questions'):'Two named legal interpretations; no explicit interrogative.',('16b:11','questions'):'Reconstructed reply to 16b:10 without new question.',('16b:12','questions'):'Continuation of reconstructed reply without new question.'}
recon={
'16a:9':'Checked inherited Abaye attribution, category-name clause, redemption requirement and impossibility against 16a:6–8.',
'16a:10':'Checked baraita proof, challenge over verse allocation, answer, and Rav Nahman as reporter versus Rabbah bar Avuha in left context.',
'16a:11':'Checked second baraita, received-tradition objection and rejected guilt-substitute proposal separately.',
'16a:12':'Checked assertion of tradition and general sin/guilt correspondence; no named speaker invented.',
'16a:13':'Checked restored referent and both counterfactual branches: death versus grazing, prohibition versus negative commandment.',
'16a:14':'Checked alternative explanation, linked expressions and inherited referents; no named alternatives assigned.',
'16a:15':'Checked source markup and cross-page condition linking to 16b:1; heading not treated as complete standalone ruling.',
'16b:1':'Checked baseline two generations, replacement two generations, Rabban Shimon ben Gamliel’s extension and rationale; later counting disputes preserved.',
'16b:2':'Checked both species directions and partial-sign exception; later 17a species discussion scanned but outside core extraction credit.',
'16b:3':'Checked initial inference and challenged status against 16b:4–8.',
'16b:4':'Checked quoted interest prohibition separately from ownership inference and contradiction.',
'16b:5':'Checked risk distinction, implicit actor and subsequent objections; Abaye answer not called final resolution.',
'16b:6':'Checked two distinct rhetorical objections and Rava attribution; no hypothetical positive legal position fabricated.',
'16b:7':'Checked inherited Rava speech, quoted latter clause, counterfactual internal distinction and question.',
'16b:8':'Checked replacement risk allocation, conditional seizure of animal, fallback offspring seizure, intervening interest and exemption rule.',
'16b:9':'Checked repeated lemma, disputed counting, Rav Huna versus Rav Yehuda (neither Rav), and separate exempt/obligated generations.',
'16b:10':'Checked repeated replacement clause and restrictive inference; objection provisional and answered next.',
'16b:11':'Checked אמר לך reconstructed status and both no-replacement and even-replacement limbs.',
'16b:12':'Checked habitual seizure, equivalence to non-replacement and separate generation rulings; pronoun uncertainty preserved.',
'16b:13':'Checked repeated Rabban Shimon ben Gamliel teaching, Rav Yehuda fit and continuation question at 17a:1; read both versions through 17a:3.'}
coverage=[]
for r in core:
 for layer in job['required_layers']:
  rr=[v['id'] for v in R if (v['layer']==layer or layer=='reconciliation') and any(vv['segment_id']==SID[r] for vv in v['evidence'])]
  why=recon[r] if layer=='reconciliation' else (f'Manual source-only {layer} pass over Bekhorot {r}; source-grounded records listed.' if rr else zero[(r,layer)])
  coverage.append(dict(segment_id=SID[r],layer=layer,extraction_state='completed',extraction_result='records_found' if rr else 'none_found_after_pass',record_ids=rr,rationale=why))
proposal=dict(schema_version='2.0.0-production',tractate='Bekhorot',owner='detached_source_reader_authorized024',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['protocol_sha256'],schema_sha256=job['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/bek_next20_reader_capacity',model_id=None),records=R,coverage=coverage,open_tails=[x['id'] for x in R if x['layer']=='structure' and x['content']['boundary']!='closed'])
import jsonschema
jsonschema.Draft202012Validator(schema).validate(proposal)
by={x['id']:x for x in R};assert len(by)==len(R)
refBySid={v:k for k,v in SID.items()}
for x in R:
 for z in x['evidence']:assert T[refBySid[z['segment_id']]][z['start_char']:z['end_char']]==z['quote']
 for target in x['links']:assert target in by
 if x['layer']=='positions':
  assert by[x['content']['claim_id']]['layer']=='claims'
  if x['content']['question_id']:assert by[x['content']['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  allowed=['structure'] if x['content']['relation']=='continuation' else ['claims','utterances','questions','positions']
  for z in ['source_id','target_id']:assert by[x['content'][z]]['layer'] in allowed
for r in core:
 intervals=sorted((z['start_char'],z['end_char']) for x in R if x['layer']=='structure' and x['content']['primary'] for z in x['evidence'] if z['segment_id']==SID[r]);assert intervals==[(0,len(T[r]))]
for cell in coverage:
 for rid in cell['record_ids']:
  x=by[rid];assert x['layer']==cell['layer'] or cell['layer']=='reconciliation';assert any(z['segment_id']==cell['segment_id'] for z in x['evidence'])
 assert cell['record_ids'] or cell['rationale']
assert len(coverage)==160 and len({(x['segment_id'],x['layer']) for x in coverage})==160
assert set(proposal['open_tails'])=={x['id'] for x in R if x['layer']=='structure' and x['content']['boundary']!='closed'}
scanned=[f'{(i+2)//2}{"a" if i%2==0 else "b"}:{j+1}' for i in range(28,33) for j in range(len(doc['text'][i]))]
accounting=dict(scope=job['scope'],core_count=20,coverage_cells=160,tractate_nonempty_denominator=job['source']['denominator'],source_credit=20,review_status='Independent AI source-only reading; not human scholarly certification, production acceptance, or ML eligibility',ml_eligible=False,source=dict(path=str(src),sha256=job['source']['sha256'],versionTitle=doc['versionTitle'],versionSource=doc['versionSource'],license=doc['license'],versionNotes=doc['versionNotes']),core=job['core_segments'],context_annotated=[dict(ref='Bekhorot '+r,segment_id=SID[r],text_sha256=hashlib.sha256(T[r].encode()).hexdigest(),credit=0) for r in context],context_scanned=[dict(ref='Bekhorot '+r,credit=0,annotated=r in context) for r in scanned if r not in core],context_note='Retrieval displayed entire 15a,15b,16a,16b,17a. All exposure inventoried; substantive graph context uses 16a:6–8 and 17a:1–3. Remaining scanned context has no extraction completion or additional credit. No claimed new credit for prior-context overlap.',context_identifiers='Detached context IDs are local placeholders mapped by reference and exact text hash. No canonical context inventory inspected.',boundary_note='open_tails lists every nonclosed primary segment structure including internal continuation fragments and context, per common graph rules. It does not mean every such boundary is an unresolved sugya.',uncertainties=['Risk-bearing actor in 16b:5/8 grammatically implicit; no external commentary consulted.','Generational pronouns and first-tanna counting disputed; surface expressions and two variants through 17a:3 preserved.','אמר לך defenses are reconstructed replies, not direct historical utterances.','Alternative derivation at 16a:14 has implicit antecedents identified locally with uncertainty.','Owner/epoch mark a detached schema-shaped packet, not canonical lane ownership or submit authority.'])
inputs={str(JOB):hashlib.sha256(JOB.read_bytes()).hexdigest(),str(src):hashlib.sha256(raw).hexdigest()}
for name in ['GRAPH_RULES_20261202.json','INDEPENDENT_REVIEW_PROMPT.md','PROTOCOL.md','schema.json']:inputs[str(common/name)]=hashlib.sha256((common/name).read_bytes()).hexdigest()
attest=dict(agent_id='/root/bek_next20_reader_capacity',model_id=None,authorization='authorized024 via lead message; authority contents not opened',authority_hash_notice='b41a9490769a5960b898bc92b8f9bd01493a52444e1aa3816d6c11fbc6658555',inputs=inputs,exposure='No inherited parent research conversation, producer/comparator labels, prior reviews or packets inspected. Inputs restricted to neutral job, original source, common4. Source codepoint offsets preserved.',all8passes='Independently read source and manually specified structure, utterances, claims, attribution roles, explicit questions, positions, graph relations; source-based reconciliation per core segment.',not_checked=['No producer comparison or adjudication','No canonical checkpoint or production runner inspection','No external commentary','No human certification'],writes='Only new source_reader directory beneath readiness_next20_20261203_01',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
qa=dict(schema_validation=True,source_hash_and_20_text_hashes=True,unicode_evidence_exact=True,primary_core_partitions=True,graph_endpoint_types=True,typed_position_foreign_keys=True,active_dependencies=True,coverage_same_segment_and_layer=True,coverage_cells=160,zero_cells=[dict(ref=refBySid[x['segment_id']],layer=x['layer'],rationale=x['rationale']) for x in coverage if not x['record_ids']],open_tails_exact=True,record_counts=dict(collections.Counter(x['layer'] for x in R)),context_extraction_credit=0,semantic_status='AI provisional independent reading; mechanical checks do not certify scholarly correctness')
def write(name,data):
 pth=OUT/name;assert not pth.exists();pth.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
write('SOURCE_ONLY_READING.json',proposal);write('SOURCE_ACCOUNTING.json',accounting);write('EXPOSURE_AND_INPUTS.json',attest);write('VALIDATION.json',qa)
print(json.dumps(dict(records=len(R),cells=len(coverage),zero_cells=len(qa['zero_cells']),counts=qa['record_counts']),ensure_ascii=False))
