import json, hashlib, pathlib, datetime
import jsonschema
ROOT=pathlib.Path(__file__).resolve().parent
JOB=ROOT.parent/'jobs/bavli_arakhin_next311.json'
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(JOB.read_bytes())=='11d078231ec14c5c16a5e7332b1558a34ace3e9845d8ee4e15707a038ce6f695'
for d in j['common_documents']: assert sha(pathlib.Path(d['path']).read_bytes())==d['sha256']
sp=pathlib.Path(j['source']['path']);assert sha(sp.read_bytes())==j['source']['sha256']
s=json.loads(sp.read_text(encoding='utf-8-sig'))
texts={}; segs={}; coordinates={}
for ref in j['minimum_context_refs']:
 a,b=ref.split()[1].split(':');i=(int(a[:-1])-1)*2+(a[-1]=='b');k=int(b)-1
 texts[ref]=s['text'][i][k]; coordinates[ref]=[i,k]
 segs[ref]='seg_'+sha('|'.join(['Arakhin',s['versionTitle'],str(i),str(k)]).encode())[:20]
for c in j['source_coordinates']:assert sha(texts[c['ref']].encode())==c['text_sha256']
R=[]; ids={}; notes={}
def ev(ref,quote=None):
 ref=ref if ref.startswith('Arakhin ') else 'Arakhin '+ref
 t=texts[ref];quote=t if quote is None else quote;start=t.index(quote)
 return {'segment_id':segs[ref],'start_char':start,'end_char':start+len(quote),'quote':quote}
def add(key,layer,evidence,content,links=(),unc=(),origin='source_paraphrase'):
 rid='blind311.'+key;assert rid not in ids
 r={'id':rid,'layer':layer,'evidence':evidence,'content':content,'origin':origin,'uncertainty':list(unc),'links':[ids[x] if x in ids else x for x in links]}
 R.append(r);ids[key]=rid;return key
def q(key,ref,quote,form,cond=(),explicit=True):
 return add(key,'questions',[ev(ref,quote)],{'formulation':form,'question_origin':'explicit' if explicit else 'editorial_reconstruction','conditions':list(cond),'answer_set_status':'partial'},origin='source_paraphrase' if explicit else 'editorial_inference')
def c(key,ref,quote,prop,holder='סתמא',mode='asserted',cond=(),question=None,unc=(),role='assertion'):
 e=[ev(ref,quote)]
 u=add('u.'+key,'utterances',e,{'textual_voice':holder,'discourse_role':role,'composition':'atomic'},unc=unc)
 add(key,'claims',e,{'proposition':prop,'conditions':list(cond),'scope':'Arakhin '+ref+'; local discussion only','assertion_mode':mode},[u],unc)
 add('p.'+key,'positions',e,{'holder_candidates':[holder],'claim_id':ids[key],'question_id':ids[question] if question else None,'conditions':list(cond),'local_status':mode},[key]+([question] if question else []),unc)
 return key
def attr(key,ref,quote,surface,role,targets,chain=(),cand=None,unc=()):
 add('a.'+key,'attributions',[ev(ref,quote)],{'surface':surface,'role':role,'candidates':cand or [surface],'scope':'; '.join(ids[x] for x in targets),'transmission_chain':list(chain)},targets,unc)
def edge(key,src,tgt,rel,ref,quote=None,explicit=True):
 add('e.'+key,'edges',[ev(ref,quote)],{'source_id':ids[src],'target_id':ids[tgt],'relation':rel,'explicitness':'source_explicit' if explicit else 'editorial_reconstruction'},[src,tgt],origin='source_paraphrase' if explicit else 'editorial_inference')
# Every original character has one primary structural owner. Boundaries describe
# the segment-sized unit, not a claim that the underlying discussion ends there.
ends={'6a:4','6a:9','6a:15','6b:1','6b:7','6b:13','7a:6','7a:10'}
starts={'6a:1','6a:5','6a:10','6a:16','6b:2','6b:8','6b:14','7a:7'}
for ref in texts:
 short=ref.split()[1]
 boundary='closed' if short in starts & ends else 'open_right' if short in starts else 'open_left' if short in ends else 'open_both'
 add('s.'+short.replace(':','.'),'structure',[ev(ref)],{'title':'Original source segment '+ref,'primary':True,'boundary':boundary,'legacy_ids':[]},origin='literal')
prev=None
for ref in texts:
 short=ref.split()[1];key='s.'+short.replace(':','.')
 if prev and short not in starts:edge('struct.'+short.replace(':','.'),prev,key,'continuation',ref)
 prev=key
# Context establishes the charity discussion's discarded distinctions.
c('charity.base','6a:10','האומר סלע זו לצדקה מותר לשנותה','A designated charity sela may be changed/used temporarily.','רבה בר אבהו')
c('charity.selfonly','6a:10','סבור מינה לעצמו אין לאחר לא','Initial inference limits permission to oneself.','סבור מינה',mode='rejected')
c('charity.both','6a:10','בין לעצמו בין לאחר','Permission applies for oneself and another.','רבי יוחנן')
attr('charity.report','6a:10','אמר רב אמי אמר רבי יוחנן','רב אמי','transmitter',['charity.both'],['רב אמי','רבי יוחנן'])
edge('charity.correct','charity.both','charity.selfonly','correction','6a:10','בין לעצמו בין לאחר')
c('charity.zeira','6a:11','לא שנו אלא דאמר עלי אבל אמר הרי זו בעינא בעי למיתבה','Zeira limits permission to עלי, excluding הרי זו.','רבי זעירא',mode='challenged')
c('charity.reverse','6a:12','אמר זו משתמש בה כי היכי דליחייב באחריותה אבל אמר עלי לא','Rava argues that the opposite distinction would be more plausible.','רבא',mode='hypothetical')
c('charity.nodifference','6a:12','אלא לא שנא','Final local ruling makes no distinction between the formulations.','רבא')
edge('charity.challenge','charity.reverse','charity.zeira','objection','6a:12','מתקיף לה רבא אדרבה איפכא מיסתברא')
edge('charity.final','charity.nodifference','charity.reverse','local_resolution','6a:12','אלא לא שנא')
q('q.13','6a:13','מאי קאמר','How should the baraita נדר צדקה ואין הקדש צדקה be understood?')
c('baraita.raw','6a:13','נדר צדקה ואין הקדש צדקה','Baraita gives the compressed formulation נדר צדקה ואין הקדש צדקה.','ברייתא',unc=['Meaning requires the next segment; this is not an unqualified legal paraphrase.'])
c('baraita.failed','6a:13','לא נדר ולא הקדש צדקה','Literal reading that neither vow nor consecration is charity is challenged.','סתמא',mode='challenged',question='q.13',role='interpretive difficulty')
c('baraita.delay','6a:14','צדקה הרי היא {דברים כג } בבל תאחר','Charity is subject to the prohibition of delay.','סתמא',question='q.13')
c('baraita.sacred','6a:14','דאילו הקדש אסור לאשתמושי ביה','Consecrated property may not be used.','סתמא',question='q.13')
c('baraita.use','6a:14','ואילו צדקה שרי לאשתמושי ביה','Charity money may be used, unlike consecrated property.','סתמא',question='q.13',cond=['Within the temporary-use discussion; later collection restriction applies.'])
edge('baraita.answer','baraita.delay','q.13','answer','6a:14','אלא לאו הכי קאמר')
edge('baraita.contrast','baraita.use','baraita.sacred','distinction','6a:14')
edge('baraita.support','baraita.use','charity.nodifference','support','6a:13','תניא כוותיה דרבא')
c('kahane.report','6a:15','אמר רב כהנא אמריתא לשמעתא קמיה דרב זביד מנהרדעא','Rav Kahana reports presenting the teaching before Rav Zevid of Nehardea.','רב כהנא',role='report')
c('zevid.version','6a:15','אתון הכי מתניתו לה אנן הכי מתנינן לה','Rav Zevid introduces a different transmission of the teaching.','רב זביד מנהרדעא',role='alternative transmission')
c('rav.charity','6a:15','האומר סלע זו לצדקה מותר לשנותה בין לעצמו בין לאחר בין אמר עלי בין אמר הרי זו','Rav permits changing the designated charity sela for self or other under either עלי or הרי זו.','רב',cond=['Temporary use; 6a:16 subsequently limits by receipt by collector.'])
attr('kahane','6a:15','אמר רב כהנא','רב כהנא','speaker',['kahane.report'])
attr('zevid','6a:15','קמיה דרב זביד מנהרדעא אמר','רב זביד מנהרדעא','speaker',['zevid.version','rav.charity'])
attr('nachman','6a:15','אמר רב נחמן אמר רבה בר אבוה אמר רב','רב נחמן','transmitter',['rav.charity'],['רב נחמן','רבה בר אבוה','רב'])
attr('abba','6a:15','אמר רבה בר אבוה אמר רב','רבה בר אבוה','transmitter',['rav.charity'],['רבה בר אבוה','רב'])
attr('rav','6a:15','אמר רב האומר','רב','quoted_authority',['rav.charity'])
edge('version','zevid.version','kahane.report','qualification','6a:15','אתון הכי מתניתו לה אנן הכי מתנינן לה')
c('collector.before','6a:16','עד שלא באתה ליד גבאי מותר לשנותה','Before charity sela reaches collector, changing it is permitted.','ברייתא',cond=['Before receipt by collector'])
c('collector.after','6a:16','משבאתה ליד גבאי אסור לשנותה','After charity sela reaches collector, changing it is prohibited.','ברייתא',cond=['After receipt by collector'])
edge('collector.limit','collector.after','rav.charity','qualification','6a:16',explicit=False)
q('q.yannai','6b:1','איני והא רבי ינאי יזיף ופרע','Does Rabbi Yannai’s borrowing and repayment contradict the post-collection prohibition?')
c('yannai.practice','6b:1','רבי ינאי יזיף ופרע','Rabbi Yannai borrowed and repaid.','סתמא',role='reported practice')
c('yannai.exception','6b:1','שאני רבי ינאי דניחא להו לעניים דכמה דמשהי מעשי ומייתי להו','Yannai is exceptional because the poor welcome the delay that leads him to collect and bring them more.','סתמא',cond=['Poor benefit from Yannai’s delayed repayment'],question='q.yannai')
edge('yannai.objection','yannai.practice','collector.after','objection','6b:1','איני והא רבי ינאי יזיף ופרע')
edge('yannai.answer','yannai.exception','q.yannai','answer','6b:1','שאני רבי ינאי')
q('q.lamp','6b:2','אסור לשנותה','For what purpose may a donated synagogue lamp be changed?',explicit=False,cond=['Jewish donor'])
c('lamp.baraita','6b:2','ישראל שהתנדב מנורה או נר לבית הכנסת אסור לשנותה','Baraita prohibits changing a Jewish donation of a synagogue menorah or lamp.','ברייתא',question='q.lamp',cond=['Jewish donor; synagogue lamp'])
c('lamp.chiyya','6b:2','לא שנא לדבר הרשות ולא שנא לדבר מצוה','Chiyya bar Abba proposes that prohibition covers optional and mitzvah purposes.','רבי חייא בר אבא',mode='rejected',question='q.lamp')
c('lamp.optional','6b:2','לא שנו אלא לדבר הרשות','Prohibition concerns an optional purpose.','רבי יוחנן',question='q.lamp',cond=['Jewish donor','Optional purpose'])
c('lamp.mitzvah','6b:2','אבל לדבר מצוה מותר לשנותה','Change for a mitzvah purpose is permitted.','רבי יוחנן',question='q.lamp',cond=['Jewish donor','Mitzvah purpose'])
attr('chiyya','6b:2','סבר רבי חייא בר אבא למימר','רבי חייא בר אבא','speaker',['lamp.chiyya'])
attr('ami','6b:2','אמר ליה רב אמי הכי אמר רבי יוחנן','רב אמי','transmitter',['lamp.optional','lamp.mitzvah'],['רב אמי','רבי יוחנן'])
attr('yohananlamp','6b:2','הכי אמר רבי יוחנן','רבי יוחנן','quoted_authority',['lamp.optional','lamp.mitzvah'])
edge('lamp.correct','lamp.mitzvah','lamp.chiyya','correction','6b:2','אמר ליה רב אמי הכי אמר רבי יוחנן לא שנו אלא לדבר הרשות אבל לדבר מצוה מותר לשנותה')
c('gentile.named','6b:3','עד שלא נשתקע שם בעליה אסור לשנותה','A gentile donor’s synagogue lamp may not be changed while the donor’s name remains known.','רבי יוחנן',cond=['Gentile donor','Donor name not forgotten','Mitzvah purpose established at 6b:5'])
c('gentile.forgotten','6b:3','משנשתקע שם בעליה מותר לשנותה','Changing the lamp is permitted once donor name is forgotten.','רבי יוחנן',cond=['Gentile donor','Donor name forgotten','Mitzvah purpose established at 6b:5'])
attr('assi','6b:3',"ר' אסי אמר ר' יוחנן","ר' אסי",'transmitter',['gentile.named','gentile.forgotten'],["ר' אסי","ר' יוחנן"],unc=['This is Rabbi Assi, not Rav.'])
attr('yohanangentile','6b:3',"אמר ר' יוחנן","ר' יוחנן",'quoted_authority',['gentile.named','gentile.forgotten'])
q('q.gentile','6b:4','למאי','To what purpose does the gentile-donor restriction refer?')
c('gentile.optional','6b:4','אילימא לדבר הרשות','The restriction might concern an optional purpose.','סתמא',mode='rejected',question='q.gentile')
c('gentile.counter','6b:4','מאי איריא עובד כוכבים אפילו ישראל נמי','An optional-purpose reading fails because the same prohibition applies to a Jewish donor.','סתמא',question='q.gentile',role='objection')
c('gentile.purpose','6b:5','אלא לדבר מצוה','The gentile-donor restriction concerns a mitzvah purpose.','סתמא',question='q.gentile')
c('gentile.protest','6b:5','וטעמא דעובד כוכבים הוא דפעי','The reason for restricting a gentile donor’s lamp is his protesting.','סתמא',cond=['Name not forgotten'])
c('jew.noprotest','6b:5','אבל ישראל דלא פעי שפיר דמי','A Jewish donor does not protest; changing for mitzvah is acceptable.','סתמא',cond=['Mitzvah purpose'])
edge('gentile.reject','gentile.counter','gentile.optional','objection','6b:4')
edge('gentile.answer','gentile.purpose','q.gentile','answer','6b:5','אלא לדבר מצוה')
edge('gentile.proof','jew.noprotest','lamp.mitzvah','support','6b:3',explicit=False)
c('lamp.gift','6b:6','שעזרק טייעא אינדב שרגא לבי כנישתא דרב יהודה','שעזרק טייעא donated a lamp to Rav Yehuda’s synagogue.','סתמא',role='narrative')
c('lamp.v1','6b:6','שנייה רחבא ואיקפד רבא','First version: Rachava changed it and Rava objected.','סתמא',role='alternative narrative',unc=['Rav Yehuda is synagogue association, not either actor.'])
c('lamp.v2','6b:6','איכא דאמרי שנייה רבא ואיקפד רחבא','Second version: Rava changed it and Rachava objected.','איכא דאמרי',role='alternative narrative')
c('lamp.v3','6b:6','וא"ד שנייה חזני דפומבדיתא ואיקפד רחבא ואיקפד רבה','Third version: Pumbedita attendants changed it; Rachava and Rabbah objected.','וא"ד',role='alternative narrative',unc=['Source spells final actor רבה, unlike רבא in first two versions. Do not normalize their identities.'])
q('q.incident','6b:7','מאן דשנייה סבר','Why did the changer and objector differ?',explicit=False,cond=['Conditional upon each preserved narrative version'])
c('lamp.absent','6b:7','מאן דשנייה סבר דלא שכיח','The changer assumed the donor does not frequent the place.','מאן דשנייה',question='q.incident',unc=['Holder is Rachava / Rava / Pumbedita attendants according to narrative version.'])
c('lamp.visit','6b:7','ומאן דאיקפד סבר זמנין דמקרי ואתי','The objector allowed that donor may sometimes happen to come.','מאן דאיקפד',question='q.incident',unc=['Holder is Rava / Rachava / Rachava and Rabbah according to narrative version.'])
attr('changer','6b:7','מאן דשנייה','מאן דשנייה','position_holder',['lamp.absent'],cand=['רחבא (version 1)','רבא (version 2)','חזני דפומבדיתא (version 3)'])
attr('objector','6b:7','מאן דאיקפד','מאן דאיקפד','position_holder',['lamp.visit'],cand=['רבא (version 1)','רחבא (version 2)','רחבא ורבה (version 3)'])
edge('incident.reason','lamp.visit','lamp.absent','distinction','6b:7')
# Mishnah and its local interpretation; terminally ill vs condemned is retained.
q('q.value','6b:8','הגוסס והיוצא ליהרג לא נידר ולא נערך','May the dying or condemned person be subject to damim/erekh vows?',explicit=False)
c('m.dyingdamim','6b:8','הגוסס והיוצא ליהרג לא נידר ולא נערך','A dying person cannot be the object of a damim vow.','תנא קמא',cond=['גוסס','נידר'],question='q.value')
c('m.dyingerekh','6b:8','הגוסס והיוצא ליהרג לא נידר ולא נערך','A dying person cannot be the object of an erekh vow.','תנא קמא',cond=['גוסס','נערך'],question='q.value')
c('m.conddamim','6b:8','הגוסס והיוצא ליהרג לא נידר ולא נערך','A condemned person cannot be the object of a damim vow.','תנא קמא',cond=['יוצא ליהרג','נידר'],question='q.value')
c('m.conderekh','6b:8','הגוסס והיוצא ליהרג לא נידר ולא נערך','A condemned person cannot be the object of an erekh vow.','תנא קמא',cond=['יוצא ליהרג','נערך'],question='q.value')
c('m.hanina','6b:8',"ר' חנינא בן עקביא אומר נערך מפני שדמיו קצובין",'Hanina ben Akavya permits erekh assessment because its amount is fixed.','רבי חנינא בן עקביא',cond=['Condemned person, as scoped by 6b:11'],question='q.value',unc=['Mishnah itself combines dying and condemned; continuation specifically frames this contrast for condemned person.'])
c('m.yosivow','6b:8','רבי יוסי אומר דנודר ומעריך ומקדיש','Rabbi Yosi permits the condemned person to vow, assess, and consecrate.','רבי יוסי',cond=['Condemned person; continuation 6b:14–15'],unc=['Three coordinated capacities preserved; shared with first tanna in continuation.'])
c('m.yosidamage','6b:8','ואם הזיק חייב','Rabbi Yosi holds condemned person liable for damage.','רבי יוסי',cond=['Condemned person causes damage'])
attr('hanina','6b:8',"ר' חנינא בן עקביא אומר","ר' חנינא בן עקביא",'position_holder',['m.hanina'])
attr('yosi','6b:8','רבי יוסי אומר','רבי יוסי','position_holder',['m.yosivow','m.yosidamage'])
c('dying.price','6b:9','גוסס לא נידר דלאו בר דמים הוא','Dying person lacks market value.','סתמא')
c('dying.stand','6b:9','ולא נערך דלאו בר העמדה והערכה הוא','Dying person cannot stand for valuation.','סתמא')
c('cond.price','6b:9','יוצא ליהרג בשלמא לא נידר דלאו בר דמים הוא','Condemned person lacks market value.','סתמא')
q('q.conderekh','6b:9','אלא לא נערך אמאי לא','Why is condemned person not subject to erekh assessment?')
c('cond.verse','6b:10','מנין היוצא ליהרג ואמר ערכי עלי שלא אמר כלום ת"ל (ויקרא כז, כח) כל חרם לא יפדה','For a condemned person saying ערכי עלי the baraita derives no effective vow from כל חרם לא יפדה.','ברייתא',cond=['Sentence finalized'],question='q.conderekh')
c('cond.before','6b:10','יכול אפילו קודם שנגמר דינו תלמוד לומר (ויקרא כז, כט) מן האדם ולא כל האדם','The suggested extension to before sentence is rejected by מן האדם ולא כל האדם.','ברייתא',cond=['Before finalized sentence'],mode='rejected')
edge('cond.answer','cond.verse','q.conderekh','answer','6b:10')
q('q.hanina','6b:11','האי כל חרם מאי עביד ליה','How does Hanina ben Akavya interpret כל חרם?',cond=['His view permits erekh assessment for condemned person'])
c('ransom.heaven','6b:12','לפי שמצינו למומתים בידי שמים שנותנין ממון ומתכפר להם שנאמר (שמות כא, ל) אם כופר יושת עליו','Monetary ransom can atone in the stated heavenly-death case, supported by אם כופר.','רבי ישמעאל בנו של רבי יוחנן בן ברוקה',cond=['Heavenly death as in cited כופר case'])
c('ransom.humanhyp','6b:12','יכול אף בידי אדם כן','One might propose analogous ransom for court execution.','ברייתא',mode='rejected',cond=['Execution by humans'])
c('ransom.human','6b:12','תלמוד לומר כל חרם לא יפדה','כל חרם excludes monetary ransom from court execution.','רבי ישמעאל בנו של רבי יוחנן בן ברוקה',question='q.hanina',cond=['Execution by humans'])
attr('ishmael','6b:12','רבי ישמעאל בנו של רבי יוחנן בן ברוקה אומר','רבי ישמעאל בנו של רבי יוחנן בן ברוקה','quoted_authority',['ransom.heaven','ransom.human'],unc=['רבי יוחנן בן ברוקה is patronymic here, not a transmitter or speaker.'])
edge('hanina.answer','ransom.human','q.hanina','answer','6b:12','לכדתניא')
edge('ransom.exclude','ransom.human','ransom.humanhyp','correction','6b:12','תלמוד לומר כל חרם לא יפדה')
q('q.light','6b:13','מיתות קלות שניתנה שגגתן לכפרה מנין','What extends the exclusion to lighter deaths whose inadvertent transgression admits atonement?')
c('ransom.severe','6b:13','אין לי אלא מיתות חמורות שלא ניתנה שגגתן לכפרה','Initial derived scope includes severe deaths without inadvertent atonement.','ברייתא',cond=['Severe deaths as defined in source'])
c('ransom.light','6b:13','תלמוד לומר כל חרם','כל חרם extends the no-ransom rule to the lighter deaths.','ברייתא',question='q.light',cond=['Lighter deaths whose inadvertent transgression admits atonement'])
edge('light.answer','ransom.light','q.light','answer','6b:13','תלמוד לומר כל חרם')
q('q.yosi','6b:14','ותנא קמא מי קאמר דלא','Did the first tanna deny that the condemned person may vow and assess?')
c('vows.agreement','6b:15','בנודר ומעריך ומקדיש כ"ע לא פליגי','All agree that the condemned person can vow, assess, and consecrate.','סתמא',question='q.yosi',mode='reconciled')
c('damage.tk','6b:15','תנא קמא סבר אם הזיק אינו חייב בתשלומין','First tanna exempts condemned person from payment for damage.','תנא קמא',cond=['First placement: interpretation of Mishnah'])
c('damage.yosi','6b:15','ורבי יוסי סבר אם הזיק חייב בתשלומין','Rabbi Yosi requires payment for damage.','רבי יוסי',cond=['First placement: interpretation of Mishnah'])
edge('yosi.answer','vows.agreement','q.yosi','answer','6b:15','אלא בנודר ומעריך ומקדיש כ"ע לא פליגי')
edge('damage.distinction','damage.yosi','damage.tk','distinction','6b:15','כי פליגי באם הזיק')
q('q.dispute','6b:16','במאי קמיפלגי','What underlies the first tanna–Rabbi Yosi damage-payment dispute?',cond=['First placement'])
c('yosef.basis','6b:16','במלוה על פה גובה מן היורשין קמיפלגי','Rav Yosef explains dispute as collection of oral debt from heirs.','רב יוסף',question='q.dispute',cond=['First placement'])
c('yosef.tk','6b:16','תנא קמא סבר מלוה על פה אינו גובה מן היורשין','Under Rav Yosef’s explanation first tanna denies oral debt collection from heirs.','תנא קמא',question='q.dispute',cond=['Rav Yosef explanation','First placement'])
c('yosef.yosi','6b:16','ורבי יוסי סבר המלוה על פה גובה מן היורשין','Under Rav Yosef’s explanation Rabbi Yosi allows oral debt collection from heirs.','רבי יוסי',question='q.dispute',cond=['Rav Yosef explanation','First placement'])
attr('yosef','6b:16','אמר רב יוסף','רב יוסף','speaker',['yosef.basis','yosef.tk','yosef.yosi'])
edge('yosef.answer','yosef.basis','q.dispute','answer','6b:16','אמר רב יוסף')
# Necessary continuation: competing explanation and alternate placement.
c('rava.agree','6b:17','דכ"ע מלוה על פה אינו גובה מן היורשין','Rava says all deny collection of oral debt from heirs.','רבא',cond=['Rava explanation','First placement'],question='q.dispute')
c('rava.tk','6b:17','תנא קמא סבר מלוה כתובה בתורה לאו ככתובה בשטר דמיא','First tanna treats Torah-written liability as unlike a written bond.','תנא קמא',cond=['Rava explanation','First placement'],question='q.dispute')
c('rava.yosi','6b:17','ורבי יוסי סבר ככתובה בשטר דמיא','Rabbi Yosi treats Torah-written liability as equivalent to a written bond.','רבי יוסי',cond=['Rava explanation','First placement'],question='q.dispute')
attr('rava','6b:17','רבא אמר','רבא','speaker',['rava.agree','rava.tk','rava.yosi'])
edge('rava.alternative','rava.agree','yosef.basis','distinction','6b:17',explicit=False)
c('alt.damage','6b:18','היוצא ליהרג הוא שחבל באחרים חייב','Alternate teaching: condemned person who injures others is liable.','תנא קמא',cond=['Second placement'])
c('alt.others','6b:18','אחרים שחבלו בו פטורין','Others who injure condemned person are exempt.','תנא קמא',cond=['Second placement'])
c('alt.shimon','6b:18','רבי שמעון בן אלעזר אומר אף הוא אם חבל באחרים פטור שלא ניתן לחזרת עמידת בית דין','Shimon ben Elazar exempts condemned injurer because he cannot return to stand before court.','רבי שמעון בן אלעזר',cond=['Second placement'])
q('q.alt','7a:1','מכלל דתנא קמא סבר ניתן לחזרת עמידת ב"ד','Does the first tanna imply he can return to stand before court?',cond=['Second placement'])
c('alt.yoseftk','7a:2','תנא קמא סבר מלוה על פה גובה מן היורשין','In alternate placement Rav Yosef gives first tanna the view that oral debt is collected from heirs.','תנא קמא',cond=['Rav Yosef explanation','Second placement'],question='q.alt')
c('alt.yosefshimon','7a:2','ור"ש בן אלעזר סבר אינו גובה מן היורשין','In alternate placement Shimon ben Elazar denies oral debt collection from heirs.','רבי שמעון בן אלעזר',cond=['Rav Yosef explanation','Second placement'],question='q.alt')
c('alt.rabbahagree','7a:3','דכ"ע מלוה על פה אינו גובה מן היורשין','Rabbah’s alternate-placement explanation makes all deny oral debt collection from heirs.','רבה',cond=['Second placement'],question='q.alt',unc=['Source רבה here, versus רבא at 6b:17; do not collapse.'])
c('alt.rabbahtk','7a:3','תנא קמא סבר ככתובה בשטר דמיא','First tanna treats Torah-written liability as written bond.','תנא קמא',cond=['Rabbah explanation','Second placement'],question='q.alt')
c('alt.rabbahshimon','7a:3',"ור' שמעון בן אלעזר סבר לאו ככתובה בשטר דמיא",'Shimon ben Elazar treats Torah-written liability as unlike written bond.','רבי שמעון בן אלעזר',cond=['Rabbah explanation','Second placement'],question='q.alt')
attr('altyosef','7a:2','א"ר יוסף','רב יוסף','speaker',['alt.yoseftk','alt.yosefshimon'])
attr('altrabbah','7a:3','רבה אמר','רבה','speaker',['alt.rabbahagree','alt.rabbahtk','alt.rabbahshimon'])
edge('alt.answer','alt.yoseftk','q.alt','answer','7a:2')
c('pit.exempt','7a:4','החופר בור ברשות הרבים ונפל עליו שור והרגו פטור','Baraita exempts in case ox falls on and kills public-pit digger.','ברייתא',unc=['Implicit exempt party is not specified by this excerpt alone.'])
c('pit.heirs','7a:4','שאם מת השור יורשי בעל הבור חייבין לשלם דמי שור לבעליו','If ox dies, pit owner’s heirs must pay its value.','ברייתא',role='objection')
edge('pit.objection','pit.heirs','alt.rabbahagree','objection','7a:4','מיתיבי',explicit=False)
c('pit.judged','7a:5','כשעמד בדין','Rav limits liability of heirs to prior adjudication.','רב',cond=['Already stood in judgment'])
attr('ila','7a:5','א"ר אילא אמר רב','רבי אילא','transmitter',['pit.judged'],['רבי אילא','רב'])
attr('ravpit','7a:5','אמר רב','רב','quoted_authority',['pit.judged'])
q('q.killed','7a:5','והא הרגו קתני','How could judgment precede death when the teaching says the ox killed him?')
c('pit.terefah','7a:5','כשעשאו טריפה','Rav Ada bar Ahava proposes that ox made him fatally injured.','רב אדא בר אהבה',mode='challenged',question='q.killed')
c('pit.dead','7a:6','תני חגא מת וקברו','Rav Nachman cites Chaga’s version: he died and was buried.','חגא',role='counter-version')
attr('nachmanpit','7a:6','והאמר רב נחמן תני חגא','רב נחמן','transmitter',['pit.dead'],['רב נחמן','חגא'])
c('pit.judges','7a:6','והילכתא דייתבי דייני אפומא דבירא','Local conclusion places judges at the mouth of the pit.','סתמא',question='q.killed',cond=['Judges present at pit mouth'])
edge('pit.answer','pit.judged','pit.heirs','qualification','7a:5','כשעמד בדין')
edge('pit.reject','pit.dead','pit.terefah','objection','7a:6','והאמר רב נחמן תני חגא מת וקברו')
edge('pit.resolve','pit.judges','q.killed','local_resolution','7a:6','והילכתא דייתבי דייני אפומא דבירא')
# Additional minimum context read, but no semantic completion is claimed for it.
notes['reconciliation']={
 '6a:13':'Retained compressed baraita and difficulty; explanation at 6a:14 and support for Rava at 6a:12.',
 '6a:14':'Separated delay prohibition, consecrated-use prohibition and charity-use permission.',
 '6a:15':'Kept Kahana report, Zevid alternate version and Nachman–Rabba bar Avuha–Rav chain separately.',
 '6a:16':'Split collector before/after conditions; read Yannai exception.',
 '6b:1':'Practice is a challenge; benefit to poor supports local exception, not general reversal.',
 '6b:2':'Proposed universal prohibition rejected; permission for mitzvah held by Yohanan and transmitted by Ami.',
 '6b:3':'Assi is transmitter, not Rav; inherited mitzvah scope comes from 6b:4–5.',
 '6b:4':'Optional-purpose alternative rejected, not held as conclusion.',
 '6b:5':'Mitzvah purpose plus distinct donor-protest rationales.',
 '6b:6':'All three incident variants preserved without harmonizing רבא/רבה or making Yehuda actor.',
 '6b:7':'Actor identities remain conditional on variant; source rationale attached to functional holders.',
 '6b:8':'Four first-tanna combinations, Hanina assessment exception, Yosi capacities and damages retained; capacities coordinated in one claim.',
 '6b:9':'Three stated reasons and fourth case question distinguished.',
 '6b:10':'Finalized sentence condition and rejected pre-sentence extension retained.',
 '6b:11':'Question scoped to Hanina and answered by ransom baraita, not a new doctrine attributed to him without evidence.',
 '6b:12':'Heavenly ransom, rejected human analogy, and human exclusion distinguished; patronymic not transmitter.',
 '6b:13':'Severe baseline and lighter extension retained.',
 '6b:14':'Question challenges supposed dispute in vow capacities.',
 '6b:15':'Agreement in capacities separated from damages dispute.',
 '6b:16':'Yosef explanation retained alongside 6b:17 competitor and alternate placement through 7a:6; no globally fixed first-tanna position.'}
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
cov=[]
for ref in texts:
 core=ref in j['core_refs']
 for layer in layers:
  found=[r['id'] for r in R if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==segs[ref] for e in r['evidence'])]
  complete=core or layer=='structure'
  rationale=notes['reconciliation'].get(ref.split()[1],'Context read to resolve core; semantic extraction is selective and no full context-layer completion is asserted.') if layer=='reconciliation' else ('Core source pass; evidence-linked records listed.' if found else 'Core pass found no separate record of this layer; anonymous discourse voice is retained in utterances/positions where applicable.')
  if not core:rationale='CONTEXT ONLY. '+rationale
  cov.append({'segment_id':segs[ref],'layer':layer,'extraction_state':'completed' if complete else 'in_progress','extraction_result':('records_found' if found else 'none_found_after_pass') if complete else None,'record_ids':found,'rationale':rationale})
p={'schema_version':'2.0.0-production','tractate':'Arakhin','owner':'source_only_independent_reader','epoch':1,'source_sha256':j['source']['sha256'],'protocol_sha256':j['common_documents'][0]['sha256'],'schema_sha256':j['common_documents'][1]['sha256'],'execution':{'route':'interactive_agent','agent_id':'/root/blind_arakhin311','model_id':None},'records':R,'coverage':cov,'open_tails':[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed']}
schema=json.loads(pathlib.Path(j['common_documents'][1]['path']).read_text(encoding='utf-8-sig'));jsonschema.Draft202012Validator(schema).validate(p)
byid={r['id']:r for r in R};byseg={segs[k]:v for k,v in texts.items()}
assert len(byid)==len(R)
for r in R:
 for e in r['evidence']:assert byseg[e['segment_id']][e['start_char']:e['end_char']]==e['quote'] and e['end_char']>e['start_char']
 for link in r['links']:assert link in byid
 if r['layer']=='positions':
  assert byid[r['content']['claim_id']]['layer']=='claims'
  if r['content']['question_id']:assert byid[r['content']['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  allowed={'structure'} if r['content']['relation']=='continuation' else {'claims','utterances','questions','positions'}
  assert byid[r['content']['source_id']]['layer'] in allowed and byid[r['content']['target_id']]['layer'] in allowed
for cv in cov:
 for rid in cv['record_ids']:
  r=byid[rid];assert cv['layer']=='reconciliation' or r['layer']==cv['layer'];assert any(e['segment_id']==cv['segment_id'] for e in r['evidence'])
for ref in texts:
 spans=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==segs[ref])
 pos=0
 for a,b in spans:assert a==pos;pos=b
 assert pos==len(texts[ref])
assert len(p['open_tails'])==len(set(p['open_tails']))
assert set(p['open_tails'])=={r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'}
def write(name,data):
 path=ROOT/name
 with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
write('initial_reading.json',p)
inputs=[{'path':str(JOB),'sha256':sha(JOB.read_bytes())}]+j['common_documents']+[j['source']]
write('exposure_declaration.json',{'kind':'source_only_reader_exposure_declaration','inputs_accessed':inputs,'source_content_read_refs':j['minimum_context_refs'],'source_loaded_for_hash_and_coordinate_access':str(sp),'other_inputs':'Assignment instructions and environment context; no handoff, repository history, producer artifacts, prior reviews, or annotated conversations inspected. Python standard library and jsonschema imported for mechanical validation; this generated script read/executed. One initial output attempt failed on console encoding before Hebrew content printed, then repeated with UTF-8.','statement_scope':'Declaration of inputs accessed in this reader context, not platform telemetry.','core_refs':j['core_refs'],'context_only_refs':[r for r in texts if r not in j['core_refs']],'uncertainties':['Version-dependent lamp actor identities preserved.','רבא at 6b:17 and רבה at 7a:3 not harmonized.','Coordinated vow/assessment/consecration capacities retained as coordinated claims.','No semantic completion claimed for context-only segments.'],'source_attribution':{k:s[k] for k in ['title','versionTitle','versionSource','license','versionNotes']},'authority_note':'Source-only AI provisional reading; no admission, credit, certification, or production authority claimed.'})
write('validation.json',{'kind':'independent_local_mechanical_validation','result':'pass','checks':['Pinned job/source/four common hashes','Core text hashes and original coordinates','Draft 2020-12 JSON schema','Unique IDs and all links active','Typed position and edge foreign keys','Exact Unicode-codepoint half-open quotes','Nonoverlapping exhaustive primary structure partition for 44 read segments','Coverage evidence/layer matching','20 cores times 8 completed passes; context explicitly separate','Unique tails equal all open structure IDs'],'records_by_layer':{l:sum(r['layer']==l for r in R) for l in layers[:-1]},'core_count':20,'read_refs_count':44,'context_only_count':24,'core_completed_coverage_rows':sum(cv['extraction_state']=='completed' and cv['segment_id'] in {segs[r] for r in j['core_refs']} for cv in cov),'limits':['Mechanical validation does not establish scholarly correctness.','No production runner or producer artifacts accessed.','Context semantic passes remain selective/in_progress.'],'ref_coordinates':[{'ref':ref,'segment_id':segs[ref],'source_index':coordinates[ref],'scope':'core' if ref in j['core_refs'] else 'context_only'} for ref in texts]})
files=['build_initial.py','initial_reading.json','exposure_declaration.json','validation.json']
write('immutable_manifest.json',{'kind':'frozen_source_only_initial_manifest','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'job_sha256':sha(JOB.read_bytes()),'comparison_started':False,'files':[{'path':str(ROOT/f),'sha256':sha((ROOT/f).read_bytes())} for f in files],'preservation':'Initial artifacts must not be overwritten; any corrections require separate additive versions with explicit change records.'})
print(json.dumps({'manifest':str(ROOT/'immutable_manifest.json'),'manifest_sha256':sha((ROOT/'immutable_manifest.json').read_bytes()),'files':[{'path':str(ROOT/f),'sha256':sha((ROOT/f).read_bytes())} for f in files]},indent=2))
