import json, hashlib, pathlib, re, collections
import jsonschema

BASE=pathlib.Path(__file__).parent
JOB=BASE.parent/'jobs/bavli_arakhin_next273.json'
sha=lambda b: hashlib.sha256(b).hexdigest()
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB.read_bytes())=='2ab7404ee63815ff7e2a57726b0edbf88415b9dcabd50e3fd9911bf6d2006cfe'
inputs=[{'path':str(JOB),'sha256':sha(JOB.read_bytes()),'purpose':'neutral scope and pins'}]
docs={}
for d in j['common_documents']:
    p=pathlib.Path(d['path']); assert sha(p.read_bytes())==d['sha256']
    docs[p.name]=p.read_text(encoding='utf-8-sig')
    inputs.append(dict(d,purpose='common neutral instructions/schema'))
src=pathlib.Path(j['source']['path']); assert sha(src.read_bytes())==j['source']['sha256']
original=json.loads(src.read_text(encoding='utf-8-sig')); texts=original['text']
inputs.append(dict(j['source'],purpose='pinned original corpus; displayed only 44 minimum context refs'))
def txt(ref):
    m=re.fullmatch(r'Arakhin (\d+)([ab]):(\d+)',ref)
    return texts[int(m[1])*2-(2 if m[2]=='a' else 1)][int(m[3])-1]
for c in j['source_coordinates']:
    assert txt(c['ref'])==texts[c['source_index'][0]][c['source_index'][1]]
    assert sha(txt(c['ref']).encode())==c['text_sha256']
def ref(s): return 'Arakhin '+s
def ev(s,q=None):
    r=ref(s); t=txt(r); q=t if q is None else q; a=t.index(q)
    return {'segment_id':r,'start_char':a,'end_char':a+len(q),'quote':q}
records=[]; ids={}
def add(key,layer,evidence,content,origin='source_paraphrase',uncertainty=None,links=None):
    rid='blind273.'+key
    assert rid not in ids
    o={'id':rid,'layer':layer,'evidence':evidence,'content':content,'origin':origin,'uncertainty':uncertainty or [],'links':links or []}
    records.append(o); ids[rid]=o; return rid
def structure(key,ss,title,boundary='closed'):
    return add(key,'structure',[ev(s) for s in ss],{'title':title,'primary':True,'boundary':boundary,'legacy_ids':[]})
structure('s13',['5b:13'],'Rabbi Yehuda explains his inclusion/exclusion reading; earlier exposition at 5b:12','open_left')
structure('s14_16',['5b:14','5b:15','5b:16'],'Rava separately evaluates rulings and rationales')
structure('s17_20',['5b:17','5b:18','5b:19','5b:20'],'Challenge from Ezra; burial answer challenged and replaced')
structure('s1_4',['6a:1','6a:2','6a:3','6a:4'],'Contradictory donations traditions distinguished; monarchy exception')
structure('s5_9',['6a:5','6a:6','6a:7','6a:8','6a:9'],'Gentile terumah intention and dedicated beam analogy')
structure('s10_12',['6a:10','6a:11','6a:12'],'Permitted use of charity money: initial restrictions challenged','open_right')
structure('s13_16context',['6a:13','6a:14','6a:15','6a:16'],'Context: baraita support, alternate transmission and collector qualification','open_right')
structure('s6b1context',['6b:1'],'Context: Rabbi Yannai exception to collector restriction')

def C(key,s,q,p,holder='anonymous discussion',mode='asserted',cond=None,status=None,chain=None,unc=None):
    evidence=[ev(s,q)]; chain=chain or []
    u=add('u_'+key,'utterances',evidence,{'textual_voice':holder,'discourse_role':mode+' proposition in local argument','composition':'atomic'},uncertainty=unc)
    c=add('c_'+key,'claims',evidence,{'proposition':p,'conditions':cond or [],'scope':ref(s)+'; local sugya only','assertion_mode':mode},uncertainty=unc,links=[u])
    role='anonymous' if holder.startswith('anonymous') else ('collective' if holder in ['baraita','Mishnah'] else 'position_holder')
    a=add('a_'+key,'attributions',evidence,{'surface':holder,'role':role,'candidates':[holder],'scope':c,'transmission_chain':chain},uncertainty=unc,links=[c,u])
    for n,tr in enumerate(chain[:-1]):
        add('tr_'+key+str(n),'attributions',evidence,{'surface':tr,'role':'transmitter','candidates':[tr],'scope':c,'transmission_chain':chain},links=[c,u])
    po=add('p_'+key,'positions',evidence,{'holder_candidates':[holder],'claim_id':c,'question_id':None,'conditions':cond or [],'local_status':status or mode+' locally; not a practical-halakhic ruling'},uncertainty=unc,links=[c,a])
    return c
def Q(key,s,q,form,cond=None,origin='explicit'):
    return add('q_'+key,'questions',[ev(s,q)],{'formulation':form,'question_origin':origin,'conditions':cond or [],'answer_set_status':'partial'},origin='editorial_inference' if origin!='explicit' else 'source_paraphrase')
def E(key,s,q,source,target,relation,explicit=True):
    return add('e_'+key,'edges',[ev(s,q)],{'source_id':source,'target_id':target,'relation':relation,'explicitness':'source_explicit' if explicit else 'editorial_reconstruction'},origin='source_paraphrase' if explicit else 'editorial_inference',links=[source,target])

q13=Q('13','5b:13','מפני מה אני אומר עובד כוכבים מעריך ולא נערך','Why does Rabbi Yehuda include a gentile as valuer but exclude him as one valued?')
c13a=C('13a','5b:13','עובד כוכבים מעריך ולא נערך','A gentile may pronounce an erekh but is not subject to an erekh.','רבי יהודה')
c13b=C('13b','5b:13','מפני שריבה הכתוב במעריכין יותר מבנערכין','Scripture includes more in the class of valuers than in the class of those valued.','רבי יהודה')
c13c=C('13c','5b:13','שהרי טומטום ואנדרוגינוס מעריכין אבל לא נערכין','Tumtum and androgynos pronounce valuations but are not valued by the erekh schedule.','רבי יהודה')
E('13answer','5b:13',None,c13b,q13,'answer');E('13proof','5b:13',None,c13c,c13b,'support')
c14a=C('14a','5b:14','הלכתיה דרבי מאיר מסתברא','Rabbi Meir’s ruling is reasonable.','רבא',status='Initial evaluation; Ezra rationale later explained differently at 5b:20')
c14b=C('14b','5b:14','טעמיה לא מסתברא','Rabbi Meir’s stated rationale is not reasonable.','רבא')
c14c=C('14c','5b:14','טעמא דרבי יהודה מסתברא','Rabbi Yehuda’s rationale is reasonable.','רבא')
c14d=C('14d','5b:14','הלכתיה לא מסתברא','Rabbi Yehuda’s ruling is not reasonable.','רבא',status='Initial evaluation; cited Ezra objection later explained differently')
c15a=C('15a','5b:15','הלכתיה דרבי מאיר מסתברא דכתיב (עזרא ד, ג) לא לכם ולנו לבנות (את) בית אלהינו','The exclusion from building God’s house supports Rabbi Meir’s ruling.','רבא',mode='challenged',status='Initial scriptural argument; 5b:20 gives a different reason for the exclusion')
c15b=C('15b','5b:15','שאני חרש שוטה וקטן דלאו בני דעה נינהו','Deaf-mute, mentally incompetent person and minor differ because they lack legal understanding.','רבא')
E('15support','5b:15',None,c15a,c14a,'support');E('15reason','5b:15',None,c15b,c14b,'support')
c16a=C('16a','5b:16','טעמא דרבי יהודה מסתברא דקא מייתי ליה מטומטום ואנדרוגינוס דאף על גב דבני דעה נינהו מעטינהו רחמנא','Tumtum and androgynos have understanding yet Scripture excludes them from being valued; this supports Rabbi Yehuda’s rationale.','רבא')
c16b=C('16b','5b:16','הלכתיה לא מסתברא דכתיב לא לכם ולנו לבנות (את) בית אלהינו','The building exclusion is an objection to Rabbi Yehuda’s ruling.','רבא',mode='challenged',status='Argument later answered by Rava at 5b:20')
E('16reason','5b:16',None,c16a,c14c,'support');E('16objection','5b:16',None,c16b,c13a,'objection')
q17=Q('17','5b:17','ורבי יהודה האי לא לכם ולנו מאי עביד ליה','How does Rabbi Yehuda account for the verse excluding the others from building?')
c17=C('17','5b:17','אמר רב חסדא אמר אבימי וערכו נגנז','The gentile’s valuation payment is put away.','אבימי',mode='rejected',chain=['רב חסדא','אבימי'],status='Answer rejected through 5b:18–20; not Rabbi Yehuda speaking directly')
E('17answer','5b:17',None,c17,q17,'answer')
q18=Q('18','5b:18','אלא מעתה לא ימעלו בו','If it is put away, should misuse of it not be exempt from meilah?')
c18a=C('18a','5b:18','אלא מעתה לא ימעלו בו','The burial explanation would imply that meilah does not apply.','anonymous discussion','hypothetical',status='Consequence used to refute the preceding explanation')
c18b=C('18b','5b:18','דתנן חמש חטאות המתות ומעות ההולכות לים המלח לא נהנין ולא מועלין','The five sin offerings left to die and money destined for the Dead Sea may not be benefited from and are not subject to meilah.','Mishnah')
E('18proof','5b:18',None,c18b,c18a,'analogy');E('18obj','5b:18',None,c18a,c17,'objection')
q19=Q('19','5b:19','אלמה תניא גבי קדשי עובדי כוכבים','Why then does the baraita impose meilah on gentile Temple-maintenance consecrations?')
c19a=C('19a','5b:19','במה דברים אמורים בקדשי מזבח','The previously implied exemption is limited to altar sanctities.','baraita',cond=['Gentile consecrations'],unc=['The antecedent prohibition/exemption is supplied by the question and local contrast, not fully quoted in this segment.'])
c19b=C('19b','5b:19','אבל בקדשי בדק הבית מועלין בהן','Gentile consecrations for Temple maintenance are subject to meilah.','baraita')
E('19obj','5b:19',None,c19b,c18a,'objection');E('19refute','5b:19',None,c19b,c17,'objection')
c20=C('20','5b:20','אלא אמר רבא משום רפיון ידים הוא דכתיב (עזרא ד, ד) ויהי עם הארץ מרפין ידי עם יהודה ומבהלים אותם לבנות:','The exclusion in Ezra concerns discouraging or obstructing the builders.','רבא',status='Replacement explanation introduced by אלא; does not explicitly retract every part of the earlier evaluations')
E('20answer','5b:20',None,c20,q17,'answer');E('20correct','5b:20',None,c20,c17,'correction');E('20qual','5b:20',None,c20,c16b,'qualification')
c1a=C('1a','6a:1','תנא חדא עובד כוכבים שהתנדב נדבה לבדק הבית מקבלים הימנו','A gentile’s Temple-maintenance donation is accepted.','baraita',mode='reconciled',status='Qualified at 6a:2–3 by stage and identifiable character')
c1b=C('1b','6a:1','ותניא אידך אין מקבלין','Another baraita says it is not accepted.','baraita',mode='reconciled',status='Qualified at 6a:2–3 by stage and identifiable character')
q1=Q('1','6a:1',None,'How can the acceptance and nonacceptance baraitot be reconciled?',origin='editorial_reconstruction')
E('1conflict','6a:1',None,c1b,c1a,'objection')
c2=C('2','6a:2',None,'The traditions concern different stages: beginning and end.','רבי יוחנן',mode='reconciled',chain=['רבי אילא','רבי יוחנן'],status='Explicit noncontradiction; assignment made from 6a:3, not name/order')
E('2answer','6a:2',None,c2,q1,'answer')
c3a=C('3a','6a:3','בתחילה אפילו מים ומלח אין מקבלין מהם','At the beginning even water and salt are not accepted.','רבי יוחנן',cond=['Beginning of construction'],chain=['רבי אסי','רבי יוחנן'])
c3b=C('3b','6a:3','בסוף דבר המסויים אין מקבלין','At the end an identifiable item is not accepted.','רבי יוחנן',cond=['End stage','Identifiable item'],chain=['רבי אסי','רבי יוחנן'])
c3c=C('3c','6a:3','דבר שאינו מסויים מקבלין','An item that is not identifiable is accepted.','רבי יוחנן',cond=['End stage','Nonidentifiable item'],chain=['רבי אסי','רבי יוחנן'])
q3=Q('3','6a:3','היכי דמי דבר המסויים','What counts as an identifiable item?')
c3d=C('3d','6a:3','אמר רב יוסף כגון אמה כליא עורב','An amah kalya orev is an example of an identifiable item.','רב יוסף')
E('3example','6a:3',None,c3d,q3,'answer');E('3dist','6a:3',None,c3a,c1b,'qualification');E('3dist2','6a:3',None,c3c,c1a,'qualification');E('3support','6a:3',None,c3b,c2,'support')
q4=Q('4','6a:4','מתיב רב יוסף (נחמיה ב, ח) ואיגרת אל אסף שומר הפרדס אשר למלך וגו\'','How does the request to the king’s keeper of the forest accord with nonacceptance?')
c4a=C('4a','6a:4','מתיב רב יוסף (נחמיה ב, ח) ואיגרת אל אסף שומר הפרדס אשר למלך וגו\'','The letter to Asaph is raised as a counterexample.','רב יוסף',mode='challenged',status='Objection answered by distinguishing the monarchy')
c4b=C('4b','6a:4','אמר ליה אביי שאני מלכותא דלא הדרא ביה','The monarchy differs because it does not retract.','אביי',cond=['Royal donation'])
c4c=C('4c','6a:4','דאמר שמואל אי אמר מלכותא עקרנא טורי עקר טורי ולא הדר ביה:','If the monarchy declares it will uproot mountains it does so and does not retract.','שמואל',mode='conditional',cond=['Royal declaration'],chain=['אביי','שמואל'])
E('4obj','6a:4',None,c4a,c3b,'objection');E('4answer','6a:4',None,c4b,q4,'answer');E('4proof','6a:4',None,c4c,c4b,'support')
c5a=C('5a','6a:5','עובד כוכבים שהפריש תרומה מכריו בודקין אותו','A gentile who separates terumah from his grain heap is examined as to intention.','רב',chain=['רב יהודה','רב'])
c5b=C('5b','6a:5','אי בדעת ישראל הפרישה תינתן לכהן','If separated with Israel’s intention, it is given to a priest.','רב',mode='conditional',cond=['Intention of Israel'],chain=['רב יהודה','רב'])
c5c=C('5c','6a:5','ואם לאו טעונה גניזה','Otherwise it requires putting away.','רב',mode='conditional',cond=['Not with Israel’s intention'],chain=['רב יהודה','רב'])
c5d=C('5d','6a:5','חיישינן שמא בלבו לשמים','There is concern that in his mind it is dedicated to Heaven.','רב',chain=['רב יהודה','רב'],unc=['Concluding reason is in the reported unit; exact redactional voice not separately explicit.'])
E('5reason','6a:5',None,c5d,c5c,'support')
c6a=C('6a','6a:6','עובד כוכבים שהתנדב קורה ושם כתוב עליה בודקין אותו','One examines a gentile who donates a beam bearing the divine name.','baraita')
c6b=C('6b','6a:6','אם אמר בדעת ישראל הפרשתיה יגוד וישתמש במותר','If he says it was dedicated with Israel’s intention, cut away the inscription and use the remainder.','baraita',mode='conditional',cond=['Beam bears name','Donor declares Israel’s intention'])
c6c=C('6c','6a:6','ואם לאו טעונה גניזה','Otherwise the beam must be put away.','baraita',mode='conditional',cond=['Not Israel’s intention'])
c6d=C('6d','6a:6','חיישינן שמא בלבו לשמים','Concern about inward dedication to Heaven explains putting the beam away.','baraita')
q6=Q('6','6a:6','מיתיבי','Does the beam baraita undermine the terumah requirement?',origin='explicit')
E('6reason','6a:6',None,c6d,c6c,'support')
c7=C('7','6a:7',None,'The apparent implication is that burial is needed only when the name is inscribed; without it burial would not be required.','anonymous discussion',mode='rejected',status='Inference raised as objection and denied at 6a:8')
E('7obj','6a:7',None,c7,c5c,'objection');E('7infer','6a:7',None,c7,c6c,'qualification',False)
c8a=C('8a','6a:8','הוא הדין דאע"ג דאין שם כתוב עליה נמי בעיא גניזה','Even without an inscription the beam also requires putting away.','anonymous discussion',cond=['Donor did not dedicate with Israel’s intention'])
c8b=C('8b','6a:8','והא קמ"ל דאע"ג דשם כתוב עליה יגוד וישתמש במותר','The novelty is that even with an inscription one may cut it away and use the remainder.','anonymous discussion',cond=['Dedication with Israel’s intention'])
c8c=C('8c','6a:8','דשם שלא במקומו לאו קדוש','A divine name outside its proper place does not confer sanctity on the surrounding material.','anonymous discussion',unc=['Paraphrase restricted by the next Mishnah: the cut-out inscription itself is put away. Not license to destroy the name.'])
E('8reject','6a:8',None,c8a,c7,'correction');E('8answer','6a:8',None,c8a,q6,'answer');E('8reason','6a:8',None,c8c,c8b,'support')
c9=C('9','6a:9',None,'If the name is written on utensil handles or bed legs, cut the inscription out and put it away.','Mishnah')
E('9proof','6a:9',None,c9,c8c,'support')
c10a=C('10a','6a:10','אמר רב נחמן אמר רבה בר אבהו האומר סלע זו לצדקה מותר לשנותה','One who designates this sela for charity may change/use it.','רבה בר אבהו',chain=['רב נחמן','רבה בר אבהו'],status='Initial transmission; 6a:15 adds Rav in another version; collector limit at 6a:16')
c10b=C('10b','6a:10','סבור מינה לעצמו אין לאחר לא','The initial understanding permits it for oneself but not for another.','anonymous initial interpreters',mode='rejected',status='Superseded by Rabbi Yohanan’s explicit both-cases ruling')
c10c=C('10c','6a:10','איתמר אמר רב אמי אמר רבי יוחנן בין לעצמו בין לאחר','Permission applies both for oneself and for another.','רבי יוחנן',chain=['רב אמי','רבי יוחנן'])
E('10limit','6a:10',None,c10b,c10a,'qualification');E('10correct','6a:10',None,c10c,c10b,'correction')
c11a=C('11a','6a:11','אמר רבי זעירא לא שנו אלא דאמר עלי','The permission was taught only when the donor said upon me.','רבי זעירא',mode='rejected',cond=['Said עלי'],status='Restriction challenged and rejected at 6a:12')
c11b=C('11b','6a:11','אבל אמר הרי זו בעינא בעי למיתבה','If the donor said this, he must give this very coin.','רבי זעירא',mode='rejected',cond=['Said הרי זו'],status='Restriction rejected at 6a:12')
E('11limit','6a:11',None,c11a,c10a,'qualification')
q12=Q('12','6a:12','מתקיף לה רבא אדרבה איפכא מיסתברא','Would the opposite distinction not be more reasonable?')
c12a=C('12a','6a:12','אמר זו משתמש בה כי היכי דליחייב באחריותה','For this coin, using it would make him responsible for replacing it, supporting permission.','רבא',mode='hypothetical',cond=['Said זו'],status='Counterproposal inside objection, not final distinction')
c12b=C('12b','6a:12','אבל אמר עלי לא','By that reversed reasoning, upon me would not permit use.','רבא',mode='hypothetical',cond=['Said עלי'],status='Counterproposal abandoned in favor of no distinction')
c12c=C('12c','6a:12','אלא לא שנא:','There is no distinction between upon me and this for permission to use the charity coin.','רבא',mode='asserted',status='Local conclusion; supported at 6a:13–15 and subject to collector limit at 6a:16',unc=['Conclusion follows Rava’s objection; no fresh speaker formula before אלא.'])
E('12obj','6a:12',None,c12a,c11b,'objection');E('12obj2','6a:12',None,c12b,c11a,'objection');E('12correct','6a:12',None,c12c,c11a,'correction');E('12resolve','6a:12',None,c12c,q12,'local_resolution')

# Context retained for local resolution; never core credit.
q13c=Q('context13','6a:13','מאי קאמר לא נדר ולא הקדש צדקה','What does the baraita mean by its wording about vow, consecration and charity?')
c13ctx=C('context13','6a:13','נדר צדקה ואין הקדש צדקה','The baraita has the compressed formulation that charity is a vow and not consecration.','baraita',status='Explained by the anonymous discussion at 6a:14')
c14ctxa=C('context14a','6a:14','צדקה הרי היא {דברים כג } בבל תאחר','Charity is subject to the prohibition of delaying payment.','anonymous discussion')
c14ctxb=C('context14b','6a:14','דאילו הקדש אסור לאשתמושי ביה ואילו צדקה שרי לאשתמושי ביה','Consecrated property is forbidden to use, whereas charity money is permitted to use.','anonymous discussion',status='Interpretation supporting Rava; still subject to collector limitation')
E('context14answer','6a:14',None,c14ctxb,q13c,'answer');E('context14support','6a:14',None,c14ctxb,c12c,'support')
c15ctx=C('context15','6a:15','אמר רב נחמן אמר רבה בר אבוה אמר רב האומר סלע זו לצדקה מותר לשנותה בין לעצמו בין לאחר בין אמר עלי בין אמר הרי זו:','In the alternate version Rav permits changing the charity coin for oneself or another, whether saying upon me or this.','רב',chain=['רב כהנא','רב זביד מנהרדעא','רב נחמן','רבה בר אבוה','רב'],status='Rav Kahana reports Rav Zevid’s contrasting version; initial 6a:10 chain is preserved separately',unc=['Outer exchange: Kahana reports telling the teaching before Zevid; Zevid reports how his group transmits it. Chain records reporting route, not proof every adjacent pair directly learned from each other.'])
E('context15parallel','6a:15',None,c15ctx,c10a,'qualification');E('context15support','6a:15',None,c15ctx,c12c,'support')
c16ctxa=C('context16a','6a:16','עד שלא באתה ליד גבאי מותר לשנותה','Before reaching the collector the designated charity coin may be changed.','baraita',cond=['Before collector receives it'])
c16ctxb=C('context16b','6a:16','משבאתה ליד גבאי אסור לשנותה','After reaching the collector it may not be changed.','baraita',cond=['After collector receives it'])
E('context16qual','6a:16',None,c16ctxb,c12c,'qualification')
c6b1=C('context6b1','6b:1',None,'Rabbi Yannai borrowed and repaid; his case differs because delay benefits the poor through his obtaining additional gifts.','anonymous discussion',cond=['Poor benefit from his delay and fundraising'],status='Specific exception to collector rule, not a blanket removal')
E('context6b1','6b:1',None,c6b1,c16ctxb,'qualification')
E('continuation1','6a:13',None,'blind273.s10_12','blind273.s13_16context','continuation')
E('continuation2','6b:1',None,'blind273.s13_16context','blind273.s6b1context','continuation')

layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
coverage=[]
reconcile={
'5b:13':'Checked the question, claimed class inclusion, example, and inherited Rabbi Yehuda scope from 5b:12.',
'5b:14':'Separated all four evaluations; did not collapse ruling into rationale or Rabbi Meir into Rabbi Yehuda.',
'5b:15':'Checked Ezra support and lack-of-understanding objection; later Ezra reinterpretation retained.',
'5b:16':'Checked intelligent-but-excluded example and scriptural objection separately.',
'5b:17':'Checked explicit question and Rav Chisda transmitting Avimi; rejection retained.',
'5b:18':'Checked hypothetical consequence and quoted Mishnah; objection not maintained holding.',
'5b:19':'Checked altar/maintenance contrast and antecedent uncertainty; not unconditional exemption.',
'5b:20':'Checked אלא replacement and Ezra reason; no invented global retraction.',
'6a:1':'Preserved both baraitot and reconciled conditions rather than declaring contradiction final.',
'6a:2':'Separated Ila transmitter and Yohanan authority; beginning/end mapping uses following text.',
'6a:3':'Checked all three conditional rules, explicit question, and Rav Yosef example; Asi is not Rav.',
'6a:4':'Checked Yosef objection, Abaye answer, quoted Shmuel conditional; no Rav/Shmuel dispute.',
'6a:5':'Checked inspection, both outcomes, concern and Rav Yehuda→Rav transmission.',
'6a:6':'Checked inspection, conditions, cut/use rule and burial rule; baraita objection distinguished from Rav.',
'6a:7':'Checked negative inference and its rejection in next segment.',
'6a:8':'Checked burial without inscription, novelty with inscription, and narrow name-sanctity reason.',
'6a:9':'Checked cut-and-bury proof; inscription itself remains protected.',
'6a:10':'Checked initial chain, rejected self-only reading, and Ami→Yohanan both-cases correction; later Rav chain kept as alternate context.',
'6a:11':'Checked both forms and local rejection; Zeira restriction not final law.',
'6a:12':'Checked counterproposal on each form and no-distinction conclusion; read support, alternate transmission, collector restriction and exception through 6b:1.'}
for r in j['core_refs']:
    for layer in layers:
        rr=[o['id'] for o in records if (o['layer']==layer or layer=='reconciliation') and any(e['segment_id']==r for e in o['evidence'])]
        coverage.append({'segment_id':r,'layer':layer,'extraction_state':'completed','extraction_result':'records_found' if rr else 'none_found_after_pass','record_ids':rr,'rationale':reconcile[r.split(' ',1)[1]] if layer=='reconciliation' else ('Source-only pass; exact evidence records attached.' if rr else 'Read this segment and local continuation; no additional explicit or necessary reconstructed '+layer+' record found.')})
proposal={'schema_version':'2.0.0-production','tractate':'Arakhin','owner':'source-only-independent-reader-metadata','epoch':1,'source_sha256':j['source']['sha256'],'protocol_sha256':j['common_documents'][0]['sha256'],'schema_sha256':j['common_documents'][1]['sha256'],'execution':{'route':'interactive_agent','agent_id':'/root/blind_arakhin273','model_id':None},'records':records,'coverage':coverage,'open_tails':[o['id'] for o in records if o['layer']=='structure' and o['content']['boundary']!='closed']}
jsonschema.Draft202012Validator(json.loads(docs['schema.json'])).validate(proposal)
for o in records:
    for e in o['evidence']:
        assert txt(e['segment_id'])[e['start_char']:e['end_char']]==e['quote']
    assert all(k in ids for k in o['links'])
    c=o['content']
    if o['layer']=='positions':
        assert ids[c['claim_id']]['layer']=='claims'
        assert c['question_id'] is None or ids[c['question_id']]['layer']=='questions'
    if o['layer']=='edges':
        allowed=['structure'] if c['relation']=='continuation' else ['claims','utterances','questions','positions']
        assert ids[c['source_id']]['layer'] in allowed and ids[c['target_id']]['layer'] in allowed
for r in j['core_refs']:
    spans=sorted((e['start_char'],e['end_char']) for o in records if o['layer']=='structure' and o['content']['primary'] for e in o['evidence'] if e['segment_id']==r)
    at=0
    for a,b in spans: assert a==at; at=b
    assert at==len(txt(r))
assert len(coverage)==160 and len(set((c['segment_id'],c['layer']) for c in coverage))==160
for c in coverage:
    for rid in c['record_ids']:
        o=ids[rid]; assert c['layer']=='reconciliation' or c['layer']==o['layer']
        assert any(e['segment_id']==c['segment_id'] for e in o['evidence'])
assert set(proposal['open_tails'])=={o['id'] for o in records if o['layer']=='structure' and o['content']['boundary']!='closed'}

def save(name,obj):
    p=BASE/name
    with p.open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
save('initial_reading.json',proposal)
save('exposure_declaration.json',{'artifact_kind':'source_only_exposure_declaration','job_id':j['job_id'],'inputs_accessed':inputs,'source_refs_read':j['minimum_context_refs'],'core_refs':j['core_refs'],'context_only_refs':[r for r in j['minimum_context_refs'] if r not in j['core_refs']],'additional_source_refs':[],'other_access':'Python jsonschema package availability/version checked; own authored build_reading.py and generated artifacts for mechanical validation. No repository histories, handoff, producer annotations, other review artifacts or external sources read. Parent assignment and system/developer/user instructions received.','blindness_scope':'20 assigned cores relative to producer labels; source-only initial reading frozen before any comparison','source_metadata':{k:v for k,v in original.items() if k in ['title','versionTitle','versionSource','language','license']},'limitations':['AI provisional, unreviewed, not human scholarly certification, not ML eligible.','Model identity not independently observed and recorded null; no unavailable telemetry claimed.','Owner/epoch are schema placeholders, not production authority.','Only scoped mechanical validation, not production runner replay or acceptance.']})
save('validation.json',{'job_id':j['job_id'],'result':'PASS','checks':['Pinned job, 4 common inputs and original corpus SHA256','20 individual source coordinate text hashes','Draft 2020-12 schema','All literal evidence Unicode codepoint half-open offsets','Unique record IDs and active links/typed FKs','Edge endpoint types under neutral graph contract','Exact open_tails set','Exact nonoverlapping primary partitions of 20 cores','160 unique core/layer coverage cells and evidence membership','Source-based omission pass recorded per core'],'counts':{'cores':20,'minimum_context_including_cores':44,'context_only':24,'coverage_cells':len(coverage),'records_by_layer':dict(collections.Counter(o['layer'] for o in records))},'limits':'Mechanical checks do not establish scholarly accuracy. Context is not core credit; no production comparison performed.'})
names=['initial_reading.json','exposure_declaration.json','validation.json','build_reading.py']
save('FREEZE_MANIFEST.json',{'job_id':j['job_id'],'state':'source_only_frozen_before_comparison','files':[{'path':str(BASE/n),'sha256':sha((BASE/n).read_bytes())} for n in names],'immutability':'Create-exclusive artifact writes. Corrections require new versioned files; frozen files are not to be overwritten. Hashes attest exact frozen bytes, not storage-level WORM enforcement.'})
print(json.dumps({'files':[{ 'name':n,'sha256':sha((BASE/n).read_bytes())} for n in names+['FREEZE_MANIFEST.json']], 'records':len(records)},indent=2))
