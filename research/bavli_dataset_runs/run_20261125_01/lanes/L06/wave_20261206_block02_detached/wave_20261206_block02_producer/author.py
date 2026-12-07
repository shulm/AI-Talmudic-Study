import sys,pathlib,json,hashlib
from datetime import datetime,timezone
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
out=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/wave_20261206_block02_producer');job=out.parent/'bavli_megillah';authpath=out.parent/'wave_20261206_block02_lead/authority.json';authsha='97b7d6349a2fbc0995563627ce31a7ce1d132d72e02c6f1a4203c117e4ee84eb';assert r.sha(authpath.read_bytes())==authsha;auth=r.read(authpath)
j,ss=r.load(job);old=r.current(job);base=auth['base_snapshot_sha256'];assert r.sha(r.encoded(old))==base;r.authorize(job,**auth['owner']);br={x['ref']:x for x in ss.values()};refs=[x.replace('Megillah ','') for x in auth['core_refs']];recs=[]
for sid,ref,h in zip(auth['core_ids'],auth['core_refs'],auth['core_text_sha256']):assert ss[sid]['ref']==ref and ss[sid]['text_sha256']==h
r.immutable(out/'authority.json',authpath.read_bytes())
def ev(ref):
 quote=None
 if isinstance(ref,tuple):ref,quote=ref
 x=br['Megillah '+ref];a=x['text'].index(quote) if quote is not None else 0;b=a+len(quote) if quote is not None else len(x['text']);return dict(segment_id=x['id'],start_char=a,end_char=b,quote=x['text'][a:b])
def add(k,l,rs,c,links=None,u=None,origin='source_paraphrase'):
 rid='mg36d_'+k;recs.append(dict(id=rid,layer=l,evidence=[ev(x) for x in rs],content=c,origin=origin,uncertainty=u or [],links=links or []));return rid
def cl(k,rs,p,holder='unmarked discourse voice; historical identity unestablished',conds=None,u=None,mode='asserted'):
 c=add('c_'+k,'claims',rs,dict(proposition=p,conditions=conds or [],scope='Local quoted or interpretive aggadic exposition; not independent historical verification',assertion_mode=mode),u=u)
 add('p_'+k,'positions',rs,dict(holder_candidates=[holder],claim_id=c,question_id=None,conditions=conds or [],local_status=mode+' in the specified exposition/version'),links=[c],u=u);return c
def q(k,rs,t):return add('q_'+k,'questions',rs,dict(formulation=t,question_origin='explicit',conditions=[],answer_set_status='unreviewed_alternatives'))
def e(k,rs,a,b,rel,u=None):return add('e_'+k,'edges',rs,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),links=[a,b],u=u)
def at(k,rs,name,scope,role='speaker',chain=None,candidates=None):return add('a_'+k,'attributions',rs,dict(surface=name,role=role,candidates=candidates if candidates is not None else [name],scope=scope,transmission_chain=chain or []))
def struct(k,rs,title,boundary='closed'):return add('s_'+k,'structure',rs,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
S=struct('chronology',refs[:8],'Completion of chronological objection, partial years and visitation distinction','open_left');e('chronology_join',['11b:11'],S,'mg35d_s_chronology','continuation')
struct('cyrus',['12a:5'],'Cyrus and Messiah complaint exposition')
struct('persiamedia',['12a:6'],'Reciprocal Persia/Media royal-governor pact')
struct('vestments',['12a:7'],'Priestly vestment interpretation by shared honor/glory wording')
struct('wise',['12a:8'],'Unresolved Rav/Shmuel wise/foolish banquet sequencing')
struct('students',['12a:9','12a:10'],'Students and Shimon ben Yohai: feast, image and apparent decree')
struct('seating',['12a:11'],'Three banquet-space accounts')
struct('textiles',['12a:12'],'Hur and karpas glosses')
struct('beds',['12a:13'],'Judah/Nehemiah explicit bed-allocation objection')
struct('stones',['12a:14'],'Assi stone description and scriptural support')
struct('dar',['12a:15'],'Rav,Shmuel and Ishmael school explanations of dar/soharet')
struct('vessels',['12a:16'],'Vessel wording rebuke and older wine interpretation')
notes={
'11b:11':'Daniel rebuke matches Belshazzar vessel misuse; same-night death and Darius age62 succession separately quoted. No single inferred causal claim replaces three occurrences.',
'11b:12':'Ahasuerus claims better count: not reign but Babylon exile. Question Babylon meaning and eight-year shortfall, substitutions1Belshazzar+5Darius/Cyrus+2self; mistaken no-redemption inference, separate vessel misuse and Vashti death. Same formula as prior Belshazzar but different king/event.',
'11b:13':'Explicit objection says his calculation looks right; reply says he too erred, should count Jerusalem desolations. Corrects royal confidence, not arithmetic alone.',
'11b:14':'Questions eleven-year shortfall versus fourteen-year reign and continued construction halt; Rava answers partial years. Parenthetical חדיסר retained, no silent harmonization.',
'12a:1':'Baraita another year for Babylon completed by Darius supports partial-year answer; Darius not silently equated with every earlier Darius occurrence.',
'12a:2':'Rava includes Daniel among mistaken calculators; inference from בינותי wording. Exact scope of error not overexpanded beyond local claim; embedded proof voice can continue Rava or be editorial.',
'12a:3':'ממ challenges mismatch Babylon versus Jerusalem desolation seventy-year verses. Both repeated scripture occurrences separately retained, no collapsed date.',
'12a:4':'Rava answers Babylon wording for visitation alone; Cyrus commissioned building verse supports distinction from complete rebuilding/return chronology. Preserve reused Ezra verse as separate occurrence from boasting11b5.',
'12a:5':'Nahman bar Rav Hisda asks meaning of Isaiah and whether Cyrus was Messiah; answer God addresses Messiah complaining Cyrus delegated ascent instead of himself building/gathering. Preserve divine speech and Cyrus speech distinct.',
'12a:6':'Persia/Media versus Media/Persia order tension; Rava reciprocal pact if kings from us governors from you and converse. Two conditional branches explicit, not named Rav-Shmuel pair.',
'12a:7':'Yosei bar Hanina infers priestly garments from יקר תפארת/לכבוד ולתפארת shared wording. Named prologue scope not proof every connective proofword is independently spoken by him.',
'12a:8':'Rav/Shmuel wise versus foolish unnamed-order pair; wise rationale distant first/local can placate anytime, foolish local first for support if outsiders rebel. No author assignment by name order; no resolving continuation.',
'12a:9':'Students ask Shimon ben Yohai reason threatened destruction (euphemism enemies of Israel). He invites response; feast answer challenged as Shushan-only, requests his answer, image-worship answer. Rejected insufficient general explanation retained.',
'12a:10':'Students objection divine favoritism; Shimon answers outward compliance met outward threat; not-from-heart verse supports. No independent final claim catastrophe occurred; apparent decree qualified.',
'12a:11':'Rav/Shmuel two anonymous-order seating accounts: status matching versus progressive relocation; baraita third account courtyard with two entrances. All three distinct without forced same speaker matching.',
'12a:12':'מאי חור explicit lexical question; Rav חרי חרי retained with lexical uncertainty; Shmuel white fine wool spread; Yosei bar Hanina karpas as patterned cushions. No Rav Assi confusion.',
'12a:13':'Judah assigns silver/gold by status; Nehemiah explicitly objects envy then proposes silver beds with gold feet. Retain original position and objection, no erased first reading.',
'12a:14':'Rav Assi (not Rav) describes stones שמתחוטטות על בעליהן with Zechariah support. Literal unusual gloss kept uncertain; no unsupported precise mineral identification.',
'12a:15':'Rav דרי דרי lexical gloss uncertain; Shmuel named dara sea-city gem illuminating banquet; Ishmael school commercial freedom interpretation. Named alternatives not identical propositions or silently harmonized.',
'12a:16':'משונים מיבעי ליה wording challenge; Rava reports heavenly voice first ones perished over vessels/you repeat, then separate Rav older-wine-for-each-person claim. Wineרב adjective and Rav speaker distinguished; no accidental attribution to Rava.'}
for ref in refs:add('u_'+ref.replace(':','_'),'utterances',[ref],dict(textual_voice='Scoped named statements, quotations and unmarked explanatory discourse; exact embedded proof voice may remain unresolved',discourse_role=notes[ref],composition='composite'))
for k,rs,name,scope in [('rava14',['11b:14'],'רבא','Partial years answer'),('rava2',['12a:2'],'רבא','Daniel error claim'),('rava4',['12a:4'],'רבא','Visitation distinction'),('nahman',['12a:5'],'רב נחמן בר רב חסדא','Isaiah exposition; distinct from Rav Nahman bar Yitzhak'),('rava6',['12a:6'],'רבא','Reciprocal Persia/Media pact'),('yosei7',['12a:7'],'רבי יוסי בר חנינא','Priestly garments claim'),('shimon',['12a:9','12a:10'],'רשב"י','Teacher dialogue answers and challenge'),('rav12',['12a:12'],'רב','חר role gloss only'),('shmuel12',['12a:12'],'שמואל','White wool interpretation'),('yosei12',['12a:12'],'רבי יוסי בר חנינא','Karpas cushions'),('judah',['12a:13'],'רבי יהודה','Status bed allocation'),('nehemiah',['12a:13'],'רבי נחמיה','Envy objection and alternative construction'),('assi',['12a:14'],'רב אסי','Stone gloss; not Rav himself'),('rav15',['12a:15'],'רב','דרי דרי'),('shmuel15',['12a:15'],'שמואל','Illuminating dara stone'),('rava16',['12a:16'],'רבא','Reports heavenly rebuke'),('rav16',['12a:16'],'רב','Wine older than recipient')]:at(k,rs,name,scope)
at('students',['12a:9','12a:10'],'תלמידיו','Students questions, proposed feast explanation and followup','collective',candidates=['students of Rabbi Shimon ben Yohai'])
at('ishmael',['12a:15'],'דבי רבי ישמעאל','Commercial freedom interpretation','collective',candidates=['school of Rabbi Ishmael'])
at('baraita1',['12a:1'],'תניא נמי הכי','Chronology supporting baraita','collective',candidates=['anonymous baraita'])
at('baraita11',['12a:11'],'במתניתא תנא','Courtyard and two entrances account','collective',candidates=['anonymous baraita'])
at('ahas',['11b:12'],'אמר','Ahasuerus inferred from established discourse subject; mistaken royal claims','quoted_authority',candidates=['Ahasuerus in narrative context'])
at('daniel',['11b:11'],'דניאל','Rebuke quotation','quoted_authority')
at('heaven',['12a:16'],'בת קול','Quoted voice within Rava report','quoted_authority')
for ref in ['11b:11','11b:12','11b:13','11b:14','12a:3']:at('unmarked_'+ref.replace(':','_'),[ref],'unmarked explanatory discourse','Connective reasoning not assigned an authenticated historical author','anonymous',candidates=[])
def proof(k,rs,t,scope):return cl(k,rs,t,holder=scope+' (scope; named continuation or editorial voice unresolved)',u=['No marked switch identifies historical author of embedded proof; retain named-scope/editorial alternatives.'])
C11a=cl('rebuke',[('11b:11','היינו דקאמר ליה דניאל (דניאל ה, כג) ועל מרי שמיא התרוממת ולמאניא די בייתיה היתיו קדמך')],'Daniel rebukes Belshazzar for exaltation against heaven and bringing Temple vessels.',holder='Daniel quoted');e('rebukevessels',['11b:11'],C11a,'mg35d_c_userepeat','qualification')
C11b=cl('death',[('11b:11','וכתיב (דניאל ה, ל) ביה בליליא קטיל בלשאצר מלכא [כשדאי]')],'Quoted verse says Belshazzar was killed that night.')
C11c=cl('darius',[('11b:11','וכתיב (דניאל ו, א) ודריוש מדאה קבל מלכותא כבר שנין שתין ותרתין')],'Darius the Mede received kingship at age62.')
C12a=cl('confidence',[('11b:12','אמר איהו מיטעא טעי אנא חשיבנא ולא טעינא')],'Ahasuerus says the other king erred but he will not.',holder='Ahasuerus as narrated',u=['Self-assessment rejected next segment.'])
Q12a=q('reign',[('11b:12','מי כתיב למלכות בבל לבבל כתיב')],'Does it say reign of Babylon? It says Babylon.')
Q12b=q('babylon',[('11b:12','מאי לבבל')],'What does for Babylon mean?')
C12b=cl('exile',[('11b:12','לגלות בבל')],'The royal calculation interprets Babylon as Babylon exile.',holder='Ahasuerus calculation; narrated explanatory voice may be editorial');e('exileanswer',['11b:12'],C12b,Q12b,'answer');e('reignchallenge',['11b:12'],Q12a,'mg35d_c_sumfirst','objection');e('exileconfidence',['11b:12'],C12b,C12a,'support')
Q12c=q('short',[('11b:12','כמה בצירן')],'How many years are lacking?')
C12c=cl('eight',[('11b:12','תמני')],'Eight years are lacking in this calculation.');e('eight',['11b:12'],C12c,Q12c,'answer')
C12d=cl('replacement',[('11b:12','חשיב ועייל חילופייהו חדא דבלשצר וחמש דדריוש וכורש ותרתי דידיה הא שבעין')],'He substitutes1Belshazzar+5Darius/Cyrus+2his own to reach70.',holder='Ahasuerus calculation as narrated')
C12e=cl('noredemption',[('11b:12','כיון דחזי דמלו שבעין ולא איפרוק אמר השתא ודאי תו לא מיפרקי')],'When seventy elapsed without redemption, Ahasuerus concluded no redemption would follow.',holder='Ahasuerus quoted',conds=['His assumed seventy-year count elapsed without redemption'],u=['Mistaken royal conclusion, rejected next.']);e('royalsupport',['11b:12'],C12d,C12e,'support',u=['Royal inference, not endorsed.'])
C12f=cl('use',[('11b:12','אפיק מאני דבי מקדשא ואשתמש בהו')],'Ahasuerus brought out and used Temple vessels.',u=['Separate king/event from Belshazzar repeated vessel narrative in prior block.'])
C12g=cl('vashti',[('11b:12','בא שטן וריקד ביניהן והרג את ושתי')],'The narrative says Satan came and danced among them and Vashti was killed.',u=['Hebrew subject of והרג not independently resolved beyond narrative; no added mechanism.'])
Q13=q('right',['11b:13'],'But did he not calculate correctly?')
C13=cl('ruins',[('11b:13','איהו נמי מיטעא טעי דאיבעי ליה למימני מחרבות ירושלים')],'He too erred: counting should start from Jerusalem desolations.');e('ruinsanswer',['11b:13'],C13,Q13,'answer');e('ruinscorrect',['11b:13'],C13,C12b,'correction');e('confidencecorrect',['11b:13'],C13,C12a,'correction');e('noredemptioncorrect',['11b:13'],C13,C12e,'objection')
Q14a=q('remaining',[('11b:14','סוף סוף כמה בצירן (חדיסר)')],'Ultimately how much was lacking—eleven?')
Q14b=q('reignyears',[('11b:14','איהו כמה מלך ארביסר')],'How long did he reign—fourteen?')
Q14c=q('building',[('11b:14','בארביסר דידיה איבעי ליה למיבני בית המקדש אלמה כתיב (עזרא ד, כד) באדין בטילת עבידת בית אלהא די בירושלם')],'The Temple should be built in his fourteenth year; why does Ezra say work halted?');e('haltobjection',['11b:14'],Q14c,C13,'objection')
C14=cl('partial',[('11b:14','אמר רבא שנים מקוטעות הוו')],'Rava answers that the years were partial years.',holder='רבא');e('partial',['11b:14'],C14,Q14c,'answer')
C1=cl('additional',['12a:1'],'A supporting baraita gives another year for Babylon, which Darius completed.',holder='anonymous baraita');e('additional',['12a:1'],C1,C14,'support')
C2=cl('danielerror',[('12a:2','אמר רבא אף דניאל טעה בהאי חושבנא')],'Rava says Daniel too erred in this calculation.',holder='רבא')
C2b=proof('understood',[('12a:2','דכתיב (דניאל ט, ב) בשנת אחת למלכו אני דניאל בינותי בספרים מדקאמר בינותי מכלל דטעה')],'The later understanding expressed by בינותי is inferred to imply prior error.','Rava exposition');e('understood',['12a:2'],C2b,C2,'support')
Q3=q('verses',['12a:3'],'Still the verses conflict: completion for Babylon versus Jerusalem desolations.')
C3a=cl('babylonverse',[('12a:3','כתיב (ירמיהו כט, י) מלאות לבבל')],'Jeremiah says completion for Babylon.')
C3b=cl('ruinsverse',[('12a:3','וכתיב (דניאל ט, ב) לחרבות ירושלם')],'Daniel specifies Jerusalem desolations.');e('verses',['12a:3'],C3a,C3b,'objection')
C4=cl('visitation',[('12a:4','אמר רבא לפקידה בעלמא')],'Rava distinguishes the Babylon date as visitation alone.',holder='רבא');e('visitation',['12a:4'],C4,Q3,'answer');e('datequalify',['12a:4'],C4,C3a,'qualification')
C4b=proof('commission',[('12a:4',"והיינו דכתיב (עזרא א, ב) כה אמר כורש מלך פרס כל ממלכות הארץ נתן לי ה' אלהי השמים והוא פקד עלי לבנות לו בית בירושלם")],'Cyrus divine commission to build in Jerusalem supplies visitation evidence.','Rava exposition');e('commission',['12a:4'],C4b,C4,'support')
Q5a=q('isaiah',[('12a:5',"מאי דכתיב (ישעיהו מה, א) כה אמר ה' למשיחו לכורש אשר החזקתי בימינו")],'What is meant by Isaiah wording to His anointed,to Cyrus?')
Q5b=q('messiah',[('12a:5','וכי כורש משיח היה')],'Was Cyrus the Messiah?')
C5a=cl('complaint',[('12a:5','אלא א"ל הקב"ה למשיח קובל אני לך על כורש')],'God addresses Messiah with a complaint about Cyrus.',holder='God quoted within Rav Nahman bar Rav Hisda exposition');e('complaint',['12a:5'],C5a,Q5b,'answer');e('isaiahanswer',['12a:5'],C5a,Q5a,'answer')
C5b=cl('expect',[('12a:5','אני אמרתי הוא יבנה ביתי ויקבץ גליותי')],'God says He expected Cyrus himself to build His house and gather exiles.',holder='God quoted')
C5c=cl('delegate',[('12a:5','והוא אמר (עזרא א, ג) מי בכם מכל עמו ויעל:')],'Cyrus instead said whoever among the people wishes should ascend.',holder='Cyrus quoted within exposition');e('expect',['12a:5'],C5b,C5a,'support');e('delegate',['12a:5'],C5c,C5a,'support')
Q6=q('order',['12a:6'],'Persia/Media order here versus Media/Persia elsewhere: how are they reconciled?');recs[-1]['content']['question_origin']='editorial_reconstruction';recs[-1]['origin']='editorial_inference'
C6a=cl('persiaking',[('12a:6','אי מינן מלכי מינייכו איפרכי')],'If kings come from our side,governors come from yours.',holder='רבא reporting reciprocal pact',conds=['Kings from first party'])
C6b=cl('mediaking',[('12a:6','ואי מינייכו מלכי מינן איפרכי')],'If kings come from your side,governors come from ours.',holder='רבא reporting reciprocal pact',conds=['Kings from other party']);e('pact1',['12a:6'],C6a,Q6,'answer');e('pact2',['12a:6'],C6b,Q6,'answer')
C7=cl('garments',[('12a:7','א"ר יוסי בר חנינא מלמד שלבש בגדי כהונה')],'Yosei bar Hanina says this teaches Ahasuerus wore priestly garments.',holder='רבי יוסי בר חנינא')
C7b=proof('glory',[('12a:7','כתיב הכא יקר תפארת גדולתו וכתיב התם (שמות כח, ב) לכבוד ולתפארת')],'Shared glory/splendor wording links banquet display and priestly garments.','Yosei bar Hanina exposition');e('glory',['12a:7'],C7b,C7,'support')
for n in [8,11]:at('pair'+str(n),['12a:'+str(n)],'רב ושמואל חד אמר ... וחד אמר','Alternative holders not assigned by named order','position_holder',candidates=['רב','שמואל'])
C8a=cl('wise',[('12a:8','חד אמר מלך פיקח היה')],'One calls him a wise king.',holder='רב or שמואל unresolved')
C8b=cl('fool',[('12a:8','וחד אמר מלך טיפש היה')],'The other calls him a foolish king.',holder='רב or שמואל unresolved')
C8c=cl('farfirst',[('12a:8','מאן דאמר מלך פיקח היה שפיר עבד דקריב רחיקא ברישא דבני מאתיה כל אימת דבעי מפייס להו')],'Wise view: rightly invited distant people first,since locals could be placated whenever desired.',holder='holder of wise view unresolved')
C8d=cl('localfirst',[('12a:8','ומאן דאמר טיפש היה דאיבעי ליה לקרובי בני מאתיה ברישא דאי מרדו ביה הנך הני הוו קיימי בהדיה')],'Foolish view: should invite locals first so they support him if outsiders rebel.',holder='holder of foolish view unresolved',conds=['Possible rebellion by outsiders']);e('wisebasis',['12a:8'],C8c,C8a,'support');e('foolbasis',['12a:8'],C8d,C8b,'support')
Q9a=q('destruction',[('12a:9','מפני מה נתחייבו שונאיהן של ישראל שבאותו הדור כליה')],'Why did that generation of Israel incur destruction,expressed euphemistically as enemies of Israel?')
C9a=cl('invitation',[('12a:9','אמר להם אמרו אתם')],'Shimon invites the students to answer.',holder='רשב"י')
C9b=cl('feast',[('12a:9','אמרו לו מפני שנהנו מסעודתו של אותו רשע')],'Students propose enjoyment of the wicked king feast.',holder='students',u=['Teacher rejects sufficiency for worldwide threat; original answer retained.']);e('feastanswer',['12a:9'],C9b,Q9a,'answer')
Q9b=q('shushan',[('12a:9','אם כן שבשושן יהרגו שבכל העולם כולו אל יהרגו')],'Then only Shushan should face death,not the whole world.');e('shushan',['12a:9'],Q9b,C9b,'objection')
C9c=cl('request',[('12a:9','אמרו לו אמור אתה')],'Students ask the teacher to supply his answer.',holder='students')
C9d=cl('image',[('12a:9','אמר להם מפני שהשתחוו לצלם')],'Shimon answers that they bowed to the image.',holder='רשב"י');e('imageanswer',['12a:9'],C9d,Q9a,'answer')
Q10=q('favor',[('12a:10','אמרו לו וכי משוא פנים יש בדבר')],'Students ask whether this amounts to favoritism.')
C10a=cl('outwardact',[('12a:10','אמר להם הם לא עשו אלא לפנים')],'Shimon says their act was outward only.',holder='רשב"י')
C10b=cl('outwardthreat',[('12a:10','אף הקב"ה לא עשה עמהן אלא לפנים')],'God likewise acted toward them outwardly only.',holder='רשב"י');e('favoranswer',['12a:10'],C10b,Q10,'answer');e('actqualify',['12a:10'],C10a,C9d,'qualification');e('measure',['12a:10'],C10a,C10b,'analogy')
C10c=proof('heart',[('12a:10','והיינו דכתיב (איכה ג, לג) כי לא ענה מלבו:')],'Not afflicting from His heart supports outward-threat explanation.','Shimon dialogue');e('heart',['12a:10'],C10c,C10b,'support')
C11x=cl('statusrooms',[('12a:11','חד אמר הראוי לחצר לחצר הראוי לגינה לגינה הראוי לביתן לביתן')],'One view assigns courtyard,garden,pavilion according to suitability.',holder='רב or שמואל unresolved',conds=['Guest suitability for each respective space'])
C11y=cl('moving',[('12a:11','וחד אמר הושיבן בחצר ולא החזיקתן בגינה ולא החזיקתן עד שהכניסן לביתן והחזיקתן')],'Other view: courtyard insufficient,then garden insufficient,then pavilion held guests.',holder='רב or שמואל unresolved',conds=['Capacity insufficiency at each earlier space'])
C11z=cl('doors',[('12a:11','במתניתא תנא הושיבן בחצר ופתח להם שני פתחים אחד לגינה ואחד לביתן')],'Baraita seats them in courtyard with two entrances,one garden and one pavilion.',holder='anonymous baraita')
Q12=q('hur',[('12a:12','מאי חור')],'What does hur mean?')
C12x=cl('holes',[('12a:12','רב אמר חרי חרי')],'Rav glosses hur as חרי חרי.',holder='רב',u=['Exact terse gloss retained; precise material/layout meaning unresolved in this source-only reading.'])
C12y=cl('white',[('12a:12','ושמואל אמר מילת לבנה הציע להם')],'Shmuel says he spread white fine wool for them.',holder='שמואל');e('hur_rav',['12a:12'],C12x,Q12,'answer');e('hur_shmuel',['12a:12'],C12y,Q12,'answer')
cl('cushions',[('12a:12','כרפס אמר ר\' יוסי בר חנינא כרים של פסים')],'Yosei bar Hanina interprets karpas as patterned cushions.',holder='רבי יוסי בר חנינא')
C13a=cl('bedstatus',[('12a:13','תניא ר\' יהודה אומר הראוי לכסף לכסף הראוי לזהב לזהב')],'Judah assigns silver to those suited to silver and gold to those suited to gold.',holder='רבי יהודה',conds=['Status suitability for respective metal'])
Q13b=q('envy',[('12a:13','אמר לו ר\' נחמיה א"כ אתה מטיל קנאה בסעודה')],'Nehemiah objects that this introduces envy into the banquet.');e('envy',['12a:13'],Q13b,C13a,'objection')
C13b=cl('feet',[('12a:13','אלא הם של כסף ורגליהן של זהב')],'Nehemiah instead gives silver beds with gold feet.',holder='רבי נחמיה');e('feetanswer',['12a:13'],C13b,Q13b,'answer');e('feetdistinction',['12a:13'],C13b,C13a,'distinction')
C14a=cl('stones',[('12a:14','בהט ושש א"ר אסי אבנים שמתחוטטות על בעליהן')],'Assi interprets bahat/shesh as stones described שמתחוטטות על בעליהן.',holder='רב אסי',u=['Lexical gloss left unresolved rather than asserting exact mineral/property. Rav Assi is not Rav.'])
C14b=proof('crownstones',[('12a:14','וכן הוא אומר (זכריה ט, טז) אבני נזר מתנוססות על אדמתו')],'Zechariah crown-stones raised upon land is cited as support.','Assi exposition');e('crownstones',['12a:14'],C14b,C14a,'support')
cl('rows',[('12a:15','ודר וסוחרת רב אמר דרי דרי')],'Rav glosses dar/soharet as דרי דרי.',holder='רב',u=['Exact terse gloss preserved; arrangement meaning not resolved here.'])
cl('gem',[('12a:15','ושמואל אמר אבן טובה יש בכרכי הים ודרה שמה הושיבה באמצע סעודה ומאירה להם כצהרים')],'Shmuel describes a sea-city precious stone named dara,placed in banquet center and illuminating like noon.',holder='שמואל')
cl('commerce',[('12a:15','דבי רבי ישמעאל תנא שקרא דרור לכל בעלי סחורה')],'Ishmael school says he proclaimed liberty for all merchants.',holder='school of Rabbi Ishmael')
Q16=q('different',[('12a:16','משונים מיבעי ליה')],'Should the wording not be meshunim rather than shonim?')
C16a=cl('voice',[('12a:16','אמר רבא יצתה בת קול ואמרה להם ראשונים כלו מפני כלים ואתם שונים בהם')],'Rava reports heavenly voice: predecessors perished because of vessels and you repeat their use.',holder='heavenly voice quoted by רבא');e('voiceanswer',['12a:16'],C16a,Q16,'answer')
C16b=cl('wine',[('12a:16','ויין מלכות רב אמר רב מלמד שכל אחד ואחד השקהו יין שגדול הימנו בשנים')],'Rav says every individual was given wine older in years than himself.',holder='רב',conds=['Each recipient compared with wine age'])
for x in recs:
 if x['layer']=='positions' and x['content']['holder_candidates']==['רב or שמואל unresolved']:x['content']['holder_candidates']=['רב','שמואל'];x['uncertainty'].append('Name order does not assign this view; no resolving continuation found in read context.')
coverage=[]
for ref in refs:
 sid=ev(ref)['segment_id']
 for layer in r.LAYERS:
  ids=[x['id'] for x in recs if (x['layer']==layer or layer=='reconciliation') and any(v['segment_id']==sid for v in x['evidence'])]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=notes[ref]+(' All seven layer inventories and continuation checked.' if layer=='reconciliation' else ' '+layer+(': local findings represented.' if ids else ': no additional explicit feature beyond source content described above.'))))
for cell in coverage:
 if cell['layer'] in ['claims','positions'] and any(k in cell['record_ids'] for k in ['mg36d_c_holes','mg36d_p_holes','mg36d_c_stones','mg36d_p_stones','mg36d_c_rows','mg36d_p_rows']):cell['extraction_result']='abstained_ambiguous';cell['rationale']+=' Literal source gloss retained; precise lexical interpretation explicitly abstained as uncertain, while other findings in cell remain represented.'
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
 finding=dict(kind='source_pass_observation',observer_id='/root/bava_kamma_owner',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,coverage_cell_sha256=digest(dict(cell,proposal_execution=p['execution'])),segment_id=sid,layer=layer,start=0,end=len(row['text']),quote=row['text'],observed_features=[notes[ref]],limitations='Producer first reading, no rolling block02 reader labels accessed. Prior qualified acceptances remain; contextual pages yield no extra core credit. Independent comparison and admission pending.',observations=[dict(observation_id='mg36d_obs_'+ref.replace(':','_')+'_'+layer,source_spans=[dict(segment_id=sid,start=0,end=len(row['text']),quote=row['text'])],feature_kind='reasoning' if layer=='reconciliation' else 'other_explicit_source_feature',assessment=assessment,disposition='represented' if matched else 'not_applicable_to_layer',record_hashes=matched)],pass_disposition='complete_no_additional_omission')
 if layer=='reconciliation':finding.update(checked_layers=r.LAYERS[:-1],checked_record_hashes={k:hashes[k] for k in scoped})
 path=out/'observations'/(ref.replace(':','_')+'_'+layer+'.json');r.immutable(path,r.encoded(finding));obs.append(dict(segment_id=sid,layer=layer,source_pass_evidence=dict(path=path.relative_to(out).as_posix(),sha256=r.sha(path.read_bytes()))))
r.immutable(out/'production_observations.json',r.encoded(dict(kind='source_omission_pass',job_id='bavli_megillah',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,frozen_at=now,cells=obs,core_refs=['Megillah '+ref for ref in refs],reader_output_access='none',status='producer_first_reading_pending_independent_comparison')))
inherited=r.read(out.parent/'wave_20261206_block01_producer/dependencies.json')['inherited_qualifications']
contextrefs=['11b:10']+['12a:'+str(n) for n in range(17,20)]+['12b:'+str(n) for n in range(1,7)]
deps=dict(kind='detached_dependency_inventory',base_snapshot_sha256=base,proposal_sha256=ph,candidate_snapshot_sha256=sh,frozen_at=now,core_ids=[ev(x)['segment_id'] for x in refs],core_refs=['Megillah '+ref for ref in refs],source_sha256=j['source_sha256'],new_records=[dict(record_id=x['id'],record_sha256=hashes[x['id']],layer=x['layer'],source_ids=sorted(set(v['segment_id'] for v in x['evidence'])),dependencies=sorted(set(x['links']+([x['content']['claim_id']] if x['layer']=='positions' else [])+([x['content']['source_id'],x['content']['target_id']] if x['layer']=='edges' else []))),uncertainty=x['uncertainty']) for x in recs],external_record_dependencies={k:hashes[k] for k in ['mg35d_s_chronology','mg35d_c_userepeat','mg35d_c_sumfirst']},context_only_source_spans=[dict(ref='Megillah '+ref,**ev(ref)) for ref in contextrefs],source_read_log=dict(read_refs=['Megillah 11b:'+str(n) for n in range(10,15)]+['Megillah 12a:'+str(n) for n in range(1,20)]+['Megillah 12b:'+str(n) for n in range(1,7)],extra_core_credit=0,reason='Checked inherited chronological boundary and following banquet clauses; no extra core production. Readiness accidental display and prior context exposure remain in START_ACK.'),context_requirements=[dict(core_ref='Megillah 11b:11',dependency='Prior11b10 Belshazzar calculation and misuse supply rebuke context; continuation structure linked to inherited chronology.'),dict(core_ref='Megillah 12a:16',dependency='Next12a17 begins drinking-law clause; wine-age assertion locally complete, no forced continuation of named speaker.'),dict(core_refs=['Megillah 12a:8','Megillah 12a:11'],dependency='Continuation through12b6 does not identify the Rav/Shmuel anonymous-order holders; assignments left unresolved separately.')],preserved_base_open_tails=old['open_tails'],added_open_tails=[S],tail_interpretation='Open-left chronology linked to earlier open-right; no new open-right at12a16.',parallel_candidates=[dict(source='mg35d_c_usefirst',target=C12f,type='parallel_vessel_misuse_different_kings_and_events',collapse=False),dict(source='mg35d_c_noredemption',target=C12e,type='same_mistaken_formula_different_royal_occurrences',collapse=False),dict(source='mg35d_q_cyrus',target=C4b,type='same_Ezra_verse_different_argument_context_boast_vs_visitation',collapse=False),dict(source=C11x,target=C11y,type='alternative_seating_reports_unresolved_named_assignment',collapse=False),dict(source=C11y,target=C11z,type='different_baraita_seating_report',collapse=False)],inherited_qualifications=inherited,prior_block_authority_rules=auth['rules'],readiness_disclosure=r.read(out/'START_ACK.json')['readiness_exposure'],canonical_mutation_authorized=False,independent_reader_output_access='none')
r.immutable(out/'dependencies.json',r.encoded(deps));freeze=dict(kind='detached_producer_freeze',frozen_at=now,base_snapshot_sha256=base,proposal_sha256=ph,production_observations_sha256=r.sha((out/'production_observations.json').read_bytes()),dependency_inventory_sha256=r.sha((out/'dependencies.json').read_bytes()),candidate_snapshot_sha256=sh,authorization_sha256=authsha,independent_reader_output_access='none',canonical_promotion=False,core_count=20,coverage_cells=160,start_ack_sha256=r.sha((out/'START_ACK.json').read_bytes()))
r.immutable(out/'FREEZE.json',r.encoded(freeze));print(json.dumps(freeze));print('records',len(recs),'observations',len(obs))
