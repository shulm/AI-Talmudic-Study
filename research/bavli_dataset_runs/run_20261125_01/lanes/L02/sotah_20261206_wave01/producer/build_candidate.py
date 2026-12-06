from pathlib import Path
import sys
sys.path.insert(0,'research/bavli_production_v1');import runner as r
out=Path(__file__).parent;parent=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah')
ap=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/rolling_wave_001/SOTAH_ROLLING_BLOCK_01_AUTHORITY.json');auth=r.read(ap);assert r.sha(ap.read_bytes())=='eeb51a540eca84036edd4877682f2622e3329db5b31bb90a72ec02c745f5e0da';ready=r.read(parent.parent/'READINESS_001.json');scope=r.read(parent/'PROPOSED_SCOPE.json');w=ready['windows'][0]
assert r.sha((parent/'PROPOSED_SCOPE.json').read_bytes())==w['scope_sha256'];assert r.sha((parent/'SOURCE_PACKET.json').read_bytes())==w['source_packet_sha256'];assert scope['cores']==auth['core_coordinates'];assert r.read(job/'OWNER.json')==auth['owner'];assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256']
J,S=r.load(job);base=r.current(job);byref={x['ref']:x for x in S.values()};R=[];prefix='sot.r1.'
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
coreids={x['id'] for x in scope['cores']};reused=[x for x in base['records'] if x['release_state']=='valid' and any(e['segment_id'] in coreids for e in x['evidence'])];assert not reused
claim('01','7a:4','תרי ואיהו הא תלתא','שני תלמידי החכמים עם הבעל הם שלושה.',status='Anonymous count underlying proposed proof')
q('02','7a:4',"לימא מסייע לי' לרב",'האם מכאן סיוע לדברי רב?')
claim('02','7a:4','לא שנו אלא בעיר אבל בדרך עד דאיכא שלשה','רב מבחין: בעיר הדין הקודם, אבל בדרך נדרשים שלושה.','רב',conds=['ייחוד בדרך לעומת בעיר'],status='Reported Rav rule, proposed support later rejected',unc=['Antecedent לא שנו is not restated in this source clause; no silent reconstructed quotation.'])
claim('03','7a:4','שמא יצטרך אחד מהן לנקביו ונמצא אחד מהן מתייחד עם הערוה','חשש שאחד יצטרך לנקביו והאחר יימצא מתייחד עם הערווה הוא הטעם.','רב',conds=['בדרך','אחד נפרד לצרכיו']);edge('03','7a:4','c03','c02','support')
add('t02','attributions','7a:4',dict(surface='רב יהודה',role='transmitter',candidates=['רב יהודה'],scope=prefix+'c02/c03; reported Rav rule and reason',transmission_chain=['רב יהודה','רב']),'דאמר רב יהודה אמר רב',[prefix+'c02',prefix+'c03'])
edge('proposal02','7a:4','q02','c02','support');row('eproposal02')['uncertainty']=['Proposed supporting question only; rejected next core.']
claim('04','7a:5','לא הכא היינו טעמא כי היכי דליהוו עליה סהדי','אין סיוע: כאן הטעם שיהיו עליו עדים.','anonymous reply',question='q02',status='Rejects inference, not Rav rule');edge('04','7a:5','c04','q02','answer');edge('reject04','7a:5','c04','q02','objection')
claim('05','7a:6','תלמידי חכמים אין כולי עלמא לא','המינוי הוא לתלמידי חכמים, ולא לכל אדם.',status='Inference from Mishnah qualification')
q('06','7a:6','לימא מסייע ליה לאידך דרב','האם מכאן סיוע לדין האחר של רב?')
claim('06','7a:6','לא שנו אלא כשרין אבל פרוצין אפילו עשרה נמי לא','רב מבחין בין כשרים לפרוצים: בפרוצים אפילו עשרה אינם מספיקים.','רב',conds=['פרוצים לעומת כשרים'],status='Reported rule; proposed support not accepted')
claim('07','7a:6','מעשה היה והוציאוה עשרה במטה','מובא מעשה שהוציאוה עשרה במיטה.','רב',status='Reported incident supporting caution',unc=['No invented names, location or further details of incident.']);edge('07','7a:6','c07','c06','support')
add('t06','attributions','7a:6',dict(surface='רב יהודה',role='transmitter',candidates=['רב יהודה'],scope=prefix+'c06/c07; reported rule and incident',transmission_chain=['רב יהודה','רב']),'דאמר רב יהודה אמר רב',[prefix+'c06',prefix+'c07'])
claim('08','7a:7','לא הכא היינו טעמא דידעי לאתרויי ביה','אין סיוע: כאן הטעם שיודעים להתרות בו.','anonymous reply',question='q06',status='Rejects proposed support without rejecting quoted Rav rule');edge('08','7a:7','c08','q06','answer')
claim('09','7a:8','תניא רבי יהודה אומר בעלה נאמן מקל וחומר','בברייתא רבי יהודה אומר שבעלה נאמן מכוח קל וחומר.','רבי יהודה',status='Initial rationale, later rebuttal and verse revision preserved')
claim('10','7a:8','ומה נדה שהיא בכרת בעלה נאמן עליה סוטה שהיא בלאו לא כל שכן','מנידה בכרת שבעלה נאמן עליה נלמד קל וחומר לסוטה בלאו.','רבי יהודה',conds=['נידה בכרת','סוטה בלאו'],status='Initial a-fortiori warrant');edge('10','7a:8','c10','c09','support')
claim('11','7a:9','נדה דכרת חמירא ליה ומהימן','לרבנן, כרת בנידה חמור בעיניו ולכן נאמן.','רבנן',conds=['נידה בכרת'])
claim('12','7a:9','סוטה דלאו לא חמירא ליה ולא מהימן','לרבנן, הלאו בסוטה אינו חמור בעיניו ולכן אינו נאמן.','רבנן',conds=['סוטה בלאו']);edge('12','7a:9','c12','c10','objection');edge('dist12','7a:9','c12','c11','distinction')
q('13','7a:10','ורבי יהודה מק"ו מייתי לה והא רבי יהודה מקראי מייתי לה','האם רבי יהודה לומד מקל וחומר, והרי הוא לומד מפסוקים?')
claim('13','7a:10','מן התורה האיש מביא את אשתו','מן התורה האיש מביא את אשתו.','anonymous baraita first tanna',status='Quoted first opinion, not silently assigned to Judah')
claim('14','7a:10','אבל אמרו חכמים מוסרין לו שני תלמידי חכמים שמא יבא עליה בדרך','חכמים אמרו למסור לו שני תלמידי חכמים מחשש שיבוא עליה בדרך.','anonymous baraita first tanna',conds=['בדרך'],status='Rabbinic qualification decisive in7a15');edge('14','7a:10','c14','c13','qualification')
claim('15','7a:10','דתניא (במדבר ה, טו) והביא האיש את אשתו אל הכהן','והביא האיש את אשתו אל הכהן הוא הפסוק המצוטט.','anonymous baraita first tanna',status='Verse warrant for Torah-level statement');edge('15','7a:10','c15','c13','support')
claim('16','7a:11','רבי יוסי אומר בעלה נאמן עליה מקל וחומר','רבי יוסי אומר שבעלה נאמן מכוח קל וחומר.','רבי יוסי',status='Separate quoted authority occurrence, not Judah')
claim('17','7a:11','ומה נדה שהיא בכרת בעלה נאמן עליה סוטה שהיא בלאו לא כ"ש','רבי יוסי דורש קל וחומר מנידה בכרת לסוטה בלאו.','רבי יוסי',conds=['נידה בכרת','סוטה בלאו']);edge('17','7a:11','c17','c16','support')
claim('18','7a:12','לא אם אמרת בנדה שכן יש לה היתר תאמר בסוטה שאין לה היתר','משיבים לו שיש לנידה היתר ולסוטה אין היתר, ולכן אין ההשוואה עומדת.','anonymous collective respondents',conds=['השוואת נידה וסוטה'],status='Response to Yosei in quoted baraita')
claim('19','7a:12','ואומר (משלי ט, יז) מים גנובים ימתקו וגו\'','מים גנובים ימתקו מובא לתמיכת התשובה.','anonymous collective respondents');edge('19','7a:12','c19','c18','support');edge('18','7a:12','c18','c17','objection')
claim('20','7a:13','מן התורה האיש מביא את אשתו אל הכהן','רבי יהודה אומר שמן התורה האיש מביא את אשתו לכהן.','רבי יהודה',status='Scriptural rationale in quoted sequence, replaces initial argument')
claim('21','7a:13',"שנא' והביא האיש את אשתו",'והביא האיש את אשתו תומך בדברי רבי יהודה.','רבי יהודה');edge('21','7a:13','c21','c20','support')
claim('22','7a:14','אמר להו קל וחומר ברישא','רבי יהודה אמר להם תחילה קל וחומר.','anonymous narrator',status='Chronological reconstruction of Judah argument',question='q13')
claim('23','7a:14','ופרכוה','הם פרכו את הקל וחומר.','anonymous narrator',status='Narrated rejection of argument, not rejection of final position',question='q13')
claim('24','7a:14','והדר אמר להו קרא','אחר כך הביא להם פסוק.','anonymous narrator',status='Narrated replacement of warrant',question='q13')
for k in ['22','23','24']:edge(k,'7a:14','c'+k,'q13','answer')
edge('revision24','7a:14','c20','c10','correction')
add('reported22','attributions','7a:14',dict(surface='רבי יהודה contextual antecedent',role='quoted_authority',candidates=['רבי יהודה'],scope=prefix+'c22/c24; subject of narrated argument sequence, not narrator',transmission_chain=[]),links=[prefix+'c22',prefix+'c24'],unc=['Name supplied from preceding Judah discussion; no repeated name in this clause.'])
q('25','7a:15','רבי יהודה היינו תנא קמא','במה נבדל רבי יהודה מן התנא הראשון?')
claim('25','7a:15','איכא בינייהו אבל אמרו','ההבדל הוא אבל אמרו, התקנה החכמית שנזכרה לעיל.',conds=['תנא קמא לעומת רבי יהודה'],question='q25',status='Distinction preserves Torah/rabbinic levels; no collapse to agreement');edge('25','7a:15','c25','q25','answer');edge('difference25','7a:15','c20','c14','distinction')
for k,quote,prop,conds in [
('26','היו מעלין אותה לבית דין הגדול שבירושלים','מעלים אותה לבית הדין הגדול בירושלים.',[]),
('27','ומאיימין עליה כדרך שמאיימין על עדי נפשות','מאיימים עליה כדרך שמאיימים על עדי נפשות.',[]),
('28','ואומר לה בתי הרבה יין עושה הרבה שחוק עושה הרבה ילדות עושה הרבה שכנים הרעים עושין','אומרים לה דברי פנייה על השפעת יין, שחוק, ילדות ושכנים רעים.',[]),
('29','עשי לשמו הגדול שנכתב בקדושה שלא ימחה על המים','מפצירים בה לעשות לשמו הגדול שלא יימחה על המים.',[]),
('30','ואומר לפניה דברים שאינם כדי לשומען היא וכל משפחת בית אביה','אומרים לפניה דברים שאינם כדי לשומעם היא וכל משפחת בית אביה.',[]),
('31','אם אמרה טמאה אני שוברת כתובתה ויוצאת','אם אמרה טמאה אני, שוברת כתובתה ויוצאת.',['אמרה טמאה אני']),
('32','ואם אמרה טהורה אני מעלין אותה לשער המזרח שעל פתח שער נקנור','אם אמרה טהורה אני, מעלים אותה לשער המזרח שבפתח שער ניקנור.',['אמרה טהורה אני']),
('33','ששם משקין את הסוטות ומטהרין את היולדות ומטהרין את המצורעין','שם משקים סוטות ומטהרים יולדות ומצורעים.',[])]:
 ref={'26':'7a:16','27':'7a:16','28':'7a:17','29':'7a:18','30':'7a:18','31':'7a:19','32':'7a:20','33':'7a:20'}[k]
 claim(k,ref,quote,prop,'anonymous Mishnah',conds=conds,status='Quoted procedural source; later explanation retained as context, not modern instruction')
for k in ['28','33']:row('u'+k)['content']['composition']='composite'
row('c28')['uncertainty']=['Exhortation lists possible influences; not finding that any occurred for a particular woman.']
row('c31')['uncertainty']=['שוברת literal preserved;7b13–14 Abaye מקרעת proposal and Rava no-written-ketubah explanation read as context, not silently substituted.']
claim('34','7a:21','וכהן אוחז בבגדיה אם נקרעו נקרעו ואם נפרמו נפרמו עד שהוא מגלה את לבה','הכהן אוחז בבגדיה, אם נקרעו או נפרמו כך הוא, עד גילוי לבה.','anonymous Mishnah',conds=['המשך ההליך לאחר אמירת טהורה אני'],status='Source procedure, tears/splitting retained without invented distinction');row('u34')['content']['composition']='composite'
claim('35','7a:21','וסותר את שערה','סותר את שערה.','anonymous Mishnah',conds=['אותו שלב בהליך'])
claim('36','7a:21','רבי יהודה אומר אם היה לבה נאה לא היה מגלהו','רבי יהודה אומר שאם לבה נאה לא מגלהו.','רבי יהודה',conds=['לבה נאה'],status='Conditioned exception; later comparative discussion read')
claim('37','7a:21','ואם היה שערה נאה לא היה סותר','אם שערה נאה, אינו סותרו.','רבי יהודה',conds=['שערה נאה']);edge('36','7a:21','c36','c34','qualification');edge('37','7a:21','c37','c35','qualification')
claim('38','7a:22','היתה מתכסה בלבנים מכסה בשחורים','אם הייתה מכוסה בלבנים, מכסים בשחורים.','anonymous Mishnah',conds=['מכוסה בלבנים'],unc=['8b4 qualifies with unattractive clothing if black is attractive; core text unchanged, context not credited.'])
claim('39','7b:1','וקטליאות נזמים וטבעות מעבירין ממנה','מסירים ממנה כלי זהב, קטליאות, נזמים וטבעות.','anonymous Mishnah',conds=['היו עליה התכשיטים הללו'],status='Cross-folio list begins7a22');carry('39',['7a:22','7b:1'])
claim('40','7b:1','כדי לנוולה','מסירים את התכשיטים כדי לנוולה.','anonymous Mishnah',conds=['הסרת תכשיטים']);edge('40','7b:1','c40','c39','support')
claim('41','7b:1','ואחר כך מביא חבל מצרי וקושרו למעלה מדדיה','אחר כך מביאים חבל מצרי וקושרים למעלה מדדיה.','anonymous Mishnah',conds=['אחר הסרת התכשיטים'],status='Sequence retained; purpose/necessity question answered in8b6–7 context')
edge('count01','7a:4','c01','q02','support');edge('basis05','7a:6','c05','q06','support')
for k in ['02','03','06','07','09','10','13','14','15','16','17','18','19','20','21']:row('a'+k)['content']['role']='quoted_authority' if not row('a'+k)['content']['surface'].startswith('anonymous') else 'anonymous'
groups=[('s1',['7a:'+str(i) for i in range(4,8)],'Proposed supports for Rav and their local rejection','open_left'),('s2',['7a:'+str(i) for i in range(8,16)],'Husband trust arguments, objections, warrant revision and rabbinic distinction','closed'),('s3',['7a:'+str(i) for i in range(16,23)]+['7b:1'],'Mishnah Jerusalem procedure; list and explanation continue','open_right')]
for k,refs,title,boundary in groups:
 add(k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]));R[-1]['evidence']=[ev(ref) for ref in refs]
e=edge('previous','7a:4','sot.c5.s3','s1','continuation');e['origin']='editorial_inference';e['content']['explicitness']='editorial_reconstruction'
notes={
'7a:4':'Three-person count underlies proposed Rav support. Rav rule and risk reason separately retained; Judah transmitter distinct. Proposal is questioned and rejected next core, not accepted as proof.',
'7a:5':'Anonymous no-answer gives witness purpose and rejects proposed support, without rejecting Rav own law.',
'7a:6':'Scholar-only inference, second support question, Judah→Rav fit/profligate distinction and ten-in-bed incident retained. No invention of incident details.',
'7a:7':'Anonymous rejection supplies ability-to-warn rationale, not rejection of quoted Rav rule.',
'7a:8':'Quoted Judah trusted-husband position and original a-fortiori argument distinct. Later rebuttal/scriptural replacement preserved in7a14.',
'7a:9':'Rabbis reverse severity inference: niddah karet is taken seriously; sotah negative prohibition is not. Conditions and trust polarity distinct.',
'7a:10':'Explicit question about Judah rationale; anonymous baraita first tanna Torah escort, verse warrant, and rabbinic two-scholar exception retained separately. Not all quoted text assigned to Judah.',
'7a:11':'Yosei separately reports same style of argument, preserving source occurrence rather than merging with Judah.',
'7a:12':'Unnamed collective reply to Yosei distinguishes future permission for niddah from sotah, with stolen-water verse warrant. No named respondent invented.',
'7a:13':'Judah scriptural escort statement and supporting verse retained, later distinguished from first tanna at rabbinic level.',
'7a:14':'Anonymous narrative preserves Judah initial argument, its rejection, then scripture. Judah subject attribution qualified by context; anonymous narrator remains separate.',
'7a:15':'Explicit sameness question and אבל אמרו distinction preserve Torah/rabbinic levels. No collapse into agreement or claim final consensus.',
'7a:16':'Mishnah ascent to great Jerusalem court and capital-witness-style warning separate.7b3 authority/derivation and7b4–5 before/after scroll-erasure distinction read as context, not extra core credit.',
'7a:17':'Four named influences in exhortation preserved as composite speech: wine, laughter, youth and bad neighbors. Not a finding that any influence occurred.',
'7a:18':'Appeal against erasure of holy name and words before woman/family retained separately.7b6–12 explanatory stories and confessional qualification read as context.',
'7a:19':'Confession condition, literal שוברת כתובתה and departure retained.7b13–14 initial inference/Abaye alternative/Rava objection and unwritten-ketubah setting read; no silent substitution into core quotation.',
'7a:20':'Purity assertion condition, east/Nicanor gate, sotah/postpartum/leper uses retained.7b15–8a3 movement and additional analogous cases remain context.',
'7a:21':'Garment grasping, tearing/splitting, chest exposure and hair loosening retained; Judah separate beauty exceptions for chest/hair.8a10–8b3 derivation and revised comparative explanations read without assigning a new final consensus.',
'7a:22':'White-to-black clothing condition plus start of jewelry list. Full jewelry proposition spans7b1; no duplication at folio.8b4 unattractive-clothing qualification read as context.',
'7b:1':'Cross-folio full jewelry list, removal purpose, subsequent Egyptian-rope tie above breasts separately retained.8b5 rejected adornment hypothesis and8b6–7 rope purpose/necessity exchange read as context; successor core untouched.'}
zero={'questions':'No separate explicit question in this response, quoted rule or narrative core; no fabricated procedural interrogative.','claims':'No independent assertion in this core beyond retained question.', 'positions':'No source-supported independent position added for a question-only core.','edges':'No directed relation between distinct claims is explicit in this procedural clause; order/conditions preserved within records, no fabricated dispute.'}
coverage=[];cells=[]
for core in scope['cores']:
 sid=core['id'];assert S[sid]['text_sha256']==core['text_sha256'];assert not any(c['segment_id']==sid and c['extraction_state']=='completed' for c in base['coverage']);ref=S[sid]['ref'];short=ref.removeprefix('Sotah ')
 for layer in r.LAYERS:
  items=[x for x in R if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])];ids=[x['id'] for x in items];result='records_found' if items else 'none_found_after_pass'
  detail=notes[short]+(' Source omission reread checked literal clauses, conditions, quoted/reported authorities, anonymous voices, initial proposals/revisions, full continuation and linked rows.' if layer=='reconciliation' else (' '+layer+' findings: '+' | '.join(str(x['content']) for x in items) if items else ' '+layer+' zero rationale: '+zero[layer]))
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=detail))
  cells.append(dict(segment_id=sid,ref=ref,layer=layer,source_text_sha256=S[sid]['text_sha256'],observed_result=result,produced_record_ids=ids,observation=detail,evidence=[ev(short)],findings=[dict(record_id=x['id'],content=x['content'],evidence=[e for e in x['evidence'] if e['segment_id']==sid]) for x in items],uncertainty=[u for x in items for u in x['uncertainty']],observer='/root/sanhedrin',independent_review=False))
p=dict(schema_version=r.VERSION,tractate=J['tractate'],owner='/root/sanhedrin',epoch=4,source_sha256=J['source_sha256'],protocol_sha256=J['protocol_sha256'],schema_sha256=J['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/sanhedrin',model_id=None),records=R,coverage=coverage,open_tails=base['open_tails']+[prefix+'s1',prefix+'s3'])
for path,h in ready['actual_code_hashes'].items():assert r.sha(Path(path).read_bytes())==h
assert r.sha(Path(ready['source_file']).read_bytes())==J['source_sha256']
state=r.empty()
try:
 for h in base['proposals']:
  path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
 assert state==base and len(base['proposals'])==14
 ph=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[ph]
except Exception as exc:
 failure=dict(error=repr(exc),candidate_sha256=r.sha(r.encoded(p)));r.immutable(out/('NATIVE_FAILURE_'+failure['candidate_sha256']+'.json'),r.encoded(failure));r.immutable(out/('FAILED_CANDIDATE_'+failure['candidate_sha256']+'.json'),r.encoded(p));raise
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160 and all(n==221 for n in r.report(pred,S)['completed_by_layer'].values())
newrows={x['id']:x for x in pred['records']};assert all(x==newrows[x['id']] for x in base['records'])
obs=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],scope_sha256=w['scope_sha256'],source_sha256=J['source_sha256'],observer='/root/sanhedrin',independent_review=False,cells=cells,context_read=[x['ref'] for x in r.read(parent/'SOURCE_PACKET.json')['context']],extra_context_coverage=False)
baseids={x['id'] for x in base['records']};newids={x['id'] for x in R};deps=[]
for x in R:
 d=set(x['links'])
 for k in ['source_id','target_id','claim_id','question_id','scope']:
  v=x['content'].get(k)
  if isinstance(v,str) and v in baseids|newids:d.add(v)
 assert d<=baseids|newids;deps.append(dict(record_id=x['id'],new_dependencies=sorted(d&newids),accepted_base_dependencies=sorted(d&baseids)))
inventory=dict(candidate_sha256=ph,base_snapshot_sha256=auth['base_snapshot_sha256'],dependencies=deps,reused_context_records=[],prior_completed_cells_for_reused_cores=0,base_records_unchanged=len(base['records']),native_supersessions=[],policy='Prior qualifications, chronology and all canonical records preserved; no review/admission inferred. Successor blocks inactive.')
exposure=dict(actual_preparer='/root/sanhedrin',current20_independent_labels_seen=False,current_method='Neutral source packet and original source only; separate reader outputs/messages not accessed.',prior_history='Earlier promotion029 embedded reader-side intake assessments after freeze; retained, not erased.',canonical_writes=False)
for name,obj in [('candidate_epoch4.json',p),('predicted_snapshot.json',pred),('exact_cell_observations.json',obs),('dependency_inventory.json',inventory),('review_exposure.json',exposure)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256'] and r.read(job/'OWNER.json')==auth['owner']
from datetime import datetime,timezone
receipt=dict(status='DETACHED_BLOCK01_FROZEN_NOT_PROMOTED',utc_freeze=datetime.now(timezone.utc).isoformat(),owner=auth['owner'],base_snapshot_sha256=auth['base_snapshot_sha256'],candidate_sha256=ph,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),dependency_inventory_sha256=r.sha(r.encoded(inventory)),scope_sha256=w['scope_sha256'],source_sha256=J['source_sha256'],schema_sha256=J['schema_sha256'],protocol_sha256=J['protocol_sha256'],authority_sha256=r.sha(ap.read_bytes()),base_replay_pass=True,historical_proposals_replayed=14,native_detached_apply_pass=True,old_records_unchanged=len(base['records']),new_records=len(R),reused_accepted_context_records=0,exact_cores=20,exact_cells=160,predicted_completed_by_layer=r.report(pred,S)['completed_by_layer'],canonical_unchanged=True,promotion_authorized=False,independent_review_completed=False,ml_eligible=False,next_unprocessed='Sotah 7b:2',successors_active=False,token_usage=None,cost=None,files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='DRAFT_RECEIPT.json'})
# Stable receipt on deterministic rerun; UTC of first freeze remains immutable.
if (out/'DRAFT_RECEIPT.json').exists():receipt['utc_freeze']=r.read(out/'DRAFT_RECEIPT.json')['utc_freeze']
r.immutable(out/'DRAFT_RECEIPT.json',r.encoded(receipt));print('HASHES',ph,receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],receipt['dependency_inventory_sha256'],r.sha((out/'DRAFT_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(coverage))
