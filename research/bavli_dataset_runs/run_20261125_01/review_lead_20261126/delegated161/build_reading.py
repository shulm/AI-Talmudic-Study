import json, hashlib, pathlib, datetime
BASE=pathlib.Path(__file__).parent
JOB=BASE.parent/'jobs/bavli_tamid_census161.json'
job=json.loads(JOB.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
deps=[job['source'],job['original_source_schema']]+job['common_documents']
for d in deps: assert sha(d['path'])==d['sha256'],d['path']
src=json.loads(pathlib.Path(job['source']['path']).read_text(encoding='utf8'))
schema=json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text(encoding='utf-8-sig'))
def raw(ref):
 page,n=ref.replace('Tamid ','').split(':'); p=(int(page[:-1])-1)*2+(page[-1]=='b')
 return src['text'][p][int(n)-1]
records=[]; counter={}; index={}; allrefs=[]
def ev(ref,quote=None):
 t=raw(ref); quote=t if quote is None else quote; a=t.index(quote)
 return {'segment_id':'Tamid '+ref,'start_char':a,'end_char':a+len(quote),'quote':quote}
def add(layer,ref,content,quote=None,links=None,unc=None,origin='source_paraphrase',key=None,evidence=None):
 counter[layer]=counter.get(layer,0)+1; rid=f't161.{layer}.{counter[layer]:04}'
 records.append(dict(id=rid,layer=layer,evidence=evidence or [ev(ref,quote)],content=content,origin=origin,uncertainty=unc or [],links=links or []))
 if key:index[key]=rid
 return rid
def unit(ref,title,clauses,boundary='closed',unc=None):
 allrefs.append(ref)
 add('structure',ref,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),key=ref+'.s',unc=unc)
 # Manual clauses: start marker, textual voice, propositions, local mode, conditions, local status.
 text=raw(ref)
 for i,c in enumerate(clauses):
  start,voice,props,*opts=c; mode=opts[0] if len(opts)>0 else 'asserted'; cond=opts[1] if len(opts)>1 else []; status=opts[2] if len(opts)>2 else 'Locally stated; no later practical ruling inferred.'
  a=text.index(start) if start else 0; b=text.index(clauses[i+1][0],a+1) if i+1<len(clauses) else len(text); quote=text[a:b]
  uid=add('utterances',ref,dict(textual_voice=voice,discourse_role=status,composition='composite' if len(props)>1 else 'atomic'),quote,key=f'{ref}.u{i+1}',unc=unc)
  role='anonymous' if voice.startswith('Anonymous') else 'speaker'
  add('attributions',ref,dict(surface=voice,role=role,candidates=[] if role=='anonymous' else [voice],scope=uid,transmission_chain=[]),quote,links=[uid],unc=unc)
  for j,p in enumerate(props):
   cid=add('claims',ref,dict(proposition=p,conditions=cond,scope=f'Tamid {ref}; {voice}',assertion_mode=mode),quote,links=[uid],key=f'{ref}.c{i+1}.{j+1}',unc=unc)
   add('positions',ref,dict(holder_candidates=[] if role=='anonymous' else [voice],claim_id=cid,question_id=None,conditions=cond,local_status=status),quote,links=[cid,uid],unc=unc)
def question(ref,quote,text,status='partial',key=None,cond=None):
 return add('questions',ref,dict(formulation=text,question_origin='explicit',conditions=cond or [],answer_set_status=status),quote,key=key or ref+'.q')
def edge(fr,to,rel,ref,quote=None,explicit=True):
 return add('edges',ref,dict(source_id=index[fr],target_id=index[to],relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),quote,links=[index[fr],index[to]])
def chain(ref,quote,names,target):
 for i,name in enumerate(names):
  add('attributions',ref,dict(surface=name,role='quoted_authority' if i==len(names)-1 else 'transmitter',candidates=[name],scope=index[target],transmission_chain=names),quote,links=[index[target]])

# This data is a manual reading of the pinned original, not a semantic extraction rule.
unit('27a:8','Alternative count: twenty-four includes three priestly stations',[
 ('','Anonymous alternative',['The scriptural twenty-four can stand as written.','Three stations are priestly and twenty-one Levitical.'])],boundary='open_left')
unit('27a:9','Objection to priestly inclusion and Levi terminology answer',[
 ('','Anonymous objection',['The cited text names Levites.'],'challenged',[],'Objection answered by terminological precedent.'),
 ('כר\' יהושע','רבי יהושע בן לוי',['Priests are called Levites in twenty-four places.','Ezekiel 44:15 is one such occurrence.'])])
question('27a:9','והא הכא לוים הוא דכתיב','How can three stations be priestly when the verse says Levites?')
unit('27a:10','Different inside/outside placement of guards',[
 ('','Anonymous quoted teaching',['Five guards stand at the five Temple Mount gates.','Four guard its corners inside.','Five guard the courtyard gates.','Four guard its corners outside.']),
 ('מאי שנא','Anonymous question',['The difference between inside guarding of the Mount and outside guarding of the courtyard requires explanation.'],'queried')])
question('27a:10','מאי שנא הר הבית דעבדינן מתוכו ומאי שנא עזרה דעבדינן מבחוץ','Why guard the Mount inside and the courtyard outside?')
unit('27a:11','Sitting explains guard locations',[
 ('','Anonymous answer',['A tired Mount guard can sit within, so the guard is stationed inside.','A tired courtyard guard cannot sit there, so he is stationed outside.','Sitting in the courtyard is permitted only to kings of the house of David.'],'conditional',['Guard becomes tired and wants to sit'],'Locally offered distinction, invoking an unnamed master.')])
unit('27a:12','Five gates versus seven gates',[
 ('','Anonymous objection',['The five-gate wording appears inconsistent with a teaching of seven courtyard gates.','The seven-gate teaching locates three north, three south, and one east.'],'challenged')])
question('27a:12','וה\' שערים הוא דהוי בעזרה ורמינהי ז\' שערים היו בעזרה ג\' בצפון וג\' בדרום ואחד במזרח','How can five courtyard gates agree with seven?')
unit('27a:13','Abaye and Rava offer different gate reconciliations',[
 ('','אביי',['Two gates do not require guarding.'],'reconciled',[],'One reconciliation of five guards with seven gates.'),
 ('רבא אמר','רבא',['The gate count is a tannaitic disagreement.','A teaching requires at least thirteen treasurers and seven administrators.','The reasoning from thirteen total gates subtracts five Mount gates to yield eight courtyard gates.','The resulting inventory has tannaim counting eight, seven, and five courtyard gates.'],'reconciled',[],'Alternative to Abaye; cited R. Nathan supplies thirteen-gate premise.')])
chain('27a:13','ר\' נתן אומר אין פוחתין מי"ג גזברין כנגד י"ג שערים',['רבי נתן'],'27a:13.u2')
unit('27a:14','Rejected inference from not sleeping in priestly clothes',[
 ('','Anonymous inference',['The prohibition of sleeping might imply walking is allowed.','That implication would show benefit from priestly garments is permitted.'],'hypothetical',[],'Inference is blocked in next segment; not a settled prohibition/permission.')])
question('27a:14','שמעת מינה בגדי כהונה ניתנו ליהנות בהן','Can benefit from priestly clothes be inferred from the sleep wording?')
unit('27a:15','Sleep wording need not permit walking',[
 ('','Anonymous answer',['Walking too could be prohibited.','The first clause mentions sleep to align with the later clause about removing, folding, and placing garments beneath their heads.'],'hypothetical',[],'Blocks the inference; does not establish final prohibition of benefit.')])
unit('27a:16','Under the heads corrected to opposite the heads',[
 ('','Anonymous objection',['Placing garments underneath the heads itself seems to imply permitted benefit.'],'challenged'),
 ('אימא','Anonymous correction',['Read the placement as opposite their heads.'],'reconciled')])
question('27a:16','והא גופה קא קשיא ומניחין אותן תחת ראשיהן ש"מ בגדי כהונה ניתנו ליהנות בהם','Does putting garments beneath their heads itself imply benefit?')
unit('27a:17','Rav Pappa infers side placement of tefillin',[
 ('','רב פפא',['Tefillin may be placed at the side.','We do not fear that the sleeper rolls over and falls on the tefillin.'])])
unit('27a:18','Kilayim argument for opposite rather than beneath',[
 ('','Anonymous supporting argument',['Even if benefit is permitted, placing the garments underneath would encounter the kilayim prohibition.','This supports opposite the head as the interpretation.'],'conditional',['Assume garments have kilayim; assume benefit is permitted'],'Argument qualified in following discussion.')],boundary='open_right')
unit('27b:1','Belt composition distinction',[
 ('','Anonymous dialectic',['The argument is intelligible for the view distinguishing the high priest belt from the ordinary priest belt.','For the view equating the belts a difficulty remains.'],'queried',[],'Anonymous positions retained without assigning named holders.')],unc=['The precise contextual scope of the contrasting belt formulations is not supplied within this segment; no named opinion assigned.'])
question('27b:1','אלא למ"ד אבנטו של כהן הדיוט זהו אבנטו של כ"ג מאי איכא למימר','What can be said according to the view equating the belts?')
unit('27b:2','Proposed laying-under exception challenged by rabbinic restriction',[
 ('','Anonymous proposed defense',['Perhaps kilayim is prohibited only in raising or wearing, so laying it underneath is allowed.'],'hypothetical'),
 ('והתניא','Anonymous cited baraita',['The verse prohibits raising it upon oneself but permits spreading underneath.','The sages prohibited doing so lest a thread wind around the flesh.'],'asserted',[],'Rabbinic prohibition defeats proposed defense.')])
question('27b:2','וכי תימא כלאים בעליה ולבישה הוא דאסור אבל מימך תותיה שפיר דמי','Can laying kilayim underneath avoid the prohibition?')
unit('27b:3','An intervening layer does not suffice',[
 ('','Anonymous proposed defense',['Perhaps an intervening material permits lying above kilayim.'],'hypothetical'),
 ('והאמר','ר"ש → רבי יהושע בן לוי → רבי יוסי בן שאול → קהלא קדישא שבירושלים',['Sleeping over kilayim is forbidden even with ten mattresses above it.']),
 ('אלא ש"מ','Anonymous conclusion',['Therefore the placement is opposite their heads.'],'reconciled',[],'Local conclusion followed by alternative explanations.')])
chain('27b:3','ר"ש א"ר יהושע בן לוי א"ר יוסי בן שאול משום קהלא קדישא שבירושלים',['ר"ש','רבי יהושע בן לוי','רבי יוסי בן שאול','קהלא קדישא שבירושלים'],'27b:3.u2')
question('27b:3','וכי תימא דמפסיק מידי','Can an intervening layer permit this?')
unit('27b:4','Alternative no-kilayim and stiff-garment explanations',[
 ('','Anonymous alternative',['The garments can be those without kilayim.'],'conditional',['Garments contain no kilayim'],'Alternative preserving underneath placement.'),
 ('רב אשי אמר','רב אשי',['Priestly garments are stiff.'],'asserted',[],'Alternative answer invokes permission of stiff material.'),
 ('דאמר רב הונא','רב הונא בריה דרב יהושע',['The stiff felt of Naresh is permitted.'],'asserted',[],'Cited support for Rav Ashi.')])
unit('27b:5','Baraita resolves permission of benefit in the Temple',[
 ('','Anonymous cited baraita',['Going out to the province in priestly clothes is prohibited.','Within the Temple benefit is permitted during service.','Within the Temple benefit is permitted outside service as well.','This is because priestly clothes were given for benefit.'],'asserted',[],'Explicit שמע מינה accepts evidence for benefit in Temple; geographic restriction challenged next.')])
unit('27b:6','Provincial prohibition challenged through abbreviated Gerizim narrative',[
 ('','Anonymous objection',['The prohibition outside the Temple is challenged by the cited twenty-first-day Mount Gerizim account.','The source abbreviates the narrative by directing the reader to Yoma chapter בא לו.'],'challenged',[],'Narrative not supplied here; external original not consulted.')],boundary='open_right',unc=['Embedded כדאיתא ביומא is an omitted parallel narrative, not a fully read continuation.'])
question('27b:6','ובמדינה לא','Is wearing them in the province really prohibited?')
unit('27b:7','First abbreviated answer: suitable for priestly garments',[
 ('','Anonymous alternative',['The relevant garments were suitable for priestly garments.'],'reconciled',[],'Only the source’s abbreviated answer is available, not the full Yoma discussion.')],boundary='open_both',unc=['Do not infer omitted narrative details or fullcontext completeness.'])
unit('27b:8','Second answer: exceptional time to act',[
 ('','Anonymous alternative',['A time to act for God can explain setting aside the rule.'],'reconciled',[],'Alternative invokes Psalms 119:126; exceptional narrative context abbreviated.')],boundary='open_left')
unit('27b:9','Mishnah lemma: seminal emission',[
 ('','Anonymous Mishnah lemma',['The discussion resumes the case of a seminal emission among the priests.'])],boundary='open_right')
unit('27b:10','Passages are not sanctified',[
 ('','Anonymous supporting inference',['The case supports Rabbi Yohanan concerning unsanctified tunnels.']),
 ('דאמר','רבי יוחנן',['Tunnels were not sanctified.','A man with seminal emission is sent outside two camps.'])])
unit('27b:11','Rav Safra invites Rabbi Abba while in the privy',[
 ('','Anonymous narrator',['Rav Safra was sitting in the privy when Rabbi Abba came and made a throat sound.']),
 ('א"ל','רב ספרא',['Rav Safra invited Rabbi Abba to enter.'],'asserted',[],'Direct invitation, subsequently criticized.')],boundary='open_right')
unit('27b:12','Rabbi Abba objects to invitation',[
 ('','רבי אבא',['Rabbi Abba reproaches Rav Safra about learning the practices of Seir.','The teaching says a locked door indicates someone is within.','The teaching implies the newcomer should not enter.'],'asserted',[],'Criticism after Rav Safra emerged; next segment explains his safety concern.')])
question('27b:12','לאו הכי תנן מצאו נעול בידוע שיש שם אדם','Does not the teaching prohibit entry when the locked door signals occupancy?')
unit('27b:13','Rav Safra safety rationale and physiological warning',[
 ('','רב ספרא',['The newcomer might be endangered by having to wait.'],'hypothetical',[],'Narrator reports Rav Safra’s reasoning, not direct speech.'),
 ('כדתני\'','רשב"ג',['A returning stool column causes dropsy.','A returning urine stream causes jaundice.'],'asserted',[],'Quoted ancient medical rationale; not modern medical advice.')])
unit('27b:14','Rav and Rav Huna transmit bodily conduct instructions to sons',[
 ('','רב לחייא בריה; רב הונא לרבה בריה',['Prepare bodily needs in the evening and early so as not to go far.','Sit before uncovering.','Cover before rising.'],'asserted',[],'Same instructions separately transmitted by Rav to Hiyya and Rav Huna to Rabba.')])
chain('27b:14','א"ל רב לחייא בריה',['רב'],'27b:14.u1')
chain('27b:14','וכן א"ל רב הונא לרבה בריה',['רב הונא'],'27b:14.u1')
unit('27b:15','Cup washing and pouring before giving water to a pupil',[
 ('','Inherited instructional voice',['Rinse before drinking.','Rinse before putting the vessel down.','Pour some water out after drinking before giving it to a pupil.'],'asserted',[],'Continues preceding paternal instructions; bracketed שטוף preserved in evidence.')])
unit('27b:16','Baraita incident and Rav Ashi inference',[
 ('','Anonymous baraita',['One must pour out some water before giving one’s drinking water to a pupil.','A fastidious pupil refused unpoured water and died of thirst.','The incident prompted the stated rule.']),
 ('רב אשי אמר','רב אשי',['A pupil who pours out water before his teacher is not disrespectful.'],'asserted',[],'Inference from the cited rule/incident.')])
unit('27b:17','Spitting food before a teacher',[
 ('','Inherited instructional voice',['Do not spit out food in front of one’s teacher.','Gourd and porridge are exceptions because they are like a lead wick.'],'conditional',['Exception: gourd or porridge'],'Scope continuation of etiquette instructions; anonymous here.')])
unit('27b:18','Night overseer inspection',[
 ('','Anonymous quoted Mishnah',['The Temple Mount overseer made rounds of every watch with burning torches.','The account begins the case of a guard who fails to rise when addressed.'])],boundary='open_right')
unit('28a:1','Penalty for sleeping guard and R. Eliezer ben Jacob testimony',[
 ('','Anonymous quoted Mishnah',['The sleeping guard is struck with a stick.','The overseer has permission to burn his clothing.','Observers identify the noise as a Levite being struck and his clothes burned for sleeping at his watch.'],'conditional',['Guard recognized as asleep on watch']),
 ('ר\' אליעזר בן יעקב','רבי אליעזר בן יעקב',['My mother’s brother was once found asleep and his clothes were burned.'],'asserted',[],'First-person testimony within a quoted Mishnah.')],boundary='open_left')
unit('28a:2','Rabbi Yohanan praises discipline even for sleep',[
 ('','רבי חייא בר אבא reports רבי יוחנן',['Rabbi Yohanan praised the earlier generations who punished even involuntary sleep.','All the more so would they punish conduct not due to involuntary sleep.'],'asserted',[],'Reported reaction when encountering this teaching.')])
chain('28a:2','א"ר חייא בר אבא כי מטי רבי יוחנן בהא מתניתא',['רבי חייא בר אבא','רבי יוחנן'],'28a:2.u1')
unit('28a:3','Choosing a straight path: rebuke or exceptional faithfulness',[
 ('','רבי',['The straight path is to love rebuke.','Rebuke brings contentment, goodness, and blessing to the world.','Rebuke removes evil from the world.'],'asserted',[],'Baraita cites Proverbs 24:25.'),
 ('ויש אומרים','Anonymous alternative',['One should maintain exceptional faithfulness.'],'asserted',[],'Anonymous alternative cites Psalms 101:6; not assigned to Rabbi.')])
question('28a:3','איזו היא דרך ישרה שיבור לו האדם','What straight path should a person choose?','topic_inventory')
unit('28a:4','Heaven-directed rebuke earns divine portion and favor',[
 ('','רבי שמואל בר נחמני בשם רבי יונתן',['One who rebukes a fellow for the sake of Heaven gains the Holy One’s portion.','A thread of grace is drawn over that person.'],'conditional',['Rebuke is for the sake of Heaven'],'Both rewards supported by Proverbs 28:23.')])
chain('28a:4','אמר רבי שמואל בר נחמני אמר ר\' יונתן',['רבי שמואל בר נחמני','רבי יונתן'],'28a:4.u1')
unit('28a:5','Volunteering for ash removal versus lottery',[
 ('','Anonymous contradiction',['The first wording seems to make ash removal independent of a lottery.','The later wording makes it depend on a lottery.'],'challenged',[],'Apparent contradiction; two resolutions follow.')])
question('28a:5','הא גופא קשיא אמרת מי שהוא רוצה לתרום את המזבח משכים וטובל עד שלא יבא הממונה אלמא לאו בפייס תליא מילתא והדר תני יבא ויפייס אלמא בפייס תליא מילתא','How can volunteering and the lottery both govern ash removal?')
unit('28a:6','Abaye distinguishes before and after enactment',[
 ('','אביי',['The first clause describes before the enactment.','The later clause describes after the enactment.'],'reconciled',[],'Temporal reconciliation; Rava later gives a different reading.')])
unit('28a:7','Former race and tie procedure',[
 ('','Anonymous cited Mishnah',['Originally anyone wishing to remove the ash could do so.','When many wished, they raced up the ramp.','The first to precede the other within four cubits won.','When tied the overseer called for fingers to be extended.'],'conditional',['Multiple aspirants trigger race; tie triggers finger count'])])
unit('28a:8','Finger count details',[
 ('','Anonymous cited Mishnah',['One or two fingers are extended.','Thumbs are not extended in the Temple.'])])
question('28a:8','ומה הן מוציאין','Which fingers or number are extended?')
unit('28a:9','Danger motivates lottery enactment',[
 ('','Anonymous cited Mishnah',['One runner pushed the other and broke his leg.','Seeing the danger, the court enacted that ash removal be assigned only by lottery.'])])
unit('28a:10','Rava reads both clauses after enactment',[
 ('','רבא',['Both clauses concern after the enactment.','Whoever wishes to participate in the lottery rises and immerses before the overseer arrives.'],'reconciled',[],'Alternative to Abaye; voluntary preparation is for lottery participation.')])
unit('28a:11','Mishnah: entry through wicket and torchbearers',[
 ('','Anonymous Mishnah',['The key-holder opened the wicket and entered the courtyard from the hearth chamber.','The priests followed with two torches.'])])
unit('28a:12','Two inspection groups and preparation of griddle cakes',[
 ('','Anonymous Mishnah',['The priests split into groups going east and west along the portico.','They inspected until reaching the griddle-cake makers.','They greeted each other that all was well.','They set the griddle-cake maker to work.'],'asserted',[],'Timing of preparation is later restricted to heating water.')])
unit('28a:13','Sanctification before vessel contact and shovel location',[
 ('','Anonymous Mishnah',['The lottery winner removes the ash.','He is warned not to touch the vessel before sanctifying hands and feet from the laver.','The shovel lies in the corner between ramp and altar west of the ramp.'],'conditional',['Before vessel contact, sanctify hands and feet'])])
unit('28a:14','Solitary approach by altar firelight',[
 ('','Anonymous Mishnah',['Nobody accompanies him.','He carries no lamp and walks by altar firelight.','The other priests do not see him.'])],boundary='open_right')
unit('28b:1','Laver wheel sound and silver shovel ascent',[
 ('','Anonymous Mishnah',['They hear nothing until the sound of Ben Katin’s wheel for the laver.','On hearing it they say the time has arrived.','He sanctifies hands and feet, takes the silver shovel, and ascends the altar.'])],boundary='open_left')
unit('28b:2','Ash removal path and deposit',[
 ('','Anonymous Mishnah',['He clears coals aside and takes consumed inner coals.','After descent he turns north and walks about ten cubits east of the ramp.','He heaps the coals on the floor three handbreadths from the ramp.','The location also receives the bird crop and the inner altar and lamp ash.'])])
unit('28b:3','Objection to courtyard porticoes',[
 ('','Anonymous question',['The Mishnah’s courtyard porticoes seem inconsistent with the prohibition.'],'queried'),
 ('והא תניא','רבי אליעזר בן יעקב',['The prohibition of making porticoes in the courtyard is derived from Deuteronomy 16:21.'],'asserted',[],'Quoted baraita in the objection; material restriction resolved next.')])
question('28b:3','ומי הוו אכסדראות בעזרה','Were there porticoes in the courtyard?')
unit('28b:4','Tree prohibition and masonry answer',[
 ('','Anonymous exposition',['The verse is read to forbid planting an asherah and any tree by the altar.']),
 ('אמר רב חסדא','רב חסדא',['The porticoes in the Mishnah are masonry.'],'reconciled',[],'Distinguishes masonry from wooden structures.')])
unit('28b:5','Question of griddle cakes preceding daily offering',[
 ('','Anonymous inference',['The wording seems to put the griddle cakes first.'],'hypothetical',[],'Challenged next; not accepted sacrificial precedence.')])
question('28b:5','למימרא דחביתין הוו קדימי','Does the wording imply that griddle cakes preceded the daily offering?')
unit('28b:6','Daily offering first; only water heating precedes',[
 ('','Anonymous cited baraita',['Nothing precedes the morning daily offering.']),
 ('ואמר רבה','רבה',['The definite burnt offering means the first burnt offering.']),
 ('א"ר יהודה','רבי יהודה',['The earlier work was heating water for the griddle cake mixture.'],'reconciled',[],'Preliminary heating rather than offering cakes first.')])
question('28b:6','מנין שאין דבר קודם לתמיד של שחר','What is the source that nothing precedes the morning daily offering?')
unit('28b:7','Chapter closing formula',[],unc=['Paratextual הדרן formula; no substantive legal proposition.'])
unit('28b:8','Mishnah: other priests ascend after sanctifying hands and feet',[
 ('','Anonymous Mishnah',['Seeing him descend, his brothers run and sanctify hands and feet.','They take the rakes and forks and ascend the altar.'])])
unit('28b:9','Unconsumed limbs moved aside',[
 ('','Anonymous Mishnah',['Unconsumed overnight limbs and fats are moved to the sides.','If sides cannot hold them they are arranged on the ledge, on the ramp.'],'conditional',['Insufficient side capacity triggers the alternate placement'])],unc=['Preserves source sequence בסובב על הכבש without silently reconciling the locative wording.'])
unit('28b:10','Ash heap size and festival retention',[
 ('','Anonymous Mishnah',['Ash is piled onto the central heap.','Sometimes it held about three hundred kor.','On festivals they did not clear it because it beautified the altar.'],'conditional',['Festival retention'],'The quantity is later characterized as exaggeration; closing phrase continues next page.')],boundary='open_right')
unit('29a:1','Priest never negligent about removing ash',[
 ('','Anonymous Mishnah',['The priest was never negligent about removing the ash.'])],boundary='open_left')
unit('29a:2','Valid and customary woods',[
 ('','Anonymous Mishnah',['They bring logs to arrange the fire.','All woods are valid except grapevine and olive.','They customarily use branches of fig, walnut, and oil tree.'])])
question('29a:2','וכי כל העצים כשרין למערכה','Are all woods valid for the altar fire?','topic_inventory')
unit('29a:3','Large pyre arrangement',[
 ('','Anonymous Mishnah',['The large pyre is arranged eastward with its front eastward.','Inner ends of the logs touch the ash heap.','Space between logs allows lighting the kindling.'])])
unit('29a:4','Second pyre for incense',[
 ('','Anonymous Mishnah',['Fine fig wood is selected for the second incense pyre.','The pyre is opposite the southwest corner, four cubits northward from the corner.'])],boundary='open_right')
unit('29a:5','Second pyre quantities and restoration of remnants',[
 ('','Anonymous Mishnah',['The pyre is sized for five seah of coals.','On Sabbath it is sized for eight seah, since the two showbread frankincense bowls are placed there.','Unconsumed overnight limbs and fats are returned to the fire arrangement.','They ignite the two pyres and descend to the chamber of hewn stone.'],'conditional',['Eight-seah quantity on Sabbath; otherwise five'])],boundary='open_left')
unit('29a:6','Rava calls ash quantity and gold cup exaggerations',[
 ('','רבא',['The ash-heap quantity is exaggeration.','Watering the daily offering from a golden cup is exaggeration.'],'asserted',[],'Gold-cup claim is explicitly excluded by Shmuel later.')])
unit('29a:7','Rabbi Ammi on exaggerated language',[
 ('','רבי אמי',['The Torah speaks in exaggeration.','The prophets speak in exaggeration.','The sages speak in exaggeration.'])])
unit('29a:8','Torah example: cities in heaven',[
 ('','Anonymous exposition of Rabbi Ammi',['Deuteronomy’s cities fortified in heaven is exaggeration.','Cities literally in heaven is rejected as the reading.'],'asserted',[],'Rhetorical question rejects literal interpretation.')])
question('29a:8','בשמים ס"ד','Can the cities literally be in heaven?')
unit('29a:9','Sage examples: heap and gold cup',[
 ('','Anonymous exposition of Rabbi Ammi',['The ash heap and the golden drinking cup illustrate rabbinic exaggeration.'],'asserted',[],'Gold-cup classification follows Rava and is opposed later.')])
unit('29a:10','Prophetic example: earth splitting from sound',[
 ('','Anonymous exposition of Rabbi Ammi',['The earth splitting from the people’s music is prophetic exaggeration.'])])
unit('29a:11','Shmuel enumerates three rabbinic exaggerations',[
 ('','רבי ינאי בר נחמני בשם שמואל',['The sages spoke exaggeration in three places: ash heap, vine, and curtain.'],'asserted',[],'Reported Shmuel position; distinct from Rav and Rava.')])
chain('29a:11','אמר רבי ינאי בר נחמני אמר שמואל',['רבי ינאי בר נחמני','שמואל'],'29a:11.u1')
unit('29a:12','Shmuel excludes Rava’s gold-cup exaggeration',[
 ('','Anonymous explication of Shmuel',['The three-place enumeration excludes Rava’s view about the golden cup.','The golden cup account is not exaggeration.','There is no poverty in a place of wealth.'],'asserted',[],'Explicit disagreement with Rava, not with Rav.')])
unit('29a:13','Gold vine description begins',[
 ('','Anonymous cited baraita',['A gold vine stood at the sanctuary entrance supported on poles.','Donated leaves were hung upon the vine.'])],boundary='open_right')
unit('29b:1','Gold vine donations and three hundred priests',[
 ('','Anonymous cited baraita',['A donated berry or cluster is brought and hung upon it.']),
 ('אמר ר\' אלעזר ברבי צדוק','רבי אלעזר ברבי צדוק',['Three hundred priests were counted to clear the vine on one occasion.'],'asserted',[],'Cited numerical example under Shmuel’s exaggeration category.')],boundary='open_left')
unit('29b:2','Curtain weave transmitted by Rabban Shimon ben Gamliel',[
 ('','רבן שמעון בן גמליאל משום רבי שמעון הסגן',['The curtain is a handbreadth thick.','It is woven on seventy-two strands.','Each strand has twenty-four threads.'],'asserted',[],'Quoted Mishnah; transmitted authority is Rabbi Shimon the deputy.')],boundary='open_right')
chain('29b:2','רבן שמעון בן גמליאל אומר משום רבי שמעון הסגן',['רבן שמעון בן גמליאל','רבי שמעון הסגן'],'29b:2.u1')
unit('29b:3','Curtain size, manufacture, and immersion count',[
 ('','Inherited רבי שמעון הסגן teaching',['The curtain is forty cubits long and twenty wide.','It is made from eighty-two myriads, as phrased in the text.','Two are made each year.','Three hundred priests immerse it.'],'asserted',[],'Immersion count is presented under Shmuel’s exaggeration examples; not every dimension thereby labeled hyperbole.')],boundary='open_left',unc=['The referent/unit of ומשמונים ושתים ריבוא is not explicit; retained without resolving it.'])
unit('29b:4','Reasons to exclude olive and grapevine wood',[
 ('','Anonymous question',['The reason for excluding olive and grapevine wood is asked.'],'queried'),
 ('רב פפא אמר','רב פפא',['They are excluded because they smoke.']),
 ('רב אחא בר יעקב אמר','רב אחא בר יעקב',['They are excluded for the settlement/agricultural welfare of the Land of Israel.'])],boundary='open_right')
question('29b:4','הני מ"ט','Why are olive and grapevine excluded?','topic_inventory')

# Necessary right continuation, separately context-only: do not increase sample denominator.
unit('29b:5','Baraita challenge: wood consumed as fire',[
 ('','Anonymous cited objection',['The verse requires wood readily consumed by fire.','It is explained as straight spits/logs that do not produce internal smoke.'],'asserted',[],'Opening of the objection continued in the next teaching.')],boundary='open_right')
unit('29b:6','Expanded list of woods',[
 ('','Anonymous cited teaching',['All woods except olive and vine are valid.','The customary woods are fig, walnut, and oil tree.']),
 ('רבי אליעזר מוסיף','רבי אליעזר',['Hackberry, oak, palm, carob, and sycamore are added.'])])
unit('29b:7','Smoke rationale accommodates tannaitic disagreement',[
 ('','Anonymous explanation',['On the smoke rationale the disagreement can concern external smoke when there is none internally.','One view rejects externally smoking wood even without internal smoke.','The other accepts it because internal smoke is absent.'],'conditional',['Wood does not smoke internally but smokes externally'],'Anonymous מר/מר remain unnamed.')])
unit('29b:8','Palm challenges settlement rationale',[
 ('','Anonymous objection',['Palm also contributes to settlement of the Land of Israel, challenging its inclusion.'],'challenged')])
question('29b:8','דקל מי לית ביה משום ישוב דארץ ישראל','Does palm not also raise the Land of Israel settlement concern?')
unit('29b:9','Non-fruiting trees resolve objection',[
 ('','Anonymous constructed defense of settlement view',['Fig would create the same problem as palm.','The teaching can concern a non-fruiting fig.','It can likewise concern a non-fruiting palm.'],'reconciled',['Trees do not bear fruit'],'אמר לך is an attributed defense, not recorded direct speech by Rav Aha.')])
question('29b:9','וליטעמיך תאנה לית בה משום ישוב דארץ ישראל','On that reasoning, does fig not also raise the settlement concern?')
unit('29b:10','Existence of non-fruiting fig and Rahava recipe',[
 ('','Anonymous question',['The existence of non-fruiting fig is questioned.'],'queried'),
 ('אין כדרחבה','רחבה',['The answer invokes Rahava’s procedure beginning with white figs.'],'asserted',[],'Procedure continues across page.')],boundary='open_right')
question('29b:10','ומי איכא תאנה דלא עבדא פירא','Is there a fig tree that does not bear fruit?')
unit('30a:1','Rahava procedure yields timber rather than fruit',[
 ('','רחבה, inherited attribution',['The white figs are rubbed with the stated rope/material so seed adheres and buried in alluvial soil.','The resulting tree produces timber but no fruit.','Three beams from them cannot be held by a camel.'],'asserted',[],'Descriptive recipe and size claim; material terminology not independently resolved.')],boundary='open_left',unc=['Meaning of בחבלא דצבתא is not resolved from the limited original context.'])
unit('30a:2','Two unnamed assignments among Rav Huna and Rav Hisda',[
 ('','Anonymous question',['The reason for the large pyre arrangement is asked.'],'queried'),
 ('רב הונא ורב חסדא','רב הונא / רב חסדא, unassigned alternatives',['One says so that wind blows through it.','The other says so that kindling may be lit from there.'],'asserted',[],'No view assigned by name order; following answer does not resolve holders.')],unc=['Individual pairing of Rav Huna and Rav Hisda to these reasons remains unidentified.'])
question('30a:2','מאי טעמא','Why arrange the large pyre this way?','topic_inventory')
unit('30a:3','Multiple lighting places answer objection',[
 ('','Anonymous objection',['The existing spaces between logs already provide for lighting the kindling.'],'challenged'),
 ('אמר לך','Anonymous constructed defense',['Multiple places are made for lighting.'],'reconciled',[],'Defends the lighting explanation without naming its holder.')])
unit('30a:4','Second chapter closing formula',[])

# Explicit questions and argument relations. Endpoint types are separately validated.
edge('27a:9.u2','27a:9.q','answer','27a:9')
edge('27a:9.u1','27a:8.c1.2','objection','27a:9')
edge('27a:11.u1','27a:10.q','answer','27a:11')
edge('27a:13.u1','27a:12.q','answer','27a:13','אמר אביי תרי מינייהו לא צריכי שימור')
edge('27a:13.u2','27a:12.q','answer','27a:13')
edge('27a:15.u1','27a:14.c1.2','objection','27a:15')
edge('27a:16.u2','27a:16.q','correction','27a:16','אימא נגד ראשיהם')
edge('27a:17.u1','27a:16.u2','analogy','27a:17')
edge('27a:18.u1','27a:16.u2','support','27a:18')
edge('27b:1.u1','27a:18.u1','qualification','27b:1')
edge('27b:2.u2','27b:2.u1','objection','27b:2')
edge('27b:3.u2','27b:3.u1','objection','27b:3')
edge('27b:3.u3','27a:16.u2','local_resolution','27b:3','אלא ש"מ נגד ראשיהן')
edge('27b:4.u1','27b:3.u3','qualification','27b:4')
edge('27b:4.u2','27b:3.u3','qualification','27b:4')
edge('27b:4.u3','27b:4.u2','support','27b:4')
edge('27b:5.u1','27a:14.q','local_resolution','27b:5')
edge('27b:6.q','27b:5.c1.1','objection','27b:6')
edge('27b:7.u1','27b:6.q','answer','27b:7')
edge('27b:8.u1','27b:6.q','answer','27b:8')
edge('27b:10.u1','27b:10.c2.1','support','27b:10')
edge('27b:12.u1','27b:11.u2','objection','27b:12')
edge('27b:13.u1','27b:12.u1','answer','27b:13')
edge('27b:13.u2','27b:13.u1','support','27b:13')
edge('27b:16.u1','27b:15.c1.3','support','27b:16')
edge('27b:16.u1','27b:16.u2','support','27b:16')
edge('28a:2.u1','28a:1.u1','qualification','28a:2',explicit=False)
edge('28a:3.u1','28a:3.q','answer','28a:3')
edge('28a:3.u2','28a:3.q','answer','28a:3')
edge('28a:6.u1','28a:5.q','answer','28a:6')
edge('28a:7.u1','28a:6.u1','support','28a:7')
edge('28a:9.u1','28a:6.u1','support','28a:9')
edge('28a:10.u1','28a:5.q','answer','28a:10')
edge('28b:3.u2','28a:12.c1.1','objection','28b:3')
edge('28b:4.u2','28b:3.q','answer','28b:4')
edge('28b:6.u1','28b:5.u1','objection','28b:6')
edge('28b:6.u2','28b:6.u1','support','28b:6')
edge('28b:6.u3','28b:5.q','answer','28b:6')
edge('29a:6.c1.1','28b:10.c1.2','qualification','29a:6')
edge('29a:8.u1','29a:7.c1.1','support','29a:8')
edge('29a:9.u1','29a:7.c1.3','support','29a:9')
edge('29a:10.u1','29a:7.c1.2','support','29a:10')
edge('29a:12.c1.2','29a:6.c1.2','objection','29a:12')
edge('29a:12.c1.3','29a:12.c1.2','support','29a:12')
edge('29b:1.u2','29a:11.u1','quotation','29b:1')
edge('29b:3.c1.4','29a:11.u1','quotation','29b:3')
edge('29b:4.u2','29b:4.q','answer','29b:4')
edge('29b:4.u3','29b:4.q','answer','29b:4')
edge('29b:7.u1','29b:4.u2','support','29b:7')
edge('29b:8.u1','29b:4.u3','objection','29b:8')
edge('29b:9.u1','29b:8.q','answer','29b:9')
edge('29b:10.u2','29b:10.q','answer','29b:10')
edge('30a:1.u1','29b:9.u1','support','30a:1')
edge('30a:2.u2','30a:2.q','answer','30a:2')
edge('30a:3.u1','30a:2.c2.2','objection','30a:3')
edge('30a:3.u2','30a:3.u1','answer','30a:3')
for a,b in [('27a:18','27b:1'),('27b:6','27b:7'),('27b:7','27b:8'),('27b:9','27b:10'),('27b:11','27b:12'),('27b:18','28a:1'),('28a:14','28b:1'),('28b:10','29a:1'),('29a:4','29a:5'),('29a:13','29b:1'),('29b:2','29b:3'),('29b:4','29b:5'),('29b:10','30a:1')]:
 edge(a+'.s',b+'.s','continuation',b)

# Disambiguate compound reporting labels: utterance textual voice may display chain,
# but position-holder fields must separate ultimate holders from reporters.
holder_overrides={'27b:3':['קהלא קדישא שבירושלים'],'28a:2':['רבי יוחנן'],'28a:4':['רבי יונתן'],'29a:11':['שמואל'],'29b:2':['רבי שמעון הסגן'],'29b:3':['רבי שמעון הסגן'],'30a:2':['רב הונא','רב חסדא']}
for r in records:
 ref=r['evidence'][0]['segment_id'].replace('Tamid ','')
 if r['layer']=='positions' and ref in holder_overrides:
  claim=next(x for x in records if x['id']==r['content']['claim_id'])
  if ref=='27b:3' and 'ר"ש' not in claim['content']['scope']:continue
  if ref=='30a:2' and 'unassigned alternatives' not in claim['content']['scope']:continue
  r['content']['holder_candidates']=holder_overrides[ref]
  if ref=='30a:2':r['uncertainty'].append('Candidate set, not joint assertion: assignment of the two alternatives is unresolved.')
 if r['layer']=='positions' and ref in ['27b:15','27b:17']:
  r['content']['holder_candidates']=['רב','רב הונא'];r['uncertainty'].append('Inherited instructional chain from 27b:14; these segments do not restate the speakers.')

coverage=[]
for ref in allrefs:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']=='Tamid '+ref for e in r['evidence'])]
  rationale='Manual source-only pass in declared scope; local records, not full tractate or scholarly certification.'
  if layer=='reconciliation':rationale='Source-based omission pass checked each displayed clause against claims, named and anonymous voices, questions and local answer/objection links; uncertainty and abbreviated Yoma tail retained. No producer comparison.'
  elif not ids:rationale={'questions':'No separate explicit question in this segment after manual pass.','edges':'No additional confidently supported argument edge assigned locally; narrative sequence is not an inferred dispute.','utterances':'Chapter closing formula is paratext, not a substantive utterance.','claims':'Chapter closing formula has no substantive proposition.','positions':'Chapter closing formula has no substantive holder position.','attributions':'Chapter closing formula has no substantive authority attribution.'}.get(layer,rationale)
  coverage.append(dict(segment_id='Tamid '+ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
reading=dict(schema_version='2.0.0-production',tractate='Tamid',owner='source_only_delegated161_not_production_owner',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/reader_tamid161',model_id=None),records=records,coverage=coverage,open_tails=['27b:6–8 explicitly abbreviates the Mount Gerizim narrative by reference to Yoma. That external original was not read; no full-context completeness credit.','Left contextual display begins at 27a:1 mid-discussion. 27a:2–7 was read to contextualize the core opening but not semantically annotated.','Original context 30a:2–3 preserves unresolved allocation between Rav Huna and Rav Hisda. No by-name assignment.','No producer comparison, production ownership/adapter validation, replay, human certification, or ML qualification.'])
exposure=dict(artifact_kind='source_only_exposure_declaration',job_id=job['job_id'],job_sha256=sha(JOB),core_refs=job['core_refs'],core_count=70,cohort=job['cohort'],plan_sha256=job['plan_sha256'],frozen_plan_reference=job['frozen_plan'],frozen_plan_read=False,read_dependencies=deps,original_displayed_context_refs=[f'Tamid 27a:{i}' for i in range(1,8)]+[f'Tamid 29b:{i}' for i in range(5,11)]+[f'Tamid 30a:{i}' for i in range(1,11)],annotated_context_refs=['Tamid '+r for r in allrefs if 'Tamid '+r not in job['core_refs']],context_only_not_sample_denominator=True,source_only_blind_for_core=True,producer_exposure=False,prior_readers_exposure=False,annotated_handoff_read=False,exposure_limitations=['Original schema metadata contains editorial descriptive text; it was part of explicitly authorized schema dependency.','30a:5–10 were incidentally displayed as raw continuation, not annotated or counted.','Full raw source JSON was parsed to access exact selected rows, but undisplayed rows were not read.'],source_metadata={k:v for k,v in src.items() if k in ['title','versionTitle','versionSource','license','versionNotes']},model_id=None,ai_provisional=True,ml_eligible=False,production_owner_claim=False,review_completed_before_producer_comparison=True)
def write(name,x):
 p=BASE/name
 assert not p.exists(),f'Immutable output exists: {p}'
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
write('reading.json',reading);write('exposure.json',exposure)
print(f'Wrote {len(records)} records over {len(allrefs)} refs; core 70.')
