"""BB042 source-authored detached candidate. No canonical writes."""
from helper_042 import *
structure('prophets',['14b:8','14b:9','14b:10'],'Order of prophetic books and chronological objections')
structure('writings',['14b:11'],'Writings order and Ruth’s hopeful outcome')
structure('authorship',['14b:12','15a:1','15a:2','15a:3'],'Authorship inventory, psalm contributors and Ezra genealogy')
structure('lastverses',['15a:4','15a:5','15a:6'],'Last eight Torah verses: authorship dispute and reading rule')
structure('completion',['15a:7','15a:8'],'Completion of Joshua and Samuel after their deaths')
structure('psalmnames',['15a:9','15a:10'],'Ethan and Heman identities in psalm contributor list')
structure('jobdate',['15a:11','15a:12','15a:13','15a:14'],'Moses-era Job and spies-era explanation; chronology continues beyond local arguments','open_right')
structure('jobparable',['15a:15'],'Job as parable: dialogue continues through15a:16','open_right')
order=c('prophet_order','14b:8','סדרן של נביאים יהושע ושופטים שמואל ומלכים ירמיה ויחזקאל ישעיה ושנים עשר','Prophets are ordered Joshua, Judges, Samuel, Kings, Jeremiah, Ezekiel, Isaiah, and the Twelve.',scope='Anonymous baraita book ordering, not chronology of all prophets',composite=True)
first=c('hosea_prior','14b:8','מכדי הושע קדים','Hosea is earlier than the prophets with whom he is grouped.',scope='Anonymous premise, explicated by Rabbi Yohanan’s four-contemporary reading')
v=c('hosea_verse','14b:8',"תחלת דבר ה' בהושע",'Hosea1:2 speaks of the beginning of the Lord’s speech through Hosea.',scope='Scriptural lemma, not a universal chronological conclusion')
hq=q('hosea_firstq','14b:8','וכי עם הושע דבר תחלה','Did God first speak with Hosea?')
prior=c('earlier_prophets','14b:8','והלא ממשה ועד הושע כמה נביאים היו','There were many prophets between Moses and Hosea.',scope='Anonymous objection to universal reading of תחלת')
ry=c('hosea_four','14b:8','שהיה תחלה לארבעה נביאים שנתנבאו באותו הפרק ואלו הן הושע וישעיה עמוס ומיכה','Hosea was first among four contemporaneous prophets: Hosea, Isaiah, Amos and Micah.','רבי יוחנן','ר יוחנן',[ev('14b:8','וא"ר יוחנן')],conditions=['comparison limited to these four contemporaries'],question=hq,composite=True)
oq=q('hosea_orderq','14b:8','וליקדמיה להושע ברישא','Why not put Hosea first?')
e('prior_objection',prior,hq,'objection','14b:8','והלא ממשה ועד הושע כמה נביאים היו')
e('four_answer',ry,hq,'answer','14b:8','שהיה תחלה לארבעה נביאים שנתנבאו באותו הפרק')
e('lemma_prompt',v,hq,'quotation','14b:8',editorial=True)
e('four_support',ry,first,'support','14b:8',editorial=True)
e('hosea_order_objection',oq,order,'objection','14b:8','וליקדמיה להושע ברישא')
bundle=c('hosea_bundle','14b:9','כיון דכתיב נבואתיה גבי חגי זכריה ומלאכי וחגי זכריה ומלאכי סוף נביאים הוו חשיב ליה בהדייהו','Hosea is counted with Haggai, Zechariah and Malachi, the last prophets, because his prophecy is written with theirs.',conditions=['Hosea belongs to the Twelve collection'],question=oq,composite=True)
separate=q('hosea_separate','14b:9','וליכתביה לחודיה וליקדמיה','Why not write Hosea separately and put him first?')
loss=c('short_loss','14b:9','איידי דזוטר מירכס','Because it is short, a separate Hosea scroll could be lost.',conditions=['if copied separately'],question=separate)
e('bundle_answer',bundle,oq,'answer','14b:9','כיון דכתיב נבואתיה גבי חגי זכריה ומלאכי וחגי זכריה ומלאכי סוף נביאים הוו חשיב ליה בהדייהו')
e('separate_challenge',separate,bundle,'objection','14b:9','וליכתביה לחודיה וליקדמיה');e('loss_answer',loss,separate,'answer','14b:9','איידי דזוטר מירכס')
isaq=q('isaiah_orderq','14b:10','מכדי ישעיה קדים מירמיה ויחזקאל ליקדמיה לישעיה ברישא','Since Isaiah precedes Jeremiah and Ezekiel, why not place Isaiah first?')
isa_before=c('isaiah_earlier','14b:10','מכדי ישעיה קדים מירמיה ויחזקאל','Isaiah is earlier than Jeremiah and Ezekiel.',scope='Chronological premise of ordering objection')
ks=c('kings_end','14b:10','מלכים סופיה חורבנא','Kings ends in destruction.')
jr=c('jeremiah_destruction','14b:10','וירמיה כוליה חורבנא','Jeremiah is characterized here as entirely destruction.',scope='Thematic characterization for sequence; not denial of every consolation verse')
ez=c('ezekiel_arc','14b:10','ויחזקאל רישיה חורבנא וסיפיה נחמתא','Ezekiel begins with destruction and ends with consolation.',composite=True)
isa=c('isaiah_consolation','14b:10','וישעיה כוליה נחמתא','Isaiah is characterized here as entirely consolation.',scope='Thematic ordering characterization')
seq=c('theme_sequence','14b:10','סמכינן חורבנא לחורבנא ונחמתא לנחמתא','The ordering places destruction beside destruction and consolation beside consolation.',question=isaq,composite=True)
e('isa_objection',isaq,order,'objection','14b:10');e('theme_answer',seq,isaq,'answer','14b:10','סמכינן חורבנא לחורבנא ונחמתא לנחמתא')
for k,z in [('kings',ks),('jer',jr),('ez',ez),('isa',isa)]:e(k+'_theme_support',z,seq,'support','14b:10',editorial=True)
wo=c('writings_order','14b:11','סידרן של כתובים רות וספר תהלים ואיוב ומשלי קהלת שיר השירים וקינות דניאל ומגילת אסתר עזרא ודברי הימים','Writings order: Ruth, Psalms, Job, Proverbs, Ecclesiastes, Song of Songs, Lamentations, Daniel, Esther, Ezra, Chronicles.',scope='Anonymous ordered inventory',composite=True)
jq=q('job_firstq','14b:11','ולמאן דאמר איוב בימי משה היה ליקדמיה לאיוב ברישא','For the view that Job lived in Moses’ time, why not place Job first?',conditions=['the Moses-era Job opinion'])
no=c('no_calamity_open','14b:11','אתחולי בפורענותא לא מתחלינן','The collection is not begun with calamity.',question=jq)
rq=q('ruth_calamityq','14b:11','רות נמי פורענות היא','Is Ruth not also calamity?')
hope=c('ruth_outcome','14b:11','פורענות דאית ליה אחרית','Ruth’s calamity has a subsequent favorable outcome.',scope='Favorable force of אחרית is supported by following David explanation',question=rq)
nameq=q('ruth_nameq','14b:11','למה נקרא שמה רות','Why was she called Ruth?','רבי יוחנן','רבי יוחנן',[ev('14b:11','דאמר רבי יוחנן')])
david=c('ruth_david','14b:11','שיצא ממנה דוד שריוהו להקב"ה בשירות ותושבחות','David descended from Ruth and satiated the Holy One with songs and praises.','רבי יוחנן','רבי יוחנן',[ev('14b:11','דאמר רבי יוחנן')],question=nameq,scope='Rabbi Yohanan’s name interpretation and David outcome; David is descendant, not current speaker',composite=True)
e('job_order_objection',jq,wo,'objection','14b:11','ולמאן דאמר איוב בימי משה היה ליקדמיה לאיוב ברישא');e('calamity_answer',no,jq,'answer','14b:11','אתחולי בפורענותא לא מתחלינן');e('ruth_objection',rq,no,'objection','14b:11','רות נמי פורענות היא');e('outcome_answer',hope,rq,'answer','14b:11','פורענות דאית ליה אחרית');e('david_name_answer',david,nameq,'answer','14b:11','שיצא ממנה דוד שריוהו להקב"ה בשירות ותושבחות');e('david_hope_support',david,hope,'support','14b:11','דאמר רבי יוחנן למה נקרא שמה רות שיצא ממנה דוד שריוהו להקב"ה בשירות ותושבחות')
aq=q('authors_question','14b:12','ומי כתבן','Who wrote these books?',status='topic_inventory')
mos=c('moses_books','14b:12','משה כתב ספרו ופרשת בלעם ואיוב','Moses wrote his book, the Balaam section, and Job.',scope='Anonymous authorship report; Moses is reported author, not speaker',question=aq,composite=True)
jos=c('joshua_books','14b:12','יהושע כתב ספרו ושמונה פסוקים שבתורה','Joshua wrote his book and eight verses in the Torah.',scope='Anonymous authorship report, subsequently debated at15a:4-6',question=aq,composite=True)
sam=c('samuel_books','14b:12','שמואל כתב ספרו ושופטים ורות','Samuel wrote his book, Judges and Ruth.',scope='Samuel the biblical author, not the amora Shmuel; not speaker',question=aq,composite=True)
ps=c('david_psalms','14b:12','דוד כתב ספר תהלים על ידי עשרה זקנים','David wrote Psalms through ten elders.',scope='Authorship through contributors; not a transmission chain of this Talmud statement',question=aq)
contributors=[('adam','ע"י אדם הראשון','Adam'),('melchizedek','על ידי מלכי צדק','Melchizedek'),('abraham','ועל ידי אברהם','Abraham'),('moses','וע"י משה','Moses'),('heman','ועל ידי הימן','Heman'),('jeduthun','וע"י ידותון','Jeduthun'),('asaph','ועל ידי אסף','Asaph')]
con={}
for k,quote,label in contributors:
 con[k]=c('contributor_'+k,'14b:12',quote,label+' is listed as a contributor through whom David wrote Psalms.',scope='Anonymous authorship inventory; named contributor is neither narrator nor transmitting amora')
 e(k+'_contributor',con[k],ps,'qualification','14b:12',quote,editorial=True)
sons=c('korah_sons','15a:1','ועל ידי שלשה בני קרח','The three sons of Korah complete the ten contributors.',scope='Continues14b:12; no individual names supplied by this source')
e('sons_complete',sons,ps,'qualification','15a:1',extra=[ev('14b:12','דוד כתב ספר תהלים על ידי עשרה זקנים')],editorial=True)
for key,z in [('moses',mos),('joshua',jos),('samuel',sam),('david',ps)]:e(key+'_authors_answer',z,aq,'answer','14b:12')
jbooks=c('jeremiah_books','15a:2','ירמיה כתב ספרו וספר מלכים וקינות','Jeremiah wrote his own book, Kings and Lamentations.',scope='Anonymous author list, not utterance by Jeremiah',question=aq,composite=True)
hbooks=c('hezekiah_books','15a:2','חזקיה וסיעתו כתבו (ימש"ק סימן) ישעיה משלי שיר השירים וקהלת','Hezekiah and his company wrote Isaiah, Proverbs, Song of Songs and Ecclesiastes; ימשק marks the list.',scope='Anonymous collective-authorship report; no unexpressed mode of compilation inferred',question=aq,composite=True)
gbooks=c('assembly_books','15a:2','אנשי כנסת הגדולה כתבו (קנד"ג סימן) יחזקאל ושנים עשר דניאל ומגילת אסתר','The Men of the Great Assembly wrote Ezekiel, the Twelve, Daniel and Esther; קנדג marks the list.',scope='Anonymous collective-authorship report',question=aq,composite=True)
ebooks=c('ezra_books','15a:2','עזרא כתב ספרו ויחס של דברי הימים עד לו','Ezra wrote his book and the genealogy of Chronicles up to himself.',scope='עד לו preserved as extent; subsequent question concerns completion',question=aq,composite=True)
for k,z in [('jer',jbooks),('hez',hbooks),('assembly',gbooks),('ezra',ebooks)]:e(k+'_author_answer',z,aq,'answer','15a:2')
er=c('ezra_lineage','15a:3','לא עלה עזרא מבבל עד שיחס עצמו ועלה','Ezra did not ascend from Babylon until he had traced his own genealogy.','רב','רב',[ev('15a:3','מסייעא ליה לרב דאמר רב יהודה אמר רב')],scope='Rav’s statement transmitted by Rav Yehuda; Ezra is reported actor',conditions=['genealogy established before ascent'])
attr('ezra_transmission','bb.d042.ezra_lineage.u','רב יהודה',['רב יהודה'],'transmitter',[ev('15a:3','דאמר רב יהודה אמר רב')],chain=['רב יהודה','רב'])
e('ezra_support',ebooks,er,'support','15a:3','מסייעא ליה לרב',extra=[ev('15a:2','עזרא כתב ספרו ויחס של דברי הימים עד לו')])
endq=q('ezra_completionq','15a:3','ומאן אסקיה','Who completed it?',uncertainty=['Pronoun follows Ezra/Chronicles genealogy report; no claim about every part of both biblical books.'])
neh=c('nehemiah_completion','15a:3','נחמיה בן חכליה','Nehemiah son of Hacaliah completed the work under discussion.',question=endq,scope='Anonymous response to completion question; referent follows Ezra genealogy notice')
e('nehemiah_answer',neh,endq,'answer','15a:3','ומאן אסקיה נחמיה בן חכליה')
repeat=c('joshua_repeat','15a:4','אמר מר יהושע כתב ספרו ושמונה פסוקים שבתורה','The discussion resumes the report that Joshua wrote his book and the eight Torah verses.',scope='Quoted prior baraita; not fresh author or transmitting speaker',composite=True)
e('joshua_quotation',repeat,jos,'quotation','15a:4','אמר מר יהושע כתב ספרו ושמונה פסוקים שבתורה')
match=c('joshua_matches','15a:4','תניא כמאן דאמר שמונה פסוקים שבתורה יהושע כתבן','The baraita agrees with the view that Joshua wrote the eight Torah verses.')
possible=q('moses_deathq','15a:4','אפשר משה (מת) וכתב וימת שם משה','Could Moses, dead, write that Moses died?',who='רבי יהודה או רבי נחמיה',surface='דברי ר"י ואמרי לה ר\' נחמיה',anchor=[ev('15a:4','דברי ר"י ואמרי לה ר\' נחמיה')],uncertainty=['Printed alternative attribution: Rabbi Yehuda or Rabbi Nehemiah; not two independently reported opinions.'])
dv=c('death_verse','15a:4',"וימת שם משה עבד ה'",'The Torah states that Moses the servant of the Lord died.',scope='Deuteronomy34:5 quotation inside disputed authorship argument')
last=c('joshua_last','15a:4','אלא עד כאן כתב משה מכאן ואילך כתב יהושע','Up to this point Moses wrote; from here onward Joshua wrote.','רבי יהודה או רבי נחמיה','דברי ר"י ואמרי לה ר\' נחמיה',[ev('15a:4','דברי ר"י ואמרי לה ר\' נחמיה')],scope='Alternate attribution retained; opposed by Rabbi Shimon, not consensus',question=possible,composite=True,uncertainty=['ר"י is retained as Rabbi Yehuda reading; alternate tradition assigns Rabbi Nehemiah.'])
# Two candidate identities express one alternatively transmitted attribution, not a joint statement.
for x in rows:
 if x['id'] in ['bb.d042.moses_deathq.a','bb.d042.joshua_last.a']:x['content']['candidates']=['רבי יהודה','רבי נחמיה']
 if x['id']=='bb.d042.joshua_last.p':x['content']['holder_candidates']=['רבי יהודה','רבי נחמיה']
e('death_support',dv,possible,'support','15a:4',editorial=True);e('joshua_last_answer',last,possible,'answer','15a:4','אלא עד כאן כתב משה מכאן ואילך כתב יהושע');e('baraita_agrees',last,repeat,'support','15a:4','תניא כמאן דאמר שמונה פסוקים שבתורה יהושע כתבן')
sq=q('scroll_lackingq','15a:5','אפשר ס"ת חסר אות אחת','Could the Torah scroll lack even one letter?','רבי שמעון','ר"ש',[ev('15a:5','אמר לו ר"ש')])
sv=c('take_scroll','15a:5','לקוח את ספר התורה הזה','The verse commands taking this Torah scroll.',scope='Deuteronomy31:26 cited by Rabbi Shimon',who='רבי שמעון',surface='ר"ש',anchor=[ev('15a:5','אמר לו ר"ש')])
normal=c('moses_normal','15a:5','אלא עד כאן הקב"ה אומר ומשה אומר וכותב','Until this point God speaks and Moses repeats and writes.','רבי שמעון','ר"ש',[ev('15a:5','אמר לו ר"ש')],scope='Rabbi Shimon reported writing procedure; God and Moses are embedded actors, not Talmud narrators',composite=True)
tears=c('moses_tears','15a:5','מכאן ואילך הקב"ה אומר ומשה כותב בדמע','From this point God speaks and Moses writes in tears.','רבי שמעון','ר"ש',[ev('15a:5','אמר לו ר"ש')],scope='Rabbi Shimon alternative preserving Mosaic writing; no alternative lexical explanation of בדמע added',composite=True)
baruch=c('baruch_dictation','15a:5','ויאמר להם ברוך מפיו יקרא אלי את כל הדברים האלה ואני כותב על הספר בדיו','Baruch reports that the words were read to him and he wrote them in ink.','רבי שמעון','ר"ש',[ev('15a:5','אמר לו ר"ש')],scope='Quoted Jeremiah36:18 analogy; Baruch embedded scriptural speaker',composite=True)
e('lacking_objection',sq,last,'objection','15a:5','אמר לו ר"ש אפשר ס"ת חסר אות אחת');e('scroll_support',sv,sq,'support','15a:5','וכתיב (דברים לא, כו) לקוח את ספר התורה הזה');e('tears_answer',tears,sq,'answer','15a:5','מכאן ואילך הקב"ה אומר ומשה כותב בדמע');e('tears_contrast',tears,normal,'distinction','15a:5','מכאן ואילך הקב"ה אומר ומשה כותב בדמע');e('baruch_analogy',baruch,tears,'analogy','15a:5','כמו שנאמר להלן (ירמיהו לו, יח) ויאמר להם ברוך מפיו יקרא אלי את כל הדברים האלה ואני כותב על הספר בדיו');e('authorship_dispute',tears,last,'objection','15a:5',editorial=True)
readrule=c('eight_reading','15a:6','שמונה פסוקים שבתורה יחיד קורא אותן','An individual reads the eight Torah verses.','רב','רב',[ev('15a:6','דא"ר יהושע בר אבא אמר רב גידל אמר רב')],scope='Rav’s reading rule; exact יחיד retained without importing later halakhic interpretation',conditions=['the last eight Torah verses'])
attr('reading_chain','bb.d042.eight_reading.u','ר יהושע בר אבא אמר רב גידל אמר רב',['רבי יהושע בר אבא','רב גידל'],'transmitter',[ev('15a:6','דא"ר יהושע בר אבא אמר רב גידל אמר רב')],chain=['רבי יהושע בר אבא','רב גידל','רב'])
rq6=q('reading_authorq','15a:6','כמאן אזלא הא דא"ר יהושע בר אבא אמר רב גידל אמר רב שמונה פסוקים שבתורה יחיד קורא אותן','According to whom does Rav’s reading rule go?')
limit=c('reading_exclusive','15a:6','לימא (ר"י היא) ודלא כר"ש','One might suggest that the rule is Rabbi Yehuda’s and not Rabbi Shimon’s.',mode='hypothetical',scope='Anonymous proposed restriction explicitly rejected by the following compatibility answer')
compat=c('reading_compatible','15a:6','אפילו תימא ר"ש הואיל ואשתנו אשתנו','The rule can also follow Rabbi Shimon: since the verses differ in writing, they differ in reading.',scope='Anonymous reconciliation on behalf of Rabbi Shimon; not direct speech by him',question=rq6,mode='reconciled')
e('reading_question_basis',readrule,rq6,'quotation','15a:6',editorial=True);e('exclusive_proposal',limit,rq6,'answer','15a:6','לימא (ר"י היא) ודלא כר"ש');e('compatible_answer',compat,rq6,'answer','15a:6','אפילו תימא ר"ש הואיל ואשתנו אשתנו');e('restriction_corrected',compat,limit,'correction','15a:6','אפילו תימא ר"ש הואיל ואשתנו אשתנו');e('tears_difference',tears,compat,'support','15a:6','הואיל ואשתנו אשתנו',extra=[ev('15a:5','מכאן ואילך הקב"ה אומר ומשה כותב בדמע')],editorial=True)
jdeath=q('joshua_deathq','15a:7',"והכתיב (יהושע כד, כט) וימת יהושע בן נון עבד ה'",'How can Joshua have written his book when it records his death?')
ele=c('eleazar_completion','15a:7','דאסקיה אלעזר','Eleazar completed it.',question=jdeath,scope='Anonymous resolution: completion after Joshua')
edeath=q('eleazar_deathq','15a:7','והכתיב (יהושע כד, לג) ואלעזר בן אהרן מת','But the book also records Eleazar’s death.')
pin=c('phinehas_completion','15a:7','דאסקיה פנחס','Phinehas completed it.',question=edeath,scope='Further completion after Eleazar; not contradiction of earlier authoring')
e('joshua_death_objection',jdeath,jos,'objection','15a:7');e('eleazar_answer',ele,jdeath,'answer','15a:7','דאסקיה אלעזר');e('eleazar_death_objection',edeath,ele,'objection','15a:7','והכתיב (יהושע כד, לג) ואלעזר בן אהרן מת');e('phinehas_answer',pin,edeath,'answer','15a:7','דאסקיה פנחס')
sdeath=q('samuel_deathq','15a:8','והכתיב (שמואל א כח, ג) ושמואל מת','How can Samuel have written his book when it records his death?')
gad=c('gad_nathan_completion','15a:8','דאסקיה גד החוזה ונתן הנביא','Gad the seer and Nathan the prophet completed it.',question=sdeath,scope='Joint completion agents in anonymous report; not two amoraic disputants',composite=True)
e('samuel_death_objection',sdeath,sam,'objection','15a:8');e('gad_answer',gad,sdeath,'answer','15a:8','דאסקיה גד החוזה ונתן הנביא')
ethq=q('ethan_question','15a:9','וליחשוב נמי איתן האזרחי','Why not count Ethan the Ezrahite too?')
eth=c('ethan_abraham','15a:9','איתן האזרחי זה הוא אברהם','Ethan the Ezrahite is Abraham.','רב','רב',[ev('15a:9','אמר רב')],question=ethq)
ethverse=c('ethan_verse','15a:9','כתיב הכא (תהלים פט, א) איתן האזרחי וכתיב התם (ישעיהו מא, ב) מי העיר ממזרח צדק [וגו\']','The identification compares Ethan the Ezrahite with the verse about one awakened from the east.','רב','רב',[ev('15a:9','אמר רב')],scope='Paired textual derivation; not independent historical verification',composite=True)
e('ethan_objection',ethq,ps,'objection','15a:9');e('ethan_answer',eth,ethq,'answer','15a:9','אמר רב איתן האזרחי זה הוא אברהם');e('ethan_proof',ethverse,eth,'support','15a:9');e('abraham_list_resolution',eth,con['abraham'],'qualification','15a:9',editorial=True)
hq10=q('heman_duplicateq','15a:10','קא חשיב משה וקא חשיב הימן והאמר רב הימן זה משה','Why count both Moses and Heman when Rav identifies Heman with Moses?')
heman=c('heman_moses','15a:10','הימן זה משה','Heman is Moses.','רב','רב',[ev('15a:10','והאמר רב')],scope='Rav identifies one Heman; anonymous answer distinguishes a second Heman')
hproof=c('heman_proof','15a:10','כתיב הכא הימן וכתיב התם (במדבר יב, ז) בכל ביתי נאמן הוא','The Heman identification compares הימן and the description נאמן of Moses.','רב','רב',[ev('15a:10','והאמר רב')],composite=True)
two=c('two_heman','15a:10','תרי הימן הוו','There were two Hemans.',question=hq10,scope='Anonymous distinction preserves both list entries; does not reject Rav’s identification')
e('heman_duplicate_objection',hq10,ps,'objection','15a:10');e('heman_support',hproof,heman,'support','15a:10');e('heman_objection_basis',heman,hq10,'support','15a:10',editorial=True);e('two_answer',two,hq10,'answer','15a:10','תרי הימן הוו');e('two_distinction',two,heman,'distinction','15a:10','תרי הימן הוו')
ml=c('job_moses','15a:11','איוב בימי משה היה','Job lived in the time of Moses.','רבי לוי בר לחמא',"ר' לוי בר לחמא",[ev('15a:11',"מסייעא ליה לר' לוי בר לחמא דא\"ר לוי בר לחמא")],scope='One chronology opinion; later alternatives do not establish consensus')
mp=c('job_efo_proof','15a:11','כתיב הכא (איוב יט, כג) מי יתן אפוא ויכתבון מלי וכתיב התם (שמות לג, טז) ובמה יודע אפוא','The Moses-era dating compares אפוא in Job and Moses’ words.','רבי לוי בר לחמא',"ר' לוי בר לחמא",[ev('15a:11',"מסייעא ליה לר' לוי בר לחמא דא\"ר לוי בר לחמא")],scope='Initial verbal comparison challenged by alternative occurrences',composite=True)
e('moses_authorship_support',mos,ml,'support','15a:11',extra=[ev('14b:12','משה כתב ספרו ופרשת בלעם ואיוב')]);e('efo_support',mp,ml,'support','15a:11')
for key,quote,person in [('isaac','ואימא בימי יצחק דכתיב (בראשית כז, לג) מי אפוא הוא הצד ציד','Isaac'),('jacob','ואימא בימי יעקב דכתיב (בראשית מג, יא) אם כן אפוא זאת עשו','Jacob'),('joseph','ואימא בימי יוסף דכתיב (בראשית לז, טז) איפה הם רועים','Joseph')]:
 z=q('job_'+key+'q','15a:12',quote,'Why not date Job to '+person+' based on the comparable word in that verse?')
 pc=c('job_'+key+'_hyp','15a:12',quote,'The discussion proposes '+person+'’s period as a counterexample to the verbal dating argument.',mode='hypothetical',scope='Anonymous objection, not attributed settled chronological view; rejected by15a:13',conditions=['dating by the cited comparable word alone'])
 e(key+'_date_objection',z,mp,'objection','15a:12',quote);e(key+'_alternative',pc,z,'quotation','15a:12',quote,editorial=True)
jlaw=c('job_lawgiver','15a:13','לא ס"ד דכתיב (איוב יט, כג) מי יתן בספר ויוחקו ומשה הוא דאיקרי מחוקק דכתיב (דברים לג, כא) וירא ראשית לו כי שם חלקת מחוקק ספון','The alternatives are rejected: Job’s ויוחקו is linked to Moses, called מחוקק in Deuteronomy.',scope='Anonymous additional proof for Rabbi Levi bar Lahma’s date; not his separately reported utterance',composite=True)
e('lawgiver_support',jlaw,ml,'support','15a:13')
for key in ['isaac','jacob','joseph']:
 e('lawgiver_'+key,jlaw,'bb.d042.job_'+key+'q.q','answer','15a:13');e('reject_'+key,jlaw,'bb.d042.job_'+key+'_hyp.c','correction','15a:13','לא ס"ד')
rava=c('job_spies','15a:14','איוב בימי מרגלים היה','Job lived in the time of the spies.','רבא','רבא',[ev('15a:14','רבא אמר')],scope='More specific Moses-era setting; no automatic contradiction with Rabbi Levi’s broad dating')
wood=c('uz_tree','15a:14','כתיב הכא (איוב א, א) איש היה בארץ עוץ איוב שמו וכתיב התם (במדבר יג, כ) היש בה עץ','The proof compares Job in Uz with the spies’ question whether there is a tree.','רבא','רבא',[ev('15a:14','רבא אמר')],scope='Initial comparative proof, challenged by spelling difference',composite=True)
diffq=q('uz_treeq','15a:14','מי דמי הכא עוץ התם עץ','Are they alike? Here it says Uz, there tree.')
reinterp=c('moses_tree','15a:14','הכי קאמר להו משה לישראל ישנו לאותו אדם ששנותיו ארוכות כעץ ומגין על דורו כעץ','Moses was asking Israel whether that man existed whose years were long like a tree and who protected his generation like a tree.',scope='Anonymous reconstruction defending Rava; Moses is embedded reconstructed speaker, not direct Talmud speaker',question=diffq,composite=True)
e('tree_proof',wood,rava,'support','15a:14');e('tree_objection',diffq,wood,'objection','15a:14','מי דמי הכא עוץ התם עץ');e('tree_answer',reinterp,diffq,'answer','15a:14','הכי קאמר להו משה לישראל ישנו לאותו אדם ששנותיו ארוכות כעץ ומגין על דורו כעץ');e('tree_defense',reinterp,rava,'support','15a:14',editorial=True)
# Reconstructed words are editorial inference even though their wording is explicit in the dialectic.
for x in rows:
 if x['id'].startswith('bb.d042.moses_tree.'):x['origin']='editorial_inference'
scene=c('job_scene','15a:15',"יתיב ההוא מרבנן קמיה דר' שמואל בר נחמני ויתיב וקאמר",'An unnamed scholar sat before Rabbi Shmuel bar Nahmani and spoke.',scope='Anonymous narrative frame; scholar and Rabbi Shmuel bar Nahmani are participants, not narrative voice')
parable=c('job_parable','15a:15','איוב לא היה ולא נברא אלא משל היה','Job did not exist and was not created; he was a parable.','unnamed scholar','ההוא מרבנן',[ev('15a:15','יתיב ההוא מרבנן')],scope='Claim challenged in dialogue; not anonymous consensus',composite=True)
history=c('job_named','15a:15','אמר ליה עליך אמר קרא איש היה בארץ עוץ איוב שמו','Rabbi Shmuel bar Nahmani counters with the verse identifying a man in Uz named Job.','רבי שמואל בר נחמני',"ר' שמואל בר נחמני",[ev('15a:15',"קמיה דר' שמואל בר נחמני")],scope='אמר ליה recipient inferred from dialogue frame; not Shmuel the amora',uncertainty=['Pronoun speaker resolved from sitting-before dialogue; the text does not repeat the responder’s name.'])
e('named_objection',history,parable,'objection','15a:15','אמר ליה עליך אמר קרא איש היה בארץ עוץ איוב שמו');e('scene_context',scene,parable,'qualification','15a:15',editorial=True)
# Context continuation is read and represented, but never added to core coverage.
lamq=q('lamb_counterq','15a:16',"אלא מעתה (שמואל ב יב, ג) ולרש אין כל כי אם כבשה אחת קטנה אשר קנה ויחיה וגו' מי הוה",'Did the poor man’s ewe in Nathan’s story actually exist?',who='unnamed scholar',surface='ההוא מרבנן',anchor=[ev('15a:15','יתיב ההוא מרבנן')],uncertainty=['Speaker follows dialogue turn; not explicitly renamed.'])
lam=c('lamb_parable','15a:16','אלא משל בעלמא הכא נמי משל בעלמא','That story is only a parable, and Job could likewise be a parable.','unnamed scholar','ההוא מרבנן',[ev('15a:15','יתיב ההוא מרבנן')],scope='Reply defending parable claim; subsequently challenged by personal/place names',composite=True)
name=q('job_namesq','15a:16','א"כ שמו ושם עירו למה','If so, why are his name and his town’s name supplied?','רבי שמואל בר נחמני',"ר' שמואל בר נחמני",[ev('15a:15',"קמיה דר' שמואל בר נחמני")],status='none',uncertainty=['Dialogue attribution inferred from alternating reply; no explicit answer follows before next chronology opinion at15a:17.'])
e('lamb_objection',lamq,history,'objection','15a:16');e('parable_analogy',lam,parable,'analogy','15a:16','אלא משל בעלמא הכא נמי משל בעלמא');e('names_objection',name,lam,'objection','15a:16','א"כ שמו ושם עירו למה')
notes.update({
'14b:8':'Reread order, Hosea chronological premise, scriptural lemma, universal-first objection and Rabbi Yohanan limited four-prophet explanation; distinguish books named Samuel from amoraim and Hosea order question from first-prophecy question. No name-order attribution.',
'14b:9':'Reread grouped Twelve explanation and separate-scroll counterproposal; loss due to brevity retained with conditional scope and question-answer edges.',
'14b:10':'Reread Isaiah chronological premise and all four thematic characterizations. Preserve destruction/consolation transition; characterizations are source ordering rhetoric, not exhaustive content audit.',
'14b:11':'Reread complete ordered Writings inventory, conditional Moses-era Job challenge, Ruth counterchallenge, favorable outcome and Rabbi Yohanan etymology. No unconditional date for Job inferred.',
'14b:12':'Reread authorship question, four authorship reports and seven named psalm contributors; three Korah sons complete list at15a:1. Reported authors are not current speakers/transmitters. Joshua attribution disputed later, Samuel is biblical Samuel.',
'15a:1':'Reread continuation ועל ידי שלשה בני קרח against14b:12; three unnamed sons complete ten contributors. No invented personal names or independent utterance boundary.',
'15a:2':'Reread Jeremiah, Hezekiah/company, Great Assembly and Ezra reports, both mnemonics and עד לו limit. Authorship mode not expanded to unsupported historical theory.',
'15a:3':'Reread support direction from Ezra baraita to Rav, explicit Rav Yehuda transmission, completion question and Nehemiah answer. Pronoun limited to preceding genealogy/work; Ezra is actor, not reporting sage.',
'15a:4':'Reread אמר מר resumption, agreement with Joshua view, death proof, rhetorical impossibility and alternative Rabbi Yehuda/Rabbi Nehemiah attribution. Parentheses retained; no false joint attribution or final consensus.',
'15a:5':'Reread Rabbi Shimon objection, scroll-completeness proof, both writing procedures and Baruch analogy. Embedded God/Moses/Baruch distinguished from Talmud speaker; בדמע preserved without external gloss dispute.',
'15a:6':'Reread Rav reading rule and three-name transmission, identification question, tentative exclusion of Rabbi Shimon and explicit compatibility reply. יחיד not expanded into a later legal interpretation; hypothetical exclusion not final.',
'15a:7':'Reread Joshua/Eleazar death objections and sequential completion by Eleazar/Phinehas. Completion qualifies main authorship without replacing every earlier author.',
'15a:8':'Reread biblical Samuel death objection and joint Gad/Nathan completion. No amora Shmuel dispute manufactured.',
'15a:9':'Reread ten-contributor premise, Ethan omission question, direct Rav identification and paired prooftexts; Abraham list membership cross-linked.',
'15a:10':'Reread duplicate Moses/Heman problem, Rav identification, verbal proof and two-Hemans distinction. Anonymous reply preserves Rav rather than retracts him.',
'15a:11':'Reread authorship-to-Rabbi-Levi support and אפוא comparison. Dating opinion provisional among later alternatives; no unanimous chronology inferred.',
'15a:12':'Reread all three anonymous counter-dates and exact verse forms including איפה. Each is a challenge to initial verbal proof, not named scholar position; rejection follows15a:13.',
'15a:13':'Reread לא סד and additional ויוחקו/מחוקק proof; connected to all three objections and Moses-era claim. Anonymous defense not converted into direct Rabbi Levi speech.',
'15a:14':'Reread Rava spies-era statement, Uz/tree comparison, explicit mismatch question and reconstructed Moses explanation with longevity and protection predicates. This can narrow Moses era; no forced dispute with Rabbi Levi.',
'15a:15':'Reread sitting-before narrative, unnamed-scholar parable denial, Rabbi Shmuel bar Nahmani verse reply and full15a:16 continuation. Lamb analogy and named-place/name counterchallenge retained; no final historicity consensus invented. Broader chronology through15b:8 reviewed without extra core credit.'})
zeros[('15a:1','questions')]='The segment only completes the psalm-contributor list with three sons of Korah. It adds no interrogative, challenge or dilemma; מי כתבן remains at14b:12, not duplicated as a new question here.'
zeros[('15a:2','questions')]='This segment enumerates authors and extent עד לו; no new interrogative appears. The earlier מי כתבן receives report answers; מאן אסקיה begins only15a:3.'
zeros[('15a:13','questions')]='לא סד rejects the three preceding proposed dates and supplies a lawgiver proof. There is no new question here; existing15a:12 questions remain linked to the response.'
zeros[('15a:11','questions')]='This segment repeats Moses authorship and supports Rabbi Levi bar Lahma with paired verses. מי יתן is within the quoted Job verse, not a new Talmud question. The three dating objections start only15a:12.'
zeros[('15a:15','questions')]='This segment narrates the encounter, states the parable claim and counters with a verse. It contains no interrogative; the lamb counterquestion and name/place challenge occur in15a:16 context, not a new question evidenced in this core segment.'
finish()
