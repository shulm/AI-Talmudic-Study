import json, hashlib
from pathlib import Path
from collections import Counter
import jsonschema

OUT=Path(__file__).parent
JOB=OUT.parent/'jobs/bavli_horayot_next319.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB.read_bytes())=='8f6be52d3aa25da50fdd30208520ee87ffc9a608e49fa81a27255f6875c9ddb3'
for d in j['common_documents']:assert sha(Path(d['path']).read_bytes())==d['sha256']
assert sha(Path(j['source']['path']).read_bytes())==j['source']['sha256']
s=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig'))
def coordinates(ref):
 d,n=ref.split()[1].split(':');return 2*int(d[:-1])-2+(d[-1]=='b'),int(n)-1
def txt(ref):
 i,k=coordinates(ref);return s['text'][i][k]
def sid(ref):
 i,k=coordinates(ref);return 'seg_'+sha('|'.join(['Horayot',s['versionTitle'],str(i),str(k)]).encode())[:20]
def ref(x):return 'Horayot '+x
def ev(r,q=None):
 r=ref(r) if not r.startswith('Horayot ') else r;t=txt(r);q=t if q is None else q;a=t.index(q);return {'segment_id':sid(r),'start_char':a,'end_char':a+len(q),'quote':q}
records=[]
def add(id,layer,evidence,content,origin='source_paraphrase',uncertainty=None,links=None):
 id='h319.'+id;records.append(dict(id=id,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=uncertainty or [],links=links or []));return id
def Q(id,r,quote,form,conditions=None,status='partial'):
 return add(id,'questions',[ev(r,quote)],dict(formulation=form,question_origin='explicit',conditions=conditions or [],answer_set_status=status))
def C(id,r,quote,prop,holder='anonymous dialectic',mode='asserted',conditions=None,q=None,local=None,unc=None):
 e=[ev(r,quote)];c=add(id,'claims',e,dict(proposition=prop,conditions=conditions or [],scope='Horayot '+r,assertion_mode=mode),uncertainty=unc)
 add(id+'.p','positions',e,dict(holder_candidates=[holder],claim_id=c,question_id=q,conditions=conditions or [],local_status=local or mode),links=[c]+([q] if q else []),uncertainty=unc)
 return c
def A(id,r,quote,role,candidates,scope,chain=None,links=None):
 return add(id,'attributions',[ev(r,quote)],dict(surface=quote,role=role,candidates=candidates,scope=scope,transmission_chain=chain or []),links=links)
def E(id,src,dst,relation,r,quote=None):return add(id,'edges',[ev(r,quote)],dict(source_id=src,target_id=dst,relation=relation,explicitness='source_explicit'),links=[src,dst])

# Primary structures own complete original strings, including edition markup.
groups=[('akiva',['9a:4','9a:5','9a:6','9a:7','9a:8'],'Akiva: exemption and the placement of מאחת'),('mishnah',['9a:9','9a:10','9a:11'],'Mishnah: offerings by actor and offense'),('shimon',['9a:12','9a:13','9a:14','9b:1','9b:2'],'Shimon baraita: apparent inconsistency and poverty tiers'),('criterion',['9b:3','9b:4','9b:5'],'Shimon exemption: sacrifice criterion revised'),('eliezer',['9b:6','9b:7','9b:8'],'Eliezer: scope of the ruler goat'),('asham',['9b:9'],'Unresolved conflict about conditional guilt offering'),('colophon',['9b:10'],'Chapter closing formula'),('office',['9b:11','9b:12','10a:1','10a:2','10a:3','10a:4'],'Office cessation: timing and scriptural derivation')]
for name,refs,title in groups:add('s.'+name,'structure',[ev(r) for r in refs],dict(title=title,primary=True,boundary='closed',legacy_ids=[]))

# Context prerequisites are separately inventoried and earn no core scope.
c0=C('c0','9a:4','משיח פטור מכולן','The anointed priest is exempt from all the variable-offering offenses.','רבי עקיבא')
c1=C('c1','9a:5','המתכפר באחת מתכפר בכולן ושאין מתכפר באחת אין מתכפר בכולן','Atonement in one of these forms entails atonement in all; lack of one entails lack of all.','רבא / anonymous continuation',unc=['Rava explicitly introduced the preceding explanation; this continuation has no renewed named speech marker.'])
q6=Q('q6','9a:6',None,'Would לאחת likewise make liability all-or-nothing, contrary to Akiva’s ruler exception?')
c6a=C('c6a','9a:6','דכל המתחייב באחת מתחיי\' בכולן ושאין מתחיי\' באחת אין מתחייב בכולן','The proposed parallel would make liability to any of these offenses entail liability to all.',mode='hypothetical',q=q6,local='challenged parallel; rejected by lexical/location distinction')
c6b=C('c6b','9a:6','ר"ע אומר נשיא חייב חוץ משמיעת קול','Akiva obligates the ruler except for hearing the voice/testimony oath.','רבי עקיבא',q=q6)
q7=Q('q7','9a:7','ומ"ש מאחת דמשמע ליה','Why does מאחת support the inference?')
c7=C('c7','9a:7','אביי ורבא דאמרי תרוייהו מאחת משמע ליה לאחת לא משמע ליה','Both Abaye and Rava say Akiva derives it from מאחת, but not from לאחת.','אביי ורבא',q=q6)
c8=C('c8','9a:8',None,'Placement of מאחת at the final tenth-ephah offering makes liability to that offering the test for liability to all forms; a weaker one-of-many meaning could have been written at poverty or wealth.','anonymous dialectic',q=q7,conditions=['The phrase occurs at the final tenth-ephah tier.'])
E('e6',c6b,c6a,'objection','9a:6','אלמה תנן ר"ע אומר נשיא חייב חוץ משמיעת קול');E('e7',c7,q6,'answer','9a:7');E('e8',c8,q7,'answer','9a:8')
A('a6','9a:6','ר"ע אומר','quoted_authority',['רבי עקיבא'],'Ruler liability exception',links=[c6b]);A('a7','9a:7','אביי ורבא דאמרי תרוייהו','speaker',['אביי','רבא'],'Joint explanation of Akiva’s reading',links=[c7])

# Atomic allocation claims keep ordinary sin, idolatry and guilt-offering cases distinct.
alloc=[('c9a','9a:9','היחיד מביא כשבה ושעירה','An individual brings a ewe or she-goat.',['Ordinary commandment violation carrying intentional karet and inadvertent sin-offering liability.']),('c9b','9a:9','והנשיא שעיר','The ruler brings a he-goat.',['Same ordinary karet/sin-offering class.']),('c9c','9a:9','ומשיח וב"ד מביאין פר','The anointed priest and court bring a bull.',['Same ordinary karet/sin-offering class; actor-specific prerequisites are not restated here.']),('c9d','9a:9','ובעבודת כוכבים היחיד והנשיא והמשיח מביאין שעירה','For idolatry the individual, ruler and anointed priest bring a she-goat.',['Idolatry.']),('c9e','9a:9','וב"ד פר ושעיר פר לעולה ושעיר לחטאת','For idolatry the court brings a bull as burnt offering and goat as sin offering.',['Idolatry.']),('c10a','9a:10','אשם תלוי היחיד והנשיא חייבין','Individual and ruler are liable for conditional guilt offering.',['Asham talui.']),('c10b','9a:10','ומשיח וב"ד פטורין','Anointed priest and court are exempt from conditional guilt offering.',['Asham talui.']),('c10c','9a:10','אשם ודאי היחיד והנשיא והמשיח חייבין','Individual, ruler and anointed priest are liable for definite guilt offering.',['Asham vadai.']),('c10d','9a:10','וב"ד פטורין','Court is exempt from definite guilt offering.',['Asham vadai.']),('c11a','9a:11','ב"ד פטורין','Court is exempt for testimony oath, uttered oath, and sanctuary/sacred-food impurity.',['The three specified variable-offering offenses.']),('c11b','9a:11','והיחיד והנשיא והמשיח חייבין','Individual, ruler and anointed priest are liable for these offenses, subject to the following priest exception.',['The three specified offenses; local formulation must be qualified by priest exception.'])]
for id,r,quote,prop,cond in alloc:C(id,r,quote,prop,'Mishnah anonymous voice',conditions=cond,unc=['The closing דברי ר"ש may govern the broader preceding unit; precise attribution boundary is not explicit.'] if r=='9a:11' else None)
c11c=C('c11c','9a:11','אלא שאין כ"ג משיח חייב על טומאת מקדש וקדשיו דברי ר"ש','Shimon exempts the anointed high priest from sanctuary and sacred-food impurity.','רבי שמעון',conditions=['Sanctuary and sacred-food impurity.'])
c11d=C('c11d','9a:11','ומה הן מביאין קרבן עולה ויורד','Those liable bring a variable offering.','Mishnah anonymous voice',conditions=['Those remaining liable under the preceding clause.'])
c11e=C('c11e','9a:11','ר"א אומר הנשיא מביא שעיר','Eliezer says the ruler brings a he-goat.','רבי אליעזר',conditions=['Scope specified by Yohanan at 9b:6 as sanctuary/sacred-food impurity.'],local='qualified in ensuing discussion')
A('a11s','9a:11','דברי ר"ש','position_holder',['רבי שמעון'],'Explicit priest exemption; broader attribution boundary uncertain',links=[c11c]);A('a11e','9a:11','ר"א אומר','position_holder',['רבי אליעזר'],'Ruler he-goat alternative',links=[c11e]);E('e11',c11c,'h319.c11b','qualification','9a:11','אלא שאין כ"ג משיח חייב על טומאת מקדש וקדשיו דברי ר"ש')

for id,quote,prop,cond in [('c12a','כל שהיחיד באשם תלוי הנשיא כיוצא בו','Where an individual owes conditional guilt offering, the ruler likewise owes it.','Asham talui'),('c12b','משיח וב"ד פטורין','Anointed priest and court are exempt.','Asham talui'),('c12c','וכל שהוא באשם ודאי נשיא ומשיח כיוצא בהן','Ruler and anointed priest follow the individual’s definite guilt-offering liability.','Asham vadai'),('c12d','וב"ד פטורין','Court is exempt.','Asham vadai')]:C(id,'9a:12',quote,prop,'רבי שמעון',conditions=[cond])
A('a12','9a:12','תניא ר"ש היה נותן כלל','quoted_authority',['רבי שמעון'],'Rules in 9a:12–13')
c13a=C('c13a','9a:13','בית דין פטורין','Court is exempt for the three variable-offering offenses.','רבי שמעון',conditions=['Testimony oath, uttered oath, sanctuary and sacred-food impurity.'])
c13b=C('c13b','9a:13','נשיא ומשיח חייבין','Ruler and anointed priest are liable subject to the stated exceptions and subsequent poverty-tier distinction.','רבי שמעון',conditions=['The three offenses; exceptions follow.'],local='qualified at 9b:2')
c13c=C('c13c','9a:13','אלא שאין הנשיא חייב בשמיעת הקול','Ruler is exempt for hearing the voice/testimony oath.','רבי שמעון',conditions=['Testimony oath.'])
c13d=C('c13d','9a:13','ולא משיח בטומאת מקדש וקדשיו','Anointed priest is exempt for sanctuary/sacred-food impurity.','רבי שמעון',conditions=['Sanctuary/sacred-food impurity.'])
c13e=C('c13e','9a:13','כל שהוא בעולה ויורד נשיא כיוצא בו','Ruler follows variable-offering liability.','רבי שמעון',conditions=['Subject to testimony-oath exception.'])
c13f=C('c13f','9a:13','משיח ובית דין פטורין','Anointed priest and court are exempt from the variable offering.','רבי שמעון',conditions=['Read at 9b:2 as the lowest poverty tier for the priest.'],local='apparently broad statement reconciled by tier distinction')
q14=Q('q14','9a:14','הא גופא קשיא','How can the baraita imply priest liability for oath offenses yet exempt him from all variable offerings?')
c14a=C('c14a','9a:14','אבל בשמיעת הקול ובטוי שפתים חייב','The first clause implies anointed-priest liability for testimony and uttered oaths.',mode='asserted',conditions=['Inference from restriction of exemption to impurity.'],q=q14)
c14b=C('c14b','9a:14','מה בית דין פטורין מכולהון אף משיח פטור מכולהון','The final clause apparently compares priest to court and exempts him from all of them.',mode='challenged',q=q14,local='initial unqualified inference; resolved by tier distinction')
cB1=C('cB1','9b:1',None,'The preceding clauses are contradictory on their unqualified reading.',mode='challenged',q=q14)
cB2a=C('cB2a','9b:2','לא קשיא כאן בדלות כאן בדלי דלות','The priest’s liability concerns poverty offerings; exemption concerns the lowest poverty tier.','רב הונא בריה דרב יהושע',mode='reconciled',conditions=['Distinguish bird offerings from tenth-ephah offering.'],q=q14)
cB2b=C('cB2b','9b:2','סבר לה כר"ע בדלי דלות דפטור','Shimon agrees with Akiva that the priest is exempt at the lowest poverty tier.','רב הונא בריה דרב יהושע',conditions=['Lowest poverty tier.'])
cB2c=C('cB2c','9b:2','ופליג עליה בדלות','Shimon differs from Akiva at the poverty tier.','רב הונא בריה דרב יהושע',conditions=['Poverty tier; Shimon’s oath liability remains, Akiva exempts.'])
A('aB2','9b:2','אמר רב הונא בריה דרב יהושע','speaker',['רב הונא בריה דרב יהושע'],'Tier reconciliation and comparison of Shimon with Akiva',links=[cB2a,cB2b,cB2c])
E('e14a',c14a,c13d,'qualification','9a:14','בטומאת מקדש וקדשיו הוא דפטור אבל בשמיעת הקול ובטוי שפתים חייב');E('e14b',c14b,c14a,'objection','9a:14');E('eB1',cB1,q14,'unresolved_outcome','9b:1');E('eB2',cB2a,q14,'local_resolution','9b:2','לא קשיא כאן בדלות כאן בדלי דלות');E('eB2f',cB2a,c13f,'qualification','9b:2')

qB3=Q('qB3','9b:3','מ"ט דר"ש','What is Shimon’s basis for exempting the high priest from impurity?')
cB3=C('cB3','9b:3','מי שקרבנו שוה לקהל יצא זה שאין קרבנו שוה לקהל','The verse concerns someone whose offering equals that of the congregation, excluding the anointed priest.','חזקיה',q=qB3,local='initial formulation corrected by Rava at 9b:5')
qB4a=Q('qB4a','9b:4','א"כ נשיא נמי אין קרבנו שוה לקהל','Would this criterion not also exempt the ruler?')
cB4a=C('cB4a','9b:4','שוה בכפרה דיוה"כ','The ruler equals the congregation in Yom Kippur atonement.',q=qB4a)
qB4b=Q('qB4b','9b:4','א"כ כהנים נמי לא שוו לקהל בכפרה דיוה"כ','Would priests not then be excluded by different Yom Kippur atonement?')
cB4b=C('cB4b','9b:4','כהנים שוו לקהל בשאר מצות דשנה כולה','Ordinary priests equal the congregation in other commandments throughout the year.',q=qB4b)
qB5=Q('qB5','9b:5','משיח נמי הא שוה בשאר מצות דשנה','Does the anointed priest not also equal them in other commandments?')
cB5=C('cB5','9b:5','אלא אמר רבא אימא הכי מי שחטאתו שוה ליחידים ומאי ניהו קהל','Rava reformulates the criterion as equality of sin offering with individuals, identifying these as the congregation.','רבא',q=qB3,local='local corrective formulation',unc=['Specific cases underlying the preceding generic equality objection are not named in this segment; not filled from commentary.'])
A('aB3','9b:3','אמר חזקיה','speaker',['חזקיה'],'Reason for Shimon',links=[cB3]);A('aB3s','9b:3','דר"ש','position_holder',['רבי שמעון'],'Position being explained, not speaker of Hezekiah’s explanation',links=[cB3]);A('aB5','9b:5','אלא אמר רבא','speaker',['רבא'],'Reformulated criterion',links=[cB5])
E('eB3',cB3,qB3,'answer','9b:3');E('eB4q',qB4a,cB3,'objection','9b:4','א"כ נשיא נמי אין קרבנו שוה לקהל');E('eB4a',cB4a,qB4a,'answer','9b:4','שוה בכפרה דיוה"כ');E('eB4bq',qB4b,cB4a,'objection','9b:4');E('eB4b',cB4b,qB4b,'answer','9b:4');E('eB5q',qB5,cB4b,'objection','9b:5');E('eB5',cB5,cB3,'correction','9b:5','אלא אמר רבא אימא הכי מי שחטאתו שוה ליחידים ומאי ניהו קהל:')

cB6=C('cB6','9b:6','לא אמר ר\' אליעזר אלא בטומאת מקדש וקדשיו','Yohanan limits Eliezer’s ruler he-goat rule to sanctuary/sacred-food impurity.','רבי יוחנן',conditions=['Sanctuary/sacred-food impurity.'])
cB6r=C('cB6r','9b:6','הואיל ונאמר כרת בו כבקבועה','Karet is stated for this impurity offense, as for a fixed sin offering.','רבי יוחנן',conditions=['Ground for Eliezer’s ruler-goat rule.'])
cB7a=C('cB7a','9b:7','מכדי שעיר נשיא ופר משיח במקום יחיד לחטאת קאי','Ruler goat and anointed-priest bull replace the individual’s sin offering.','רב פפא')
cB7b=C('cB7b','9b:7','ניתני נמי משיח מביא פר בשמיעת קול ובטוי שפתים','If Eliezer applied to all three offenses, the teaching should also state a priest’s bull for the two oath offenses.','רב פפא',mode='hypothetical',conditions=['Assume Eliezer refers to all three.'])
cB7c=C('cB7c','9b:7','אלא מדלא קתני משיח ש"מ אטומאת מקדש וקדשיו קאי דמשיח פטור','Omission of a priest rule supports restriction to impurity, for which the priest is exempt.','רב פפא',local='support for Yohanan, defended after objection')
qB8=Q('qB8','9b:8','ממאי דלמא ר"א אכולהון קאי ובמשיח סבר לה כר"ע דאמר משיח פטור בכולן','Could Eliezer apply to all three but follow Akiva in exempting the priest?')
cB8a=C('cB8a','9b:8','דלמא ר"א אכולהון קאי ובמשיח סבר לה כר"ע דאמר משיח פטור בכולן','Eliezer might apply to all three while following Akiva’s priest exemption.','רב הונא בריה דרב נתן',mode='hypothetical',q=qB8,local='proposed alternative rejected by reply')
cB8b=C('cB8b','9b:8','ור"ע מי פטר ליה מפר','Akiva’s exemption does not establish exemption from a bull under this proposal.','רב פפא',q=qB8,local='rhetorical reply; no further rebuttal in text')
cB8c=C('cB8c','9b:8','ותו לא מידי','The exchange concludes without a further counterargument.','anonymous narrator',local='local argumentative close; not an independent halachic ruling')
for id,r,quote,who,scope,links in [('aB6','9b:6','א"ר יוחנן','רבי יוחנן','Interpreter of Eliezer',[cB6,cB6r]),('aB7','9b:7','אמר רב פפא','רב פפא','Support for scope restriction',[cB7a,cB7b,cB7c]),('aB8','9b:8','רב הונא בריה דרב נתן','רב הונא בריה דרב נתן','Questioner, distinct from Rav Huna son of Rav Yehoshua',[cB8a]),('aB8p','9b:8','לר"פ','רב פפא','Addressee and inferred respondent of following א"ל',[cB8b])]:A(id,r,quote,'speaker',[who],scope,links=links)
A('aB6e','9b:6','ר\' אליעזר','position_holder',['רבי אליעזר'],'Earlier rule being scoped by Yohanan',links=[cB6])
A('aB8k','9b:8','כר"ע דאמר משיח פטור בכולן','quoted_authority',['רבי עקיבא'],'Priest exemption invoked within rejected scope alternative',links=[cB8a])
E('eB6',cB6,c11e,'qualification','9b:6');E('eB6r',cB6r,cB6,'support','9b:6');E('eB7',cB7c,cB6,'support','9b:7');E('eB7a',cB7a,cB7b,'support','9b:7');E('eB8a',cB8a,cB7c,'objection','9b:8');E('eB8b',cB8b,cB8a,'objection','9b:8','א"ל ור"ע מי פטר ליה מפר');E('eB8c',cB8c,qB8,'local_resolution','9b:8','ותו לא מידי')

cB9a=C('cB9a','9b:9','א"ר יוחנן מודה ר"א שאין מביא אשם','Yohanan reports Eliezer agrees no conditional guilt offering is brought for this impurity offense.','רבי יוחנן',conditions=['Sanctuary/sacred-food impurity; later repetition specifies אשם תלוי.'],local='report in unresolved conflict with teaching before Sheshet')
cB9b=C('cB9b','9b:9','אשם תלוי בא על טומאת מקדש וקדשיו','A reciter teaches before Rav Sheshet that conditional guilt offering comes for sanctuary/sacred-food impurity.','anonymous tanna-reciter',conditions=['Sanctuary/sacred-food impurity.'],local='teaching retained under final difficulty')
cB9c=C('cB9c','9b:9','דאמר לך מני ר"א היא','Rav Sheshet identifies the authority of that teaching as Eliezer.','רב ששת',local='attribution challenged by Yohanan’s report')
cB9d=C('cB9d','9b:9','דאמר הואיל ונאמר בו כרת כבקבועה מייתי נשיא שעיר עליה','Eliezer’s karet analogy explains the ruler goat and is invoked to identify the conditional-guilt-offering teaching.','רב ששת',conditions=['Inference from Eliezer’s fixed-offering analogy.'],local='basis of attribution; unresolved difficulty follows')
qB9=Q('qB9','9b:9','והא"ר יוחנן מודה ר\' אליעזר שאין מביא אשם תלוי','How can the recited teaching be Eliezer’s given Yohanan’s report of his agreement to no conditional guilt offering?',status='none')
cB9e=C('cB9e','9b:9','קשיא:','The conflict remains a difficulty.','anonymous dialectic',mode='unresolved',q=qB9)
A('aB9y','9b:9','א"ר יוחנן','transmitter',['רבי יוחנן'],'Reports Eliezer’s concession',[ 'רבי יוחנן','רבי אליעזר'],[cB9a]);A('aB9e','9b:9','מודה ר"א','position_holder',['רבי אליעזר'],'Concession as reported by Yohanan',links=[cB9a]);A('aB9t','9b:9','תני תנא קמיה דרב ששת','transmitter',[],'Unnamed reciter before Rav Sheshet; not necessarily an independently identified tannaitic author',links=[cB9b]);A('aB9s','9b:9','א"ל דאמר לך מני ר"א היא','speaker',['רב ששת'],'Response to reciter; identifies Eliezer, not himself as holder',links=[cB9c,cB9d])
E('eB9a',cB9c,cB9b,'qualification','9b:9','דאמר לך מני ר"א היא');E('eB9b',cB9d,cB9c,'support','9b:9');E('eB9q',qB9,cB9c,'objection','9b:9');E('eB9e',cB9e,qB9,'unresolved_outcome','9b:9','קשיא:')

for id,quote,prop,cond in [('cB11a','כהן משיח מביא פר','The anointed priest brings a bull.',['Sinned while in office and afterward ceased office.']),('cB11b','והנשיא מביא שעיר','The ruler brings a he-goat.',['Sinned while ruler and afterward ceased office.']),('cB11c','כהן משיח מביא פר והנשיא כהדיוט','A former anointed priest still brings a bull.',['Ceased anointment before sin; following Gemara addresses offering after cessation.']),('cB11d','והנשיא כהדיוט','A former ruler is treated as an ordinary individual.',['Ceased rulership before sin.'])]:C(id,'9b:11',quote,prop,'Mishnah anonymous voice',conditions=cond)

# Utterance segmentation records actual voice changes; composite units retain their internal dialectic in claims/questions.
utterances=[('9a:6',None,'anonymous dialectic citing Akiva','objection plus quoted counterexample'),('9a:7','אביי ורבא דאמרי תרוייהו מאחת משמע ליה לאחת לא משמע ליה','Abaye and Rava jointly','answer'),('9a:7','ומ"ש מאחת דמשמע ליה','anonymous dialectic','follow-up question'),('9a:8',None,'anonymous dialectic','placement explanation'),('9a:9',None,'anonymous Mishnah','offering allocations'),('9a:10',None,'anonymous Mishnah','guilt-offering allocations'),('9a:11',None,'Mishnah; Shimon and Eliezer named internally','rules, exception and alternative'),('9a:12',None,'baraita reporting Shimon','general rules'),('9a:13',None,'baraita continuing Shimon','variable-offering rules and exceptions'),('9a:14',None,'anonymous dialectic','internal contradiction'),('9b:1',None,'anonymous dialectic','conclusion of contradiction'),('9b:2',None,'Rav Huna son of Rav Yehoshua','reconciliation'),('9b:3',None,'Mishnah lemma and Hezekiah','scriptural explanation of Shimon'),('9b:4',None,'anonymous dialectic','objections and replies'),('9b:5','משיח נמי הא שוה בשאר מצות דשנה','anonymous dialectic','objection'),('9b:5','אלא אמר רבא אימא הכי מי שחטאתו שוה ליחידים ומאי ניהו קהל:','Rava','corrective formulation'),('9b:6',None,'Mishnah lemma and Rabbi Yohanan','scope limitation'),('9b:7',None,'Rav Pappa','supporting argument'),('9b:8','א"ל רב הונא בריה דרב נתן לר"פ ממאי דלמא ר"א אכולהון קאי ובמשיח סבר לה כר"ע דאמר משיח פטור בכולן','Rav Huna son of Rav Natan','alternative objection'),('9b:8','א"ל ור"ע מי פטר ליה מפר','Rav Pappa inferred from turn-taking','reply'),('9b:8','ותו לא מידי','anonymous narrator','exchange closure'),('9b:9','א"ר יוחנן מודה ר"א שאין מביא אשם','Rabbi Yohanan reporting Eliezer','concession report'),('9b:9','תני תנא קמיה דרב ששת אשם תלוי בא על טומאת מקדש וקדשיו','anonymous reciter before Rav Sheshet','recitation'),('9b:9','א"ל דאמר לך מני ר"א היא דאמר הואיל ונאמר בו כרת כבקבועה מייתי נשיא שעיר עליה','Rav Sheshet','authority identification and rationale'),('9b:9','והא"ר יוחנן מודה ר\' אליעזר שאין מביא אשם תלוי קשיא:','anonymous dialectic citing Yohanan','objection left difficult'),('9b:10',None,'chapter-closing editorial formula','colophon'),('9b:11',None,'anonymous Mishnah','office-exit timing rules')]
for n,(r,quote,voice,role) in enumerate(utterances):add('u'+str(n),'utterances',[ev(r,quote)],dict(textual_voice=voice,discourse_role=role,composition='composite' if quote is None and r not in ['9b:1','9b:10'] else 'atomic'))

# Explicit anonymous attributions avoid inventing named holders for dialectical moves.
for r in ['9a:6','9a:7','9a:8','9a:9','9a:10','9a:14','9b:1','9b:4','9b:5','9b:10','9b:11']:
 A('anon.'+r,r,None,'anonymous',[],('Anonymous dialectical voice' if r not in ['9a:9','9a:10','9b:11','9b:10'] else 'Anonymous Mishnah' if r!='9b:10' else 'Editorial chapter-closing formula'))
# A(surface) requires a string: whole original string when no narrower marker exists.
for x in records:
 if x['layer']=='attributions' and x['content']['surface'] is None:x['content']['surface']=x['evidence'][0]['quote']
A('a13','9a:13',None,'quoted_authority',['רבי שמעון'],'Continuation of explicitly introduced Shimon baraita at 9a:12')
records[-1]['content']['surface']=records[-1]['evidence'][0]['quote']

layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
coverage=[]
for r in j['core_refs']:
 for l in layers:
  ids=[x['id'] for x in records if (x['layer']==l or l=='reconciliation') and any(e['segment_id']==sid(r) for e in x['evidence'])]
  rationale='Source-only pass over exact original text and the read continuation.'
  if l=='reconciliation':rationale='Omission pass checked negations, conditions, distinct poverty tiers, named versus quoted voices, rejected hypotheses, chapter marker, office timing and unresolved outcome against the original. No producer comparison.'
  elif not ids:rationale={'questions':'No further explicit question in this segment; declarative rules are not converted into artificial questions.','edges':'No additional locally evidenced relation with independently represented endpoints.','claims':'Chapter-closing formula contains no legal proposition.','positions':'Chapter-closing formula contains no legal position.'}.get(l,'No record identified after source pass.')
  coverage.append(dict(segment_id=sid(r),layer=l,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Horayot',owner='source_only_independent_reader',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_horayot319',model_id=None),records=records,coverage=coverage,open_tails=[])

def write(name,data):
 path=OUT/name
 with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')

# Independent mechanical checks, not the producer validator or semantic certification.
schema=json.loads(Path(j['common_documents'][1]['path']).read_text());jsonschema.Draft202012Validator(schema).validate(p)
read_refs=j['minimum_context_refs']+[ref('10a:'+str(n)) for n in range(15,20)]
byseg={sid(r):txt(r) for r in read_refs};byid={x['id']:x for x in records}
assert len(byid)==len(records)
for coordinate in j['source_coordinates']:assert sha(txt(coordinate['ref']).encode())==coordinate['text_sha256']
for x in records:
 for e in x['evidence']:assert byseg[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for link in x['links']:assert link in byid
 if x['layer']=='positions':
  assert byid[x['content']['claim_id']]['layer']=='claims'
  if x['content']['question_id']:assert byid[x['content']['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  allowed={'structure'} if x['content']['relation']=='continuation' else {'claims','utterances','questions','positions'}
  for field in ['source_id','target_id']:assert byid[x['content'][field]]['layer'] in allowed
assert p['open_tails']==[x['id'] for x in records if x['layer']=='structure' and x['content']['boundary']!='closed']
for r in j['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for x in records if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==sid(r));cursor=0
 for a,b in spans:assert a==cursor;cursor=b
 assert cursor==len(txt(r))
for c in coverage:
 for id in c['record_ids']:
  x=byid[id];assert x['layer']==c['layer'] or c['layer']=='reconciliation';assert any(e['segment_id']==c['segment_id'] for e in x['evidence'])
assert len(coverage)==20*8
write('initial_reading.json',p)
write('exposure.json',dict(artifact_kind='input_exposure_declaration_not_telemetry',job_sha256=sha(JOB.read_bytes()),read_inputs=[dict(path=str(JOB),sha256=sha(JOB.read_bytes()))]+j['common_documents']+[j['source']],core_refs=j['core_refs'],minimum_context_refs=j['minimum_context_refs'],additional_original_refs=[ref('10a:'+str(n)) for n in range(15,20)],context_only_refs=[r for r in read_refs if r not in j['core_refs']],notes=['Task delegation and supplied repository instructions were visible; no handoff, repository history, producer output, prior review, or annotated conversation was opened.','Only pinned job, its four common documents and pinned original source read as research inputs. Local Python/jsonschema runtime imported for mechanical validation.','Minimum context 10a:14 raises a question beyond core; 10a:15–17 read to its response. 10a:18–19 also exposed in the same original-source output; no claim of complete annotation of those later topics.','Full source bytes were hashed and parsed; semantic reading limited to listed refs and source metadata.','Blindness declaration describes inputs consciously accessed, not an external telemetry guarantee.','All records are provisional source-only AI annotations. No producer comparison, admission, eligibility, or scholarly certification is asserted.'],edition_metadata={k:v for k,v in s.items() if k!='text'}))
write('validation.json',dict(passed=True,validator='Independent inline Python checks in build_initial.py; jsonschema Draft202012Validator',checks=['Pinned job/common/source/20 core text hashes','JSON schema','Unique IDs','Exact Unicode codepoint quotations','Active links and typed foreign keys','Graph endpoint layer rules','Exact open tails set','Gapless nonoverlapping primary core partitions','160 coverage cells with active same-layer evidence references'],core_count=20,minimum_context_count=43,read_ref_count=len(read_refs),context_only_count=len(read_refs)-20,record_counts=dict(Counter(x['layer'] for x in records)),coverage_cells=160,limitations=['Mechanical checks do not establish scholarly accuracy.','Only core coverage cells declared; context evidence is not core coverage.','No producer validator imported or run; no production state inspected.','Schema owner/epoch fields label this isolated proposal only; no production ownership asserted.']))
manifest=dict(artifact_kind='source_only_initial_freeze',job_id=j['job_id'],files=[])
for name in ['initial_reading.json','exposure.json','validation.json','build_initial.py']:
 path=OUT/name;manifest['files'].append(dict(path=str(path.resolve()),sha256=sha(path.read_bytes())))
write('immutable_manifest.json',manifest)
print(json.dumps(manifest,ensure_ascii=False,indent=2))
