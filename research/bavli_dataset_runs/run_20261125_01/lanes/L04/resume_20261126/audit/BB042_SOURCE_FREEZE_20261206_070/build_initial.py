import json, hashlib, datetime
from pathlib import Path
O=Path(__file__).resolve().parent
N=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261203_060/NEUTRAL_JOB.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def save(name,x):
 p=O/name; b=enc(x)
 if p.exists(): assert p.read_bytes()==b, 'immutable conflict '+name
 else: p.write_bytes(b)
 return sha(b)
n=json.loads(N.read_bytes()); assert sha(N.read_bytes())=='09b62c152f40e7d40e349112e8f2514e874efcf326ee1e3e6e675fbbaabc7258'
for d in [n['source'],n['original_source_schema'],n['native_validator']]+n['common_documents']: assert sha(Path(d['path']).read_bytes())==d['sha256']
src=json.loads(Path(n['source']['path']).read_bytes()); segs={}
for m in n['source_coordinate_manifest']:
 i,j=m['source_index']; t=src['text'][i][j]; assert sha(t.encode())==m['text_sha256']; segs[m['ref'].split(' ')[-1]]=dict(m,text=t)
i,j=28,15;t=src['text'][i][j];segs['15a:16']=dict(id='seg_'+sha(f'Bava Batra|Wikisource Talmud Bavli|{i}|{j}'.encode())[:20],ref='Bava Batra 15a:16',source_index=[i,j],text=t,text_sha256=sha(t.encode()))
R=[]; units={}
def ev(ref,q=None):
 s=segs[ref]; t=s['text']; q=t if q is None else q; a=t.index(q)
 return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def rec(id,layer,e,c,links=(),unc=(),origin='source_paraphrase'):
 r=dict(id=id,layer=layer,evidence=e,content=c,origin=origin,uncertainty=list(unc),links=list(links));R.append(r);return id
def unit(key,ref,q,prop=None,holder='anonymous dialectical voice',role='assertion',mode='asserted',conditions=(),question=None,unc=(),chain=(),attrrole=None):
 e=[ev(ref,q)];uid=rec(key+'.u','utterances',e,dict(textual_voice=holder,discourse_role=role,composition='atomic'),unc=unc);ids=[uid]
 ar=attrrole or ('anonymous' if holder.startswith('anonymous') else 'speaker')
 rec(key+'.a','attributions',e,dict(surface=holder,role=ar,candidates=[] if ar=='anonymous' else [holder],scope=uid,transmission_chain=list(chain)),[uid],unc)
 if question:
  qid=rec(key+'.q','questions',e,dict(formulation=question,question_origin='explicit',conditions=list(conditions),answer_set_status='partial'),[uid],unc);ids.append(qid)
 else: qid=None
 if prop:
  cid=rec(key+'.c','claims',e,dict(proposition=prop,conditions=list(conditions),scope=ref,assertion_mode=mode),[uid],unc);ids.append(cid)
  rec(key+'.p','positions',e,dict(holder_candidates=[] if ar=='anonymous' else [holder],claim_id=cid,question_id=qid,conditions=list(conditions),local_status=mode+'; local textual assertion, not a later halakhic ruling'),[cid]+([qid] if qid else []),unc)
 units[key]=dict(ref=ref,e=e,ids=ids,q=qid,c=key+'.c' if prop else None,u=uid)
 return key
def edge(key,a,b,rel,ref=None,q=None,explicit='source_explicit'):
 aa=units[a];bb=units[b];aid=aa['c'] or aa['q'] or aa['u'];bid=bb['q'] or bb['c'] or bb['u']
 return rec(key,'edges',[ev(ref,q)] if ref else aa['e'],dict(source_id=aid,target_id=bid,relation=rel,explicitness=explicit),[aid,bid])
groups=[('prophetic_order',['14b:8','14b:9','14b:10'],'Order of Prophets and chronological objections'),('writings_order',['14b:11'],'Order of Writings; Job and Ruth'),('authorship',['14b:12']+['15a:'+str(x) for x in range(1,11)],'Authorship catalogue and its qualifications'),('job_date',['15a:'+str(x) for x in range(11,15)],'Job in the age of Moses and spies; lexical alternatives'),('job_existence',['15a:15','15a:16'],'Job as historical person or parable')]
for key,refs,title in groups:rec('s.'+key,'structure',[ev(r) for r in refs],dict(title=title,primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
unit('order.prophets','14b:8','תנו רבנן סדרן של נביאים יהושע ושופטים שמואל ומלכים ירמיה ויחזקאל ישעיה ושנים עשר','The stated order of prophetic books is Joshua, Judges, Samuel, Kings, Jeremiah, Ezekiel, Isaiah, Twelve.','תנו רבנן',attrrole='collective')
unit('hosea.early','14b:8',"מכדי הושע קדים דכתיב (הושע א, ב) תחלת דבר ה' בהושע",'Hosea precedes the relevant contemporaries; the cited opening supplies the chronological premise.',role='chronological premise')
unit('hosea.firstq','14b:8','וכי עם הושע דבר תחלה והלא ממשה ועד הושע כמה נביאים היו','Many prophets lived between Moses and Hosea; Hosea was not the first prophet overall.',role='rhetorical objection',question='Did divine speech begin with Hosea, despite the prophets from Moses onward?')
unit('hosea.johanan','14b:8','וא"ר יוחנן שהיה תחלה לארבעה נביאים שנתנבאו באותו הפרק ואלו הן הושע וישעיה עמוס ומיכה','Hosea was first among the four contemporaries Hosea, Isaiah, Amos and Micah.','רבי יוחנן',role='reported explanation')
unit('hosea.orderq','14b:8','וליקדמיה להושע ברישא',role='ordering objection',question='Why not place Hosea first?')
unit('hosea.group','14b:9','כיון דכתיב נבואתיה גבי חגי זכריה ומלאכי וחגי זכריה ומלאכי סוף נביאים הוו חשיב ליה בהדייהו','Hosea is grouped with Haggai, Zechariah and Malachi because his prophecy is written with theirs and they were the last prophets.',role='answer',conditions=['Hosea included in the Twelve'])
unit('hosea.separateq','14b:9','וליכתביה לחודיה וליקדמיה',role='counterproposal',question='Why not write Hosea separately and place it first?')
unit('hosea.loss','14b:9','איידי דזוטר מירכס','A separate small book of Hosea could be lost.',role='answer',conditions=['If Hosea were a separate small book'])
unit('isaiah.q','14b:10','מכדי ישעיה קדים מירמיה ויחזקאל ליקדמיה לישעיה ברישא','Isaiah chronologically precedes Jeremiah and Ezekiel.',role='ordering objection',question='Why not place Isaiah before Jeremiah and Ezekiel?')
for key,q,p in [('kings','דמלכים סופיה חורבנא','Kings ends in destruction.'),('jeremiah','וירמיה כוליה חורבנא','Jeremiah is characterized here as entirely destruction.'),('ezekiel_start','ויחזקאל רישיה חורבנא','Ezekiel begins in destruction.'),('ezekiel_end','וסיפיה נחמתא','Ezekiel ends in consolation.'),('isaiah','וישעיה כוליה נחמתא','Isaiah is characterized here as entirely consolation.')]:unit('order.reason.'+key,'14b:10',q,p,role='ordering rationale')
unit('order.sequence','14b:10','סמכינן חורבנא לחורבנא ונחמתא לנחמתא','Destruction is placed beside destruction and consolation beside consolation.',role='answer')
unit('order.writings','14b:11','סידרן של כתובים רות וספר תהלים ואיוב ומשלי קהלת שיר השירים וקינות דניאל ומגילת אסתר עזרא ודברי הימים','The stated Writings order is Ruth, Psalms, Job, Proverbs, Ecclesiastes, Song of Songs, Lamentations, Daniel, Esther, Ezra, Chronicles.','anonymous received catalogue',role='catalogue')
unit('job.orderq','14b:11','ולמאן דאמר איוב בימי משה היה ליקדמיה לאיוב ברישא',role='conditional objection',conditions=['According to the view Job lived in the days of Moses'],question='On the Mosaic dating, why not put Job first?')
unit('misfortune.start','14b:11','אתחולי בפורענותא לא מתחלינן','The collection is not begun with misfortune.',role='answer')
unit('ruth.q','14b:11','רות נמי פורענות היא','Ruth also contains misfortune.',role='objection',question='Does not Ruth also involve misfortune?')
unit('ruth.end','14b:11','פורענות דאית ליה אחרית','Ruth is misfortune with a favorable outcome.',role='distinction')
unit('ruth.name','14b:11','דאמר רבי יוחנן למה נקרא שמה רות שיצא ממנה דוד שריוהו להקב"ה בשירות ותושבחות','Ruth is so named because David descended from her and saturated God with songs and praises.','רבי יוחנן',role='name exposition',question='Why was she named Ruth?')
unit('authors.q','14b:12','ומי כתבן',role='catalogue question',question='Who wrote these books?')
authors=[('moses','14b:12','משה כתב ספרו ופרשת בלעם ואיוב','משה',['his book (Torah)','the Balaam section','Job']),('joshua','14b:12','יהושע כתב ספרו ושמונה פסוקים שבתורה','יהושע',['his book (Joshua)','eight verses in the Torah']),('samuel','14b:12','שמואל כתב ספרו ושופטים ורות','שמואל (biblical Samuel)',['his book (Samuel)','Judges','Ruth']),('jeremiah','15a:2','ירמיה כתב ספרו וספר מלכים וקינות','ירמיה',['his book (Jeremiah)','Kings','Lamentations']),('hezekiah','15a:2','חזקיה וסיעתו כתבו (ימש"ק סימן) ישעיה משלי שיר השירים וקהלת','חזקיה וסיעתו',['Isaiah','Proverbs','Song of Songs','Ecclesiastes']),('assembly','15a:2','אנשי כנסת הגדולה כתבו (קנד"ג סימן) יחזקאל ושנים עשר דניאל ומגילת אסתר','אנשי כנסת הגדולה',['Ezekiel','Twelve','Daniel','Esther']),('ezra','15a:2','עזרא כתב ספרו ויחס של דברי הימים עד לו','עזרא',['his book (Ezra)','the genealogy of Chronicles down to himself'])]
for key,ref,q,author,books in authors:
 for i,book in enumerate(books):unit('author.'+key+str(i),ref,q,author+' wrote '+book+'.','anonymous received catalogue',role='authorship statement',unc=['Wrote follows כתב/כתבו; modern distinctions between composition, compilation and editing are not resolved here.'])
unit('david.ten','14b:12','דוד כתב ספר תהלים על ידי עשרה זקנים','David wrote Psalms through ten elders.','anonymous received catalogue',role='authorship statement')
for key,q,who in [('adam','ע"י אדם הראשון','Adam'),('melchizedek','על ידי מלכי צדק','Melchizedek'),('abraham','ועל ידי אברהם','Abraham'),('moses','וע"י משה','Moses'),('heman','ועל ידי הימן','Heman'),('jeduthun','וע"י ידותון','Jeduthun'),('asaph','ועל ידי אסף','Asaph')]:unit('david.through.'+key,'14b:12',q,'The Psalms catalogue includes '+who+' among those through whom David wrote.','anonymous received catalogue',role='catalogue item')
unit('david.korah','15a:1','ועל ידי שלשה בני קרח','The catalogue adds three sons of Korah among those through whom David wrote Psalms.','anonymous received catalogue',role='continued catalogue item',unc=['Names of the three sons are not supplied in this occurrence.'])
unit('ezra.rav','15a:3','דאמר רב יהודה אמר רב לא עלה עזרא מבבל עד שיחס עצמו ועלה','Ezra did not ascend from Babylonia until he had traced his own genealogy.','רב',role='reported teaching',chain=['רב יהודה','רב'],conditions=['Before Ezra ascended from Babylonia'])
rec('ezra.transmitter','attributions',[ev('15a:3','רב יהודה אמר רב')],dict(surface='רב יהודה',role='transmitter',candidates=['רב יהודה'],scope='ezra.rav.u',transmission_chain=['רב יהודה','רב']),['ezra.rav.u'])
unit('ezra.completeq','15a:3','ומאן אסקיה',role='completion question',question='Who completed it after Ezra’s genealogical contribution?')
unit('ezra.nehemiah','15a:3','נחמיה בן חכליה','Nehemiah son of Hacaliah completed the work under discussion.',role='answer',unc=['The immediate antecedent is the Chronicles genealogical account; no broader modern authorship conclusion is asserted.'])
unit('eight.reprise','15a:4','אמר מר יהושע כתב ספרו ושמונה פסוקים שבתורה','The catalogue states that Joshua wrote his book and eight Torah verses.','anonymous citing voice',role='reprise')
unit('eight.compat','15a:4','תניא כמאן דאמר שמונה פסוקים שבתורה יהושע כתבן','The catalogue agrees with the view that Joshua wrote eight Torah verses.',role='alignment')
unit('eight.deathq','15a:4',"דתניא (דברים לד, ה) וימת שם משה עבד ה' אפשר משה (מת) וכתב וימת שם משה",role='rhetorical objection',holder='ר"י / ר\' נחמיה (alternative transmission)',question='Could Moses have died and written “Moses died there”?',unc=['The source explicitly gives alternative attribution ר"י ואמרי לה ר\' נחמיה; ר"י is preserved unexpanded.'])
unit('eight.before','15a:4','אלא עד כאן כתב משה','Until this point Moses wrote.','ר"י / ר\' נחמיה (alternative transmission)',conditions=['Before the final eight verses'],unc=['Alternative attribution, not two independently maintained opinions.'])
unit('eight.after','15a:4','מכאן ואילך כתב יהושע דברי ר"י ואמרי לה ר\' נחמיה','From this point onward Joshua wrote.','ר"י / ר\' נחמיה (alternative transmission)',conditions=['The final eight verses'],unc=['ר"י remains unexpanded; alternative transmission explicitly names ר\' נחמיה.'])
unit('shimon.q','15a:5','אמר לו ר"ש אפשר ס"ת חסר אות אחת וכתיב (דברים לא, כו) לקוח את ספר התורה הזה',role='objection',holder='ר"ש',question='Could the Torah scroll have lacked even one letter when “take this Torah scroll” was said?')
unit('shimon.before','15a:5','אלא עד כאן הקב"ה אומר ומשה אומר וכותב','Until this point God dictated and Moses repeated and wrote.','ר"ש',conditions=['Before the final eight verses'])
unit('shimon.after','15a:5','מכאן ואילך הקב"ה אומר ומשה כותב בדמע','From this point God dictated and Moses wrote בדמע.','ר"ש',conditions=['The final eight verses'],unc=['בדמע retained literally; no interpretive gloss or ruling on the manner of writing added.'])
unit('baruch.analogy','15a:5','כמו שנאמר להלן (ירמיהו לו, יח) ויאמר להם ברוך מפיו יקרא אלי את כל הדברים האלה ואני כותב על הספר בדיו','The cited Baruch account presents oral dictation and writing in ink as an analogy.','ר"ש',role='scriptural analogy')
unit('reading.rav','15a:6','דא"ר יהושע בר אבא אמר רב גידל אמר רב שמונה פסוקים שבתורה יחיד קורא אותן','The final eight Torah verses are read by a single reader (יחיד קורא אותן).','רב',role='transmitted reading rule',chain=['רבי יהושע בר אבא','רב גידל','רב'],conditions=['The final eight verses'],unc=['יחיד קורא אותן retained without deciding later practical interpretations.'])
for person in ['רבי יהושע בר אבא','רב גידל']:rec('reading.transmitter.'+('j' if person.startswith('רבי') else 'g'),'attributions',[ev('15a:6','דא"ר יהושע בר אבא אמר רב גידל אמר רב')],dict(surface=person,role='transmitter',candidates=[person],scope='reading.rav.u',transmission_chain=['רבי יהושע בר אבא','רב גידל','רב']),['reading.rav.u'])
unit('reading.q','15a:6','כמאן אזלא הא',role='alignment question',question='With which opinion does the following reading rule agree?')
unit('reading.only','15a:6','לימא (ר"י היא) ודלא כר"ש','The proposed inference aligns the rule exclusively with ר"י and against ר"ש.',role='proposed inference',mode='rejected',question='Must the rule follow ר"י rather than ר"ש?')
unit('reading.both','15a:6','אפילו תימא ר"ש הואיל ואשתנו אשתנו','The rule can agree even with ר"ש: since the verses differ in writing, they differ in reading.',role='compatibility answer',conditions=['Even accepting ר"ש’s account of Moses writing the final verses'])
unit('joshua.reprise','15a:7','יהושע כתב ספרו','Joshua wrote his book.','anonymous citing voice',role='reprise')
unit('joshua.deathq','15a:7',"והכתיב (יהושע כד, כט) וימת יהושע בן נון עבד ה'",role='objection',question='How could Joshua write the report of his own death?')
unit('eleazar.complete','15a:7','דאסקיה אלעזר','Eleazar completed the Joshua narrative after Joshua.',role='answer')
unit('eleazar.deathq','15a:7','והכתיב (יהושע כד, לג) ואלעזר בן אהרן מת',role='objection',question='How could Eleazar complete a narrative reporting his own death?')
unit('phinehas.complete','15a:7','דאסקיה פנחס','Phinehas completed the subsequent ending.',role='answer')
unit('samuel.reprise','15a:8','שמואל כתב ספרו','Samuel wrote his book.','anonymous citing voice',role='reprise')
unit('samuel.deathq','15a:8','והכתיב (שמואל א כח, ג) ושמואל מת',role='objection',question='How could Samuel write the notice of his own death?')
unit('samuel.complete','15a:8','דאסקיה גד החוזה ונתן הנביא','Gad the seer and Nathan the prophet completed it.',role='answer')
unit('david.reprise','15a:9','דוד כתב ספר תהלים על ידי עשרה זקנים','David wrote Psalms through ten elders.','anonymous citing voice',role='reprise')
unit('ethan.q','15a:9','וליחשוב נמי איתן האזרחי',role='omission objection',question='Why not also count Ethan the Ezrahite?')
unit('ethan.rav','15a:9','אמר רב איתן האזרחי זה הוא אברהם','Ethan the Ezrahite is Abraham.','רב',role='identity teaching')
unit('ethan.proof','15a:9',"כתיב הכא (תהלים פט, א) איתן האזרחי וכתיב התם (ישעיהו מא, ב) מי העיר ממזרח צדק [וגו']",'The comparison האזרחי / ממזרח supports identifying Ethan with Abraham.','anonymous proof exposition',role='lexical support')
unit('heman.q','15a:10','קא חשיב משה וקא חשיב הימן',role='double-count objection',question='Why count both Moses and Heman?')
unit('heman.rav','15a:10','והאמר רב הימן זה משה','Rav identifies Heman with Moses.','רב',role='cited identity teaching',unc=['The response distinguishes two Hemans; it does not simply retract Rav’s identification.'])
unit('heman.proof','15a:10','כתיב הכא הימן וכתיב התם (במדבר יב, ז) בכל ביתי נאמן הוא','The Heman/Moses identification uses הימן / נאמן.',role='lexical support')
unit('heman.two','15a:10','תרי הימן הוו','There were two Hemans, resolving the apparent double counting.',role='distinction')
unit('moses.job.reprise','15a:11','משה כתב ספרו ופרשת בלעם ואיוב','The catalogue assigns his book, the Balaam section and Job to Moses.','anonymous citing voice',role='reprise')
unit('levi.date','15a:11','מסייעא ליה לר\' לוי בר לחמא דא"ר לוי בר לחמא איוב בימי משה היה','Job lived in Moses’s days.','רבי לוי בר לחמא',role='reported dating')
unit('levi.proof','15a:11','כתיב הכא (איוב יט, כג) מי יתן אפוא ויכתבון מלי וכתיב התם (שמות לג, טז) ובמה יודע אפוא','The shared אפוא is offered as support for Job’s Mosaic dating.',role='lexical support',unc=['The following objections show that this word alone is not unique to Moses.'])
for key,q,who in [('isaac','ואימא בימי יצחק דכתיב (בראשית כז, לג) מי אפוא הוא הצד ציד','Isaac'),('jacob','ואימא בימי יעקב דכתיב (בראשית מג, יא) אם כן אפוא זאת עשו','Jacob'),('joseph','ואימא בימי יוסף דכתיב (בראשית לז, טז) איפה הם רועים','Joseph')]:unit('job.alt.'+key,'15a:12',q,'The lexical method could instead place Job in '+who+'’s time.',role='alternative challenge',mode='rejected',question='Why not date Job to '+who+' on the cited wording?',unc=['An anonymous dialectical proposal, not an attributed maintained historical position.'])
unit('job.lawgiver','15a:13','לא ס"ד דכתיב (איוב יט, כג) מי יתן בספר ויוחקו ומשה הוא דאיקרי מחוקק דכתיב (דברים לג, כא) וירא ראשית לו כי שם חלקת מחוקק ספון','The alternatives are rejected: ויוחקו in Job is linked with Moses being called מחוקק.',role='rejection and support')
unit('rava.date','15a:14','רבא אמר איוב בימי מרגלים היה','Job lived in the days of the spies.','רבא',role='dating')
unit('rava.lexical','15a:14','כתיב הכא (איוב א, א) איש היה בארץ עוץ איוב שמו וכתיב התם (במדבר יג, כ) היש בה עץ','עוץ in Job is compared with עץ in the spies narrative.',role='lexical support')
unit('rava.q','15a:14','מי דמי הכא עוץ התם עץ','The words differ: עוץ here and עץ there.',role='objection',question='Are עוץ and עץ sufficiently alike?')
unit('rava.age','15a:14','הכי קאמר להו משה לישראל ישנו לאותו אדם ששנותיו ארוכות כעץ','Moses’s question is interpreted as asking whether the man whose years are long like a tree is present.',role='interpretive answer')
unit('rava.protection','15a:14','ומגין על דורו כעץ','The tree comparison also describes the man protecting his generation.',role='interpretive answer')
unit('job.scene','15a:15','יתיב ההוא מרבנן קמיה דר\' שמואל בר נחמני ויתיב וקאמר','An unnamed rabbinic scholar sat before Rabbi Samuel bar Nahmani and spoke.','anonymous narrator',role='narrative scene')
unit('job.parable','15a:15','איוב לא היה ולא נברא אלא משל היה','Job did not exist; he was only a parable.','ההוא מרבנן (unnamed scholar)',role='historicity thesis',mode='challenged')
unit('job.reply','15a:15','אמר ליה עליך אמר קרא איש היה בארץ עוץ איוב שמו','The reply invokes the verse presenting a man in Uz named Job against the parable thesis.','רבי שמואל בר נחמני',role='scriptural objection',unc=['אמר ליה is resolved from the immediately preceding interlocutor scene, not an explicit repeated name.'])
unit('parable.analogy','15a:16','אלא מעתה (שמואל ב יב, ג) ולרש אין כל כי אם כבשה אחת קטנה אשר קנה ויחיה וגו\' מי הוה אלא משל בעלמא הכא נמי משל בעלמא','Nathan’s poor man and ewe were a parable; analogous narrative form could also describe Job as a parable.','anonymous dialectical voice',role='counterexample',mode='challenged',question='Was the poor man with one ewe historical, or merely a parable?',unc=['The continuation does not repeat the speaker’s name; the argument continues the unnamed scholar’s side without certain named attribution.'])
unit('parable.nameq','15a:16','א"כ שמו ושם עירו למה',role='final objection',question='If Job is only a parable, why specify his name and city?',unc=['The last local objection is unanswered here; no formal universal הכרעה is added.'])
# Relations are deliberately manually specified, not inferred from name proximity.
for key,a,b,rel in [
('e.hosea.first','hosea.johanan','hosea.firstq','answer'),('e.hosea.group','hosea.group','hosea.orderq','answer'),('e.hosea.loss','hosea.loss','hosea.separateq','answer'),('e.isaiah.order','order.sequence','isaiah.q','answer'),('e.job.order','misfortune.start','job.orderq','answer'),('e.ruth.objection','ruth.q','misfortune.start','objection'),('e.ruth.answer','ruth.end','ruth.q','answer'),('e.ruth.support','ruth.name','ruth.end','support'),('e.ezra.support','author.ezra1','ezra.rav','support'),('e.ezra.answer','ezra.nehemiah','ezra.completeq','answer'),('e.eight.compat','eight.after','eight.compat','support'),('e.eight.answer','eight.after','eight.deathq','answer'),('e.shimon.objection','shimon.q','eight.after','objection'),('e.shimon.answer','shimon.after','shimon.q','answer'),('e.baruch.analogy','baruch.analogy','shimon.after','analogy'),('e.reading.only','reading.only','reading.q','answer'),('e.reading.compat','reading.both','reading.only','correction'),('e.reading.answer','reading.both','reading.q','answer'),('e.joshua.objection','joshua.deathq','joshua.reprise','objection'),('e.eleazar.answer','eleazar.complete','joshua.deathq','answer'),('e.eleazar.objection','eleazar.deathq','eleazar.complete','objection'),('e.phinehas.answer','phinehas.complete','eleazar.deathq','answer'),('e.samuel.objection','samuel.deathq','samuel.reprise','objection'),('e.samuel.answer','samuel.complete','samuel.deathq','answer'),('e.ethan.answer','ethan.rav','ethan.q','answer'),('e.ethan.support','ethan.proof','ethan.rav','support'),('e.heman.support','heman.proof','heman.rav','support'),('e.heman.answer','heman.two','heman.q','answer'),('e.levi.catalogue','moses.job.reprise','levi.date','support'),('e.levi.support','levi.proof','levi.date','support'),('e.lawgiver.support','job.lawgiver','levi.date','support'),('e.rava.support','rava.lexical','rava.date','support'),('e.rava.objection','rava.q','rava.lexical','objection'),('e.rava.answer','rava.age','rava.q','answer'),('e.job.objection','job.reply','job.parable','objection'),('e.parable.counter','parable.analogy','job.reply','objection'),('e.parable.last','parable.nameq','parable.analogy','objection')]:edge(key,a,b,rel)
for key in ['isaac','jacob','joseph']:
 edge('e.alt.'+key,'job.alt.'+key,'levi.proof','objection');edge('e.reject.'+key,'job.lawgiver','job.alt.'+key,'answer')
for key in ['kings','jeremiah','ezekiel_start','ezekiel_end','isaiah']:edge('e.order.reason.'+key,'order.reason.'+key,'order.sequence','support')
for key,ref,q,author,books in authors:
 for i in range(len(books)):edge('e.author.answer.'+key+str(i),'author.'+key+str(i),'authors.q','answer',explicit='editorial_reconstruction')
edge('e.david.answer','david.ten','authors.q','answer',explicit='editorial_reconstruction')
edge('e.korah.cont','david.korah','david.ten','qualification')
# Native coverage: core and fully reviewed context remain explicitly distinguished externally.
observations={
'14b:8':'Prophetic order, Hosea chronology, Rabbi Johanan’s four contemporaries, and the ordering challenge were reread; the biblical Samuel in the list is not the amora Samuel.',
'14b:9':'Grouping with the final prophets and risk of losing a separate short book answer two distinct proposals; no named speaker appears.',
'14b:10':'Five thematic premises support destruction/consolation ordering, with the chronological question retained; no named speaker is supplied.',
'14b:11':'Writings order, conditional Mosaic-Job question, misfortune objection and Ruth’s favorable outcome plus Rabbi Johanan’s name exposition were reread.',
'14b:12':'Authorship question and catalogue are retained per authored work; David’s ten elders continue into 15a:1. The named authors are subjects, not speakers.',
'15a:1':'This short segment supplies only the three sons of Korah, completing the ten-elder list; it contains no fresh interrogative, objection, or named speaking event.',
'15a:2':'Authorship catalogue continues with Jeremiah, Hezekiah’s group, Great Assembly and Ezra; mnemonic labels are retained in evidence. There is no fresh question.',
'15a:3':'Support for Rav, Rav Judah’s transmission, genealogy-before-ascent condition, and Nehemiah completion answer are retained.',
'15a:4':'Catalogue reprise and the Joshua-ending view are distinguished; alternative ר"י / ר\' נחמיה attribution remains unresolved as transmitted.',
'15a:5':'ר"ש objects from scroll completeness, distinguishes before/after dictation, and cites Baruch; בדמע is not silently interpreted.',
'15a:6':'The full chain Rabbi Joshua bar Abba → Rav Giddel → Rav is retained; exclusive alignment with ר"י is rejected by compatibility even with ר"ש.',
'15a:7':'Joshua and Eleazar death notices yield successive completion answers Eleazar and Phinehas; neither completion erases the initial author.',
'15a:8':'Biblical Samuel’s death question is answered by Gad and Nathan; no amora Rav/Samuel dispute is present.',
'15a:9':'Ethan omission objection receives Rav’s Abraham identification with lexical proof; repeated David catalogue retained.',
'15a:10':'Heman/Moses double-count question, Rav’s identification, proof and two-Hemans distinction retained without falsely retracting Rav.',
'15a:11':'Mosaic authorship supports Rabbi Levi bar Hama; shared אפוא proof remains qualified by the next segment’s objections.',
'15a:12':'Three separately retained anonymous lexical alternatives (Isaac, Jacob, Joseph) are proposals, not maintained attributed dates; 15a:13 rejects them.',
'15a:13':'ויוחקו / מחוקק supplies the source’s reply to three alternatives and support for Moses; no new question occurs.',
'15a:14':'Rava’s spies date, עוץ/עץ mismatch and tree interpretation (longevity plus protection) retained; no invented dispute with a Mosaic date.',
'15a:15':'Narrative seating scene, unnamed scholar’s parable thesis and Rabbi Samuel bar Nahmani’s inferred reply scope retained. Context 15a:16 prevents premature closure.',
'15a:16':'Context only: poor-man/ewe counterexample and unanswered name/city challenge complete this local exchange; subsequent dating discussion is outside reviewed scope.'}
C=[]
for ref,s in segs.items():
 for layer in n['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==s['id'] for e in r['evidence'])]
  if layer=='reconciliation':ids=[]
  rationale=observations[ref]+' '
  if layer=='reconciliation':rationale+='Source-based omission reread checked literal clauses against every layer, including anonymous/narrative and continuing material; no additional omission identified in initial pass. This is a reconciliation audit cell, not a semantic-record layer.'
  elif ids:rationale+=f'{layer}: source-anchored records listed; each evidence span checked against original Unicode text.'
  else:rationale+=f'{layer}: zero after reread; '
  if not ids and layer=='questions':rationale+='This segment states or continues an answer/catalogue and supplies no separate explicit question; inherited question links are represented by edges rather than inventing an interrogative.'
  elif not ids and layer=='edges':rationale+='No additional local argumentative relation is asserted within this fragment; catalogue content and inherited scope remain represented by its utterance/claim and the surrounding structure.'
  C.append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Bava Batra',owner='independent_source_only_bb042',epoch=1,source_sha256=n['source']['sha256'],schema_sha256=n['common_documents'][1]['sha256'],protocol_sha256=n['common_documents'][0]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/bb042_source_reader',model_id=None),records=R,coverage=C,open_tails=[])
save('initial.native.json',p)
save('source_scope.json',dict(core_refs=n['core_refs'],core_cells=160,context_fully_reviewed=['Bava Batra 15a:16'],context_cells=8,incidental_display=['Bava Batra 14b:6','Bava Batra 14b:7','Bava Batra 15a:17','Bava Batra 15b:1','Bava Batra 15b:2'],segments=list(segs.values()),edition=dict(title=src['title'],versionTitle=src['versionTitle'],language=src['language']),source_sha256=n['source']['sha256']))
save('initial.freeze.json',dict(initial_sha256=sha((O/'initial.native.json').read_bytes()),source_scope_sha256=sha((O/'source_scope.json').read_bytes()),frozen_plan_sha256=sha((O/'frozen_plan.json').read_bytes()),statement='Initial independent reading frozen before self-audit and before any producer exposure.',records=len(R),core_cells=160,context_cells=8))
print(json.dumps(dict(initial_sha256=sha((O/'initial.native.json').read_bytes()),records=len(R),coverage=len(C)),indent=2))
