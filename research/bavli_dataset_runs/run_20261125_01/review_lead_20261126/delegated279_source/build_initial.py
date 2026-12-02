import json, hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).parent
JOB=ROOT.parent/'jobs/bavli_horayot_next279.json'
j=json.loads(JOB.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(JOB)=='d5377ddb524907f73c3a0a603f77b6896d2d5e1434d1ccd9cc027c05c7da9522'
for d in [j['source']]+j['common_documents']: assert sha(d['path'])==d['sha256']
src=json.loads(Path(j['source']['path']).read_text(encoding='utf-8'))
def text(ref):
 a,b=ref.split()[1].split(':');return src['text'][(int(a[:-1])-1)*2+(a[-1]=='b')][int(b)-1]
def ref(n):return 'Horayot 8a:'+str(n) if isinstance(n,int) else n
def ev(n,quote=None):
 r=ref(n); t=text(r); q=t if quote is None else quote; start=t.index(q)
 return dict(segment_id=r,start_char=start,end_char=start+len(q),quote=q)
records=[]
def add(id,layer,e,content,origin='source_paraphrase',links=None,uncertainty=None):
 records.append(dict(id='h279.'+id,layer=layer,evidence=e,content=content,origin=origin,uncertainty=uncertainty or [],links=['h279.'+x for x in (links or [])]));return id
def structure(id,ns,title,boundary):
 return add(id,'structure',[ev(n) for n in ns],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]))
structure('s1',[1,2,3],'Agreement excluding anointed priest from provisional guilt offering; differentiated rationales','open_left')
structure('s2',list(range(4,20)),'Karet and sin-offering criterion: derivations and objection to need for uniform communal/individual sacrifice','closed')
structure('s3',[20,21,22,'Horayot 8b:1'],'Identification of Numbers passage as idolatry; alternative derivations and rejection of first-command argument','closed')
def question(id,n,q,form,conditions=None,explicit=True):
 return add(id,'questions',[ev(n,q)],dict(formulation=form,question_origin='explicit' if explicit else 'editorial_reconstruction',conditions=conditions or [],answer_set_status='partial'),origin='source_paraphrase' if explicit else 'editorial_inference')
question('q1',1,'ושוין שאין מביא אשם תלוי מנלן','Why do Rabbi and the sages agree that an anointed priest does not bring a provisional guilt offering?')
question('q2',2,'מידי כל כתיב','Does the verse actually say all, as Rabbi’s rationale requires?')
question('q3',5,'מנלן','What is the source of the Mishnah’s karet/sin-offering liability criterion?')
question('q4',7,'משיח מנלן','What is the source of that criterion for the anointed priest?')
question('q5',10,'בעבודת כוכבים מנלן','What is the source of the criterion for communal idolatry?')
question('q6',12,'יחיד נשיא משיח מנלן','What is the source of that criterion for individual, ruler and anointed priest in idolatry?')
question('q7',13,None,'How do the sages derive the criterion when עליה is used for forbidden relations and rival wives?')
question('q8',15,'צבור מנלן','How does the alternative derivation extend from individual/ruler/anointed priest to community?')
question('q9',16,'ורבי הא דר\' יהושע בן לוי מאי עביד ליה','What does Rabbi do with the verse taught by R. Yehoshua ben Levi?')
question('q10',17,'טעמא דלא חלק הכתוב הא חלק הוה אמינא נחלוק מאי נייתי','Without the uniformity verse what different offering could the many bring?')
question('q11',20,'מאי משמע','How is the Numbers passage identified as idolatry?')
question('q12','Horayot 8b:1','והא אמר מר עשר מצות נצטוו ישראל במרה','How can idolatry be identified by being the first command when Israel received ten commands at Marah?')

# Each manually selected unit carries its own local mode, attribution and conditions.
def unit(id,n,q,prop,holder='anonymous discussion',mode='asserted',question_id=None,conditions=None,status=None,unc=None,role='speaker',chain=None):
 e=[ev(n,q)]; conditions=conditions or []
 add('u'+id,'utterances',e,dict(textual_voice=holder,discourse_role=mode,composition='atomic'),uncertainty=unc)
 add('c'+id,'claims',e,dict(proposition=prop,conditions=conditions,scope=ref(n),assertion_mode=mode),links=['u'+id],uncertainty=unc)
 candidates=[] if holder=='anonymous discussion' else [holder]
 add('a'+id,'attributions',e,dict(surface=holder,role='anonymous' if not candidates else role,candidates=candidates,scope='h279.c'+id,transmission_chain=chain or []),links=['u'+id,'c'+id],uncertainty=unc)
 add('p'+id,'positions',e,dict(holder_candidates=candidates,claim_id='h279.c'+id,question_id='h279.'+question_id if question_id else None,conditions=conditions,local_status=status or mode),links=['c'+id]+([question_id] if question_id else []),uncertainty=unc)
 return 'c'+id
unit('01',1,'ושוין שאין מביא אשם תלוי','Rabbi and sages agree that the anointed priest does not bring a provisional guilt offering.','Rabbi and sages',question_id='q1',role='collective')
unit('02',1,'רבי סבר מי שכל חטאו בשגגה יצא זה שאין [כל] חטאו בשגגה אלא בהעלם דבר','Rabbi restricts the offering to one whose whole sin-offering regime is for inadvertent action, excluding the anointed priest.','רבי',question_id='q1',conditions=['The anointed priest requires an erroneous ruling in other commandments.'],role='position_holder')
unit('03',2,'מידי כל כתיב','The wording all is challenged as absent from the verse.',mode='challenged',question_id='q2')
unit('04',2,'אין דאם כן נכתוב על שגגתו למה לי אשר שגג הא קמ"ל דעד דאיכא כל חטאו בשגגה','The redundant אשר שגג supplies the all requirement.',question_id='q2',status='local response to wording objection')
unit('05',2,'(יצא משיח שאין כל חטאו בשגגה אלא בעבודת כוכבים ולא בשאר מצות אלא בהעלם דבר עם שגגת מעשה)','Parenthetical explanation: Rabbi permits inadvertent action alone for anointed-priest idolatry but requires erroneous ruling plus inadvertent action for other commandments.',conditions=['Rabbi’s scheme'],unc=['Parenthesis is present in pinned source; its historical editorial origin is not established.'])
unit('06',3,None,'For the sages, anointed-priest liability requires erroneous ruling together with inadvertent action both in idolatry and in other commandments; hence he is excluded.','רבנן',question_id='q1',role='position_holder')
unit('07',4,'אין בית דין חייבין עד שיורו בדבר שזדונו כרת ושגגתו חטאת','Court liability requires a ruling concerning an offense whose intentional commission incurs karet and inadvertent commission a sin offering.','anonymous Mishnah',conditions=['Court ruling'],question_id='q3')
unit('08',4,'וכן המשיח','The same offense criterion applies to the anointed priest.','anonymous Mishnah',question_id='q4',conditions=['Antecedent criterion in this Mishnah'])
unit('09',4,'ולא בעבודת כוכבים עד שיורו על דבר שזדונו כרת ושגגתו חטאת','The criterion also governs the idolatry ruling.','anonymous Mishnah',conditions=['Ruling on idolatry'],question_id='q5')
unit('10',6,None,'Rabbi derives the communal criterion through עליה–עליה from the forbidden-relations passage.','רבי',question_id='q3',role='quoted_authority')
unit('11',7,'לאשמת העם הרי משיח כצבור','לאשמת העם equates the anointed priest to the community.',question_id='q4')
unit('12',8,None,'מצות–מצות equates the ruler’s criterion with the community’s.',conditions=['Ruler, other commandments'])
unit('13',9,None,'ואם נפש lets the lower individual passage be learned from the preceding passage.',conditions=['Individual, other commandments'])
unit('14',10,'לפי שיצאה עבודת כוכבים לדון בעצמה יכול יהו חייבין אפילו על דבר שאין זדונו כרת ושגגתו חטאת','Idolatry’s separate treatment might allow liability without the karet/sin-offering criterion.','anonymous baraita',mode='hypothetical',question_id='q5',status='rejected by מעיני analogy in next segment')
unit('15',11,None,'מעיני–מעיני transfers the karet/sin-offering criterion to communal idolatry.','anonymous baraita',question_id='q5')
unit('16',12,'אחד יחיד ואחד נשיא ואחד משיח כולן בכלל נפש אחת הן','Individual, ruler and anointed priest all fall within נפש אחת.',question_id='q6')
unit('17',12,'וילמד תחתון מן העליון','The lower passage learns the idolatry criterion from the upper passage.',question_id='q6')
unit('18',13,None,'The עליה derivation does not supply the sages, who use עליה for forbidden relations and rival wives.',mode='challenged',question_id='q7',conditions=['Sages’ allocation of עליה'])
unit('19',14,'תורה אחת יהיה לכם לעושה בשגגה והנפש אשר תעשה ביד רמה וגו\' הוקשה כל התורה כולה לעבודת כוכבים','R. Yehoshua ben Levi’s teaching to his son equates all Torah with idolatry through תורה אחת.','ר\' יהושע בן לוי',question_id='q7',role='quoted_authority',chain=["ר' יהושע בן לוי",'בריה'])
unit('20',14,'מה עבודת כוכבים שחייבין על זדונו כרת ועל שגגתו חטאת אף כאן שחייבין על זדונו כרת ועל שגגתו חטאת','As in idolatry, other commandments require intentional karet and inadvertent sin offering.','ר\' יהושע בן לוי',question_id='q7',role='quoted_authority',conditions=['Comparison expressed in preceding clause'])
unit('21',15,'אשכחן יחיד נשיא ומשיח בין בעבודת כוכבים בין בשאר מצות','The derivation has established the criterion for individual, ruler and anointed priest in both domains.')
unit('22',15,'יליף עליון מתחתון','The upper communal passage learns from the lower passage.',question_id='q8')
unit('23',16,'מפיק ליה לכדתניא','Rabbi uses the תורה אחת verse for the following baraita’s uniformity rule.','רבי',question_id='q9',role='position_holder',unc=['Allocation to Rabbi is voiced by the anonymous discussion; not a direct saying by Rabbi.'])
unit('24',16,'רבים בסייף וממונן אבד','The many incur sword execution and loss of property.','anonymous baraita',conditions=['Idolatry in the many/individual contrast'])
unit('25',16,'יחידים בסקילה וממונן פלט','Individuals incur stoning but their property survives.','anonymous baraita',conditions=['Idolatry in the many/individual contrast'])
unit('26',16,'יכול נחלוק בקרבנותיהם','One might distinguish their offerings as their punishments differ.','anonymous baraita',mode='hypothetical',status='excluded by תורה אחת')
unit('27',16,'ת"ל תורה אחת יהיה וגו\'','תורה אחת excludes distinguishing the offerings of the many and individuals.','anonymous baraita',question_id='q9')
unit('28',17,None,'Rav Hilkiya of Hagronya challenges the need for an explicit verse: what alternative offering could the many bring?','רב חלקיה מהגרוניא',mode='challenged',question_id='q10',status='objection answered in 8a:19')
unit('29',18,'נייתי פר צבור בשאר מצות הוא דמייתו','A bull is rejected as the alternative because it belongs to communal other-commandment offerings.',mode='rejected',question_id='q10',unc=['Continuation of Rav Hilkiya’s objection; no repeated speaker formula.'])
unit('30',18,'נייתי פר לעולה ושעיר לחטאת צבור בעבודת כוכבים הוא דמייתו','Bull burnt offering and goat sin offering are rejected as the alternative because they belong to communal idolatry offerings.',mode='rejected',question_id='q10')
unit('31',18,'נייתי שעיר נשיא בשאר מצות הוא דמייתי','A male goat is rejected as the alternative because it belongs to the ruler’s other-commandment offering.',mode='rejected',question_id='q10')
unit('32',18,'נייתי שעירה יחיד נמי היינו קרבנו','A female goat gives no distinction because it is already the individual’s offering.',mode='rejected',question_id='q10')
unit('33',19,'אלמה לא איצטריך','The response denies that the uniformity verse was unnecessary.',question_id='q10')
unit('34',19,'ס"ד אמינא צבור מייתי פר לעולה ושעיר לחטאת הני נייתי איפכא פר לחטאת ושעיר לעולה','Absent the verse one might reverse the community’s combination for the many: bull sin offering and goat burnt offering.',mode='hypothetical',question_id='q10',status='counterfactual excluded by verse; not an actual prescribed offering')
unit('35',19,'א"נ צריך ואין לו תקנה קמ"ל','Alternatively one might suppose an offering is needed but no remedy exists; the verse excludes that possibility.',mode='hypothetical',question_id='q10',status='alternative counterfactual excluded, not a maintained ruling')
unit('36',20,'דכ"ע מיהת כי כתיבי הני קראי בעבודת כוכבים הוא דכתיבי','All parties agree that the cited Numbers verses concern idolatry.',question_id='q11')
unit('37',20,'אמר קרא (במדבר טו, כב) וכי תשגו ולא תעשו את כל המצות האלה איזו היא מצוה שהיא שקולה ככל המצות הוי אומר זו עבודת כוכבים','The offense equivalent to all commandments identifies the passage as idolatry.','רבא / ר\' יהושע בן לוי / כדי',question_id='q11',unc=['Explicit variant attributions: אמר רבא ואי תימא ר\' יהושע בן לוי ואמרי לה כדי. No single identity selected; כדי retained literally without forced expansion.'])
unit('38',21,'דבי רבי תנא אמר קרא (במדבר טו, כב) אשר דבר ה\' אל משה וכתיב (במדבר טו, כג) אשר צוה ה\' אליכם ביד משה איזו היא מצוה שהיא בדיבורו של הקב"ה וצוה על ידי משה הוי אומר זו עבודת כוכבים','The school of Rabbi identifies idolatry as spoken by God and commanded through Moses.','דבי רבי',question_id='q11',role='collective')
unit('39',21,'דתנא רבי ישמעאל (שמות כ, ב) אנכי (שמות כ, ב) ולא יהיה לך מפי הגבורה שמענום','R. Ishmael teaches that אנכי and לא יהיה לך were heard directly from the divine power.','רבי ישמעאל',role='quoted_authority')
unit('40','Horayot 8b:1','(במדבר טו, כג) למן היום אשר צוה ה\' והלאה לדורותיכם איזו היא מצוה שהיא נאמרה בתחלה הוי אומר זו עבודת כוכבים','The school of R. Ishmael proposes identification by being the command first stated.','דבי רבי ישמעאל',question_id='q11',mode='rejected',status='challenged by Marah and abandoned locally',role='collective',unc=['Attribution formula is in preceding Horayot 8a:22.'])
unit('41','Horayot 8b:1','והא אמר מר עשר מצות נצטוו ישראל במרה','The report that ten commands were given at Marah challenges the proposed first-command identification.','מר',mode='challenged',question_id='q12',role='quoted_authority',unc=['מר is not resolved to a named person.'])
unit('42','Horayot 8b:1','אלא מחוורתא כדשנינן מעיקרא','The discussion returns to its earlier explanation.',status='local rejection of first-command explanation',question_id='q12',unc=['Earlier explanation is not forced into one uniquely named author.'])
# Add literal attribution anchors where the claim span does not contain its formula.
add('a37variants','attributions',[ev(20,"אמר רבא ואי תימא ר' יהושע בן לוי ואמרי לה כדי")],dict(surface="אמר רבא ואי תימא ר' יהושע בן לוי ואמרי לה כדי",role='speaker',candidates=['רבא',"ר' יהושע בן לוי",'כדי'],scope='h279.c37',transmission_chain=[]),origin='literal',links=['c37'],uncertainty=['Alternative reports, not a transmission chain.'])
add('a40anchor','attributions',[ev(22)],dict(surface='דבי רבי ישמעאל תנא',role='collective',candidates=['דבי רבי ישמעאל'],scope='h279.c40',transmission_chain=[]),origin='literal',links=['c40'])
add('u40anchor','utterances',[ev(22)],dict(textual_voice='anonymous discussion',discourse_role='attribution introducing next segment',composition='atomic'),links=['c40'])
def edge(id,n,q,source,target,relation):
 add('e'+id,'edges',[ev(n,q)],dict(source_id='h279.'+source,target_id='h279.'+target,relation=relation,explicitness='source_explicit'),links=[source,target])
for args in [
 ('01',1,'רבי סבר','c02','q1','answer'),('02',2,'מידי כל כתיב','c03','c02','objection'),('03',2,'אין דאם כן','c04','q2','answer'),('04',3,None,'c06','q1','answer'),
 ('05',6,None,'c10','q3','answer'),('06',7,None,'c11','q4','answer'),('07',8,None,'c12','c07','analogy'),('08',9,None,'c13','c12','analogy'),
 ('09',11,None,'c15','c14','correction'),('10',11,None,'c15','q5','answer'),('11',12,None,'c16','q6','answer'),('12',12,'וילמד תחתון מן העליון','c17','c15','analogy'),
 ('13',13,None,'c18','c10','qualification'),('14',14,None,'c19','q7','answer'),('15',14,'מה עבודת כוכבים','c20','c19','support'),('16',15,'יליף עליון מתחתון','c22','q8','answer'),
 ('17',16,'מפיק ליה לכדתניא','c23','q9','answer'),('18',16,'ת"ל תורה אחת יהיה וגו\'','c27','c26','correction'),('19',17,None,'c28','c27','objection'),
 ('20',18,'נייתי פר צבור בשאר מצות הוא דמייתו','c29','c28','support'),('21',18,'נייתי פר לעולה ושעיר לחטאת צבור בעבודת כוכבים הוא דמייתו','c30','c28','support'),('22',18,'נייתי שעיר נשיא בשאר מצות הוא דמייתי','c31','c28','support'),('23',18,'נייתי שעירה יחיד נמי היינו קרבנו','c32','c28','support'),
 ('24',19,None,'c33','c28','answer'),('25',19,'ס"ד אמינא','c34','c33','support'),('26',19,'א"נ צריך ואין לו תקנה קמ"ל','c35','c33','support'),
 ('27',20,'הוי אומר זו עבודת כוכבים','c37','q11','answer'),('28',21,None,'c38','q11','answer'),('29',21,'דתנא רבי ישמעאל','c39','c38','support'),
 ('30','Horayot 8b:1','הוי אומר זו עבודת כוכבים','c40','q11','answer'),('31','Horayot 8b:1','והא אמר מר עשר מצות נצטוו ישראל במרה','c41','c40','objection'),('32','Horayot 8b:1','אלא מחוורתא כדשנינן מעיקרא','c42','c40','correction')]:edge(*args)

coverage=[]
annotated=j['core_refs']+['Horayot 8a:21','Horayot 8a:22','Horayot 8b:1']
for r in annotated:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[x['id'] for x in records if (x['layer']==layer or layer=='reconciliation') and any(e['segment_id']==r for e in x['evidence'])]
  rationale='Source-based omission pass rechecked qualifiers, competing derivations, attribution, counterfactual alternatives and immediate continuation; context receives no core credit.' if layer=='reconciliation' else 'Manual source-first pass; records anchored in this segment.'
  if not ids:rationale='No independent '+layer+' unit in this segment after reading its surrounding continuation; attribution-only lead-in or no new explicit question/relation as applicable.'
  coverage.append(dict(segment_id=r,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Horayot',owner='source-only-reader-placeholder-not-lane-authority',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_horayot279',model_id=None),records=records,coverage=coverage,open_tails=['h279.s1'])
def write(name,obj):
 path=ROOT/name
 with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
# Neutral canonical coordinate convention supplied by root, without annotations.
sidmap={}
for rr in annotated:
 a,b=rr.split()[1].split(':');i=(int(a[:-1])-1)*2+(a[-1]=='b');k=int(b)-1
 sidmap[rr]='seg_'+hashlib.sha256('|'.join(['Horayot',src['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]
reverse={v:k for k,v in sidmap.items()}
original_text=text
def text(r):return original_text(reverse.get(r,r))
for rr in records:
 for e in rr['evidence']:e['segment_id']=sidmap.get(e['segment_id'],e['segment_id'])
for c in coverage:c['segment_id']=sidmap[c['segment_id']]
# Independent mechanical validator, authored without reading producer or runner.
import jsonschema
jsonschema.Draft202012Validator(json.loads(Path(j['common_documents'][1]['path']).read_text())).validate(p)
byid={r['id']:r for r in records};assert len(byid)==len(records)
for r in records:
 for e in r['evidence']:assert text(e['segment_id'])[e['start_char']:e['end_char']]==e['quote']
 for link in r['links']:assert link in byid
 c=r['content']
 if r['layer']=='positions':
  assert byid[c['claim_id']]['layer']=='claims'
  if c['question_id']:assert byid[c['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  types={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  assert byid[c['source_id']]['layer'] in types and byid[c['target_id']]['layer'] in types
assert set(p['open_tails'])=={r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'}
assert len(p['open_tails'])==len(set(p['open_tails']))
for r in annotated:
 spans=sorted((e['start_char'],e['end_char']) for x in records if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==sidmap[r])
 pos=0
 for a,b in spans:assert a==pos;pos=b
 assert pos==len(text(r))
for c in coverage:
 for id in c['record_ids']:
  rr=byid[id];assert c['layer']=='reconciliation' or rr['layer']==c['layer'];assert any(e['segment_id']==c['segment_id'] for e in rr['evidence'])
for co in j['source_coordinates']:assert hashlib.sha256(text(co['ref']).encode()).hexdigest()==co['text_sha256']
write('initial_reading.json',p)
write('exposure_declaration.json',dict(artifact_kind='source_only_exposure_declaration',agent_id='/root/blind_horayot279',model_id=None,model_identity_basis='not observed; null is not platform telemetry',inherited_context='System/developer instructions, user AGENTS instructions and workspace environment, parent neutral assignment; no producer passages or annotations were present in visible inherited context.',reads=[dict(path=str(JOB),sha256=sha(JOB))]+j['common_documents']+[j['source']],source_refs_read=j['minimum_context_refs'],source_refs_annotated=annotated,core_refs=j['core_refs'],context_only_refs=[r for r in j['minimum_context_refs'] if r not in j['core_refs']],other_input_reads=['Neutral root message supplying canonical source-coordinate segment ID formula; no producer annotations or interpretation'],not_read=['AGENT_HANDOFF.md','producer outputs','prior reviews','repository history','annotated conversations','run contract/owner artifacts'],limitations=['Source-only assignment supplies placeholder owner/epoch; these do not establish production ownership or authority.','No producer comparison, scholarly certification or eligibility decision performed.','Unrelated minimum context Horayot 8b:13 ends mid-sentence; not annotated or used to settle a core claim.','First structure remains open-left because its preceding discussion is read as context but is not part of the annotation structure.','The original corpus JSON was parsed and hashed as a file, but only the 43 declared segment contents were displayed and read.'],blindness='Source-only for this declared core scope, as an exposure declaration rather than platform-attested telemetry.',source_attribution='Wikisource Talmud Bavli via Sefaria Export, Hebrew, pinned edition; CC-BY-SA, numeric version not inferred.'))
write('validation.json',dict(status='PASS',scope='Independent local mechanical checks, not production submission or scholarly accuracy',job_sha256=sha(JOB),checks=['all pinned input hashes','20 core text hashes','common JSON schema Draft 2020-12','unique record IDs','exact Unicode codepoint offsets including markup','active links and typed position foreign keys','typed graph endpoints','open_tails exact equality and uniqueness','primary structure partitions for 20 core and 3 annotated context segments','coverage layer/evidence/active references','8 coverage layers per annotated segment'],record_counts=dict(Counter(r['layer'] for r in records)),core_segments=20,minimum_context_read=43,annotated_context_segments=3,coverage_rows=len(coverage),remaining_semantic_uncertainties=['Variant identity in 8a:20 remains unresolved.','8a:18 is continuation of Rav Hilkiya objection; individual sentence voices are not forced.','8b:1 earlier explanation is not resolved to a unique named author.'],production_runner_executed=False))
write('immutable_manifest.json',dict(artifact_kind='frozen_source_only_initial_reading_manifest',job_id=j['job_id'],job_sha256=sha(JOB),source_sha256=j['source']['sha256'],files=[dict(path=str(ROOT/f),sha256=sha(ROOT/f)) for f in ['initial_reading.json','exposure_declaration.json','validation.json','build_initial.py']],immutability='Created exclusively; originals must never be overwritten. Corrections require separately versioned files.',comparison_performed=False))
print(json.dumps({f:sha(ROOT/f) for f in ['initial_reading.json','exposure_declaration.json','validation.json','immutable_manifest.json','build_initial.py']},indent=2))
