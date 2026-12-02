import json, hashlib, datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
JOB=ROOT.parent/'jobs/bavli_horayot_next349.json'
job=json.loads(JOB.read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(JOB.read_bytes())=='62b498a5b9f89287dae7fc833c0b16d80148b461e375930e9d6a08738f7b764d'
source_path=Path(job['source']['path']); source=json.loads(source_path.read_bytes())
assert sha(source_path.read_bytes())==job['source']['sha256']
for doc in job['common_documents']: assert sha(Path(doc['path']).read_bytes())==doc['sha256']
def coord(ref):
    d,n=ref.split()[1].split(':'); return 2*(int(d[:-1])-1)+(d[-1]=='b'),int(n)-1
def txt(ref):
    i,j=coord(ref);return source['text'][i][j]
def sid(ref):
    i,j=coord(ref);return 'seg_'+sha('|'.join(['Horayot',source['versionTitle'],str(i),str(j)]).encode())[:20]
refs=job['minimum_context_refs']; core=job['core_refs']; records=[]; byid={}
def ev(ref,quote=None,occurrence=1):
    t=txt(ref)
    if quote is None: a=0;quote=t
    else:
        a=-1
        for _ in range(occurrence): a=t.find(quote,a+1); assert a>=0,(ref,quote,occurrence)
    return {'segment_id':sid(ref),'start_char':a,'end_char':a+len(quote),'quote':quote}
def add(id,layer,evidence,content,origin='source_paraphrase',uncertainty=None,links=None):
    id='s349.'+id; assert id not in byid
    r={'id':id,'layer':layer,'evidence':evidence,'content':content,'origin':origin,'uncertainty':uncertainty or [],'links':links or [],'supersedes':None}
    records.append(r);byid[id]=r;return id
def U(id,ref,quote,voice,role,composition='atomic',occurrence=1):
    return add(id,'utterances',[ev(ref,quote,occurrence)],{'textual_voice':voice,'discourse_role':role,'composition':composition})
def A(id,ref,quote,surface,role,scope,links,candidates=None,chain=None):
    return add(id,'attributions',[ev(ref,quote)],{'surface':surface,'role':role,'candidates':candidates or [surface],'scope':scope,'transmission_chain':chain or []},links=links)
def Q(id,ref,quote,formulation,conditions=None,origin='explicit',status='partial',voice='anonymous dialectic',occurrence=1):
    u=U(id+'.u',ref,quote,voice,'question',occurrence=occurrence)
    q=add(id,'questions',[ev(ref,quote,occurrence)],{'formulation':formulation,'question_origin':origin,'conditions':conditions or [],'answer_set_status':status},origin='editorial_inference' if origin=='editorial_reconstruction' else 'source_paraphrase',links=[u]);return q
def C(id,ref,quote,proposition,conditions=None,mode='asserted',holder='anonymous baraita',q=None,status='asserted locally; not a practical halakhic ruling',unc=None,occurrence=1):
    e=ev(ref,quote,occurrence);u=U(id+'.u',ref,quote,holder,'claim: '+mode,occurrence=occurrence)
    c=add(id,'claims',[e],{'proposition':proposition,'conditions':conditions or [],'scope':ref+'; local discussion','assertion_mode':mode},uncertainty=unc,links=[u])
    add(id+'.p','positions',[e],{'holder_candidates':[holder],'claim_id':c,'question_id':q,'conditions':conditions or [],'local_status':status},uncertainty=unc,links=[c]+([q] if q else []));return c
def E(id,ref,quote,src,dst,relation,explicit='source_explicit'):
    return add(id,'edges',[ev(ref,quote)],{'source_id':src,'target_id':dst,'relation':relation,'explicitness':explicit},links=[src,dst])

# Primary ownership is segment-exact; nonclosed units are connected explicitly.
groups=[['Horayot 9b:11','Horayot 9b:12','Horayot 10a:1'],['Horayot 10a:2','Horayot 10a:3','Horayot 10a:4'],['Horayot 10a:7','Horayot 10a:8','Horayot 10a:9'],['Horayot 10a:10','Horayot 10a:11','Horayot 10a:12'],['Horayot 10a:13','Horayot 10a:14','Horayot 10a:15'],['Horayot 10a:16','Horayot 10a:17'],['Horayot 10a:18','Horayot 10a:19','Horayot 10a:20','Horayot 10a:21','Horayot 10b:1']]
titles={'Horayot 9b:11':'Office and timing of sin: Mishnah context','Horayot 9b:12':'Redundant first clause? Question begins','Horayot 10a:1':'Redundancy question and parallel formulation answer','Horayot 10a:2':'Former anointed priest: scriptural basis','Horayot 10a:3':'Attempted restrictive inference and textual override','Horayot 10a:4':'Rejected extension to former ruler','Horayot 10a:5':'Preappointment sins and time of awareness','Horayot 10a:6':'Ruler defined as king','Horayot 10a:7':'Preappointment sins excluded: anointed priest','Horayot 10a:8':'Proposed inference from ruler','Horayot 10a:9':'Refutation and verse for priest','Horayot 10a:10':'Preappointment sins excluded: ruler','Horayot 10a:11':'Proposed inference from priest','Horayot 10a:12':'Refutation and verse for ruler','Horayot 10a:13':'Sin not decreed','Horayot 10a:14':'Why entertain decree?','Horayot 10a:15':'House lesions as precedent for rejected hypothesis','Horayot 10a:16':'Challenge from involuntary lesions','Horayot 10a:17':'Coercion proof and two interpretations','Horayot 10a:18':'Leprous ruler and service','Horayot 10a:19':'Ship narrative: provisions and navigational concern','Horayot 10a:20':'Context: poor learned students','Horayot 10a:21':'Context: appointment introduction','Horayot 10b:1':'Context: appointment as service'}
structure={}
for ref in list(dict.fromkeys(core+['Horayot 9b:11','Horayot 10a:20','Horayot 10a:21','Horayot 10b:1'])):
    boundary='closed'
    for g in groups:
        if ref in g: boundary='open_right' if ref==g[0] else 'open_left' if ref==g[-1] else 'open_both'
    structure[ref]=add('str.'+ref.replace('Horayot ','').replace(':','.'),'structure',[ev(ref)],{'title':titles[ref],'primary':True,'boundary':boundary,'legacy_ids':[]})
for k,g in enumerate(groups):
    for n,(a,b) in enumerate(zip(g,g[1:])): E(f'cont.{k}.{n}',b,None,structure[b],structure[a],'continuation')

# Split source sentence across daf boundary; question is anchored in both segments.
u=U('redundancy.begin.u','Horayot 9b:12',None,'anonymous dialectic','beginning of rhetorical question','uncertain')
q=Q('q.redundancy','Horayot 10a:1','ואח"כ חטא מביא פר חטא ואח"כ עבר ממשיחותו צריכא למימר','If the priest brings a bull even when he sins after leaving office, why state that he brings it when he sinned before leaving?',voice='anonymous dialectic')
byid[q]['evidence'].insert(0,ev('Horayot 9b:12'));byid[q]['links'].append(u)
c=C('c.priest.after','Horayot 10a:1','ואח"כ חטא מביא פר','An anointed priest brings a bull for sin after leaving office.',conditions=['Anointed priest; applicable error with unwitting action'],holder='anonymous dialectic citing Mishnah',q=q)
byid[c]['evidence'].insert(0,ev('Horayot 9b:12','עבר ממשיחותו'))
c1=C('c.parallel','Horayot 10a:1','משום דקתני גבי נשיא דכי עבר מנשיאותו ואח"כ חטא כהדיוט מייתי אהכי תני גבי משיח [חטא ואח"כ עבר] מביא פר','The priest clause is included to parallel the ruler clause.',holder='anonymous dialectic',q=q)
c2=C('c.ruler.after','Horayot 10a:1','דכי עבר מנשיאותו ואח"כ חטא כהדיוט מייתי','A ruler who sins after leaving office brings the offering of an ordinary person.',conditions=['Sin after departure from rulership'],holder='anonymous dialectic citing Mishnah')
E('e.redundancy','Horayot 10a:1','משום דקתני',c1,q,'answer')
A('a.anon.redundancy','Horayot 9b:12','גמ׳','anonymous Gemara','anonymous','Question continued in 10a:1',[q,c,c1],candidates=['anonymous dialectic'])
q2=Q('q.former.priest','Horayot 10a:2','מנא ה"מ','What is the source that the former anointed priest brings his special offering?')
c3=C('c.former.verse','Horayot 10a:2','והקריב על חטאתו מלמד שמביא חטאתו משעבר','The verse teaches that the priest brings his special sin-offering after leaving office.',conditions=['Former anointed priest'],q=q2)
A('a.baraita.former','Horayot 10a:2','דתנו רבנן','רבנן','collective','Baraita quoted across 10a:2–4',[c3],candidates=['anonymous baraita'])
E('e.former.answer','Horayot 10a:2','דתנו רבנן',c3,q2,'answer')
c4=C('c.former.kal','Horayot 10a:3','שיכול והלא דין הוא ומה נשיא שמביא בשגגת מעשה אין מביא חטאתו משעבר משיח שאין מביא בשגגת מעשה אלא על העלם דבר עם שגגת מעשה [לא] כ"ש','An a fortiori argument would deny the former priest his special offering, by comparison with a former ruler.',conditions=['Comparison: ruler needs only unwitting action; priest requires erroneous ruling together with unwitting action'],mode='hypothetical',status='Proposed inference overridden by explicit verse')
c5=C('c.priest.error','Horayot 10a:3','משיח שאין מביא בשגגת מעשה אלא על העלם דבר עם שגגת מעשה','An anointed priest requires an erroneous ruling together with unwitting action for this offering.',conditions=['Special priestly sin-offering'])
c6=C('c.former.override','Horayot 10a:3','תלמוד לומר והקריב על חטאתו מלמד שמביא על חטאתו משעבר','The verse overrides the proposed exclusion and includes the former priest.',conditions=['Former anointed priest'],q=q2)
E('e.former.override','Horayot 10a:3','תלמוד לומר',c6,c4,'correction');E('e.former.repeat','Horayot 10a:3','והקריב על חטאתו',c6,c3,'support')
q3=Q('q.former.ruler','Horayot 10a:4','ונייתי נמי נשיא מק"ו','Should a former ruler also bring the ruler offering by an a fortiori argument?',['Sin after leaving office'])
c7=C('c.former.ruler.kal','Horayot 10a:4','ומה משיח שאין מביא בשגגת מעשה מביא חטאת משעבר נשיא שמביא חטאת בשגגת מעשה אינו דין שמביא חטאתו משעבר','Priest/ruler comparison would include the former ruler.',conditions=['Ruler brings for unwitting action alone; former priest retains his offering'],mode='hypothetical',q=q3,status='Proposed extension denied by verse')
c8=C('c.former.ruler.no','Horayot 10a:4','תלמוד לומר (ויקרא ד, כב) אשר נשיא יחטא כשהוא נשיא אין כשהוא הדיוט לא','The special ruler offering applies to sin committed while ruler, not after becoming ordinary.',conditions=['Status at time of sin'],q=q3)
E('e.ruler.no','Horayot 10a:4','תלמוד לומר',c8,q3,'answer');E('e.ruler.kal.no','Horayot 10a:4','כשהוא הדיוט לא',c8,c7,'correction')
qm=Q('q.preappointment','Horayot 10a:5','חטאו עד שלא נתמנו ואח"כ נתמנו','What liability follows when sin precedes appointment, and awareness may precede or follow appointment?',['Priest or ruler; sin before appointment'],origin='editorial_reconstruction',status='topic_inventory')
m1=C('c.mishnah.ordinary','Horayot 10a:5','חטאו עד שלא נתמנו ואח"כ נתמנו הרי אלו כהדיוטות','Those who sinned before appointment and were later appointed are treated as ordinary persons.',conditions=['Sin before appointment'],holder='anonymous Mishnah',q=qm)
m2=C('c.shimon.aware.before','Horayot 10a:5','ר"ש אומר אם נודע להם עד שלא נתמנו חייבים','Rabbi Shimon obligates when awareness precedes appointment.',conditions=['Sin before appointment','Awareness before appointment'],holder='רבי שמעון',q=qm)
m3=C('c.shimon.aware.after','Horayot 10a:5','ומשנתמנו פטורים','Rabbi Shimon exempts when awareness occurs after appointment.',conditions=['Sin before appointment','Awareness after appointment'],holder='רבי שמעון',q=qm)
A('a.shimon.mishnah','Horayot 10a:5','ר"ש אומר','ר"ש','position_holder','Both awareness branches',[m2,m3],candidates=['רבי שמעון'])
A('a.mishnah.anon','Horayot 10a:5','מתני׳','anonymous Mishnah','anonymous','Unattributed first ruling',[m1],candidates=['anonymous Mishnah'])
E('e.shimon.branch','Horayot 10a:5','ומשנתמנו פטורים',m3,m2,'distinction');E('e.shimon.v.first','Horayot 10a:5','ר"ש אומר',m3,m1,'qualification','editorial_reconstruction')
qn=Q('q.ruler.definition','Horayot 10a:6','איזהו נשיא','Who is the ruler?')
mn=C('c.king','Horayot 10a:6','זה מלך','The ruler here is a king.',holder='anonymous Mishnah',q=qn)
mn2=C('c.king.no.superior','Horayot 10a:6',"שאין על גביו אלא ה' אלהיו",'The relevant king has no superior except God.',conditions=['Definition of ruler for this offering'],holder='anonymous Mishnah',q=qn)
E('e.king.answer','Horayot 10a:6','זה מלך',mn,qn,'answer');E('e.king.qualification','Horayot 10a:6',"שאין על גביו אלא ה' אלהיו",mn2,mn,'qualification')
A('a.king.anon','Horayot 10a:6','זה מלך','anonymous Mishnah','anonymous','Ruler definition',[mn,mn2],candidates=['anonymous Mishnah'])
qp=Q('q.prior.source','Horayot 10a:7','מה"מ','What is the source for excluding earlier sins from the special offering?',['Sin before appointment'])
p1=C('c.priest.prior.verse','Horayot 10a:7','אם הכהן המשיח יחטא (לאשמת) פרט לקודמות','The verse excludes preappointment sins from the anointed priest offering.',conditions=['Sin before appointment'],q=qp)
A('a.prior.baraita','Horayot 10a:7','דתנו רבנן','רבנן','collective','Baraita on priest and prior sins, continued through 10a:9',[p1],candidates=['anonymous baraita'])
E('e.prior.source','Horayot 10a:7','פרט לקודמות',p1,qp,'answer')
p2=C('c.priest.prior.kal','Horayot 10a:8',None,'The ruler exclusion might suffice by a fortiori to exclude prior sins of the priest.',conditions=['Ruler brings for unwitting action alone; priest requires erroneous ruling and action'],mode='hypothetical',status='Inference challenged in next segment; result independently established by verse')
p3=C('c.priest.prior.distinction','Horayot 10a:9','לא אם אמרת בנשיא שכן אין מביא חטאתו משעבר תאמר במשיח שמביא חטאתו משעבר','The proposed comparison fails because the priest retains his offering after leaving office, unlike the ruler.',conditions=['Comparison concerning preappointment sins'],mode='challenged')
p4=C('c.priest.prior.possible','Horayot 10a:9','הואיל ומביא חטאתו משעבר יביא על הקודמות','Retention after office could suggest bringing for sins before office.',conditions=['Anointed priest'],mode='hypothetical',status='Possibility rejected by following verse')
p5=C('c.priest.prior.final','Horayot 10a:9','תלמוד לומר המשיח יחטא חטא כשהוא משיח מביא כשהוא הדיוט אינו מביא','The priestly offering requires sin while anointed; sin as ordinary person is excluded.',conditions=['Status at sin'],q=qp)
E('e.prior.distinction','Horayot 10a:9','לא אם אמרת',p3,p2,'objection');E('e.prior.no','Horayot 10a:9','תלמוד לומר',p5,p4,'correction')
p6=C('c.ruler.prior.verse','Horayot 10a:10','אשר נשיא יחטא פרט לקודמות','The ruler verse likewise excludes sins before appointment.',conditions=['Ruler; sin before appointment'])
A('a.ruler.prior.baraita','Horayot 10a:10','ותניא נמי גבי נשיא כה"ג','anonymous baraita','anonymous','Parallel baraita for ruler through 10a:12',[p6],candidates=['anonymous baraita'])
E('e.parallel.prior','Horayot 10a:10','ותניא נמי גבי נשיא כה"ג',p6,p1,'analogy')
p7=C('c.ruler.prior.kal','Horayot 10a:11',None,'Priest exclusion could establish ruler exclusion by a fortiori.',conditions=['Priest retains offering after office yet excludes prior sins; ruler loses offering after office'],mode='hypothetical',status='Inference challenged in next segment; result independently established by verse')
p8=C('c.ruler.prior.distinction','Horayot 10a:12','מה למשיח שכן אין מביא בשגגת מעשה תאמר בנשיא שמביא בשגגת מעשה','The comparison fails because ruler liability can arise from unwitting action alone, unlike priest liability.',conditions=['Comparison concerning prior sins'],mode='challenged')
p9=C('c.ruler.prior.possible','Horayot 10a:12','הואיל ומביא בשגגת מעשה יביא על הקודמות','Ruler liability for unwitting action alone could suggest liability for prior sins.',conditions=['Ruler; special offering'],mode='hypothetical',status='Possibility excluded by following verse')
p10=C('c.ruler.prior.final','Horayot 10a:12','תלמוד לומר אשר נשיא יחטא שחטא והרי הוא נשיא ולא שחטא ועודהו הדיוט','The special ruler offering requires sin while ruler and excludes sin while still ordinary.',conditions=['Status at time of sin'])
E('e.ruler.prior.distinction','Horayot 10a:12','מה למשיח',p8,p7,'objection');E('e.ruler.prior.final','Horayot 10a:12','תלמוד לומר',p10,p9,'correction')
qd=Q('q.decree','Horayot 10a:13','יכול גזרה','Does the wording imply that the ruler is decreed to sin?')
d1=C('c.decree.hypothesis','Horayot 10a:13','יכול גזרה','The wording might be read as decreeing sin.',mode='hypothetical',q=qd,status='Rejected possibility, not a held doctrine')
d2=C('c.decree.no','Horayot 10a:13','ת"ל אם הכהן המשיח יחטא מה להלן לכשיחטא אף כאן לכשיחטא','Comparison with the priest passage means if/when he sins, rather than decreeing sin.',q=qd)
A('a.decree.baraita','Horayot 10a:13','ת"ר','רבנן','collective','Hypothesis and answer',[d1,d2],candidates=['anonymous baraita'])
E('e.decree.answer','Horayot 10a:13','ת"ל',d2,qd,'answer');E('e.decree.reject','Horayot 10a:13','אף כאן לכשיחטא',d2,d1,'correction')
qd2=Q('q.decree.why','Horayot 10a:14','גזרה מהיכא תיתי','Why would one think sin was decreed?')
U('u.decree.repeat','Horayot 10a:14','אמר מר יכול גזרה','anonymous dialectic quoting baraita','quotation')
E('e.decree.quoted','Horayot 10a:14','אמר מר יכול גזרה','s349.u.decree.repeat',d1,'quotation')
d3=C('c.judah.lesions','Horayot 10a:15','בשורה היא להם שנגעים באים עליהם דברי רבי יהודה','Rabbi Judah interprets the house-lesion verse as an announcement that lesions will come.',holder='רבי יהודה',unc=['בשורה retained as announcement; no inference of emotional approval or motive.'])
d4=C('c.shimon.forced','Horayot 10a:15','רבי שמעון אומר פרט לנגעי אונסין','Rabbi Shimon interprets the verse as excluding lesions caused by אונס.',holder='רבי שמעון',status='General wording subsequently clarified by Rava and Rav Pappa; not unrestricted exclusion of all involuntary lesions')
d5=C('c.decree.reason','Horayot 10a:15','לאו אמר רבי יהודה בשורה הכא נמי אימא גזרה היא הלכך כתיב אם','Rabbi Judah’s announcement interpretation explains why a decree reading might be entertained here; the conditional אם prevents it.',holder='anonymous dialectic',q=qd2,mode='reconciled')
A('a.judah','Horayot 10a:15','דברי רבי יהודה','רבי יהודה','position_holder','House-lesion announcement',[d3])
A('a.shimon.lesions','Horayot 10a:15','רבי שמעון אומר','רבי שמעון','position_holder','Exclusion of אונס lesions',[d4])
A('a.anon.decree.reason','Horayot 10a:15','אמרי','anonymous dialectic','anonymous','Reason for entertaining decree reading; does not attribute that rejected reading to Judah',[d5],candidates=['anonymous dialectic'])
E('e.decree.reason','Horayot 10a:15','הלכך כתיב אם',d5,qd2,'answer');E('e.decree.precedent','Horayot 10a:15','לאו אמר רבי יהודה בשורה',d5,d3,'analogy')
ql=Q('q.forced.lesions','Horayot 10a:16','ולרבי שמעון נגעי אונסין מי לא מטמו','Does Rabbi Shimon really hold that involuntary lesions do not impart impurity?')
l1=C('c.lesions.after.speech','Horayot 10a:16','אדם כי יהיה מן הדבור ואילך','The cited baraita limits lesion impurity to occurrences from the divine speech onward.',conditions=['Temporal limit of impurity legislation'])
l2=C('c.lesions.zav.kal','Horayot 10a:16','והלא דין הוא טמא בזב וטמא בנגעים מה זב מן הדבור ואילך אף נגעים מן הדבור ואילך','An analogy to zav might establish the same temporal limit for lesions.',mode='hypothetical',status='Derivation challenged in 10a:17; limit survives by verse')
A('a.lesions.baraita','Horayot 10a:16','והא תניא','anonymous baraita','anonymous','Quoted challenge material continued in 10a:17',[l1,l2],candidates=['anonymous baraita'])
E('e.forced.challenge','Horayot 10a:16','ולרבי שמעון נגעי אונסין מי לא מטמו',ql,d4,'objection')
l3=C('c.zav.forced.no','Horayot 10a:17','בזב שכן אין מטמא באונס','Zav does not impart the relevant impurity when caused by אונס.',conditions=['Involuntary cause of discharge'])
l4=C('c.lesions.forced.yes','Horayot 10a:17','בנגעים שמטמאין באונס','Lesions can impart impurity despite an involuntary cause.',conditions=['Involuntary cause; later answers distinguish specific categories'])
l5=C('c.lesions.limit.verse','Horayot 10a:17','תלמוד לומר אדם כי יהיה מן הדבור ואילך','The verse establishes the temporal limit despite the failed comparison.',conditions=['From divine speech onward'])
qr=Q('q.forced.meaning','Horayot 10a:17','רבא אמר פרט לנגעי רוחות רב פפא אמר פרט לנגעי כשפים','Which kind of אונס lesions does Rabbi Shimon exclude? ',origin='editorial_reconstruction',status='topic_inventory')
l6=C('c.rava.winds','Horayot 10a:17','רבא אמר פרט לנגעי רוחות','Rava explains the excluded lesions as נגעי רוחות.',holder='רבא',q=qr,status='Local explanatory alternative; no exclusive practical ruling stated',unc=['רוחות retained literally without choosing wind/spirit interpretation beyond source.'])
l7=C('c.pappa.magic','Horayot 10a:17','רב פפא אמר פרט לנגעי כשפים','Rav Pappa explains the excluded lesions as lesions caused by sorcery.',holder='רב פפא',q=qr,status='Local explanatory alternative; no explicit הכרעה or equivalence stated')
A('a.rava','Horayot 10a:17','רבא אמר','רבא','speaker','Interpretation of Shimon’s exclusion',[l6]);A('a.pappa','Horayot 10a:17','רב פפא אמר','רב פפא','speaker','Alternative interpretation of Shimon’s exclusion',[l7])
E('e.zav.distinction','Horayot 10a:17','לא אם אמרת בזב שכן אין מטמא באונס תאמר בנגעים שמטמאין באונס',l4,l2,'objection');E('e.lesions.proof','Horayot 10a:17','תלמוד לומר',l5,l1,'support')
E('e.rava.answer','Horayot 10a:17','רבא אמר פרט לנגעי רוחות',l6,ql,'answer');E('e.pappa.answer','Horayot 10a:17','רב פפא אמר פרט לנגעי כשפים',l7,ql,'answer')
E('e.rava.qualify','Horayot 10a:17','רבא אמר פרט לנגעי רוחות',l6,d4,'qualification');E('e.pappa.qualify','Horayot 10a:17','רב פפא אמר פרט לנגעי כשפים',l7,d4,'qualification')
h1=C('c.sick.ruler','Horayot 10a:18','תנו רבנן אשר נשיא יחטא פרט לחולה','The baraita excludes a sick ruler.',conditions=['Meaning of sick clarified below'],status='Unqualified surface wording challenged; narrowed to leprous ruler')
qh=Q('q.sick.ruler','Horayot 10a:18','משום דהוה ליה חולה אידחי ליה מנשיאותיה','Does ordinary illness remove him from rulership?')
h2=C('c.leprous.ruler','Horayot 10a:18','אמר רב אבדימי בר חמא פרט לנשיא שנצטרע','Rav Avdimi bar Hama specifies a ruler who became leprous.',holder='רב אבדימי בר חמא',q=qh,status='Local resolution of the baraita’s sick-ruler expression')
h3=C('c.king.leprosy.verse','Horayot 10a:18',"וינגע ה' את המלך ויהי מצורע עד יום מותו וישב בבית החפשית ויותם בן המלך על הבית",'The cited verse describes the king’s leprosy, separate dwelling, and Jotham’s responsibility over the house.',holder='scriptural quotation',unc=['No external historical identification supplied; quotation preserved as this edition gives it.'])
h4=C('c.king.servant','Horayot 10a:18','מדקאמר בבית החפשית מכלל דעד השתא עבד הוה','The designation free house implies that until then the ruler had been a servant.',holder='anonymous dialectic',unc=['The inference follows the named explanation; the text does not explicitly name a new speaker, so anonymous dialectic is editorial attribution.'])
A('a.sick.baraita','Horayot 10a:18','תנו רבנן','רבנן','collective','Baraita’s exclusion',[h1],candidates=['anonymous baraita']);A('a.avdimi','Horayot 10a:18','אמר רב אבדימי בר חמא','רב אבדימי בר חמא','speaker','Explanation of illness',[h2])
E('e.sick.challenge','Horayot 10a:18','משום דהוה ליה חולה אידחי ליה מנשיאותיה',qh,h1,'objection');E('e.sick.resolve','Horayot 10a:18','פרט לנשיא שנצטרע',h2,qh,'answer');E('e.sick.qualify','Horayot 10a:18','פרט לנשיא שנצטרע',h2,h1,'qualification');E('e.sick.proof','Horayot 10a:18','שנאמר',h3,h2,'support');E('e.king.service','Horayot 10a:18','מדקאמר בבית החפשית',h4,h3,'support')
n1=C('c.ship.travel','Horayot 10a:19',"כי הא דר' גמליאל ורבי יהושע הוו אזלי בספינתא",'Rabban/Rabbi Gamliel and Rabbi Yehoshua travelled by ship.',holder='anonymous narrator',unc=['Source surface ר\' גמליאל; no normalized title forced.'])
n2=C('c.ship.provisions','Horayot 10a:19',"בהדי דר' גמליאל הוה פיתא בהדי רבי יהושע הוה פיתא וסולתא",'Gamliel carried bread; Yehoshua carried bread and fine flour.',holder='anonymous narrator')
n3=C('c.ship.shortage','Horayot 10a:19',"שלים פיתיה דר' גמליאל סמך אסולתיה דרבי יהושע",'When Gamliel’s bread ran out he relied on Yehoshua’s fine flour.',holder='anonymous narrator')
qs=Q('q.ship.foresight','Horayot 10a:19','אמר ליה מי הוה ידעת דהוה לן עכובא כולי האי דאיתית סולתא','Did you anticipate such a long delay and therefore bring fine flour?',voice='ר\' גמליאל')
n4=C('c.ship.star','Horayot 10a:19','כוכב אחד לשבעים שנה עולה ומתעה את (הספינות) [הספנים]','Yehoshua says a star rises once in seventy years and misleads ships/sailors.',holder='רבי יהושע',q=qs,status='Reported narrative explanation; no external astronomical verification',unc=['Edition retains (הספינות) [הספנים]; both forms preserved in evidence.'])
n5=C('c.ship.precaution','Horayot 10a:19','ואמרתי שמא יעלה ויתעה [אותנו]','Yehoshua brought provisions because he feared that the star might rise and mislead them.',conditions=['Possibility, not claim that the star certainly caused this delay'],holder='רבי יהושע',q=qs)
A('a.ship.question','Horayot 10a:19','אמר ליה מי הוה ידעת',"ר' גמליאל",'speaker','Pronoun-resolved question to Yehoshua',[qs],candidates=["ר' גמליאל"])
A('a.ship.answer','Horayot 10a:19','אמר ליה כוכב אחד','רבי יהושע','speaker','Pronoun-resolved reply to Gamliel',[n4,n5])
E('e.ship.answer','Horayot 10a:19','ואמרתי שמא יעלה ויתעה [אותנו]',n5,qs,'answer');E('e.ship.reason','Horayot 10a:19','כוכב אחד לשבעים שנה עולה',n4,n5,'support')

# Minimal context anchors close the service narrative, without eight-layer context credit.
cx=C('c.context.students','Horayot 10a:20','רבי אלעזר חסמא ורבי יוחנן בן גודגדא שיודעין לשער כמה טפות יש בים ואין להם פת לאכול ולא בגד ללבוש','Yehoshua points to two learned but impoverished students, Rabbi Elazar Hisma and Rabbi Yohanan ben Gudgada.',holder='רבי יהושע',status='Context-only report; no core completion credit')
cu=U('u.context.appointment','Horayot 10a:21','אמר להם כמדומין אתם ששררה אני נותן לכם',"ר' גמליאל",'Question continued in next segment')
ct=C('c.context.service','Horayot 10b:1','עבדות אני נותן לכם','Gamliel describes the appointment as service.',holder="ר' גמליאל",status='Context-only closure of core narrative; no core completion credit')
byid[ct]['evidence'].insert(0,ev('Horayot 10a:21','אמר להם כמדומין אתם ששררה אני נותן לכם'))
E('e.service.analogy','Horayot 10a:19','כי הא',ct,h4,'analogy');E('e.service.closure','Horayot 10b:1','עבדות אני נותן לכם',ct,cu,'answer')

# Explicit zeroes record actual layer-specific absence, not unchecked emptiness.
zero={
('Horayot 9b:12','positions'):'Only beginning of the anonymous redundancy question; the premise position is evidenced also here by its claim, but position evidence is in 10a:1. No distinct complete local position starts here.',
('Horayot 9b:12','edges'):'Split question is represented by multi-segment evidence; no additional semantic relation is asserted wholly in this short opening.',
('Horayot 10a:1','attributions'):'Anonymous Gemara attribution is anchored at גמ׳ in 9b:12; this continuation has no new named attribution or transmission formula.',
('Horayot 10a:3','attributions'):'Continuous anonymous baraita introduced in 10a:2; no new speaker or transmitter appears.',
('Horayot 10a:3','questions'):'שיכול והלא דין introduces a hypothetical inference, encoded as a claim; no separate new question beyond source-basis question in 10a:2.',
('Horayot 10a:4','attributions'):'Anonymous continuation of the baraita; no named holder/transmitter introduced.',
('Horayot 10a:8','attributions'):'Continues baraita introduced in 10a:7; no independent named attribution.',
('Horayot 10a:8','questions'):'Proposed a fortiori derivation, not a fresh information-seeking question; represented as hypothetical claim.',
('Horayot 10a:8','edges'):'Its derivational objection comes in 10a:9 and is anchored there; no additional edge needed here.',
('Horayot 10a:9','attributions'):'Unattributed baraita dialectic, inheriting 10a:7 citation; no new named attribution.',
('Horayot 10a:9','questions'):'לא אם אמרת/תאמר articulate refutation of comparison, recorded as objection and hypothetical possibility rather than a separate unresolved question.',
('Horayot 10a:10','questions'):'Parallel ruling and verse citation; no question formula or independent comparison question required.',
('Horayot 10a:11','attributions'):'Continues anonymous baraita from 10a:10 without named attribution.',
('Horayot 10a:11','questions'):'Hypothetical derivation encoded as claim; not a new question distinct from the prior-sin topic.',
('Horayot 10a:11','edges'):'Refutation is in 10a:12; no further local semantic edge beyond structural continuation.',
('Horayot 10a:12','attributions'):'Unattributed continuation of the baraita; no new holder/transmitter.',
('Horayot 10a:12','questions'):'מה למשיח/תאמר are the objection’s comparative form; captured as challenged claim with objection relation, not an extra question.',
('Horayot 10a:14','claims'):'Repeats baraita’s hypothesis and asks its rationale; no new asserted proposition.',
('Horayot 10a:14','attributions'):'אמר מר refers back to the anonymous baraita; no named authority or independent transmitter identified.',
('Horayot 10a:14','positions'):'Question of rationale and quotation only; no new held position.',
('Horayot 10a:15','questions'):'The rhetorical לאו אמר is part of an answer to 10a:14; no separate question beyond that rationale request.',
}
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
coverage=[]
for ref in core:
    for layer in layers:
        found=[r['id'] for r in records if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==sid(ref) for e in r['evidence'])]
        if layer=='reconciliation':
            rationale='Source-based omission pass completed against full original segment and displayed continuation. Checked clause ends, markup, conditional branches, rejected inferences, speaker scope and relations; retained provisional uncertainty. Context reading separately inventoried, no context core credit.'
        elif found:rationale='Completed source-only '+layer+' pass; records anchored in this original segment. Attribution/positions reflect local argument status, not enduring doctrine.'
        else:
            assert (ref,layer) in zero,(ref,layer)
            rationale=zero[(ref,layer)]
        coverage.append({'segment_id':sid(ref),'layer':layer,'extraction_state':'completed','extraction_result':'records_found' if found else 'none_found_after_pass','record_ids':found,'rationale':rationale})
proposal={'schema_version':'2.0.0-production','tractate':'Horayot','owner':'source-only-reader-349','epoch':1,'source_sha256':job['source']['sha256'],'protocol_sha256':job['common_documents'][0]['sha256'],'schema_sha256':job['common_documents'][1]['sha256'],'execution':{'route':'interactive_agent','agent_id':'/root/blind_horayot349','model_id':None},'records':records,'coverage':coverage,'open_tails':[r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed']}
def write(name,data):
    p=ROOT/name
    with p.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return sha(p.read_bytes())

# Mechanics checked independently of the semantic extraction. Never certify semantics.
import jsonschema
jsonschema.Draft202012Validator(json.loads(Path(job['common_documents'][1]['path']).read_text())).validate(proposal)
source_map={sid(ref):txt(ref) for ref in refs}
for r in records:
    for e in r['evidence']: assert source_map[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
    for link in r['links']: assert link in byid
    c=r['content']
    if r['layer']=='positions':
        assert byid[c['claim_id']]['layer']=='claims'
        if c['question_id'] is not None:assert byid[c['question_id']]['layer']=='questions'
    if r['layer']=='edges':
        allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
        assert byid[c['source_id']]['layer'] in allowed and byid[c['target_id']]['layer'] in allowed
for cov in coverage:
    for id in cov['record_ids']:
        assert byid[id]['layer']==cov['layer'] or cov['layer']=='reconciliation'
        assert any(e['segment_id']==cov['segment_id'] for e in byid[id]['evidence'])
for ref in core:
    intervals=sorted((e['start_char'],e['end_char']) for r in records if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid(ref))
    cursor=0
    for a,b in intervals:assert a==cursor;cursor=b
    assert cursor==len(txt(ref))
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160
assert set(proposal['open_tails'])=={r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'}
for entry in job['source_coordinates']:assert sha(txt(entry['ref']).encode())==entry['text_sha256']
write('INITIAL_READING.json',proposal)
write('READ_INVENTORY.json',{'artifact_kind':'source_only_read_inventory','core_refs':core,'context_only_refs':[r for r in refs if r not in core],'source_segments':[{'ref':r,'source_index':coord(r),'segment_id':sid(r),'text_sha256':sha(txt(r).encode()),'characters':len(txt(r)),'role':'core' if r in core else 'context'} for r in refs],'actual_unique_source_refs_read':43,'full_eight_layer_core_refs':20,'explicit_core_layer_cells':160,'full_eight_layer_context_refs':0,'context_core_credit':0,'context_annotation_refs':['Horayot 9b:11','Horayot 10a:20','Horayot 10a:21','Horayot 10b:1'],'chronology':'43 first reads before prospective authorization; paused; resumed by explicit parent message. Completion credit arises from resumed layer work, not prior reads automatically.','additional_source_refs_read':[]})
write('EXPOSURE_INITIAL.json',{'artifact_kind':'source_only_exposure','agent_id':'/root/blind_horayot349','model_id':None,'allowed_inputs':[str(JOB),*[d['path'] for d in job['common_documents']],str(source_path)],'disallowed_material_read':[],'self_report_limits':'This exposure report is a declaration, not independently established tool telemetry. No semantic certification, human review, producer comparison or acceptance is claimed.','chronology':'Initial 43 source reads predate prospective authorization. Pause and resume checkpoints retained byte-identical. No backdating or retroactive authorization claimed.','source_metadata':{k:source[k] for k in ['title','versionTitle','versionSource','license','versionNotes']},'uncertainty':['Title of Gamliel kept at source surface rather than forcing normalization.','No astronomical identification supplied for seventy-year star.','רוחות remains literal; no forced physical/metaphysical interpretation.','Bare anonymous attribution of final inference in 10a:18 remains uncertain.','Owner and epoch are source-only proposal labels, not claims of production lane ownership.'],'preliminary_interpretation_message_preserved':'Parent collaboration message before pause remains original; no alteration or replacement.'})
write('VALIDATION_INITIAL.json',{'artifact_kind':'mechanical_validation','recorded_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':['Pinned neutral job/source/four common file hashes','All 20 pinned core text hashes','Draft 2020-12 common schema','Exact original Unicode-codepoint evidence slices','Unique IDs and all links/typed foreign keys','Graph endpoint layer constraints','20 exact primary partitions including markup','160 distinct core layer cells','Coverage evidence/layer correspondence','open_tails exactly active nonclosed structure IDs'],'record_count':len(records),'layer_record_counts':{l:sum(r['layer']==l for r in records) for l in layers[:-1]},'core_cells':160,'limits':['Independent local mechanical validator, not the production runner or replay.','Does not certify semantic accuracy, completeness, scholarly authority, eligibility or production ownership.','No producer comparison performed.','No context eight-layer completion credit.']})
files=[p for p in ROOT.iterdir() if p.is_file()]
write('IMMUTABLE_MANIFEST_INITIAL.json',{'artifact_kind':'initial_source_only_freeze_manifest','recorded_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'job_id':job['job_id'],'source_sha256':job['source']['sha256'],'files':[{'file':p.name,'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(files)],'policy':'Initial files immutable; any future corrections must be additive versioned records with supersedes. No producer comparison yet. Manifest excludes itself.'})
print(json.dumps({'records':len(records),'coverage':len(coverage),'manifest_sha256':sha((ROOT/'IMMUTABLE_MANIFEST_INITIAL.json').read_bytes())}))
