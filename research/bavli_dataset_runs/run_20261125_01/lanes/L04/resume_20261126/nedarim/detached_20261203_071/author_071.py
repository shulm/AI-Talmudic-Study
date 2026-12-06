"""Explicit manual detached reading; build only on --build. No canonical writes."""
from pathlib import Path
import sys,json,hashlib,copy
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'research/bavli_production_v1/runner.py').exists())
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim')
BASE='7d9b6947557eaf3b807e913f1acde3c82ca39e9124610980288d993b33f1fa3b'
def build():
 j,ss=r.load(JOB); state=r.current(JOB)
 assert r.sha(r.encoded(state))==BASE and len(state['proposals'])==72
 assert r.read(JOB/'OWNER.json')==dict(epoch=3,owner='L04/nedarim_resume_20261126')
 auth=r.read(HERE/'AUTHORIZATION_033.json')
 assert r.sha((HERE/'AUTHORIZATION_033.json').read_bytes())=='c87aa2f2c5db5c9566260657047e65b63aebaed72618cfe13e0bce448ec88d89'
 refs={s['ref'].split(' ')[1]:s for s in ss.values()}; rows=[]
 def ev(ref,quote=None):
  s=refs[ref]; t=s['text']; quote=t if quote is None else quote
  assert t.count(quote)==1,(ref,quote)
  a=t.index(quote);return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
 def add(key,layer,content,evidence,links=(),unc=(),origin='source_paraphrase'):
  ident='nd.r071.'+key;rows.append(dict(id=ident,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(unc),origin=origin));return ident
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
 # Primary structures follow semantic units, not page divisions. Noncontiguous Mishnah/Gemara evidence remains explicit.
 groups=[('honor','Parental and divine honor as openings; Abaye and Rava explanations and the parental exception',['64a:1','64a:2','64a:5','64b:1','64b:2','64b:3']),('novelty','New developments as openings; death proof, poverty reinterpretation, and four compared to dead',['64a:3','64a:4','64b:4','64b:5','64b:6']),('oath','Release in the other party’s presence: Moses derivation and Zedekiah narrative',['65a:1','65a:2','65a:3','65a:4']),('condition','Meir’s quasi-new development cases; contingent vow versus preexisting mistake and unresolved duplication',['65a:5','65a:6','65b:1']),('charity','Torah prohibitions and supporting the poor as openings; objection and immediate need',['65b:2','65b:3'])]
 for key,title,rr in groups:add(key+'.s','structure',dict(title=title,primary=True,boundary='closed',legacy_ids=[]),[ev(x) for x in rr])
 elhon=c('elhon','64a:1','אליעזר אומר פותחין לאדם בכבוד אביו ואמו','Rabbi Eliezer permits opening a vow through the honor of the vower’s father and mother.',holder='רבי אליעזר',role='quoted_authority',extra=[('64a:1',None)])
 sahon=c('sahon','64a:1','וחכמים אוסרין','The sages prohibit opening on parental honor.',holder='חכמים',role='collective',scope='Opposes Rabbi Eliezer’s general opening; exception follows64a2')
 e('sahon.objection',sahon,elhon,'objection','64a:1')
 zadok=c('zadok','64a:2','אמר רבי צדוק עד שפותחין לו בכבוד אביו ואמו יפתחו לו בכבוד המקום','Rabbi Tzadok proposes that if parental honor is used, divine honor should be used as an opening.',holder='רבי צדוק',role='quoted_authority',mode='conditional',conditions=['acceptance of honor-based openings'],scope='Comparative argument, not an independent unconditional permission')
 nonv=c('nonv','64a:2','אם כן אין נדרים','The Mishnah states the consequence: if so there are no vows.',mode='conditional',conditions=['the preceding honor-based opening'],scope='Ambiguous compressed consequence explained differently by Abaye and Rava',unc=['The printed clause does not explicitly introduce a new named speaker; do not assign the response to Rabbi Tzadok or the sages merely by proximity.'])
 e('nonv.objection',nonv,zadok,'objection','64a:2','אם כן אין נדרים')
 exception=c('exception','64a:2',"מודים חכמים לר' אליעזר בדבר שבינו לבין אביו ואמו שפותחין לו בכבוד אביו ואמו",'The sages concede to Rabbi Eliezer that parental honor may be used where the vow concerns a matter between the vower and his parents.',holder='חכמים',role='collective',conditions=['matter between the vower and father or mother'])
 e('exception.qualification',exception,sahon,'qualification','64a:2')
 elnew=c('elnew','64a:3','ועוד אמר רבי אליעזר פותחין בנולד','Rabbi Eliezer permits an opening based on a subsequent new development.',holder='רבי אליעזר',role='quoted_authority')
 sanew=c('sanew','64a:3','וחכמים אוסרין','The sages prohibit an opening based on a new development.',holder='חכמים',role='collective')
 e('sanew.objection',sanew,elnew,'objection','64a:3')
 hownew=q('hownew','64a:3','כיצד','How is the new-development case instantiated?')
 person=c('person','64a:3','אמר קונם שאני נהנה לאיש פלוני ונעשה סופר או שהיה משיא את בנו','A person forbids himself benefit from someone who subsequently becomes a scribe or is marrying off his son.',mode='hypothetical',comp='composite',scope='Two alternative subsequent developments in a personal-benefit vow')
 regret=c('regret','64a:3','ואמר אילו הייתי יודע שהוא נעשה סופר או שהיה משיא את בנו בקרוב לא הייתי נודר','The vower says he would not have vowed had he known of the becoming a scribe or the imminent marriage of the other’s son.',holder='hypothetical vower',mode='conditional',conditions=['knowledge at vow time of either specified subsequent development'],comp='composite')
 e('person.answer',person,hownew,'answer','64a:3');e('regret.qualification',regret,person,'qualification','64a:3')
 synagogue=c('synagogue','64a:4','קונם לבית זה שאני נכנס ונעשה בית הכנסת','Another case is a vow against entering this house, which becomes a synagogue.',mode='hypothetical')
 synregret=c('synregret','64a:4','אמר אילו הייתי יודע שהוא נעשה בית הכנסת לא הייתי נודר','The vower says he would not have vowed had he known the house would become a synagogue.',holder='hypothetical vower',mode='conditional',conditions=['knowledge of the house’s later conversion to a synagogue'])
 elpermit=c('elpermit','64a:4','רבי אליעזר מתיר','Rabbi Eliezer permits release in the stated new-development cases.',holder='רבי אליעזר',role='quoted_authority',conditions=['the stated counterfactual regret about subsequent development'])
 saprohibit=c('saprohibit','64a:4','וחכמים אוסרין','The sages prohibit release in these new-development cases.',holder='חכמים',role='collective',conditions=['the stated new-development openings'])
 e('synagogue.answer',synagogue,hownew,'answer','64a:4');e('synregret.qualification',synregret,synagogue,'qualification','64a:4');e('saprohibit.objection',saprohibit,elpermit,'objection','64a:4')
 meaning=q('meaning','64a:5','מאי אין נדרים','What does “there are no vows” mean?')
 abaye=c('abaye','64a:5','אמר אביי אם כן אין נדרים ניתרין יפה','Abaye explains that vows would not be properly released.',holder='אביי',q=meaning,conditions=['using the preceding honor opening'],scope='Interpretation of אין נדרים; the source does not explicitly supply a psychological mechanism here')
 rava=c('rava','64b:1','ורבא אמר א"כ אין נדרים נשאלין לחכם','Rava explains that vows would not be brought to a sage for inquiry.',holder='רבא',q=meaning,conditions=['using the preceding honor opening'])
 e('abaye.answer',abaye,meaning,'answer','64a:5');e('rava.answer',rava,meaning,'answer','64b:1')
 citedexception=c('citedexception','64b:2','תנן ומודין חכמים לרבי אליעזר בדבר שבינו לבין אביו ואמו שפותחים לו בכבוד אביו ואמו','The discussion quotes the Mishnah’s concession for a vow concerning the vower and parents.',holder='חכמים',role='quoted_authority',conditions=['vow concerning the vower and parents'],scope='Gemara quotation occurrence, distinct from64a2')
 fitabaye=c('fitabaye','64b:2','בשלמא לאביי דאמר אם כן אין נדרים ניתרין הכא כיון דאיחצף ליה הא איחצף ליה','Abaye’s explanation fits this exception: the vower has already displayed insolence toward the parent.',scope='Anonymous application of Abaye; not a statement spoken by Abaye himself')
 e('fitabaye.support',fitabaye,citedexception,'support','64b:2')
 ravawhy=q('ravawhy','64b:3','אלא לרבא דאמר אם כן אין נדרים נשאלין לחכם הכא אמאי פותחין','On Rava’s explanation that vows will not be brought to a sage, why allow the parental opening here?')
 e('ravawhy.objection',ravawhy,rava,'objection','64b:3')
 localanswer=c('localanswer','64b:3','אמרי כיון דכל נדרי לא סגיא להון דלאו חכם הכא נמי פותחין','The anonymous reply allows the opening here because other vows still require a sage.',q=ravawhy,conditions=['the limited parental exception amid other vows requiring a sage'],scope='Local answer to objection, no retraction of Rava')
 e('localanswer.answer',localanswer,ravawhy,'answer','64b:3')
 speech('newlemma','64b:4',"ועוד אמר רבי אליעזר פותחין בנולד כו':",holder='רבי אליעזר',role='quoted_authority',act='repeated Mishnah lemma')
 elwhy=q('elwhy','64b:4','מ"ט דרבי אליעזר','What is Rabbi Eliezer’s reason?')
 hasda=c('hasda','64b:4','אמר רב חסדא דאמר קרא (שמות ד, יט) כי מתו כל האנשים והא מיתה דנולד הוא מכאן שפותחין בנולד','Rav Hisda derives permission to open with a new development from “all the men have died,” treating death as a new development.',holder='רב חסדא',comp='composite',q=elwhy,scope='Interpretation supporting Rabbi Eliezer; challenged by the sages’ alternate reading next segment')
 e('hasda.answer',hasda,elwhy,'answer','64b:4');e('hasda.support',hasda,elnew,'support','64b:4')
 sageswhy=q('sageswhy','64b:5','ורבנן מאי טעמייהו','What is the sages’ reason?')
 died=q('died','64b:5','קסברי הנהו מי מייתי','According to the sages’ reasoning, did those men actually die?',holder='חכמים',role='collective')
 identify=c('identify','64b:5',"והא אמר ר' יוחנן משום ר' שמעון בן יוחי כל מקום שנאמר נצים ונצבים אינן אלא דתן ואבירם",'Rabbi Yohanan reports in the name of Rabbi Shimon ben Yohai that wherever “quarreling” and “standing” are used, the reference is Dathan and Abiram.',holder='רבי שמעון בן יוחי',role='quoted_authority',chain=['רבי יוחנן','רבי שמעון בן יוחי'],scope='Reported identification used to challenge literal death; the universal phrasing belongs to this cited assertion',extra=[('64b:5',None)])
 add('identify.transmitter','attributions',dict(surface="ר' יוחנן",role='transmitter',candidates=['רבי יוחנן'],scope=identify,transmission_chain=['רבי יוחנן','רבי שמעון בן יוחי']),[ev('64b:5',"אמר ר' יוחנן משום ר' שמעון בן יוחי")],[identify])
 poverty=c('poverty','64b:5','אלא אמר ר"ל שירדו מנכסיהן','Resh Lakish interprets their death as having lost their possessions.',holder='ריש לקיש',q=sageswhy,scope='Poverty interpretation in the sages’ response, not a literal physical death claim')
 e('identify.objection',identify,hasda,'objection','64b:5');e('poverty.answer',poverty,sageswhy,'answer','64b:5');e('poverty.died',poverty,died,'answer','64b:5');e('poverty.correction',poverty,hasda,'correction','64b:5')
 childless=c('childless','64b:6','אריב"ל כל אדם שאין לו בנים חשוב כמת שנאמר (בראשית ל, א) הבה לי בנים ואם אין מתה אנכי','Rabbi Yehoshua ben Levi says one without children is considered as dead, citing Rachel’s plea for children.',holder='רבי יהושע בן לוי',comp='composite',scope='Comparison to death, not literal death or a statement that every childless person is factually dead')
 four=c('four','64b:6','ותניא ארבעה חשובין כמת עני ומצורע וסומא ומי שאין לו בנים','A baraita counts four as considered dead: a poor person, a person with tzaraat, a blind person, and one without children.',role='anonymous',comp='composite',scope='Anonymous quoted baraita; four comparisons retained together')
 for key,quote,text in [('poorproof','עני דכתיב כי מתו כל האנשים','Poverty is supported by “all the men have died.”'),('leperproof','מצורע דכתיב (במדבר יב, יב) אל נא תהי כמת','The tzaraat comparison is supported by “let her not be as dead.”'),('blindproof','וסומא דכתיב (איכה ג, ו) במחשכים הושיבני כמתי עולם','The blindness comparison is supported by dwelling in darkness like the eternally dead.'),('childproof','ומי שאין לו בנים דכתיב הבה לי בנים ואם אין מתה אנכי','The childlessness comparison is supported by Rachel’s plea for children or else she is dead.')]:
  claim=c(key,'64b:6',quote,text,scope='Scriptural support within the baraita; separate occurrence from earlier named statement');e(key+'.support',claim,four,'support','64b:6',quote)
 e('four.support',four,childless,'support','64b:6','ותניא ארבעה חשובין כמת עני ומצורע וסומא ומי שאין לו בנים')
 rule=c('presence','65a:1','תניא המודר הנאה מחבירו אין מתירין לו אלא בפניו','A baraita rules that a vow prohibiting benefit from one’s fellow is released only in that fellow’s presence.',conditions=['a person is forbidden benefit from his fellow'],scope='Presence requirement as worded; do not silently substitute consent')
 originq=q('origin','65a:1','מנה"מ','From where is this presence requirement derived?')
 nahman=c('nahman','65a:1',"אמר רב נחמן דכתיב (שמות ד, יט) ויאמר ה' אל משה במדין לך שוב מצרים כי מתו כל האנשים אמר לו במדין נדרת לך והתר נדרך במדין",'Rav Nahman reads God’s speech to Moses in Midian as directing him to release in Midian the vow taken there.',holder='רב נחמן',q=originq,comp='composite',scope='Named interpretation with embedded divine address; derivation for the baraita')
 e('nahman.answer',nahman,originq,'answer','65a:1');e('nahman.support',nahman,rule,'support','65a:1')
 oathlex=c('oathlex','65a:1','דכתיב (שמות ב, כא) ויואל משה אין אלה אלא שבועה דכתיב (יחזקאל יז, יג) ויבא אתו באלה','The derivation cites “Moses agreed” and explains אלה as an oath, citing “he brought him into an oath.”',comp='composite',scope='Continuation of the derivation; no new named transmitter supplied')
 e('oathlex.support',oathlex,nahman,'support','65a:1')
 rebellion=c('rebellion','65a:2','(דברי הימים ב לו, יג) וגם במלך נבוכד נצר מרד אשר השביעו באלהים (חיים)','The discussion cites Zedekiah’s rebellion against Nebuchadnezzar, who had made him swear by God.',scope='Scriptural quotation introducing the narrative, preserving printed parenthesis חיים')
 rebelq=q('rebelq','65a:2','מאי מרדותיה','What was his rebellion?')
 rabbit=c('rabbit','65a:2','אשכחיה צדקיה לנבוכד נצר דהוה קאכיל ארנבא חיה','The narrative says Zedekiah found Nebuchadnezzar eating a live hare.',scope='Narrated event; no independent historical verification claimed')
 demand=c('demand','65a:2','א"ל אישתבע לי דלא מגלית עילוי ולא תיפוק מילתא','Nebuchadnezzar demands an oath that Zedekiah not reveal this about him or let the matter get out.',holder='נבוכד נצר',scope='Direct speech resolved by immediate narrative participants',comp='composite',extra=[('65a:2',None)])
 # The final oath token is selected by a suffix rather than ambiguous single-word lookup.
 sworn=c('sworn','65a:2','ולא תיפוק מילתא אישתבע','Zedekiah swears to keep the matter secret.',scope='Narrator reports the oath; overlapping evidence includes end of demand')
 troubled=c('troubled','65a:3','לסוף הוה קא מצטער צדקיהו בגופיה','Later Zedekiah was bodily distressed.',scope='Narrated distress; no motive beyond source wording inferred')
 released=c('released','65a:3','איתשיל אשבועתיה ואמר','He obtained release from his oath and told the matter.',scope='Narrated release and disclosure; continuation challenges absence of the other party',comp='composite')
 summoned=c('summoned','65a:3','שמע נבוכד נצר דקא מבזין ליה שלח ואייתי סנהדרין וצדקיהו','Nebuchadnezzar heard he was being disparaged and summoned the Sanhedrin and Zedekiah.',comp='composite',scope='Narrative sequence, not personal motives invented from it')
 accusation=q('accusation','65a:3','אמר להון חזיתון מאי קא עביד צדקיהו לאו הכי אישתבע בשמא דשמיא דלא מגלינא','Nebuchadnezzar asks whether they see Zedekiah’s deed and whether he had sworn by Heaven not to disclose.',holder='נבוכד נצר',comp='composite',extra=[('65a:3',None)])
 releasedreply=c('releasedreply','65a:3','א"ל איתשלי אשבועתא','The reply says that release from the oath had been obtained.',scope='Immediate reply in narrative; printed speaker is not named in this clause',unc=['The local אמר ליה does not explicitly identify whether Zedekiah or the court gives this reply. Preserve it without a forced named speaker.'])
 e('releasedreply.answer',releasedreply,accusation,'answer','65a:3');e('released.rebelanswer',released,rebelq,'answer','65a:3',editorial=True)
 releaseq=q('releaseq','65a:4','[א"ל מתשלין אשבועתא]','Can one obtain release from an oath?',holder='נבוכד נצר',unc=['Question is bracketed in the pinned source; brackets retained, no manuscript claim.'],extra=[('65a:3',None)])
 yes=c('yes','65a:4','אמרי ליה אין','They answer yes, release from an oath is possible.',holder='סנהדרין',role='collective',q=releaseq,extra=[('65a:3',None)])
 e('yes.answer',yes,releaseq,'answer','65a:4','[א"ל מתשלין אשבועתא] אמרי ליה אין')
 presenceq=q('presenceq','65a:4','אמר להו בפניו או אפילו שלא בפניו','Must release be in his presence, or even without his presence?',holder='נבוכד נצר',extra=[('65a:3',None)])
 presentreply=c('presentreply','65a:4','אמרי ליה בפניו','The court answers that release must be in his presence.',holder='סנהדרין',role='collective',q=presenceq,extra=[('65a:3',None)])
 e('presentreply.answer',presentreply,presenceq,'answer','65a:4')
 rebuke=q('rebuke','65a:4','אמר להון ואתון מאי עבדיתון מאי טעמא לא אמריתון לצדקיהו','Nebuchadnezzar rebukes them: what did you do, and why did you not tell Zedekiah?',holder='נבוכד נצר',comp='composite',extra=[('65a:3',None)])
 e('rebuke.objection',rebuke,released,'objection','65a:4')
 silence=c('silence','65a:4','מיד (איכה ב, י) ישבו לארץ ידמו זקני בת ציון','The narrative immediately applies the verse that the elders of Zion sit on the ground and are silent.',scope='Narrative scriptural application; not a verbal answer invented for the court')
 cushions=c('cushions','65a:4','אמר רבי יצחק ששמטו כרים מתחתיהם','Rabbi Yitzhak explains that cushions were pulled out from beneath them.',holder='רבי יצחק',scope='Interpretation of the preceding seated-on-ground verse')
 e('cushions.explain',cushions,silence,'qualification','65a:4')
 meirqnew=c('meirqnew','65a:5','רבי מאיר אומר יש דברים שהן כנולד ואינן כנולד','Rabbi Meir says some circumstances resemble a new development yet are not treated as such.',holder='רבי מאיר',role='quoted_authority')
 sagesdisagree=c('sagesdisagree','65a:5','ואין חכמים מודים לו כיצד','The sages do not agree with Rabbi Meir’s quasi-new-development category.',holder='חכמים',role='collective',scope='First disagreement occurrence; evidence includes transition כיצד to disambiguate repeated wording')
 e('sagesdisagree.objection',sagesdisagree,meirqnew,'objection','65a:5','ואין חכמים מודים לו כיצד')
 casesq=q('casesq','65a:5','כיצד','What cases illustrate this category?')
 father=c('father','65a:5','אמר קונם שאני נושא את פלונית שאביה רע אמרו לו מת או שעשה תשובה','A person vows against marrying a woman because her father is bad, then is told the father died or repented.',mode='hypothetical',comp='composite',scope='The temporal meaning of the report is disputed in the Gemara; do not pre-resolve it')
 animal=c('animal','65a:5','קונם לבית זה שאני נכנס שהכלב רע בתוכו או שהנחש בתוכו אמרו לו מת הכלב או שנהרג הנחש','A person vows against entering a house because of a bad dog or snake inside, then is told the dog died or the snake was killed.',mode='hypothetical',comp='composite',scope='Alternative hazards and their removal; timing remains for Gemara interpretation')
 category=c('category','65a:5','הרי הן כנולד ואינו כנולד','These cases are classified as like a new development yet not a new development.',holder='רבי מאיר',role='quoted_authority',conditions=['the specified father or animal cases'],extra=[('65a:5','רבי מאיר אומר')])
 repeateddisagree=c('repeateddisagree','65a:5','ואין חכמים מודים לו:','The Mishnah repeats that the sages do not agree.',holder='חכמים',role='collective',scope='Concluding disagreement occurrence, not another unique dispute')
 e('father.answer',father,casesq,'answer','65a:5');e('animal.answer',animal,casesq,'answer','65a:5');e('category.qualification',category,meirqnew,'qualification','65a:5');e('repeateddisagree.objection',repeateddisagree,category,'objection','65a:5')
 speech('doglemma','65a:6',"קונם שאני נכנס לבית זה שהכלב וכו'",act='abbreviated Mishnah lemma')
 deathchallenge=c('deathchallenge','65a:6','מת נולד הוא','Death is a new development, challenging the Mishnah’s category.',scope='Anonymous objection, not an unchallenged final ruling')
 e('deathchallenge.objection',deathchallenge,category,'objection','65a:6')
 huna=c('huna','65a:6','א"ר הונא נעשה כתולה נדרו בדבר','Rav Huna explains that the vow is treated as dependent on the specified circumstance.',holder='רב הונא',scope='Contingency explanation of the cases; distinct from mistake at inception')
 yohanan=c('yohanan','65a:6',"ור' יוחנן אמר כבר מת וכבר עשה תשובה קאמרי ליה",'Rabbi Yohanan explains that they tell him the father had already died or already repented.',holder='רבי יוחנן',comp='composite',scope='Preexisting circumstance explanation; redundancy objection follows65b1',mode='challenged')
 e('huna.answer',huna,deathchallenge,'answer','65a:6');e('yohanan.answer',yohanan,deathchallenge,'answer','65a:6')
 mistake=c('mistake','65b:1','מתיב רבי אבא קונם שאיני נושא לפלונית כעורה והרי היא נאה שחורה והרי היא לבנה קצרה והרי היא ארוכה מותר בה','Rabbi Abba objects from a teaching: a vow against marrying a woman described as ugly, dark, or short is permitted when she is actually beautiful, light, or tall.',holder='anonymous quoted teaching',role='quoted_authority',chain=['רבי אבא'],comp='composite',conditions=['the actual facts contradict the vow’s description from the outset'],scope='Three alternative mistaken descriptions; Rabbi Abba is the objector quoting the teaching, not its named author')
 add('abba.reporter','attributions',dict(surface='רבי אבא',role='speaker',candidates=['רבי אבא'],scope=mistake,transmission_chain=[]),[ev('65b:1','מתיב רבי אבא')],[mistake])
 notchanged=c('notchanged','65b:1','לא מפני שכעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה אלא שהנדר טעות','Permission is not because her attributes subsequently changed, but because the vow was mistaken.',comp='composite',scope='Explicit denial of later-change rationale across all three cases')
 e('notchanged.qualification',notchanged,mistake,'qualification','65b:1')
 hunafit=c('hunafit','65b:1','בשלמא לרב הונא דאמר נעשה כתולה נדרו בדבר תנא תולה נדרו בדבר ותנא נדר טעות','For Rav Huna the two teachings are distinct: one concerns a contingent vow, the other a mistaken vow.',scope='Anonymous favorable assessment of Rav Huna, not his own quoted speech')
 duplicate=q('duplicate','65b:1',"אלא לר' יוחנן דאמר כבר מת וכבר עשה תשובה למה לי למתני תרי זימני נדר טעות",'On Rabbi Yohanan’s preexisting-death or repentance explanation, why teach mistaken vows twice?')
 e('duplicate.objection',duplicate,yohanan,'objection','65b:1')
 difficulty=c('difficulty','65b:1','קשיא','The discussion leaves this as a difficulty.',mode='unresolved',scope='Local difficulty for Rabbi Yohanan’s account; no formal refutation or historical retraction asserted')
 e('difficulty.outcome',difficulty,duplicate,'unresolved_outcome','65b:1','קשיא');e('hunafit.distinction',hunafit,notchanged,'distinction','65b:1')
 torah=c('torah','65b:2','ועוד אמר ר"מ פותחין לו מן הכתוב שבתורה','Rabbi Meir further permits an opening from what is written in the Torah.',holder='רבי מאיר',role='quoted_authority')
 torahq=q('torahq','65b:2','ואומרין לו אילו היית יודע שאתה עובר על (ויקרא יט, יח) לא תקום ועל לא תטור ועל (ויקרא יט, יז) לא תשנא את אחיך בלבבך (ויקרא יט, יח) ואהבת לרעך כמוך (ויקרא כה, לו) וחי אחיך עמך שהוא עני ואין אתה יכול לפרנסו','They ask whether he would have vowed knowing he transgresses revenge, grudge-bearing, hatred, love of neighbor, and sustaining his fellow when poor and he cannot support him.',holder='hypothetical releasers',conditions=['the fellow is poor and the vow prevents supporting him'],comp='composite')
 torahregret=c('torahregret','65b:2','אמר אילו הייתי יודע שהוא כן לא הייתי נודר','The vower says he would not have vowed had he known this.',holder='hypothetical vower',mode='conditional',conditions=['knowledge of the stated Torah consequences'],q=torahq)
 torahpermit=c('torahpermit','65b:2','הרי זה מותר','The vow is released on this stated opening.',conditions=['the vower’s stated counterfactual regret about the Torah consequences'],scope='Conclusion of Rabbi Meir’s teaching, not blanket release without regret')
 e('torahregret.answer',torahregret,torahq,'answer','65b:2');e('torahregret.support',torahregret,torahpermit,'support','65b:2')
 excuse=q('excuse','65b:3','א"ל רב הונא בר רב קטינא לרבנן נימא כל דמעני לאו עלי נפיל מאי דמטי לי לפרנסו בהדי כ"ע מפרנסנא ליה','Rav Huna bar Rav Ketina asks the sages whether the vower could say that not every impoverished person falls on him and that he will support his own share together with everyone else.',holder='רב הונא בר רב קטינא',comp='composite')
 e('excuse.objection',excuse,torahpermit,'objection','65b:3')
 firstneed=c('firstneed','65b:3','א"ל אני אומר כל הנופל אינו נופל לידי גבאי תחלה','The reply says that someone who falls into poverty does not first fall into the hands of the charity collector.',q=excuse,scope='Response to communal-share objection: the immediate encounter need is not exhausted by collector-mediated support',unc=['The answer’s printed singular אמר ליה does not name an individual sage. Address to רבנן does not identify a particular respondent.'])
 e('firstneed.answer',firstneed,excuse,'answer','65b:3')
 notes={
 '64a:1':'Reread Eliezer’s opening and sages’ prohibition separately; no question in this declarative Mishnah. Parental exception is64a2, not erased by general prohibition.',
 '64a:2':'Reread Tzadok’s divine-honor escalation, unnamed אם כן consequence, and conditional parental concession. The rhetorical argument is recorded as a conditional claim, not an invented interrogative.',
 '64a:3':'Reread novelty dispute, explicit כיצד, both scribe and son-marriage branches, and vower’s counterfactual regret; no later outcome projected backwards.',
 '64a:4':'Reread house-to-synagogue transition, counterfactual regret, Eliezer permission and sages prohibition. No independent question here; example answers preceding כיצד.',
 '64a:5':'Reread explicit מאי and Abaye’s proper-release interpretation; Rava’s separate answer follows64b1. No motive supplied beyond text.',
 '64b:1':'Reread Rava’s different interpretation; it answers64a5 without a new interrogative. Rav and Rava are not conflated.',
 '64b:2':'Reread quoted concession as separate occurrence and anonymous fit with Abaye from already displayed insolence. No explicit question until64b3.',
 '64b:3':'Reread Rava-specific challenge and anonymous answer restricting exception to context where other vows still need a sage; no retraction invented.',
 '64b:4':'Reread repeated lemma, reason question, Rav Hisda’s death-as-new-development proof and scriptural attribution; next segment challenges literal death.',
 '64b:5':'Reread both questions, Yohanan reporting Shimon ben Yohai, Dathan/Abiram identification, and Resh Lakish poverty interpretation. No extra sage identity from abbreviations by proximity.',
 '64b:6':'Reread Yehoshua ben Levi’s named assertion separately from anonymous fourfold baraita and all four verse supports. No interrogative; comparisons do not assert literal death.',
 '65a:1':'Reread presence rule, explicit derivation question, Nahman’s Moses/Midian interpretation, and oath lexical proof. Presence not silently replaced by consent.',
 '65a:2':'Reread rebellion quotation and question, live-hare event, secrecy demand, and performed oath; narrative participants separated from narrator.',
 '65a:3':'Reread distress, release and disclosure, disparagement report, summons, accusation and reply. Preserve uncertainty about the unnamed reply’s speaker.',
 '65a:4':'Reread bracketed release question, yes, presence alternative and answer, unanswered rebuke, silence verse, and Yitzhak’s cushions explanation. Silence is not a fabricated court answer.',
 '65a:5':'Reread both disagreement occurrences, explicit כיצד, father death/repentance and dog/snake cases. Timing is disputed in65a6 rather than assumed settled in Mishnah.',
 '65a:6':'Reread lemma, death objection, Huna contingency and Yohanan preexisting-state accounts. Declarative objection is preserved as claim rather than forced interrogative; Yohanan remains challenged at65b1.',
 '65b:1':'Reread Abba’s quoted three mistaken-description alternatives, explicit denial of later change, Huna distinction, Yohanan duplication question and קשיא. No retraction or final rejection substituted.',
 '65b:2':'Reread all five Torah quotations, poor-fellow inability-to-support condition, counterfactual question/response and permission. No blanket unconditional permission inferred.',
 '65b:3':'Reread full patronymic Huna bar Ketina, communal-share objection and unnamed reply about the collector. Next65b4 is a new ketubah Mishnah; no unresolved continuation credited as processed.'}
 core=[x['ref'].split(' ')[1] for x in auth['core_coordinates']]
 assert len(core)==20
 cov=[]
 for ref in core:
  sid=refs[ref]['id']
  for layer in r.LAYERS:
   ids=[x['id'] for x in rows if x['layer']==layer and any(v['segment_id']==sid for v in x['evidence'])]
   rationale=notes[ref]+' '+({'reconciliation':'Source-based omission reread completed across clauses, conditions, narrative voices and continuation. Reconciliation is a pass, not a separate semantic record.','questions':'Questions pass: explicit interrogatives retained where present; declarative hypotheticals and assertions not converted to questions.','edges':'Relations pass: only evidenced local support, objection, answer, qualification, distinction or outcome retained; narrative succession alone is not an argument.'}.get(layer,layer+' pass: evidence-scoped records preserve the distinctions described above.'))
   cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 p=dict(schema_version=r.VERSION,tractate='Nedarim',owner='L04/nedarim_resume_20261126',epoch=3,source_sha256=j['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/nd071_writer',model_id=None),records=rows,coverage=cov,open_tails=[])
 r.immutable(HERE/'proposal_071.json',r.encoded(p))
 context=dict(core_refs=['Nedarim '+x for x in core],fully_reviewed_context_refs=['Nedarim 63b:9','Nedarim 65b:4'],incidental_display_only_refs=['Nedarim '+x for x in ['63b:1','63b:2','63b:3','63b:4','63b:5','63b:6','63b:7','63b:8','65b:5','65b:6','65b:7']],context_extraction_credit=0,reused_context_records=[],boundaries='63b9 closes previous chapter;64a1 opens a fresh Mishnah.65b4 opens a fresh ketubah Mishnah. Five primary structures close at their source-resolved discourse boundaries. The unresolved65b1 difficulty is an outcome, not an absent continuation.',source_notes=notes)
 r.immutable(HERE/'scope_071.json',r.encoded(context))
 print(json.dumps(dict(records=len(rows),coverage=len(cov),proposal_sha256=r.sha(r.encoded(p)))))
if __name__=='__main__':
 assert sys.argv[1:]==['--build'],'Explicit --build required; use verify_071.py for read-only replay.'
 build()
