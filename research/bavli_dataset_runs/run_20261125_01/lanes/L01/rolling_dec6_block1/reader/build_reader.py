import json,hashlib,pathlib,datetime
D=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/rolling_dec6_block1/reader')
P=pathlib.Path('F:/Sefaria_QA/resume_20261206/wave_queues/Bekhorot/block_01/NEUTRAL_SOURCE_JOB.json')
S=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Kodashim/Bekhorot/Hebrew/Wikisource Talmud Bavli.json')
B=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
p=json.loads(P.read_text('utf-8-sig')); native=json.loads(S.read_text('utf-8-sig')); core=p['core']
assert sha(P)=='d8aeccb576ce5dc216ff952d687c80ba21e84506481ec2cfc7df24faef9573db'
assert sha(S)==p['source_sha256']=='ed3f5e0c8646acca75ba0ba78526afe3f455d9e1bc293628bd067d991bba7bc8'
assert sha(B/'PROTOCOL.md')==p['protocol_sha256']
for s in core+p['read_only_context']:
 a,b=s['source_index']; assert native['text'][a][b]==s['text']; assert hashlib.sha256(s['text'].encode()).hexdigest()==s['text_sha256']
R=[]; by={}; cmeta={}
def E(n,q=None):
 s=core[n-1]; t=s['text']; q=t if q is None else q; a=t.index(q);return {'segment_id':s['id'],'start_char':a,'end_char':a+len(q),'quote':q}
def add(n,k,layer,content,q=None,origin='source_paraphrase',unc=None,links=None):
 rid=f'bek.reader.17a.{n}.{k}'; assert rid not in by
 r={'id':rid,'layer':layer,'evidence':[E(n,q)],'content':content,'origin':origin,'uncertainty':unc or [],'links':links or []};R.append(r);by[rid]=r; return rid
U={}
roles={1:'anonymous objection and reconstructed Rav Huna reply; continuation from 16b:13',2:'baraita citation, objection to Rav Yehuda, reconstructed reply',3:'alternative version, objection to Rav Huna, reconstructed reply',4:'mishna lemma and narrated baraita transmission',5:'Rav Hoshaya request to Rabba and first interpretive objection',6:'second interpretive hypothesis and objection from school teaching',7:'dialogical interpretive proposal attributing positions',8:'anonymous objection to preceding proposal',9:'anonymous replacement interpretation; first alternative',10:'anonymous second alternative completing previous sentence',11:'anonymous optional alternative interpretation',12:'Rav Ashi alternative interpretation and identification of Sages',13:'Rabbi Yohanan reported concession and scriptural explanation',14:'anonymous objection from another scriptural derivation',15:'anonymous two-way necessity answer',16:'Rabbi Aha bar Yaakov consensus report and analogy',17:'Rav Pappa consensus report and analogy',18:'Rav Nahman bar Yitzhak consensus report and analogy',19:'Rav Ashi extension, reason query, and analogy',20:'Ravina objection and unnamed reply distinguishing smell'}
for n in range(1,21):
 add(n,'s','structure',{'title':roles[n],'primary':True,'boundary':'open_left' if n in [1,6,8,10,14,15,20] else ('open_right' if n in [5,9] else 'closed'),'legacy_ids':[]})
 U[n]=add(n,'u','utterances',{'textual_voice':roles[n],'discourse_role':roles[n],'composition':'atomic' if n in [8,10] else 'composite'},origin='editorial_inference',unc=['Composite span preserves multiple local voices; atomic propositions and attribution records disaggregate them.'] if n not in [8,10] else [])
def C(n,k,q,prop,holders=None,mode='asserted',conds=None,unc=None):
 rid=add(n,k,'claims',{'proposition':prop,'conditions':conds or [],'scope':f'Bekhorot 17a:{n}; local sugya, not global ruling','assertion_mode':mode},q,unc=unc,links=[U[n]])
 cmeta[k]=(n,rid)
 if holders is not None:
  add(n,'p_'+k,'positions',{'holder_candidates':holders,'claim_id':rid,'question_id':None,'conditions':conds or [],'local_status':mode+'; AI provisional source-only reading'},q,unc=unc,links=[rid])
 return rid
C(1,'c1','רבן שמעון בן גמליאל אפילו עד עשרה דורות פטורין','Rabban Shimon ben Gamliel exempts even through ten generations.',['רבן שמעון בן גמליאל'],conds=['צאן ברזל מן העובד כוכבים; continuation of 16b:13'])
C(1,'c2','לרב הונא דאמר לא נחית תנא קמא לדרי','Under Rav Huna the first tanna did not descend through generations.',['רב הונא'],mode='challenged')
C(1,'c3','אמר לך רב הונא רבן שמעון בן גמליאל אהעמיד קאי דנחית לדרי','Reconstructed Rav Huna reply: Rabban Shimon ben Gamliel addresses replacement of mothers by offspring, where generations enter.',['רב הונא'],mode='reconciled',conds=['העמיד ולדות תחת אמותיהן'],unc=['אמר לך is a dialectical reconstruction, not direct reported speech.'])
C(2,'c4','המקבל צאן ברזל מן העובד כוכבים ולדות פטורין','Cited formulation exempts offspring of iron sheep received from a gentile.',['anonymous baraita'],conds=['המקבל צאן ברזל מן העובד כוכבים'])
C(2,'c5','וולדי ולדות לא','Inference from that wording denies exemption to offspring of offspring.',['anonymous dialectic'],mode='challenged')
C(2,'c6','אמר לך רב יהודה אימא הן וולדותיהן','Reconstructed Rav Yehuda reply revises the reading to הן וולדותיהן, preserving exemption beyond the first offspring generation.',['רב יהודה'],mode='reconciled',unc=['Interpretation of הן follows the generation dispute in 16b:9–13; the literal wording is preserved.'])
C(3,'c7','איכא דאמרי הן וולדותיהן פטורין','Alternative version begins with הן וולדותיהן exempt and challenges Rav Huna.',['anonymous alternative version'],mode='challenged')
C(3,'c8','אמר לך רב הונא אימא הן וולדות פטור','Reconstructed Rav Huna reading exempts הן and offspring.',['רב הונא'],mode='reconciled',unc=['This is an alternative textual version, not a retraction of the previous version.'])
C(3,'c9','וולדי ולדות חייב','Rav Huna reconstructed reading obligates offspring of offspring.',['רב הונא'],mode='reconciled')
C(4,'c10',"ר' מאיר מחייב",'Rabbi Meir obligates sheep born of goat and goat born of sheep; the legal domain remains to be interpreted.',['רבי מאיר'],conds=['רחל בת עז ועז בת רחל'],unc=['Do not fix the domain from this bare baraita; 17a:5–12 tests interpretations.'])
C(4,'c11','וחכמים פוטרין','The Sages exempt the same cross-appearance cases.',['חכמים'],conds=['רחל בת עז ועז בת רחל'],unc=['Identification as Rabbi Shimon belongs specifically to Rav Ashi alternative in 17a:12.'])
C(5,'c12','אילימא לבכורה','Initial interpretation makes Rabbi Meir obligation concern firstborn status.',['anonymous interpretive hypothesis'],mode='hypothetical')
C(5,'c13','אך בכור שור עד שיהא הוא שור ובכורו שור','The firstborn-ox derivation requires both parent and firstborn to be ox.',['scriptural derivation quoted in objection'],mode='asserted')
C(6,'c14','אלא לראשית הגז','Second interpretation makes the obligation concern first fleece.',['anonymous interpretive hypothesis'],mode='hypothetical')
C(6,'c15','כבשים שצמרן קשה פטורין מראשית הגז','School of Rabbi Yishmael teaching exempts sheep with hard wool from first fleece.',['דבי רבי ישמעאל'],conds=['צמרן קשה'])
C(6,'c16','שנאמר (איוב לא, כ) ומגז כבשי יתחמם','The warming-by-fleece verse supplies support for the hard-wool exemption.',['דבי רבי ישמעאל'])
C(7,'c17','ברחל שילדה מין עז ואביו תייש','Proposed setting is a ewe bearing goat-like offspring whose father is a he-goat.',['unnamed reply; likely רבה'],mode='hypothetical',unc=['אמר ליה does not name speaker; Rabba is inferred from dialogue, not a named source attribution.'])
C(7,'c18',"דר' מאיר סבר חוששין לזרע האב",'In this proposed same-day mother-and-young-slaughter interpretation Rabbi Meir takes paternal seed into account.',['רבי מאיר'],mode='hypothetical',conds=['אותו ואת בנו; רחל שילדה מין עז ואביו תייש'],unc=['Interpretation challenged in 17a:8 and replaced in 17a:9.'])
C(7,'c19','ורבנן סברי אין חוששין לזרע האב','In that proposed interpretation Sages do not take paternal seed into account.',['רבנן'],mode='hypothetical',conds=['אותו ואת בנו; רחל שילדה מין עז ואביו תייש'],unc=['Not a final unconditional attribution.'])
C(8,'c20','ליפלגו בחוששין לזרע האב בעלמא בפלוגתא דחנניה ורבנן','If paternal seed were the issue they should dispute it generally as Hananya and the Sages do.',['anonymous dialectic'],mode='challenged')
C(9,'c21','אלא לעולם לבכורה','Replacement interpretation restores firstborn obligation as the domain.',['anonymous dialectic'],mode='asserted')
C(9,'c22','ברחל בת רחל בת עז','This explanation sets a sheep born of a sheep born of a goat.',['anonymous dialectic'],mode='conditional',conds=['רחל בת רחל בת עז'])
C(9,'c23','מר סבר זיל בתר אימיה והאי לאו נדמה הוא','One authority follows the mother, so this offspring is not a changed-appearance animal.',['מר (unnamed)'],mode='conditional',conds=['רחל בת רחל בת עז'],unc=['Name not assigned by order; liability consequence suggests the obligating side but source leaves מר unnamed.'])
C(10,'c24','ומר סבר זיל בתר אימיה דאימיה והאי נדמה הוא','The other authority follows maternal grandmother, so the offspring is changed-appearance.',['מר אחר (unnamed)'],mode='conditional',conds=['רחל בת רחל בת עז'],unc=['Anonymous alternative preserved, no name assigned by order.'])
C(11,'c25','ברחל בת עז בת רחל','Optional explanation sets a sheep born of a goat born of a sheep.',['anonymous dialectic'],mode='conditional',conds=['רחל בת עז בת רחל'])
C(11,'c26','מר סבר חזרה שייות למקומן','One authority considers sheep identity to have returned to its place.',['מר (unnamed)'],mode='conditional',conds=['רחל בת עז בת רחל'],unc=['No named assignment from order.'])
C(11,'c27','ומר סבר לא חזרה שייות למקומן','Other authority does not consider sheep identity to have returned to its place.',['מר אחר (unnamed)'],mode='conditional',conds=['רחל בת עז בת רחל'])
C(12,'c28','רב אשי אמר כגון שיש בו מקצת סימנין','Rav Ashi explains the case as possessing some identifying signs.',['רב אשי'],mode='conditional',conds=['יש בו מקצת סימנין'])
C(12,'c29','ומאן חכמים ר"ש','In Rav Ashi explanation the Sages are Rabbi Shimon.',['רב אשי'],conds=['Rav Ashi alternative, not every occurrence of חכמים'])
C(12,'c30','עד שיהא ראשו ורובו דומה לאמו','Rabbi Shimon requires its head and majority to resemble its mother.',['רבי שמעון'],conds=['firstborn status of changed-appearance offspring'])
C(13,'c31','מודה ר"מ בשעיר של ראש חדש דבעינן בן שעירה','Rabbi Yohanan reports Rabbi Meir concedes the new-moon goat must be born of a she-goat.',['רבי מאיר'],conds=['שעיר של ראש חדש'])
C(13,'c32','אחד המיוחד ובא מששת ימי בראשית','The word אחד is expounded as distinctive and coming from the six days of creation.',['רבי יוחנן / explanatory voice'],unc=['The named introduction supports the report; exact boundary between his explanation and anonymous elaboration is not explicitly marked.'])
C(14,'c33','שור או כשב פרט לכלאים','Alternative scriptural derivation excludes hybrids from sacrifices.',['anonymous cited derivation'])
C(14,'c34','או עז פרט לנדמה','Alternative scriptural derivation excludes changed-appearance offspring from sacrifices.',['anonymous cited derivation'])
C(15,'c35','ה"מ היכא דלא נחת לדרי אבל היכא דנחת אימא לא','From the Leviticus source alone one might limit exclusion to immediate ancestry rather than later generations.',['anonymous dialectic'],mode='hypothetical',conds=['if only the Leviticus derivation were given'])
C(15,'c36','ה"מ לגבי קרבן חובה אבל נדבה לא','From the new-moon source alone one might limit exclusion to obligatory offerings, not voluntary offerings.',['anonymous dialectic'],mode='hypothetical',conds=['if only the new-moon derivation were given'])
C(15,'c37','צריכא','Both scriptural derivations are needed to prevent these limitations.',['anonymous dialectic'],mode='reconciled')
C(16,'c38','הכל מודים דאין לוקין על צמרו משום כלאים','Rabbi Aha bar Yaakov reports all agree no lashes for this wool on account of mixed fabrics.',['הכל'],conds=['צמר of the discussed changed-appearance animal'],unc=['No lashes does not itself assert blanket permission.'])
C(16,'c39','מה פשתן שלא נשתנה אף צמר שלא נשתנה','The shaatnez verse analogizes qualifying wool to unchanged flax.',['רבי אחא בר יעקב'])
C(17,'c40','הכל מודים שצמרו פסול לתכלת','Rav Pappa reports all agree this wool is invalid for tekhelet.',['הכל'],conds=['צמר of the discussed changed-appearance animal'])
C(17,'c41','לא תלבש שעטנז גדילים תעשה לך מה פשתן שלא נשתנה אף צמר שלא נשתנה','Juxtaposed shaatnez/tassel verses yield unchanged wool by analogy with flax.',['רב פפא'])
C(18,'c42','הכל מודים שאין צמרו מטמא בנגעים','Rav Nahman bar Yitzhak reports all agree this wool is not susceptible to garment-affliction impurity.',['הכל'],conds=['צמר of the discussed changed-appearance animal'])
C(18,'c43','בבגד צמר או בבגד פשתים מה פשתים שלא נשתנה אף צמר שלא נשתנה','Wool and flax in the garment-affliction verse yield unchanged wool by analogy with flax.',['רב נחמן בר יצחק'])
C(19,'c44','הדלה הגפן על גבי תאינה יינו פסול לנסכים','Rav Ashi extends the principle: wine of a vine trained on a fig tree is invalid for libations.',['רב אשי'],conds=['הדלה הגפן על גבי תאינה'])
C(19,'c45','זבח ונסכים מה זבח שלא נשתנה אף נסכים שלא נשתנו','The sacrifice/libation juxtaposition requires unchanged libations like unchanged sacrifice.',['רב אשי'])
C(20,'c46','הדלה פשתן על גבי היגא ה"נ דלישתני','Ravina tests whether flax trained on a higa plant would likewise change.',['רבינא'],mode='queried',conds=['הדלה פשתן על גבי היגא'])
C(20,'c47','א"כ לא מצית אמרת מה פשתן שלא נשתנה דהא פשתן נמי משתני','If flax too changes, the premise of unchanged flax used in the wool analogies is unavailable.',['רבינא'],mode='conditional',conds=['if flax trained on higa counts as changed'])
C(20,'c48','זה נשתנה ריחו','Reply: this one has changed smell (wine, inferred from contrast).',['unnamed respondent; likely רב אשי'],mode='reconciled',unc=['Referent and respondent inferred from exchange; literal text only says א"ל זה.'])
C(20,'c49','וזה לא נשתנה ריחו','Reply: the other has not changed smell (flax, inferred from contrast).',['unnamed respondent; likely רב אשי'],mode='reconciled',unc=['No absolute claim that flax can never change; distinction is the case under discussion.'])
Qids={}
def Q(n,k,q,form,conds=None):
 rid=add(n,k,'questions',{'formulation':form,'question_origin':'explicit','conditions':conds or [],'answer_set_status':'unreviewed_alternatives'},q); Qids[k]=rid;return rid
Q(1,'q1','מאי אפילו עד עשרה דורות','Under Rav Huna, what does even ten generations add?')
Q(2,'q2','תיובתא דרב יהודה','Does the cited exclusion of offspring of offspring refute Rav Yehuda?')
Q(3,'q3','תיובתא דרב הונא','Does the alternative exempting הן וולדותיהן refute Rav Huna?')
Q(5,'q4',"ר' מאיר מיחייב למאי",'For which legal obligation does Rabbi Meir impose liability?')
Q(5,'q5','ולית ליה לרבי מאיר (במדבר יח, יז) אך בכור שור עד שיהא הוא שור ובכורו שור','Would Rabbi Meir not accept the firstborn-ox matching requirement?')
Q(6,'q6','ולית ליה הא דתנא דבי רבי ישמעאל כבשים שצמרן קשה פטורין מראשית הגז','Would he not accept the school of Rabbi Yishmael hard-wool exemption?')
Q(7,'q7','הכא במאי עסקינן','What factual setting explains the baraita?')
Q(8,'q8','אי הכי ליפלגו בחוששין לזרע האב בעלמא בפלוגתא דחנניה ורבנן','Why not debate paternal seed generally like Hananya and Sages?',['if 17a:7 explanation is correct'])
Q(9,'q9','והכא במאי עסקינן','What factual setting allows the obligation to concern firstborn status?')
Q(12,'q10','ומאן חכמים','Who are the Sages in Rav Ashi explanation?')
Q(13,'q11','מאי טעמא','Why require the new-moon goat to be born of a she-goat?')
Q(14,'q12','והא מהכא נפקא מהתם נפקא','Why derive the exclusion here when Leviticus already yields it?')
Q(19,'q13','מ"ט','Why is wine from a vine trained on fig invalid for libations?')
Q(20,'q14','הדלה פשתן על גבי היגא ה"נ דלישתני','Would training flax on higa likewise make it changed?')
# Explicit attribution records; names in a request are not made into speakers of its answer.
def A(n,k,q,surf,role,candidates,scope,chain=None,unc=None):
 return add(n,k,'attributions',{'surface':surf,'role':role,'candidates':candidates,'scope':scope,'transmission_chain':chain or []},q,unc=unc)
A(1,'a1','רבן שמעון בן גמליאל אפילו עד עשרה דורות פטורין','רבן שמעון בן גמליאל','position_holder',['רבן שמעון בן גמליאל'],'ten-generation exemption')
A(1,'a2','אמר לך רב הונא','רב הונא','position_holder',['רב הונא'],'reconstructed answer about העמיד',unc=['אמר לך dialectical voice, not historical speech claim'])
A(1,'a3','תנא קמא','תנא קמא','collective',['תנא קמא'],'view as construed by Rav Huna')
A(2,'a1','אמר לך רב יהודה','רב יהודה','position_holder',['רב יהודה'],'reconstructed emended reading')
A(2,'a2','תא שמע','תא שמע','anonymous',[],'anonymous citation and challenge')
A(3,'a1','איכא דאמרי','איכא דאמרי','anonymous',[],'alternative textual tradition')
A(3,'a2','אמר לך רב הונא','רב הונא','position_holder',['רב הונא'],'reconstructed reading in alternative version')
A(4,'a1','אתא רב אושעיא מנהרדעא ואייתי מתניתא בידיה','רב אושעיא','transmitter',['רב אושעיא'],'brings baraita from Nehardea; not holder of its opposing rulings',chain=['רב אושעיא','baraita'])
A(4,'a2',"ר' מאיר מחייב","ר' מאיר",'position_holder',['רבי מאיר'],'baraita liability')
A(4,'a3','וחכמים פוטרין','חכמים','collective',['חכמים'],'baraita exemption')
A(5,'a1','אמר ליה רב הושעיא לרבה','רב הושעיא','speaker',['רב הושעיא'],'requests Rabba to ask Rav Huna',unc=['אושעיא in previous segment and הושעיא here preserved; not silently normalized. רבה is not רבא.'])
A(5,'a2','כי עיילת לקמיה דרב הונא בעי מיניה','רב הונא','quoted_authority',['רב הונא'],'intended consultation recipient, not an actual reported answer',unc=['Schema lacks addressee role; quoted_authority denotes consulted authority only.'])
A(5,'a3',"ר' מאיר מיחייב למאי","ר' מאיר",'position_holder',['רבי מאיר'],'subject of queried liability')
A(6,'a1','תנא דבי רבי ישמעאל','דבי רבי ישמעאל','quoted_authority',['דבי רבי ישמעאל'],'hard-wool exemption',chain=['תנא דבי רבי ישמעאל'])
A(7,'a1','אמר ליה ניחזי אנן','אמר ליה','anonymous',['רבה'],'dialogic proposer of same-day-slaughter interpretation',unc=['Candidate Rabba inferred from preceding address; source does not repeat a name. Rav Huna is not assigned this answer merely because consultation was requested.'])
A(7,'a2',"דר' מאיר סבר חוששין לזרע האב","ר' מאיר",'position_holder',['רבי מאיר'],'hypothetical interpretation challenged in next segment')
A(7,'a3','ורבנן סברי אין חוששין לזרע האב','רבנן','collective',['רבנן'],'same hypothetical interpretation')
A(8,'a1','דחנניה ורבנן','חנניה ורבנן','quoted_authority',['חנניה','רבנן'],'parallel dispute mentioned without mapping individual alternatives')
for n,q in [(9,'מר סבר'),(10,'ומר סבר'),(11,'מר סבר חזרה שייות למקומן'),(11,'ומר סבר לא חזרה שייות למקומן')]:
 A(n,'a'+str(len([r for r in R if r['layer']=='attributions' and r['evidence'][0]['segment_id']==core[n-1]['id']])+1),q,q,'anonymous',[],'unnamed alternative holder',unc=['No named assignment based on order.'])
A(12,'a1','רב אשי אמר','רב אשי','speaker',['רב אשי'],'some-signs interpretation and identification of Sages')
A(12,'a2','ר"ש דאמר','ר"ש','position_holder',['רבי שמעון'],'head-and-majority resemblance requirement')
A(13,'a1','אמר רבי יוחנן','רבי יוחנן','transmitter',['רבי יוחנן'],'reports Rabbi Meir concession',chain=['רבי יוחנן','רבי מאיר'])
A(13,'a2','מודה ר"מ','ר"מ','position_holder',['רבי מאיר'],'new-moon goat concession')
A(14,'a1','והא מהכא נפקא','anonymous objection','anonymous',[],'alternative scriptural-source objection')
A(15,'a1','צריכא','anonymous necessity answer','anonymous',[],'two source derivations each necessary')
for n,name in [(16,'רבי אחא בר יעקב'),(17,'רב פפא'),(18,'רב נחמן בר יצחק')]:
 A(n,'a1','אמר '+name,name,'transmitter',[name],'reports consensus and its proof',chain=[name,'הכל'])
 A(n,'a2','הכל מודים','הכל','collective',['הכל'],'local consensus; individual membership not enumerated')
A(19,'a1','אמר רב אשי','רב אשי','speaker',['רב אשי'],'vine-wine extension')
A(20,'a1','מתקיף לה רבינא','רבינא','speaker',['רבינא'],'flax counterexample objection')
A(20,'a2','א"ל זה נשתנה ריחו וזה לא נשתנה ריחו','א"ל','anonymous',['רב אשי'],'smell distinction reply',unc=['Rav Ashi is plausible respondent from dialogue, not explicitly named here.'])
# Link precise claims and questions; no outside accepted record IDs are presumed.
def EDGE(n,k,src,tgt,rel,q,explicit=True):
 def resolve(x): return cmeta[x][1] if x in cmeta else Qids[x] if x in Qids else x
 a,b=resolve(src),resolve(tgt)
 return add(n,k,'edges',{'source_id':a,'target_id':b,'relation':rel,'explicitness':'source_explicit' if explicit else 'editorial_reconstruction'},q,origin='source_paraphrase' if explicit else 'editorial_inference',links=[a,b])
EDGE(1,'e1','c3','q1','answer','אמר לך רב הונא רבן שמעון בן גמליאל אהעמיד קאי דנחית לדרי')
EDGE(1,'e2','q1','c2','objection','מאי אפילו עד עשרה דורות')
EDGE(2,'e1','c5','q2','objection','וולדי ולדות לא תיובתא דרב יהודה')
EDGE(2,'e2','c6','q2','answer','אמר לך רב יהודה אימא הן וולדותיהן')
EDGE(2,'e3','c6','c4','correction','אימא הן וולדותיהן')
EDGE(3,'e1','c8','q3','answer','אמר לך רב הונא אימא הן וולדות פטור')
EDGE(3,'e2','c9','c7','correction','וולדי ולדות חייב')
EDGE(3,'e3','c7','c4','continuation','איכא דאמרי',False)
EDGE(4,'e1','c10','c11','distinction',"ר' מאיר מחייב וחכמים פוטרין")
EDGE(5,'e1','c13','c12','objection','ולית ליה לרבי מאיר (במדבר יח, יז) אך בכור שור עד שיהא הוא שור ובכורו שור')
EDGE(5,'e2','c12','q4','answer','אילימא לבכורה')
EDGE(6,'e1','c14','q4','answer','אלא לראשית הגז')
EDGE(6,'e2','c15','c14','objection','ולית ליה הא דתנא דבי רבי ישמעאל כבשים שצמרן קשה פטורין מראשית הגז')
EDGE(6,'e3','c16','c15','support','שנאמר (איוב לא, כ) ומגז כבשי יתחמם')
EDGE(7,'e1','c17','q7','answer','ברחל שילדה מין עז ואביו תייש')
EDGE(7,'e2','c18','c19','distinction',"דר' מאיר סבר חוששין לזרע האב ורבנן סברי אין חוששין לזרע האב")
EDGE(7,'e3','c17','q4','answer','לענין אותו ואת בנו קמיפלגי')
EDGE(8,'e1','q8','c18','objection','אי הכי ליפלגו בחוששין לזרע האב בעלמא בפלוגתא דחנניה ורבנן')
EDGE(9,'e1','c21','q4','answer','אלא לעולם לבכורה')
EDGE(9,'e2','c22','q9','answer','ברחל בת רחל בת עז')
EDGE(9,'e3','c23','c12','qualification','מר סבר זיל בתר אימיה והאי לאו נדמה הוא',False)
EDGE(10,'e1','c24','c23','distinction','ומר סבר זיל בתר אימיה דאימיה והאי נדמה הוא')
EDGE(11,'e1','c25','c22','distinction','ואיבעית אימא ברחל בת עז בת רחל')
EDGE(11,'e2','c27','c26','distinction','ומר סבר לא חזרה שייות למקומן')
EDGE(12,'e1','c28','q4','answer','רב אשי אמר כגון שיש בו מקצת סימנין')
EDGE(12,'e2','c29','q10','answer','ומאן חכמים ר"ש')
EDGE(12,'e3','c30','c11','qualification','ר"ש דאמר עד שיהא ראשו ורובו דומה לאמו')
EDGE(13,'e1','c32','q11','answer','אמר קרא (במדבר כח טו) אחד המיוחד ובא מששת ימי בראשית')
EDGE(13,'e2','c31','c10','qualification','מודה ר"מ בשעיר של ראש חדש דבעינן בן שעירה')
EDGE(14,'e1','c34','c32','objection','והא מהכא נפקא מהתם נפקא (ויקרא כב, כז) שור או כשב פרט לכלאים או עז פרט לנדמה')
EDGE(15,'e1','c37','q12','answer','צריכא')
EDGE(15,'e2','c35','c34','qualification','דאי מהתם הוה אמינא ה"מ היכא דלא נחת לדרי אבל היכא דנחת אימא לא')
EDGE(15,'e3','c36','c32','qualification','ואי מהכא הוה אמינא ה"מ לגבי קרבן חובה אבל נדבה לא צריכא')
EDGE(16,'e1','c39','c38','support','שנאמר (דברים כב, יא) לא תלבש שעטנז מה פשתן שלא נשתנה אף צמר שלא נשתנה')
EDGE(17,'e1','c41','c40','support','שנאמר לא תלבש שעטנז גדילים תעשה לך מה פשתן שלא נשתנה אף צמר שלא נשתנה')
EDGE(18,'e1','c43','c42','support','שנאמר (ויקרא יג, מז) בבגד צמר או בבגד פשתים מה פשתים שלא נשתנה אף צמר שלא נשתנה')
EDGE(19,'e1','c45','q13','answer','זבח ונסכים מה זבח שלא נשתנה אף נסכים שלא נשתנו')
EDGE(19,'e2','c45','c44','support','מה זבח שלא נשתנה אף נסכים שלא נשתנו')
EDGE(19,'e3','c44','c43','analogy','אף אנו נאמר',False)
EDGE(20,'e1','c46','c44','objection','מתקיף לה רבינא הדלה פשתן על גבי היגא ה"נ דלישתני')
for j,target in enumerate(['c39','c41','c43']): EDGE(20,'e_flax'+str(j),'c47',target,'objection','א"כ לא מצית אמרת מה פשתן שלא נשתנה דהא פשתן נמי משתני')
EDGE(20,'e2','c48','q14','answer','א"ל זה נשתנה ריחו וזה לא נשתנה ריחו')
EDGE(20,'e3','c49','c48','distinction','זה נשתנה ריחו וזה לא נשתנה ריחו')
# Attach question IDs to positions where the claim is explicitly a local answer.
for r in R:
 if r['layer']=='positions':
  cid=r['content']['claim_id']
  candidates=[e['content']['target_id'] for e in R if e['layer']=='edges' and e['content']['source_id']==cid and e['content']['relation']=='answer' and by[e['content']['target_id']]['layer']=='questions']
  if candidates:r['content']['question_id']=candidates[0];r['links'].append(candidates[0])
notes={
1:'Read 16b:9–13: Rav Huna and Rav Yehuda differ about exempt generations. Retained Rabban Shimon ben Gamliel exemption, objection, and אמר לך reply; no Rav identity substitution.',
2:'Retained citation, negative inference, Rav Yehuda objection and proposed reading. אמר לך is reconstructed advocacy; not historical direct speech.',
3:'Retained איכא דאמרי as separate version, not harmonized with previous citation; exemption and obligation split into claims.',
4:'Retained lemma, Rav Oshaya transmission from Nehardea, and both opposing baraita rulings. Legal domain deferred to ensuing alternatives; transmitter not holder.',
5:'Retained Hoshaya request addressed to Rabba, intended Rav Huna consultation, domain query and firstborn objection. רבה not רבא; no actual Rav Huna answer inferred.',
6:'Retained fleece hypothesis, school teaching and Job proof; rejection inferred through interrogative challenge, not recorded as accepted Rabbi Meir law.',
7:'Retained factual conditions, same-day-slaughter domain and both paternal-seed views; later challenge/replacement prevents unconditional position assignment.',
8:'Retained generality objection and Hananya/Sages parallel without inventing their individual rulings.',
9:'Retained אלא replacement, three-generation setting, unnamed mother-based view; read 10–12 before leaving names unresolved.',
10:'Continuation read with 9; grandmother-based alternative remains unnamed. No question introduced in this declarative second alternative.',
11:'Both unnamed views and changed three-generation ordering retained; optional explanation not a retraction or merged factual setting.',
12:'Some-signs setting, identification query and Rabbi Shimon head-and-majority rule retained. Identification is local to Rav Ashi alternative.',
13:'Rabbi Yohanan transmits Rabbi Meir concession; query, Numbers proof, and ambiguity of explanatory voice retained. Continuation 14–15 read.',
14:'Retained source redundancy objection and separate hybrid/changed-appearance exclusions; 15 supplies two-way necessity response.',
15:'Both counterfactual limitations recorded as hypothetical, not final exceptions; צריכא closes redundancy objection.',
16:'Consensus no-lashes report kept distinct from permission; wool/flax analogy and Deuteronomy citation retained.',
17:'Tekhelet invalidity consensus, transmitter, verse juxtaposition and unchanged-wool analogy retained separately from prior no-lashes claim.',
18:'Affliction-impurity consensus and Leviticus analogy retained; no individual members invented for הכל.',
19:'Vine-on-fig condition, libation invalidity, query and sacrifice analogy retained; read Ravina challenge and smell reply in 20.',
20:'Counterexample, conditional attack on flax premise and two-part smell distinction retained. Respondent and referents inferred with uncertainty. Next segment 21 starts a new mishna, closing local exchange.'}
zero_q={4:'The segment introduces the lemma and transmits opposed baraita rulings; the explicit domain query begins in 17a:5, not this segment.',10:'ומר סבר states the second anonymous view; it introduces no explicit question.',11:'ואיבעית אימא offers an optional interpretation and two views, not an explicit interrogative.',15:'צריכא and two הוה אמינא clauses answer 17a:14; no separate question is voiced here.',16:'אמר ... הכל מודים is a consensus assertion followed by שנאמר proof; no explicit interrogative.',17:'אמר רב פפא reports consensus and scriptural analogy without a question cue.',18:'אמר רב נחמן בר יצחק reports consensus and scriptural analogy without a question cue.'}
coverage=[]
for n,s in enumerate(core,1):
 for layer in p['required_passes']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==s['id'] for e in r['evidence'])]
  if layer=='reconciliation': result='none_found_after_pass'; rationale='Actual source omission reread: '+notes[n]+' No additional omitted core item identified after this pass; provisional and unreviewed.'
  elif ids:result='records_found'; rationale=notes[n]
  else:
   assert layer=='questions' and n in zero_q,(n,layer)
   result='none_found_after_pass'; rationale=zero_q[n]+' Source anchor: '+s['text']
  coverage.append({'segment_id':s['id'],'layer':layer,'extraction_state':'completed','extraction_result':result,'record_ids':ids,'rationale':rationale})
proposal={'schema_version':'2.0.0-production','tractate':'Bekhorot','owner':'independent_source_only_reader:/root/bek_reader_dec6','epoch':1,'source_sha256':sha(S),'protocol_sha256':sha(B/'PROTOCOL.md'),'schema_sha256':sha(B/'schema.json'),'execution':{'route':'interactive_agent','agent_id':'/root/bek_reader_dec6','model_id':None},'records':R,'coverage':coverage,'open_tails':['No unresolved textual continuation at core end: 17a:20 replies, 17a:21 starts new mishna. Anonymous holders in 9–11 and inferred dialogical identities in 7/20 remain uncertain; no outside commentary used.','Owner/epoch are reader-local placeholders only; this is independent evidence, not an authorized canonical production submission.']}
# Mechanical validation only; substantive judgments above were manually authored.
import jsonschema
jsonschema.validate(proposal,json.loads((B/'schema.json').read_text('utf-8-sig')))
assert len(coverage)==160
for r in R:
 for e in r['evidence']:
  s=next(x for x in core if x['id']==e['segment_id']);assert s['text'][e['start_char']:e['end_char']]==e['quote']
 for rid in r['links']:assert rid in by
for s in core:
 spans=[(e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==s['id']];assert sorted(spans)==[(0,len(s['text']))]
def save(name,obj):
 path=D/name
 assert not path.exists(),str(path)+' already exists; frozen bytes may not be overwritten'
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('INDEPENDENT_READING.json',proposal)
account={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pre_research_ack_utc':'2026-12-06T18:27:10Z','agent':'/root/bek_reader_dec6','semantic_input':'only neutral packet, pinned native source and common protocol/schema; required AGENT_HANDOFF exposure disclosed separately','source_edition':native['versionTitle'],'source_url':native['versionSource'],'license':native['license'],'core_refs':[s['ref'] for s in core],'core_segments':20,'coverage_cells':160,'context_credit':0,'context_read':'Relevant bounded reread: Bekhorot 16a:1–16b:13 and 17a:21–17b:8. Initial packet output also exposed portions of 15b and 18a–19b:8, unrelated following context; not counted as completed research or core credit. All packet/native strings mechanically compared.','continuation_assessment':'16b:9–13 supplies generation antecedent; 16b:2 supplies changed-appearance mishna; 17a:20 supplies reply; 17a:21 clearly transitions to new mishna. No further context required for these core threads.','exposure_exceptions':['Required AGENT_HANDOFF relative reads produced two differing handoff outputs (long modeling-history handoff then shorter source-index handoff), likely default/shared cwd variation. Both contained broad historical review summaries, not this Bekhorot block annotation. No referenced files, production outputs, tickets, authority, labels, candidate proposals or comparator findings opened. Initial large batched output truncated; bounded core and relevant context were reread separately.','No external web/secondary commentary consulted because this is expressly a pinned source-only reading.'],'status':'AI provisional; unreviewed; ineligible for ML; frozen before comparison','record_counts':{l:sum(r['layer']==l for r in R) for l in p['required_passes']},'initial_errors':['No semantic revision or failed generation run before this freeze. Read-output truncation and handoff ambiguity retained as above.'],'validation':'JSON schema, 160 unique segment-layer cells, all literal offsets, source hashes, record links, exact primary structure partition checked mechanically; this does not certify scholarly accuracy.','inputs':{str(x):sha(x) for x in [P,S,B/'PROTOCOL.md',B/'schema.json']}}
save('SOURCE_EXPOSURE_ACCOUNTING.json',account)
save('HASH_MANIFEST.json',{'frozen_utc':account['frozen_utc'],'files':{name:sha(D/name) for name in ['INDEPENDENT_READING.json','SOURCE_EXPOSURE_ACCOUNTING.json','build_reader.py']}})
print(json.dumps({'status':'frozen','records':len(R),'coverage_cells':len(coverage),'counts':account['record_counts'],'files':{name:sha(D/name) for name in ['INDEPENDENT_READING.json','SOURCE_EXPOSURE_ACCOUNTING.json','HASH_MANIFEST.json']}},indent=2))
