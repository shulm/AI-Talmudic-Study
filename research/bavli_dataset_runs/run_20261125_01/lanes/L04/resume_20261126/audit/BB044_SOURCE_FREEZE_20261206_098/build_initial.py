import json, hashlib, importlib.util, datetime
from pathlib import Path
O=Path(__file__).parent
J=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261206_088/NEUTRAL_JOB.json')
j=json.loads(J.read_text()); sha=lambda b:hashlib.sha256(b).hexdigest()
def save(name,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode(); p=O/name
 if p.exists(): assert p.read_bytes()==b
 else:p.write_bytes(b)
 return sha(b)
for x in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]:assert sha(Path(x['path']).read_bytes())==x['sha256']
d=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig')); segs={}
for i,page in enumerate(d['text']):
 for n,t in enumerate(page):
  sid='seg_'+sha(f'Bava Batra|Wikisource Talmud Bavli|{i}|{n}'.encode())[:20]
  segs[sid]=dict(id=sid,ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{n+1}',text=t,source_index=[i,n])
core=[segs[x['id']] for x in j['source_coordinate_manifest']]
for s,x in zip(core,j['source_coordinate_manifest']):assert sha(s['text'].encode())==x['text_sha256']
R=[]; K={}; notes={}
def ev(n,quote=None):
 s=core[n]; t=s['text']; quote=t if quote is None else quote; a=t.index(quote)
 return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
def rec(key,layer,n,c,quote=None,links=(),unc=(),evidence=None):
 rid='bb044r_'+key; assert key not in K;K[key]=rid
 R.append(dict(id=rid,layer=layer,evidence=evidence or [ev(n,quote)],content=c,origin='source_paraphrase',uncertainty=list(unc),links=[K[x] for x in links]));return key
def unit(key,n,quote,holder,proposition,mode='asserted',conditions=(),role='exposition',unc=(),chain=()):
 rec(key+'u','utterances',n,dict(textual_voice=holder,discourse_role=role,composition='atomic'),quote,unc=unc)
 rec(key,'claims',n,dict(proposition=proposition,conditions=list(conditions),scope=core[n]['ref'],assertion_mode=mode),quote,links=[key+'u'],unc=unc)
 rec(key+'a','attributions',n,dict(surface=holder,role='anonymous' if holder.startswith('anonymous') else 'speaker',candidates=[] if holder.startswith('anonymous') else [holder],scope=K[key],transmission_chain=list(chain)),quote,links=[key,key+'u'],unc=unc)
 rec(key+'p','positions',n,dict(holder_candidates=[] if holder.startswith('anonymous') else [holder],claim_id=K[key],question_id=None,conditions=list(conditions),local_status=mode+'; local textual assertion, not a practical ruling'),quote,links=[key],unc=unc)
def q(key,n,quote,text,status='partial',conditions=()):
 rec(key,'questions',n,dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status=status),quote)
def edge(key,n,a,b,relation,quote=None,explicit=True):
 rec(key,'edges',n,dict(source_id=K[a],target_id=K[b],relation=relation,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),quote,links=[a,b])
titles=['Parable analogy and named-place rebuttal','Returned-exile dating challenged','Duration rather than historical period','Seven prophets and Elihu counterexample','Primary prophetic audience distinction','Gentile pious Job tradition','Tannaitic plurality: judges','Ahasuerus dating and David objection','Sheba, Chaldean and Jacob datings','Post-Moses prophecy rationale','Job generation: sexual immorality','Judges judged by their generation','Kingdom of Sheba interpretation','Satan praises Abraham before God','God commends Job; comparison with Abraham','Job monetary generosity','Satan challenges disinterested piety; blessing','Extraordinary livestock','First trial permission and plowing exposition','Completion: foretaste of world to come']
for n,title in enumerate(titles):
 boundary='open_both' if n in [0,1,2,3,4,5,6,7,8,12,13,14,15,16,18] else ('open_left' if n in [9,19] else 'closed')
 rec('s'+str(n),'structure',n,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]))
unit('parable',0,'אלא מעתה (שמואל ב יב, ג) ולרש אין כל כי אם כבשה אחת קטנה אשר קנה ויחיה וגו\' מי הוה אלא משל בעלמא הכא נמי משל בעלמא','anonymous scholar addressing R. Shmuel bar Naḥmani','The poor man’s lamb is a parable; Job could likewise be a parable.','challenged',role='analogy objection',unc=['Speaker inherited from 15a:15, not explicitly repeated here.'])
q('parableq',0,'מי הוה','Did the poor man of Nathan’s parable actually exist?')
unit('name',0,'א"כ שמו ושם עירו למה','R. Shmuel bar Naḥmani (inherited dialogue attribution)','The specification of Job’s name and city rebuts the parable proposal.',role='rhetorical rebuttal',unc=['Name not repeated in segment; dialogue attribution inherited from 15a:15.'])
q('nameq',0,'א"כ שמו ושם עירו למה','If merely a parable, why give his name and his city?')
edge('ename',0,'name','parable','objection')
unit('return',1,'רבי יוחנן ורבי אלעזר דאמרי תרוייהו איוב מעולי גולה היה','R. Yoḥanan and R. Eleazar','Job was among those returning from exile.')
unit('school',1,'ובית מדרשו בטבריא היה','R. Yoḥanan and R. Eleazar','Job’s house of study was in Tiberias.')
unit('years',1,'מיתיבי ימי שנותיו של איוב משעה שנכנסו ישראל למצרים ועד שיצאו','anonymous cited objection tradition','Job’s years ran from Israel’s entrance into Egypt until departure.','challenged',role='objection tradition')
q('yearq',1,'מיתיבי ימי שנותיו של איוב משעה שנכנסו ישראל למצרים ועד שיצאו','How can returned-exile dating fit the tradition locating his lifetime during Egypt?')
edge('eyear',1,'years','return','objection')
unit('duration',2,None,'anonymous redactor','Read Job’s lifespan as equal in duration to the time Israel spent in Egypt, not coeval with it.','reconciled',role='textual reinterpretation')
edge('eduration',2,'duration','years','qualification');edge('aduration',2,'duration','yearq','answer')
unit('seven',3,'שבעה נביאים נתנבאו לאומות העולם ואלו הן בלעם ואביו ואיוב אליפז התימני ובלדד השוחי וצופר הנעמתי ואליהוא בן ברכאל הבוזי','anonymous cited tradition','Seven prophets prophesied to the nations: Balaam, his father, Job, Eliphaz, Bildad, Zophar and Elihu.',role='objection tradition')
q('sevenq',3,'מיתיבי שבעה נביאים נתנבאו לאומות העולם','Does Job’s presence among prophets to the nations contradict the preceding account?',conditions=['Objection presupposes gentile identity; later answer separates audience from origin.'])
unit('elihu',3,'וליטעמיך אליהוא בן ברכאל לאו מישראל הוה והא כתיב ממשפחת רם','anonymous respondent','Elihu was Israelite, as indicated by his being of the family of Ram.',role='counterexample')
q('elihuq',3,'אליהוא בן ברכאל לאו מישראל הוה','Was not Elihu an Israelite?')
unit('audience',4,'אלא אינבוי אינבי לאומות העולם ה"נ איוב אינבוי אינבי [לאומות העולם]','anonymous redactor','Prophecy to nations identifies prophetic audience, not gentile ancestry; this applies to Job too.','reconciled')
q('allq',4,'אטו כולהו נביאי מי לא אינבוי לאומות העולם','Did not all prophets prophesy to the nations?')
unit('primary',4,'התם עיקר נביאותייהו לישראל הכא עיקר נביאותייהו לאומות העולם','anonymous redactor','Ordinary prophets principally address Israel; the listed seven principally address the nations.','reconciled')
edge('eaudience',4,'audience','sevenq','answer');edge('eprimary',4,'primary','allq','answer');edge('eelihu',3,'elihu','sevenq','objection')
unit('gentile',5,'חסיד היה באומות העולם ואיוב שמו','anonymous cited tradition','Job was a pious man among the nations.',role='objection tradition')
unit('rewardpurpose',5,'ולא בא לעולם אלא כדי לקבל שכרו','anonymous cited tradition','Job came into the world to receive his reward.')
unit('suffering',5,'הביא הקב"ה עליו יסורין התחיל מחרף ומגדף','anonymous cited tradition','God brought suffering upon Job, who began blaspheming.')
unit('double',5,'כפל לו הקב"ה שכרו בעוה"ז [כדי] לטרדו מן העולם הבא','anonymous cited tradition','God doubled his reward in this world in order to exclude him from the world to come.')
q('gentileq',5,'מיתיבי חסיד היה באומות העולם ואיוב שמו','How can the Israelite view fit an explicit tradition calling Job pious among the nations?')
unit('tannaim',6,'תנאי היא','anonymous redactor','Job’s classification/dating is subject to tannaitic disagreement.','reconciled',unc=['Scope includes identity issue raised by objection; subsequent explanation connects dating with Israelite identity.'])
edge('etannaim',6,'tannaim','gentileq','answer')
unit('judges',6,'רבי אלעזר אומר איוב בימי שפוט השופטים היה','R. Eleazar (tannaitic citation)','Job lived in the time of the judges.')
unit('vanity',6,'איזה דור שכולו הבל הוי אומר זה דורו של שפוט השופטים','R. Eleazar (tannaitic citation)','The generation characterized by vanity is the generation of the judges.')
edge('evanity',6,'vanity','judges','support')
unit('ahasuerus',7,'רבי יהושע בן קרחה אומר איוב בימי אחשורוש היה','R. Yehoshua ben Korḥa','Job lived in Ahasuerus’s time.')
unit('beauty',7,'איזהו דור שנתבקשו בו נשים יפות הוי אומר זה דורו של אחשורוש','R. Yehoshua ben Korḥa','The generation seeking beautiful women was Ahasuerus’s generation.')
q('davidq',7,'ואימא בימי דוד דכתיב (מלכים א א, ג) ויבקשו נערה יפה','Why not David’s time, when a beautiful young woman was sought?')
unit('david',7,'ואימא בימי דוד דכתיב (מלכים א א, ג) ויבקשו נערה יפה','anonymous objector','David’s period is proposed as an alternative based on the search for beauty.','hypothetical',role='proposed alternative')
unit('land',7,'התם בכל גבול ישראל הכא בכל הארץ','anonymous respondent','David’s search was within Israel’s borders; Job’s text says all the land.','reconciled')
edge('ebeauty',7,'beauty','ahasuerus','support');edge('edavid',7,'david','ahasuerus','objection');edge('eland',7,'land','davidq','answer')
unit('sheba',8,'רבי נתן אומר איוב בימי מלכות שבא היה','R. Natan','Job lived in the kingdom of Sheba’s time.')
unit('chaldeans',8,'וחכמים אומרים איוב בימי כשדים היה','Sages','Job lived in the Chaldeans’ time.')
unit('jacob',8,'ויש אומרים איוב בימי יעקב היה','Some say','Job lived in Jacob’s time.')
unit('dinah',8,'ודינה בת יעקב נשא','Some say','Job married Dinah daughter of Jacob.')
unit('israelite',8,'וכולהו תנאי סבירא להו דאיוב מישראל הוה לבר מיש אומרים','anonymous redactor','All these tannaim hold Job was Israelite except the Some say opinion.',unc=['Exception excludes agreement; does not itself positively assert that Some say called Job gentile.'])
unit('moses',9,'בקש משה שלא תשרה שכינה על עובדי כוכבים ונתן לו','Mar (unnamed cited authority)','Moses requested that the divine presence not rest on gentiles, and the request was granted.')
unit('aftermoses',9,'דאי ס"ד מאומות העולם הוה בתר דשכיב משה מי שריא שכינה על עובדי כוכבים','anonymous redactor','If Job lived after Moses and received prophecy, gentile identity would conflict with the granted request.','conditional',conditions=['Job lives after Moses','Prophecy implies divine presence'],role='rationale')
q('postq',9,'בתר דשכיב משה מי שריא שכינה על עובדי כוכבים','After Moses died, could the divine presence rest on gentiles?')
edge('emoses',9,'moses','aftermoses','support');edge('eisrael',9,'aftermoses','israelite','support')
unit('immoral',10,'א"ר יוחנן דורו של איוב שטוף בזמה היה','R. Yoḥanan','Job’s generation was steeped in sexual immorality.')
unit('vision',10,'אימא בנבואה דכתיב (ישעיהו א, א) חזון ישעיהו בן אמוץ','anonymous objector','Perhaps the seeing language means prophecy, as in Isaiah’s vision.','hypothetical')
q('visionq',10,'אימא בנבואה','Could the seeing language mean prophecy?')
unit('vanityreply',10,'א"כ למה זה הבל תהבלו למה לי','anonymous respondent','The added vanity clause rules against the proposed prophecy reading.','reconciled')
edge('evision',10,'vision','immoral','objection');edge('evreply',10,'vanityreply','visionq','answer')
unit('judged',11,'דור ששופט את שופטיו','R. Yoḥanan','The generation of judges judged its own judges.')
unit('splinter',11,'אומר לו טול קיסם מבין (עיניך) אומר לו טול קורה מבין עיניך','R. Yoḥanan narrating illustrative speakers','A rebuke to remove a splinter is answered by accusing the judge of having a beam.',role='illustrative dialogue',unc=['Nested speakers unnamed; do not treat either rebuke as Yoḥanan’s personal accusation.'])
unit('wine',11,'אמר לו (ישעיהו א, כב) כספך היה לסיגים אמר לו סבאך מהול במים','R. Yoḥanan narrating illustrative speakers','An accusation that silver became dross is answered by accusing diluted wine.',role='illustrative dialogue')
edge('esplinter',11,'splinter','judged','support');edge('ewine',11,'wine','judged','support')
unit('queenwrong',12,'כל האומר מלכת שבא אשה היתה אינו אלא טועה','R. Yonatan','The assertion that malkat Sheba was a woman is erroneous.',chain=['R. Shmuel bar Naḥmani','R. Yonatan'])
q('queenq',12,'מאי מלכת שבא','What does malkat Sheba mean?')
unit('kingdom',12,'מלכותא דשבא','R. Yonatan','Malkat Sheba means the kingdom of Sheba.',chain=['R. Shmuel bar Naḥmani','R. Yonatan'])
rec('transmitter','attributions',12,dict(surface='רבי שמואל בר נחמני',role='transmitter',candidates=['R. Shmuel bar Naḥmani'],scope=K['queenwrong'],transmission_chain=['R. Shmuel bar Naḥmani','R. Yonatan']), 'א"ר שמואל בר נחמני א"ר יונתן',links=['queenwrong','kingdom'])
edge('ekingdom',12,'kingdom','queenq','answer')
unit('assembly',13,'ויהי היום ויבאו בני האלהים להתיצב על ה\' ויבא גם השטן בתוכם','biblical narrator','The sons of God assemble before God, with Satan among them.',role='quoted narrative')
q('where',13,'מאין תבא','God asks Satan where he comes from.')
unit('abraham',13,'שטתי בכל העולם כולו ולא מצאתי נאמן כעבדך אברהם','Satan addressing God','Satan reports traversing the world and finding none as faithful as Abraham.',role='narrative speech')
unit('promise',13,'קום התהלך בארץ לארכה ולרחבה כי לך אתננה','God quoted within Satan’s speech','God promised Abraham the land.',role='nested quotation')
unit('burial',13,'ואפילו הכי בשעה שלא מצא מקום לקבור את שרה [עד שקנה בד\' מאות שקל כסף] לא הרהר אחר מדותיך','Satan addressing God','Despite the land promise and needing to purchase Sarah’s burial place for 400 silver shekels, Abraham did not question God’s conduct.',conditions=['Promised land yet burial purchase necessary'],role='narrative praise')
edge('eburial',13,'burial','abraham','support')
unit('commend',14,'ויאמר ה\' אל השטן השמת לבך אל עבדי איוב כי אין כמוהו בארץ וגו\'','God addressing Satan','God commends Job as without equal in the land.',role='biblical dialogue')
q('consider',14,'השמת לבך אל עבדי איוב','Have you considered My servant Job?')
unit('greater',14,'א"ר יוחנן גדול הנאמר באיוב יותר ממה שנאמר באברהם','R. Yoḥanan','What is said about Job is greater than what is said about Abraham.',unc=['Comparison is of scriptural praise, not unrestricted personal superiority.'])
unit('praises',14,'דאילו באברהם כתיב (בראשית כב, יב) כי עתה ידעתי כי ירא אלהים אתה ובאיוב כתיב (איוב א, ח) איש תם וישר ירא אלהים [וסר מרע]','R. Yoḥanan','Abraham is called God-fearing; Job receives the additional descriptions wholehearted, upright and shunning evil.')
edge('epraise',14,'praises','greater','support')
q('evilq',15,'מאי וסר מרע','What is meant by shunning evil?')
unit('generous',15,'א"ר אבא בר שמואל איוב וותרן בממונו היה','R. Abba bar Shmuel','Job was generous in monetary dealings.')
unit('half',15,'מנהגו של עולם נותן חצי פרוטה לחנוני איוב ויתרה משלו','R. Abba bar Shmuel','Where ordinary dealing involves a half-perutah payment to a shopkeeper, Job waived the amount from his own money.',unc=['Precise commercial mechanics not specified; preserve source formulation without expanded reconstruction.'])
edge('egenerous',15,'generous','evilq','answer');edge('ehalf',15,'half','generous','support')
q('freeq',16,'החנם ירא איוב אלהים','Does Job fear God without benefit?')
unit('hedge',16,'הלא אתה סכת בעדו ובעד ביתו וגו\'','Satan addressing God','God has protected Job and his household.',role='biblical challenge')
q('workq',16,'מאי מעשה ידיו ברכת','What does blessing the work of his hands mean?')
unit('coin',16,'א"ר שמואל בר רב יצחק כל הנוטל פרוטה מאיוב מתברך','R. Shmuel bar Rav Yitzḥak','Anyone receiving a perutah from Job is blessed.')
edge('ecoin',16,'coin','workq','answer');edge('ehedge',16,'hedge','freeq','support')
q('livestockq',17,'מאי (איוב א, י) ומקנהו פרץ בארץ','What does his livestock bursting forth in the land mean?')
unit('order',17,'א"ר יוסי בר חנינא מקנהו של איוב פרצו גדרו של עולם','R. Yose bar Ḥanina','Job’s livestock broke the ordinary order of the world.')
unit('wolves',17,'מנהגו של עולם זאבים הורגים העזים מקנהו של איוב עזים הורגים את הזאבים','R. Yose bar Ḥanina','Ordinarily wolves kill goats, but Job’s goats killed wolves.')
edge('eorder',17,'order','livestockq','answer');edge('ewolves',17,'wolves','order','support')
unit('touch',18,'ואולם שלח נא ידך וגע בכל אשר לו אם לא על פניך יברכך','Satan addressing God','Satan predicts Job will curse God if God strikes all he owns.','conditional',conditions=['God strikes all Job owns'],role='challenge prediction',unc=['יברכך is euphemistic in context.'])
unit('permission',18,'הנה כל אשר לו בידך רק אליו אל תשלח ידך','God addressing Satan','Job’s possessions are placed in Satan’s power, but Satan must not touch Job himself.','conditional',conditions=['Job himself must not be touched'],role='restricted permission')
unit('feast',18,'ויהי היום ובניו ובנותיו אוכלים ושותים יין בבית אחיהם הבכור','biblical narrator','Job’s children were feasting in their eldest brother’s house.',role='narrative')
unit('messenger',18,'ומלאך בא אל איוב ויאמר הבקר היו חורשות וגו\'','messenger addressing Job','A messenger reports that the cattle were plowing.',role='narrative report')
q('plowq',18,'מאי הבקר היו חורשות והאתונות רועות על ידיהם','What is conveyed by cattle plowing and donkeys grazing alongside?')
unit('foretaste',18,'א"ר יוחנן מלמד שהטעימו הקב"ה לאיוב','R. Yoḥanan','God gave Job a foretaste of the world to come.',unc=['Clause completes verbatim at 16a:1.'])
for r in R:
 if r['id'] in [K['foretaste'+s] for s in ['','u','a','p']]:r['evidence'].append(ev(19))
edge('eforetaste',18,'foretaste','plowq','answer')
edge('etail',19,'s18','s19','continuation')
for n in range(1,10):edge('continuity'+str(n),n,'s'+str(n-1),'s'+str(n),'continuation')
notes={0:'Read dialogue antecedent at 15a:15; analogy challenged by name/place question. No assignment to Rav or Shmuel.',1:'Two jointly stated claims; historical-lifetime objection answered by duration in next segment.',2:'כמשעה changes historical placement into duration; no new named speaker.',3:'Seven named prophetic figures are a list, not seven disputants; Elihu counterexample preserved.',4:'Audience and identity distinguished; primary audience answers all-prophets objection.',5:'Hostile reward narrative belongs to cited objection, not final unanimous conclusion.',6:'Tannaitic resolution and judges-date argument retained; distinguish tannaitic Eleazar from earlier amoraic pair.',7:'David is a proposed rejected alternative; Israel/all-land scope preserved.',8:'Three dating alternatives and Dinah claim; exception to Israelite consensus does not affirm gentile identity.',9:'Conditional post-Moses inference plus unnamed Mar authority; no identification invented.',10:'Prophecy alternative rebutted by vanity clause; no lasting alternative position inferred.',11:'Nested illustrative rebukes are unnamed; no extra historical litigants invented.',12:'Yonatan holds interpretation; Shmuel bar Naḥmani transmits; neither is Shmuel.',13:'Narrator, God, Satan and nested divine promise distinguished; burial condition retained.',14:'Scriptural praise comparison only; God dialogue distinct from Yoḥanan exposition.',15:'Abba bar Shmuel distinct from Shmuel; commercial mechanics left uncertain.',16:'Satan challenge and Shmuel bar Rav Yitzḥak interpretation distinct; neither attributed to Rav or Shmuel.',17:'Yose bar Ḥanina explains extraordinary goats, not a normative dispute.',18:'Permission excludes harming Job; prediction conditional; Yoḥanan statement crosses page boundary.',19:'Exact five-word completion of preceding interpretation; no autonomous speaker or invented question.'}
coverage=[]
for n,s in enumerate(core):
 for layer in j['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==s['id'] for e in r['evidence'])]
  rationale=notes[n]+' '+('Omission reread: checked narrative, inherited speakers, quoted verses, questions, conditions and continuation; inventory is not an additional source claim.' if layer=='reconciliation' else f'{layer} pass: '+('Source-supported records attached.' if ids else 'No independent '+layer+' record beyond the linked preceding/adjacent units; reread exact segment for this layer.'))
  coverage.append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Bava Batra',owner='bb044_source_reader',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/bb044_source_reader',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
save('initial_reading.json',p)
save('source_scope.json',dict(core_refs=j['core_refs'],core_count=20,core_cells=160,fully_reviewed_context=['Bava Batra 15a:'+str(x) for x in range(11,16)]+['Bava Batra 16a:2'],incidental_display=['Bava Batra 16a:'+str(x) for x in range(3,11)],context_credit=0,outer_boundary='Job narrative continues beyond 16a:2; only local first-trial and cross-page interpretation checked; no whole-Job-sugya closure claimed.',source_metadata={k:v for k,v in d.items() if k!='text'},exposure='Only neutral job, permitted common docs/schema/native runner and pinned source; no producer/comparator/history.'))
save('initial_freeze.json',dict(actual_start_utc='2026-12-06 19:27:36 UTC',frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=sha((O/'initial_reading.json').read_bytes()),records=len(R),core_cells=len(coverage),by_layer={l:sum(r['layer']==l for r in R) for l in j['required_layers']},status='Frozen before second self-audit; AI provisional, not human certification or admission.'))
print(json.dumps(json.loads((O/'initial_freeze.json').read_text()),ensure_ascii=False))
