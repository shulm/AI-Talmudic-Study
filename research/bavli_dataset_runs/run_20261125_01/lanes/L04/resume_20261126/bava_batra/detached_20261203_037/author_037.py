from helper_037 import *
structure('division',['13a:'+str(i) for i in range(2,8)]+['13b:'+str(i) for i in range(1,9)],'Indivisible co-owned assets: buy-or-sell, asymmetric capacity, consent and complementary uses')
structure('binding',['13b:9','13b:10'],'Binding sacred books: competing rules and variant reported precedents')
structure('layout',['13b:11','13b:12','14a:1','14a:2'],'Book spacing, cutting and margins; objection continues into14a:3–4','open_right')
main=q('main','13a:2','אין בהן כדי לזה וכדי לזה מהו','What is done when the hall lacks enough for each partner?')
y=c('yehuda','13a:2','רב יהודה אמר אית דינא דגוד או אגוד','Rav Yehuda recognizes the law of גוד או אגוד, buy my portion or sell yours.','רב יהודה',conditions=['indivisible shared property'])
n=c('nahman','13a:2','רב נחמן אמר לית דינא דגוד או אגוד','Rav Nahman does not recognize that compulsory buy-or-sell procedure.','רב נחמן',conditions=['indivisible shared property'])
e('y_answer',y,main,'answer','13a:2');e('n_answer',n,main,'answer','13a:2')
bq=q('birthright','13a:3','בכור ופשוט שהניח להן אביהן עבד ובהמה טמאה כיצד עושין','Rava asks Rav Nahman how a firstborn and ordinary heir share an inherited slave and nonkosher animal under his view.','רבא')
b=c('days','13a:3','שאני אומר עובד לזה יום אחד ולזה שני ימים','Rav Nahman answers that the asset works one day for one heir and two for the other.','רב נחמן',conditions=['firstborn and ordinary heir sharing inherited slave/nonkosher animal'],scope='Rav Nahman’s direct answer to Rava; firstborn double share',composite=True)
e('days_answer',b,bq,'answer','13a:3')
h=c('hillel','13a:4','עובד את רבו יום אחד ואת עצמו יום אחד דברי בית הלל','Beit Hillel initially prescribe alternating one day for the master and one for the half-free slave.','בית הלל',mode='retracted',conditions=['half slave and half free'],role='collective',scope='Initial quoted view explicitly reversed in13a:5')
s=c('shammai','13a:4','תקנתם את רבו את עצמו לא תקנתם','Beit Shammai object that the arrangement repairs the master’s situation but not the man’s.','בית שמאי',role='collective',scope='Objection to alternating work, supported by marriage restrictions')
cs=c('maid','13a:4','לישא שפחה אינו יכול','He cannot marry a slave woman.',conditions=['half slave and half free'],scope='Reason in Beit Shammai’s quoted argument')
cf=c('free','13a:4','לישא בת חורין אינו יכול','He cannot marry a free woman.',conditions=['half slave and half free'],scope='Reason in Beit Shammai’s quoted argument')
idle=q('idle','13a:4','יבטל','Should he remain without procreation?',conditions=['half slave and half free'])
world=c('world','13a:4','והלא לא נברא העולם אלא לפריה ורביה','The objection invokes the purpose of creation as procreation.',scope='Beit Shammai’s quoted reasoning; no modern demographic inference')
v=c('verse','13a:4','לא תהו בראה לשבת יצרה','Isaiah’s לא תהו בראה לשבת יצרה is quoted in support of habitation/procreation.',scope='Scriptural support inside quoted objection')
e('s_objection',s,h,'objection','13a:4');e('maid_reason',cs,s,'support','13a:4');e('free_reason',cf,s,'support','13a:4');e('world_answer',world,idle,'answer','13a:4');e('v_support',v,world,'support','13a:4');e('half_challenge',h,b,'objection','13a:4',editorial=True)
force=c('force','13a:5','כופין את רבו ועושין אותו בן חורין','They compel the master to free the man.','בית שמאי',role='collective',conditions=['half slave and half free'],scope='Continuation of Beit Shammai’s quoted proposal from13a:4')
debt=c('debt','13a:5','וכותבין שטר על חצי דמיו','A document is written for half his value.',conditions=['compelled emancipation in this case'],scope='Compensation element of quoted remedy')
ret=c('return','13a:5','וחזרו ב"ה להורות כדברי ב"ש','Beit Hillel returned to instruct in accord with Beit Shammai.','בית הלל',role='collective',scope='Source-explicit retraction; retain original position')
e('return_retraction',ret,h,'retraction','13a:5');e('return_adoption',ret,force,'local_resolution','13a:5');e('debt_qualify',debt,force,'qualification','13a:5')
asym=c('asymmetry','13a:6','שאני הכא דאגוד איכא גוד ליכא','This case differs: אגוד is possible but גוד is not.',conditions=['half-free slave case'],scope='Anonymous distinction: one-way purchase cannot constitute reciprocal buy-or-sell')
e('half_distinction',asym,force,'distinction','13a:6');e('nahman_defense',asym,n,'support','13a:6',editorial=True)
rent=c('rent','13a:7','עשאן לשכר השכר לאמצע','If the father made the inherited bathhouse and olive press for hire, the rent is shared equally.',conditions=['two brothers, one poor and one wealthy','father made the facilities for hire'],scope='Quoted baraita, first branch',composite=True)
private=c('private','13a:7','עשאן לעצמו הרי עשיר אומר לעני','If the father made them for personal use, the wealthy brother can address the poor brother with the following demand.',conditions=['father made facilities for personal use'],scope='Sentence completes at13b:1; not an autonomous coercive sale rule')
bath=c('bath','13b:1','קח לך עבדים וירחצו במרחץ','He may tell the poor brother to obtain slaves to bathe in the bathhouse.',conditions=['inherited facility made for personal use'],scope='Quoted wealthy brother’s permitted response, not narrator’s instruction to the reader')
olive=c('olive','13b:1','קח לך זיתים ובא ועשה בבית הבד','He may tell him to obtain olives and use the olive press.',conditions=['inherited facility made for personal use'],scope='Second branch of quoted wealthy brother’s response')
poverty=c('poverty','13b:1','התם נמי גוד איכא אגוד ליכא','There too, גוד is possible but אגוד is not.',conditions=['poor brother cannot reciprocally buy'],scope='Anonymous distinction; reciprocal inability differs in direction from13a:6')
e('bath_complete',bath,private,'qualification','13b:1');e('olive_complete',olive,private,'qualification','13b:1');e('poverty_distinct',poverty,bath,'distinction','13b:1');e('rent_objection',rent,y,'objection','13a:7',editorial=True)
name=c('name','13b:2','כל שאילו יחלק ושמו עליו חולקין','An asset is divided if its name remains applicable after division.',conditions=['name retained after division'],scope='Quoted evidence')
value=c('value','13b:2','אם לאו מעלין אותו בדמים','Otherwise it is assessed in money.',conditions=['name not retained after division'],scope='Quoted evidence for buy-or-sell; preserve wording without invented auction mechanics')
tann=c('tannaitic','13b:2','תנאי היא','An anonymous response proposes that the issue is tannaitic.',mode='challenged',scope='Proposal tested and its particular proof rejected at13b:4')
less=c('less','13b:2','טול אתה שיעור ואני פחות שומעין לו','The first tanna accepts an offer: take the requisite amount and I will take less.',conditions=['offeror accepts less than required measure'],scope='Literal baraita wording')
gam=c('gamliel','13b:2','רבן שמעון בן גמליאל אומר אין שומעין לו','Rabban Shimon ben Gamliel says not to accept that offer.','רבן שמעון בן גמליאל',conditions=['take the requisite amount and I take less'],scope='Literal baraita; reason given13b:4')
e('value_support',value,y,'support','13b:2',editorial=True);e('tann_response',tann,value,'answer','13b:2',editorial=True)
caseq=q('case','13b:3','היכי דמי','What case does the baraita address?')
reasonq=q('reason','13b:3','מאי טעמא דרשב"ג','If the text is literal, what is Rabban Shimon ben Gamliel’s reason?')
emend=c('emend','13b:3','חסורי מחסרא והכי קאמר','The argument proposes supplementing missing wording.',mode='rejected',scope='Hypothetical reconstruction explicitly rejected next')
supp=c('supplement','13b:3','וגוד או אגוד נמי שומעין לו','The proposed supplement would add acceptance of גוד או אגוד.',mode='rejected',scope='Not established baraita text')
suppg=c('supplement_g','13b:3','ואתא רשב"ג למימר אין שומעין לו','The reconstruction assigns Rabban Shimon ben Gamliel rejection of that buy-or-sell addition.',mode='rejected',scope='Hypothetical attribution, not his established position on גוד או אגוד')
e('emend_answer',emend,caseq,'answer','13b:3');e('supp_tann',suppg,tann,'support','13b:3');e('reason_challenge',reasonq,gam,'objection','13b:3')
literal=c('literal','13b:4','לא לעולם כדקתני','The response retains the literal teaching without the proposed addition.',scope='Anonymous rejection of the attempted tannaitic proof')
cash=c('cash','13b:4','אי בדמי לית לי דמי למיתן לך','The recipient can say that if payment is required, he lacks money to pay.',conditions=['offer construed as paid transfer'],scope='Explanation of Rabban Shimon ben Gamliel’s refusal')
gift=c('gift','13b:4','במתנה לא ניחא לי','He can decline to receive it as a gift.',conditions=['offer construed as gift'],scope='Explanation of recipient refusal')
hate=c('hate','13b:4','ושונא מתנות יחיה','The verse praises one who hates gifts.',scope='Scriptural rationale for declining gift')
e('literal_correct',literal,emend,'correction','13b:4');e('cash_answer',cash,reasonq,'answer','13b:4');e('gift_answer',gift,reasonq,'answer','13b:4');e('hate_support',hate,gift,'support','13b:4')
infer=c('infer','13b:5','הא דרב יהודה דשמואל היא','Abaye tells Rav Yosef that Rav Yehuda’s view derives from Shmuel.','אביי',mode='challenged',scope='Abaye’s attribution inference, not an explicit transmission chain from Rav Yehuda')
books=c('books','13b:5','וכתבי הקודש אע"פ ששניהם רוצים לא יחלוקו','The cited Mishnah prohibits dividing sacred writings even when both want to.',conditions=['sacred writings'],scope='Quoted Mishnah qualified by Shmuel')
shone=c('shone','13b:5','לא שנו אלא בכרך אחד','Shmuel limits the prohibition to one scroll.','שמואל',conditions=['one bound scroll'],role='quoted_authority',scope='Shmuel’s quoted interpretation')
shtwo=c('shtwo','13b:5','אבל בשני כריכות חולקין','Shmuel permits division when there are two scrolls.','שמואל',conditions=['two scrolls'],role='quoted_authority',scope='Consent condition supplied by Rav Shalman next')
why=q('whybooks','13b:5','מאי איריא בכרך אחד אפילו בשני כריכין נמי','If buy-or-sell is unavailable, why limit the prohibition to one scroll rather than two?',who='אביי')
e('shone_qualify',shone,books,'qualification','13b:5');e('shtwo_distinction',shtwo,shone,'distinction','13b:5');e('why_support',why,infer,'support','13b:5')
consent=c('consent','13b:6','תרגמא רב שלמן בששניהן רוצין','Rav Shalman interprets the two-scroll permission as when both consent.','רב שלמן',conditions=['both consent'],scope='Defeats inference that Shmuel permits compulsory buy-or-sell')
e('consent_qualify',consent,shtwo,'qualification','13b:6');e('consent_answer',consent,why,'answer','13b:6');e('consent_correct',consent,infer,'correction','13b:6',editorial=True)
am=c('amemar','13b:7','אמר אמימר הלכתא אית דינא דגוד או אגוד','Amemar explicitly rules that the law is גוד או אגוד.','אמימר',scope='Source-explicit local הלכתא; no independent modern ruling')
aq=q('ashi','13b:7','הא דרב נחמן מאי','Rav Ashi asks Amemar what of Rav Nahman’s view.','רב אשי')
heard=c('heard','13b:7','לא שמיעא לי','Amemar replies לא שמיעא לי.','אמימר',scope='Wording retained; anonymous gloss immediately interprets it as disagreement')
gloss=c('gloss','13b:7','כלומר לא סבירא לי','The narrator glosses the reply as meaning that he does not accept that view.',scope='Anonymous gloss, not evidence that Amemar historically never heard Rav Nahman')
challenge=q('no','13b:7','ולא והא','Is that not so?',conditions=['challenge to Amemar’s ruling by following narrative'])
inherit=c('inherit','13b:7','רבין בר חיננא ורב דימי בר חיננא שבק להו אבוה תרתי אמהתא','Ravin bar Hinena and Rav Dimi bar Hinena inherited two maidservants from their father.',scope='Narrative parties are not transmitters of Rava’s ruling',composite=True)
skills=c('skills','13b:7','חדא ידעא אפיא ובשולי וחדא ידעא פילכא ונוולא','One knew baking and cooking; the other spinning and weaving.',scope='Distinct complementary capacities in narrative',composite=True)
rava=c('rava','13b:7','ואתו לקמיה דרבא ואמר להו לית דינא דגוד או אגוד','They came before Rava, who said גוד או אגוד does not apply.','רבא',scope='Case-specific statement; qualified in next segment, not universal negation')
e('ashi_objection',aq,am,'objection','13b:7');e('heard_answer',heard,aq,'answer','13b:7');e('gloss_qualify',gloss,heard,'qualification','13b:7');e('rava_challenge',rava,am,'objection','13b:7')
need=c('need','13b:8','דלמר מיבעי ליה תרוייהו ולמר מיבעי ליה תרוייהו','Each brother requires both maidservants.',scope='Anonymous case distinction')
notbuy=c('notbuy','13b:8','כי קאמר ליה שקול את חדא ואנא חדא לאו גוד או אגוד הוא','Offering one servant to each is not the buy-or-sell procedure.',conditions=['each needs both complementary services'],scope='Distinguishes distribution of different assets from buying/selling the shared whole')
parenthetical=q('parenthetical','13b:8','וכי לא מצי למימר הכי','Can he not say this?',conditions=['printed parenthesized clause']);rows[-1]['uncertainty'].append('Parenthesized wording retained; no textual witness or emendation assumed.')
bookob=q('bookob','13b:8','והא כתבי הקדש דתרוייהו מיבעי להו','But do not both need the sacred writings?',conditions=['analogy to complementary maidservants'])
repeat=c('repeat','13b:8','לא שנו אלא בכרך אחד אבל בשני כריכין חולקין','Shmuel’s one-scroll/two-scroll distinction is quoted again.','שמואל',role='quoted_authority',scope='Repeated occurrence retained separately from13b:5',composite=True)
repeatcons=c('repeatcons','13b:8','הא תרגמא רב שלמן בשרצו','The reply recalls Rav Shalman’s explanation: division is when they consent.','רב שלמן',role='quoted_authority',scope='Anonymous recall of his explanation, not a new intervention by Rav Shalman',conditions=['consent'])
e('need_distinct',need,rava,'distinction','13b:8');e('notbuy_qualify',notbuy,rava,'qualification','13b:8');e('book_objection',bookob,notbuy,'objection','13b:8');e('repeat_support',repeat,bookob,'support','13b:8');e('repeat_answer',repeatcons,bookob,'answer','13b:8');e('paren_answer',repeatcons,parenthetical,'answer','13b:8',editorial=True)
meir=c('meir','13b:9','מדביק אדם תורה נביאים וכתובים כאחד דברי רבי מאיר','Rabbi Meir allows Torah, Prophets and Writings to be bound together.','רבי מאיר',role='quoted_authority',scope='Baraita binding rule')
ysep=c('ysep','13b:9','ר\' יהודה אומר תורה בפני עצמה נביאים בפני עצמן וכתובים בפני עצמן','Rabbi Yehuda requires Torah, Prophets and Writings each as a separate collection.','רבי יהודה',role='quoted_authority',scope='Baraita grouping rule',composite=True)
sages=c('sages','13b:9','וחכמים אומרים כל אחד ואחד בפני עצמו','The sages require each book separately.','חכמים',role='collective',scope='Baraita stricter separation; no later decision supplied')
precedent=c('precedent','13b:10','מעשה בביתוס בן זונין שהיו לו שמנה נביאים מדובקין כאחד על פי ר"א בן עזריה','Rabbi Yehuda reports that Boethus ben Zonin had eight Prophets bound together on Rabbi Elazar ben Azarya’s authority.','רבי יהודה',role='transmitter',chain=['רבי יהודה','רבי אלעזר בן עזריה'],scope='Reported precedent; Boethus is owner, Elazar ben Azarya approving authority')
variant=c('variant','13b:10','ויש אומרים לא היו לו אלא אחד אחד בפני עצמו','An alternative anonymous report says he had each separately.',mode='unresolved',scope='Alternative version of precedent, not silently harmonized or assigned to Rabbi Yehuda')
rebbi=c('rebbi','13b:10','אמר רבי מעשה והביאו לפנינו תורה נביאים וכתובים מדובקים כאחד והכשרנום','Rabbi reports a combined Torah, Prophets and Writings brought before them and approved.','רבי',scope='Narrated approval by Rabbi’s group; no identities added to plural group')
e('precedent_support',precedent,ysep,'support','13b:10',editorial=True);e('variant_distinct',variant,precedent,'distinction','13b:10');e('rebbi_support',rebbi,meir,'support','13b:10',editorial=True)
four=c('four','13b:11','בין חומש לחומש של תורה ארבעה שיטין','Four lines separate Torah books.',conditions=['between Torah books'],scope='Anonymous scribal instruction')
prophets=c('prophets','13b:11','וכן בין כל נביא לנביא','The same four-line spacing separates Prophets.',conditions=['between prophetic books'],scope='וכן refers to prior four-line rule')
twelve=c('twelve','13b:11','ובנביא של שנים עשר ג\' שיטין','Three lines separate the books of the Twelve.',conditions=['within the Twelve'],scope='Distinct spacing rule')
bottom=c('bottom','13b:11','ומסיים מלמטה ומתחיל מלמעלה','One may finish below and begin above.',scope='Column-boundary instruction; explanatory cutting clause follows in next baraita')
e('prophets_analogy',prophets,four,'analogy','13b:11');e('twelve_distinction',twelve,prophets,'distinction','13b:11')
join=c('join','13b:12','הרוצה לדבק תורה נביאים וכתובים כאחד מדבק','The baraita allows one wishing to bind Torah, Prophets and Writings together to do so.',scope='Anonymous baraita; not retrospectively assigned to Rabbi Meir')
start=c('start','13b:12','ועושה בראשו כדי לגול עמוד','At the beginning leave enough blank material to wrap the roller.',conditions=['combined scroll'],scope='Beginning margin')
end=c('end','13b:12','ובסופו כדי לגול היקף','At the end leave enough to wrap the scroll’s circumference.',conditions=['combined scroll'],scope='Ending margin differs from beginning')
finish_layout=c('finish','13b:12','ומסיים מלמטה ומתחיל מלמעלה','Finish at the bottom and begin at the top.',scope='Repeated column instruction, whose purpose is clarified14a:1')
e('end_distinct',end,start,'distinction','13b:12')
cut=c('cut','14a:1','ואם בא לחתוך חותך','If one wishes to cut/separate the books, one may cut.',scope='Baraita continuation from13b:12')
meaning=q('meaning','14a:1','מאי קאמר','What does the cutting clause mean here?')
purpose=c('purpose','14a:1','הכי קאמר שאם בא לחתוך חותך','The explanation reads the prior layout instruction as enabling later separation.',scope='Anonymous clarification of the functional connection; no new textual witness')
e('purpose_answer',purpose,meaning,'answer','14a:1');e('purpose_qualify',purpose,finish_layout,'qualification','14a:1')
contr=c('contr','14a:2','תחלת ספר וסופו כדי לגול','A conflicting teaching gives both beginning and end enough to roll.',mode='challenged',scope='Quoted baraita with unspecified object of wrapping; clarified beyond core14a:3–4')
rollq=q('rollq','14a:2','כדי לגול מאי','Enough to wrap what?')
pole=c('pole','14a:2','אי כדי לגול עמוד קשיא הקף','If it means wrapping the roller, the circumference allowance is difficult.',mode='hypothetical',conditions=['interpret both as roller allowance'],scope='First branch of dilemma; not resolved within core')
circ=c('circ','14a:2','אי כדי לגול הקף קשיא עמוד','If it means wrapping the circumference, the roller allowance is difficult.',mode='hypothetical',conditions=['interpret both as circumference allowance'],scope='Second branch; actual answers14a:3–4 remain context-only')
e('contr_objection',contr,start,'objection','14a:2');e('pole_objection',pole,end,'objection','14a:2');e('circ_objection',circ,start,'objection','14a:2')
notes.update({
'13a:2':'Reread hall lemma and insufficiency condition. Rav Yehuda, not Rav himself, affirms buy-or-sell; Rav Nahman denies. Explicit question has two attributed answers; later exceptions do not erase initial disagreement.',
'13a:3':'Rava addresses Rav Nahman; the firstborn/ordinary-heir assets and 1:2 work allocation are retained. Rav Nahman is answerer, not Rava. No forced sale added to this practical sharing response.',
'13a:4':'Reread quoted half-slave dispute through13a:6. Initial Beit Hillel arrangement is later retracted; both marriage impediments, rhetorical idleness question, creation rationale and Isaiah proof retained. Objection target to prior work schedule is marked editorial where reconstructed.',
'13a:5':'Continuation of Beit Shammai remedy includes compelled freedom and half-value debt. Beit Hillel explicitly return to Beit Shammai. Neither retraction nor compensation suppressed; naming comes from13a:4 context.',
'13a:6':'The anonymous distinction is directional: אגוד exists but גוד does not in half-free case. This distinguishes compulsory emancipation without making the case a reciprocal purchase. No named authority added.',
'13a:7':'Reread rich/poor brothers baraita through13b:1: inherited bathhouse AND olive press, hire-versus-personal-use branches, equal rent, and wealthy brother’s continued speech retained. Segment boundary is inside sentence.',
'13b:1':'Retain both bath/slaves and press/olives demands as quoted rich brother speech. This asymmetry reverses13a:6: גוד possible, אגוד unavailable. It is not an independent prohibition on sale or a named ruling.',
'13b:2':'Name-retention division and monetary assessment precede a proposed tannaitic defense. Literal less-than-measure offer and Rabban Shimon ben Gamliel refusal remain distinct from the rejected supplementation in13b:3–4.',
'13b:3':'Both questions, hypothetical missing-text proposal, added buy-or-sell rule and hypothesized Rabban Shimon ben Gamliel rejection retained as rejected reconstruction, because13b:4 restores literal text. Do not establish tannaitic attribution from this premise.',
'13b:4':'Anonymous reply rejects emendation. Lack of money under payment and unwillingness under gift are separate conditions; Proverbs supplies gift rationale. Neither condition amounts to an established general ruling against גוד או אגוד.',
'13b:5':'Abaye speaks to Rav Yosef and infers Rav Yehuda derives from Shmuel; not a direct transmission report. Quoted Mishnah, Shmuel’s one/two-scroll distinction and rhetorical challenge retained;13b:6 consent prevents forced-attribution conclusion.',
'13b:6':'Rav Shalman interprets Shmuel’s two-scroll clause as mutual consent. This answers Abaye’s inference, without assigning a general buy-or-sell stance to Shmuel. No new question or extra answer choices introduced.',
'13b:7':'Amemar explicitly says הלכתא; Rav Ashi questions Rav Nahman conflict. לא שמיעא לי is glossed לא סבירא לי rather than historical ignorance. Narrative brothers, distinct servant skills and Rava’s case ruling retained separately;13b:8 restricts its reach.',
'13b:8':'Both brothers need both skills; one-to-each allocation is not buy-or-sell. Parenthesized challenge retained with uncertainty. Sacred-book challenge repeats Shmuel and recall of Rav Shalman consent; no universal Rava denial inferred. Buy-or-sell unit closes here.',
'13b:9':'Three baraita policies retained: Rabbi Meir combines all, Rabbi Yehuda separates three collections, sages separate each book. No anonymous halakhic resolution or invented binary question added.',
'13b:10':'Rabbi Yehuda reports Boethus’s eight Prophets on Elazar ben Azarya authority; alternative report has individual books. Rabbi’s separate collective approval of combined Torah/Prophets/Writings retained. Owner, reporter and approving authority distinguished; variant unresolved.',
'13b:11':'Four lines for Torah and Prophets, three within Twelve, and bottom/top column instruction retained separately. Numeric distinctions not compressed away. No question supplied where source simply instructs.',
'13b:12':'Anonymous baraita permits combined books, gives unequal beginning/end allowances and repeats bottom/top rule. Its continuation14a:1 connects layout to separability; argument14a:2 and two replies14a:3–4 show window end is not sugya end.',
'14a:1':'Cutting clause, explicit מאי קאמר and functional explanation שאם בא לחתוך all retained. Explanation points back to layout13b:12; no new independent permission inferred from repetitive wording.',
'14a:2':'Conflicting baraita omits wrapping object. Explicit clarification question and both roller/circumference dilemma branches retained. Read Rav Nahman bar Yitzhak’s distributive reading14a:3 and Rav Ashi’s Torah-scroll distinction14a:4; they are context only, no core credit or invented final unresolved verdict.'})
for ref in ['13a:5','13a:6','13a:7','13b:1','13b:2','13b:4','13b:6','13b:9','13b:10','13b:11','13b:12']:
 zeros[(ref,'questions')]=notes[ref]+' No independently phrased question in this segment; its teaching, argument or narrative belongs to the identified surrounding question, so no question node is fabricated.'
zeros[('13b:9','edges')]='The baraita juxtaposes three attributed binding policies without stating a proof, objection/reply act or explicit derivation between them. Preserve them as positions; do not manufacture a directed argument from disagreement alone.'
finish()
