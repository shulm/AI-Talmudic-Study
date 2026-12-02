import json, hashlib, re
from pathlib import Path
D=Path(__file__).parent
J=D.parent/'jobs/bavli_horayot_next204.json'
j=json.loads(J.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(J)=='b54bee6e71eecb759c94c1b9225bc7d654575afcea91de664df4e2ddfb81da01'
for f in [j['source'],j['original_source_schema'],j['frozen_plan'],*j['common_documents']]:assert sha(f['path'])==f['sha256']
raw=json.loads(Path(j['source']['path']).read_text(encoding='utf-8'))
def txt(ref):
 m=re.fullmatch(r'Horayot (\d+)([ab]):(\d+)',ref);return raw['text'][2*int(m[1])-2+(m[2]=='b')][int(m[3])-1]
records=[]
def ev(r,q=None):
 s=txt(r);q=s if q is None else q;a=s.index(q);return {'segment_id':r,'start_char':a,'end_char':a+len(q),'quote':q}
def add(layer,key,r,q,content,links=[],unc=[],origin='source_paraphrase'):
 id='h204.'+key
 assert id not in [x['id'] for x in records]
 records.append(dict(id=id,layer=layer,evidence=[ev(r,q)],content=content,origin=origin,uncertainty=unc,links=links,supersedes=None));return id
def rr(s):return 'Horayot '+s
# PASS 1: source boundaries; full original-string partitions, including markup.
titles=['Communal sin offering after owners die; rejected Psalm proof','Proposed new-moon-goat proof','New-moon objection and redeemed-generation proof','Living survivors required and attested','Numerous survivors attested','Intentional sin and exceptional instruction','Death in public/court; Rav identifies R. Meir','Rav Yosef proposes R. Shimon','Abaye challenges from Yom Kippur offerings','Rav Yosef distinguishes priestly congregation','Objection: priestly tribe and excess tribes','Rav Aha excludes landless Levi','Tribe count; Ephraim and Manasseh distinction','Banner distinction','Princes distinction','Return to unresolved issue','R. Shimon: five dying sin offerings and public exclusions','Extend public exclusions to remaining two cases','Possible/impossible objection; unified tradition answer','Chapter closing formula']
for r,title in zip(j['core_refs'],titles):
 boundary='closed' if r.endswith('6b:10') or r.endswith('6a:10') else 'open_both'
 add('structure','s'+r.split(' ')[1].replace(':','_'),r,None,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
# PASS 2: utterance turns manually delimited from the source. Anonymous framing is not a named holder.
turns={
'6a:5':[('אמר רב פפא','מנא ליה','Rav Pappa','rule'),('מנא ליה',None,'anonymous dialectic','question and rejected proposed proof')],
'6a:6':[('אלא דוקיא',None,'anonymous dialectic','proposed proof for Rav Pappa')],
'6a:7':[('מי דמי','אלא טעמא','anonymous dialectic','objection'),('אלא טעמא',None,'anonymous dialectic','replacement proof')],
'6a:8':[('מי דמי','אין הכי נמי','anonymous dialectic','objection and question'),('אין הכי נמי',None,'anonymous dialectic','scriptural answer')],
'6a:9':[('ודלמא','הכתיב','anonymous dialectic','objection'),('הכתיב',None,'anonymous dialectic','scriptural answer')],
'6a:10':[('והא מזידין','הוראת שעה','anonymous dialectic','objection'),('הוראת שעה',None,'anonymous dialectic','answer and corroboration')],
'6a:11':[('ת"ר','מאן תנא','anonymous cited baraita','rulings'),('מאן תנא','אמר רב חסדא','anonymous dialectic','identification question'),('אמר רב חסדא',None,'Rav via Rav Yirmeya, R. Zeira, Rav Hisda','identification and explanation')],
'6a:12':[('מתקיף',None,'Rav Yosef','alternative identification objection')],
'6a:13':[('א"ל אביי','דתניא','Abaye','objection'),('דתניא',None,'baraita: R. Yehuda, R. Eliezer and R. Shimon','contrasting offerings rulings')],
'6a:14':[('א"ל',None,'Rav Yosef','distinction')],
'6b:1':[('אלא',None,'anonymous dialectic','reductio')],
'6b:2':[('אלא',None,'Rav Aha bar Yaakov','replacement explanation')],
'6b:3':[('א"כ','אמר אביי','anonymous dialectic','objection'),('אמר אביי','אמר רבא','Abaye','answer'),('אמר רבא',None,'Rava','qualification objection')],
'6b:4':[('ולא','כנחלתן','anonymous dialectic','objection'),('כנחלתן',None,'anonymous dialectic','distinction')],
'6b:5':[('והא','ההוא','anonymous dialectic','objection'),('ההוא',None,'anonymous dialectic with cited baraita','distinction and support')],
'6b:6':[('מאי',None,'anonymous dialectic','return question')],
'6b:7':[('ת"ש',None,'R. Shimon in cited baraita','five cases and public exclusions')],
'6b:8':[('שנתכפרו',None,'continuing R. Shimon baraita','proposed extension and inference')],
'6b:9':[('וכי','ר"ש','anonymous dialectic','objection'),('ר"ש',None,'anonymous dialectic','tradition answer')],
'6b:10':[('<br>',None,'editorial closing voice','chapter conclusion')]}
for ref,ts in turns.items():
 r=rr(ref);s=txt(r)
 for n,(start,end,voice,role) in enumerate(ts):
  a=s.index(start);b=s.index(end,a+len(start)) if end else len(s)
  add('utterances',f'u{ref.replace(":","_")}_{n}',r,s[a:b],dict(textual_voice=voice,discourse_role=role,composition='composite' if 'and' in role or 'cases' in role or 'rulings' in role else 'atomic'))
# PASS 3: independently articulated atomic claims. Each row: key, ref, literal evidence, proposition, mode, holder, conditions, local status.
C=[
('c1','6a:5','כי גמירי חטאת שמתו בעליה במיתה הני מילי ביחיד אבל לא בצבור','The received death rule for a sin offering whose owner died applies to an individual, not a public offering.','asserted','Rav Pappa',[],'maintained local rule'),
('c2','6a:5','לפי שאין מיתה בצבור','A community does not die for this rule.','asserted','Rav Pappa',[],'reason'),
('c3','6a:5','אילימא מדכתי\' (תהלים מה, יז) תחת אבותיך יהיו בניך','The verse about sons replacing fathers might ground Rav Pappa’s distinction.','rejected','anonymous dialectic',[],'proposed proof rejected immediately'),
('c4','6a:5','אי הכי אפילו ביחיד נמי','That verse would equally apply to an individual.','asserted','anonymous dialectic',['if the Psalm is the proof'],'objection defeating proposed proof'),
('c5','6a:6','דאמר רחמנא מייתי מתרומת הלשכה','The new-moon goat comes from the chamber contribution.','asserted','anonymous dialectic',[],'premise of subsequently challenged proof'),
('c6','6a:6','והא מייתי להו מישראל','Some Israelites who contributed have died.','hypothetical','anonymous dialectic',[],'premise challenged as not certain in next segment'),
('c7','6a:6','אלא שמע מינה חטאת שמתו בעליה בצבור קרבה','The new-moon goat would establish that a public sin offering is offered after owners died.','challenged','anonymous dialectic',['accepting the mortality premise'],'proof challenged next'),
('c8','6a:7','שעיר ר"ח דלמא לא מייתו מצבור אבל הכא ודאי מייתו','The new-moon case may have no deaths, unlike the certain deaths in the present case.','asserted','anonymous dialectic',[],'distinction blocks proposed proof'),
('c9','6a:7','ראויה כפרה זו שתכפר על יוצאי מצרים מדכתיב אשר פדית','The atonement in the verse extends to those who left Egypt.','asserted','anonymous dialectic',[],'replacement proof later qualified'),
('c10','6a:8','מגו דמכפרה אחיים מכפרה נמי אמתים','Atonement for the dead operates together with atonement for the living.','asserted','anonymous dialectic',['living recipients present'],'qualification of proof'),
('c11','6a:8','אין הכי נמי דכתיב (עזרא ג, יב) ורבים מהכהנים והלוים וראשי האבות וגו\'','There were living survivors in the restoration case, as evidenced from Ezra.','asserted','anonymous dialectic',[],'answer'),
('c12','6a:9','ודלמא מועטין הוו ולא רבים הוו','The survivors may have been few rather than numerous.','hypothetical','anonymous dialectic',[],'objection answered by next quotation'),
('c13','6a:9','הכתיב (עזרא ג, יג) (ולא הכירו בקול) [ואין העם מכירים קול] תרועת השמחה לקול בכי העם [וגו\'] והקול נשמע עד למרחוק','The intermingled audible weeping and rejoicing supplies evidence against the few-survivors objection.','asserted','anonymous dialectic',[],'scriptural response; no computed population ratio'),
('c14','6a:10','והא מזידין הוו','The historical offenders acted intentionally.','asserted','anonymous dialectic',[],'objection to ordinary sin-offering explanation'),
('c15','6a:10','הוראת שעה היתה','The offering followed an exceptional instruction for that occasion.','asserted','anonymous dialectic',[],'local resolution, not a general rule'),
('c16','6a:10','אילים תשעים וששה כבשים שבעים ושבעה כנגד מי אלא הוראת שעה היתה','The otherwise unexplained ninety-six rams and seventy-seven lambs support the exceptional-instruction explanation.','asserted','anonymous dialectic',[],'corroboration'),
('c17','6a:11','מת אחד מן הצבור חייבין','The offering remains obligatory if one member of the public dies.','conditional','baraita',['one public member died'],'cited ruling'),
('c18','6a:11','אחד מבית דין פטורין','They are exempt if a court member dies.','conditional','baraita',['one court member died'],'cited ruling'),
('c19','6a:11','רבי מאיר היא דאמר ב"ד מביאים ולא צבור','Rav identifies the baraita with R. Meir, who makes the court, not the public, bring the offering.','asserted','Rav',[],'identification challenged by Rav Yosef’s alternative'),
('c20','6a:11','דהא קאים כוליה בית דין','The whole court remains alive when a public member dies.','asserted','Rav',['public member died'],'explanation under R. Meir identification'),
('c21','6a:11','דהויא לה חטאת שמת אחד מן השותפין ומשום הכי פטורין','A court member’s death makes it a partners’ sin offering with a dead partner, explaining exemption.','conditional','Rav',['court member died'],'explanation under R. Meir identification'),
('c22','6a:12','ונוקמה כרבי שמעון דאמר בית דין עם הצבור','R. Shimon, who requires the court together with the public, is proposed as an alternative author.','hypothetical','Rav Yosef',[],'proposed alternative; challenged by Abaye'),
('c23','6a:12','מת אחד מן הצבור חייבין דאין צבור מתים','Under the proposed R. Shimon reading, public death does not exempt because a community does not die.','conditional','Rav Yosef',['R. Shimon identification'],'support for proposed alternative'),
('c24','6a:12','מת אחד מבית דין פטורין כדאמרינן דחטאת שותפין היא','Under that proposal a court member’s death exempts because it is a partners’ offering.','challenged','Rav Yosef',['R. Shimon identification'],'challenged assumption about R. Shimon'),
('c25','6a:13','שמעינן ליה לר"ש דאמר חטאת שותפין אינה מתה','Abaye says R. Shimon holds a partners’ sin offering does not die.','asserted','Abaye',[],'proof challenged by priestly distinction'),
('c26','6a:13','פר ושעיר של יום הכפורים שאבדו והפריש אחרים תחתיהם ימותו כולן דברי רבי יהודה','R. Yehuda rules that the Yom Kippur bull and goat are left to die after loss and designation of replacements.','conditional','Rabbi Yehuda',['lost offerings','replacements designated'],'cited position'),
('c27','6a:13','ר"א ור"ש אומר ירעו','R. Eliezer and R. Shimon rule that these offerings graze.','conditional','R. Eliezer;R. Shimon',['lost Yom Kippur offerings','replacements designated'],'contrasting cited position'),
('c28','6a:13','לפי שאין חטאת צבור מתה','A public sin offering does not die.','asserted','R. Eliezer;R. Shimon',[],'baraita reason; scope debated'),
('c29','6a:14','שאני כהנים דאיקרו קהל','Priests differ because they are called a congregation.','asserted','Rav Yosef',[],'distinction challenged immediately'),
('c30','6b:1','נייתו פר בהוראה','If priests constitute a congregation, they should bring a bull for erroneous ruling.','hypothetical','anonymous dialectic',['Rav Yosef’s priestly-congregation distinction'],'reductio consequence'),
('c31','6b:1','טפי להו שבטים','That consequence would produce too many tribes.','asserted','anonymous dialectic',['priests counted as separate offering congregation'],'objection'),
('c32','6b:2','שבטו של לוי לא איקרו קהל','The tribe of Levi is not called a congregation in the relevant sense.','asserted','Rav Aha bar Yaakov',[],'replacement answer'),
('c33','6b:2','כל שיש לו אחוזה איקרי קהל','A tribe with a landholding is termed a congregation.','conditional','Rav Aha bar Yaakov',['has landholding'],'scriptural criterion'),
('c34','6b:2','וכל שאין לו אחוזה לא איקרי קהל','A tribe without a landholding is not termed a congregation.','conditional','Rav Aha bar Yaakov',['has no landholding'],'scriptural criterion'),
('c35','6b:3','חסרי להו י"ב שבטים','Excluding Levi appears to leave fewer than twelve tribes.','hypothetical','anonymous dialectic',['Levi excluded'],'objection'),
('c36','6b:3','אפרים ומנשה כראובן ושמעון יהיו לי','Abaye adduces Ephraim and Manasseh’s equivalence to Reuben and Simeon to answer the count objection.','asserted','Abaye',[],'answer subsequently qualified by Rava'),
('c37','6b:3','לנחלה הוקשו ולא לדבר אחר','The equivalence applies to inheritance, not other matters.','asserted','Rava',[],'qualification; further objections distinguished'),
('c38','6b:4','והא חלוקין בדגלים','Ephraim and Manasseh are separate in the banners.','asserted','anonymous dialectic',[],'counterexample'),
('c39','6b:4','כנחלתן כך חנייתן כדי לחלק כבוד לדגלים','Their encampment follows their inheritance to honor the banners.','asserted','anonymous dialectic',[],'distinguishes counterexample'),
('c40','6b:5','והא חלוקים בנשיאים','They also have separate princes.','asserted','anonymous dialectic',[],'counterexample'),
('c41','6b:5','ההוא לחלוק כבוד לנשיאים','That separation honors the princes.','asserted','anonymous dialectic',[],'distinguishes counterexample'),
('c42','6b:5','שלמה עשה ז\' ימי חנוכה','Solomon held seven days of dedication.','asserted','cited baraita',[],'comparative premise'),
('c43','6b:5','משה לעשות שנים עשר ימי חנוכה כדי לחלוק כבוד לנשיאים','Moses held twelve dedication days to honor the princes.','asserted','cited baraita',[],'support for honor distinction'),
('c44','6b:7','חמש חטאות מתות','Five classes of sin offerings die.','asserted','R. Shimon',[],'cited received rule'),
('c45','6b:7','ולד חטאת ותמורת חטאת וחטאת שמתו בעליה וחטאת שנתכפרו בעליה וחטאת שעברה שנתה','The five classes are offspring, substitution, dead owners, owners otherwise atoned, and over-age sin offerings.','asserted','R. Shimon',[],'enumeration of rule domain'),
('c46','6b:7','ואי אתה יכול לומר ולד חטאת בצבור שאין צבור מפרישין נקבה','The offspring class cannot apply publicly because the public designates no female sin offering.','asserted','R. Shimon',[],'public exclusion with reason'),
('c47','6b:7','ואי אתה יכול לומר תמורת חטאת בצבור שאין תמורה בצבור','The substitution class cannot apply publicly because there is no public substitution.','asserted','R. Shimon',[],'public exclusion with reason'),
('c48','6b:7','ואי אתה יכול לומר חטאת שמתו בעליה בצבור שאין צבור מתים','The dead-owners class cannot apply publicly because a community does not die.','asserted','R. Shimon',[],'public exclusion with reason'),
('c49','6b:8','שנתכפרו בעליה ושעברה שנתה לא שמענו','The otherwise-atoned and over-age public cases have not been heard explicitly.','asserted','continuing R. Shimon baraita',[],'states gap before inference'),
('c50','6b:8','יכול ימותו','Those two public cases might be left to die.','rejected','continuing R. Shimon baraita',[],'suggestion rejected by inference'),
('c51','6b:8','ילמוד סתום מן המפורש','The unspecified cases should be learned from the explicit ones.','asserted','continuing R. Shimon baraita',[],'inference method challenged next'),
('c52','6b:8','אף שנתכפרו בעליה ושעברה שנתה ביחיד דברים אמורים ולא בצבור','The otherwise-atoned and over-age death rules likewise apply individually, not publicly.','asserted','continuing R. Shimon baraita',[],'inferred public exclusion defended next'),
('c53','6b:9','ר"ש בחד מקום גמיר','R. Shimon received the rules together in one setting.','asserted','anonymous dialectic',[],'answer to possible-from-impossible objection')]
for key,ref,q,prop,mode,holder,conds,status in C:
 add('claims',key,rr(ref),q,dict(proposition=prop,conditions=conds,scope=rr(ref)+' local discussion',assertion_mode=mode))
# PASS 4: named transmission and attribution, with anonymous alternatives retained.
for key,ref,q,prop,mode,holder,conds,status in C:
 role='anonymous' if 'anonymous' in holder or 'baraita' in holder else 'position_holder'
 if holder=='Rav':role='speaker'
 add('attributions','a'+key,rr(ref),q,dict(surface=holder,role=role,candidates=[] if role=='anonymous' else holder.split(';'),scope='h204.'+key,transmission_chain=['Rav Hisda','R. Zeira','Rav Yirmeya','Rav'] if holder=='Rav' else []),links=['h204.'+key],unc=['Holder is inherited from the ongoing cited baraita.'] if holder=='continuing R. Shimon baraita' else [])
for n,name in enumerate(['רב חסדא','רבי זירא','רב ירמיה']):
 add('attributions','trans'+str(n),rr('6a:11'),name,dict(surface=name,role='transmitter',candidates=[name],scope='Rav’s identification of the baraita',transmission_chain=['רב חסדא','רבי זירא','רב ירמיה','רב']),links=['h204.c19'])
add('attributions','ameir',rr('6a:11'),'רבי מאיר היא דאמר ב"ד מביאים ולא צבור',dict(surface='רבי מאיר',role='position_holder',candidates=['Rabbi Meir'],scope='Court brings, public does not',transmission_chain=[]),links=['h204.c19'])
add('attributions','ashimon',rr('6a:12'),'כרבי שמעון דאמר בית דין עם הצבור',dict(surface='רבי שמעון',role='position_holder',candidates=['Rabbi Shimon'],scope='Court together with public brings',transmission_chain=[]),links=['h204.c22'])
# PASS 5: questions, including objections; answer-set status is inventory, not certification.
Q=[('q1','6a:5','מנא ליה לרב פפא הא','What is Rav Pappa’s source?',[]),('q2','6a:5','אי הכי אפילו ביחיד נמי','Would the Psalm not apply to an individual too?',[]),('q3','6a:6','והנך דפיישי היכי מייתו','How can the surviving contributors bring the new-moon goat?',['some contributors died']),('q4','6a:7','מי דמי שעיר ר"ח דלמא לא מייתו מצבור אבל הכא ודאי מייתו','Are possible deaths comparable to certain deaths?',[]),('q5','6a:8','אלא הכא מי הוו חיים','Were any of the original offenders still alive here?',[]),('q6','6a:9','ודלמא מועטין הוו ולא רבים הוו','Could the survivors have been few?',[]),('q7','6a:10','והא מזידין הוו','How could intentional offenders bring these sin offerings?',[]),('q8','6a:10','אילים תשעים וששה כבשים שבעים ושבעה כנגד מי','What accounts for these numbers of rams and lambs?',[]),('q9','6a:11','מאן תנא','Who is the baraita’s author?',[]),('q10','6a:12','ונוקמה כרבי שמעון','Why not identify it with R. Shimon?',[]),('q11','6b:1','אלא מעתה נייתו פר בהוראה','Should priests therefore bring their own instruction-error bull?',['priests are a congregation']),('q12','6b:3','א"כ חסרי להו י"ב שבטים','Would there then be fewer than twelve tribes?',['Levi excluded']),('q13','6b:3','והא כתיב על שם אחיהם יקראו בנחלתם','Does the verse not confine Ephraim and Manasseh’s equivalence to inheritance?',[]),('q14','6b:4','ולא והא חלוקין בדגלים','Does their separate banner arrangement not contradict that restriction?',[]),('q15','6b:5','והא חלוקים בנשיאים','Does their separate princely representation not contradict it?',[]),('q16','6b:5','ומה ראה משה לעשות שנים עשר ימי חנוכה','Why did Moses hold twelve dedication days?',[]),('q17','6b:6','מאי הוי עלה','What is the outcome of the preceding unresolved matter?',[]),('q18','6b:8','יכול ימותו','Might the remaining two public sin-offering cases die?',[]),('q19','6b:9','וכי דנין אפשר משאי אפש\'','Can possible cases be inferred from impossible cases?',[])]
for key,ref,q,form,cond in Q:
 add('questions',key,rr(ref),q,dict(formulation=form,question_origin='explicit',conditions=cond,answer_set_status='topic_inventory'),unc=['The return question supplies no explicit noun; connection to the partners/public-offering dispute is contextual, not a named final adjudication.'] if key=='q17' else [])
# PASS 6: positions retain local force, including rejected proposals; no enduring opinions inferred from objections.
qmap={**dict.fromkeys(['c3','c5','c7','c9'],'q1'),'c4':'q2','c8':'q4','c11':'q5','c13':'q6','c15':'q7','c16':'q8','c19':'q9','c22':'q10','c30':'q11','c36':'q12','c37':'q13','c39':'q14','c41':'q15','c43':'q16','c44':'q17','c52':'q18','c53':'q19'}
for key,ref,q,prop,mode,holder,conds,status in C:
 qi='h204.'+qmap[key] if key in qmap else None
 holders=['R. Shimon'] if holder=='continuing R. Shimon baraita' else ([] if holder in ['baraita','cited baraita','anonymous dialectic'] else holder.split(';'))
 add('positions','p'+key,rr(ref),q,dict(holder_candidates=holders,claim_id='h204.'+key,question_id=qi,conditions=conds,local_status=status),links=['h204.'+key]+([qi] if qi else []))
# PASS 7: argument relations selected by actual local argument, not proximity of names.
E=[('c4','c3','objection'),('c7','q1','answer'),('c8','c7','objection'),('c9','q1','answer'),('c10','c9','qualification'),('c11','q5','answer'),('c12','c11','objection'),('c13','q6','answer'),('c14','c11','objection'),('c15','q7','answer'),('c16','c15','support'),('c19','q9','answer'),('c20','c17','support'),('c21','c18','support'),('c22','c19','objection'),('c23','c22','support'),('c24','c22','support'),('c25','c24','objection'),('c27','c25','support'),('c28','c27','support'),('c29','c25','objection'),('c31','c29','objection'),('c32','c29','correction'),('c34','c32','support'),('c35','c32','objection'),('c36','q12','answer'),('c37','c36','qualification'),('c38','c37','objection'),('c39','c38','distinction'),('c40','c37','objection'),('c41','c40','distinction'),('c43','c41','support'),('c46','c51','support'),('c47','c51','support'),('c48','c51','support'),('c51','c52','support'),('c52','q18','answer'),('q19','c51','objection'),('c53','q19','answer')]
byid={r['id']:r for r in records}
for n,(s,t,rel) in enumerate(E):
 e=byid['h204.'+s]['evidence'][0]
 add('edges','e'+str(n),e['segment_id'],e['quote'],dict(source_id='h204.'+s,target_id='h204.'+t,relation=rel,explicitness='source_explicit'),links=['h204.'+s,'h204.'+t])
for n,(a,b) in enumerate(zip(j['core_refs'],j['core_refs'][1:])):
 if a in [rr('6a:10'),rr('6b:9')]:continue
 sa='h204.s'+a.split()[1].replace(':','_');sb='h204.s'+b.split()[1].replace(':','_')
 add('edges','cont'+str(n),b,None,dict(source_id=sa,target_id=sb,relation='continuation',explicitness='editorial_reconstruction'),links=[sa,sb],origin='editorial_inference')
# PASS 8: source-based reconciliation notes for every core; separately preserve ambiguities.
notes={
'6a:5':'Checked rejected Psalm derivation is not Rav Pappa’s final source; individual/public distinction retained.',
'6a:6':'Checked chamber-funds premise, proposed contributor deaths, and inference are distinct; inference challenged next.',
'6a:7':'Checked possible-versus-certain deaths objection and replacement redemption proof; no first proof promoted.',
'6a:8':'Checked living/dead joint atonement qualification and actual survivors response.',
'6a:9':'Checked minority objection and verse response; no numerical ratio invented.',
'6a:10':'Checked intentionality objection, exceptional instruction, and independent ram/lamb corroboration.',
'6a:11':'Checked both death rulings, full Rav Hisda→R. Zeira→Rav Yirmeya→Rav chain, R. Meir as holder distinct from Rav.',
'6a:12':'Checked Rav Yosef proposes an identification, not an unconditional ruling; separate public/partner reasoning.',
'6a:13':'Checked Abaye’s attribution and both baraita positions; public-versus-partners proof is locally contested.',
'6a:14':'Checked Rav Yosef’s priests distinction and scriptural anchor; ensuing objection prevents settled status.',
'6b:1':'Checked instruction-offering consequence and excessive tribe count.',
'6b:2':'Checked Rav Aha bar Yaakov’s replacement and positive/negative landholding criterion.',
'6b:3':'Checked count objection, Abaye’s response, Rava’s limitation; no invented twelve-tribe resolution.',
'6b:4':'Checked banner objection and honor distinction.',
'6b:5':'Checked princes objection, honor distinction, seven/twelve-day comparison, and explicit why-question.',
'6b:6':'Checked return question; referent remains contextually inferred rather than explicitly named.',
'6b:7':'Checked five-case inventory and three separate impossibility reasons; no inference that public can designate female or substitute.',
'6b:8':'Checked unheard cases, rejected death possibility, method and conclusion; inherited R. Shimon voice marked.',
'6b:9':'Checked possible/impossible challenge and common-tradition response; does not itself explicitly name a victorious attribution of earlier baraita.',
'6b:10':'Chapter ending markup and formula only; no legal proposition, holder, question, position, or argument inferred.'}
coverage=[]
for ref in j['core_refs']:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']==ref for e in r['evidence'])]
  rationale=notes[ref.split()[1]] if layer=='reconciliation' else ('Direct source pass; records anchored to original source string.' if ids else 'Read full segment in this layer: no '+layer+' record beyond retained source discourse; chapter formula or declarative response does not supply this semantic type.')
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Horayot',owner='independent-reader-horayot204',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/reader_horayot204',model_id=None),records=records,coverage=coverage,open_tails=['6b:6 return-question referent is contextually reconstructed; 6b:7–9 establishes the public exclusion argument, but does not expressly adjudicate the earlier R. Meir/R. Shimon attribution by name.'])
def save(name,v):
 path=D/name
 if path.exists():raise FileExistsError(path)
 path.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('reading.v1.json',p)
save('exposure.json',dict(scope=j['core_refs'],blind=True,exposed_files=[str(J)]+[f['path'] for f in [j['source'],j['original_source_schema'],j['frozen_plan'],*j['common_documents']]],source_context_refs=[rr('6a:'+str(i)) for i in range(1,5)]+[rr('6b:'+str(i)) for i in range(11,15)]+[rr('7a:'+str(i)) for i in range(1,16)],context_core_credit=0,forbidden_exposure=[],failure_log=['Initial source display failed with cp1252 UnicodeEncodeError before Hebrew text output; repeated with PYTHONIOENCODING=utf-8. No source change.'],limits=['Independent provisional AI reading only','No producer comparison, admission, certification, or ML qualification'],source_metadata={k:v for k,v in raw.items() if k!='text'},passes=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']))
save('source_manifest.json',dict(job_sha256=sha(J),inputs=[dict(path=f['path'],sha256=sha(f['path'])) for f in [j['source'],j['original_source_schema'],j['frozen_plan'],*j['common_documents']]],cores=[dict(ref=r,sha256_utf8=hashlib.sha256(txt(r).encode()).hexdigest(),length_codepoints=len(txt(r))) for r in j['core_refs']]))
print('Wrote initial reading',len(records),'records',len(coverage),'coverage cells')
