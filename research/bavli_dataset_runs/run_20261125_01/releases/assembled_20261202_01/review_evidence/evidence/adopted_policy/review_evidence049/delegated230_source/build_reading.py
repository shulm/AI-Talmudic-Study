import json, hashlib, re, pathlib, datetime, collections, msvcrt
import jsonschema
BASE=pathlib.Path(__file__).parent
JOB=BASE.parent/'jobs/bavli_arakhin_next230.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
job=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB.read_bytes())=='1d7c6e6d4575b72cac051722c28fe0ec24fbc83258836a43c087773ce475bdc3'
src=pathlib.Path(job['source']['path']); assert sha(src.read_bytes())==job['source']['sha256']
source=json.loads(src.read_text(encoding='utf-8-sig'))
for d in job['common_documents']: assert sha(pathlib.Path(d['path']).read_bytes())==d['sha256']
schema=json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text(encoding='utf-8-sig'))
def text(ref):
 m=re.search(r'(\d+)([ab]):(\d+)$',ref); return source['text'][2*int(m[1])-2+(m[2]=='b')][int(m[3])-1]
for c in job['source_coordinates']: assert sha(text(c['ref']).encode())==c['text_sha256']
records=[]; aliases={}; count=collections.Counter()
def ev(ref,quote=None):
 t=text(ref); quote=t if quote is None else quote; start=t.index(quote)
 return dict(segment_id=ref,start_char=start,end_char=start+len(quote),quote=quote)
def add(key,layer,ref,quote,content,origin='source_paraphrase',links=(),uncertainty=()):
 rid='blind230.'+key; assert rid not in aliases.values(); aliases[key]=rid
 records.append(dict(id=rid,layer=layer,evidence=[ev(ref,quote)],content=content,origin=origin,uncertainty=list(uncertainty),links=list(links),supersedes=None)); return rid
def claim(key,ref,quote,prop,holder='anonymous dialectic',mode='asserted',conditions=(),status=None):
 cid=add(key,'claims',ref,quote,dict(proposition=prop,conditions=list(conditions),scope=ref,assertion_mode=mode))
 add(key+'.p','positions',ref,quote,dict(holder_candidates=[holder],claim_id=cid,question_id=None,conditions=list(conditions),local_status=status or mode),links=[cid])
 return cid
def q(key,ref,quote,form,status='partial'):
 return add(key,'questions',ref,quote,dict(formulation=form,question_origin='explicit',conditions=[],answer_set_status=status))
def att(key,ref,quote,surface,role,candidates,scope,chain=(),uncertainty=()):
 return add(key,'attributions',ref,quote,dict(surface=surface,role=role,candidates=candidates,scope=scope,transmission_chain=list(chain)),origin='literal',uncertainty=uncertainty)
def edge(key,ref,quote,source,target,relation,explicit=True):
 return add(key,'edges',ref,quote,dict(source_id=aliases[source],target_id=aliases[target],relation=relation,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),links=[aliases[source],aliases[target]])
R=lambda s:'Arakhin '+s
# Each character is owned by one primary structural span. These are segment-sized
# spans, deliberately retaining open boundaries across the underlying argument.
titles={
'5a:14':('Alternative bases for altar-directed personal valuation; unresolved','open_left'),
'5a:15':('Rav Ashi: inherited field dedicated for the altar; unresolved','closed'),
'5a:16':('Mishnah: infant below one month','closed'),
'5a:17':('Baraita: valuation formula for infant below one month','open_right'),
'5a:18':('Explanation of the dispute about ineffective speech','open_both'),
'5a:19':('Rav Giddel in Rav’s name: vessel valuation','open_both'),
'5a:20':('Hypothetical distinction: error concerning infant age','open_both'),
'5a:21':('Completion and rejection of hypothetical agreement','open_left'),
'5b:1':('Why needed even according to Rabbi Meir?','open_right'),
'5b:2':('Rejected decree rationale and retained speech rationale','open_left'),
'5b:3':('Rav report with variant transmitter: another person’s animal','open_right'),
'5b:4':('Redundancy objection and proposed distinction','open_both'),
'5b:5':('Hypothetical prospective purchase intent rejected','open_both'),
'5b:6':('Rav Ashi limits liability to עלי','open_left'),
'5b:7':('Mishnah: gentile valuation and monetary vows','closed'),
'5b:8':('Rabbi Meir’s exclusion of gentile valuators','open_right'),
'5b:9':('Rabbi Meir’s inclusion of gentile subjects of valuation','open_both'),
'5b:10':('Rabbi Meir asks why inclusion attaches to subjects','open_both'),
'5b:11':('Rabbi Meir’s rationale from deaf-mute, mentally incompetent and minor','open_both'),
'5b:12':('Rabbi Yehuda’s inverse allocation of exclusion and inclusion','open_right')}
for ref in job['core_refs']:
 s=ref.split(' ')[1]; title,bound= titles[s]
 add('s.'+s.replace(':','.'),'structure',ref,None,dict(title=title,primary=True,boundary=bound,legacy_ids=[]),origin='editorial_inference')
# Literal utterance spans preserve actual voice transitions, including anonymous
# framing of quoted tannaitic/amoraic claims. No speaker inferred by proximity.
utterances={
'5a:14':[('לא אשכחן בערכין','anonymous dialectic','alternatives and unresolved outcome')],
'5a:15':[('בעי רב אשי','Rav Ashi, framed by anonymous narrator','unresolved inquiry')],
'5a:16':[('<big>','anonymous Mishnah','law')],
'5a:17':[('<big>','anonymous narrator introducing baraita','introduction'),('ר"מ אומר','Rabbi Meir','baraita position'),('וחכמים אומרים','Sages','baraita position')],
'5a:18':[('במאי','anonymous dialectic','question'),('ר"מ סבר','anonymous explanation of Rabbi Meir','rationale'),('ורבנן סברי','anonymous explanation of Sages','rationale')],
'5a:19':[('כמאן','anonymous dialectic citing Rav Giddel in Rav’s name','alignment question and redundancy')],
'5a:20':[('מהו','anonymous dialectic','rejected supposition, continued next segment')],
'5a:21':[('אבל','anonymous dialectic','completion of rejected supposition and lesson')],
'5b:1':[('ולרבי','anonymous dialectic','question')],
'5b:2':[('מהו','anonymous dialectic','hypothesis'),('קמ"ל טעמא','anonymous dialectic','answer')],
'5b:3':[('כמאן','anonymous dialectic with alternative Rav transmission','alignment question and answer')],
'5b:4':[('הא','anonymous dialectic quoting Rav Giddel in Rav’s name','redundancy objection'),('מהו','anonymous dialectic','hypothesis')],
'5b:5':[('אבל','anonymous dialectic','hypothetical intention'),('קמ"ל','anonymous dialectic','rejection of proposed distinction')],
'5b:6':[('אמר רב אשי','Rav Ashi','qualification')],
'5b:7':[('<big>','anonymous Mishnah framing','topic'),('רבי מאיר אומר','Rabbi Meir','position'),('רבי יהודה אומר','Rabbi Yehuda','position'),('וזה וזה','anonymous Mishnah','agreement')],
'5b:8':[('<big>','baraita, attributed to Rabbi Meir by 5b:9','derivation')],
'5b:9':[('יכול','Rabbi Meir in baraita','hypothesis and scriptural inclusion')],
'5b:10':[('אמר רבי מאיר','Rabbi Meir','explanatory question')],
'5b:11':[('מפני','Rabbi Meir','rationale')],
'5b:12':[('רבי יהודה אומר','Rabbi Yehuda','derivation, hypothesis and inclusion')]}
for s,parts in utterances.items():
 ref=R(s); t=text(ref); starts=[t.index(p[0]) for p in parts]+[len(t)]
 for i,(_,voice,role) in enumerate(parts):
  add('u.'+s.replace(':','.')+'.'+str(i),'utterances',ref,t[starts[i]:starts[i+1]],dict(textual_voice=voice,discourse_role=role,composition='composite' if len(parts)==1 or 'and' in role else 'atomic'))
# Atomic propositions and questions, with rejected suggestions explicitly local.
q('q13',R('5a:13'),None,'Does altar-directed ערכי עלי receive means-tested valuation?','none')
claim('14a',R('5a:14'),'לא אשכחן בערכין דאין נידון בהשג יד','Valuations are otherwise assessed according to means; proposed reason to apply this here.',mode='hypothetical')
claim('14b',R('5a:14'),'או דלמא לא אשכחן לגבי מזבח דמיפריק אלא בשויו','Altar-directed dedications are otherwise redeemed only at their value; proposed contrary reason.',mode='hypothetical')
claim('14c',R('5a:14'),'תיקו','The altar-directed valuation inquiry remains unresolved.',mode='unresolved')
q('q15',R('5a:15'),'הקדיש שדה אחוזה לגבי מזבח מהו','How is an inherited field dedicated for the altar redeemed?','none')
claim('15a',R('5a:15'),'לא אשכחן שדה אחוזה דמיפרקא אלא בית זרע חומר שעורים בחמשים שקל כסף','Apply the fixed inherited-field rate: fifty silver shekels per homer of barley seed area.','Rav Ashi','hypothetical')
claim('15b',R('5a:15'),'או דלמא לא אשכחן לגבי מזבח דמיפריק אלא בשויו','Apply value redemption because dedication is for the altar.','Rav Ashi','hypothetical')
claim('15c',R('5a:15'),'תיקו','The inherited-field altar inquiry remains unresolved.',mode='unresolved')
claim('16a',R('5a:16'),'פחות מבן חדש נידר','An infant below one month can be the object of a monetary-value vow.','anonymous Mishnah')
claim('16b',R('5a:16'),'אבל לא נערך','An infant below one month is not subject to statutory valuation.','anonymous Mishnah')
claim('17a',R('5a:17'),'המעריך פחות מבן חדש ר"מ אומר נותן דמיו','One who uses a valuation formula for an infant below one month owes monetary value.','Rabbi Meir')
claim('17b',R('5a:17'),'וחכמים אומרים לא אמר כלום','The valuation declaration for an infant below one month is ineffective.','Sages',conditions=['infant below one month'])
q('q18',R('5a:18'),'במאי קמיפלגי','On what do Rabbi Meir and the Sages disagree?')
claim('18a',R('5a:18'),'ר"מ סבר אין אדם מוציא דבריו לבטלה','A person does not utter purposeless words.','Rabbi Meir')
claim('18b',R('5a:18'),'יודע שאין ערכין לפחות מבן חדש','The declarant knows that an infant below one month lacks statutory valuation.','Rabbi Meir')
claim('18c',R('5a:18'),'וגמר ואמר לשם דמים','The declarant resolves to speak in terms of monetary value.','Rabbi Meir',conditions=['valuation formula for infant below one month'])
claim('18d',R('5a:18'),'ורבנן סברי אדם מוציא דבריו לבטלה','A person may utter purposeless words.','Sages')
q('q19',R('5a:19'),'כמאן אזלא הא דאמר רב גידל א"ר האומר ערך כלי עלי נותן דמים','With whom does Rav’s vessel-value ruling accord?')
claim('19a',R('5a:19'),'האומר ערך כלי עלי נותן דמים','One who says ערך כלי עלי owes monetary value.','Rav')
claim('19b',R('5a:19'),'כר"מ','The vessel ruling follows Rabbi Meir.')
q('q19b',R('5a:19'),'פשיטא דכר"מ אתיא','Is its accordance with Rabbi Meir not obvious?')
claim('20a',R('5a:20'),'מהו דתימא אפילו כרבנן','One might suppose the vessel ruling accords even with the Sages.',mode='rejected',status='Supposition rejected by 5a:21 קמשמע לן')
claim('20b',R('5a:20'),'התם הוא דטעי סבר כי היכי דאיכא ערכין לבן חודש איכא נמי לפחות מבן חודש','One might limit the Sages’ infant ruling to a mistaken analogy between one-month and younger infants.',mode='hypothetical',status='Part of rejected proposed distinction')
claim('21a',R('5a:21'),'אבל הכא דליכא למיטעי ודאי אדם יודע שאין ערך לכלי וגמר ואמר לשם דמים','In the proposed distinction a vessel declarant cannot mistake statutory valuation and intends money even for the Sages.',mode='rejected')
claim('21b',R('5a:21'),'קמשמע לן','The alignment with Rabbi Meir excludes the proposed extension to the Sages.')
q('q1',R('5b:1'),None,'Why is Rav’s vessel ruling needed according to Rabbi Meir?')
claim('2a',R('5b:2'),'מהו דתימא טעמא דרבי מאיר התם דגזר פחות מבן חודש אטו בן חודש','One might explain Rabbi Meir’s infant ruling as a decree for a younger infant on account of a one-month infant.',mode='rejected')
claim('2b',R('5b:2'),'אבל הכא דליכא למיגזר אימא לא','On that proposed decree rationale the vessel case would lack liability.',mode='rejected')
claim('2c',R('5b:2'),'קמ"ל טעמא דרבי מאיר דאין אדם מוציא דבריו לבטלה','The actual stated rationale is that a person does not utter purposeless words.','Rabbi Meir')
claim('2d',R('5b:2'),'לא שנא הכא ול"ש הכא','That rationale applies to both the infant and vessel cases.','Rabbi Meir')
q('q3',R('5b:3'),'כמאן אזלא הא דאמר רבה בר יוסף אמר רב ואמרי לה אמר רב ייבא בר יוסי אמר רב המקדיש בהמת חבירו נותן דמיה כמאן','With whom does Rav’s ruling on dedicating another person’s animal accord?')
claim('3a',R('5b:3'),'המקדיש בהמת חבירו נותן דמיה','One who dedicates another person’s animal owes its monetary value.','Rav',conditions=['Qualified in 5b:6: declarant says עלי, not merely הרי זו'],status='asserted, qualified by Rav Ashi at 5b:6')
claim('3b',R('5b:3'),'כרבי מאיר','The animal ruling accords with Rabbi Meir.')
q('q4',R('5b:4'),'הא אמרה רב חדא זימנא','Has Rav not already said this in the vessel case?')
claim('4a',R('5b:4'),'דאמר רב גידל אמר רב האומר ערך כלי עלי נותן דמיו','One saying ערך כלי עלי owes monetary value; this repeats the Rav report.','Rav')
claim('4b',R('5b:4'),'מהו דתימא התם הוא דיודע שאין ערך לכלי וגמר ואמר לשם דמים','One might confine the inferred monetary intention to a vessel, known to lack valuation.',mode='hypothetical',status='Proposed restriction rejected by 5b:5')
claim('5a',R('5b:5'),'אבל בהמה דבת מיקדש היא','The animal, unlike a vessel subject to ערך language, is capable of consecration.')
claim('5b',R('5b:5'),'איכא למימר דהכי קאמר אי אמינא לה למרה מזבין לה ניהלי תיקדוש לה מהשתא ואקרבה','The proposed alternative intention is: after the owner sells the animal to me, let it be consecrated from now and I will offer it.',mode='hypothetical',status='Proposed interpretation rejected locally by קמ"ל')
claim('5c',R('5b:5'),'אבל דמי לא קאמר','On the proposed interpretation the declarant did not undertake money.',mode='rejected')
claim('5d',R('5b:5'),'קמ"ל','Rav’s animal ruling teaches monetary liability despite the proposed alternative intention.',conditions=['Rav Ashi next limits the case to עלי'])
claim('6a',R('5b:6'),'והוא דאמר עלי','Monetary liability in Rav’s animal ruling applies when the declarant says עלי.','Rav Ashi',mode='conditional',conditions=['dedicating another person’s animal'])
claim('6b',R('5b:6'),'אבל אמר הרי זו לא','If the declarant says הרי זו, that monetary liability does not apply.','Rav Ashi',mode='conditional',conditions=['dedicating another person’s animal'])
claim('7a',R('5b:7'),'עובד כוכבים רבי מאיר אומר נערך','A gentile may be the subject of statutory valuation.','Rabbi Meir')
claim('7b',R('5b:7'),'אבל לא מעריך','A gentile cannot undertake statutory valuation.','Rabbi Meir')
claim('7c',R('5b:7'),'רבי יהודה אומר מעריך','A gentile can undertake statutory valuation.','Rabbi Yehuda')
claim('7d',R('5b:7'),'אבל לא נערך','A gentile is not a subject of statutory valuation.','Rabbi Yehuda')
claim('7e',R('5b:7'),'וזה וזה מודים שנודרין','Both agree that gentiles can undertake monetary vows.','Rabbi Meir and Rabbi Yehuda')
claim('7f',R('5b:7'),'ונידרין','Both agree that gentiles may be subjects of monetary-value vows.','Rabbi Meir and Rabbi Yehuda')
claim('8a',R('5b:8'),'בני ישראל מעריכין','Israelites undertake statutory valuation.','Rabbi Meir',status='Baraita attribution completed by דברי ר\' מאיר in 5b:9')
claim('8b',R('5b:8'),'ואין העובדי כוכבים מעריכין','Gentiles do not undertake statutory valuation.','Rabbi Meir')
q('q9',R('5b:9'),'יכול לא יהו נערכין','Could gentiles also be excluded as subjects of statutory valuation?')
claim('9a',R('5b:9'),'תלמוד לומר (ויקרא כז, ב) איש','The word איש includes gentiles as subjects of statutory valuation.','Rabbi Meir')
q('q10',R('5b:10'),'וכי מאחר שמקרא אחד מרבה ומקרא אחד ממעט מפני מה אני אומר נערך ולא מעריך','Given one inclusive and one exclusive verse, why assign inclusion to being valued and exclusion to valuating?')
claim('10a',R('5b:10'),'שמקרא אחד מרבה ומקרא אחד ממעט','One scriptural expression includes and another excludes.','Rabbi Meir')
claim('11a',R('5b:11'),'מפני שריבה הכתוב בנערכין יותר מבמעריכין','Scripture includes more persons as valuation subjects than as valuators.','Rabbi Meir',status='Rationale criticized by Rava in context 5b:15; preserve as Rabbi Meir’s stated rationale')
claim('11b',R('5b:11'),'שהרי חרש שוטה וקטן נערך','A deaf-mute, mentally incompetent person and minor may be valuation subjects.','Rabbi Meir')
claim('11c',R('5b:11'),'אבל לא מעריכין','Those three categories do not undertake statutory valuation.','Rabbi Meir')
claim('12a',R('5b:12'),'בני ישראל נערכין','Israelites may be statutory valuation subjects.','Rabbi Yehuda')
claim('12b',R('5b:12'),'ואין העובדי כוכבים נערכין','Gentiles are excluded as statutory valuation subjects.','Rabbi Yehuda')
q('q12',R('5b:12'),'יכול לא יהו מעריכין','Could gentiles also be excluded from undertaking statutory valuation?')
claim('12c',R('5b:12'),'תלמוד לומר איש','The word איש includes gentiles as those who undertake statutory valuation.','Rabbi Yehuda')
# Explicit names and transmitted attribution; abbreviation א"ר at 5a:19
# is resolved by the fully written recurrence at 5b:4, not a nearby name.
att('a13',R('5a:13'),'בעי רבא','רבא','speaker',['Rava'],'q13 and alternatives in 5a:14')
att('a15',R('5a:15'),'בעי רב אשי','רב אשי','speaker',['Rav Ashi'],'q15 and its alternatives')
for key,s,quote,name,scope in [
 ('a17m','5a:17','ר"מ אומר','Rabbi Meir','17a'),('a17s','5a:17','וחכמים אומרים','Sages','17b'),
 ('a18m','5a:18','ר"מ סבר','Rabbi Meir','18a–18c'),('a18s','5a:18','ורבנן סברי','Sages','18d'),
 ('a19m','5a:19','כר"מ','Rabbi Meir','19b alignment'),('a20s','5a:20','אפילו כרבנן','Sages','rejected hypothesized agreement only'),
 ('a2m','5b:2','טעמא דרבי מאיר','Rabbi Meir','rationale alternatives; distinguish rejected decree from retained explanation'),
 ('a3m','5b:3','כרבי מאיר','Rabbi Meir','3b alignment'),('a6','5b:6','אמר רב אשי','Rav Ashi','6a–6b'),
 ('a7m','5b:7','רבי מאיר אומר','Rabbi Meir','7a–7b; shared 7e–7f'),('a7y','5b:7','רבי יהודה אומר','Rabbi Yehuda','7c–7d; shared 7e–7f'),
 ('a9','5b:9',"דברי ר' מאיר",'Rabbi Meir','baraita 5b:8–9'),('a10','5b:10','אמר רבי מאיר','Rabbi Meir','5b:10–11'),('a12','5b:12','רבי יהודה אומר','Rabbi Yehuda','5b:12–13')]:
 att(key,R(s),quote,quote,'position_holder',[name],scope)
att('a19t',R('5a:19'),'רב גידל א"ר','רב גידל','transmitter',['Rav Giddel'],'19a',['Rav Giddel','Rav'])
att('a19h',R('5a:19'),'רב גידל א"ר','א"ר','quoted_authority',['Rav'],'19a; resolved by full report at 5b:4',['Rav Giddel','Rav'])
att('a3t1',R('5b:3'),'רבה בר יוסף אמר רב','רבה בר יוסף','transmitter',['Rabbah bar Yosef'],'3a, first transmission version',['Rabbah bar Yosef','Rav'])
att('a3t2',R('5b:3'),'ואמרי לה אמר רב ייבא בר יוסי אמר רב','רב ייבא בר יוסי','transmitter',['Rav Yeiva bar Yosei'],'3a, alternative transmission version',['Rav Yeiva bar Yosei','Rav'])
att('a3h',R('5b:3'),'רבה בר יוסף אמר רב ואמרי לה אמר רב ייבא בר יוסי אמר רב','רב','quoted_authority',['Rav'],'3a; same holder in both versions',uncertainty=['The source provides alternative transmitters, not a single combined chain.'])
att('a4t',R('5b:4'),'רב גידל אמר רב','רב גידל','transmitter',['Rav Giddel'],'4a',['Rav Giddel','Rav'])
att('a4h',R('5b:4'),'רב גידל אמר רב','רב','quoted_authority',['Rav'],'4a',['Rav Giddel','Rav'])
# Anonymous discourse remains anonymous rather than attributed to quoted holders.
for s in ['5a:14','5a:18','5a:19','5a:20','5a:21','5b:1','5b:2','5b:3','5b:4','5b:5']:
 att('anon.'+s.replace(':','.'),R(s),None,'anonymous framing/dialectic','anonymous',[],s+' framing and analysis, excluding explicitly quoted named statements')
att('m16',R('5a:16'),None,'anonymous Mishnah','anonymous',[],'16a–16b')
# Context-only continuation: kept separate from core pass credit.
claim('ctx13a',R('5b:13'),'מפני שריבה הכתוב במעריכין יותר מבנערכין','Scripture includes more valuators than valuation subjects.','Rabbi Yehuda')
claim('ctx13b',R('5b:13'),'שהרי טומטום ואנדרוגינוס מעריכין אבל לא נערכין','Tumtum and androgynos undertake valuations but are not valuation subjects.','Rabbi Yehuda')
claim('ctx15a',R('5b:15'),'הלכתיה דרבי מאיר מסתברא','Rava initially finds Rabbi Meir’s ruling reasonable.','Rava',status='Initial scriptural support is revisited in 5b:20')
claim('ctx15b',R('5b:15'),'טעמיה לא מסתברא דקא מייתי ליה מחרש שוטה וקטן שאני חרש שוטה וקטן דלאו בני דעה נינהו','Rava rejects Rabbi Meir’s stated analogy because those examples lack understanding.','Rava')
claim('ctx16a',R('5b:16'),'טעמא דרבי יהודה מסתברא דקא מייתי ליה מטומטום ואנדרוגינוס דאף על גב דבני דעה נינהו מעטינהו רחמנא','Rava accepts Rabbi Yehuda’s analogy: those examples have understanding yet are excluded.','Rava')
claim('ctx16b',R('5b:16'),'הלכתיה לא מסתברא דכתיב לא לכם ולנו לבנות (את) בית אלהינו','Rava initially challenges Rabbi Yehuda’s ruling from the Ezra verse.','Rava',status='Verse reread in 5b:20')
claim('ctx17',R('5b:17'),'אמר רב חסדא אמר אבימי וערכו נגנז','The gentile’s valuation payment is stored away.','Avimi',mode='challenged',status='Rav Hisda reports Avimi; challenged in 5b:18–19; replaced explanation in 5b:20')
claim('ctx20',R('5b:20'),'אלא אמר רבא משום רפיון ידים הוא דכתיב','Rava instead explains the Ezra exclusion as responding to discouragement of the builders.','Rava',status='Revised explanation of verse; do not infer a final general halakhic ruling from initial evaluation alone')
# Typed relations, including all major question/answer and qualification links.
relations=[
('e14a','5a:14',None,'14a','q13','answer'),('e14b','5a:14',None,'14b','q13','answer'),('e14c','5a:14','תיקו','14c','q13','unresolved_outcome'),
('e15a','5a:15',None,'15a','q15','answer'),('e15b','5a:15',None,'15b','q15','answer'),('e15c','5a:15','תיקו','15c','q15','unresolved_outcome'),
('e17','5a:17',None,'17b','17a','objection'),('e18a','5a:18',None,'18a','q18','answer'),('e18d','5a:18',None,'18d','q18','answer'),
('e18b','5a:18',None,'18b','18c','support'),('e18c','5a:18',None,'18c','17a','support'),('e18s','5a:18',None,'18d','17b','support'),
('e19','5a:19','כר"מ','19b','q19','answer'),('e20','5a:20',None,'20a','q19b','answer'),('e21a','5a:21',None,'21a','20b','distinction'),('e21b','5a:21','קמשמע לן','21b','20a','correction'),
('e2a','5b:2',None,'2a','q1','answer'),('e2b','5b:2',None,'2b','2a','continuation'),('e2c','5b:2','קמ"ל טעמא דרבי מאיר דאין אדם מוציא דבריו לבטלה','2c','2a','correction'),('e2d','5b:2',None,'2d','q1','answer'),
('e3','5b:3','כרבי מאיר','3b','q3','answer'),('e4q','5b:4',None,'q4','3a','objection'),('e4rep','5b:4',None,'4a','19a','quotation'),('e4a','5b:4',None,'4b','q4','answer'),
('e5b','5b:5',None,'5b','4b','distinction'),('e5c','5b:5',None,'5c','5b','continuation'),('e5d','5b:5','קמ"ל','5d','5c','correction'),('e6a','5b:6',None,'6a','3a','qualification'),('e6b','5b:6',None,'6b','3a','qualification'),
('e7a','5b:7',None,'7c','7b','objection'),('e7b','5b:7',None,'7d','7a','objection'),('e8','5b:8',None,'8b','7b','support'),('e9','5b:9',None,'9a','q9','answer'),('e9b','5b:9',None,'9a','7a','support'),
('e11','5b:11',None,'11a','q10','answer'),('e11b','5b:11',None,'11b','11a','support'),('e11c','5b:11',None,'11c','11a','support'),('e12','5b:12',None,'12c','q12','answer'),('e12b','5b:12',None,'12b','7d','support'),('e12c','5b:12',None,'12c','7c','support'),
('ec13','5b:13',None,'ctx13b','ctx13a','support'),('ec15','5b:15',None,'ctx15b','11a','objection'),('ec16','5b:16',None,'ctx16a','ctx13a','support'),('ec20','5b:20',None,'ctx20','ctx16b','correction'),('ec20b','5b:20',None,'ctx20','ctx17','correction')]
for k,s,quote,a,b,rel in relations: edge(k,R(s),quote,a,b,rel,explicit=rel not in ['objection'] or k in ['e4q','ec15'])
# Position/question associations are scoped rather than supplied for every law.
for keys,qkey in [(['14a','14b','14c'],'q13'),(['15a','15b','15c'],'q15'),(['18a','18d'],'q18'),(['19b'],'q19'),(['2a','2b','2c','2d'],'q1'),(['3b'],'q3'),(['4b','5b','5c','5d'],'q4'),(['9a'],'q9'),(['11a','11b','11c'],'q10'),(['12c'],'q12')]:
 for key in keys:
  p=next(r for r in records if r['id']==aliases[key+'.p']);p['content']['question_id']=aliases[qkey];p['links'].append(aliases[qkey])
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
coverage=[]
for ref in job['core_refs']:
 for layer in layers:
  ids=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']==ref for e in r['evidence'])]
  rationale='Source pass completed; exact source-supported records listed.'
  if not ids: rationale='Read this complete segment and continuation; no separate explicit question in this segment.' if layer=='questions' else 'Read complete segment; no additional record for this layer.'
  if layer=='reconciliation':
   rationale='Omission pass against original source completed: checked every clause, named/anonymous voice, conditions, rejected supposition and continuation; preserved literal repeat occurrences and alternative transmitters. Context-only evidence has no core coverage credit.'
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
reading=dict(schema_version='2.0.0-production',tractate='Arakhin',owner='source_only_blind_arakhin_dec02',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_arakhin_dec02',model_id=None),records=records,coverage=coverage,open_tails=[])
jsonschema.Draft202012Validator(schema).validate(reading)
ids={r['id'] for r in records}; assert len(ids)==len(records)
for r in records:
 for e in r['evidence']: assert text(e['segment_id'])[e['start_char']:e['end_char']]==e['quote']
 assert set(r['links'])<=ids
 if r['layer']=='edges': assert r['content']['source_id'] in ids and r['content']['target_id'] in ids
 if r['layer']=='positions': assert next(a for a in records if a['id']==r['content']['claim_id'])['layer']=='claims'; assert r['content']['question_id'] is None or next(a for a in records if a['id']==r['content']['question_id'])['layer']=='questions'
for ref in job['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in records if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 cursor=0
 for a,b in spans: assert a==cursor; cursor=b
 assert cursor==len(text(ref))
assert len(coverage)==160
exposure=dict(job_id=job['job_id'],agent_id='/root/blind_arakhin_dec02',model_id=None,blind=True,accessed=[str(JOB),str(src)]+[d['path'] for d in job['common_documents']],core_refs=job['core_refs'],context_only_refs=[r for r in job['minimum_context_refs'] if r not in job['core_refs']],source_text_read_refs=job['minimum_context_refs'],producer_access=False,review_history_access=False,handoff_access=False,prior_reservation='No materials accessed before neutral source-only assignment.',annotation_status='AI provisional; no scholarly certification, admission decision, or ML eligibility.',segment_id_convention='Canonical human-readable source refs; common schema imposes no additional segment-id format.',corrections=[],limitations=['No producer comparison performed or authorized.','Protocol run-contract binding and production owner epoch were not available in the allowed neutral packet; owner/epoch identify this isolated reading only.','Full pinned JSON bytes loaded for hash and indexed source extraction, but semantic reading was restricted to listed original-source refs.','Context expansion is not core extraction credit; contextual annotations are selective.','No external commentaries or textual witnesses consulted; spelling and attribution follow pinned text.'],continuation_assessment='Read through 6a:4: later challenge to Avimi report and Rava revision at 5b:20 preserved; subsequent acceptance-of-donations discussion and monarchy exception close by 6a:4. No unresolved reading tail for core interpretation.',source_attribution='Wikisource Talmud Bavli via Sefaria export; CC-BY-SA, numeric license version not asserted.')
validation=dict(job_id=job['job_id'],schema_valid=True,source_hash_valid=True,job_hash_valid=True,common_hashes_valid=True,core_text_hashes_valid=True,all_evidence_offsets_valid=True,unicode_offsets='Python code points, half-open, original strings including markup',ids_unique=True,links_and_typed_targets_valid=True,primary_partition_valid=True,core_count=20,coverage_rows=160,layer_counts=dict(collections.Counter(r['layer'] for r in records)),context_only_credit=0,semantic_status='Independent source-only AI reading; mechanical checks do not certify scholarly correctness',production_admission=False)
lock=BASE/'isolated_write.lock'
with lock.open('a+b') as f:
 f.seek(0);f.write(b'0');f.flush();f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
 try:
  artifacts={}
  for name,obj in [('reading.json',reading),('exposure.json',exposure),('validation.json',validation)]:
   b=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode(); p=BASE/name
   with p.open('xb') as out: out.write(b)
   artifacts[name]=sha(b)
  artifacts['build_reading.py']=sha(pathlib.Path(__file__).read_bytes())
  manifest=dict(frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),job_id=job['job_id'],job_sha256=sha(JOB.read_bytes()),source_sha256=job['source']['sha256'],artifacts=artifacts,immutable=True,comparison_started=False,correction_policy='Never overwrite these originals; additive new IDs with explicit supersedes and separate hashed manifests.')
  b=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
  with (BASE/'immutable_manifest.json').open('xb') as out:out.write(b)
  print(json.dumps(dict(manifest_sha256=sha(b),artifacts=artifacts,validation=validation),ensure_ascii=False))
 finally:
  f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
