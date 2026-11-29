import json, hashlib, sys, re
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
JOB=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/jobs/bavli_makkot_delegated132.json')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
job=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB)=='af5c80a64e4b50639fbbe73a1466c644ca5aeb5017dacad835a0f9d2f5e26752'
for pin in [job['source'],job['original_source_schema']]+job['common_documents']: assert sha(pin['path'])==pin['sha256'],pin['path']
source=json.loads(Path(job['source']['path']).read_text(encoding='utf-8'))
def txt(ref):
 m=re.fullmatch(r'Makkot (\d+)([ab]):(\d+)',ref);d,side,n=m.groups();return source['text'][2*(int(d)-1)+(side=='b')][int(n)-1]
def ref(short): return 'Makkot '+short
context=list(map(ref,['5b:25','6a:1','6a:2','6a:5','6a:6','6b:7','6b:8','6b:9','6b:10','6b:11']))
reviewed=context[:5]+job['core_refs']+context[5:]
records=[]
def ev(r,q=None):
 r=ref(r) if not r.startswith('Makkot ') else r;s=txt(r);q=s if q is None else q;start=s.index(q);return {'segment_id':r,'start_char':start,'end_char':start+len(q),'quote':q}
def add(id,layer,evidence,content,links=(),origin='source_paraphrase',uncertainty=()):
 records.append(dict(id='r132.'+id,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=list(uncertainty),links=['r132.'+x for x in links]));return id
S={}
for r in reviewed:
 key=r.replace('Makkot ','').replace(':','_');S[r]='s'+key
 boundary='open_left' if r in [ref('5b:25'),ref('6a:5')] else 'closed'
 add(S[r],'structure',[ev(r)],dict(title={'5b:25':'Disqualification analogy from two to many','6a:1':'Rabbi Yose and Rabbi on monetary cases','6a:2':'Warning condition and two brothers','6a:5':'Rav Pappa objections to Abaye','6a:6':'Passive participant objection','6a:7':'Active participant objection, silence and Rava response','6a:8':'Question about examining intent','6a:9':'Rava intent test','6a:10':'Halakhic rulings reported','6b:1':'Two groups of witnesses','6b:2':'Warning and interpreter restrictions','6b:3':'Rav on separated testimony','6b:4':'Supporting baraita','6b:5':'Rav Pappa question and Abaye answer','6b:6':'Rava on joining and source of warning','6b:7':'Rav Nachman monetary qualification','6b:8':'Rav Zutra objection unresolved','6b:9':'Rabbi Yose attribution challenge','6b:10':'Rabbi Yose bar Yehuda correction','6b:11':'Interpreter narrative and resolution'}[r[7:]],primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')

def unit(key,r,q,voice,role,prop=None,conditions=(),mode='asserted',question=None,answers='none',unc=(),chain=(),holder=None,origin='source_paraphrase'):
 evidence=[ev(r,q)];u=key+'u';add(u,'utterances',evidence,dict(textual_voice=voice,discourse_role=role,composition='atomic'),uncertainty=unc)
 a=key+'a';add(a,'attributions',evidence,dict(surface=voice,role='anonymous' if voice.startswith('Anonymous') else 'speaker',candidates=[] if voice.startswith('Anonymous') else [voice],scope='r132.'+u,transmission_chain=list(chain)),[u],uncertainty=unc)
 qid=None
 if question:
  qid=key+'q';add(qid,'questions',evidence,dict(formulation=question,question_origin='explicit',conditions=list(conditions),answer_set_status=answers),[u],uncertainty=unc)
 if prop:
  c=key+'c';add(c,'claims',evidence,dict(proposition=prop,conditions=list(conditions),scope=ref(r),assertion_mode=mode),[u],origin=origin,uncertainty=unc)
  add(key+'p','positions',evidence,dict(holder_candidates=[] if voice.startswith('Anonymous') and holder is None else [holder or voice],claim_id='r132.'+c,question_id='r132.'+qid if qid else None,conditions=list(conditions),local_status=mode+' in this local passage; no later practical ruling inferred'),[c]+([qid] if qid else []),uncertainty=unc)
 return key

def edge(key,r,q,src,tgt,relation,editorial=False):
 add(key,'edges',[ev(r,q)],dict(source_id='r132.'+src,target_id='r132.'+tgt,relation=relation,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[src,tgt],origin='editorial_inference' if editorial else 'source_paraphrase')
# Prior context: inherited Mishnah ruling and questions needed by the first core.
unit('ctxDisq','5b:25',None,'Anonymous Mishnah','rule and analogy','A relative or disqualified member invalidates testimony of three as of two; the word witnesses extends the rule to one hundred.',conditions=['One member is a relative or disqualified'],unc=['Speaker inherited from prior Mishnah is not independently assigned here; this boundary remains open.'])
unit('ctxYose','6a:1','אמר רבי יוסי במה דברים אמורים בדיני נפשות אבל בדיני ממונות תתקיים העדות בשאר','רבי יוסי','qualification','The foregoing invalidation applies in capital cases; in monetary cases testimony stands through the remaining witnesses.',conditions=['One witness is relative or disqualified'])
unit('ctxRabbi','6a:1','רבי אומר אחד דיני ממונות ואחד דיני נפשות','רבי','contrary position','The rule applies alike to monetary and capital cases.',conditions=['One witness is relative or disqualified'])
unit('ctxWarn','6a:2','ואימתי בזמן שהתרו בהן אבל בזמן שלא התרו בהן מה יעשו שני אחין שראו באחד שהרג את הנפש:','רבי','qualification and rhetorical question','The invalidation is conditioned on having given warning; merely seeing a murder as two brothers must not by itself invalidate testimony.',conditions=['Relative/disqualified witness scenario'],question='If they did not warn, what are two brothers who saw a murder to do?',answers='topic_inventory',unc=['Speaker רבי is inherited from 6a:1; relation between warning here and intent in 6a:9 is interpretation, not silently harmonized.'])
unit('ctxKilled','6a:5','אמר ליה רב פפא לאביי אלא מעתה הרוג יציל','רב פפא','objection','On the proposed witness-disqualification reasoning the murdered person should save the killer.',mode='hypothetical',question='Should the murdered person save the accused?',answers='topic_inventory',unc=['Addressed to Abaye; antecedent discussion extends beyond the local left boundary.'])
unit('ctxBack','6a:5','כשהרגו מאחוריו','Anonymous response','answer','The case is where the killing was from behind.',conditions=['Response to victim-as-witness objection'],unc=['No explicit speaker label on this answer; Abaye is the conversational addressee.'])
unit('ctxPassive','6a:6','נרבע יציל','Anonymous continuation','objection','The passive participant in the sexual act should save the accused on the proposed reasoning.',mode='hypothetical',question='Should the passive participant save the accused?',answers='topic_inventory',unc=['Continuation of Rav Pappa/Abaye exchange; speaker not repeated.'])
unit('ctxPassiveBack','6a:6','כשרבעו מאחוריו','Anonymous response','answer','The case is where the sexual act was from behind.',conditions=['Response to passive participant objection'])
unit('killer','6a:7','הורג ורובע יצילו','Anonymous continuation','objection','The killer and active sexual offender should save the accused under the proposed disqualification reasoning.',mode='hypothetical',question='Should the killer and active sexual participant save?',answers='topic_inventory',unc=['Rav Pappa is inferred from ongoing 6a:5 exchange, not named in this segment.'])
unit('silence','6a:7','אישתיק','Anonymous narrator','narrative','The interlocutor fell silent.',unc=['Abaye is inferred from the prior address; no name repeated here.'])
unit('arrival','6a:7','כי אתא לקמיה דרבא אמר ליה','Anonymous narrator','narrative','The question was then brought before Rava, who replied.',unc=['Subject of אתא is unstated; Rav Pappa is inferred from conversation, not explicit.'])
unit('ravaEstablish','6a:7','(דברים יט, טו) יקום דבר במקיימי דבר הכתוב מדבר:','רבא','scriptural answer','יקום דבר concerns those establishing the matter.',conditions=['Answer to counting participants as disqualifying witnesses'],unc=['Rava named in the preceding clause; exclusion of perpetrators is the contextual application of this wording.'])
unit('askIntent','6a:8',None,'Anonymous Gemara','Mishnah lemma and question',question='How do we question them in the situation of the two brothers?',answers='topic_inventory')
unit('intentTest','6a:9',"אמר רבא הכי אמרי' להו למיחזי אתיתו או לאסהודי אתיתו",'רבא','procedure','Ask whether they came to see or to testify.',question='Did you come to see, or to testify?',answers='topic_inventory')
unit('testify','6a:9','אי אמרי לאסהודי אתו נמצא אחד מהן קרוב או פסול עדותן בטלה','רבא','conditional ruling','Their testimony is invalid.',conditions=['They say they came to testify','One of them is a relative or disqualified'])
unit('see','6a:9','אי אמרי למיחזי אתו מה יעשו שני אחין שראו באחד שהרג את הנפש:','רבא','conditional distinction and rhetorical question','Coming merely to see invokes the two-brothers case and does not supply the same invalidation.',conditions=['They say they came to see'],question='What are two brothers who saw a murder to do?',answers='topic_inventory')
unit('shmuel','6a:10',"איתמר אמר רב יהודה אמר שמואל הלכה כר' יוסי",'רב יהודה','transmitted ruling','The halakha follows Rabbi Yose.',chain=['רב יהודה','שמואל'],holder='שמואל')
add('shmuelAuthority','attributions',[ev('6a:10','אמר שמואל')],dict(surface='שמואל',role='quoted_authority',candidates=['שמואל'],scope='r132.shmuelc',transmission_chain=['רב יהודה','שמואל']),['shmuelc'])
add('yehudaTransmitter','attributions',[ev('6a:10','אמר רב יהודה אמר שמואל')],dict(surface='רב יהודה',role='transmitter',candidates=['רב יהודה'],scope='r132.shmuelc',transmission_chain=['רב יהודה','שמואל']),['shmuelc'])
unit('nachmanRabbi','6a:10','ורב נחמן אומר הלכה כרבי:','רב נחמן','ruling','The halakha follows Rabbi.')
unit('oneGroup','6b:1','היו שנים רואין אותו מחלון זה ושנים רואין אותו מחלון זה ואחד מתרה בו באמצע בזמן שמקצתן רואין אלו את אלו הרי אלו עדות אחת','Anonymous Mishnah','conditional rule','The two pairs constitute one testimony.',conditions=['Two watch from each of two windows','A person warns in the middle','Some of the witnesses see one another'])
unit('twoGroups','6b:1','ואם לאו הרי אלו שתי עדיות','Anonymous Mishnah','conditional alternative','They constitute two testimonies.',conditions=['The two-window scenario','They do not see one another'])
unit('zomem','6b:1','לפיכך אם נמצאת אחת מהן זוממת הוא והן נהרגין והשניה פטורה','Anonymous Mishnah','consequence','The accused and the exposed false group are executed; the second group is exempt.',conditions=['Two separate testimonies','One group is found zomemet'],unc=['הוא refers contextually to accused; הן to the exposed group. The two groups must remain distinguished.'])
unit('yoseWarning','6b:2','רבי יוסי אומר לעולם אין נהרגין עד שיהו שני עדיו מתרין בו שנאמר (דברים יז, ו) על פי שנים עדים','רבי יוסי','restriction with scriptural support','Execution requires both of the accused’s witnesses to warn him; derived from על פי שנים עדים.',conditions=['Capital conviction'])
unit('interpreterRule','6b:2','דבר אחר על פי שנים עדים שלא תהא סנהדרין שומעת מפי התורגמן:','Anonymous alternative exposition','rule','The Sanhedrin must not hear testimony through an interpreter.',unc=['דבר אחר introduces an alternative exposition; whether Rabbi Yose remains its holder is not explicit.'])
unit('ravSeparated','6b:3','אמר רב זוטרא בר טוביא אמר רב מנין לעדות מיוחדת שהיא פסולה שנאמר (דברים יז, ו) לא יומת על פי עד אחד','רב זוטרא בר טוביא','transmitted rule and derivation','Separated testimony is invalid; the proof is לא יומת על פי עד אחד.',conditions=['Capital testimony, as specified by the verse and later 6b:7'],question='What is the source for invalidating separated testimony?',answers='topic_inventory',chain=['רב זוטרא בר טוביא','רב'],holder='רב')
add('ravAuthority','attributions',[ev('6b:3','אמר רב')],dict(surface='רב',role='quoted_authority',candidates=['רב'],scope='r132.ravSeparatedc',transmission_chain=['רב זוטרא בר טוביא','רב']),['ravSeparatedc'],uncertainty=['The short quote אמר רב occurs at the start of the transmitter name too; full chain evidence on ravSeparatedu determines the authority.'])
add('zutraTransmitter','attributions',[ev('6b:3','אמר רב זוטרא בר טוביא אמר רב')],dict(surface='רב זוטרא בר טוביא',role='transmitter',candidates=['רב זוטרא בר טוביא'],scope='r132.ravSeparatedc',transmission_chain=['רב זוטרא בר טוביא','רב']),['ravSeparatedc'])
unit('oneLiteral','6b:3','מאי אחד אילימא עד אחד ממש מרישא שמעינן לה על פי שנים עדים','Anonymous Gemara','interpretive objection','Reading אחד as a literal lone witness is redundant because the opening already requires two witnesses.',mode='rejected',question='What does אחד mean; could it mean one actual witness?',answers='topic_inventory',unc=['The explanatory dialectic is anonymous; it need not all be Rav’s direct words.'])
unit('oneEach','6b:3','אלא מאי אחד אחד אחד','Anonymous Gemara','resolution','אחד means witnesses seeing one by one, separately.')
unit('baraitaWindows','6b:4','תניא נמי הכי לא יומת על פי עד אחד להביא שנים שרואים אותו אחד מחלון זה ואחד מחלון זה ואין רואין זה את זה שאין מצטרפין','Anonymous baraita','supporting rule','Two witnesses watching from different windows do not join.',conditions=['They do not see one another'])
unit('baraitaSequence','6b:4','ולא עוד אלא אפילו בזה אחר זה בחלון אחד אין מצטרפין','Anonymous baraita','further rule','Even successive witnesses from one window do not join.',conditions=['One after another at a single window'])
unit('pappaObjection','6b:5','אמר ליה רב פפא לאביי השתא ומה אחד מחלון זה ואחד מחלון זה דהאי קא חזי כולו מעשה והאי קא חזי כולו מעשה אמרת לא מצטרפי בזה אחר זה דהאי חזי פלגא דמעשה והאי חזי פלגא דמעשה מיבעיא','רב פפא','a fortiori objection','If simultaneous separate observers who each see the entire deed do not join, nonjoinder seems obvious when each sees only half.',conditions=['Successive observers each see only part, as initially assumed'],mode='challenged',question='Why need the baraita state nonjoinder of successive observers?',answers='topic_inventory')
unit('abayeSex','6b:5','א"ל לא נצרכא אלא לבועל את הערוה','אביי','answer','The successive-witness clause is needed for intercourse with a forbidden sexual partner.',conditions=['The case addressed by the baraita’s successive observation clause'],unc=['Abaye supplied from addressee in first clause; details of duration/full liability of each act are not explicit here.'])
unit('ravaJoin','6b:6','אמר רבא אם היו רואין את המתרה או המתרה רואה אותן מצטרפין','רבא','alternative joining conditions','Witnesses join if they see the warner or the warner sees them.',conditions=['Either witnesses see warner OR warner sees witnesses'])
unit('ravaSelf','6b:6','אמר רבא מתרה שאמרו אפילו מפי עצמו','רבא','warning qualification','The warning may even come from the accused himself.',unc=['מפי עצמו has no expressed noun; accused is contextual interpretation.'])
unit('ravaDemon','6b:6','ואפילו מפי השד','רבא','warning qualification','The warning may even come from a demon.')
# Necessary continuation, including unresolved challenge and identity/narrative resolution.
unit('nachmanMoney','6b:7',None,'רב נחמן','qualification and derivation','Separated testimony is valid in monetary cases; לא יומת excludes it in capital cases.',conditions=['Monetary cases rather than capital cases'])
unit('zutraChallenge','6b:8','מתקיף לה רב זוטרא אלא מעתה בדיני נפשות תציל אלמה תנן הוא והן נהרגין','רב זוטרא','objection','If separated testimony is valid for monetary cases, it should save in capital cases; yet the Mishnah executes the accused and the false witnesses.',mode='challenged',question='Why does separated testimony not save in capital cases given its monetary validity?',answers='none',unc=['Do not identify this רב זוטרא automatically with רב זוטרא בר טוביא. This is an objection, not an independently established ruling.'])
unit('difficulty','6b:8','קשיא:','Anonymous Gemara','unresolved outcome','The objection remains a difficulty.',mode='unresolved')
unit('yoseChallenge','6b:9',None,'רב פפא','attribution challenge citing Mishnah','A cited Mishnah says Rabbi Yose executes the hater because he is like one forewarned; this challenges the two-witness-warning requirement.',mode='challenged',question='Does Rabbi Yose hold the warning requirement, given the statement about a hater?',answers='topic_inventory',unc=['Quoted attribution to Rabbi Yose is corrected in the next segment, and is not retained as settled identity.'])
unit('correctIdentity','6b:10','א"ל ההוא רבי יוסי בר יהודה היא','אביי','identity correction','The cited view is Rabbi Yose bar Yehuda’s.',unc=['Abaye is inherited from the address in 6b:9.'])
unit('chaverNoWarn','6b:10','דתניא רבי יוסי בר יהודה אומר חבר אין צריך התראה','רבי יוסי בר יהודה','baraita quotation','A chaver does not require warning.',conditions=['Accused is a chaver'])
unit('warnPurpose','6b:10','לפי שלא ניתנה התראה אלא להבחין בין שוגג למזיד:','רבי יוסי בר יהודה','rationale','Warning serves to distinguish inadvertent from deliberate action.')
unit('interpLemma','6b:11','דבר אחר ע"פ שנים עדים שלא תהא סנהדרין שומעת מפי התורגמן:','Anonymous Gemara citing Mishnah','lemma','The Sanhedrin must not hear testimony through an interpreter.')
unit('foreigners','6b:11','הנהו לעוזי דאתו לקמיה דרבא אוקי רבא תורגמן בינייהו','Anonymous narrator','narrative','Foreign-language speakers came before Rava, who placed an interpreter between them.',unc=['Their language and individual identities are unspecified.'])
unit('interpChallenge','6b:11','והיכי עביד הכי והתנן שלא תהא סנהדרין שומעת מפי התורגמן','Anonymous Gemara','objection',question='How could Rava use an interpreter given the Mishnah prohibition?',answers='topic_inventory')
unit('interpAnswer','6b:11','רבא מידע הוה ידע מה דהוו אמרי ואהדורי הוא דלא הוה ידע','Anonymous Gemara','answer','Rava understood their words but did not know how to reply.',conditions=['Interpreter assisted his reply rather than his understanding of testimony'])
# Source-attested local relations; no automatically inferred dispute just from neighboring names.
edge('priorAnswer1','6a:5','כשהרגו מאחוריו','ctxBackc','ctxKilledq','answer')
edge('priorAnswer2','6a:6','כשרבעו מאחוריו','ctxPassiveBackc','ctxPassiveq','answer')
edge('ravaAnswer','6a:7','במקיימי דבר הכתוב מדבר:','ravaEstablishc','killerq','answer')
edge('intentAnswer','6a:9',None,'intentTestc','askIntentq','answer')
edge('intentYes','6a:9','אי אמרי לאסהודי אתו נמצא אחד מהן קרוב או פסול עדותן בטלה','testifyc','intentTestq','answer')
edge('intentNo','6a:9','אי אמרי למיחזי אתו מה יעשו שני אחין שראו באחד שהרג את הנפש:','seec','intentTestq','answer')
edge('yoseQualified','6a:1',None,'ctxYosec','ctxDisqc','qualification')
edge('rabbiDistinct','6a:1',None,'ctxRabbic','ctxYosec','distinction')
edge('shmuelSupports','6a:10',"הלכה כר' יוסי",'shmuelc','ctxYosec','support')
edge('nachmanSupports','6a:10','הלכה כרבי:','nachmanRabbic','ctxRabbic','support')
edge('groupDistinction','6b:1','ואם לאו הרי אלו שתי עדיות','twoGroupsc','oneGroupc','distinction')
edge('ravDerive','6b:3',None,'oneEachc','ravSeparatedq','answer')
edge('oneReject','6b:3','אלא מאי אחד אחד אחד','oneEachc','oneLiteralq','answer')
edge('baraitaSupport','6b:4','תניא נמי הכי','baraitaWindowsc','ravSeparatedc','support')
edge('pappaQuestions','6b:5',None,'pappaObjectionq','baraitaSequencec','objection')
edge('abayeAnswers','6b:5','א"ל לא נצרכא אלא לבועל את הערוה','abayeSexc','pappaObjectionq','answer')
edge('ravaQualifies','6b:6','אם היו רואין את המתרה או המתרה רואה אותן מצטרפין','ravaJoinc','baraitaWindowsc','qualification')
edge('moneyQualifies','6b:7',None,'nachmanMoneyc','ravSeparatedc','qualification')
edge('zutraObjects','6b:8',None,'zutraChallengeq','nachmanMoneyc','objection')
edge('zutraMishnah','6b:8','אלמה תנן הוא והן נהרגין','zomemc','zutraChallengeq','support')
edge('unresolved','6b:8','קשיא:','difficultyc','zutraChallengeq','unresolved_outcome')
edge('yoseObjects','6b:9',None,'yoseChallengeq','yoseWarningc','objection')
edge('identityAnswer','6b:10','א"ל ההוא רבי יוסי בר יהודה היא','correctIdentityc','yoseChallengeq','answer')
edge('identityCorrection','6b:10','א"ל ההוא רבי יוסי בר יהודה היא','correctIdentityc','yoseChallengec','correction')
edge('baraitaIdentity','6b:10','דתניא רבי יוסי בר יהודה אומר חבר אין צריך התראה','chaverNoWarnc','correctIdentityc','support')
edge('purposeSupports','6b:10','לפי שלא ניתנה התראה אלא להבחין בין שוגג למזיד:','warnPurposec','chaverNoWarnc','support')
edge('interpLemmaLink','6b:11','דבר אחר ע"פ שנים עדים שלא תהא סנהדרין שומעת מפי התורגמן:','interpLemmac','interpreterRulec','quotation')
edge('interpObject','6b:11','והיכי עביד הכי והתנן שלא תהא סנהדרין שומעת מפי התורגמן','interpChallengeq','foreignersc','objection')
edge('interpResolve','6b:11','רבא מידע הוה ידע מה דהוו אמרי ואהדורי הוא דלא הוה ידע','interpAnswerc','interpChallengeq','answer')
for i,(left,right) in enumerate([('6a:5','6a:6'),('6a:6','6a:7'),('6a:8','6a:9'),('6b:1','6b:2'),('6b:3','6b:4'),('6b:4','6b:5'),('6b:5','6b:6'),('6b:6','6b:7'),('6b:7','6b:8'),('6b:9','6b:10')]): edge('continuation'+str(i),right,None,S[ref(left)],S[ref(right)],'continuation',True)
coverage=[]
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
for r in reviewed:
 for layer in layers:
  ids=[x['id'] for x in records if x['layer']==layer and any(e['segment_id']==r for e in x['evidence'])]
  rationale='Source-only pass completed on original segment. All identified records retained, including anonymous material, inherited speaker uncertainty, conditions and local status.'
  if layer=='reconciliation': rationale='Second source-based omission pass checked every clause against utterances, claims, holders/transmitters, questions, narrative, relations and local statuses; no additional source claims identified. Open-boundary and adapter limitations are retained in open_tails.'
  elif not ids:rationale='Source-only '+layer+' pass found no '+layer+' record in this segment; declarative material was not turned into editorial questions.'
  coverage.append(dict(segment_id=r,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
reading=dict(schema_version='2.0.0-production',tractate='Makkot',owner='independent-source-reader-delegated132-NOT-PRODUCTION-OWNER',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/ma_source_review132',model_id=None),records=records,coverage=coverage,open_tails=['This independent reading uses canonical refs as local segment_id values. No production segment-ID mapping, owner/epoch contract, manifest or adapter has been read or tested; JSON-schema validity is NOT production compatibility or acceptance.','The context at 5b:25 begins inside a Mishnah. Its earlier attribution and full preceding chapter discussion are not reviewed; no holder is fabricated.','6a:5 starts with lemma references and objections continuing an earlier discussion. Only the context needed for the assigned cores is reviewed; boundary closure is local, not whole-sugya certification.','Identity candidates are literal surface labels, except explicitly noted inherited speakers; identical names in different passages are not merged into a prosopographic identity.','No producer comparison, scholarly certification, task eligibility, ML eligibility or tractate-wide review is claimed.'])
exposure=dict(job_id=job['job_id'],job_sha256=sha(JOB),scope='source-only independent reading before comparison',blind_to_production=True,production_access=False,prior_review_access=False,common_documents=job['common_documents'],source=job['source'],original_source_schema=job['original_source_schema'],frozen_plan_read=False,neutral_job_plan_hashes=dict(file_sha256=job['frozen_plan']['sha256'],plan_sha256=job['plan_sha256']),core_refs=job['core_refs'],fully_reviewed_context_refs=context,incidental_display_refs=[ref('5b:'+str(n)) for n in range(1,25)]+[ref('6a:3'),ref('6a:4')],sampled_core_count=10,fully_reviewed_context_count=len(context),incidental_display_is_not_review_coverage=True,source_attribution={k:source[k] for k in ['title','versionTitle','versionSource','license','versionNotes']},limitations=reading['open_tails'],identity_policy='Surface candidates preserve source labels; identity correction is a separate claim/edge, not a silent entity merge. Editorial structural titles/continuation relations use editorial_inference.',read_access_log=['Neutral job','Pinned original Makkot source bytes and metadata; displayed 5b, 6a, 6b','Pinned original Makkot schema','Three common source-only documents'],model_id=None)
def encoded(o):return (json.dumps(o,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def validate(rd,ex):
 import jsonschema
 schema=json.loads(Path(job['common_documents'][1]['path']).read_text(encoding='utf-8-sig'));jsonschema.Draft202012Validator(schema).validate(rd)
 lookup={r['id']:r for r in rd['records']};assert len(lookup)==len(rd['records'])
 for r in rd['records']:
  assert r['evidence']
  for e in r['evidence']:assert txt(e['segment_id'])[e['start_char']:e['end_char']]==e['quote'];assert e['start_char']<e['end_char']
  assert all(i in lookup for i in r['links'])
  c=r['content']
  if r['layer']=='positions':
   assert lookup[c['claim_id']]['layer']=='claims';assert c['claim_id'] in r['links']
   if c['question_id']:assert lookup[c['question_id']]['layer']=='questions';assert c['question_id'] in r['links']
  if r['layer']=='attributions': assert c['scope'] in lookup;assert lookup[c['scope']]['layer'] in ['claims','utterances'];assert c['scope'] in r['links']
  if r['layer']=='edges':
   a,b=c['source_id'],c['target_id'];assert a in lookup and b in lookup;assert a in r['links'] and b in r['links']
   if c['relation']=='continuation': assert lookup[a]['layer']==lookup[b]['layer']=='structure'
   else:assert lookup[a]['layer'] in ['claims','questions'];assert lookup[b]['layer'] in ['claims','questions']
   if c['explicitness']=='editorial_reconstruction':assert r['origin']=='editorial_inference'
  if r['layer']=='questions' and c['question_origin']=='editorial_reconstruction':assert r['origin']=='editorial_inference'
  if r['layer']=='structure':assert r['origin']=='editorial_inference'
 for rr in reviewed:
  spans=sorted((e['start_char'],e['end_char']) for r in rd['records'] if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==rr)
  pos=0
  for a,b in spans:assert a==pos;pos=b
  assert pos==len(txt(rr))
  rows=[c for c in rd['coverage'] if c['segment_id']==rr];assert len(rows)==8;assert set(c['layer'] for c in rows)==set(layers)
  for c in rows:
   assert c['rationale'];assert all(i in lookup and lookup[i]['layer']==c['layer'] and any(e['segment_id']==rr for e in lookup[i]['evidence']) for i in c['record_ids'])
 assert set(ex['core_refs']).isdisjoint(ex['fully_reviewed_context_refs']);assert set(reviewed).isdisjoint(ex['incidental_display_refs'])
 assert ex['production_access'] is False and ex['prior_review_access'] is False
 return dict(status='PASS',job_sha256=sha(JOB),core_count=10,fully_reviewed_context_count=len(context),incidental_display_count=len(ex['incidental_display_refs']),records=len(rd['records']),layer_counts=dict(Counter(r['layer'] for r in rd['records'])),coverage_rows=len(rd['coverage']),checks=['Pinned job/source/original-schema/common-document hashes','Draft2020-12 common schema validation','Exact Unicode code-point half-open spans on unmodified original strings','Complete nonoverlapping primary structure partitions for core and fully reviewed context','Unique IDs, typed claim/question/attribution/edge FKs and linked targets','Structure-only continuation endpoints','Editorial inference separated from literal identity labels and explicit questions','Core/context/incidental-display disjointness','Deterministic helper byte reproduction'],limitations=rd['open_tails'])
if '--verify-only' in sys.argv:
 rd=json.loads((ROOT/'reading.json').read_text(encoding='utf-8'));ex=json.loads((ROOT/'exposure.json').read_text(encoding='utf-8'))
 assert encoded(reading)==(ROOT/'reading.json').read_bytes();assert encoded(exposure)==(ROOT/'exposure.json').read_bytes()
 receipt=validate(rd,ex)
 for name in ['reading.json','exposure.json','build_reading.py','validation_receipt.json']:
  assert (ROOT/(name+'.sha256')).read_text().split()[0]==sha(ROOT/name)
 stored=json.loads((ROOT/'validation_receipt.json').read_text(encoding='utf-8'))
 for k,v in receipt.items():assert stored[k]==v
 for name,h in stored['artifact_hashes'].items():assert sha(ROOT/name)==h
 print(json.dumps(dict(verification='PASS',**stored),ensure_ascii=False,indent=2))
else:
 for name,obj in [('reading.json',reading),('exposure.json',exposure)]:
  target=ROOT/name;assert not target.exists(), 'Frozen artifact exists';target.write_bytes(encoded(obj))
 receipt=validate(reading,exposure);receipt['artifact_hashes']={n:sha(ROOT/n) for n in ['reading.json','exposure.json','build_reading.py']};(ROOT/'validation_receipt.json').write_bytes(encoded(receipt))
 for name in ['reading.json','exposure.json','build_reading.py','validation_receipt.json']:(ROOT/(name+'.sha256')).write_text(sha(ROOT/name)+'  '+name+'\n',encoding='ascii')
 print(json.dumps(receipt,ensure_ascii=False,indent=2))
