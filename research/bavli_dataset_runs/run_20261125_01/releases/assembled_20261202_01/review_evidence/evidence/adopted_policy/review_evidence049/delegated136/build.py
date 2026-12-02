import json, hashlib, pathlib, jsonschema
P=pathlib.Path(__file__).parent
J=P.parent/'jobs/bavli_makkot_delegated132.json'
j=json.loads(J.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
for d in [j['source'],j['original_source_schema'],*j['common_documents']]: assert sha(d['path'])==d['sha256'],d
src=json.loads(pathlib.Path(j['source']['path']).read_text('utf-8-sig'))
texts={f'Makkot 6{side}:{i+1}':t for side,n in [('a',10),('b',11)] for i,t in enumerate(src['text'][n])}
R=[]
def ev(ref,q=None):
 t=texts[ref]; q=t if q is None else q; a=t.index(q); return dict(segment_id=ref,start_char=a,end_char=a+len(q),quote=q)
def rec(id,layer,ref,content,q=None,origin='source_paraphrase',links=None,unc=None):
 R.append(dict(id=id,layer=layer,evidence=[ev(ref,q)],content=content,origin=origin,uncertainty=unc or [],links=links or []));return id
def Q(id,ref,text,q=None,explicit=False,conditions=[]):
 return rec(id,'questions',ref,dict(formulation=text,question_origin='explicit' if explicit else 'editorial_reconstruction',conditions=conditions,answer_set_status='partial'),q, 'source_paraphrase' if explicit else 'editorial_inference')
def C(id,ref,q,text,holder='anonymous',question=None,conditions=[],mode='asserted',status='Locally stated; no general practical ruling inferred.',chain=[],unc=[]):
 rec(id,'claims',ref,dict(proposition=text,conditions=conditions,scope=ref,assertion_mode=mode),q,unc=unc)
 rec(id+'.u','utterances',ref,dict(textual_voice=holder,discourse_role=mode,composition='atomic'),q)
 rec(id+'.a','attributions',ref,dict(surface=holder,role='anonymous' if holder=='anonymous' else 'position_holder',candidates=[] if holder=='anonymous' else [holder],scope=id,transmission_chain=chain),q,links=[id],unc=unc)
 if chain:
  for n,h in enumerate(chain[:-1]): rec(id+f'.t{n}','attributions',ref,dict(surface=h,role='transmitter',candidates=[h],scope=id,transmission_chain=chain),q,links=[id])
 rec(id+'.p','positions',ref,dict(holder_candidates=[] if holder=='anonymous' else [holder],claim_id=id,question_id=question,conditions=conditions,local_status=status),q,links=[id]+([question] if question else []),unc=unc)
def E(id,s,t,rel,ref,q=None,editorial=False): rec(id,'edges',ref,dict(source_id=s,target_id=t,relation=rel,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),q,'editorial_inference' if editorial else 'source_paraphrase',links=[s,t])
for ref in j['core_refs']:
 rec('s'+ref.split()[-1].replace(':','.'),'structure',ref,dict(title='Original core segment; local discourse boundary retained',primary=True,boundary='open_both',legacy_ids=[]),origin='literal')
Q('q7','Makkot 6a:7','Should the killer or penetrator invalidate the witnesses and rescue the accused?','הורג ורובע יצילו',True)
C('c7q','Makkot 6a:7','הורג ורובע יצילו','The killer or penetrator should rescue by invalidating the witness group.','רב פפא','q7',mode='challenged',status='Objection in inherited exchange, not maintained ruling.',unc=['Name inherited from 6a:5; immediate segment omits it.'])
rec('u7silence','utterances','Makkot 6a:7',dict(textual_voice='אביי',discourse_role='silence in response',composition='atomic'),'אישתיק',unc=['Abaye inherited from 6a:5; silence does not establish assent.'])
C('c7','Makkot 6a:7','כי אתא לקמיה דרבא אמר ליה (דברים יט, טו) יקום דבר במקיימי דבר הכתוב מדבר','The verse concerns those establishing the matter, answering the inclusion of the perpetrators.','רבא','q7',status='Local answer to objection; visitor not newly named.')
E('e7','c7','q7','answer','Makkot 6a:7')
Q('q8','Makkot 6a:8','What do we say to the assembled viewers?','היכי אמרינן להו',True)
rec('u8','utterances','Makkot 6a:8',dict(textual_voice='anonymous',discourse_role='quotation heading and inquiry',composition='composite'))
rec('a8','attributions','Makkot 6a:8',dict(surface='רבי יוסי',role='quoted_authority',candidates=['רבי יוסי'],scope='Quoted heading only; do not attribute ensuing anonymous inquiry to R. Yose.',transmission_chain=[]),'אמר רבי יוסי במה דברים אמורים')
C('c9ask','Makkot 6a:9',"אמר רבא הכי אמרי' להו למיחזי אתיתו או לאסהודי אתיתו",'Ask whether they came to observe or to testify.','רבא','q8')
C('c9bad','Makkot 6a:9','אי אמרי לאסהודי אתו נמצא אחד מהן קרוב או פסול עדותן בטלה','Their testimony is nullified.','רבא','q8',['They came to testify','One is related or disqualified'],mode='conditional')
C('c9see','Makkot 6a:9','אי אמרי למיחזי אתו מה יעשו שני אחין שראו באחד שהרג את הנפש','Mere viewing does not entail the same nullification: what could two brothers who witnessed a killing do?','רבא','q8',['They came to observe'],mode='conditional')
for id in ['c9ask','c9bad','c9see']: E('e'+id,id,'q8','answer','Makkot 6a:9')
Q('q10','Makkot 6a:10','Which tannaitic position governs the disqualified witness grouping rules?',conditions=['R. Yose and Rabbi as stated in 6a:1–2'])
C('c10s','Makkot 6a:10',"אמר רב יהודה אמר שמואל הלכה כר' יוסי",'The halakha follows R. Yose.','שמואל','q10',chain=['רב יהודה','שמואל'],status='Reported ruling opposed locally by Rav Nahman; no resolution here.')
C('c10n','Makkot 6a:10','ורב נחמן אומר הלכה כרבי','The halakha follows Rabbi.','רב נחמן','q10',status='Alternative ruling; no local resolution.')
E('e10','c10n','c10s','distinction','Makkot 6a:10',editorial=True)
Q('qb1','Makkot 6b:1','When do two pairs of observers form one testimony and what follows from one pair becoming zomemim?')
C('b1one','Makkot 6b:1','בזמן שמקצתן רואין אלו את אלו הרי אלו עדות אחת','The two pairs form one testimony.',question='qb1',conditions=['Two observers at each of two windows','A person warns between them','Some observers see each other'],mode='conditional')
C('b1two','Makkot 6b:1','ואם לאו הרי אלו שתי עדיות','They form two testimonies.',question='qb1',conditions=['Two pairs and a warner between them','They do not see each other'],mode='conditional')
C('b1kill','Makkot 6b:1','לפיכך אם נמצאת אחת מהן זוממת הוא והן נהרגין','The accused and the exposed false pair are executed.',question='qb1',conditions=['Separate testimonies','One pair found zomemim'],mode='conditional',status='Mishnah rule; challenged by Rav Zutra against Rav Nahman in context 6b:8, ending קשיא.')
C('b1free','Makkot 6b:1','והשניה פטורה','The second pair is exempt.',question='qb1',conditions=['Separate testimonies','Other pair found zomemim'],mode='conditional')
Q('qb2','Makkot 6b:2','Must the two witnesses themselves deliver the warning?')
C('b2warn','Makkot 6b:2','רבי יוסי אומר לעולם אין נהרגין עד שיהו שני עדיו מתרין בו','Execution requires both witnesses to warn the accused.','רבי יוסי','qb2',conditions=['Capital conviction'],status='R. Yose position; 6b:10 rejects identification with R. Yose b. Yehuda.')
C('b2verse','Makkot 6b:2','שנאמר (דברים יז, ו) על פי שנים עדים','The two-witness wording supports the warning requirement.','רבי יוסי')
E('eb2','b2verse','b2warn','support','Makkot 6b:2')
Q('qb2trans','Makkot 6b:2','May the Sanhedrin hear testimony through an interpreter?')
C('b2trans','Makkot 6b:2','דבר אחר על פי שנים עדים שלא תהא סנהדרין שומעת מפי התורגמן','The Sanhedrin must not hear testimony through an interpreter.',question='qb2trans',status='Alternative exegesis; context 6b:11 permits interpreter for replies when Rava understands witnesses.',unc=['דבר אחר does not independently name a speaker; not confidently assigned to R. Yose.'])
Q('qb3','Makkot 6b:3','What is the source for invalidity of isolated testimony?','מנין לעדות מיוחדת שהיא פסולה',True)
C('b3rav','Makkot 6b:3','אמר רב זוטרא בר טוביא אמר רב מנין לעדות מיוחדת שהיא פסולה','Isolated testimony is invalid.','רב','qb3',conditions=['Capital context as verse indicates'],chain=['רב זוטרא בר טוביא','רב'])
Q('qb3one','Makkot 6b:3','What does אחד mean in the verse?','מאי אחד',True)
C('b3literal','Makkot 6b:3','אילימא עד אחד ממש','אחד could mean literally a single witness.',question='qb3one',mode='hypothetical',status='Rejected as redundant.')
C('b3redundant','Makkot 6b:3','מרישא שמעינן לה על פי שנים עדים','The literal single-witness exclusion is already learned from the opening requirement of two.')
C('b3each','Makkot 6b:3','אלא מאי אחד אחד אחד','אחד means witnesses seeing separately, one by one.',question='qb3one',status='Locally accepted interpretation.')
E('eb3r','b3redundant','b3literal','objection','Makkot 6b:3')
E('eb3a','b3each','qb3one','answer','Makkot 6b:3')
E('eb3s','b3each','b3rav','support','Makkot 6b:3',editorial=True)
C('b4windows','Makkot 6b:4','להביא שנים שרואים אותו אחד מחלון זה ואחד מחלון זה ואין רואין זה את זה שאין מצטרפין','Two observers at different windows who cannot see each other do not combine.','anonymous',conditions=['One witness at each window','No mutual sight'])
C('b4successive','Makkot 6b:4','ולא עוד אלא אפילו בזה אחר זה בחלון אחד אין מצטרפין','Even successive observers at one window do not combine.',conditions=['One window','Successive observations'],status='Baraita teaching; 6b:5 explains added novelty by intercourse case.')
E('eb4support','b4windows','b3rav','support','Makkot 6b:4','תניא נמי הכי')
Q('qb5','Makkot 6b:5','If witnesses each seeing the entire act do not combine, why state that each seeing only part cannot combine?','בזה אחר זה דהאי חזי פלגא דמעשה והאי חזי פלגא דמעשה מיבעיא',True)
C('b5whole','Makkot 6b:5','דהאי קא חזי כולו מעשה והאי קא חזי כולו מעשה אמרת לא מצטרפי','In the separate-window case each sees the entire act, yet they do not combine.','רב פפא',mode='asserted',status='Premise of objection, not an independent ruling.')
C('b5partial','Makkot 6b:5','בזה אחר זה דהאי חזי פלגא דמעשה והאי חזי פלגא דמעשה מיבעיא','The successive-case noncombination appears obvious if each sees only part.','רב פפא','qb5',mode='challenged',status='Question of redundancy answered with an intercourse case.')
C('b5answer','Makkot 6b:5','א"ל לא נצרכא אלא לבועל את הערוה','The added successive-window teaching is needed for one having forbidden intercourse.','אביי','qb5',status='Local answer; how each observation suffices is not explicitly elaborated here.')
E('eb5obj','b5partial','b4successive','objection','Makkot 6b:5')
E('eb5ans','b5answer','qb5','answer','Makkot 6b:5')
E('eb5qual','b5answer','b4successive','qualification','Makkot 6b:5')
C('b6see','Makkot 6b:6','אמר רבא אם היו רואין את המתרה','The witnesses combine when they see the warner.','רבא',conditions=['Witnesses see the warner'],mode='conditional')
C('b6seen','Makkot 6b:6','או המתרה רואה אותן מצטרפין','The witnesses combine when the warner sees them.','רבא',conditions=['Warner sees witnesses'],mode='conditional')
C('b6self','Makkot 6b:6','אמר רבא מתרה שאמרו אפילו מפי עצמו','The warning may even come from the accused himself.','רבא','qb2',unc=['מפי עצמו referent interpreted as accused; not explicitly named in this phrase.'])
C('b6demon','Makkot 6b:6','ואפילו מפי השד','The warning may even come from a demon.','רבא','qb2')
for x in ['b6see','b6seen']: E('e'+x,x,'b4windows','qualification','Makkot 6b:6',editorial=True)
for x in ['b6self','b6demon']: E('e'+x,x,'b2warn','distinction','Makkot 6b:6',editorial=True)
# Context records are supporting analysis, not a second sampled or fully layered cohort.
C('ctx1y','Makkot 6a:1','אמר רבי יוסי במה דברים אמורים בדיני נפשות אבל בדיני ממונות תתקיים העדות בשאר','R. Yose limits group invalidation to capital cases; in monetary cases remaining testimony stands.','רבי יוסי',conditions=['One witness related or disqualified; inherited subject'])
C('ctx1r','Makkot 6a:1','רבי אומר אחד דיני ממונות ואחד דיני נפשות','Rabbi treats monetary and capital cases alike.','רבי')
C('ctx2','Makkot 6a:2','ואימתי בזמן שהתרו בהן אבל בזמן שלא התרו בהן מה יעשו שני אחין שראו באחד שהרג את הנפש','Qualification refers to warning; otherwise two brothers who witnessed a killing could not avoid it.','רבי',unc=['Continuation of Rabbi; precise procedural application explained in core 6a:9.'])
C('ctx7','Makkot 6b:7','אמר רב נחמן עדות מיוחדת כשירה בדיני ממונות','Isolated testimony is valid in monetary cases.','רב נחמן',conditions=['Monetary cases'],status='Challenged in 6b:8; קשיא remains.')
C('ctx8','Makkot 6b:8','מתקיף לה רב זוטרא אלא מעתה בדיני נפשות תציל אלמה תנן הוא והן נהרגין קשיא:','If so, in capital cases it should rescue; the Mishnah nevertheless executes accused and false witnesses.','רב זוטרא',mode='challenged',status='Unresolved objection: קשיא.',unc=['Do not equate Rav Zutra here with Rav Zutra bar Toviya solely by proximity.'])
E('ctxe8','ctx8','ctx7','objection','Makkot 6b:8')
C('ctx9','Makkot 6b:9','רבי יוסי אומר השונא נהרג מפני שהוא כמועד ומותרה','A quoted R. Yose teaching executes the enemy because he is as forewarned.','רבי יוסי',status='Attribution challenged and corrected in 6b:10; not a maintained contradiction.',chain=['רב פפא','רבי יוסי'])
C('ctx10id','Makkot 6b:10','א"ל ההוא רבי יוסי בר יהודה היא','That teaching is R. Yose b. Yehuda’s.','אביי')
C('ctx10rule','Makkot 6b:10','רבי יוסי בר יהודה אומר חבר אין צריך התראה לפי שלא ניתנה התראה אלא להבחין בין שוגג למזיד','A haver needs no warning, since warning distinguishes inadvertence from deliberateness.','רבי יוסי בר יהודה',chain=['אביי','רבי יוסי בר יהודה'])
E('ctxe10','ctx10id','ctx9','correction','Makkot 6b:10')
C('ctx11','Makkot 6b:11','רבא מידע הוה ידע מה דהוו אמרי ואהדורי הוא דלא הוה ידע','Rava understood their speech but could not reply; his interpreter served that function.',status='Local resolution of apparent violation of interpreter rule.')
E('ctxe11','ctx11','b2trans','qualification','Makkot 6b:11')
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
coverage=[]
for ref in j['core_refs']:
 for layer in layers:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==ref for e in r['evidence'])]
  reason='Source-only pass completed within declared local context; no producer comparison.'
  if layer=='reconciliation': reason='Reread core against independent inventory: checked conditional alternatives, inherited speaker, transmitter versus holder, rhetorical objections, alternative exegesis, and context qualifications. No further independently found core claims omitted.'
  elif not ids: reason='No independently asserted record of this layer in this segment after source-only pass; quoted heading or question does not create a substantive claim.'
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=reason))
reading=dict(schema_version='2.0.0-production',tractate='Makkot',owner='independent-reader-delegated136',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/reader_makkot_replacement136',model_id=None),records=R,coverage=coverage,open_tails=['Core begins within 6a:5–7 exchange; context 6a:5–6 supplies speakers. Earlier background outside 6a was not read.','The 6b:8 challenge ends קשיא; no invented resolution.','Context 6a:1–6 and 6b:7–11 read for interpretation but not fully annotated on every layer; no context completeness claimed.','Production adapter, canonical segment IDs, run-contract, ownership, replay, and policy gates not inspected; human scholarly and ML eligibility remain unestablished.'])
def write(name,x): (P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
write('reading.json',reading)
context=[r for r in texts if r not in j['core_refs']]
exposure=dict(attempt=136,job_id=j['job_id'],job_sha256=sha(J),source_sha256=j['source']['sha256'],core_refs=j['core_refs'],core_count=10,context_read_refs=context,fully_reviewed_context_refs=[],context_status='Read for core interpretation with selective supporting records only; not complete eight-layer annotation.',incidental_display_refs=[],non_source_exposure=['Neutral job','Common protocol/schema/independent prompt','Original source schema','Python jsonschema package version'],prior_readings_or_producer_outputs_seen=False,frozen_plan_read=False,original_source_only=True,source_metadata={k:v for k,v in src.items() if k!='text'},bindings={d['path']:sha(d['path']) for d in [j['source'],j['original_source_schema'],*j['common_documents']]},limitations=reading['open_tails'],ml_eligible=False,human_reviewed=False)
write('exposure.json',exposure)
schema=json.loads(pathlib.Path(j['common_documents'][1]['path']).read_text('utf-8-sig'))
jsonschema.validate(reading,schema)
by={r['id']:r for r in R};assert len(by)==len(R)
for r in R:
 for e in r['evidence']: assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for link in r['links']: assert link in by
 c=r['content']
 if r['layer']=='positions':
  assert by[c['claim_id']]['layer']=='claims'
  assert c['question_id'] is None or by[c['question_id']]['layer']=='questions'
 if r['layer']=='attributions': assert c['scope'] in by or r['id']=='a8'
 if r['layer']=='edges':
  a,b=by[c['source_id']]['layer'],by[c['target_id']]['layer']
  if c['relation']=='continuation': assert a==b=='structure'
  elif c['relation']=='answer': assert a=='claims' and b=='questions'
  else: assert a==b=='claims'
for ref in j['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 assert spans==[(0,len(texts[ref]))]
assert len(coverage)==80
for c in coverage:
 for id in c['record_ids']: assert by[id]['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in by[id]['evidence'])
receipt=dict(result='PASS_LOCAL_MECHANICAL_ONLY',reading_sha256=sha(P/'reading.json'),exposure_sha256=sha(P/'exposure.json'),source_sha256=sha(j['source']['path']),schema_sha256=sha(j['common_documents'][1]['path']),checks=['Pinned source and common dependency hashes','JSON Schema validation','All exact Python Unicode half-open quote spans','Unique IDs and link existence','Typed positions claim/question endpoints','Typed edge endpoints including structure-only continuation restriction','Core primary structure exact character partition','Exactly ten core refs and 80 per-layer coverage cells','Coverage IDs have matching layer and segment'],counts={l:sum(r['layer']==l for r in R) for l in layers},core_count=10,fully_reviewed_context_count=0,limitations=reading['open_tails'],validator='build.py local checks; not production validator or scholarly certification',validator_sha256=sha(__file__))
write('validation_receipt.json',receipt)
write('SHA256SUMS.json',{n:sha(P/n) for n in ['reading.json','exposure.json','validation_receipt.json','build.py']})
print(json.dumps({'hashes':json.loads((P/'SHA256SUMS.json').read_text()),'counts':receipt['counts']},indent=2))
