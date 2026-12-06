"""Explicit manual detached reading; build only on --build. No canonical writes."""
from pathlib import Path
import sys,json,hashlib,copy
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'research/bavli_production_v1/runner.py').exists())
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim')
BASE='7dcdaf06ec41f73bd06b6fea9c9e742057b5573d9e28839bc6ddddf7e765154b'
def build():
 j,ss=r.load(JOB); state=r.current(JOB)
 assert r.sha(r.encoded(state))==BASE and len(state['proposals'])==76
 assert r.read(JOB/'OWNER.json')==dict(epoch=3,owner='L04/nedarim_resume_20261126')
 auth=r.read(HERE/'AUTHORIZATION_075.json')
 assert r.sha((HERE/'AUTHORIZATION_075.json').read_bytes())=='ec627dec03b319d723b52a44420c247130013c57c0fa4de497f3e400218ea59d'
 refs={s['ref'].split(' ')[1]:s for s in ss.values()}; rows=[]
 def ev(ref,quote=None):
  s=refs[ref]; t=s['text']; quote=t if quote is None else quote
  if (ref,quote)==('67a:3','קיים אחד מהן למה לי'):
   assert t.count(quote)==2;a=t.rindex(quote)
  else:
   assert t.count(quote)==1,(ref,quote);a=t.index(quote)
  return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
 def add(key,layer,content,evidence,links=(),unc=(),origin='source_paraphrase'):
  ident='nd.r075.'+key;rows.append(dict(id=ident,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(unc),origin=origin));return ident
 def speech(key,ref,quote,holder=None,role=None,chain=(),act='assertion',comp='atomic',unc=(),extra=()):
  es=[ev(ref,quote)]; u=add(key+'.u','utterances',dict(textual_voice=holder or 'anonymous discussion',discourse_role=act,composition=comp),es,unc=unc)
  add(key+'.a','attributions',dict(surface=holder or 'anonymous',role=role or ('speaker' if holder else 'anonymous'),candidates=[holder] if holder else [],scope=u,transmission_chain=list(chain)),es+[ev(*x) for x in extra],[u],unc)
  return u
 def c(key,ref,quote,text,holder=None,mode='asserted',conditions=(),scope='Local source statement, not a later halachic decision',q=None,**kw):
  u=speech(key,ref,quote,holder,act=mode,**kw);es=[ev(ref,quote)]
  cid=add(key+'.c','claims',dict(proposition=text,conditions=list(conditions),scope=scope,assertion_mode=mode),es,[u],kw.get('unc',()))
  add(key+'.p','positions',dict(holder_candidates=[holder] if holder else [],claim_id=cid,question_id=q,conditions=list(conditions),local_status=mode+' in the local discussion'),es,[cid]+([q] if q else []),kw.get('unc',()))
  return cid
 def q(key,ref,quote,text,holder=None,conditions=(),**kw):
  u=speech(key,ref,quote,holder,act='explicit question',**kw)
  return add(key+'.q','questions',dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status='none'),[ev(ref,quote)],[u],kw.get('unc',()))
 def e(key,src,tgt,rel,ref,quote=None,editorial=False):
  if rel=='answer':
   target=next(x for x in rows if x['id']==tgt)
   if target['layer']=='questions':target['content']['answer_set_status']='partial'
  return add(key,'edges',dict(source_id=src,target_id=tgt,relation=rel,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[ev(ref,quote)],[src,tgt],origin='editorial_inference' if editorial else 'source_paraphrase')
 # Primary ownership follows local narrative units and the continuing derivation.
 groups=[('tasting','Vow requiring Judah and Shimon to taste',['66b:2','66b:3'],'closed'),('spitting','Garment spitting and the intended humiliation',['66b:4'],'closed'),('blemish','Finding a fitting feature and the name Likhlukhit',['66b:5','66b:6'],'closed'),('babel','Babylonian husband, literal instructions and Bava ben Buta',['66b:7','66b:8'],'closed'),('colophon','Printed chapter colophon',['66b:9'],'closed'),('joint','Betrothed maiden: joint annulment, confirmation and its rescission',['66b:10','67a:1','67a:2','67a:3','67a:4'],'closed'),('derivation','Scriptural derivation of father-betrothed partnership',['67a:5','67a:6','67b:1','67b:2','67b:3','67b:4','67b:5'],'open_right')]
 for key,title,rr,boundary in groups:add(key+'.s','structure',dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),[ev(x) for x in rr])
 vow=c('tastevow','66b:2','קונם שאי את נהנית לי עד שתטעימי תבשילך לרבי יהודה ולר"ש','A husband forbids his wife benefit from him until she has Rabbi Judah and Rabbi Shimon taste her cooking.',holder='unnamed husband',mode='conditional',conditions=['until both named sages taste her dish'],extra=[('66b:2','ההוא דאמר לה לדביתהו')],scope='Narrated vow formula; no final release outcome is stated in this narrative')
 tasted=c('tasted','66b:2',"ר' יהודה טעים",'Rabbi Judah tastes the dish.',scope='Narrated action, distinct from his ensuing reason')
 # Named actors of actions are not automatically new legal position holders; Judah speaks his reason below.
 peace=c('peace','66b:2','ומה לעשות שלום בין איש לאשתו אמרה תורה  שמי שנכתב בקדושה ימחה על המים המאררים בספק','Rabbi Judah quotes the Torah as allowing the holy written divine name to be erased into the bitter waters for peace between husband and wife even in doubt.',holder='רבי יהודה',conditions=['peace between husband and wife','the cited doubtful ordeal'],scope='Premise in Judah’s stated a-fortiori reasoning; not an independent anonymous ruling',extra=[('66b:2',"ר' יהודה טעים אמר")])
 speech('divinequote','66b:2','שמי שנכתב בקדושה ימחה על המים המאררים בספק',holder='divine voice quoted by the Torah',role='quoted_authority',chain=['רבי יהודה','Torah'],act='nested scriptural formulation',extra=[('66b:2','אמרה תורה')])
 af=c('af','66b:2','ואני על אחת כמה וכמה','Rabbi Judah applies the a-fortiori reasoning to himself.',holder='רבי יהודה',scope='His explicit reason for tasting; implied personal inconvenience is not specified',extra=[('66b:2',"ר' יהודה טעים אמר")])
 e('peace.support',peace,af,'support','66b:2');e('af.reason',af,tasted,'support','66b:2')
 refused=c('refused','66b:3','ר"ש לא טעים','Rabbi Shimon does not taste.',scope='Narrated refusal; not a reported judgment that the wife’s vow is released')
 firm=c('firm','66b:3','ימותו כל בני אלמנה ואל יזוז שמעון ממקומו','Rabbi Shimon declares: let all children of a widow die and Shimon not move from his place.',holder='רבי שמעון',scope='Exact severe rhetorical declaration, not an enacted death ruling or invented intention',extra=[('66b:3','ר"ש לא טעים אמר')])
 deterrent=c('deterrent','66b:3','כי היכי דלא לתרגלי למינדר','An additional reason is to prevent becoming accustomed to vowing.',holder='רבי שמעון',scope='ועוד continues Shimon’s rationale; no separate named speaker supplied',extra=[('66b:3','ר"ש לא טעים אמר')])
 e('firm.reason',firm,refused,'support','66b:3');e('deterrent.reason',deterrent,refused,'support','66b:3');e('practice.distinction',refused,tasted,'distinction','66b:3',editorial=True)
 spitvow=c('spitvow','66b:4','קונם שאי את נהנית לי עד שתרוקי בו ברשב"ג','Another husband forbids benefit until his wife spits at Rabban Shimon ben Gamliel.',holder='unnamed husband in spitting case',mode='conditional',conditions=['until she spits at Rabban Shimon ben Gamliel'],extra=[('66b:4','ההוא דאמר לדביתהו')])
 spat=c('spat','66b:4','אתת ורקק אלבושיה','She comes and spits on his garment.',scope='Narrated action; source does not say she spits on his body')
 humili=q('humili','66b:4','והא האי לזילותא קא מיכוין','But did not the husband intend humiliation?',holder='רב אחא מדפתי',extra=[('66b:4','א"ל רב אחא מדפתי לרבינא')])
 great=c('great','66b:4','מירק על מני דרשב"ג זילותא רבתא היא','Ravina answers that spitting on Rabban Shimon ben Gamliel’s garments is a great humiliation.',holder='רבינא',q=humili,extra=[('66b:4','א"ל רב אחא מדפתי לרבינא')],scope='Reply concerning fulfillment of intended humiliation; no separate explicit release formula is supplied')
 e('humili.objection',humili,spat,'objection','66b:4');e('great.answer',great,humili,'answer','66b:4')
 blem=c('blemvow','66b:5',"קונם שאי את נהנית לי עד שתראי מום יפה שביך לר' ישמעאל בר' יוסי",'A husband forbids benefit until his wife shows a fitting feature in herself to Rabbi Ishmael son of Rabbi Yosei.',holder='unnamed husband in feature case',mode='conditional',conditions=['until a מום יפה is shown to Rabbi Ishmael son of Rabbi Yosei'],extra=[('66b:5','ההוא דאמר לה לדביתהו')],unc=['The paradoxical wording מום יפה is preserved, not silently emended to an attractive body part.'])
 features=[('head','שמא ראשה נאה','סגלגל','head','round'),('hair','שמא שערה נאה','דומה לאניצי פשתן','hair','like bundles of flax'),('eyes','שמא עיניה נאות','טרוטות הן','eyes','terutot as printed'),('ears','שמא אזניה נאות','כפולות הן','ears','folded'),('nose','שמא חוטמה נאה','בלום הוא','nose','balum as printed'),('lips','שמא שפתותיה נאות','עבות הן','lips','thick'),('neck','שמא צוארה נאה','שקוט הוא','neck','shaqut as printed'),('belly','שמא כריסה נאה','צבה הוא','belly','swollen'),('feet','שמא רגליה נאות','רחבות כשל אווזא','feet','broad like a goose’s'),('name','שמא שמה נאה','לכלוכית שמה','name','Likhlukhit')]
 for key,qq,aa,part,description in features:
  query=q(key,'66b:6',qq,'Perhaps her '+part+' is attractive?',holder='רבי ישמעאל ברבי יוסי',extra=[('66b:5',"לר' ישמעאל בר' יוסי"),('66b:6','אמר להם')],conditions=['seeking a מום יפה in the narrated vow'],unc=['Speaker inferred from narrative continuity across66b5–6; not Rabbi Ishmael of the preceding tooth episode.'])
  answer=c(key+'answer','66b:6',aa,'The interlocutors describe her '+part+' as '+description+'.',holder='unnamed interlocutors',q=query,extra=[('66b:6','אמרו לו')],scope='Reported description answering this particular feature question; no independent medical diagnosis or adopted disparagement',unc=['Aramaic descriptors are retained literally where lexical precision is uncertain.'] if key in ['eyes','nose','neck'] else ())
  e(key+'.answer',answer,query,'answer','66b:6',aa)
 fitting=c('fitting','66b:6','יפה קורין אותה לכלוכית שהיא מלוכלכת במומין','Rabbi Ishmael son of Rabbi Yosei says that she is aptly called Likhlukhit because she is marked by blemishes.',holder='רבי ישמעאל ברבי יוסי',extra=[('66b:5',"לר' ישמעאל בר' יוסי"),('66b:6','אמר להן')],scope='The narrative’s wordplay on fitting name, not a modern evaluative assertion',unc=['Identity is supplied by preceding narrative introduction.'])
 released=c('release','66b:6','ושרייה','He releases her.',scope='Narrator’s reported release; holder identified separately from the preceding continuous Ishmael narrative')
 next(x for x in rows if x['id']=='nd.r075.release.p')['content']['holder_candidates']=['רבי ישמעאל ברבי יוסי']
 add('release.holder.a','attributions',dict(surface="ר' ישמעאל בר' יוסי",role='position_holder',candidates=['רבי ישמעאל ברבי יוסי'],scope=released,transmission_chain=[]),[ev('66b:6','ושרייה'),ev('66b:5',"לר' ישמעאל בר' יוסי")],[released],['Holder derived from66b5–6 narrative continuity; narrator remains anonymous.'])
 e('fitting.support',fitting,released,'support','66b:6')
 migration=c('migration','66b:7','ההוא בר בבל דסליק לארעא דישראל נסיב איתתא','A Babylonian man goes up to the land of Israel and marries a woman.',comp='composite',scope='Narrative introduction; neither spouse is named')
 for key,quote,prop in [('two','בשילי לי תרי טלפי','The husband asks her to cook two talfei.'),('measure','בשילי לי גריוא','The next day he asks her to cook a griva measure.'),('lamps','זילי אייתי לי תרי בוציני','He tells her to bring two butzinei.')]:
  c(key,'66b:7',quote,prop,holder='Babylonian husband',scope='Quoted instruction with source lexeme preserved; no gloss imported from commentary',extra=[('66b:7',None)],unc=['The narrative exploits wording or dialect; intended lexical referent is not explicit in the pinned line.'])
 cooked=c('cooked','66b:7','בשילה ליה תרי טלפי  רתח עלה','She cooks two talfei and he becomes angry.',comp='composite',scope='Narrated result; a cause beyond the depicted misunderstanding is not invented')
 quantity=c('quantity','66b:7','בשילה ליה גריוא','She cooks a griva measure.',scope='Literal narrated compliance with the second instruction')
 lamps=c('brought','66b:7','אזלת ואייתי ליה תרי שרגי','She goes and brings two lamps.',scope='Narrated response to the butzinei instruction; the intended alternative object is not specified in this text')
 breakit=c('break','66b:8','זילי תברי יתהון על רישא דבבא','The husband instructs her to break them on the resha de-bava.',holder='Babylonian husband',scope='Exact phrase retained; subsequent narrative interprets it through Bava ben Buta, while ordinary doorway sense is a lexical interpretation',unc=['Do not silently put the sage’s name into the husband’s intention.'])
 judge=c('judge','66b:8','הוה יתיב בבא בן בוטא אבבא וקא דאין דינא','Bava ben Buta is sitting at the entrance and judging.',scope='Narrated judicial activity; no particular legal decision is recorded')
 broke=c('broke','66b:8','אזלת ותברת יתהון על רישיה','She goes and breaks them on his head.',scope='Narrated action concerning Bava ben Buta, not a sanctioned general instruction')
 what=q('what','66b:8','מה הדין דעבדת','What is this that you have done?',holder='בבא בן בוטא',extra=[('66b:8','הוה יתיב בבא בן בוטא אבבא וקא דאין דינא')])
 commanded=c('commanded','66b:8','כך ציוני בעלי','The wife answers that her husband instructed her thus.',holder='Babylonian man’s wife',q=what,extra=[('66b:8','אמרה ליה')],scope='Her account of the command; not proof that husband intended the sage to be hit')
 fulfilled=c('fulfilled','66b:8','את עשית רצון בעליך','Bava ben Buta says she has carried out her husband’s will.',holder='בבא בן בוטא',extra=[('66b:8','הוה יתיב בבא בן בוטא אבבא וקא דאין דינא')],scope='Attributed conciliatory response, not universal legal authorization')
 blessing=c('blessing','66b:8','המקום יוציא ממך שני בנים כבבא בן בוטא','Bava ben Buta blesses her that God bring forth from her two sons like Bava ben Buta.',holder='בבא בן בוטא',extra=[('66b:8','הוה יתיב בבא בן בוטא אבבא וקא דאין דינא')],scope='Blessing, not a report that these sons were later born')
 next(x for x in rows if x['id']=='nd.r075.blessing.u')['content']['discourse_role']='blessing'
 e('commanded.answer',commanded,what,'answer','66b:8');e('blessing.reason',fulfilled,blessing,'support','66b:8',editorial=True)
 speech('colophon','66b:9','הדרן עלך רבי אליעזר',act='printed chapter colophon',holder=None)
 joint=c('joint','66b:10','המאורסה אביה ובעלה מפירין נדריה','The father and husband of a betrothed maiden jointly annul her vows.',conditions=['נערה המאורסה'],scope='Anonymous Mishnah rule; joint requirement explained in67a2')
 # Preserve markup-containing נערה in primary source and attach it as claim evidence context.
 next(x for x in rows if x['id']==joint)['evidence']=[ev('66b:10')]
 onefather=c('onefather','67a:1','הפר האב ולא הפר הבעל','The case where the father annuls but the husband does not is included in the failure of annulment.',mode='conditional',conditions=['father alone annuls'],scope='Shares the concluding אינו מופר with the reciprocal branch')
 onehusband=c('onehusband','67a:1','הפר הבעל ולא הפר האב אינו מופר','When the husband annuls but the father does not, it is not annulled.',mode='conditional',conditions=['husband alone annuls'])
 # Complete the exact consequence evidence for the first branch without collapsing branches.
 next(x for x in rows if x['id']==onefather)['evidence'].append(ev('67a:1','אינו מופר'))
 confirm=c('confirm','67a:1','ואין צריך לומר שקיים אחד מהן','Needless to say, annulment fails if one of them confirms the vow.',mode='conditional',conditions=['one party confirms'],scope='Mishnah formulation; later rescission-of-confirmation case explains its necessity')
 redundant=q('redundant','67a:2','היינו רישא אביה ובעלה מפירין נדריה','Is this not already the opening rule that her father and husband annul her vows?')
 either=c('either','67a:2','מהו דתימא  או אביה או בעלה קתני','One might have read the opening as either her father or her husband.',mode='hypothetical',scope='Explicit rejected reading in the מהו דתימא ... קמ"ל frame')
 teaches=c('teaches','67a:2','קמ"ל','The repetition teaches against that either-party-alone reading.',q=redundant,scope='Consequence supplied by67a1; this is not an independent unnamed alternative ruling')
 e('teaches.answer',teaches,redundant,'answer','67a:2');e('teaches.correction',teaches,either,'correction','67a:2');e('teaches.support',onehusband,teaches,'support','67a:2',editorial=True)
 why=q('whyconfirm','67a:3','למה לי למיתנא','Why teach the clause about one confirming?')
 argument=c('confirmargument','67a:3','השתא יש לומר הפר זה בלא זה ולא כלום','The challenge reasons that one party’s annulment without the other already does nothing.',scope='Premise of redundancy challenge, not its resolution')
 whyagain=q('whyagain','67a:3','קיים אחד מהן למה לי','Why then add the case where one confirms?',conditions=['even annulment by one alone is ineffective'])
 needed=c('needed','67a:3','צריכא למיתני','The discussion replies that the clause must be taught.',q=why,scope='Answer introduction; concrete case follows67a4')
 e('argument.support',argument,whyagain,'support','67a:3');e('needed.answer',needed,why,'answer','67a:3')
 case=c('rescissioncase','67a:4','כגון דהפר אחד מהן וקיים אחד וחזר המקיים ונשאל על הקמתו','The case has one annulling and one confirming, after which the confirmer obtains release from the confirmation.',comp='composite',conditions=['one annulment','other party confirmation','subsequent consultation/release concerning that confirmation'],scope='Hypothetical case explaining the Mishnah’s otherwise redundant clause')
 erased=c('erased','67a:4','מהו דתימא  מאי דאוקי הא עקריה','One might think the confirmation has been uprooted and the previous annulment could now suffice.',mode='hypothetical',conditions=['confirmation subsequently rescinded'],scope='Rejected sufficiency inference, not final ruling')
 together=c('together','67a:4','קמ"ל דמפירין שניהם בבת אחת','The teaching requires that the two annul together.',conditions=['the confirmation-and-rescission case'],scope='Exact בבת אחת preserved; the text here does not measure simultaneity or require the same clock instant')
 e('case.answer',case,whyagain,'answer','67a:4');e('case.qualification',case,needed,'qualification','67a:4');e('together.correction',together,erased,'correction','67a:4');e('together.qualification',together,confirm,'qualification','67a:4')
 where=q('where','67a:5','מנלן','From where is joint annulment by father and husband of a betrothed maiden derived?',conditions=['נערה המאורסה'])
 verse=c('verse','67a:5','ואם היו תהיה לאיש ונדריה עליה','Rabbah cites Numbers30:7, concerning becoming a man’s and her vows upon her.',holder='רבה',role='speaker',extra=[('67a:5','אמר רבה  אמר קרא')],scope='Rabbah as printed here;68a2 spells רבא in its retrospective discussion, identity not silently harmonized',unc=['Printed רבה at67a5 versus רבא at68a2; retain local spelling rather than identifying the two.'])
 speech('scripture','67a:5','ואם היו תהיה לאיש ונדריה עליה',holder='Torah',role='quoted_authority',chain=['רבה','Torah'],act='scriptural citation',extra=[('67a:5','אמר רבה  אמר קרא')])
 derived=c('derived','67a:5','מכאן לנערה המאורסה שאביה ובעלה מפירין נדריה','Rabbah derives that the father and husband jointly annul the betrothed maiden’s vows.',holder='רבה',q=where,extra=[('67a:5','אמר רבה')],conditions=['נערה המאורסה'],scope='Proposed derivation tested by the following anonymous alternatives; text preserved through67b8 context')
 e('derived.answer',derived,where,'answer','67a:5');e('verse.support',verse,derived,'support','67a:5')
 married=c('married','67a:5','אימא האי קרא בנשואה כתיב','The anonymous discussion proposes that this verse concerns a fully married woman.',mode='hypothetical',scope='אימא is a proposed objection, not accepted interpretation')
 e('married.objection',married,derived,'objection','67a:5')
 separate=c('separate','67a:6','אי משום נשואה קרא אחרינא כתיב','The answer says there is a separate verse for the fully married woman.',conditions=['if the referent is a married woman'],scope='Anonymous response introducing Numbers30:11')
 house=c('house','67a:6','ואם בית אישה נדרה','The separate scriptural verse speaks of her vowing in her husband’s house.',holder='Torah',role='quoted_authority',scope='Numbers30:11 quoted as evidence; Torah is quoted authority, not an amora')
 e('house.support',house,separate,'support','67a:6');e('separate.answer',separate,married,'answer','67a:6')
 both=c('both','67a:6','אימא תרוייהו בנשואה','The discussion proposes that both verses concern the fully married woman.',mode='hypothetical')
 whytwo=q('whytwo','67a:6','תרי קראי בנשואה למה לי','Why would two verses concerning the married woman be needed?',conditions=['proposed both-verses-about-marriage reading'])
 prior=c('prior','67a:6','למימר שאין הבעל מיפר בקודמין','The proposal allocates the extra verse to teaching that the husband does not annul earlier vows.',mode='hypothetical',q=whytwo,conditions=['both verses construed as concerning marriage'],scope='Proposed explanation under challenge in67b1, not denial of the substantive rule')
 e('both.objection',both,separate,'objection','67a:6');e('prior.answer',prior,whytwo,'answer','67a:6')
 implicit=q('implicit','67b:1','ולאו ממילא שמעת מינה','Is this not already implied?',conditions=['claimed need for an extra verse to exclude earlier vows'],unc=['Elliptical referent is the preceding earlier-vow argument; exact mechanism is not restated in this short source segment.'])
 e('implicit.objection',implicit,prior,'objection','67b:1')
 kiddushin=c('kiddushin','67b:2','דהויה קדושין משמע','An alternative answer says that havayah signifies betrothal.',scope='איבעית אימא explicitly marks an alternative lexical answer to the married-woman proposal')
 e('kiddushin.answer',kiddushin,married,'answer','67b:2');e('kiddushin.objection',kiddushin,both,'objection','67b:2');e('kiddushin.support',kiddushin,derived,'support','67b:2')
 fatheralone=c('fatheralone','67b:3','אימא אב לחודיה מיפר','The discussion proposes that the father alone annuls.',mode='hypothetical',conditions=['betrothed daughter'],scope='Proposal challenged by the redundancy argument within this segment')
 fatherverse=q('fatherverse','67b:3','ואסרה איסר בית אביה יניא אותה למה לי','Why then is the verse about restraint in her father’s house and his preventing her needed?',conditions=['if the father alone annuls even where a betrothed husband is present'])
 fatherlogic=c('fatherlogic','67b:3','השתא י"ל במקום ארוס מיפר אב לחודיה','On that proposal, the father alone annuls even in the presence of a betrothed husband.',mode='conditional',conditions=['father-alone hypothesis'],scope='Premise in the reductive a-fortiori argument, not adopted independent power')
 without=q('without','67b:3','שלא במקום ארוס מיבעיא','Is there any need to teach the father’s power when no betrothed husband is present?',conditions=['father supposedly can annul alone even with a betrothed husband'])
 e('fatheralone.objection',fatheralone,derived,'objection','67b:3');e('fatherverse.objection',fatherverse,fatheralone,'objection','67b:3');e('fatherlogic.support',fatherlogic,without,'support','67b:3');e('without.objection',without,fatheralone,'objection','67b:3')
 asymmetric=c('asymmetric','67b:4','אב ליבעי ארוס וארוס לחודיה מיפר','The next proposal is that the father needs the betrothed husband, while the betrothed husband annuls alone.',mode='hypothetical',comp='composite',conditions=['betrothed maiden'],scope='Asymmetric power proposal; not the accepted conclusion of joint annulment')
 fatherwhy=q('fatherwhy','67b:4','אב דכתב רחמנא למה לי','Why would the Torah then write the father?',conditions=['betrothed husband can annul alone'])
 confirms=c('confirmpower','67b:4','מיבעי ליה דאי הקים הקים','The proposal answers that the father is written so that his confirmation takes effect.',mode='hypothetical',q=fatherwhy,conditions=['asymmetric-power proposal'],scope='Suggested role for father within an objection; subsequent argument rejects the sufficiency of this reading')
 e('asymmetric.objection',asymmetric,derived,'objection','67b:4');e('confirms.answer',confirms,fatherwhy,'answer','67b:4')
 housewhy=q('housewhy','67b:5','א"כ בית אישה נדרה למאי כתב','If so, why is the verse about a vow in her husband’s house written?',conditions=['betrothed husband alone would annul despite father’s presence'])
 stronger=c('stronger','67b:5','ומה במקום אב ארוס מיפר לחודיה','Under the proposed reading, the betrothed husband annuls alone even where the father is present.',mode='conditional',conditions=['asymmetric-power hypothesis'],scope='Premise of a-fortiori objection, not an accepted standalone ruling')
 nofather=q('nofather','67b:5','שלא במקום אב מיבעיא','Need this power be taught where the father is absent?',conditions=['betrothed husband supposedly annuls alone even where the father is present'])
 e('housewhy.objection',housewhy,asymmetric,'objection','67b:5');e('stronger.support',stronger,nofather,'support','67b:5');e('nofather.objection',nofather,asymmetric,'objection','67b:5')
 # Preserve repeated source occurrences without making them new unique topics.
 for key,ref,quote,target in [('confirmlemma','67a:3','ואין צריך לומר שקיים אחד מהן',confirm),('jointlemma','67a:5','ונערה המאורסה אביה ובעלה מפירין נדריה',joint)]:
  lemma=speech(key,ref,quote,act='repeated Mishnah formulation')
  e(key+'.quotation',lemma,target,'quotation',ref,quote)
 for key,holder,quote,ref in [('tasted','רבי יהודה',"ר' יהודה טעים",'66b:2'),('refused','רבי שמעון','ר"ש לא טעים','66b:3')]:
  cid='nd.r075.'+key+'.c'
  next(x for x in rows if x['id']=='nd.r075.'+key+'.p')['content']['holder_candidates']=[holder]
  add(key+'.holder.a','attributions',dict(surface=quote,role='position_holder',candidates=[holder],scope=cid,transmission_chain=[]),[ev(ref,quote)],[cid])
 notes={
 '66b:2':'Reread the benefit-vow condition naming both sages, Judah’s actual tasting, Torah/name-erasure peace premise and explicit personal a-fortiori conclusion. Nested divine wording is quoted authority; Judah remains speaker and actor. No interrogative or final vow release is stated.',
 '66b:3':'Reread Shimon’s non-tasting, severe rhetorical declaration and additional deterrence rationale. No death decree or final release is inferred. His refusal contrasts with Judah’s action, without inventing a debate uttered directly between them. No question occurs.',
 '66b:4':'Reread the spitting condition, garment action, Aha of Difti’s intended-humiliation objection and Ravina’s great-humiliation reply. Garment and body remain distinct; no unprinted formal release is created.',
 '66b:5':'Reread the new vow and the exact מום יפה condition naming Ishmael son of Yosei. Continuation66b6 identifies the questioner/decision holder contextually; do not confuse him with earlier Rabbi Ishmael. This line has no interrogative of its own; cross-boundary attribution evidence is covered.',
 '66b:6':'Reread ten distinct perhaps questions: head, hair, eyes, ears, nose, lips, neck, belly, feet and name; retain all ten interlocutor replies, fitting-name wordplay and named holder of narrated release. Physical descriptions stay reported, with uncertain lexical glosses explicit. Each question has its exact represented answer, not a certified comparable alternative set.',
 '66b:7':'Reread migration and marriage, two talfei request and cooking/anger, next-day griva request and cooking, butzinei request and two lamps brought. Imperatives are not interrogatives; narrative succession alone is not a proof edge. Preserve dialect terms without inventing what object he intended.',
 '66b:8':'Reread break-on-resha-debava instruction, Bava ben Buta judging at entrance, breaking on his head, his question, wife’s explanation, his conciliatory assessment and two-sons blessing. Distinguish command, wife’s interpretation, reported actions and blessing; no historical birth claim or general permission.',
 '66b:9':'Reread markup and chapter colophon only. Primary structure partitions every character and utterance preserves printed liturgical/editorial text. No legal or factual proposition, position, question or argument is supplied; Rabbi Eliezer in title is not speaking.',
 '66b:10':'Reread Mishnah opening and betrothed-maiden restriction, father and husband joint annulment. No interrogative or standalone proof is present in this segment; joint requirement is clarified67a2 and its derivation opens67a5.',
 '67a:1':'Reread both reciprocal one-party-annulment failures plus the one-confirming clause. All conditions retained; the first branch shares אינו מופר with second. No interrogative. Confirmation rescission is addressed67a4, not silently generalized.',
 '67a:2':'Reread rhetorical redundancy question and its quotation of the opening, hypothetical either/or reading and קמ"ל rejection. Do not retain either-party-alone as an accepted rule.',
 '67a:3':'Reread repeated confirmation lemma, both why formulations, premise that one annulment alone is ineffective, and reply introduction צריכא למיתני. Its substantive case follows67a4; no premature no-answer conclusion.',
 '67a:4':'Reread the full annulment/confirmation/subsequent rescission sequence, proposed uprooting inference and jointly-annul conclusion. Preserve בבת אחת without importing exact clock simultaneity; hypothetical inference is rejected rather than historical retraction.',
 '67a:5':'Reread repeated maiden rule, מנלן question, Rabbah as printed, Numbers30:7 citation and derivation, then anonymous married-woman alternative. 68a2 retrospectively spells Rava; no identity normalization from name order. Anonymous אימא remains proposed interpretation.',
 '67a:6':'Reread separate-marriage-verse answer and Numbers30:11, both-verses-marriage proposal, why-two-verses question and earlier-vows explanation. The latter is a proposal challenged67b1, not a rejected substantive prohibition of earlier-vow annulment.',
 '67b:1':'Reread elliptical rhetorical already-implied challenge in relation to67a6. No explicit new claim is manufactured solely to fill a layer. The referent is preceding earlier-vow inference; exact omitted derivation is not inserted.',
 '67b:2':'Reread איבעית אימא alternative lexical argument havayah means betrothal. This answers the marriage reading; no new interrogative here and no attribution of anonymous reasoning to Rabbah by adjacency.',
 '67b:3':'Reread father-alone proposal, father-house verse redundancy question, conditional premise in presence of betrothed husband and a-fortiori rhetorical question about absence. Proposed power is not accepted final rule; no named author for anonymous objections.',
 '67b:4':'Reread asymmetric father-needs-husband/husband-alone proposal, why-write-father question and suggested confirmation power answer. These are within the objection, not final conclusions; keep both asymmetrical limbs.',
 '67b:5':'Reread husband-house-verse redundancy question and conditional a-fortiori premise/question. Context67b6 proposes earlier-vow allocation,67b7 contrasts betrothed earlier vows,67b8 concludes father partnership;68a1–2 adds the school-of-Ishmael derivation and discusses verse allocations. Core ends midargument: open-right structure remains; no context credit or invented missing endpoints.'}
 core=[x['ref'].split(' ')[1] for x in auth['core_coordinates']]
 cov=[]
 for ref in core:
  sid=refs[ref]['id']
  for layer in r.LAYERS:
   ids=[x['id'] for x in rows if x['layer']==layer and any(v['segment_id']==sid for v in x['evidence'])]
   rationale=notes[ref]+' '+({'reconciliation':'Source-based omission reread checks every clause, narration, reported speech, hypothetical and conditional status, typed roles, local relations and continuation. This pass has no separate semantic-record type.','questions':'Explicit interrogatives retained; imperatives and אימא proposals not forced into question records. None is absent represented answer inventory, never evidence of absent source answers.','edges':'Supported directed relations retained; no edge is added merely for narrative sequence.'}.get(layer,layer+' pass explicitly assesses the distinctions above; zero records means no independent object of this layer beyond the listed source acts.'))
   cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 p=dict(schema_version=r.VERSION,tractate='Nedarim',owner='L04/nedarim_resume_20261126',epoch=3,source_sha256=j['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/nd075_writer',model_id=None),records=rows,coverage=cov,open_tails=['nd.r075.derivation.s'])
 r.immutable(HERE/'proposal_075.json',r.encoded(p))
 context=dict(actual_start_utc='2026-12-06 19:05:19 UTC',core_refs=['Nedarim '+x for x in core],fully_reviewed_context_refs=['Nedarim 66b:1','Nedarim 67b:6','Nedarim 67b:7','Nedarim 67b:8','Nedarim 68a:1','Nedarim 68a:2','Nedarim 68a:3'],incidental_display_only_refs=['Nedarim 66a:'+str(i) for i in range(1,16)]+['Nedarim 68a:4','Nedarim 68a:5','Nedarim 68b:1','Nedarim 68b:2','Nedarim 68b:3'],context_extraction_credit=0,source_notes=notes,open_tail='nd.r075.derivation.s',continuation='67b6–8 concludes the present reductive argument through father partnership.68a1–2 gives alternative school-of-Ishmael derivation and retrospective Rava spelling.68a3 starts a new cutting/weakening question. These are read for scope only and will require their own full eight-pass extraction.',question_inventory='ND121 retained; partial identifies actual represented answer edges, never full alternatives, choice-QA or absent-source-answer certification.',historical_restrictions='ND121 U1/U2 and restrictions, original073 F01, bounded074 closure only, F02–F09/source467/comparison471/repair475 all unchanged; no inherited review credit or admission.',fresh_reader_material_accessed=False)
 r.immutable(HERE/'scope_075.json',r.encoded(context))
 print(json.dumps(dict(records=len(rows),coverage=len(cov),proposal_sha256=r.sha(r.encoded(p)))))
if __name__=='__main__':
 assert sys.argv[1:]==['--build'];build()
