import json,hashlib,pathlib,jsonschema
ROOT=pathlib.Path(__file__).parent
JOB=ROOT.parent/'jobs/bavli_horayot_next256.json'
job=json.loads(JOB.read_text('utf-8-sig'))
H=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert H(JOB)=='befa8e692e9ccc09219acc6f30651eb0ab266075237a9245a90b85a86e43313e'
for d in [job['source']]+job['common_documents']: assert H(d['path'])==d['sha256']
src=json.loads(pathlib.Path(job['source']['path']).read_text('utf-8-sig'))
def text(ref):
 import re
 m=re.search(r'(\d+)([ab]):(\d+)',ref);return src['text'][2*int(m[1])-2+(m[2]=='b')][int(m[3])-1]
for c in job['source_coordinates']:assert hashlib.sha256(text(c['ref']).encode()).hexdigest()==c['text_sha256']
records=[]
def add(layer,n,quote,content,origin='source_paraphrase',uncertainty=None,links=None):
 ref='Horayot '+str(n) if isinstance(n,str) else f'Horayot 7b:{n}'
 s=text(ref);q=quote or s;a=s.index(q);rid=f'h256.{layer}.{len(records)+1}'
 records.append(dict(id=rid,layer=layer,evidence=[dict(segment_id=ref,start_char=a,end_char=a+len(q),quote=q)],content=content,origin=origin,uncertainty=uncertainty or [],links=links or []));return rid
S={};C={};Q={};U={}
titles={2:'Separate rulings: location proposal corrected',3:'Distinct prohibitions and sacrifices',4:'Two kinds of fat: unresolved distinction',5:'Fat and blood: conditional unresolved question',6:'Partial cancellation: court',7:'Partial cancellation: anointed priest',8:'Idolatry partial cancellation: proposed exception',9:'Idolatry: verbal analogy',10:'Mishnah: ruling error and mistaken action',11:'Court: combined error derivation',12:'Anointed priest: combined error derivation',13:'Idolatry: question of combined error',14:'Idolatry: combined error derivation',15:'Proposed identification of Mishnah as Rabbi',16:'Rabbi and sages: anointed priest in idolatry',17:'Challenge from another omission',18:'Omission inference rejected',19:'Rabbi: scriptural derivation',20:'Sages: scriptural derivation',21:'Agreed female goat: derivation'}
for n,title in titles.items():
 boundary='open_both' if n in [8,13,15,17,19,20] else ('open_left' if n in [2,9,14,18,21] else 'closed')
 S[n]=add('structure',n,None,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]))
 U[n]=add('utterances',n,None,dict(textual_voice='Anonymous editorial voice with explicitly quoted authorities where marked',discourse_role=title,composition='composite' if n not in [7,12,13,15,17,18,20] else 'atomic'))
def claim(n,q,p,mode='asserted',conds=None,holder=None,status=None):
 c=add('claims',n,q,dict(proposition=p,conditions=conds or [],scope=titles.get(n,'Read context continuation'),assertion_mode=mode));C.setdefault(n,[]).append(c)
 add('positions',n,q,dict(holder_candidates=holder or [],claim_id=c,question_id=None,conditions=conds or [],local_status=status or mode),links=[c]);return c
def question(n,q,p,conds=None):
 v=add('questions',n,q,dict(formulation=p,question_origin='explicit',conditions=conds or [],answer_set_status='partial'));Q.setdefault(n,[]).append(v);return v
def attr(n,q,name,role='speaker'):
 add('attributions',n,q,dict(surface=q,role=role,candidates=[name],scope=titles.get(n,'Context'),transmission_chain=[]),origin='literal')
claim(2,'דיתבי בשני מקומות וקא מורו בתרי איסורי','Abaye proposes separate places and separate prohibitions as the case of independent sin.','rejected',holder=['אביי'],status='Location requirement challenged and corrected by Rava')
claim(2,'אלא אפילו יתבי בחד מקום וכיון דקא מורו בתרי איסורי חטא בפני עצמו הוא','Even in one place, rulings on two prohibitions count as independent sin.',holder=['רבא'])
attr(2,'אביי','אביי');attr(2,'רבא','רבא');question(2,'היכי דמי','What constitutes independent sin?');question(2,'אטו שני מקומות גורמין','Do two locations cause the distinction?')
claim(3,'הוא בחלב והן בעבודת כוכבים חטא בפני עצמו הוא','Priest ruling on fat and court on idolatry is independent sin because reasoning and offerings differ.')
claim(3,'דהוא בפר והן בפר ושעיר','In the fat/idolatry case the priest brings a bull, the court a bull and goat.')
claim(3,'וכל שכן הוא בעבודת כוכבים והן בחלב','A fortiori priest in idolatry and court in fat are separate.')
claim(3,'דהוא שעירה ואינהו פר','In this reverse case priest brings a female goat and court a bull.')
question(4,'הוא בחלב המכסה את הקרב והן בחלב שעל הדקין מהו','Are rulings on fat covering the entrails and fat on intestines separate?')
claim(4,'כיון דמתרי קראי קאתו הא פליגין בטעמייהו','Different verses may make the rationales distinct.','unresolved')
claim(4,'או דלמא שם חלב אחד הוא','Alternatively the single fat category may unite them.','unresolved')
question(5,'הוא בחלב והן בדם מהו','Are fat and blood rulings separate?',['Assuming one fat category unites the previous case'])
claim(5,'מי אמרינן בטעמייהו הא פליגין','Different rationales may separate fat and blood.','unresolved',['Assuming one fat category'])
claim(5,'או דלמא כיון דשוין בקרבן בתר קרבן אזלינן','Equal sacrifices may determine unity.','unresolved',['Assuming one fat category'])
claim(5,'תיקו','The inquiry is left unresolved.','unresolved')
claim(6,'דבר ולא כל הגוף','Court liability requires partial, not total, cancellation.');question(6,'מנלן','What is the source for the partial cancellation requirement?')
claim(7,'הרי משיח כצבור','The anointed priest shares the public rule by לאשמת העם.');question(7,'מנלן','What grounds the priest’s equivalent rule?')
question(8,'מנלן','What grounds the idolatry rule?');claim(8,'יכול יהו חייבין על עקירת מצוה כולה','Idolatry’s separate treatment could allow liability for total cancellation.','rejected')
claim(9,'מה להלן בב"ד אף כאן נמי בב"ד','The מעיני analogy identifies the court in idolatry.');claim(9,'ומה להלן דבר ולא כל הגוף אף כאן נמי דבר ולא כל הגוף','The analogy restricts idolatry to partial cancellation.')
claim(10,'אין חייבין אלא על העלם דבר עם שגגת המעשה','Court liability requires erroneous ruling with mistaken action.')
claim(10,'וכן המשיח','The same combined error requirement applies to the anointed priest.')
claim(10,'ולא בעבודת כוכבים אין חייבין אלא על העלם דבר עם שגגת המעשה','Public idolatry liability requires ruling error with mistaken action.')
question(11,'מנלן','What is the source of the combined error requirement?');claim(11,'יכול יהו חייבין על שגגת מעשה','Mistaken action alone might suffice.','rejected');claim(11,'אין חייבין אלא על העלם דבר עם שגגת מעשה','ישגו ונעלם דבר requires both ruling error and mistaken action.')
question(12,'מנלן','What grounds the priest’s combined error requirement?');claim(12,'הרי משיח כצבור','לאשמת העם equates priest with public.')
question(13,'מנלן','What grounds the idolatry combined error requirement?')
claim(14,'יכול יהו חייבין על שגגת המעשה','Idolatry’s separate treatment could make mistaken action alone sufficient.','rejected');claim(14,'אף כאן אין חייבין אלא על העלם דבר עם שגגת מעשה','מעיני analogy requires ruling error and mistaken action in idolatry.')
claim(15,None,'The omission of the anointed priest in idolatry suggests the Mishnah follows Rabbi.','rejected',status='Rejected by the omission counterargument in 7b:17–18')
claim(16,'רבי אומר בשגגת מעשה','Rabbi requires mistaken action for the priest in idolatry.',holder=['רבי']);attr(16,'רבי','רבי','position_holder')
claim(16,'וחכמים אומרים בהעלם דבר','Sages require erroneous ruling for the priest in idolatry.',holder=['חכמים']);attr(16,'חכמים','חכמים','collective')
claim(16,'ושוין שבשעירה','Both agree his idolatry offering is a female goat.',holder=['רבי','חכמים'])
claim(16,'ושוין שאין מביא אשם תלוי','Both agree the anointed priest brings no contingent guilt offering.',holder=['רבי','חכמים'])
question(17,'בזדונו כרת ובשגגתו חטאת מי קתני','Does this Mishnah explicitly state the deliberate-karet/mistaken-sin-offering restriction?')
claim(18,None,'As one omitted rule is included by implication, so the priest’s idolatry rule can be included; omission does not establish Rabbi’s authorship.','asserted')
question(19,'מ"ט דרבי','What is Rabbi’s reason?');attr(19,'רבי','רבי','position_holder')
claim(19,'הנפש זה משיח','הנפש includes the anointed priest.');claim(19,'השוגגת זה נשיא','השוגגת includes the ruler.');claim(19,'רבי סבר חטא זה בשגגה יהא','Rabbi interprets the verse to require mistake for this sin.',holder=['רבי'])
attr(20,'ורבנן','חכמים','collective');claim(20,'מי שחטאתו בשגגה יצא משיח שאין חטאתו בשגגה אלא בהעלם דבר','Sages exclude the priest from mistaken-action-alone liability because his sin offering requires ruling error.',holder=['חכמים'])
question(21,'מנלן','What grounds agreement on a female goat?');claim(21,'אחד יחיד ואחד נשיא ואחד משיח כולם בכלל נפש אחת הן','נפש אחת includes ordinary individual, ruler and anointed priest, supporting a female goat for each.')
def edge(n,source,target,rel):return add('edges',n,None,dict(source_id=source,target_id=target,relation=rel,explicitness='source_explicit'),links=[source,target])
edge(2,C[2][1],C[2][0],'correction');edge(5,U[5],U[4],'qualification')
for n,prev in [(9,8),(14,13),(18,17),(20,19),(21,20)]:edge(n,S[prev],S[n],'continuation')
edge(9,C[9][1],C[8][0],'objection');edge(14,C[14][1],C[14][0],'objection');edge(17,U[17],C[15][0],'objection');edge(18,C[18][0],C[15][0],'correction')
for n in [6,7,11,12,19,21]:edge(n,C[n][-1],Q[n][0],'answer')
edge(14,C[14][-1],Q[13][0],'answer');edge(9,C[9][-1],Q[8][0],'answer')
edge(19,C[19][-1],C[16][0],'support');edge(20,C[20][0],C[16][1],'support');edge(21,C[21][0],C[16][2],'support')
# Context carries no core credit. Its ending settles the contingent-offering derivation.
for n,title in [('8a:1','Rabbi: exclusion from contingent offering'),('8a:2','Challenge and answer on all sins'),('8a:3','Sages: priest excluded in all commandments')]:
 add('utterances',n,None,dict(textual_voice='Anonymous discussion reporting named positions',discourse_role=title,composition='composite'))
claim('8a:1','מי שכל חטאו בשגגה יצא זה','Rabbi excludes the priest because not all his sins incur an offering through mistaken action alone.',holder=['רבי'])
claim('8a:2','למה לי אשר שגג הא קמ"ל דעד דאיכא כל חטאו בשגגה','The extra אשר שגג supports Rabbi’s requirement of all sins being covered.')
claim('8a:3',None,'Sages exclude the priest because idolatry and other commandments require ruling error together with mistaken action.',holder=['חכמים'])
edge('8a:1',C['8a:1'][0],C[16][3],'support');edge('8a:3',C['8a:3'][0],C[16][3],'support')
coverage=[]
for ref in job['core_refs']:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in records if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==ref for e in r['evidence'])]
  rationale='Source-based omission pass: checked conditions, proposed alternatives, correction and continuation against minimum context; no additional core record identified.' if layer=='reconciliation' else ('Source-anchored records; named holders only where supported.' if ids else 'Read this segment in context; no separate '+layer+' record supported. Anonymous voice is retained in utterances; absence of a named attribution does not imply a named author.')
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
reading=dict(schema_version='2.0.0-production',tractate='Horayot',owner='delegated256_source_only',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_horayot256',model_id=None),records=records,coverage=coverage,open_tails=[r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'])
def write(name,data):
 p=ROOT/name
 with p.open('x',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
write('reading.initial.json',reading)
schema=json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text('utf-8-sig'));jsonschema.validate(reading,schema)
idx={r['id']:r for r in records};assert len(idx)==len(records)
for r in records:
 for e in r['evidence']:assert text(e['segment_id'])[e['start_char']:e['end_char']]==e['quote']
 for link in r['links']:assert link in idx
 if r['layer']=='positions':
  assert idx[r['content']['claim_id']]['layer']=='claims'
  assert r['content']['question_id'] is None or idx[r['content']['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  allowed=['structure'] if r['content']['relation']=='continuation' else ['claims','utterances','questions','positions']
  for key in ['source_id','target_id']:assert idx[r['content'][key]]['layer'] in allowed
for ref in job['core_refs']:
 intervals=sorted((e['start_char'],e['end_char']) for r in records if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 cursor=0
 for a,b in intervals:assert a==cursor;cursor=b
 assert cursor==len(text(ref))
for cov in coverage:
 for rid in cov['record_ids']:
  r=idx[rid];assert cov['layer']=='reconciliation' or cov['layer']==r['layer'];assert any(e['segment_id']==cov['segment_id'] for e in r['evidence'])
assert len(reading['open_tails'])==len(set(reading['open_tails']))
assert set(reading['open_tails'])=={r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'}
write('exposure.initial.json',dict(agent='/root/blind_horayot256',model_id=None,inputs=[dict(path=str(JOB),sha256=H(JOB))]+job['common_documents']+[job['source']],read_refs=job['minimum_context_refs'],core_refs=job['core_refs'],extra_context_refs=[],exposure='Fresh delegated context contained task instructions and user repository instructions, no producer annotations or prior reader artifacts. Read only neutral job, four common documents and pinned original source; generic handoff intentionally not accessed under explicit blindness instruction.',tools='exec_command for exact file reads, Python jsonschema availability and this local generation/validation; apply_patch for this authored builder. No web or external source used.',limitations=['No independent external telemetry attesting isolation. Tool/context exposure is self-reported.','No producer comparison, promotion, admission, human review or ML eligibility.','Epoch is a local schema placeholder, not a checked production owner epoch.','Context 8a:4–12 was read but carries no core credit; no full subsequent new sugya claim.','Local unresolved alternatives retained; no enduring scholar-position inference.']))
write('validation.initial.json',dict(result='PASS',reading_sha256=H(ROOT/'reading.initial.json'),checks=['Pinned job/source/four common document hashes','20 core text hashes','Draft 2020-12 schema via jsonschema','Exact Unicode codepoint evidence','Unique record IDs and active links; no supersession in initial reading','Typed position foreign keys','Actual graph endpoint relation restrictions','Open tails exact unique nonclosed structure IDs','Coverage IDs active, correct layer and evidence segment','Exact gapless nonoverlapping primary partitions of all 20 cores','160 core-layer coverage entries'],record_count=len(records),coverage_count=len(coverage),limitations='Mechanical validation is local equivalence to supplied common graph rules, not execution of unseen production runner; semantic source reading remains AI provisional.'))
write('immutable_manifest.initial.json',dict(artifact_kind='frozen_source_only_reading',job_sha256=H(JOB),files=[dict(path=p.name,sha256=H(p)) for p in sorted(ROOT.iterdir()) if p.is_file()],freeze='Initial reading frozen before any comparison. No timestamps or external attestations invented. Corrections must be additive new versions.'))
print(json.dumps({p.name:H(p) for p in sorted(ROOT.iterdir()) if p.is_file()},indent=2))
