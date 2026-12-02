import json, hashlib, re
from pathlib import Path
BASE=Path(__file__).parent
JOB=BASE.parent/'jobs/bavli_tamid_continuation145.json'
j=json.loads(JOB.read_text('utf-8-sig'))
sha=lambda b:hashlib.sha256(b).hexdigest()
for x in [j['source'],j['original_source_schema'],*j['common_documents']]:
 assert sha(Path(x['path']).read_bytes())==x['sha256'],x['path']
src=json.loads(Path(j['source']['path']).read_text('utf-8-sig'))
texts={f'Tamid {p//2+1}{"ab"[p%2]}:{s+1}':t for p,a in enumerate(src['text']) for s,t in enumerate(a)}
R=[]
def ev(ref,q=None):
 t=texts[ref];q=t if q is None else q;a=t.index(q)
 return dict(segment_id=ref,start_char=a,end_char=a+len(q),quote=q)
def add(layer,ref,content,q=None,origin='source_paraphrase',unc=(),links=()):
 i=f't145.{layer}.{len(R)+1:04d}'
 R.append(dict(id=i,layer=layer,evidence=[ev(ref,q)],content=content,origin=origin,uncertainty=list(unc),links=list(links)))
 return i
def attr(ref,surface,holder,role='speaker',chain=(),scope='local utterance'):
 return add('attributions',ref,dict(surface=surface,role=role,candidates=[holder],scope=scope,transmission_chain=list(chain)),surface)
def question(ref,q,form,conditions=()):
 return add('questions',ref,dict(formulation=form,question_origin='explicit',conditions=list(conditions),answer_set_status='topic_inventory'),q)
def claim(ref,q,p,holder='anonymous Mishnah voice',conditions=(),mode='asserted',status='asserted locally; no later practical ruling inferred',unc=(),qid=None):
 ci=add('claims',ref,dict(proposition=p,conditions=list(conditions),scope=ref,assertion_mode=mode),q,unc=unc)
 pi=add('positions',ref,dict(holder_candidates=[holder],claim_id=ci,question_id=qid,conditions=list(conditions),local_status=status),q,unc=unc,links=[ci]+([qid] if qid else []))
 return ci
def edge(ref,q,a,b,rel,explicit=True):
 return add('edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),q,origin='source_paraphrase' if explicit else 'editorial_inference',links=[a,b])
titles={
'32b:2':'Alexander and the spring: sensory observation and inference', '32b:3':'Alternative spring narratives and the gift at Eden gate', '32b:4':'Eye and insatiability: question, explanation and demonstration', '32b:5':'Two locations of Gehenna', '32b:6':'Night Torah and peace: two attributed teachings', '32b:7':'Chapter colophon', '32b:8':'Morning blessing and readings', '32b:9':'Three blessings and Sabbath addition', '32b:10':'Incense and limb lotteries; R. Eliezer b. Jacob alternative', '32b:11':'Attendants and garments', '32b:12':'Incense vessels', '33a:1':'Continuation: incense bowl and cover', '33a:2':'Coals and transfer between pans', '33a:3':'Sabbath covering and pesakhter chains', '33a:4':'Three uses of pesakhter', '33a:5':'Magrepha signal', '33a:6':'Three functions of the signal', '33a:7':'Chapter colophon', '33a:8':'Ascent and inner-altar service', '33a:9':'Two western lamps and extinguished-lamp contingency', '33a:10':'Spreading the coals', '33a:11':'Incense handling and safety instruction', '33a:12':'Authorization to burn incense', '33a:13':'Withdrawal and incense service', '33a:14':'Chapter colophon', '33b:1':'High priest entering to prostrate', '33b:2':'Curtain and prostrations; variant wording', '33b:3':'Priests and five vessels on steps', '33b:4':'Blessing and divine name: Temple versus provinces', '33b:5':'Hands of priests and high priest: anonymous voice versus R. Judah', '33b:6':'High priest ascent for offerings', '33b:7':'Limb presentation and optional throwing by others', '33b:8':'Circuit of altar and wine', '33b:9':'Deputy and trumpets', '33b:10':'Libation signals, music and prostrations', '33b:11':'Daily songs and Sabbath interpretation', '33b:12':'Final chapter and tractate colophon'}
colophons={'Tamid 32b:7','Tamid 33a:7','Tamid 33a:14','Tamid 33b:12'}
for ref in j['core_refs']:
 boundary='open_left' if ref in ['Tamid 32b:2','Tamid 33a:1','Tamid 33b:2'] else 'open_right' if ref in ['Tamid 32b:12','Tamid 33a:12'] else 'closed'
 add('structure',ref,dict(title=titles[ref[6:]],primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
 if ref not in colophons:
  voice='anonymous narrative/redaction with embedded speakers' if ref in ['Tamid 32b:2','Tamid 32b:3','Tamid 32b:4'] else 'anonymous Mishnah narrative with embedded speech' if ref>'Tamid 32b:7' else 'anonymous teaching frame with attributed voices'
  add('utterances',ref,dict(textual_voice=voice,discourse_role=titles[ref[6:]],composition='composite'))
  if ref not in ['Tamid 32b:2','Tamid 32b:3','Tamid 32b:4','Tamid 32b:5','Tamid 32b:6']:
   add('attributions',ref,dict(surface='unmarked Mishnah narration',role='anonymous',candidates=['anonymous Mishnah voice'],scope='narrative clauses excluding explicitly embedded speech',transmission_chain=[]),origin='editorial_inference')
r='Tamid 32b:2'
a=claim(r,'בהדי דמחוורי להו נפל בהו ריחא','The salted fish acquired a scent as he washed them.','anonymous narrator')
b=claim(r,'אמר ש"מ האי עינא מגן עדן אתי','Alexander infers that this spring comes from Eden.','Alexander of Macedon',status='character inference within narrative; not independent geographical verification')
edge(r,'אמר ש"מ האי עינא מגן עדן אתי',a,b,'support')
attr(r,'אמר','Alexander of Macedon',scope='identity inherited from 32b:1; conclusion about spring')
r='Tamid 32b:3'
a=claim(r,'איכא דאמרי שקל מהנהו מיא טרא באפיה','One version says he took the water and washed his face.','anonymous first version',status='alternative narrative; not selected over second')
b=claim(r,'איכא דאמרי אידלי כוליה עד דמטא לפתחא דגן עדן','Another version says he ascended all the way to Eden gate.','anonymous second version',status='alternative narrative; no choice made locally')
edge(r,'איכא דאמרי',b,a,'distinction')
q=question(r,'פתחו לי בבא','Alexander requests that the gate be opened.')
c=claim(r,"אמרו ליה (תהלים קיח, כ) זה השער לה' וגו'",'Unidentified gate respondents answer by citing Psalms 118:20.','anonymous gate respondents',qid=q,status='scriptural response in narrative; ellipsis retained')
edge(r,"זה השער לה'",c,q,'answer')
attr(r,'אמרו ליה','unidentified gate respondents',role='anonymous')
claim(r,'אנא נמי מלכא אנא מיחשב חשיבנא','Alexander asserts his royal importance.','Alexander of Macedon')
question(r,'הבו לי מידי','Alexander asks for a gift.')
claim(r,'יהבו ליה גולגלתא חדא','He is given one object called גולגלתא, explained in the next segment as an eye.','anonymous narrator',unc=['Do not silently normalize גולגלתא to skull; subsequent explanation concerns the eye.'])
claim(r,'אתייה תקליה לכוליה דהבא וכספא דידיה בהדיה לא הוה מתקליה','All his gold and silver fail to balance the gift.','anonymous narrator')
r='Tamid 32b:4'
q=question(r,'מאי האי','What is the nature of this gift?')
c=claim(r,'גולגלתא לעינא דבישרא ודמא דלא קא שבע','The sages identify it as the eye of flesh and blood that is never satiated.','sages addressed by Alexander',qid=q)
edge(r,'אמרי גולגלתא לעינא דבישרא ודמא דלא קא שבע',c,q,'answer')
attr(r,'לרבנן','sages addressed by Alexander',role='collective')
q2=question(r,'ממאי דהכי הוא','How is this explanation established?')
d=claim(r,'שקלי קלילי עפרא וכסייה לאלתר תקלא','A little dust covering it immediately allows it to be balanced.','anonymous narrator',qid=q2)
edge(r,'שקלי קלילי עפרא וכסייה לאלתר תקלא',d,q2,'answer')
edge(r,'שקלי קלילי עפרא וכסייה לאלתר תקלא',d,c,'support')
e=claim(r,'דכתיב (משלי כז כ) שאול ואבדון לא תשבענה וגו\'','Proverbs 27:20 is cited as support; the printed quotation is abbreviated.','anonymous textual citation')
edge(r,'דכתיב (משלי כז כ) שאול ואבדון לא תשבענה וגו\'',e,c,'support')
r='Tamid 32b:5'
attr(r,'תנא דבי אליהו','school of Elijah',role='transmitter',chain=['school of Elijah'],scope='first Gehenna location only')
attr(r,'וי"א','anonymous others',role='anonymous',scope='second Gehenna location')
a=claim(r,'גיהנם למעלה מן הרקיע','Gehenna is above the firmament.','school of Elijah',status='first transmitted view; no local adjudication')
b=claim(r,'וי"א לאחורי הרי חשך','Others place Gehenna behind the mountains of darkness.','anonymous others',status='unresolved alternative')
edge(r,'וי"א לאחורי הרי חשך',b,a,'distinction')
r='Tamid 32b:6'
attr(r,'תנא רבי חייא','Rabbi Hiyya',role='transmitter',chain=['Rabbi Hiyya'],scope='night Torah teaching; not subsequent R. Eleazar teaching')
a=claim(r,'כל העוסק בתורה בלילה שכינה כנגדו','Anyone occupied with Torah at night has the Divine Presence opposite him.','teaching recited by Rabbi Hiyya',conditions=['engaging in Torah at night'])
b=claim(r,"שנאמר (איכה ב יט) קומי רוני בלילה לראש אשמורות שפכי כמים לבך נכח פני ה' (וגו')",'Lamentations 2:19 is cited in support of the night Torah teaching.','teaching recited by Rabbi Hiyya')
edge(r,'שנאמר (איכה ב יט)',b,a,'support')
attr(r,'אמר ר"א בן עזריה','Rabbi Eleazar ben Azariah')
c=claim(r,'תלמידי חכמים מרבים שלום בעולם','Torah scholars increase peace in the world.','Rabbi Eleazar ben Azariah')
d=claim(r,"שנאמר (ישעיהו נד, יג) וכל בניך לימודי ה' ורב שלום בניך",'Isaiah 54:13 is cited in support of the peace teaching.','Rabbi Eleazar ben Azariah')
edge(r,'שנאמר (ישעיהו נד, יג)',d,c,'support')

# Ritual narrative is decomposed into source-anchored propositions, not treated as a dispute inventory.
spec={
'32b:8': [('הממונה ברכו ברכה אחת והם ברכו','The supervisor instructs one blessing, which they recite.'),('קראו עשרת הדברות שמע והיה אם שמוע ויאמר','They read the Ten Commandments and the three listed Shema passages.')],
'32b:9':[('ברכו את העם שלש ברכות אמת ויציב ועבודה וברכת כהנים','They bless with the three listed blessings: Emet ve-yatziv, service, and priestly blessing.'),('ובשבת מוסיפין ברכה אחת למשמר היוצא','An additional blessing is made for the outgoing watch on Sabbath.',['Sabbath'])],
'32b:10':[('אמר להם חדשים לקטרת בואו והפיסו זכה מי שזכה','New participants in incense are called to a lottery, which selects a winner.'),('אמר להם חדשים עם ישנים בואו והפיסו מי מעלה אברים מן הכבש למזבח','New and old participants are called to draw for bringing limbs from ramp to altar.')],
'32b:11':[('מסרום לחזנים היו מפשיטין אותם את בגדיהם','They are handed to attendants who remove their garments.'),('ולא היו מניחין עליהם אלא מכנסים בלבד','Only trousers are left on them.'),('וחלונות היו שם וכתוב עליהם תשמיש הכלים','There are compartments bearing the intended use of the garments.')],
'32b:12':[('מי שזכה בקטרת הי\' נוטל את הכף','The incense winner takes the spoon.'),('והכף דומה לתרקב גדול של זהב מחזקת שלשה קבין','The golden spoon resembles a large tarkav and holds three kav.'),('והבזך היה בתוכו','The bowl is inside the spoon.')],
'33a:1':[('מלא וגדוש קטרת','The bowl is filled and heaped with incense.'),('וכסוי היה לו','It has a cover.'),('וכמין מטוטלת היה עליו מלמעלן','It has something resembling a מטוטלת above it.')],
'33a:2':[('מי שזכה במחתה נטל מחתת הכסף ועלה לראש המזבח','The fire-pan winner takes the silver pan to the altar top.'),('ופנה את הגחלים הילך וחתה מן המאוכלות הפנימיות','He moves coals aside and scoops the consumed inner coals.'),('ירד ועירן לתוך של זהב','He descends and pours them into the gold pan.'),('נתפזר ממנה כקב גחלים והיה מכבדן לאמה','About a kav of coals spills and is swept into the channel.')],
'33a:3':[('ובשבת כופין עליהם פסכתר','On Sabbath a pesakhter is inverted over the spilled coals.',['Sabbath']),('ופסכתר הייתה כלי גדול מחזקת לתך','The pesakhter is a large vessel holding a letekh.'),('ושתי שרשרות היו בה אחת שהוא מושך בה ויורד','One of its two chains serves for pulling it down.'),('ואחת שהוא אוחז בה מלמעלן בשביל שלא תתגלגל','The other is held above so that it does not roll.')],
'33a:4':[('כופין אותה על גבי גחלים','The vessel covers coals.'),('ועל השרץ בשבת','It covers a creeping animal on Sabbath.',['Sabbath']),('ומורידין בה את הדשן מעל גבי המזבח','It is used to lower ashes from the altar.')],
'33a:5':[('הגיעו בין האולם ולמזבח נטל אחד את המגרפה וזרקה בין האולם ולמזבח','When they reach between porch and altar, one throws the magrepha there.'),('אין אדם שומע קול חברו בירושלים מקול המגרפה','Its sound prevents people in Jerusalem hearing one another.')],
'33a:6':[('כהן שהוא שומע את קולה יודע שאחיו הכוהנים נכנסים להשתחוות והוא רץ ובא','A priest hearing it knows the priests enter to prostrate and runs to join them.'),('ובן לוי שהוא שומע את קולה יודע שאחיו הלויים נכנסין לדבר בשיר והוא רץ ובא','A Levite hearing it knows the Levites enter for song and runs to join them.'),('וראש המעמד היה מעמיד את הטמאים בשערי המזרח','The head of the maamad stations the impure at the eastern gates.')],
'33a:8':[('החלו</strong></big> עולים במעלות האולם','They begin ascending the porch steps.'),('מי שזכו בדישון מזבח הפנימי והמנורה היו מקדימים לפניהם','Those assigned inner-altar and menorah clearing go ahead.'),('מי שזכה בדישון מזבח הפנימי נכנס ונטל את הטני והשתחוה ויצא','The inner-altar winner enters, takes the teni, prostrates and leaves.')],
'33a:9':[('מי שזכה בדישון המנורה נכנס ומצא שתי נרות מערביים דולקין מדשן את המזרחי','If he finds the two western lamps burning, the menorah winner clears the eastern one.',['two western lamps found burning']),('ומניח את המערבי דולק שממנו היה מדליק את המנורה של בין הערבים','He leaves the western lamp burning, from which he lights the afternoon menorah.',['western lamp burning']),('מצאו שכבה מדשנו ומדליקו ממזבח העולה','If he finds it extinguished, he clears it and relights from the burnt-offering altar.',['western lamp found extinguished']),('נטל את הכוז ממעלה שניה והשתחוה ויצא','He takes the kuz from the second step, prostrates and leaves.')],
'33a:10':[('מי שזכה במחתה צבר את הגחלים על גבי המזבח','The fire-pan winner heaps the coals upon the altar.'),('ורדדן בשולי המחתה והשתחוה ויצא','He spreads them using the pan bottom, prostrates and leaves.')],
'33a:11':[('מי שזכה בקטרת היה נוטל את הבזך מתוך הכף ונותנו לאוהבו או לקרובו','The incense winner takes the bowl from the spoon and gives it to a friend or relative.'),('נתפזר ממנו לתוכו נותנו לו בחפניו','Incense spilled from it into the spoon is given into his cupped hands.',['incense spilled into spoon']),('ומלמדים אותו הוי זהיר שמא תתחיל מפניך שלא תכוה','They warn him not to begin near himself lest he be burned.')],
'33a:12':[('התחיל מרדדן ויוצא','He begins spreading it and withdraws.'),('לא היה המקטיר מקטיר עד שהממונה אומר לו הקטר','The incense officiant does not burn until the supervisor says to burn.'),('ואם היה כ"ג הממונה אומר לו אישי כהן גדול הקטר','For a high priest the supervisor uses the honorific instruction: My lord high priest, burn.',['officiant is high priest'])],
'33a:13':[('פרשו העם והקטיר והשתחוה ויצא','The people withdraw; he burns incense, prostrates and leaves.')],
'33b:1':[('שכ"ג נכנס להשתחות שלשה אוחזין בו אחד בימינו ואחד בשמאלו ואחד באבנים טובות','When the high priest enters to prostrate, three hold him: at right, at left, and by the precious stones.',['high priest entering to prostrate'])],
'33b:2':[('וכיון ששמע הממונה קול רגליו של כ"ג שהוא יוצא הגביה לו את הפרוכת','When the supervisor hears the high priest leaving, he raises the curtain.'),('נכנס (יוצא) והשתחוה ויצא','The text then says נכנס (יוצא), prostrated and left; the parenthetical alternative is preserved.'),('נכנסו אחיו הכהנים השתחוו ויצאו','His fellow priests enter, prostrate and leave.')],
'33b:3':[('באו ועמדו על מעלות האולם עמדו הראשונים לדרום אחיהם הכהנים','They stand on the porch steps, the first group south of their fellow priests.'),('וחמשה כלים בידם הטני ביד אחד והכוז ביד אחד והמחתה ביד אחד והבזך ביד אחד וכף וכסויו ביד אחד','They hold five vessel assignments: teni, kuz, pan, bowl, and spoon with cover.')],
'33b:4':[('וברכו את העם ברכה אחת','They bless the people with one blessing.'),('אלא שבמדינה אומרים אותה שלש ברכות ובמקדש ברכה אחת','Outside the Temple it is recited as three blessings; in the Temple as one.'),('במקדש היו אומרים את השם ככתבו ובמדינה בכנויו','In the Temple the Name is pronounced as written; outside, by its substitute.')],
'33b:5':[('במדינה הכהנים נושאים את ידיהם כנגד כתפיהם ובמקדש על גבי ראשיהן','Outside the Temple priests raise hands to shoulder level; in the Temple above their heads.')],
'33b:6':[('בזמן שכ"ג רוצה להקטיר היה עולה בכבש והסגן בימינו','When the high priest wishes to offer, he ascends the ramp with the deputy on his right.',['high priest wishes to offer']),('הגיע למחצית הכבש אחז הסגן בימינו והעלהו','At halfway the deputy takes his right hand and brings him up.')],
'33b:7':[('והושיט לו הראשון הראש והרגל וסמך עליהן וזרקן','The first passes head and leg; he leans on them and throws them.'),('הושיט השני לראשון שתי הידים נותנן לכהן גדול וסמך עליהן וזרקן','The second passes the forelegs through the first to the high priest, who leans and throws.'),('נשמט השני והלך לו','The second withdraws.'),('וכך היו מושיטין לו שאר כל האברין והוא סומך עליהן וזורקן','The remaining limbs are similarly passed; he leans on and throws them.'),('ובזמן שהוא רוצה הוא סומך ואחרים זורקין','If he wishes, he leans while others throw.',['high priest so wishes'])],
'33b:8':[('נתנו לו יין לנסך','They give him wine for libation.')],
'33b:9':[('הסגן עומד על הקרן והסודרים בידו','The deputy stands on the corner with cloths in his hands.'),('שני כהנים עומדין על שלחן החלבים ושתי חצוצרות בידם','Two priests stand on the fats table holding two trumpets.'),('תקעו והריעו ותקעו','They sound tekiya, terua, tekiya.')],
'33b:10':[('באו ועמדו אצל בן ארזא אחד מימינו ואחד משמאלו','They stand to Ben Arza’s right and left.'),('שחה לנסך והניף הסגן בסודרים','When he bends to pour, the deputy waves the cloths.',['officiant bends for libation']),('והקיש בן ארזא בצלצל ודברו הלוים בשיר','Ben Arza strikes the cymbal and the Levites sing.'),('הגיעו לפרק תקעו והשתחוו העם','At a section boundary they blow and the people prostrate.'),('על כל פרק תקיעה ועל כל תקיעה השתחויה','Every section has a trumpet blast and each blast a prostration.'),('זהו סדר התמיד לעבודת בית אלהינו','The narrator identifies the foregoing as the order of the daily service.')]
}
saved={}
for key,items in spec.items():
 ref='Tamid '+key
 for row in items:
  q,p,*cond=row;conditions=cond[0] if cond else []
  unc=[]
  if key=='33b:2' and q.startswith('נכנס'):unc=['Parenthetical יוצא conflicts with נכנס; identity and exact action sequence left unresolved.']
  if key=='32b:11':unc=['Antecedent of מסרום not explicitly identified within this sentence.']
  if key=='33a:12' and q.startswith('התחיל'):unc=['Subject of spreading/withdrawal not explicitly named here; avoid importing a commentator’s resolution.']
  saved[(key,q)]=claim(ref,q,p,conditions=conditions,mode='conditional' if conditions else 'asserted',unc=unc)
r='Tamid 32b:10'
attr(r,'ר"א בן יעקב אומר','Rabbi Eliezer ben Jacob',role='position_holder')
a=claim(r,'ר"א בן יעקב אומר המעלה אברים לכבש הוא מעלה אותן ע"ג המזבח','R. Eliezer b. Jacob says the one who brings limbs to the ramp brings them onto the altar.','Rabbi Eliezer ben Jacob',status='alternative to separate lottery assignment; no ruling given')
b=saved[('32b:10','אמר להם חדשים עם ישנים בואו והפיסו מי מעלה אברים מן הכבש למזבח')]
edge(r,'ר"א בן יעקב אומר המעלה אברים לכבש הוא מעלה אותן ע"ג המזבח',a,b,'objection',False)
r='Tamid 33b:5'
a=claim(r,'חוץ מכהן גדול שאין מגביה את ידיו למעלה מן הציץ','The high priest is excepted: his hands do not rise above the frontplate.','anonymous Mishnah voice',conditions=['high priest'],status='anonymous view disputed by R. Judah')
attr(r,"ר' יהודה אומר",'Rabbi Judah',role='position_holder')
b=claim(r,"ר' יהודה אומר אף כהן גדול מגביה את ידיו למעלה מן הציץ",'R. Judah says even the high priest raises his hands above the frontplate.','Rabbi Judah',conditions=['high priest'],status='contrary view; no local adjudication')
edge(r,"ר' יהודה אומר אף כהן גדול מגביה את ידיו למעלה מן הציץ",b,a,'objection',False)
c=claim(r,'שנאמר (ויקרא ט, כב) וישא אהרן את ידיו אל העם ויברכם','R. Judah cites Aaron raising his hands in Leviticus 9:22.','Rabbi Judah')
edge(r,'שנאמר (ויקרא ט, כב) וישא אהרן את ידיו אל העם ויברכם',c,b,'support')
r='Tamid 33b:8'
q=question(r,'מהיכן הוא מתחיל','Where does the altar circuit begin?',conditions=['circling the altar'])
a=claim(r,'מקרן דרומית מזרחית מזרחית צפונית צפונית מערבית מערבית דרומית','The circuit starts southeast, then northeast, northwest, southwest.',qid=q,conditions=['circling the altar'])
edge(r,'מקרן דרומית מזרחית מזרחית צפונית צפונית מערבית מערבית דרומית',a,q,'answer')
r='Tamid 33b:11'
days=[('ביום הראשון','בשני','Sunday','Psalm 24'),('בשני','בשלישי','Monday','Psalm 48'),('בשלישי','ברביעי','Tuesday','Psalm 82'),('ברביעי','בחמישי','Wednesday','Psalm 94'),('בחמישי','בששי','Thursday','Psalm 81'),('בששי','בשבת','Friday','Psalm 93'),('בשבת','מזמור שיר לעתיד','Sabbath','Psalm 92')]
for start,end,day,ps in days:
 t=texts[r];q=t[t.index(start):t.index(end)]
 claim(r,q,f'The Levites sing {ps} on {day}.',conditions=[day])
claim(r,'מזמור שיר לעתיד לבוא ליום שכולו שבת ומנוחה לחיי העולמים','The Sabbath song is interpreted as a song for the future day entirely Sabbath and rest for everlasting life.')
# Embedded speakers and scriptural speakers are not mistaken for narrating authorities.
for ref,q,h in [('Tamid 32b:8','הממונה','supervisor'),('Tamid 32b:10','אמר להם','supervisor inherited from preceding Mishnah'),('Tamid 33a:11','ומלמדים אותו','anonymous instructors'),('Tamid 33a:12','הממונה אומר לו','supervisor')]:attr(ref,q,h)
add('utterances','Tamid 33b:10',dict(textual_voice='anonymous liturgical closing voice',discourse_role='petition for rebuilding',composition='atomic'),'יהי רצון שיבנה במהרה בימינו אמן',origin='literal')
# Explicit continuity and conditioned alternative links; not every narrative succession is argument.
edge('Tamid 33a:1','מלא וגדוש קטרת',saved[('33a:1','מלא וגדוש קטרת')],saved[('32b:12','והבזך היה בתוכו')],'continuation')
edge('Tamid 33a:3','ובשבת כופין עליהם פסכתר',saved[('33a:3','ובשבת כופין עליהם פסכתר')],saved[('33a:2','נתפזר ממנה כקב גחלים והיה מכבדן לאמה')],'qualification')
edge('Tamid 33a:9','מצאו שכבה מדשנו ומדליקו ממזבח העולה',saved[('33a:9','מצאו שכבה מדשנו ומדליקו ממזבח העולה')],saved[('33a:9','ומניח את המערבי דולק שממנו היה מדליק את המנורה של בין הערבים')],'distinction')
edge('Tamid 33b:7','ובזמן שהוא רוצה הוא סומך ואחרים זורקין',saved[('33b:7','ובזמן שהוא רוצה הוא סומך ואחרים זורקין')],saved[('33b:7','וכך היו מושיטין לו שאר כל האברין והוא סומך עליהן וזורקן')],'qualification')
coverage=[]
for ref in j['core_refs']:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[x['id'] for x in R if x['layer']==layer and any(e['segment_id']==ref for e in x['evidence'])]
  rationale='Source-based omission pass checked narrative clauses, embedded speech, conditions, alternatives and local continuation; no producer comparison.' if layer=='reconciliation' else 'Recorded source-anchored results of this layer pass.' if ids else 'Colophon/markup only; no substantive record for this layer.' if ref in colophons else 'Full segment and local continuation inspected; no additional explicit '+layer+' record identified. Narrative sequence alone was not converted to an argument edge.'
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'not_applicable' if ref in colophons and layer!='reconciliation' else 'none_found_after_pass',record_ids=ids,rationale=rationale))
reading=dict(schema_version='2.0.0-production',tractate='Tamid',owner='independent_source_only_reader_tamid145',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/reader_tamid145',model_id=None),records=R,coverage=coverage,open_tails=['32b:3 preserves alternative versions without selection.','32b:5 two Gehenna locations unresolved.','32b:10 and 33b:5 preserve competing views without practical ruling.','33b:2 נכנס (יוצא) wording and subject remain uncertain.','33a:12 spreading/withdrawal subject remains unassigned.'])
def write(name,obj):
 p=BASE/name
 assert not p.exists(),name
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
write('reading.json',reading)
context=['Tamid 31b:15']+[f'Tamid 32a:{i}' for i in range(1,15)]+['Tamid 32b:1']
write('exposure.json',dict(artifact_kind='source_only_exposure_record',agent_id='/root/reader_tamid145',fresh_context=True,producer_exposure=False,prior_reader_exposure=False,handoff_read=False,core_refs=j['core_refs'],core_count=37,probability_cores=37,closing_check_cores=7,overlap=7,unique_cores=37,context_only_refs=context,context_fully_reviewed=False,context_note='Read to establish Alexander/elders identity and narrative antecedent; no completed layer coverage claimed for context.',job_sha256=sha(JOB.read_bytes()),job_path=str(JOB.resolve()),bindings=[j['source'],j['original_source_schema'],*j['common_documents']],plan_hash_from_neutral_job=j['frozen_plan']['sha256'],plan_read=False,observed_source_last_segment='Tamid 33b:12',observed_source_page_count=len(src['text']),limits=['AI provisional; not human scholarly certification','No producer comparison, production acceptance, canonical-ID compatibility or ML eligibility claim','Local reference-form segment IDs; no canonical production segment ID claim'],edition_metadata={k:v for k,v in src.items() if k!='text'}))
print('Wrote',len(R),'records and',len(coverage),'coverage rows')
