import json, hashlib, pathlib, re
import jsonschema
D=pathlib.Path(__file__).parent; J=json.loads((D.parent/'jobs/bavli_sanhedrin_targeted167.json').read_text('utf-8'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
pins=[J['source'],J['original_source_schema'],J['frozen_plan']]+J['common_documents']
assert all(sha(p['path'])==p['sha256'] for p in pins)
S=json.loads(pathlib.Path(J['source']['path']).read_text('utf-8'))
texts={f'Sanhedrin {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,pg in enumerate(S['text']) for j,t in enumerate(pg)}
R=[]
def ev(ref,quote=None):
 t=texts['Sanhedrin '+ref]; q=t if quote is None else quote; a=t.index(q)
 return dict(segment_id='Sanhedrin '+ref,start_char=a,end_char=a+len(q),quote=q)
def add(layer,ref,content,quote=None,links=(),uncertainty=(),origin='source_paraphrase'):
 id=f's167.{layer}.{len(R)+1:03d}';R.append(dict(id=id,layer=layer,evidence=[ev(ref,quote)],content=content,origin=origin,uncertainty=list(uncertainty),links=list(links)));return id
def q(ref,text,quote=None):return add('questions',ref,dict(formulation=text,question_origin='explicit',conditions=[],answer_set_status='partial'),quote)
def c(ref,text,quote=None,mode='asserted',conditions=()):return add('claims',ref,dict(proposition=text,conditions=list(conditions),scope='Local sugya; no practical-halakhah certification',assertion_mode=mode),quote)
def u(ref,voice,role,quote=None):return add('utterances',ref,dict(textual_voice=voice,discourse_role=role,composition='composite'),quote)
def p(ref,holder,claim,question=None,status='Locally asserted',quote=None):
 a=add('attributions',ref,dict(surface=holder,role='position_holder',candidates=[holder],scope=claim,transmission_chain=[]),quote,links=[claim])
 return add('positions',ref,dict(holder_candidates=[holder],claim_id=claim,question_id=question,conditions=[],local_status=status),quote,links=[claim,a]+([question] if question else []))
def edge(ref,a,b,rel,quote=None):return add('edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),quote,links=[a,b])
structures={}
for ref in J['core_refs']:
 r=ref.split(' ',1)[1];structures[r]=add('structure',r,dict(title='Judicial number/expertise' if r not in ['3a:8','3a:9','3a:10','3a:11','3b:1'] else 'Mishnah damages enumeration',primary=True,boundary='open_both',legacy_ids=[]),origin='editorial_inference')
for a,b in zip(list(structures),list(structures)[1:]):
 if b not in ['3a:8','3b:2']:edge(b,structures[a],structures[b],'continuation')
u('2b:3','Anonymous question; Rabbi Abbahu answer','Opening objection and Mishnah interpretation')
Q=q('2b:3','Are robbery and injury not monetary cases?','אטו גזילות וחבלות לאו דיני ממונות נינהו')
C=c('2b:3','Rabbi Abbahu interprets monetary cases here as robbery and injury, excluding admissions and loans.','אמר רבי אבהו מה הן קתני מה הן דיני ממונות גזילות וחבלות אבל הודאות והלואות לא');p('2b:3','רבי אבהו',C,Q);edge('2b:3',C,Q,'answer')
u('2b:4','Anonymous','Counterfactual necessity of both Mishnah clauses')
c('2b:4','If only monetary cases were taught, admissions and loans would be included.',mode='hypothetical')
c('2b:4','If only robbery and injury were taught, admissions and loans could still be included; those examples might merely mark the scriptural location of three.',mode='hypothetical')
u('2b:5','Anonymous','Scriptural rationale and conclusion')
c('2b:5','The robbery passage supplies אלהים; bodily and property injury are treated alike for this derivation.')
c('2b:5','The combined wording excludes admissions and loans from the requirement under discussion.')
u('2b:6','Anonymous citing Rabbi Abbahu','Proposed exclusion and objection')
Q6=q('2b:6','Does the exclusion mean admissions and loans do not require three?')
C6=c('2b:6','Two judges deciding monetary cases have no valid judgment according to all, in Rabbi Abbahu’s statement.','והאמר רבי אבהו שנים שדנו דיני ממונות לדברי הכל אין דיניהם דין');p('2b:6','רבי אבהו',C6,Q6,status='Cited to reject proposed interpretation; later Shmuel statement is incompatible');edge('2b:6',C6,Q6,'objection')
u('2b:7','Anonymous','Replacement interpretation');C7=c('2b:7','Admissions and loans are excluded from the expert-judge requirement.');edge('2b:7',C7,Q6,'answer')
u('2b:8','Anonymous','Dilemma');Q8=q('2b:8','If עירוב פרשיות applies why not require experts; if it does not, why require three?')
u('2b:9','Anonymous; embedded Rabbi Hanina','Resolution with cited rationale')
C9=c('2b:9','עירוב פרשיות applies; experts should be required by law but are waived by the Rabbi Hanina rationale.');edge('2b:9',C9,Q8,'answer')
CH=c('2b:9','Torah law requires inquiry and examination for both monetary and capital cases.','דאמר רבי חנינא דבר תורה אחד דיני ממונות ואחד דיני נפשות בדרישה ובחקירה');p('2b:9','רבי חנינא',CH)
u('3a:1','Continuation of cited Rabbi Hanina','Scriptural equality and rabbinic rationale')
CH1=c('3a:1','משפט אחד supports equal Torah procedure; sages waive inquiry and examination for monetary cases to avoid shutting the door before borrowers.');p('3a:1','רבי חנינא',CH1);edge('3a:1',CH1,CH,'support')
u('3a:2','Anonymous','Challenge and response');Q2=q('3a:2','Should erroneous judges therefore be exempt from paying?','אלא מעתה טעו לא ישלמו');C2=c('3a:2','Exempting erroneous judges would further shut the door before borrowers.','כל שכן אתה נועל דלת בפני לווין');edge('3a:2',C2,Q2,'answer')
u('3a:3','Anonymous','Consequence objection');Q3=q('3a:3','Would this not make two clauses: monetary cases by three laymen and robbery/injury by three experts?')
u('3a:4','Anonymous','Additional textual objection');Q4=q('3a:4','Why repeat three twice?')
u('3a:5','Rava; Rav Aha son of Rav Ika','Alternative explanations')
CR=c('3a:5','Rava accepts two clauses, with the Rabbi Hanina rationale explaining the relaxation.','אלא אמר רבא תרתי קתני משום דרבי חנינא');p('3a:5','רבא',CR,Q3);edge('3a:5',CR,Q3,'answer');edge('3a:5',CR,Q4,'answer')
CA=c('3a:5','Rav Aha son of Rav Ika permits one judge by Torah law, deriving from בצדק תשפוט עמיתך.','רב אחא בריה דרב איקא אמר מדאורייתא חד נמי כשר שנאמר (ויקרא יט, טו) בצדק תשפוט עמיתך');p('3a:5','רב אחא בריה דרב איקא',CA)
CA2=c('3a:5','The added number addresses unlearned idlers.','אלא משום יושבי קרנות');p('3a:5','רב אחא בריה דרב איקא',CA2)
u('3a:6','Anonymous','Two objections and responses')
QA=q('3a:6','Might even three be unlearned?','אטו בתלתא מי לא הוו יושבי קרנות');A=c('3a:6','Among three there will be one who has learned.','אי אפשר דלית בהו חד דגמיר');edge('3a:6',A,QA,'answer')
QB=q('3a:6','Should erroneous judges then not pay?','אלא מעתה טעו לא ישלמו');B=c('3a:6','Exemption would increase unlearned adjudicators.','כ"ש דנפישי יושבי קרנות');edge('3a:6',B,QB,'answer')
u('3a:7','Anonymous citing Shmuel','Explicit difference between Rava and Rav Aha')
Q7=q('3a:7','What difference is there between Rava and Rav Aha son of Rav Ika?','מאי איכא בין רבא לרב אחא בריה דרב איקא')
CS=c('3a:7','Shmuel says two judges’ judgment is valid, though they are called an insolent court.','דאמר שמואל שנים שדנו דיניהן דין אלא שנקראו בית דין חצוף');p('3a:7','שמואל',CS)
for holder,quote,text in [('רבא','לרבא לית ליה דשמואל','Rava does not accept Shmuel’s position.'),('רב אחא בריה דרב איקא','לרב אחא בריה דרב איקא אית ליה דשמואל','Rav Aha son of Rav Ika accepts Shmuel’s position.')]:
 cc=c('3a:7',text,quote);p('3a:7',holder,cc,Q7,status='Anonymous explicit allocation; not a direct speech quotation',quote=quote);edge('3a:7',cc,Q7,'answer')
u('3a:8','Anonymous','Redundancy question and first answer');Q8b=q('3a:8','Is full damage not already injury?','נזק היינו חבלות');A8=c('3a:8','Full damage is mentioned because half damage is to be listed.','משום דקא בעי למיתנא חצי נזק תני נמי נזק שלם');edge('3a:8',A8,Q8b,'answer')
u('3a:9','Anonymous','Further redundancy and tentative distinction');Q9=q('3a:9','Is half damage not likewise injury?','חצי נזק נמי היינו חבלות');A9=c('3a:9','The list distinguishes monetary compensation and a fine.','תנא ממונא וקתני קנסא',mode='challenged');edge('3a:9',A9,Q9,'answer')
u('3a:10','Anonymous','Objection preserving unnamed alternatives');Q10=q('3a:10','The fine distinction works for the view that half damage is a fine; what of the view that it is monetary compensation?');edge('3a:10',Q10,A9,'objection')
for prop in ['Half damage is a fine.','Half damage is monetary compensation.']:
 cc=c('3a:10',prop,mode='conditional');p('3a:10','Unnamed view',cc,Q10,status='Alternative mentioned; no named holder supplied')
u('3a:11','Anonymous','Replacement answer continuing on next daf');C11=c('3a:11','Double and fourfold/fivefold payments motivate the enumeration; the explanation continues in 3b:1.');edge('3a:11',C11,Q10,'answer')
u('3b:1','Anonymous','Completion of replacement answer');CB=c('3b:1','Half damage is grouped with payments differing from principal; full damage follows because half damage is mentioned.');edge('3b:1',CB,Q10,'answer');edge('3b:1',CB,A8,'support')
u('3b:2','Anonymous question introducing baraita; Rabbi Yoshiyah','Derivation of three judges');QJ=q('3b:2','From where are three judges derived?','שלשה מנלן')
CJ=c('3b:2','Rabbi Yoshiyah counts each of three occurrences of אלהים as one judge.');p('3b:2','רבי יאשיה',CJ,QJ,status='Derivation preserved; initial explanation of its hermeneutics is rejected in context 3b:4');edge('3b:2',CJ,QJ,'answer')
# Context records are selective and get no completed coverage credit.
for ref,holder,prop,status in [
 ('3b:3','רבי יונתן','The first occurrence introduces the subject; two subsequent occurrences plus an odd-number requirement give three.','Alternative derivation'),
 ('3b:4','Anonymous','The proposed dispute over דורשין תחילות is rejected: all do not expound initial mentions; Yoshiyah counts the specific אלהים rather than השופט wording.','Rejected initial reconstruction; replacement explanation'),
 ('3b:5','רבי יונתן','אלהים in the opening verse is ordinary language for approaching a judge.','Response'),
 ('3b:11','Anonymous','Yoshiyah differs from Judah: even other courts need not have an odd number; לנטות is applied to capital cases.','Replaces overly broad alignment with Judah'),
 ('3b:13','Anonymous','Yoshiyah can derive majority decision in monetary cases by a fortiori reasoning from capital cases.','Local answer; no denial of monetary majority rule')]:
 cc=c(ref,prop);p(ref,holder,cc,QJ,status=status);edge(ref,cc,CJ,'qualification')
for ref,txt in [('3b:6','Does Yoshiyah not require an odd court, given the cited baraita?'),('3b:8','Judah’s seventy is stated for the Great Sanhedrin; where is this heard for other courts?'),('3b:12','Does the monetary majority Mishnah therefore exclude Yoshiyah?')]:q(ref,txt)
c('3b:7','Yoshiyah is initially aligned with Judah’s seventy-member Great Sanhedrin.',mode='challenged')
c('3b:9','Judah requires five for elders’ laying on hands and the broken-neck calf, challenging an unrestricted even-court interpretation.')
c('3b:10','Judah’s five is derived as two plus two plus one to avoid an even court.')
coverage=[]
for ref in J['core_refs']:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==ref for e in r['evidence'])]
  rationale='Source-first pass performed; exact original Unicode evidence retained.' if ids else 'Source-first pass found no separate record for this layer; anonymous explanatory voice remains in utterances.'
  if layer=='reconciliation':rationale='Source omission re-read checked questions, provisional answers, speaker distinctions and continuations. Context 3b:3–13 preserves later restrictions on 3b:2. No full context coverage claimed.'
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
out=dict(schema_version='2.0.0-production',tractate='Sanhedrin',owner='source-only-reader-delegated167-not-production-owner',epoch=1,source_sha256=J['source']['sha256'],protocol_sha256=J['common_documents'][0]['sha256'],schema_sha256=J['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/reader_sanhedrin167',model_id=None),records=R,coverage=coverage,open_tails=['Context beyond 3b:13 was visually encountered to 4a:15 but not semantically covered. No probability sample completion, producer comparison, adapter acceptance, replay or human certification.'])
def write(n,v): (D/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
write('initial_failure.json',dict(stage='source-display',error='UnicodeEncodeError: cp1252 could not encode Hebrew',effect='No annotation written; corrected terminal PYTHONIOENCODING=utf-8 and re-read source',preserved=True))
write('reading.json',out)
write('exposure.json',dict(job_id=J['job_id'],cohort=J['cohort'],source_only=True,producer_exposure=False,prohibited_documents_read=[],core_refs=J['core_refs'],core_count=20,context_displayed=['Sanhedrin 2a:1–2b:2','Sanhedrin 3b:3–4a:15'],context_semantically_used=['Sanhedrin 2a:1','Sanhedrin 3b:3–13'],context_fully_reviewed_credit=0,coordinate_contract='segment_id is original canonical reference; offsets Python Unicode codepoints, half-open, markup preserved',pins=pins,ai_provisional=True,ml_eligible=False,limitations=['No producer comparison','No ownership/replay or acceptance claim','No human certification','Risk-targeted expansion adds zero original probability completion']))
errors=[]
try:jsonschema.Draft202012Validator(json.loads(pathlib.Path(J['common_documents'][1]['path']).read_text('utf-8'))).validate(out)
except Exception as e:errors.append(str(e))
ids={r['id']:r for r in R};assert len(ids)==len(R)
for r in R:
 for e in r['evidence']:assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 assert all(x in ids for x in r['links'])
 if r['layer']=='edges':
  endpoints=[ids[r['content'][k]]['layer'] for k in ['source_id','target_id']]
  assert all(l=='structure' for l in endpoints) if r['content']['relation']=='continuation' else all(l in ['claims','utterances','questions','positions'] for l in endpoints)
 if r['layer']=='positions':
  assert ids[r['content']['claim_id']]['layer']=='claims'
  assert r['content']['question_id'] is None or ids[r['content']['question_id']]['layer']=='questions'
for ref in J['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 assert spans==[(0,len(texts[ref]))]
 assert len([x for x in coverage if x['segment_id']==ref])==8
assert not errors, errors
write('validation.json',dict(passed=True,schema_errors=errors,source_pins_verified=len(pins),records=len(R),core_partitions=20,coverage_entries=len(coverage),checks=['schema','exact quote and Unicode offsets','unique IDs','links','typed edge endpoints','position question and claim types','exact primary partitions','eight core coverage layers'],limits='Mechanical validity is not scholarly certification; no producer/replay validation.'))
write('hashes.json',{p.name:sha(p) for p in D.iterdir() if p.is_file() and p.name!='hashes.json'})
print(json.dumps(dict(records=len(R),coverage=len(coverage),passed=True)))
