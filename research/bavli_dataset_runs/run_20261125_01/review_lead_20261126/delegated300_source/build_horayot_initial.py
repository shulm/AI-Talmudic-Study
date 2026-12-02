import json,re,hashlib,pathlib,datetime
import jsonschema
ROOT=pathlib.Path(__file__).resolve().parent
JOB=ROOT.parent/'jobs/bavli_horayot_next300.json'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB)=='bd3e9a6aade9c683dae64d337a393833d2dbec37860db1965826e351da1074ac'
assert sha(j['source']['path'])==j['source']['sha256']
for d in j['common_documents']: assert sha(d['path'])==d['sha256']
s=json.loads(pathlib.Path(j['source']['path']).read_text(encoding='utf-8-sig'))
refs=[f'Horayot 8a:{n}' for n in range(1,23)]+[f'Horayot 8b:{n}' for n in range(1,14)]+[f'Horayot 9a:{n}' for n in range(1,15)]+[f'Horayot 9b:{n}' for n in range(1,13)]
texts={};sid={}
for ref in refs:
 d,side,n=re.search(r'(\d+)([ab]):(\d+)',ref).groups();i=int(d)*2-2+(side=='b');k=int(n)-1
 texts[ref]=s['text'][i][k];sid[ref]='seg_'+hashlib.sha256(f"Horayot|{s['versionTitle']}|{i}|{k}".encode()).hexdigest()[:20]
R=[];keys={}
def ev(ref,q=None):
 t=texts[ref];q=t if q is None else q;a=t.index(q);return {'segment_id':sid[ref],'start_char':a,'end_char':a+len(q),'quote':q}
def rec(layer,ref,q,content,key=None,links=(),unc=(),origin='source_paraphrase'):
 id='hor300_'+layer+'_'+str(len(R)+1);R.append(dict(id=id,layer=layer,evidence=[ev(ref,q)],content=content,origin=origin,uncertainty=list(unc),links=list(links),supersedes=None))
 if key:keys[key]=id
 return id
for ref in refs:
 boundary='open_left' if ref==refs[0] else 'open_right' if ref==refs[-1] else 'closed'
 rec('structure',ref,None,dict(title='Original segment '+ref,primary=True,boundary=boundary,legacy_ids=[]),key='s'+ref)
def C(ref,q,p,h='anonymous discussion',mode='asserted',cond=(),key=None,unc=(),role='speaker'):
 ref='Horayot '+ref
 u=rec('utterances',ref,q,dict(textual_voice=h,discourse_role=mode,composition='atomic'),unc=unc)
 c=rec('claims',ref,q,dict(proposition=p,conditions=list(cond),scope=ref,assertion_mode=mode),key=key,links=[u],unc=unc)
 rec('attributions',ref,q,dict(surface=h,role='anonymous' if h=='anonymous discussion' else role,candidates=[] if h=='anonymous discussion' else [h],scope=c,transmission_chain=[]),links=[c],unc=unc,origin='editorial_inference' if h=='anonymous discussion' else 'source_paraphrase')
 rec('positions',ref,q,dict(holder_candidates=[] if h=='anonymous discussion' else [h],claim_id=c,question_id=None,conditions=list(cond),local_status=mode+'; local sugya only'),links=[c],unc=unc)
 return c
def Q(ref,q,p,cond=(),key=None):return rec('questions','Horayot '+ref,q,dict(formulation=p,question_origin='explicit',conditions=list(cond),answer_set_status='partial'),key=key)
def E(a,b,r,ref,q=None):rec('edges','Horayot '+ref,q,dict(source_id=keys[a],target_id=keys[b],relation=r,explicitness='source_explicit'),links=[keys[a],keys[b]])
C('8a:21','דבי רבי תנא אמר קרא (במדבר טו, כב) אשר דבר ה\' אל משה וכתיב (במדבר טו, כג) אשר צוה ה\' אליכם ביד משה איזו היא מצוה שהיא בדיבורו של הקב"ה וצוה על ידי משה הוי אומר זו עבודת כוכבים','The verses combine divine direct speech and Mosaic command, identifying idolatry.','דבי רבי',key='idol1',role='collective')
C('8a:21','דתנא רבי ישמעאל (שמות כ, ב) אנכי (שמות כ, ב) ולא יהיה לך מפי הגבורה שמענום','The first two commandments were heard directly from the divine power.','רבי ישמעאל',key='direct',role='quoted_authority')
Q('8a:21','איזו היא מצוה שהיא בדיבורו של הקב"ה וצוה על ידי משה','Which command combines direct divine speech with Mosaic command?',key='which1');E('idol1','which1','answer','8a:21');E('direct','idol1','support','8a:21')
rec('utterances','Horayot 8a:22',None,dict(textual_voice='דבי רבי ישמעאל',discourse_role='report introduction; continues in 8b:1',composition='atomic'),key='intro')
rec('attributions','Horayot 8a:22',None,dict(surface='דבי רבי ישמעאל',role='collective',candidates=['דבי רבי ישמעאל'],scope='following derivation in 8b:1',transmission_chain=[]),links=[keys['intro']])
C('8b:1','(במדבר טו, כג) למן היום אשר צוה ה\' והלאה לדורותיכם איזו היא מצוה שהיא נאמרה בתחלה הוי אומר זו עבודת כוכבים','The earliest command identifies the verses as idolatry.','דבי רבי ישמעאל','rejected',key='earliest',role='collective')
Q('8b:1','איזו היא מצוה שהיא נאמרה בתחלה','Which command was stated first?',key='firstq')
C('8b:1','והא אמר מר עשר מצות נצטוו ישראל במרה','Israel already received ten commandments at Marah.','מר','asserted',key='marah',unc=['The authority designated מר is not named here.'],role='quoted_authority')
Q('8b:1','והא אמר מר עשר מצות נצטוו ישראל במרה','Does the earlier Marah legislation defeat the earliest-command inference?',key='marahq')
C('8b:1','אלא מחוורתא כדשנינן מעיקרא:','Return to the earlier explanation; the first-command argument does not stand.',mode='reconciled',key='return',unc=['The back-reference does not uniquely name one of the earlier derivations; no forced choice between 8a:20 and 8a:21.'])
E('marah','earliest','objection','8b:1');E('return','earliest','correction','8b:1');E('earliest','firstq','answer','8b:1')
C('8b:2','אין חייבין על עשה ועל לא תעשה שבמקדש','The communal court is exempt for sanctuary positive and negative commandments.','anonymous Mishnah',cond=['Sanctuary impurity offences; communal liability clarified in 8b:4'],key='sanct')
C('8b:2','ואין מביאין אשם תלוי על עשה ועל לא תעשה שבמקדש','No suspensive guilt offering is brought for these sanctuary commandments.','anonymous Mishnah',cond=['Doubt concerning sanctuary offences'],key='guilt')
C('8b:3','אבל חייבין על עשה ועל לא תעשה שבנדה','Liability does apply to positive and negative menstruant commandments.','anonymous Mishnah',cond=['Communal erroneous ruling concerning niddah'])
C('8b:3','ומביאים אשם תלוי על עשה ועל לא תעשה שבנדה','A suspensive guilt offering applies to niddah positive and negative commandments.','anonymous Mishnah',cond=['Requisite doubt concerning niddah violation'])
Q('8b:3','איזו היא מצות עשה שבנדה','What is the positive niddah command?')
C('8b:3','פרוש מן הנדה','The positive command is withdrawal from the menstruant.','anonymous Mishnah')
C('8b:3','ומצות לא תעשה אל תבא על הנדה:','The negative command is not to approach the menstruant.','anonymous Mishnah')
Q('8b:4','מנא הני מילי דצבור לא מחייבי קרבן בעלמא ויחיד אשם תלוי נמי לא','What establishes both communal exemption and individual exemption from a suspensive guilt offering?',key='sourceq')
C('8b:5','נאמר ואשם בחטאת ובאשם תלוי ונאמר ואשמו בצבור מה ואשם ביחיד בחטאת קבועה אף ואשמו בצבור בחטאת קבועה','The shared guilt language limits communal liability to offences carrying a fixed sin offering.','רב יצחק בר אבדימי',key='fixed')
C('8b:6','ומה צבור בחטאת קבועה אף אשם תלוי נמי אין בא אלא על ספק חטאת קבועה','The communal fixed-offering rule restricts suspensive guilt to doubt of a fixed sin offering.','רב יצחק בר אבדימי',cond=['Doubt concerning fixed sin offering'],key='fixedg',unc=['Attribution is continuation of the speech begun in 8b:5.'])
Q('8b:6','אמרי אי הכי קרבן עולה ויורד נמי הא כתיב (ויקרא ה, ה) והיה כי יאשם לאחת מאלה','Why not extend to the variable offering, which also has guilt language?',key='variableq')
C('8b:6','דנין (אשם מן אשמו) [אשם מן אשם] ואין דנין אשם מן יאשם','The proposed answer distinguishes אשם from יאשם.',mode='challenged',key='morph',unc=['Original parenthesized/bracketed variant is preserved; not normalized into a single reading.'])
Q('8b:7','ומאי נ"מ','Why should the verbal difference matter?',key='diffq')
C('8b:7','והא תני דבי רבי ישמעאל (ויקרא יד, לט) ושב הכהן ובא הכהן זו היא שיבה זו היא ביאה','The school of R. Ishmael equates return and coming, undermining a merely verbal distinction.','דבי רבי ישמעאל',key='returncome',role='quoted_authority')
Q('8b:7','ועוד נילף מן ואשם מטומאת מקדש וקדשיו דכתיב (ויקרא ה, ב) והוא טמא ואשם','Why not derive from the identical ואשם in sanctuary impurity?',key='identicalq')
C('8b:8','אמר רב פפא דנין ואשם ומצות ה\' מן ואשם ומצות ה\'','Require both ואשם and מצות ה in the analogy.','רב פפא',mode='challenged',key='papa')
Q('8b:8','א"ל רב שימי בר אשי לרב פפא ונילף ואשם ונשיאת עון מן ואשם ונשיא\' עון','Why not match ואשם plus bearing guilt instead?',key='shimiq')
rec('attributions','Horayot 8b:8','א"ל רב שימי בר אשי לרב פפא',dict(surface='רב שימי בר אשי',role='speaker',candidates=['רב שימי בר אשי'],scope=keys['shimiq'],transmission_chain=[]),links=[keys['shimiq']])
C('8b:9','אלא אמר ר"נ בר יצחק דנין ואשם ומצות ה\' אשר לא תעשינה מואשם ומצות ה\' אשר לא תעשינה','The analogy requires the full combination ואשם ומצות ה אשר לא תעשינה.','ר"נ בר יצחק',mode='reconciled',key='nachman')
C('8b:9','ואל יוכיח שמיעת קול וביטוי שפתים וטומאת מקדש וקדשיו שלא נאמר בהם ואשם ומצות ה\' אשר לא תעשינה:','Testimony oath, utterance oath and sanctuary impurity do not undermine the analogy because they lack the full phrase.','ר"נ בר יצחק',key='exclude')
E('fixed','sourceq','answer','8b:5');E('fixedg','fixed','analogy','8b:6');E('morph','variableq','answer','8b:6');E('returncome','morph','objection','8b:7');E('identicalq','morph','objection','8b:7');E('papa','identicalq','answer','8b:8');E('shimiq','papa','objection','8b:8');E('nachman','papa','correction','8b:9');E('exclude','nachman','support','8b:9')
C('8b:10','אין חייבין על שמיעת קול ועל ביטוי שפתים ועל טומאת מקדש וקדשיו','The communal court is exempt for testimony oath, utterance oath and sanctuary impurity.','רבי יוסי הגלילי',key='court',unc=['The attribution דברי רבי יוסי הגלילי grammatically follows the combined clause.'])
C('8b:10','והנשיא כיוצא בהם דברי רבי יוסי הגלילי','The nasi likewise is exempt in all these cases.','רבי יוסי הגלילי',key='yose')
C('8b:10','ר"ע אומר הנשיא חייב בכולן חוץ משמיעת הקול','The nasi is liable in all these categories except testimony oath.','ר"ע',key='akiva',cond=['Exception: testimony oath'])
C('8b:10','שהמלך לא דן ולא דנין אותו [לא מעיד ולא מעידין אותו]:','Royal exclusion from judgment/testimony explains the testimony-oath exemption.','ר"ע',key='king',unc=['Bracketed testimony words retained as original text.'])
E('king','akiva','support','8b:10')
Q('8b:11','מ"ט דר\' יוסי הגלילי','What is R. Yose HaGelili’s reason?',key='yoseq')
C('8b:11','אמר עולא מ"ט דר\' יוסי הגלילי אמר קרא והיה כי יאשם לאחת מאלה כל שמתחייב באחת מתחייב בכולן ושאין מתחייב באחת אין מתחיי\' בכולן','Ulla proposes that liability in one entails liability in all, and exemption from one entails exemption from all.','עולא',mode='rejected',key='ulla',unc=['A proposed explanation of R. Yose HaGelili, not independent attribution of the maintained rule to Ulla.'])
Q('8b:12','ואימא מתחיי\' באחת מהן ואע"פ שאין מתחיי\' בכולן','Could the verse mean liability in one even without liability in all?',key='oneq')
C('8b:12',None,'Alternative interpretation allows liability in one despite exemption elsewhere.',mode='hypothetical',key='one')
rec('utterances','Horayot 8b:13',None,dict(textual_voice='anonymous discussion quoting רבי ירמיה',discourse_role='replacement explanation introducing baraita continued at 9a:1',composition='composite'),key='jerintro')
rec('attributions','Horayot 8b:13','דתניא היה רבי ירמיה אומר',dict(surface='רבי ירמיה',role='quoted_authority',candidates=['רבי ירמיה (baraita; identity not harmonized with later homonyms)'],scope='baraita in 9a:1–2',transmission_chain=[]),links=[keys['jerintro']])
C('9a:1',None,'Eligibility for the variable offering requires potential poverty and wealth; nasi and anointed priest are excluded because they do not come to poverty.','רבי ירמיה (baraita)',key='poverty',cond=['Variable offering eligibility'])
C('9a:2','נשיא דכתיב (ויקרא ד, כב) ועשה אחת מכל מצות ה\' אלהיו מי שאין על גביו אלא ה\' אלהיו','The nasi is identified as having no superior except God.',key='nasiwealth',unc=['This is support in the poverty discussion; the wealth implication is inferential, not a literal statement of this clause.'])
C('9a:2','משיח דכתיב (ויקרא כא, י) והכהן הגדול מאחיו שהוא גדול מאחיו בנוי בכח בחכמה ובעושר','The high priest is greater than his brothers in beauty, strength, wisdom and wealth.',key='priestwealth',unc=['Anonymous continuation of the cited baraita; separate named speaker not supplied.'])
C('9a:2','אחרים אומרים מנין שאם אין לו גדלהו משל אחיו ת"ל והכהן הגדול מאחיו אשר יוצק על ראשו גדלהו מאחיו','If the high priest lacks wealth, his brothers provide it.','אחרים',key='others',cond=['He lacks wealth'],role='collective',unc=['אחרים is retained without identifying a named sage.'])
Q('9a:3','בעא מיניה רבינא מר"נ בר יצחק נשיא שנצטרע מהו מידחא דחי או מיפטר פטיר','For a nasi who becomes leprous, is the exemption temporary displacement or absolute exemption?',cond=['Nasi who becomes leprous'],key='leperq')
rec('attributions','Horayot 9a:3','בעא מיניה רבינא מר"נ בר יצחק',dict(surface='רבינא',role='speaker',candidates=['רבינא'],scope=keys['leperq'],transmission_chain=[]),links=[keys['leperq']])
C('9a:3','מידחא דחי','Temporary displacement is proposed as one alternative.',mode='queried',cond=['Nasi became leprous'],key='defer')
C('9a:3','או מיפטר פטיר','Absolute exemption is proposed as the other alternative.',mode='queried',cond=['Nasi became leprous'],key='exempt')
C('9a:3','א"ל דילך או דגזא','The respondent says דילך או דגזא; precise force and legal resolution remain uncertain.','ר"נ בר יצחק',mode='unresolved',key='gaz',unc=['No commentary imported to resolve דגזא or infer a categorical legal answer.'])
E('gaz','leperq','answer','9a:3','א"ל דילך או דגזא')
C('9a:4','תניא ר"ע אומר משיח פטור מכולן','R. Akiva exempts the anointed priest from all the variable-offering categories.','ר"ע',key='akivapriest')
Q('9a:4','אמר רבא מ"ט דר"ע','What is R. Akiva’s reason?',key='akivaq')
C('9a:4','אמר קרא (ויקרא ו, יג) זה קרבן אהרן ובניו זו באה חובה לו ואין אחרת באה חובה לו','Rava explains: this offering is obligatory for Aaron, but no other is obligatory for him.','רבא',key='rava',cond=['Context: exclusion from variable-offering obligations, not every priestly sacrifice'])
Q('9a:5','ואימא כי ממעט ליה רחמנא מדלי דלות ומאי ניהו עשירית האיפה אבל עניות ועשירו\' לא מעטיה רחמנא','Why not limit exclusion to the poorest tenth-ephah tier and retain poor/rich offerings?',key='tierq')
C('9a:5','ואימא כי ממעט ליה רחמנא מדלי דלות ומאי ניהו עשירית האיפה אבל עניות ועשירו\' לא מעטיה רחמנא','Exclusion only from the poorest tier is proposed.',mode='rejected',key='tier',cond=['Anointed priest; tenth-ephah tier only'])
C('9a:5','לא ס"ד דכתי\' (ויקרא ה, יג) וכפר עליו הכהן על חטאתו אשר חטא מאחת מאלה המתכפר באחת מתכפר בכולן ושאין מתכפר באחת אין מתכפר בכולן','The atonement verse links all tiers: exclusion from one excludes all.',mode='asserted',key='alltiers')
C('9a:6',None,'Applying that same rule to לאחת would contradict R. Akiva’s liability of the nasi except testimony oath.',mode='challenged',key='counter')
C('9a:7','אביי ורבא דאמרי תרוייהו מאחת משמע ליה לאחת לא משמע ליה','Abaye and Rava jointly distinguish מאחת from לאחת for R. Akiva.','אביי ורבא',key='dist',role='collective')
Q('9a:7','ומ"ש מאחת דמשמע ליה','Why does מאחת imply the rule?',key='whyfrom')
C('9a:8',None,'Placement at the final tenth-ephah tier establishes that obligation there entails all tiers; otherwise the phrase could occur in a wealthier tier.',key='placement')
E('oneq','ulla','objection','8b:12');E('poverty','ulla','correction','8b:13');E('poverty','yoseq','answer','9a:1');E('others','poverty','support','9a:2');E('rava','akivaq','answer','9a:4');E('rava','akivapriest','support','9a:4');E('tierq','rava','objection','9a:5');E('alltiers','tier','correction','9a:5');E('counter','alltiers','objection','9a:6');E('dist','counter','answer','9a:7');E('placement','whyfrom','answer','9a:8')
# Introduction and explicit segment continuations have structural endpoints only.
for a,b in [('8a:22','8b:1'),('8b:13','9a:1'),('9a:7','9a:8')]:
 E('sHorayot '+a,'sHorayot '+b,'continuation',b)
coverage=[]
core=set(j['core_refs']);semantic_context={'Horayot 9a:6','Horayot 9a:7','Horayot 9a:8'}
for ref in refs:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in R if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==sid[ref] for e in r['evidence'])]
  complete=ref in core or ref in semantic_context or layer=='structure'
  rationale='Original-source omission pass: checked named and anonymous voices, questions, conditions, local rejection/correction, and continuation; no additional record found in this layer.' if complete else 'Original context read for scope; full semantic annotation of this context segment is not claimed.'
  if ref=='Horayot 8a:22' and layer in ['claims','positions','questions']:rationale='Introduction only: teaching content continues in 8b:1; no standalone proposition or question.'
  if ref=='Horayot 8b:13' and layer in ['claims','positions','questions']:rationale='Replacement-teaching introduction only; substantive explanation continues in 9a:1.'
  coverage.append(dict(segment_id=sid[ref],layer=layer,extraction_state='completed' if complete else 'in_progress',extraction_result=('records_found' if ids else 'none_found_after_pass') if complete else None,record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Horayot',owner='source_only_reader_placeholder_not_authority',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_horayot300',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
def write(name,obj):
 path=ROOT/name
 with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
schema=json.loads(pathlib.Path(j['common_documents'][1]['path']).read_text(encoding='utf-8-sig'));jsonschema.Draft202012Validator(schema).validate(p)
byid={r['id']:r for r in R};assert len(byid)==len(R)
for r in R:
 for e in r['evidence']:
  ref=next(ref for ref in refs if sid[ref]==e['segment_id']);assert texts[ref][e['start_char']:e['end_char']]==e['quote']
 for id in r['links']:assert id in byid and byid[id]['supersedes'] is None
 if r['layer']=='positions':
  assert byid[r['content']['claim_id']]['layer']=='claims'
  if r['content']['question_id']:assert byid[r['content']['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  allowed={'structure'} if r['content']['relation']=='continuation' else {'claims','questions','positions','utterances'}
  for k in ['source_id','target_id']:assert byid[r['content'][k]]['layer'] in allowed
for c in coverage:
 for id in c['record_ids']:
  r=byid[id];assert c['layer']=='reconciliation' or r['layer']==c['layer'];assert any(e['segment_id']==c['segment_id'] for e in r['evidence'])
for ref in refs:
 intervals=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid[ref]);assert intervals==[(0,len(texts[ref]))]
for co in j['source_coordinates']:assert hashlib.sha256(texts[co['ref']].encode()).hexdigest()==co['text_sha256']
assert set(j['minimum_context_refs'])<=set(refs)
assert len(p['open_tails'])==len(set(p['open_tails']))
write('horayot300_initial_reading.json',p)
write('horayot300_exposure.json',dict(artifact_kind='reader_exposure_declaration_not_platform_telemetry',accessed_inputs=[dict(path=str(JOB),sha256=sha(JOB))]+j['common_documents']+[j['source']],source_refs_read=refs,core_refs=j['core_refs'],minimum_context_refs=j['minimum_context_refs'],additional_context_refs=[r for r in refs if r not in j['minimum_context_refs']],other_exposure=['Parent assignment text and inherited system/developer/user context; no producer labels supplied in task.','Self-authored build script and generated validation in this directory.','Python standard library and jsonschema runtime; no repository utilities or review histories loaded.'],not_read=['AGENT_HANDOFF.md','producer data','prior reviews','repository history'],limits='Self-report of accessed inputs, not a platform-certified blindness audit. Owner/epoch placeholders confer no production authority. No production comparison performed.'))
write('horayot300_validation.json',dict(schema=True,source_hash=True,job_hash=True,common_hashes=True,coordinate_hashes=True,exact_unicode_offsets=True,typed_graph=True,active_foreign_keys=True,coverage_links=True,primary_partitions=True,open_tails_exact=True,core_count=len(core),core_eight_layer_coverage=True,minimum_context_read_count=len(j['minimum_context_refs']),total_source_segments_read=len(refs),record_count=len(R),context_semantics='Only 9a:6–8 fully annotated; all other noncore segments read and structurally inventoried, not credited as completed semantic extraction.',semantic_limitations=['AI provisional source-only reading; no scholarly certification, admission or task eligibility.','דילך או דגזא left unresolved.','כדשנינן מעיקרא target not forced.','Anonymous question voices not assigned to surrounding named speakers.','No named-person identity harmonization for רבי ירמיה, אחרים or מר.'],reconciliation='Second source-based pass checked every core against the manually entered clauses; introduction-only segments and rhetorical alternatives explicitly retained.'))
names=['build_horayot_initial.py','horayot300_initial_reading.json','horayot300_exposure.json','horayot300_validation.json']
write('horayot300_initial_manifest.json',dict(artifact_kind='frozen_source_only_reading_manifest',frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),comparison_performed=False,immutability='Files created exclusively; any later corrections must use additive versioned artifacts.',files=[dict(path=str(ROOT/n),sha256=sha(ROOT/n)) for n in names]))
print(json.dumps(dict(manifest=str(ROOT/'horayot300_initial_manifest.json'),sha256=sha(ROOT/'horayot300_initial_manifest.json'),records=len(R)),indent=2))
