import sys,pathlib,json,hashlib
from datetime import datetime,timezone
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
out=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/wave_20261206_block01_producer');job=out.parent/'bavli_megillah'
authpath=out.parent/'wave_20261206_block01_lead/authority.json';authsha='abb0893e6b7bc3dafc4f9f7fd338b6cc0dfe9a4eec711214248cbfada3206363';assert r.sha(authpath.read_bytes())==authsha;auth=r.read(authpath)
j,ss=r.load(job);old=r.current(job);base=auth['base_snapshot_sha256'];assert r.sha(r.encoded(old))==base;r.authorize(job,**auth['owner']);br={x['ref']:x for x in ss.values()};refs=['11a:'+str(n) for n in range(15,25)]+['11b:'+str(n) for n in range(1,11)];recs=[]
for c in auth['core_coordinates']:assert all(ss[c['id']][k]==c[k] for k in ['ref','source_index','text_sha256'])
r.immutable(out/'authority.json',authpath.read_bytes())
def ev(ref):
 quote=None
 if isinstance(ref,tuple):ref,quote=ref
 x=br['Megillah '+ref];a=x['text'].index(quote) if quote is not None else 0;b=a+len(quote) if quote is not None else len(x['text']);return dict(segment_id=x['id'],start_char=a,end_char=b,quote=x['text'][a:b])
def add(k,l,rs,c,links=None,u=None,origin='source_paraphrase'):
 rid='mg35d_'+k;recs.append(dict(id=rid,layer=l,evidence=[ev(x) for x in rs],content=c,origin=origin,uncertainty=u or [],links=links or []));return rid
def cl(k,rs,p,holder='anonymous Gemara',conds=None,u=None,mode='asserted'):
 c=add('c_'+k,'claims',rs,dict(proposition=p,conditions=conds or [],scope='Local quoted or interpretive aggadic exposition; not independent historical verification',assertion_mode=mode),u=u)
 add('p_'+k,'positions',rs,dict(holder_candidates=[holder],claim_id=c,question_id=None,conditions=conds or [],local_status=mode+' in the specified exposition/version'),links=[c],u=u);return c
def q(k,rs,t):return add('q_'+k,'questions',rs,dict(formulation=t,question_origin='explicit',conditions=[],answer_set_status='unreviewed_alternatives'))
def e(k,rs,a,b,rel,u=None):return add('e_'+k,'edges',rs,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),links=[a,b],u=u)
def at(k,rs,name,scope,role='speaker',chain=None,candidates=None):return add('a_'+k,'attributions',rs,dict(surface=name,role=role,candidates=candidates if candidates is not None else [name],scope=scope,transmission_chain=chain or []))
def struct(k,rs,title,boundary='closed'):return add('s_'+k,'structure',rs,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
struct('names',['11a:15','11a:16'],'Distinct Ahasuerus-name interpretations')
struct('identity',['11a:17','11a:18'],'Repeated identity wording: wickedness, righteousness and humility')
struct('accession',['11a:19'],'Rav self-accession and two evaluative versions')
struct('extent',['11a:20','11a:21'],'Two unresolved Rav/Shmuel geography alternatives and parallel Solomon verse')
struct('number',['11a:22'],'Rav Hisda staged province count, objection and redundancy answer')
struct('universal',['11a:23','11a:24']+['11b:'+str(i) for i in range(1,6)],'Three universal rulers and proposed counterexamples')
S=struct('chronology',['11b:'+str(i) for i in range(6,11)],'Ahasuerus confidence and Belshazzar erroneous calculation; continuation required','open_right')
notes={
'11a:15':'Rav name interpretation: brother/peer of the head refers to Nebuchadnezzar. Nebuchadnezzar killed/destroyed; Ahasuerus intended killing/destruction. Daniel head proof and Ezra accusation proof distinct. Embedded proofs have named scope but unmarked voice; no biological sibling fact inferred.',
'11a:16':'Shmuel blackened faces, Yohanan aching head remembrance, Hanina impoverishment are three named name interpretations. Hanina tax verse proof stays within scope with unmarked historical voice. No mutual refutation or exclusive answer-set closure.',
'11a:17':'Four separate הוא identity occurrences: Ahasuerus, Esau, Dathan/Abiram, Ahaz consistently wicked. Preserve all source repetitions rather than a single generic identity claim.',
'11a:18':'Three contrasting identity occurrences: Abraham righteousness; Aaron/Moses righteousness; David continued smallness explained as humility before greater Torah/wisdom both youth and kingship. No literal perpetual minor age inferred.',
'11a:19':'Rav says self-accession; anonymous אמרי לה versions praise unmatched suitability or condemn unfitness overcome by money. Both versions retained; not two attributed Rav retractions.',
'11a:20':'Explicit Rav/Shmuel חד אמר/וחד אמר: India/Cush opposite ends versus neighboring exemplars of whole-world rule. Named order does not identify holders; no resolution in read continuation.',
'11a:21':'Separate Rav/Shmuel anonymous-order pair for Tiphsah/Gaza; distant endpoints versus neighboring exemplars. Explicit כיוצא analogy to prior passage; do not transfer anonymous holder identity across occurrences.',
'11a:22':'Hisda stages7/20/100; Amram137-year objection asks analogous derivation. Answer provincial count redundant after India/Cush; למה לי rhetorical question supports extra wording as derivational license.',
'11a:23':'Baraita three universal rulers Ahab/Ahasuerus/Nebuchadnezzar; Ahab search/oath verse and rhetorical how could he impose oath support power. Not a fresh named assertion by biblical Elijah outside citation.',
'11a:24':'Nebuchadnezzar yoke verse supports universal list; Ahasuerus refers back to established extent. Both proofs distinct; list challenged next rather than immediately final exhaustive history.',
'11b:1':'Mnemonic שסדך not extra ruler. Explicit no others/Solomon objection; answer reign did not continue fully. Subsequent2 challenges fit under restoration version.',
'11b:2':'Two Solomon versions king/commoner versus king/commoner/king. Challenge targets1 answer under restored-king version. New answer Solomon reigned above and below, supported divine throne verse; retain first answer and its limited applicability.',
'11b:3':'Sennacherib counterexample with boast of conquered lands; response Jerusalem remained unconquered. Do not treat boast as final validated universal reign.',
'11b:4':'Darius worldwide letter counterexample; response seven excluded, proof120satraps. Preserve seven count as passage assertion without silently equating independent world inventories.',
'11b:5':'Cyrus all kingdoms claim challenged as counterexample; reply self-praise only. Same Ezra wording later12a4 has different argument use, retain occurrence distinction.',
'11b:6':'Juxtaposed כשבת and thirdyear prompts Rava מאי כשבת; means settled mind, not coronation. Ahasuerus says Belshazzar erred but he will not; self-confidence later refuted11b13–14. Do not silently endorse chronology.',
'11b:7':'מאי היא asks calculation; Jeremiah Babylon70 and Daniel desolations70 both quoted.45Nebuchadnezzar+23Evil-merodach+2Belshazzar=70; vessel misuse narrated. Count/use repeated10 with expanded proof, same event not duplicate independent action.',
'11b:8':'מנלן asks evidence45Nebuchadnezzar; אמר מר reports exiles7/8/18/19. Fragment awaits9 alignment, do not read four separate exile episodes.',
'11b:9':'7from Jehoiakim conquest=8Nebuchadnezzar/Jehoiachin exile;18from conquest=19Nebuchadnezzar/Zedekiah exile. Master firstyear Nineveh/second Jehoiakim plus37th Jehoiachin exile Evil-merodach accession-release verse support computation. Preserve date25 and bracketed words exactly.',
'11b:10':'8+37=45;23Evil-merodach stated received tradition גמרא;2Belshazzar gives70. Belshazzar wrongly infers no redemption and repeats vessel-use event. Read11b11–12a4: death, Ahasuerus revised error, partial years and visitation distinction; keep explicit open tail.'}
for ref in refs:add('u_'+ref.replace(':','_'),'utterances',[ref],dict(textual_voice='Named reports and/or unmarked explanatory voice; see scoped attributions and native uncertainties',discourse_role=notes[ref],composition='composite'))
for k,rs,name,scope in [('rav15',['11a:15'],'רב','Ahasuerus name interpretation; embedded explanation/proof may continue Rav or editorial voice'),('shmuel16',['11a:16'],'שמואל','Blackened faces interpretation only'),('yohanan16',['11a:16'],'רבי יוחנן','Remembering him induces head-pain expression'),('hanina16',['11a:16'],'רבי חנינא','Poverty interpretation; proof voice unmarked'),('rav19',['11a:19'],'רב','Self-accession teaching, not resolved holder of praise/blame variants'),('hisda',['11a:22'],'רב חסדא','7/20/100 staged reading; subsequent questions and answer unmarked'),('rava',['11b:6'],'רבא','כשבת means settled mind; explanatory narrative voice unmarked')]:at(k,rs,name,scope)
for ref in ['11a:17','11a:18','11a:19','11a:22','11a:23','11a:24']+['11b:'+str(n) for n in range(1,11)]:at('frame_'+ref.replace(':','_'),[ref],'unmarked discourse','No independently named speaker for connective narration; nearby named scope not proof of historical voice','anonymous',candidates=[])
at('baraita',['11a:23'],'תנו רבנן','Three-ruler inventory','collective',candidates=['anonymous baraita'])
at('master',['11b:8','11b:9'],'אמר מר','Received exile/conquest chronology cited, no named master supplied','quoted_authority',candidates=['unnamed cited master'])
at('belshazzar',['11b:6','11b:10'],'בלשצר','Royal mistaken calculation contrasted with Ahasuerus; report not endorsed','quoted_authority')
at('ahas',['11b:6'],'Ahasuerus via אמר','Royal self-confidence quoted within narrative','quoted_authority')
unc=['Named exposition scope established; embedded proof/explanation has no marked speaker switch. Named continuation and anonymous editorial voice remain alternatives.']
def proof(k,rs,t,scope):return cl(k,rs,t,holder=scope+' (scope; named continuation or anonymous editorial voice unresolved)',u=unc)
C15=cl('head',['11a:15'],'Rav interprets Ahasuerus as brother and peer of the head.',holder='רב',u=['Interpretive comparison, not established literal sibling relationship.'])
C15a=proof('nebuch',[('11a:15','אחיו של ראש אחיו של נבוכדנצר הרשע שנקרא ראש')],'The head is Nebuchadnezzar the wicked.','Rav name exposition')
C15b=proof('gold',[('11a:15','שנאמר (דניאל ב, לח) אנת הוא רישא די דהבא')],'Daniel head of gold wording supports Nebuchadnezzar identification.','Rav name exposition');e('gold',['11a:15'],C15b,C15a,'support');e('head',['11a:15'],C15a,C15,'qualification')
C15c=proof('kill',[('11a:15','הוא הרג הוא ביקש להרוג')],'Nebuchadnezzar killed; Ahasuerus sought to kill.','Rav name exposition');e('kill',['11a:15'],C15c,C15,'support')
C15d=proof('destroy',[('11a:15','הוא החריב הוא ביקש להחריב')],'Nebuchadnezzar destroyed; Ahasuerus sought destruction.','Rav name exposition');e('destroy',['11a:15'],C15d,C15,'support')
C15e=proof('accuse',[('11a:15','שנאמר (עזרא ד, ו) ובמלכות אחשורוש בתחלת מלכותו כתבו שטנה על יושבי יהודה וירושלם')],'Accusation against Judah/Jerusalem at beginning of Ahasuerus reign supplies support.','Rav name exposition');e('accuse',['11a:15'],C15e,C15d,'support')
cl('black',[('11a:16','ושמואל אמר שהושחרו פניהם של ישראל בימיו כשולי קדרה')],'Shmuel interprets name through Israel faces blackened like pot bottoms in his days.',holder='שמואל')
cl('ache',[('11a:16','ורבי יוחנן אמר כל שזוכרו אמר אח לראשו')],'Yohanan interprets name through everyone remembering him saying ah to the head.',holder='רבי יוחנן')
C16=cl('poor',[('11a:16','ורבי חנינא אמר שהכל נעשו רשין בימיו')],'Hanina interprets name through all becoming poor in his days.',holder='רבי חנינא')
C16b=proof('tax',[('11a:16','שנאמר (אסתר י, א) וישם המלך אחשורוש מס')],'Ahasuerus tax verse supports poverty interpretation.','Hanina exposition');e('tax',['11a:16'],C16b,C16,'support')
for k,quote,t in [('ahas','הוא אחשורוש הוא ברשעו מתחילתו ועד סופו','Ahasuerus stays wicked from beginning to end.'),('esau','(בראשית לו, מג) הוא עשו הוא ברשעו מתחילתו ועד סופו','Esau stays wicked from beginning to end.'),('dathan','(במדבר כו, ט) הוא דתן ואבירם הן ברשען מתחילתן ועד סופן','Dathan and Abiram stay wicked from beginning to end.'),('ahaz','(דברי הימים ב כח, כב) הוא המלך אחז הוא ברשעו מתחילתו ועד סופו','Ahaz stays wicked from beginning to end.')]:cl('identity_'+k,[('11a:17',quote)],t)
for k,quote,t in [('abraham','(דברי הימים א א, כז) אברם הוא אברהם הוא בצדקו מתחילתו ועד סופו','Abraham stays righteous from beginning to end.'),('aaron','(שמות ו, כו) הוא אהרן ומשה הן בצדקן מתחילתן ועד סופן','Aaron and Moses stay righteous from beginning to end.'),('david','(שמואל א יז, יד) ודוד הוא הקטן הוא בקטנותו מתחילתו עד סופו','David retains smallness throughout, explained by humility rather than literal age.')]:cl('identity_'+k,[('11a:18',quote)],t)
C18a=cl('youth',[('11a:18','כשם שבקטנותו הקטין עצמו אצל מי שגדול ממנו בתורה')],'In youth David humbled himself before someone greater in Torah.')
C18b=cl('kinghumble',[('11a:18','כך במלכותו הקטין עצמו אצל מי שגדול ממנו בחכמה')],'During kingship David humbled himself before someone greater in wisdom.');e('humility',['11a:18'],C18b,'mg35d_c_identity_david','qualification');e('analogyhumble',['11a:18'],C18a,C18b,'analogy')
C19=cl('selfking',[('11a:19','המולך אמר רב שמלך מעצמו')],'Rav interprets reigning as becoming king by himself.',holder='רב')
C19a=cl('praise',[('11a:19','אמרי לה לשבח דלא הוה איניש דחשיב למלכא כוותיה')],'One version praises him: nobody was as worthy of kingship.',holder='anonymous praise version',u=['Alternative version, not resolved against blame version.'])
C19b=cl('blame',[('11a:19','ואמרי לה לגנאי דלא הוה חזי למלכותא וממונא יתירא הוא דיהב וקם')],'Another version blames him: unfit for kingship, he obtained it with substantial money.',holder='anonymous blame version',u=['Alternative version, not a reported retraction.']);e('praise',['11a:19'],C19a,C19,'qualification');e('blame',['11a:19'],C19b,C19,'qualification')
for n,left,right in [(20,'הודו','כוש'),(21,'תפסח','עזה')]:
 ref='11a:'+str(n);at('pair'+str(n),[ref],'רב ושמואל חד אמר ... וחד אמר','Two views; named assignment remains unresolved, order not evidence','position_holder',candidates=['רב','שמואל'])
 c1=cl('distant'+str(n),[ref],left+' and '+right+' are at opposite ends of the world.',holder='רב or שמואל unresolved',u=['No view-by-name-order assignment; no identifying continuation found.'])
 c2=cl('adjacent'+str(n),[ref],left+' and '+right+' are adjacent; ruling them illustrates ruling the whole world.',holder='רב or שמואל unresolved',u=['Separate anonymous-order occurrence; no cross-passage assignment inferred.'])
 for x in recs:
  if x['layer']=='positions' and x['content']['claim_id'] in [c1,c2]:x['content']['holder_candidates']=['רב','שמואל']
 e('different'+str(n),[ref],c2,c1,'distinction')
e('parallel_distant',['11a:21'],'mg35d_c_distant21','mg35d_c_distant20','analogy');e('parallel_adjacent',['11a:21'],'mg35d_c_adjacent21','mg35d_c_adjacent20','analogy')
C22=cl('stages',[('11a:22','אמר רב חסדא בתחילה מלך על שבע ולבסוף מלך על עשרים ולבסוף מלך על מאה')],'Hisda interprets7,20,100as successive extents of reign.',holder='רב חסדא')
Q22=q('amram',[('11a:22','אלא מעתה (שמות ו, כ) ושני חיי עמרם שבע ושלשים ומאת שנה מאי דרשת ביה')],'Would the same reading require a derivation from Amram137years?');e('amram',['11a:22'],Q22,C22,'objection')
C22b=cl('redundant',[('11a:22','שאני הכא דקרא יתירא הוא')],'This case differs because the verse wording is redundant.');e('redundantanswer',['11a:22'],C22b,Q22,'answer')
Q22b=q('needcount',[('11a:22','מכדי כתיב מהודו ועד כוש שבע ועשרים ומאה מדינה למה לי')],'Given India to Cush, why state127provinces?')
C22c=cl('derive',[('11a:22','ש"מ לדרשה')],'Conclude the additional wording licenses exposition.');e('needcount',['11a:22'],Q22b,C22b,'support');e('derive',['11a:22'],C22c,Q22b,'answer');e('derivebasis',['11a:22'],C22c,C22,'support')
C23=cl('three',[('11a:23','תנו רבנן שלשה מלכו בכיפה ואלו הן אחאב ואחשורוש ונבוכדנצר')],'Baraita lists three universal rulers: Ahab,Ahasuerus,Nebuchadnezzar.',holder='anonymous baraita',u=['List tested by subsequent counterexamples and qualifications; not independently certified universal history.'])
C23b=proof('ahabproof',[('11a:23',"אחאב דכתיב (מלכים א יח, י) חי ה' אלהיך אם יש גוי וממלכה אשר לא שלח אדוני שם לבקשך וגו'")],'Ahab searching every nation/kingdom and imposing oaths supplies support.','Three-ruler baraita/exposition');e('ahabproof',['11a:23'],C23b,C23,'support')
Q23=q('oath',[('11a:23','ואי לא דהוה מליך עלייהו היכי מצי משבע להו')],'If he did not rule them, how could he make them swear?');e('oath',['11a:23'],Q23,C23,'support')
C24=proof('nebuchproof',[('11a:24','נבוכדנצר דכתיב (ירמיהו כז, ח) והיה הגוי והממלכה אשר לא יתן את צוארו בעול מלך בבל')],'Nebuchadnezzar yoke imposed on nations/kingdoms supports inclusion.','Three-ruler exposition');e('nebuchproof',['11a:24'],C24,C23,'support')
C24b=cl('ahasproof',[('11a:24','אחשורוש הא דאמרן')],'Ahasuerus inclusion relies on the earlier account.');e('ahasproof',['11a:24'],C24b,C23,'support')
Q1=q('solomon',['11b:1'],'Are there no others? What of Solomon?');e('solomon',['11b:1'],Q1,C23,'objection')
C1=cl('notlast',[('11b:1','לא סליק מלכותיה')],'His reign did not persist fully.',u=['Answer challenged under king-commoner-king version next; retain limited first answer.']);e('notlast',['11b:1'],C1,Q1,'answer')
Q2=q('restored',['11b:2'],'The answer fits king then commoner; what under king-commoner-king?');e('restored',['11b:2'],Q2,C1,'objection')
C2a=cl('versionone',[('11b:2','הניחא למ"ד מלך והדיוט')],'One cited view gives Solomon king then commoner.',holder='unnamed opinion',u=['Unidentified author; alternative narrative retained.'])
C2b=cl('versiontwo',[('11b:2','אלא למ"ד מלך והדיוט ומלך')],'Another cited view gives Solomon king,commoner,king.',holder='unnamed alternative opinion')
C2c=cl('abovebelow',[('11b:2','שלמה מילתא אחריתי הוה ביה שמלך על העליונים ועל התחתונים')],'Solomon is a different case: he ruled upper and lower realms.');e('abovebelow',['11b:2'],C2c,Q2,'answer');e('solomonclass',['11b:2'],C2c,C23,'qualification')
C2d=cl('throne',[('11b:2',"שנאמר (דברי הימים א כט, כג) וישב שלמה על כסא ה'")],'Solomon sitting on God throne is the cited support.');e('throne',['11b:2'],C2d,C2c,'support')
Q3=q('sennacherib',['11b:3'],'What of Sennacherib, whose verse claims none of the lands gods rescued them?');e('sennacherib',['11b:3'],Q3,C23,'objection')
C3=cl('jerusalem',[('11b:3','הא איכא ירושלים דלא כבשה')],'Jerusalem remained unconquered.');e('jerusalem',['11b:3'],C3,Q3,'answer')
Q4=q('darius',['11b:4'],'What of Darius writing to all peoples/nations/languages across the earth?');e('darius',['11b:4'],Q4,C23,'objection')
C4a=cl('seven',[('11b:4','הא איכא שבע דלא מלך עלייהו')],'Seven remained outside his reign.')
C4b=cl('satraps',[('11b:4','דכתיב (דניאל ו, ב) שפר קדם דריוש והקים על מלכותא לאחשדרפניא מאה ועשרין')],'Darius appointing120satraps is the cited proof.');e('seven',['11b:4'],C4a,Q4,'answer');e('satraps',['11b:4'],C4b,C4a,'support')
Q5=q('cyrus',['11b:5'],'What of Cyrus claiming all earthly kingdoms granted to him?');e('cyrus',['11b:5'],Q5,C23,'objection')
C5=cl('boast',[('11b:5','התם אשתבוחי הוא דקא משתבח בנפשיה:')],'There he is merely praising himself.');e('boast',['11b:5'],C5,Q5,'answer')
Q6=q('sitting',[('11b:6','מאי כשבת')],'What does כשבת mean in conjunction with third regnal year?')
C6=cl('settled',[('11b:6','לאחר שנתיישבה דעתו')],'After his mind became settled.',holder='רבא');e('settled',['11b:6'],C6,Q6,'answer')
C6b=cl('confident',[('11b:6','אמר בלשצר חשב וטעה אנא חשיבנא ולא טעינא')],'Ahasuerus says Belshazzar calculated wrongly but he will calculate without error.',holder='Ahasuerus quoted in explanatory narrative',u=['Royal self-assessment later rejected11b13–14; unmarked narrative voice within Rava exposition.']);e('confident',['11b:6'],C6b,C6,'support')
Q7=q('calculation',[('11b:7','מאי היא')],'What was the calculation?')
C7a=cl('babylon70',[('11b:7','דכתיב (ירמיהו כט, י) כי לפי מלאת לבבל שבעים שנה אפקוד אתכם')],'Jeremiah quotes visitation after seventy years for Babylon.')
C7b=cl('ruins70',[('11b:7','וכתיב (דניאל ט, ב) למלאות לחרבות ירושלם שבעים שנה')],'Daniel quotes completion of seventy years for Jerusalem desolations.',u=['Different starting reference later explicitly distinguished; do not collapse with Babylon70.'])
C7c=cl('sumfirst',[('11b:7','חשוב ארבעין וחמש דנבוכדנצר ועשרים ותלת דאויל מרודך ותרתי דידיה הא שבעים')],'Belshazzar count is45Nebuchadnezzar+23Evil-merodach+2his own=70.',holder='Belshazzar calculation as narrated',u=['Arithmetic preserved; inference of failed redemption is mistaken, not endorsed.'])
e('sumanswer',['11b:7'],C7c,Q7,'answer')
C7d=cl('usefirst',[('11b:7','אפיק מאני דבי מקדשא ואשתמש בהו')],'Belshazzar brought out and used Temple vessels.',u=['Narrated first occurrence; repeated11b10 after expanded proof is same event, not second independent act.'])
Q8=q('fortyfive',[('11b:8','ונבוכדנצר מנלן דארבעין וחמש שנין מלך')],'How is Nebuchadnezzar45-year reign established?');e('fortyfivequestion',['11b:8'],Q8,C7c,'qualification')
C8=cl('exilecounts',[('11b:8','דאמר מר גלו בשבע גלו בשמונה גלו בשמונה עשרה גלו בתשע עשרה')],'Cited master lists exile in7,8,18,19.',holder='unnamed cited master',u=['Next segment aligns pairs to two dating systems; not four independent exiles.']);e('counts',['11b:8'],C8,Q8,'answer')
C9a=cl('jehoiachin',[('11b:9','גלו בשבע לכיבוש יהויקים גלות יהויכין שהיא שמונה לנבוכדנצר')],'Jehoiachin exile:7from Jehoiakim conquest equals Nebuchadnezzar8.')
C9b=cl('zedekiah',[('11b:9','גלו בשמונה עשרה לכיבוש יהויקים גלות צדקיהו שהיא תשע עשרה לנבוכדנצר')],'Zedekiah exile:18from Jehoiakim conquest equals Nebuchadnezzar19.')
e('align7',['11b:9'],C9a,C8,'qualification');e('align18',['11b:9'],C9b,C8,'qualification')
C9c=cl('conquests',[('11b:9','דאמר מר שנה ראשונה כיבש נינוה שניה כיבש יהויקים')],'Cited master: first year Nineveh conquered; second year Jehoiakim conquered.',holder='unnamed cited master');e('conquests7',['11b:9'],C9c,C9a,'support');e('conquests18',['11b:9'],C9c,C9b,'support')
C9d=cl('release',[('11b:9','וכתיב (ירמיהו נב, לא) ויהי בשלשים ושבע שנה לגלות יהויכין מלך יהודה בשנים עשר חדש בעשרים וחמשה לחדש נשא אויל מרודך מלך בבל [בשנת מלכותו] את ראש יהויכין מלך יהודה ויוצא אותו מבית הכלא')],'Quoted verse places Evil-merodach release of Jehoiachin in exile year37,month12,day25,with bracketed accession-year wording preserved.')
C10a=cl('fortyfive',[('11b:10','תמני ותלתין ושבע הרי ארבעין וחמש דנבוכדנצר')],'8+37 yields45Nebuchadnezzar years.');e('releaseproof',['11b:10'],C9d,C10a,'support');e('exilebase',['11b:10'],C9a,C10a,'support');e('fortyfiveanswer',['11b:10'],C10a,Q8,'answer')
C10b=cl('twentythree',[('11b:10','ועשרין ותלת דאויל מרודך גמרא')],'Evil-merodach23years is received tradition, not a further scriptural proof.')
C10c=cl('sumrepeat',[('11b:10','ותרתי דידיה הא שבעין')],'Adding Belshazzar own2years gives70 again.');e('sum45',['11b:10'],C10a,C10c,'support');e('sum23',['11b:10'],C10b,C10c,'support')
C10d=cl('noredemption',[('11b:10','אמר השתא ודאי תו לא מיפרקי')],'Belshazzar concludes they certainly will no longer be redeemed.',holder='Belshazzar quoted',u=['Mistaken royal inference: continuation narrates his death and later corrects chronology; not final narrator ruling.']);e('royalinference',['11b:10'],C10c,C10d,'support',u=['Represents the royal argument, not endorsed inference.'])
C10e=cl('userepeat',[('11b:10','אפיק מאני דבי מקדשא ואשתמש בהו')],'Belshazzar vessel use is narrated again after calculation proof.',u=['Repeated account of same event as11b7; no extra independent act.'])
coverage=[]
for ref in refs:
 sid=ev(ref)['segment_id']
 for layer in r.LAYERS:
  ids=[x['id'] for x in recs if (x['layer']==layer or layer=='reconciliation') and any(v['segment_id']==sid for v in x['evidence'])]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=notes[ref]+(' All seven layer inventories and continuation checked.' if layer=='reconciliation' else ' '+layer+(': local findings represented.' if ids else ': no additional explicit feature beyond source content described above.'))))
p=dict(schema_version=r.VERSION,tractate=j['tractate'],owner='/root/bava_kamma_owner',epoch=2,source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],execution=dict(route='interactive_agent',agent_id='/root/bava_kamma_owner',model_id=None),records=recs,coverage=coverage,open_tails=old['open_tails']+[S])
assert len({x['id'] for x in recs})==len(recs)
r.immutable(out/'proposal.json',r.encoded(p));ph=r.sha((out/'proposal.json').read_bytes());candidate=r.validate_apply(old,p,ss,j);candidate['proposals']=old['proposals']+[ph];sh=r.sha(r.encoded(candidate));r.immutable(out/'candidate_snapshot.json',r.encoded(candidate))
now=datetime.now(timezone.utc).isoformat()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'};hashes={k:digest(v) for k,v in active.items()};obs=[]
for cell in coverage:
 if cell['layer']!='reconciliation' and cell['record_ids'] and cell['extraction_result']!='abstained_ambiguous':continue
 sid=cell['segment_id'];row=ss[sid];ref=row['ref'].replace('Megillah ','');layer=cell['layer'];scoped={k:v for k,v in active.items() if any(e['segment_id']==sid for e in v['evidence'])};matched={k:hashes[k] for k,v in scoped.items() if layer=='reconciliation' or v['layer']==layer}
 assessment=notes[ref]
 if not matched:
  if ref=='10b:30':assessment+=' This fragment names the introducing authority and announces a source, but the substantive verse, timing question and answer occur11a:1. No separate '+layer+' proposition is supplied by the introduction alone.'
  elif layer=='questions':assessment+=' This exact source segment gives a declarative exposition, mapping, cited proof or resolution; it contains no new explicit interrogative or rhetorical challenge.'
  elif layer=='edges':assessment+=' No further explicit argument relation is supplied between this opening verse/mapping and another claim in this segment. Common prologue scope is retained, but adjacency to different speakers is not an objection.'
  else:assessment+=' No additional distinct feature of this layer occurs in this exact source fragment.'
 finding=dict(kind='source_pass_observation',observer_id='/root/bava_kamma_owner',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,coverage_cell_sha256=digest(dict(cell,proposal_execution=p['execution'])),segment_id=sid,layer=layer,start=0,end=len(row['text']),quote=row['text'],observed_features=[notes[ref]],limitations='Producer first reading, no rolling block01 reader labels accessed. Prior qualified acceptances remain; contextual pages yield no extra core credit. Independent comparison and admission pending.',observations=[dict(observation_id='mg35d_obs_'+ref.replace(':','_')+'_'+layer,source_spans=[dict(segment_id=sid,start=0,end=len(row['text']),quote=row['text'])],feature_kind='reasoning' if layer=='reconciliation' else 'other_explicit_source_feature',assessment=assessment,disposition='represented' if matched else 'not_applicable_to_layer',record_hashes=matched)],pass_disposition='complete_no_additional_omission')
 if layer=='reconciliation':finding.update(checked_layers=r.LAYERS[:-1],checked_record_hashes={k:hashes[k] for k in scoped})
 path=out/'observations'/(ref.replace(':','_')+'_'+layer+'.json');r.immutable(path,r.encoded(finding));obs.append(dict(segment_id=sid,layer=layer,source_pass_evidence=dict(path=path.relative_to(out).as_posix(),sha256=r.sha(path.read_bytes()))))
r.immutable(out/'production_observations.json',r.encoded(dict(kind='source_omission_pass',job_id='bavli_megillah',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,frozen_at=now,cells=obs,core_refs=['Megillah '+ref for ref in refs],reader_output_access='none',status='producer_first_reading_pending_independent_comparison')))
inherited=r.read(out.parent/'megillah_cycle3_detached_20261203/promotion_20261203/RESULT.json')
contextrefs=['11a:14']+['11b:'+str(n) for n in range(11,15)]+['12a:'+str(n) for n in range(1,6)]
deps=dict(kind='detached_dependency_inventory',base_snapshot_sha256=base,proposal_sha256=ph,candidate_snapshot_sha256=sh,frozen_at=now,core_ids=[ev(x)['segment_id'] for x in refs],core_refs=['Megillah '+ref for ref in refs],source_sha256=j['source_sha256'],new_records=[dict(record_id=x['id'],record_sha256=hashes[x['id']],layer=x['layer'],source_ids=sorted(set(v['segment_id'] for v in x['evidence'])),dependencies=sorted(set(x['links']+([x['content']['claim_id']] if x['layer']=='positions' else [])+([x['content']['source_id'],x['content']['target_id']] if x['layer']=='edges' else []))),uncertainty=x['uncertainty']) for x in recs],external_record_dependencies={},context_only_source_spans=[dict(ref='Megillah '+ref,**ev(ref)) for ref in contextrefs],source_read_log=dict(read_refs=['Megillah 11a:'+str(n) for n in range(14,25)]+['Megillah 11b:'+str(n) for n in range(1,15)]+['Megillah 12a:'+str(n) for n in range(1,6)],extra_core_credit=0,reason='Read through chronological resolution and next Cyrus exposition to check continuity. Prior producer context exposure11a15–24 disclosed in START_ACK; this is not fresh independent reader work.'),context_requirements=[dict(core_ref='Megillah 11b:10',dependency='11b11 narrates Belshazzar death;11b12 Ahasuerus revised calculation;11b13 says he also erred and should count Jerusalem ruins;11b14 partial years;12a1 supporting baraita;12a2 Daniel error;12a3 apparent verse conflict;12a4 Babylon date for visitation only. Royal confidence not endorsed.'),dict(core_refs=['Megillah 11a:20','Megillah 11a:21'],dependency='Read continuation through12a5 gives no identifying attribution for either חד אמר pair; retain unresolved Rav/Shmuel assignments separately.')],preserved_base_open_tails=old['open_tails'],added_open_tails=[S],tail_interpretation='Chronology remains open-right at11b10; outside-core resolution preserved as dependency/uncertainty, no extra native core records.',parallel_candidates=[dict(source=C7d,target=C10e,type='same_narrated_event_repeated_after_derivation',collapse=False),dict(source=C7c,target=C10c,type='repeated_calculation_with_expanded_proof',collapse=False),dict(source='mg35d_c_distant20',target='mg35d_c_distant21',type='explicit_analogous_verse_exposition_unresolved_holders',collapse=False),dict(source='mg35d_c_adjacent20',target='mg35d_c_adjacent21',type='explicit_analogous_verse_exposition_unresolved_holders',collapse=False)],inherited_qualifications=inherited,canonical_mutation_authorized=False,independent_reader_output_access='none')
r.immutable(out/'dependencies.json',r.encoded(deps));freeze=dict(kind='detached_producer_freeze',frozen_at=now,base_snapshot_sha256=base,proposal_sha256=ph,production_observations_sha256=r.sha((out/'production_observations.json').read_bytes()),dependency_inventory_sha256=r.sha((out/'dependencies.json').read_bytes()),candidate_snapshot_sha256=sh,authorization_sha256=authsha,independent_reader_output_access='none',canonical_promotion=False,core_count=20,coverage_cells=160,start_ack_sha256=r.sha((out/'START_ACK.json').read_bytes()))
r.immutable(out/'FREEZE.json',r.encoded(freeze));print(json.dumps(freeze));print('records',len(recs),'observations',len(obs))
