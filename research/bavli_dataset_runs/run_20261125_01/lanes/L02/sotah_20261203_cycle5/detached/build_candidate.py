from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;parent=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ap=parent/'DETACHED_AUTHORIZATION_023.json';assert r.sha(ap.read_bytes())=='f2fb6320a75db01b97e0c89be3e2cd4a8f44443732eaf2909e39d0cb46991cec';auth=r.read(ap);ready=r.read(parent/'READINESS_001.json');scope=r.read(parent/'PROPOSED_SCOPE.json')
assert r.sha((parent/'PROPOSED_SCOPE.json').read_bytes())==ready['proposed_scope_sha256'];assert r.sha((parent/'SOURCE_PACKET.json').read_bytes())==ready['source_packet_sha256'];assert scope['cores']==auth['core_coordinates']
assert r.read(job/'OWNER.json')==auth['owner']==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256']
assert r.sha(Path(auth['neutral_supplement_path']).read_bytes())==auth['neutral_supplement_sha256'];assert r.sha(Path(auth['ready_package_path']).read_bytes())==auth['ready_package_sha256']
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};R=[];prefix='sot.c5.'
def ev(ref,q=None):
 s=byref['Sotah '+ref];q=s['text'] if q is None else q;a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def add(k,l,ref,c,q=None,links=None,unc=None):
 x=dict(id=prefix+k,layer=l,evidence=[ev(ref,q)],content=c,origin='source_paraphrase',links=links or [],uncertainty=unc or []);R.append(x);return x
def claim(k,ref,q,prop,h='anonymous Gemara',conds=None,status='asserted source statement',mode='asserted',candidates=None,question=None,unc=None):
 holders=([h] if not h.startswith('anonymous') else []) if candidates is None else candidates
 u=add('u'+k,'utterances',ref,dict(textual_voice=h,discourse_role=status,composition='atomic'),q,unc=unc)
 c=add('c'+k,'claims',ref,dict(proposition=prop,conditions=conds or [],scope='Sotah '+ref,assertion_mode=mode),q,[u['id']],unc)
 add('a'+k,'attributions',ref,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'position_holder',candidates=holders,scope=c['id'],transmission_chain=[]),q,[c['id']],unc)
 add('p'+k,'positions',ref,dict(holder_candidates=holders,claim_id=c['id'],question_id=prefix+question if question else None,conditions=conds or [],local_status=status),q,[c['id']]+([prefix+question] if question else []),unc)
 return c
def q(k,ref,quote,text,h='anonymous Gemara',conds=None):
 x=add('q'+k,'questions',ref,dict(formulation=text,question_origin='explicit',conditions=conds or [],answer_set_status='unreviewed_alternatives'),quote)
 add('uq'+k,'utterances',ref,dict(textual_voice=h,discourse_role='explicit question or objection',composition='atomic'),quote,[x['id']])
 add('aq'+k,'attributions',ref,dict(surface=h,role='anonymous' if h.startswith('anonymous') else 'speaker',candidates=[] if h.startswith('anonymous') else [h],scope=x['id'],transmission_chain=[]),quote,[x['id']]);return x
def edge(k,ref,a,b,rel,quote=None):
 a=prefix+a if not a.startswith('sot.') else a;b=prefix+b if not b.startswith('sot.') else b
 return add('e'+k,'edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),quote,[a,b])
def row(k):return next(x for x in R if x['id']==prefix+k)
def carry(k,refs):
 for l in ['u','c','a','p']:row(l+k)['evidence']=[ev(ref) for ref in refs]
coreids={x['id'] for x in scope['cores']};reused=[x for x in base['records'] if x['release_state']=='valid' and any(e['segment_id'] in coreids for e in x['evidence'])];assert {x['id'] for x in reused}=={'sot.c4.e42'}
q('01','6b:2','דאתו עדים אימת','מתי באו העדים שבמקרה המנחה הנשרפת?',conds=['עדים שהיא טמאה; רשימת המנחות'])
claim('01','6b:2','אילימא מקמי דתקדוש תיפוק לחולין','אם העדים באו לפני קדושת המנחה, היא צריכה לצאת לחולין.','anonymous dialectical narrative',conds=['העדים באו לפני קדושת המנחה'],mode='hypothetical',status='Initial timing proposal disfavored before after-sanctification proposal',question='q01')
claim('02','6b:3','אלא לבתר דקדוש','ההעמדה המוצעת היא שהעדים באו אחרי קדושת המנחה.','anonymous dialectical narrative',conds=['באו עדים אחרי קדושת המנחה'],status='Replacement timing proposal',question='q01');edge('02','6b:3','c02','q01','answer');edge('replace02','6b:3','c02','c01','correction')
claim('03','6b:3','אי אמרת בשלמא מים בודקין אותה אלמא בת מקדש ומקרב היא וכי קדוש מעיקרא שפיר קדוש','אם המים בודקים, היא ראויה לקדש ולהקריב והקדושה מתחילה הייתה כראוי.','anonymous dialectical narrative',conds=['עדים באו לאחר קדושה','לפי מים בודקין אותה'],mode='conditional')
claim('04','6b:3','ומשום הכי מנחתה נשרפת','לפי זה מנחתה נשרפת.','anonymous dialectical narrative',conds=['הקדושה הראשונה חלה כראוי לפי מים בודקין'],mode='conditional');edge('04','6b:3','c03','c04','support')
claim('05','6b:4','אלא אי אמרת אין המים בודקין אותה תיגלי מילתא למפרע דכי קדוש מעיקרא בטעות קדוש ותיפוק לחולין','אם המים אינם בודקים, לכאורה הקדושה הייתה בטעות והמנחה צריכה לצאת לחולין.','anonymous dialectical narrative',conds=['לפי אין המים בודקין אותה','עדות מאוחרת חושפת פסול קודם'],mode='hypothetical',status='Objection to Sheshet, not adopted release ruling');edge('05','6b:4','c05','sot.c4.c17','objection')
add('reported_objection','attributions','6b:4',dict(surface='מתיב רב',role='quoted_authority',candidates=['רב'],scope=prefix+'c05; contextual continuation of named objection, not all dialectical words quoted as direct Rav speech',transmission_chain=[]),links=[prefix+'c05','sot.c4.objection42'],unc=['Printed Rav retained; named challenge introduced6a19, intervening formulation anonymous.']);R[-1]['evidence'].insert(0,ev('6a:19','מתיב רב'))
claim('06','6b:5','כגון שזינתה בעזרה','רב יהודה מדיסקרתא מעמיד כגון שזינתה בעזרה.','רב יהודה מדיסקרתא',conds=['זנות בעזרה לאחר הקדושה'],mode='hypothetical',status='Case resolution, not assertion a particular woman committed act')
claim('07','6b:5','דכי קדוש מעיקרא שפיר קדוש','במקרה זה הקדושה בתחילה הייתה כראוי.','רב יהודה מדיסקרתא',conds=['זנות בעזרה בהעמדה המוצעת'],mode='conditional');edge('07','6b:5','c07','c06','support');edge('reply06','6b:5','c06','c05','answer')
q('08','6b:6','והלא פירחי כהונה מלוין אותה','והרי פרחי כהונה מלווים אותה, כיצד תיתכן ההעמדה?','רב משרשיא',conds=['העמדת זנות בעזרה']);edge('08','6b:6','q08','c06','objection')
claim('08','6b:6','שזינתה מפירחי כהונה עצמן','התשובה מעמידה שזינתה עם פרחי הכהונה עצמם.','anonymous reply',conds=['העמדת זנות בעזרה','פרחי הכהונה הם המלווים'],mode='hypothetical',question='q08',status='Unnamed case answer, not allegation about actual attendants');edge('answer08','6b:6','c08','q08','answer')
claim('09','6b:7','כגון שנצרכה לנקביה','רב אשי מעמיד שנצרכה לנקביה.','רב אשי',conds=['הזדמנות ללא ליווי צמוד בהעמדת המקרה'],mode='hypothetical',question='q08')
q('10','6b:7','דאטו פירחי כהונה בכיפה תלי לה','האם פרחי הכהונה תולים אותה בכיפה?', 'רב אשי',conds=['נצרכה לנקביה']);edge('10','6b:7','q10','c09','support');edge('answer09','6b:7','c09','q08','answer');edge('alternative09','6b:7','c09','c08','distinction')
claim('11','6b:8','לעולם כדאמרינן מעיקרא','רב פפא חוזר למסגרת שנאמרה מתחילה.','רב פפא',conds=['הקושיה על יציאה לחולין כשהקדושה הייתה בטעות'],status='Alternative resolution restores original setup, not silent deletion of courtyard proposals',unc=['Original setup understood from6b2–4; no new precise arrival chronology inserted.'])
claim('12','6b:8','ודקאמרת תיפוק לחולין מדרבנן','למרות טענת תיפוק לחולין, דין השריפה כאן מדרבנן.','רב פפא',conds=['לפי המסגרת המקורית','מנחה שבטעות נתקדשה'],status='Rabbinic answer to proposed release')
claim('13','6b:8','גזירה שמא יאמרו מוציאין מכלי שרת לחול','הגזרה משום שמא יאמרו שמוציאים מכלי שרת לחול.','רב פפא',conds=['חשש מה שיאמרו'],status='Stated reason, not fact all sanctity is irreversible');edge('13','6b:8','c13','c12','support');edge('12','6b:8','c12','c05','answer');edge('alternative11','6b:8','c11','c06','distinction')
claim('14','6b:9','נטמאת מנחתה עד שלא קדשה בכלי הרי היא ככל המנחות ותפדה','אם נטמאת המנחה לפני קדושה בכלי, הרי היא ככל המנחות ותיפדה.','anonymous quoted teaching',conds=['נטמאת לפני קדושה בכלי'],status='Quoted rule in Rav Mari objection')
claim('15','6b:9','משקדשה בכלי הרי היא ככל המנחות ותשרף','אם נטמאת משקדשה בכלי, הרי היא ככל המנחות ותישרף.','anonymous quoted teaching',conds=['נטמאת אחרי קדושה בכלי'],status='Quoted counterpart');edge('15','6b:9','c15','c14','distinction')
u=add('mari_quote','utterances','6b:9',dict(textual_voice='רב מרי',discourse_role='Introduces quoted rule sequence and objection completed6b12',composition='composite'),'מתיב רב מרי',[prefix+'c14',prefix+'c15'])
add('mari_speaker','attributions','6b:9',dict(surface='רב מרי',role='speaker',candidates=['רב מרי'],scope=u['id'],transmission_chain=[]),'מתיב רב מרי',[u['id']])
claim('16','6b:10','קדש הקומץ ולא הספיק להקריבו עד שמת הוא או עד שמתה היא הרי היא ככל המנחות ותשרף','אם קידש הקומץ ולא הקריבו עד שמת הוא או היא, הרי היא ככל המנחות ותישרף.','anonymous quoted teaching',conds=['קידש הקומץ','טרם הקרבה','מת הבעל או האישה'],status='Continuation of Rav Mari quotation; alternatives preserved')
claim('17','6b:11','קרב הקומץ ולא הספיק לאכול שירים עד שמת הוא או עד שמתה היא הרי היא ככל המנחות ותאכל','אם קרב הקומץ וטרם נאכלו השיריים מת הוא או היא, הרי היא ככל המנחות ותיאכל.','anonymous quoted teaching',conds=['קרב הקומץ','טרם אכילת שיריים','מת הבעל או האישה']);edge('17','6b:11','c17','c16','distinction')
claim('18','6b:11','שעל הספק באת מתחילה כיפרה ספיקה והלכה לה','מנחה זו באה מתחילה על הספק וכיפרה ספקה.','anonymous quoted teaching',conds=['קרב הקומץ'],status='Reason for eating remainder despite death');edge('18','6b:11','c18','c17','support')
claim('19','6b:12','באו לה עדים שהיא טמאה מנחתה נשרפת','אם באו עדים שהיא טמאה, מנחתה נשרפת.','anonymous quoted teaching',conds=['באו עדים שהיא טמאה'],status='Repeated source occurrence retained, not deduplicated across quotations')
claim('20','6b:12','נמצאו עדיה זוממין מנחתה חולין','אם נמצאו עדיה זוממין, מנחתה חולין.','anonymous quoted teaching',conds=['נמצאו עדיה זוממין'],status='Countercase grounding Rav Mari objection to broad decree');edge('20','6b:12','c20','c19','distinction');edge('mari20','6b:12','c20','c12','objection');row('emari20')['evidence'].insert(0,ev('6b:9','מתיב רב מרי'))
add('mari_provenance','attributions','6b:12',dict(surface='מתיב רב מרי',role='quoted_authority',candidates=['רב מרי'],scope=prefix+'c20; quoted countercase used in objection, not author of the anonymous teaching',transmission_chain=[]),links=[prefix+'c20',prefix+'mari_quote'],unc=['Rav Mari introduces quotation at6b9; quoted law not reassigned to his authorship.']);R[-1]['evidence'].insert(0,ev('6b:9','מתיב רב מרי'))
q('21','6b:13','עדים זוממין קאמרת','האם אתה מקשה ממקרה עדים זוממין?')
claim('21','6b:13','עדים זוממין קלא אית להו','לעדים זוממין יש קול.','anonymous reply',conds=['נמצאו העדים זוממין'],question='q21',status='Distinguishes publicized case in response to decree objection');edge('21','6b:13','c21','c20','answer');edge('qualification21','6b:13','c21','c12','qualification')
claim('22','6b:14','תניא כוותיה דרב ששת','ברייתא שנויה כתוצאת רב ששת.','anonymous narrator',status='Support for result, explicitly not same reason')
claim('23','6b:14','ולאו מטעמיה','הברייתא אינה תומכת מטעם רב ששת עצמו.','anonymous narrator',status='Reason distinction; earlier rationale preserved');edge('22','6b:14','c22','sot.c4.c17','support');edge('23','6b:14','c23','sot.c4.c19','distinction')
add('sheshet_report','attributions','6b:14',dict(surface='רב ששת',role='quoted_authority',candidates=['רב ששת'],scope=prefix+'c22; authority whose result is supported, not narrator or baraita author',transmission_chain=[]),'כוותיה דרב ששת',[prefix+'c22',prefix+'c23'])
claim('24','6b:15','טהורה ולא שיש לה עדים במדינת הים','טהורה ממעט מי שיש לה עדים במדינת הים.','anonymous baraita',conds=['דרשת טהורה','עדים במדינת הים'],status='Baraita derivation distinct from prior ועד אין בה reason');edge('24','6b:15','c24','sot.c4.c17','support');edge('baraita24','6b:15','c24','c22','support')
claim('25','6b:16','וטהורה ולא שתלתה לה זכות','וטהורה ממעט מי שתלתה לה זכות.','anonymous baraita',conds=['דרשת וטהורה','תליית זכות'],status='Verse exclusion, not new universal claim that merit never delays')
claim('26','6b:17','היא ולא שישאו ויתנו בה מוזרות בלבנה','היא ממעט מי שנושאות ונותנות בה מוזרות בלבנה.','anonymous baraita',conds=['דרשת היא','נושאות ונותנות בה מוזרות בלבנה'],unc=['Phrase retained without invented identities or an expanded factual narrative.'])
claim('27','6b:18','נהי דוי"ו לא דריש','לרבי שמעון אפשר שאין דרשה מן הוי״ו.','anonymous dialectical concession',conds=['לרבי שמעון'],mode='hypothetical',status='Concession within renewed objection, not final account of every derivation')
q('28','6b:18','ורבי שמעון נהי דוי"ו לא דריש והא איכא','גם אם רבי שמעון אינו דורש וי״ו, מה בדבר מי שיש לה עדים במדינת הים?',conds=['שיטת רבי שמעון','המשך שאלת שם רע']);
for k in ['q28','uq28','aq28']:row(k)['evidence'].append(ev('7a:1'))
add('shimon_report','attributions','6b:18',dict(surface='רבי שמעון',role='quoted_authority',candidates=['רבי שמעון'],scope=prefix+'q28; position under discussion, not speaker of anonymous objection',transmission_chain=[]),'ורבי שמעון',[prefix+'q28',prefix+'c27']);edge('28','6b:18','q28','sot.c4.c39','objection');row('e28')['evidence'].append(ev('7a:1'))
claim('29','7a:2','לא שכיחא','מקרה עדים במדינת הים אינו שכיח.','anonymous reply',conds=['יש לה עדים במדינת הים','קושיה לשיטת רבי שמעון'],question='q28',status='Rarity answer to renewed objection, not denial the case exists');row('c29')['evidence'].insert(0,ev('7a:1'));row('p29')['evidence'].insert(0,ev('7a:1'));edge('29','7a:2','c29','q28','answer')
q('30','7a:3','כיצד עושה לה','כיצד נוהגים בה בהמשך ההליך?',h='anonymous Mishnah')
claim('30','7a:3','מוליכה לבית דין שבאותו מקום','מוליכים אותה לבית הדין שבאותו מקום.','anonymous Mishnah',question='q30',status='Local court step')
claim('31','7a:3','ומוסרין לו שני תלמידי חכמים','מוסרים לבעלה שני תלמידי חכמים.','anonymous Mishnah',question='q30',status='Anonymous Mishnah arrangement; later qualifications contextual')
claim('32','7a:3','שמא יבא עליה בדרך','הטעם הוא חשש שיבוא עליה בדרך.','anonymous Mishnah',conds=['בדרך'],status='Stated concern supporting accompaniment');edge('32','7a:3','c32','c31','support')
claim('33','7a:3','רבי יהודה אומר בעלה נאמן עליה','רבי יהודה אומר שבעלה נאמן עליה.','רבי יהודה',question='q30',status='Named alternative to accompaniment arrangement; continuation explains grounds and rabbinic distinction',unc=['Later7a8–15 initial a-fortiori/rebuttal/scripture and אבל אמרו distinction read; no simplistic declaration of final consensus.'])
for k in ['30','31','33']:edge(k,'7a:3','c'+k,'q30','answer')
edge('diff33','7a:3','c33','c31','distinction')
groups=[('s1',['6b:'+str(i) for i in range(2,14)],'Completion of offering objection and resolutions; Mari countercase','open_left'),('s2',['6b:'+str(i) for i in range(14,19)]+['7a:1','7a:2'],'Supporting baraita with different reason and Shimon renewed objection','closed'),('s3',['7a:3'],'Mishnah local court and accompaniment; explanations continue7a4–15','open_right')]
for k,refs,title,boundary in groups:
 add(k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]));R[-1]['evidence']=[ev(ref) for ref in refs]
e=edge('previous','6b:2','sot.c4.s3','s1','continuation');e['origin']='editorial_inference';e['content']['explicitness']='editorial_reconstruction';e['uncertainty']=['Prior offering objection continues; earlier immutable open boundary retained.']
notes={
'6b:2':'Timing question and pre-sanctification proposal with release consequence; initial hypothesis retained, followed by after-sanctification replacement. No final ruling drawn from proposed consequence.',
'6b:3':'After-sanctification arrival, conditional water-testing eligibility/valid consecration and resultant burning separately retained; proof relation is validity to burning.',
'6b:4':'Conditional mistaken-consecration/release challenge to Sheshet; previous c4.e42 reused as evidence-bearing quoted-rule objection, new c05 retains actual logical consequence. Contextual printed Rav provenance qualified; anonymous formulation unchanged.',
'6b:5':'Judah of Diskarta courtyard-adultery case and initially proper sanctification reason; case proposal not factual allegation. Timing follows explicit reason.',
'6b:6':'Mesharshia named accompaniment objection; unnamed reply proposes attendants themselves. Neither forced named reply nor allegation about actual priests.',
'6b:7':'Ashi alternative bodily-needs case and rhetorical כיפה question preserved; no literal claim attendants suspended her. Alternative to preceding answer, not erased prior proposal.',
'6b:8':'Pappa returns original framework and supplies rabbinic burning/decree against apparent release from service vessels. Both prior courtyard resolutions and original objection preserved; no unsupported exact witness chronology.',
'6b:9':'Mari introduces quoted rules: impurity before vessel sanctification permits redemption, afterwards burning. Anonymous quoted-law authorship distinct from named objector.',
'6b:10':'Consecrated handful, death of husband or wife before offering: burn. All stage and alternative-death conditions retained.',
'6b:11':'Offered handful, death before remainder consumption: eat; uncertainty-purpose/atonement reason retained separately, contrasted with prior stage.',
'6b:12':'Witness arrival/burning and discredited witnesses/secular status separately retained. Mari uses latter as challenge; repeated witness rule is a separate source occurrence.',
'6b:13':'Anonymous explicit query about discredited witnesses and public-notoriety answer qualify decree application. No universal abolition of decree inferred.',
'6b:14':'Anonymous report: baraita supports Sheshet result but not his reason. Named referenced authority distinct from narrator/baraita authorship; earlier verse rationale preserved.',
'6b:15':'Baraita טהורה exclusion of distant-witness case supports Sheshet result through a different derivation, not a replacement of earlier rationale.',
'6b:16':'וטהורה exclusion of merit-delayed case retained as verse interpretation; no blanket assertion that merit never delays.',
'6b:17':'היא excludes case discussed by מוזרות בלבנה; phrase preserved without invented named gossips or factual narrative.',
'6b:18':'Anonymous concession that Shimon does not derive vav, then renewed witness-case objection completed7a1. Named discussed authority not turned into speaker; prior scoped answer preserved.',
'7a:1':'Completes6b18 witness-case question, not a standalone ruling or a duplicate question. Existing named-authority discussion continues; full evidence crosses folio.',
'7a:2':'Anonymous rarity reply scoped to distant witnesses and Shimon objection. Does not deny possibility or supply unmentioned frequency; prior no-delay answer not silently deleted.',
'7a:3':'Mishnah actual procedural question, local court step, two scholars, intercourse-on-road concern and Judah husband-trusted alternative retained. Context7a4–15 tests purported Rav supports, rebuts initial argument then scriptural revision and אבל אמרו distinction; no context core credit.'}
zero={'questions':'No separate explicit interrogative in this source core; conditional proposal or asserted/quoted rule preserved without fabricated question.','claims':'Core completes the cross-folio objection only; no independently asserted ruling invented.','positions':'No independent assertion beyond the cross-folio question here; position rows retained only where source-supported.','edges':'No directed relation is stated between this individual verse exclusion and another distinct claim; no invented disagreement or causal edge.'}
coverage=[];cells=[];allrows=R+reused
for core in scope['cores']:
 sid=core['id'];assert S[sid]['text_sha256']==core['text_sha256'];assert not any(c['segment_id']==sid and c['extraction_state']=='completed' for c in base['coverage']);ref=S[sid]['ref'];short=ref.removeprefix('Sotah ')
 for layer in r.LAYERS:
  items=[x for x in allrows if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])];ids=[x['id'] for x in items];result='records_found' if items else 'none_found_after_pass'
  if layer=='reconciliation':detail=notes[short]+' Actual source omission reread checked all timing/eligibility conditions, proposed consequences, named objectors versus quoted authorities, anonymous replies, alternative versions and continuation against linked records.'
  elif items:detail=notes[short]+' '+layer+' findings: '+' | '.join(str(x['content']) for x in items)
  else:detail=notes[short]+' '+layer+' zero rationale: '+zero[layer]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=detail))
  cells.append(dict(segment_id=sid,ref=ref,layer=layer,source_text_sha256=S[sid]['text_sha256'],observed_result=result,produced_record_ids=ids,observation=detail,evidence=[ev(short)],findings=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==sid]) for x in items],uncertainty=[u for x in items for u in x['uncertainty']],observer='/root/sanhedrin',independent_review=False))
p=dict(schema_version=r.VERSION,tractate=J['tractate'],owner='/root/sanhedrin',epoch=4,source_sha256=J['source_sha256'],protocol_sha256=J['protocol_sha256'],schema_sha256=J['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/sanhedrin',model_id=None),records=R,coverage=coverage,open_tails=base['open_tails']+[prefix+'s1',prefix+'s3'])
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert state==base and len(base['proposals'])==13
ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph]
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160 and all(n==201 for n in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(x==newrows[x['id']] for x in base['records'])
obs=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],scope_sha256=ready['proposed_scope_sha256'],source_sha256=J['source_sha256'],observer='/root/sanhedrin',independent_review=False,cells=cells,context_read=ready['context_refs'],extra_context_coverage=False,prospective_gate211='Producer findings/zero dispositions; independent comparison and admission separate.')
baseids={x['id'] for x in base['records']};newids={x['id'] for x in R};deps=[]
for x in R:
 d=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in baseids|newids:d.add(v)
 assert d<=baseids|newids;deps.append(dict(record_id=x['id'],new_dependencies=sorted(d&newids),accepted_base_dependencies=sorted(d&baseids)))
oldreceipt=Path('F:/Sefaria_QA/readiness_20261202_cycle4/L02_sotah/promoted/ACTUAL_PROMOTION_RECEIPT.json');oldauth=oldreceipt.parent/'AUTHORIZATION_016.json'
inventory=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],dependencies=deps,reused_context_records=[dict(id=x['id'],record_sha256=r.sha(r.encoded(x))) for x in reused],reused_core_refs=['Sotah 6b:4'],prior_completed_cells_for_reused_cores=0,new_completed_cells_for_reused_cores=8,equivalent_new_records_created=0,base_records_unchanged=len(base['records']),native_supersessions=[],prior_qualification_provenance=[dict(path=str(oldreceipt),sha256=r.sha(oldreceipt.read_bytes())),dict(path=str(oldauth),sha256=r.sha(oldauth.read_bytes()))],policy='Prior301/310/351/354failure+correction/364/375 judgments and qualifications retained, not overwritten or re-adjudicated. Historical canonical rows immutable.')
exposure=dict(actual_preparer='/root/sanhedrin',current20_independent_labels_seen=False,current_method='Original source and neutral packet; no independent_reader directory or source-only reader output/messages accessed.',prior_history=['Earlier bounded repair requests and promotion authorization qualifications retained'],canonical_writes=False)
for name,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('dependency_inventory.json',inventory),('review_exposure.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'] and r.read(job/'OWNER.json')==auth['owner']
receipt=dict(status='DETACHED_SOURCE_PREPARED_NOT_PROMOTED',actual_preparer='/root/sanhedrin',owner=auth['owner'],base_snapshot_sha256=auth['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),dependency_inventory_sha256=r.sha(r.encoded(inventory)),scope_sha256=ready['proposed_scope_sha256'],source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],authorization_sha256=r.sha(ap.read_bytes()),base_replay_pass=True,historical_proposals_replayed=13,native_detached_apply_pass=True,old_records_unchanged=len(base['records']),new_records=len(R),reused_accepted_context_records=len(reused),exact_cores=20,exact_cells=160,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_review_completed=False,ml_eligible=False,next_unprocessed='Sotah 7a:4',unresolved_record_ids=[x['id'] for x in R if x['uncertainty']],reproduction='Run build_candidate.py from pinned production worktree; immutable same bytes or fail. No canonical submit/replay/export.',files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print('HASHES',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],receipt['dependency_inventory_sha256'],r.sha((out/'DRAFT_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(coverage),len(reused))
