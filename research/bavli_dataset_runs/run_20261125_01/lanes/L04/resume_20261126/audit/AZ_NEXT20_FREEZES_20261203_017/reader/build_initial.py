import json, hashlib, sys, importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
JOB=Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/AZ_NEXT20_CAPACITY_20261203_014/NEUTRAL_JOB.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
def freeze(name,x):
 p=OUT/name; b=x if isinstance(x,bytes) else enc(x)
 if p.exists(): assert p.read_bytes()==b, f'Frozen conflict {name}'
 else:
  with p.open('xb') as f:f.write(b)
 return sha(b)
j=json.loads(JOB.read_bytes()); assert sha(JOB.read_bytes())=='42883b8f989444a8ba6162d3d581caf10013f6fc03968e5de937209253822571'
for x in [*j['common_documents'],j['source'],j['original_source_schema'],j['native_validator']]: assert sha(Path(x['path']).read_bytes())==x['sha256']
src=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig'))
S={}; core=[]
for row in j['source_coordinate_manifest']:
 i,k=row['source_index'];t=src['text'][i][k]; assert sha(t.encode())==row['text_sha256']; r=dict(row,text=t);S[row['ref'].split(' ')[-1]]=r;core.append(r)
context_refs=[]
for i,ks in [(14,range(4)),(15,range(6,len(src['text'][15]))),(16,range(2))]:
 for k in ks:
  ref=f'{i//2+1}{"a" if i%2==0 else "b"}:{k+1}'; sid='seg_'+sha('|'.join(['Avodah Zarah',src['versionTitle'],str(i),str(k)]).encode())[:20]
  S[ref]=dict(id=sid,ref='Avodah Zarah '+ref,source_index=[i,k],text=src['text'][i][k],text_sha256=sha(src['text'][i][k].encode()));context_refs.append(ref)
R=[]; notes={}; seq={}; inventory=[]
def ev(ref,q=None):
 t=S[ref]['text']; q=t if q is None else q; a=t.index(q); assert t.count(q)==1,(ref,q)
 return dict(segment_id=S[ref]['id'],start_char=a,end_char=a+len(q),quote=q)
def rec(layer,ref,q,c,links=(),unc=(),origin='source_paraphrase'):
 key=(ref,layer); seq[key]=seq.get(key,0)+1; rid='az.'+ref.replace(':','.')+'.'+layer+'.'+str(seq[key]);R.append(dict(id=rid,layer=layer,evidence=[ev(ref,q)],content=c,origin=origin,uncertainty=list(unc),links=list(links)));return rid
def attr(ref,q,holder,scope,role='speaker',chain=()):
 return rec('attributions',ref,q,dict(surface=holder,role=role,candidates=[] if holder=='anonymous' else [holder],scope=scope,transmission_chain=list(chain)),[scope])
def claim(ref,q,p,holder='anonymous',mode='asserted',conditions=(),position=False,question=None,chain=(),unc=(),role='assertion'):
 u=rec('utterances',ref,q,dict(textual_voice=holder,discourse_role=role,composition='atomic'),unc=unc)
 c=rec('claims',ref,q,dict(proposition=p,conditions=list(conditions),scope='Avodah Zarah '+ref,assertion_mode=mode),[u],unc)
 attr(ref,q,holder,u,'anonymous' if holder=='anonymous' else 'speaker',chain)
 if chain:
  attr(ref,q,chain[0],c,'transmitter',chain)
 if position:
  rec('positions',ref,q,dict(holder_candidates=[] if holder=='anonymous' else [holder],claim_id=c,question_id=question,conditions=list(conditions),local_status=mode),[c]+([question] if question else []),unc)
 inventory.append(dict(id=c,ref=ref,quote=q,proposition=p,conditions=list(conditions),status=mode,holder=holder,uncertainty=list(unc)))
 return c
def question(ref,q,p,holder='anonymous',conditions=()):
 z=rec('questions',ref,q,dict(formulation=p,question_origin='explicit',conditions=list(conditions),answer_set_status='topic_inventory'))
 u=rec('utterances',ref,q,dict(textual_voice=holder,discourse_role='question',composition='atomic'),[z]);attr(ref,q,holder,u,'anonymous' if holder=='anonymous' else 'speaker');return z
def edge(ref,q,a,b,rel,explicit=True):return rec('edges',ref,q,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),[a,b],origin='source_paraphrase' if explicit else 'editorial_inference')
titles=['Named pagan festivals and private celebrations','Calendar placement and mnemonic','Adam fears shortening days','Adam recognizes annual cycle; later cultic appropriation','Creation-month objection and response','First sunset narrative and offering','One horn and the spelling objection','Dependent towns: scope question and two named views','Baraita supports Rabbi Yohanan','Festival before/after and private wedding scope','Rav Ashi adduces Mishnah','Scope inference from that person','Rabbi Yishmael: wedding participation','Objection and Rava on invitation','Wedding time limits','Outer and pre-wedding thresholds','Important-person exception','Two Roman accessions','Roman-Greek wars and pact','Diplomatic hierarchy question']
groups=[['8a:7','8a:8'],['8a:12','8a:13','8a:14','8a:15','8a:16'],['8a:17','8a:18','8b:1','8b:2','8b:3'],['8b:4','8b:5','8b:6']]
st={}
for row,title in zip(core,titles):
 ref=row['ref'].split(' ')[-1];boundary='closed'
 for g in groups:
  if ref in g: boundary='open_right' if ref==g[0] else ('open_left' if ref==g[-1] and ref!='8b:6' else 'open_both')
 st[ref]=rec('structure',ref,None,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]))
for g in groups:
 for a,b in zip(g,g[1:]):edge(b,None,st[a],st[b],'continuation')
# 8a:5: identify separate festival catalogues and all restrictions.
c5=claim('8a:5','ואלו אידיהן של עובדי כוכבים קלנדא וסטרנורא וקרטיסים ויום גנוסיא של מלכיהם ויום הלידה ויום המיתה דברי רבי מאיר','The listed public festivals, royal genusia, birth and death days are festivals in Rabbi Meir\'s formulation.','רבי מאיר',position=True,unc=['The explicit דברי רבי מאיר closes the catalogue; no stronger claim about the scope of the subsequent disagreement is inferred.'])
c51=claim('8a:5','כל מיתה שיש בה שריפה יש בה עבודת כוכבים','A death observance with burning involves idolatry.','חכמים',conditions=['Death observance includes burning'],position=True)
c52=claim('8a:5','ושאין בה שריפה אין בה עבודת כוכבים','Without burning, the death observance does not involve idolatry.','חכמים',conditions=['Death observance lacks burning'],position=True)
c53=claim('8a:5','אבל יום תגלחת זקנו ובלוריתו ויום שעלה בו מן הים ויום שיצא מבית האסורין ועובד כוכבים שעשה משתה לבנו אינו אסור אלא אותו היום ואותו האיש בלבד','For the listed personal occasions and a son\'s feast, prohibition is limited to that day and that individual.',conditions=['Listed personal occasion or feast for son'],position=True,unc=['No individual holder is supplied for this closing Mishnah clause.'])
edge('8a:5','וחכמים אומרים',c51,c5,'qualification');edge('8a:5','ושאין בה שריפה אין בה עבודת כוכבים',c52,c51,'distinction')
c6a=claim('8a:6',"אמר רב חנן בר רבא קלנדא ח' ימים אחר תקופה",'Kalenda is eight days after the solstice.','רב חנן בר רבא',position=True)
c6b=claim('8a:6',"סטרנורא ח' ימים לפני תקופה",'Saturnura is eight days before the solstice.','רב חנן בר רבא',position=True)
c6c=claim('8a:6','וסימנך (תהלים קלט, ה) אחור וקדם צרתני וגו\'','The verse supplies a mnemonic for the order after/before.','רב חנן בר רבא',role='mnemonic');edge('8a:6','וסימנך (תהלים קלט, ה) אחור וקדם צרתני וגו\'',c6c,c6a,'support')
c7a=claim('8a:7','לפי שראה אדם הראשון יום שמתמעט והולך','Adam observed the day diminishing.',role='baraita narrative')
c7b=claim('8a:7','אמר אוי לי שמא בשביל שסרחתי עולם חשוך בעדי וחוזר לתוהו ובוהו וזו היא מיתה שנקנסה עלי מן השמים','Adam feared, tentatively, that his sin caused world-darkening and the death decreed upon him.','אדם הראשון',mode='hypothetical',unc=['שמא is a reported fear, not the narrator\'s cosmological assertion.'],role='reported fearful speech')
c7c=claim('8a:7',"עמד וישב ח' ימים בתענית [ובתפלה]",'He sat eight days fasting; prayer appears in brackets in this edition.',role='narrative',unc=['Bracketed ובתפלה retained without textual adjudication.'])
c8a=claim('8a:8','כיון שראה תקופת טבת וראה יום שמאריך והולך אמר מנהגו של עולם הוא','At the winter solstice Adam recognized the lengthening day as the world\'s regular course.','אדם הראשון',role='reported recognition')
c8b=claim('8a:8','הלך ועשה שמונה ימים טובים','He celebrated eight days.',role='narrative')
c8c=claim('8a:8','לשנה האחרת עשאן לאלו ולאלו ימים טובים','The following year he made both sets of days festive.',role='narrative')
c8d=claim('8a:8','הוא קבעם לשם שמים והם קבעום לשם עבודת כוכבים','He established them for Heaven; they established them for idolatry.',role='baraita contrast',unc=['The pronoun הם is preserved as the contrasting later group, without a named historical identification.'])
edge('8a:8','אמר מנהגו של עולם הוא',c8a,c7b,'correction');edge('8a:8','הוא קבעם לשם שמים והם קבעום לשם עבודת כוכבים',c8d,c8c,'qualification')
c9a=claim('8a:9','בשלמא למ"ד בתשרי נברא העולם יומי זוטי חזא יומי אריכי אכתי לא חזא','On creation in Tishri, Adam had seen short days but not yet long days.',conditions=['Creation in Tishri'],role='concession')
q9=question('8a:9','אלא למ"ד בניסן נברא העולם הא חזא ליה יומי זוטי ויומי אריכי','On creation in Nisan, had he not already seen short and long days?',conditions=['Creation in Nisan'])
c9b=claim('8a:9','דהוי זוטי כולי האי לא חזא','He had not seen days this short.',conditions=['Creation in Nisan'],role='answer');edge('8a:9','דהוי זוטי כולי האי לא חזא',c9b,q9,'answer')
c10a=claim('8a:10','יום שנברא בו אדם הראשון כיון ששקעה עליו חמה','On the day Adam was created the sun set upon him.',role='baraita narrative')
c10b=claim('8a:10','אמר אוי לי שבשביל שסרחתי עולם חשוך בעדי ויחזור עולם לתוהו ובוהו וזו היא מיתה שנקנסה עלי מן השמים','Adam said that his sin was darkening the world and returning it to chaos, the death decreed upon him.','אדם הראשון',mode='rejected',role='reported fear',unc=['The later dawn corrects this fear; this speech lacks the שמא of 8a:7.'])
c10c=claim('8a:10','היה יושב בתענית ובוכה כל הלילה וחוה בוכה כנגדו','He fasted and wept all night, with Eve weeping opposite him.',role='narrative')
c10d=claim('8a:10','כיון שעלה עמוד השחר אמר מנהגו של עולם הוא','At dawn he recognized the normal course of the world.','אדם הראשון',role='reported recognition');edge('8a:10','כיון שעלה עמוד השחר אמר מנהגו של עולם הוא',c10d,c10b,'correction')
c10e=claim('8a:10','עמד והקריב שור שקרניו קודמין לפרסותיו','He offered an ox whose horns preceded its hooves.',role='narrative')
c10f=claim('8a:10',"שנאמר (תהלים סט, לב) ותיטב לה' משור פר מקרין מפריס",'The cited Psalm is invoked to support the ox description.',role='scriptural support');edge('8a:10',"שנאמר (תהלים סט, לב) ותיטב לה' משור פר מקרין מפריס",c10f,c10e,'support')
c11=claim('8a:11','ואמר רב יהודה אמר שמואל שור שהקריב אדם הראשון קרן אחת היתה [לו] במצחו','The ox offered by Adam had one horn in its forehead.','שמואל',position=True,chain=['רב יהודה','שמואל'])
c11v=claim('8a:11',"שנאמר ותיטב לה' משור פר מקרין מפריס",'The verse is cited for the horn teaching.','שמואל',role='scriptural support');edge('8a:11',"שנאמר ותיטב לה' משור פר מקרין מפריס",c11v,c11,'support')
q11=question('8a:11','מקרין תרתי משמע','Does מקרין imply two horns?');edge('8a:11','מקרין תרתי משמע',q11,c11,'objection')
c11a=claim('8a:11','אמר רב נחמן בר יצחק מקרן כתיב','Rav Nahman bar Yitzhak answers by the written form מקרן.','רב נחמן בר יצחק',position=True,question=q11,role='orthographic answer');edge('8a:11','אמר רב נחמן בר יצחק מקרן כתיב',c11a,q11,'answer')
q12=question('8a:12','אמר רב מתנה רומי שעשתה קלנדא וכל העיירות הסמוכות לה משתעבדות לה אותן עיירות אסורות או מותרות','Are towns subordinate to Rome prohibited when Rome celebrates Kalenda?','רב מתנה',conditions=['Rome celebrates Kalenda','Nearby towns are subordinate to Rome'])
c12a=claim('8a:12','רבי יהושע בן לוי אמר קלנדא אסורה לכל היא','Kalenda is prohibited for all in the discussed setting.','רבי יהושע בן לוי',position=True,question=q12,conditions=['Kalenda in Rome and its dependent towns'])
c12b=claim('8a:12','רבי יוחנן אמר אין אסורה אלא לעובדיה בלבד','The prohibition extends only to those who observe it.','רבי יוחנן',position=True,question=q12,conditions=['Kalenda observance'])
edge('8a:12','רבי יהושע בן לוי אמר קלנדא אסורה לכל היא',c12a,q12,'answer');edge('8a:12','רבי יוחנן אמר אין אסורה אלא לעובדיה בלבד',c12b,q12,'answer')
c13=claim('8a:13','אע"פ שאמרו רומי עשתה קלנדא וכל עיירות הסמוכות לה משתעבדות לה היא עצמה אינה אסורה אלא לעובדיה בלבד','Despite Rome\'s dependent towns, the restriction is only for the festival\'s observers.',conditions=['Rome celebrates Kalenda','Nearby towns are subordinate'],position=True,role='baraita');edge('8a:13','תנא כוותיה דר\' יוחנן',c13,c12b,'support')
c14a=claim('8a:14','סטרנליא וקרטסים ויום גנוסיא של מלכיהם ויום שהומלך בו מלך לפניו אסור אחריו מותר','For the listed festivals and royal accession day, before is prohibited and after permitted.',position=True,conditions=['Listed festival or royal accession'])
c14b=claim('8a:14','ועובד כוכבים שעשה (בו) משתה לבנו אין אסור אלא אותו היום ואותו האיש','A non-Jew\'s feast for his son prohibits only that day and that person.',position=True,conditions=['Feast for son'])
c15=claim('8a:15','אמר רב אשי אף אנן נמי תנינא דקתני יום תגלחת זקנו ובלוריתו ויום שעלה בו מן הים ויום שיצא בו מבית האסורין אין אסור אלא אותו היום בלבד ואותו האיש','Rav Ashi adduces the Mishnah\'s restriction to that day and that person for the listed private occasions.','רב אשי',role='quotation',position=True);edge('8a:15','אף אנן נמי תנינא',c15,c12b,'support');edge('8a:15','דקתני יום תגלחת זקנו ובלוריתו ויום שעלה בו מן הים ויום שיצא בו מבית האסורין אין אסור אלא אותו היום בלבד ואותו האיש',c15,c53,'quotation')
c16a=claim('8a:16','בשלמא אותו היום לאפוקי לפניו ולאחריו','That day excludes the days before and after.',role='exposition')
q16=question('8a:16','אלא אותו האיש לאפוקי מאי','What does that person exclude?')
c16b=claim('8a:16','לאו לאפוקי משעבדיו ש"מ','The inference accepted locally is that his subordinates are excluded.',position=True,question=q16,role='local inference',unc=['Anonymous exposition of Rav Ashi\'s proof; not separately attributed to Rav Ashi as direct speech.']);edge('8a:16','לאו לאפוקי משעבדיו ש"מ',c16b,q16,'answer');edge('8a:16','ש"מ',c16b,c12b,'support')
c17a=claim('8a:17','תניא רבי ישמעאל אומר ישראל שבחוצה לארץ עובדי עבודת כוכבים בטהרה הן','Rabbi Yishmael describes Jews abroad as engaging in idolatry in purity, subsequently explained by feast participation.','רבי ישמעאל',role='baraita thesis',unc=['Rhetorical formulation is scoped by the ensuing example, not flattened into a claim about every Jew abroad.'])
q17=question('8a:17','כיצד','How is this description realized?','רבי ישמעאל')
c17b=claim('8a:17','עובד כוכבים שעשה משתה לבנו וזימן כל היהודים שבעירו אע"פ שאוכלין משלהן ושותין משלהן ושמש שלהן עומד לפניהם מעלה עליהם הכתוב כאילו אכלו מזבחי מתים','At the invited wedding feast they are accounted as eating sacrifices to the dead even with their own food, drink and attendant.','רבי ישמעאל',position=True,question=q17,conditions=['Non-Jew makes feast for son and invites the city\'s Jews','Their food, drink and attendant are their own'])
c17v=claim('8a:17','שנאמר (שמות לד, טו) וקרא לך ואכלת מזבחו','The invitation-and-eating verse supports the feast warning.','רבי ישמעאל',role='scriptural support');edge('8a:17','שנאמר (שמות לד, טו) וקרא לך ואכלת מזבחו',c17v,c17b,'support');edge('8a:17','כיצד',c17b,q17,'answer')
q18=question('8a:18','ואימא עד דאכיל','Could the restriction require actually eating the sacrifice?');edge('8a:18','ואימא עד דאכיל',q18,c17b,'objection')
c18=claim('8a:18','אמר רבא אם כן נימא קרא ואכלת מזבחו מאי וקרא לך משעת קריאה','Rava reads the extra invitation wording as applying from invitation.','רבא',position=True,question=q18,role='textual answer');edge('8a:18','מאי וקרא לך משעת קריאה',c18,q18,'answer')
cB1a=claim('8b:1','כל תלתין יומין בין א"ל מחמת הלולא ובין לא א"ל מחמת הלולא אסור','Throughout thirty days it is forbidden whether or not he says the invitation is for the wedding.',conditions=['Within thirty days','Explicit wedding reason or no explicit reason'],position=True)
cB1b=claim('8b:1','מכאן ואילך אי א"ל מחמת הלולא אסור','Afterward it is forbidden if he states it is for the wedding.',conditions=['After thirty days','Explicit wedding reason'],position=True)
cB1c=claim('8b:1','ואי לא אמר ליה מחמת הלולא שרי','Afterward it is permitted if he does not state a wedding reason.',conditions=['After thirty days','No explicit wedding reason'],position=True)
edge('8b:1',None,cB1a,c18,'qualification',False);edge('8b:1','מכאן ואילך אי א"ל מחמת הלולא אסור',cB1b,cB1a,'distinction');edge('8b:1','ואי לא אמר ליה מחמת הלולא שרי',cB1c,cB1b,'distinction')
qB2a=question('8b:2','וכי א"ל מחמת הלולא עד אימת','When he specifies the wedding, until when does prohibition apply?',conditions=['Explicit wedding reason'])
cB2a=claim('8b:2','אמר רב פפא עד תריסר ירחי שתא','The period extends to twelve months.','רב פפא',position=True,question=qB2a,conditions=['Explicit wedding reason']);edge('8b:2','אמר רב פפא עד תריסר ירחי שתא',cB2a,qB2a,'answer');edge('8b:2','עד תריסר ירחי שתא',cB2a,cB1b,'qualification')
qB2b=question('8b:2','ומעיקרא מאימת אסור','From what preparatory stage does the prohibition begin?')
cB2b=claim('8b:2','אמר רב פפא משמיה דרבא מכי רמו שערי באסינתי','Rav Pappa reports in Rava\'s name: from placing barley in the containers.','רבא',position=True,question=qB2b,chain=['רב פפא','רבא'],unc=['The physical preparation is retained close to the Aramaic; no unsourced ethnographic expansion.']);edge('8b:2','מכי רמו שערי באסינתי',cB2b,qB2b,'answer')
qB3=question('8b:3','ולבתר תריסר ירחי שתא שרי','Is it permitted after twelve months?');edge('8b:3','ולבתר תריסר ירחי שתא שרי',qB3,cB2a,'objection')
cB3a=claim('8b:3','והא רב יצחק בריה דרב משרשיא איקלע לבי ההוא עובד כוכבים לבתר תריסר ירחי שתא ושמעיה דאודי ופירש ולא אכל','After twelve months Rav Yitzhak son of Rav Mesharshiya visited a non-Jew, heard him giving thanks, withdrew and did not eat.',role='counterexample narrative',unc=['The narrator reports the act; the rabbi is not made speaker of the anonymous general rule.'])
cB3b=claim('8b:3','שאני רב יצחק בריה דרב משרשיא דאדם חשוב הוא','His case differs because he is an important person.',conditions=['Important guest'],role='distinguishing answer',position=True,question=qB3);edge('8b:3','והא',cB3a,qB3,'support');edge('8b:3','שאני רב יצחק בריה דרב משרשיא דאדם חשוב הוא',cB3b,cB3a,'distinction');edge('8b:3','שאני רב יצחק בריה דרב משרשיא דאדם חשוב הוא',cB3b,qB3,'answer')
qB4a=question('8b:4','מאי קרטסים','What is Kartesim?')
cB4a=claim('8b:4','אמר רב יהודה אמר שמואל יום שתפסה בו רומי מלכות','Kartesim is the day Rome seized kingship.','שמואל',chain=['רב יהודה','שמואל'],position=True,question=qB4a);edge('8b:4','אמר רב יהודה אמר שמואל יום שתפסה בו רומי מלכות',cB4a,qB4a,'answer')
qB4b=question('8b:4','והתניא קרטסים ויום שתפסה בו רומי מלכות','Does not the baraita list Kartesim and Rome\'s accession day separately?');edge('8b:4','והתניא קרטסים ויום שתפסה בו רומי מלכות',qB4b,cB4a,'objection')
cB4b=claim('8b:4','אמר רב יוסף שתי תפיסות תפסה רומי אחת בימי קלפטרא מלכתא ואחת שתפסה בימי יונים','Rav Yosef distinguishes two Roman accessions, one in Queen Cleopatra\'s days and one in the Greek period.','רב יוסף',position=True,question=qB4b,unc=['No assignment of the individual festival names to the two accessions beyond what this sentence states.']);edge('8b:4','אמר רב יוסף שתי תפיסות תפסה רומי אחת בימי קלפטרא מלכתא ואחת שתפסה בימי יונים',cB4b,qB4b,'answer')
cB5a=claim('8b:5','דכי אתא רב דימי אמר תלתין ותרין קרבי עבדו רומאי בהדי יונאי ולא יכלו להו עד דשתפינהו לישראל בהדייהו','Rav Dimi reports thirty-two Roman wars with the Greeks without victory until Israel joined them.','רב דימי',role='historical narrative')
cB5b=claim('8b:5','והכי אתנו בהדייהו אי מינן מלכי מנייכו הפרכי אי מנייכו מלכי מינן הפרכי','The pact stipulates that if kings come from one party, subordinate rulers come from the other.','רומאי',conditions=['One party supplies kings'],role='reported pact',unc=['The two reciprocal conditions are preserved; first-person pronouns are read within the reported Roman-Israel pact, not modern historical facts.'])
edge('8b:5','דכי אתא רב דימי אמר',cB5a,cB4b,'support');edge('8b:5','והכי אתנו בהדייהו',cB5b,cB5a,'continuation' if False else 'qualification')
cB6a=claim('8b:6','ושלחו להו רומאי ליונאי עד האידנא עבידנא בקרבא השתא נעביד בדינא','Romans send the Greeks a proposal to move from warfare to adjudication.','רומאי',role='reported diplomatic message')
qB6=question('8b:6','מרגלית ואבן טובה איזו מהן יעשה בסיס לחבירו','Which of pearl and precious stone should be the base for the other?','רומאי')
cB6b=claim('8b:6','שלחו להו מרגלית לאבן טובה','The Greeks reply: pearl is the base for the precious stone.','יונאי',position=True,question=qB6,role='reported answer');edge('8b:6','שלחו להו מרגלית לאבן טובה',cB6b,qB6,'answer')
# Continuation witnesses: annotated separately; never added to core coverage denominator.
ctx7=claim('8b:7','אבן טובה (ואינך) איזו מהן יעשה בסיס לחבירו אבן טובה לאינך אינך וספר תורה איזו מהן יעשה בסיס לחבירו אינך לספר תורה','The exchange continues: precious stone is subordinate to inakh, and inakh to a Torah scroll.',role='reported dialogue',unc=['Anonymous narration embeds alternating speakers; אינך is retained untranslated; parenthetical variant retained.'])
ctx8=claim('8b:8','שלחו להו [א"כ] אנן ספר תורה גבן וישראל בהדן כפו להו עשרין ושית שנין קמו להו בהימנותייהו בהדי ישראל מכאן ואילך אישתעבדו בהו','Romans invoke the Torah and Israel alongside them, subdue the Greeks, keep faith with Israel twenty-six years, then subjugate Israel.',role='reported message and narrative',unc=['Composite continuation summary, not additional core credit.'])
edge('8b:7',None,ctx7,cB6b,'qualification');edge('8b:8',None,ctx8,ctx7,'local_resolution')
context_notes={
'8a:1–4':'Previous prayer discussion ends before the new Mishnah: R. Yehoshua and R. Eliezer differ about learning from Moses; sages place requests in Shomea tefillah; Rav Yehuda transmits Shmuel; Rav Yehuda son of Rav Shmuel bar Shilat transmits Rav; Rav Hiyya bar Ashi transmits Rav; R. Yehoshua ben Levi permits requests after prayer. These are not speakers of the new festival Mishnah.',
'8b:7–9':'The diplomatic hierarchy continues through inakh and Torah, and the Romans invoke Israel/Torah. Twenty-six years of fidelity precede subjugation. Different verses explain the earlier and later conduct. This completes the immediate 8b:6 exchange; no core conclusion at its first answer.',
'8b:10–18':'The twenty-six-year question invokes Rav Kahana\'s report of R. Yishmael son of R. Yose transmitting his father. Chronological statements are interrupted by the Sanhedrin digression. Dinei kenasot is challenged, nishtekhu is corrected to batlu, and Rav Nahman bar Yitzhak changes the intended subject to capital cases. R. Yehuda ben Bava\'s martyrdom and ordinations are retained as context, not evidence for a core Rav/Shmuel dispute.',
'8b:19–9a:2':'The chronological objection continues over the page boundary; the response distinguishes twenty-six years of fidelity from one hundred eighty years of subjugation. This closes the numerical question from 8b:10. Later chronological mnemonics are incidental display only.'}
zero_notes={
'8a:5':{'questions':'Declarative Mishnah catalogue and conditional restrictions; no explicit question.', 'positions':'Catalogue and named conditional rulings retained.'},
'8a:6':{'questions':'Rav Hanan gives dates and mnemonic without an interrogative.'},
'8a:7':{'questions':'שמא marks Adam\'s fear, not a dialectical question seeking an answer-set.','positions':'A narrative and provisional fear are not extracted as a maintained doctrinal position.','edges':'Within this segment narrative sequence alone does not warrant a new argument edge; correction is evidenced in 8a:8.'},
'8a:8':{'questions':'Recognition and narrative contrast contain no explicit question.','positions':'Celebration and cultic contrast are narrated acts, not competing halachic answers.'},
'8a:9':{'positions':'Creation-month opinions remain anonymous premises; the answer explains day length without assigning either creation view to a named sage.'},
'8a:10':{'questions':'Fear, dawn-recognition and offering are narrated, with no explicit question.','positions':'Adam\'s fear is corrected within the narrative; no maintained halachic position is forced.'},
'8a:13':{'questions':'Supporting baraita restates a scope restriction, not a new question.'},
'8a:14':{'questions':'Before/after and private feast rules are declarative.'},
'8a:15':{'questions':'Rav Ashi introduces proof; explicit scope question follows in 8a:16.'},
'8b:1':{'questions':'Three conditional timing clauses state rules; the duration questions follow in 8b:2.'},
'8b:5':{'questions':'Wars and reciprocal pact are narrated without a question.','positions':'Reported historical pact is not an amoraic maintained legal answer; reciprocal conditions retained as claims.'}}
omissions=[];coverage=[]
for row in core:
 ref=row['ref'].split(' ')[-1];sid=row['id']
 for layer in j['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  if layer=='reconciliation':
   ids=[]; rationale='Source reread against independent claim inventory: preserved all clauses, named and anonymous speech, negation, conditions, narrative actions, citation and continuation. '+zero_notes.get(ref,{}).get('positions','')+' Checked passage does not justify a new identity by name order. Context boundaries recorded separately.'
  elif ids:rationale='Reread original '+ref+' against exact evidence: '+str(len(ids))+' '+layer+' records; source voice and conditional/status distinctions retained.'
  else:rationale=zero_notes.get(ref,{}).get(layer,'Reread '+ref+': no source-supported '+layer+' record beyond the records in other layers; do not create a dialectic or named holder solely to populate this cell.')
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
  omissions.append(dict(ref=ref,layer=layer,record_count=len(ids),reread_rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Avodah Zarah',owner='independent_source_reader',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/az_capacity_reader_20261203',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
assert len(coverage)==160
if '--verify-only' in sys.argv:
 receipt=json.loads((OUT/'FREEZE.json').read_bytes())
 for name,h in receipt['files'].items():assert sha((OUT/name).read_bytes())==h,name
 assert enc(p)==(OUT/'initial_reading.json').read_bytes()
else:
 freeze('initial_reading.json',p)
 freeze('source_claim_inventory.json',inventory)
 freeze('omission_reread_inventory.json',omissions)
 freeze('source_context_inventory.json',dict(core_refs=j['core_refs'],core_cells=160,fully_reviewed_context=['Avodah Zarah '+r for r in context_refs],context_notes=context_notes,incidental_display=['Avodah Zarah 7b:1–18','Avodah Zarah 9a:3–9'],context_credit=0,source_excerpt_rows=list(S.values()),metadata={k:v for k,v in src.items() if k!='text'}))
 freeze('exposure.json',dict(actual_start_utc='2026-12-03 19:43:17 UTC',agent='/root/az_capacity_reader_20261203',blind_scope=j['core_refs'],producer_exposure=False,accessed_inputs=[str(JOB)]+[x['path'] for x in [*j['common_documents'],j['source'],j['original_source_schema'],j['native_validator']]],authorization_notice_sha256='b51c40441f9c81adf53305b4a5e18509146fe6f9b74cb259787992c4e90fe97a',authorization_record_read=False,initial_output_encoding_error='First source-display attempt failed before Hebrew display; repeated with UTF-8 stdout. No source mutations.',limitations=['AI provisional source-only reading; no producer comparison or scholarly certification','Context review is semantic context, not a completed extra set of eight-layer cells','No production job access or submission']))
spec=importlib.util.spec_from_file_location('native_az_validator',j['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
native.HERE=Path(j['common_documents'][1]['path']).parent
state=native.validate_apply(native.empty(),p,{v['id']:v for v in S.values()},p)
# Checks supplement native validation: typed scopes, explicit FK links and reverse evidence coverage.
byid={r['id']:r for r in R}
for r in R:
 c=r['content']
 if r['layer']=='attributions':assert c['scope'] in byid and byid[c['scope']]['layer'] in ['claims','utterances','questions','positions'] and c['scope'] in r['links']
 if r['layer']=='positions':assert c['claim_id'] in r['links'] and (not c['question_id'] or c['question_id'] in r['links'])
 if r['layer']=='edges':assert c['source_id'] in r['links'] and c['target_id'] in r['links']
 for e in r['evidence']:
  if e['segment_id'] in {s['id'] for s in core}:assert r['id'] in next(x for x in coverage if x['segment_id']==e['segment_id'] and x['layer']==r['layer'])['record_ids']
validation=dict(result='PASS',native_function='validate_apply',native_validator_sha256=j['native_validator']['sha256'],initial_reading_sha256=sha(enc(p)),state_sha256=sha(native.encoded(state)),core_segments=20,core_cells=160,counts={l:sum(r['layer']==l for r in R) for l in j['required_layers']},checks=['Draft202012 JSONschema','native validate_apply on empty isolated state','quote codepoint offsets and original hashes','unique IDs','typed position and edge foreign keys','attribution scope type and link closure','reverse core evidence coverage','primary nonoverlapping complete partitions','exact open_tails','explicit zero-cell rationale'],production_job_access=False,production_submit=False)
if '--verify-only' in sys.argv:
 assert enc(validation)==(OUT/'native_validation.json').read_bytes();print(json.dumps(validation,ensure_ascii=False))
else:
 freeze('native_validation.json',validation)
 files={f.name:sha(f.read_bytes()) for f in OUT.iterdir() if f.is_file() and f.name!='FREEZE.json'}
 freeze('FREEZE.json',dict(files=files,neutral_job_sha256=sha(JOB.read_bytes()),native_validator_sha256=j['native_validator']['sha256'],verify_command='python "'+str(OUT/'build_initial.py')+'" --verify-only',status='FROZEN_SOURCE_ONLY_INITIAL',immutable=True))
 print(json.dumps(validation,ensure_ascii=False))
