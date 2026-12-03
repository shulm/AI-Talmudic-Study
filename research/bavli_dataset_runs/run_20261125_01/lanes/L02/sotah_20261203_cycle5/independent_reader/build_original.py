import json,hashlib,pathlib
O=pathlib.Path(__file__).parent
J=json.loads((O.parent/'NEUTRAL_READER_JOB.json').read_text(encoding='utf-8-sig'))
P=json.loads((O.parent/'SOURCE_PACKET.json').read_text(encoding='utf-8-sig'))
S={x['ref'].replace('Sotah ',''):x for x in P['context']}
COMMON=pathlib.Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/source_only_common')
def h(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,x):
 p=O/n
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
save('EXPOSURE_AND_PLAN_ORIGINAL.json',{'agent':'/root/sotah_cycle5_reader_ready','model':None,'blind':True,'prior_source_exposure':False,'prior_producer_exposure':False,'opened':['neutral job','neutral supplement','common protocol/schema/review prompt','neutral source packet','pinned source hash'],'not_opened':['authority contents','readiness interpretations','producer artifacts','earlier findings','AGENT_HANDOFF interpretations'],'authorization_notice_sha256':'f2fb6320a75db01b97e0c89be3e2cd4a8f44443732eaf2909e39d0cb46991cec','sampling':'Coordinator fixed exact20; not probability sample; no reroll','cores':J['cores'],'context_refs':J['context_refs'],'core_cells':160,'context_credit':0,'plan':'Read source-only complete local argument, save typed atomic claims and dependencies, inspect all eight layers per core, freeze before comparator.'})
R=[]
def ev(ref,q=None):
 s=S[ref];t=s['text'];q=t if q is None else q;a=t.index(q);return {'segment_id':s['id'],'start_char':a,'end_char':a+len(q),'quote':q}
def add(i,l,ref,c,q=None,links=None,unc=None,origin='source_paraphrase'):
 R.append(dict(id=i,layer=l,evidence=[ev(ref,q)],content=c,origin=origin,uncertainty=unc or [],links=links or []));return i
def claim(i,ref,q,p,conditions=[],mode='asserted',holder='anonymous',role='anonymous',unc=[]):
 add(i,'claims',ref,dict(proposition=p,conditions=conditions,scope='Sotah '+ref,assertion_mode=mode),q,unc=unc)
 add(i+'u','utterances',ref,dict(textual_voice=holder,discourse_role=mode,composition='atomic'),q,unc=unc)
 add(i+'a','attributions',ref,dict(surface=holder,role=role,candidates=[] if holder=='anonymous' else [holder],scope=i,transmission_chain=[]),q,links=[i],unc=unc)
 add(i+'p','positions',ref,dict(holder_candidates=[] if holder=='anonymous' else [holder],claim_id=i,question_id=None,conditions=conditions,local_status=mode+'; local textual occurrence, not enduring ruling'),q,links=[i],unc=unc)
def question(i,ref,q,p,cond=[]):add(i,'questions',ref,dict(formulation=p,question_origin='explicit',conditions=cond,answer_set_status='partial'),q)
def edge(i,ref,a,b,rel,q=None):add(i,'edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),q,links=[a,b])
# Context endpoints anchor inherited premises without additional coverage credit.
claim('ctx_sheshet','6a:10',None,'A sotah with overseas witnesses is not tested by the waters.',holder='רב ששת',role='position_holder')
claim('ctx_rav','6a:19',None,'Rav raises the quoted burned-offering cases as an objection.',holder='רב',role='speaker')
claim('ctx_burn','6b:1',None,'The quoted cases include confession and witnesses to impurity.',holder='anonymous quoted tannaitic text')
claim('c02a','6b:2','דאתו עדים אימת','When did the witnesses arrive?',mode='queried')
question('q02','6b:2','דאתו עדים אימת','When did the witnesses arrive?')
claim('c02b','6b:2','אילימא מקמי דתקדוש תיפוק לחולין','If witnesses preceded consecration, the offering should become unconsecrated.',['witnesses arrive before consecration'],'hypothetical')
claim('c03a','6b:3','אלא לבתר דקדוש','The proposed case is witnesses arriving after consecration.',mode='hypothetical')
claim('c03b','6b:3','אי אמרת בשלמא מים בודקין אותה אלמא בת מקדש ומקרב היא','On the hypothesis that waters test her, she was eligible for consecration and offering.',['waters test despite overseas witnesses'],'conditional')
claim('c03c','6b:3','וכי קדוש מעיקרא שפיר קדוש ומשום הכי מנחתה נשרפת','Consecration was valid and therefore the offering is burned.',['preceding waters-test hypothesis'],'conditional')
claim('c04','6b:4',None,'If waters do not test her, consecration was mistaken retrospectively and the offering should be unconsecrated.',['waters do not test a woman with overseas witnesses'],'challenged')
question('q04','6b:4',None,'Why burn if initial consecration was mistaken under the no-test hypothesis?')
claim('c05','6b:5',None,'The case is adultery in the courtyard, so original consecration was valid.',['adultery after consecration in courtyard'],holder='רב יהודה מדיסקרתא',role='speaker')
claim('c06a','6b:6','מתקיף לה רב משרשיא והלא פירחי כהונה מלוין אותה','Priestly youths accompany her, challenging the proposed courtyard adultery.',mode='challenged',holder='רב משרשיא',role='speaker')
question('q06','6b:6','והלא פירחי כהונה מלוין אותה','How could she commit adultery while escorted by priestly youths?')
claim('c06b','6b:6','שזינתה מפירחי כהונה עצמן','She committed adultery with one of the priestly youths themselves.',mode='hypothetical',unc=['Reply has no explicit named speaker; do not assign it to Rav Mesharshiya.'])
claim('c07','6b:7',None,'The case is her needing to relieve herself; the youths do not suspend her in a basket.',['temporary privacy to relieve herself'],holder='רב אשי',role='speaker')
question('q07','6b:7','דאטו פירחי כהונה בכיפה תלי לה','Do the priestly youths suspend her in a basket?')
claim('c08a','6b:8','רב פפא אמר לעולם כדאמרינן מעיקרא','Rav Pappa restores the original case.',holder='רב פפא',role='speaker',unc=['Original case understood from preceding argument as pre-existing impurity, not courtyard adultery.'])
claim('c08b','6b:8','ודקאמרת תיפוק לחולין מדרבנן גזירה שמא יאמרו מוציאין מכלי שרת לחול','Burning is rabbinic lest people say one removes an offering from a service vessel to ordinary status.',['mistaken consecration nevertheless in service vessel'],holder='רב פפא',role='speaker')
claim('c09a','6b:9','נטמאת מנחתה עד שלא קדשה בכלי הרי היא ככל המנחות ותפדה','If the offering became impure before vessel consecration it is redeemed.',['offering impure before vessel consecration'],holder='anonymous quoted tannaitic text')
claim('c09b','6b:9','משקדשה בכלי הרי היא ככל המנחות ותשרף','After vessel consecration, the impure offering is burned.',['offering impure after vessel consecration'],holder='anonymous quoted tannaitic text')
add('a09','attributions','6b:9',dict(surface='רב מרי',role='speaker',candidates=['רב מרי'],scope='objection introducing quotation through 6b:12',transmission_chain=[]),'מתיב רב מרי',links=['c09a','c09b'])
claim('c10','6b:10',None,'If either spouse died after handful consecration but before offering, the offering is burned.',['handful consecrated','not yet offered','husband or wife dies'],holder='anonymous quoted tannaitic text')
claim('c11a','6b:11','קרב הקומץ ולא הספיק לאכול שירים עד שמת הוא או עד שמתה היא הרי היא ככל המנחות ותאכל','If either spouse dies after the handful was offered but before remainder consumption, the remainder may be eaten.',['handful offered','remainder not eaten','husband or wife dies'],holder='anonymous quoted tannaitic text')
claim('c11b','6b:11','שעל הספק באת מתחילה כיפרה ספיקה והלכה לה','The offering originally came for doubt and has effected atonement for that doubt.',holder='anonymous quoted tannaitic text')
claim('c12a','6b:12','באו לה עדים שהיא טמאה מנחתה נשרפת','If witnesses testify she is impure, her offering is burned.',['witnesses to impurity'],holder='anonymous quoted tannaitic text')
claim('c12b','6b:12','נמצאו עדיה זוממין מנחתה חולין','If her witnesses are found zomemim, her offering is unconsecrated.',['witnesses found zomemim'],holder='anonymous quoted tannaitic text',unc=['Which earlier testimony is undermined is not explicit in this quoted clause alone.'])
claim('c13','6b:13',None,'Zomemim are a distinct case because they generate publicity.',['witnesses found zomemim'])
question('q13','6b:13','עדים זוממין קאמרת','Are you speaking of zomemim?')
claim('c14','6b:14',None,'A baraita agrees with Rav Sheshet but not his derivational reason.')
add('a14','attributions','6b:14',dict(surface='רב ששת',role='position_holder',candidates=['רב ששת'],scope='agreement of conclusion but not derivation',transmission_chain=[]),links=['ctx_sheshet','c14'])
claim('c15','6b:15',None,'The word tehorah excludes a woman with witnesses overseas.',['overseas witnesses'],holder='anonymous quoted tannaitic exposition')
claim('c16','6b:16',None,'Utehorah excludes a woman whose merit suspended the effect.',['merit suspended effect'],holder='anonymous quoted tannaitic exposition')
claim('c17','6b:17',None,'Hi excludes a woman discussed by women spinning by moonlight.',['public gossip'],holder='anonymous quoted tannaitic exposition',unc=['Elliptical exclusion within the cited verse, not a free-standing general status ruling.'])
question('q18','6b:18',None,'Even if Rabbi Shimon does not expound the vav, what of overseas witnesses (completed at 7a:1)?')
claim('c18','6b:18',None,'Concede that Rabbi Shimon does not expound the vav; an objection nevertheless remains.',mode='hypothetical',unc=['Sentence continues at 7a:1.'])
claim('c71','7a:1',None,'Overseas witnesses are the remaining case in the objection begun at 6b:18.',mode='challenged')
claim('c72','7a:2',None,'The overseas-witness case is uncommon.',unc=['Anonymous reply; qualifies earlier treatment of Rabbi Shimon without an explicit named retraction.'])
claim('c73a','7a:3','כיצד עושה לה מוליכה לבית דין שבאותו מקום','He brings her to the local court.',holder='anonymous Mishnah')
question('q73','7a:3','כיצד עושה לה','How does he proceed with her?')
claim('c73b','7a:3','ומוסרין לו שני תלמידי חכמים שמא יבא עליה בדרך','Two scholars are entrusted to accompany him lest he have intercourse with her en route.',['journey with sotah'],holder='anonymous Mishnah')
claim('c73c','7a:3','רבי יהודה אומר בעלה נאמן עליה','Rabbi Yehudah holds her husband trustworthy regarding her.',holder='רבי יהודה',role='position_holder')
# Continuation anchors: proposals of support for Rav are rejected, and Yehudah rationale is revised.
claim('ctx74','7a:4',None,'Tentative support is proposed for Rav, transmitted by Rav Yehudah, requiring three on the road.',mode='hypothetical',unc=['Rav Yehudah is transmitter, Rav is holder; proposal rejected next segment.'])
claim('ctx75','7a:5',None,'The reason here is two witnesses against him, rejecting that support.')
claim('ctx76','7a:6',None,'Tentative support is proposed for another Rav statement about trustworthy escorts.',mode='hypothetical')
claim('ctx77','7a:7',None,'Here scholars are required because they know how to warn him; proposed support rejected.')
claim('ctx78','7a:8',None,'Rabbi Yehudah initially argues trustworthiness by kal vachomer from niddah.',holder='רבי יהודה',role='position_holder')
claim('ctx79','7a:9',None,'The rabbis reject the inference: the lesser prohibition may be treated less seriously.',holder='רבנן',role='collective')
claim('ctx710','7a:10',None,'A different baraita supplies scriptural derivation and the sages escort qualification.')
claim('ctx711','7a:11',None,'Rabbi Yose gives the niddah kal vachomer in this baraita.',holder='רבי יוסי',role='position_holder')
claim('ctx712','7a:12',None,'The respondents distinguish niddah, which has a future permission, from sotah.')
claim('ctx713','7a:13',None,'Rabbi Yehudah derives from Scripture that the husband brings his wife.',holder='רבי יהודה',role='position_holder')
claim('ctx714','7a:14',None,'Yehudah first gave the kal vachomer; after refutation he gave the verse.')
claim('ctx715','7a:15',None,'The distinction between Yehudah and the first tanna is the sages qualification.')
E=[('6b:2','c02b','ctx_burn','objection'),('6b:3','c03a','c02b','correction'),('6b:3','c03c','c03b','continuation'),('6b:4','c04','ctx_sheshet','objection'),('6b:5','c05','c04','answer'),('6b:6','c06a','c05','objection'),('6b:6','c06b','c06a','answer'),('6b:7','c07','c06a','answer'),('6b:8','c08a','c05','correction'),('6b:8','c08b','c04','answer'),('6b:9','c09a','c12b','continuation'),('6b:10','c10','c09b','continuation'),('6b:11','c11b','c11a','support'),('6b:12','c12b','c08b','objection'),('6b:13','c13','c12b','answer'),('6b:14','c14','ctx_sheshet','support'),('6b:15','c15','c14','support'),('6b:16','c16','c15','continuation'),('6b:17','c17','c16','continuation'),('6b:18','c18','c16','qualification'),('7a:1','c71','c18','continuation'),('7a:2','c72','c71','answer'),('7a:3','c73c','c73b','distinction'),('7a:5','ctx75','ctx74','answer'),('7a:7','ctx77','ctx76','answer'),('7a:9','ctx79','ctx78','objection'),('7a:12','ctx712','ctx711','objection'),('7a:14','ctx714','ctx78','qualification'),('7a:14','ctx714','ctx713','local_resolution'),('7a:15','ctx715','c73c','qualification')]
for n,(ref,a,b,rel) in enumerate(E):edge('e'+str(n),ref,a,b,rel)
for n,x in enumerate(J['cores']):
 ref=x['ref'].replace('Sotah ','');boundary='open_both' if ref in ['6b:2','6b:3','6b:9','6b:10','6b:11','6b:14','6b:15','6b:16','6b:17','6b:18','7a:1'] else ('open_right' if ref=='7a:3' else 'closed')
 add('s'+str(n),'structure',ref,dict(title='Source segment '+ref+' within locally continued argument',primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
notes=['Timing challenge preserves inherited Rav objection, not a new Rav statement.','After-consecration hypothesis and no-test alternative remain distinct.','Retrospective mistaken consecration is objection, not final ruling.','Courtyard adultery is a conditional proposed solution; Rav Yehudah of Diskarta is not Rav.','Named objection and anonymous reply separated.','Privacy explanation is Rav Ashi; rhetorical question preserved.','Rav Pappa returns to original case and supplies rabbinic decree.','Rav Mari is objector, not necessarily holder of every quoted rule.','Both death alternatives share the pre-offering condition.','Post-offering permission and its doubt rationale separated.','Burning and zomemim ordinary-status cases retained; witness-role ambiguity explicit.','Publicity limits decree; no named respondent invented.','Agreement expressly excludes agreement in reason.','Overseas-witness exclusion distinct from merit.','Merit exclusion retained independently.','Gossip exclusion elliptical; no unquoted practical ruling inferred.','Question remains syntactically open into 7a:1.','This is question continuation, not independent asserted exclusion.','Rarity reply retained; no named retraction invented.','Mishnah procedure and dissent separated; continuation rejects two support proposals and revises Yehudah rationale.']
coverage=[]
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
for x,note in zip(J['cores'],notes):
 for l in layers:
  ids=[r['id'] for r in R if r['layer']==l and any(e['segment_id']==x['id'] for e in r['evidence'])]
  rationale=note
  if l=='reconciliation':rationale='Source-based omission pass checked each clause against claims, speaker/anonymous voice, conditions, questions and graph; '+note
  elif not ids:rationale='No additional explicit '+l+' record in this segment after source pass; '+note
  coverage.append(dict(segment_id=x['id'],layer=l,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
proposal=dict(schema_version='2.0.0-production',tractate='Sotah',owner='independent_reader',epoch=1,source_sha256=J['source_sha256'],protocol_sha256=h(COMMON/'PROTOCOL.md'),schema_sha256=h(COMMON/'schema.json'),execution=dict(route='interactive_agent',agent_id='/root/sotah_cycle5_reader_ready',model_id=None),records=R,coverage=coverage,open_tails=['Left dependency: 6a:19 Rav introduces objection continued in 6b:1–4.','6b:18–7a:1 one question, resolved locally at 7a:2.','7a:3 continues through 7a:15, read as context; 7a:16 starts new Mishnah outside core.','No independent review/ML qualification or tractate-wide completion asserted.'])
save('SOURCE_ONLY_ORIGINAL.json',proposal)
save('SOURCE_OBSERVATIONS_ORIGINAL.json',{'notes':dict(zip([x['ref'] for x in J['cores']],notes)),'source_sha256':J['source_sha256'],'source_attribution':'Wikisource Talmud Bavli via Sefaria Export; CC-BY-SA; numeric version not inferred','context_read':J['context_refs'],'incidental_boundary_only':['Sotah 7a:16'],'core_count':20,'cells':160,'context_credit':0,'uncertainty_preserved':['6b:6 anonymous reply','6b:12 witness role','6b:17 elliptical exclusion','6b:18/7a:1 split question','7a:2 relation to earlier Rabbi Shimon response'],'omission_scope':'All clauses of exact20 checked source-first; context anchors included only to close local dependencies.'})
import jsonschema
jsonschema.validate(proposal,json.loads((COMMON/'schema.json').read_text(encoding='utf-8-sig')))
ids={r['id']:r for r in R};assert len(ids)==len(R)
for r in R:
 for e in r['evidence']:
  seg=next(x for x in P['context'] if x['id']==e['segment_id']);assert seg['text'][e['start_char']:e['end_char']]==e['quote']
 for link in r['links']:assert link in ids
 if r['layer']=='positions':assert ids[r['content']['claim_id']]['layer']=='claims'
 if r['layer']=='edges':assert r['content']['source_id'] in ids and r['content']['target_id'] in ids
for core in J['cores']:
 seg=next(x for x in P['context'] if x['id']==core['id']);assert hashlib.sha256(seg['text'].encode()).hexdigest()==core['text_sha256']
 spans=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==core['id'])
 assert spans==[(0,len(seg['text']))]
assert len(coverage)==160
save('LOCAL_VALIDATION_ORIGINAL.json',{'schema':True,'source_hash_verified':True,'quotes_unicode_codepoints':True,'links_and_typed_endpoints':True,'exact_primary_partitions':20,'unique_core_cells':160,'canonical_mutations':False,'native_validation':'pending separate isolated native run'})
save('FREEZE_ORIGINAL.json',{'stage':'pre-comparator immutable original','files':{p.name:h(p) for p in O.glob('*ORIGINAL.json')},'builder_sha256':h(__file__)})
print(json.dumps({p.name:h(p) for p in O.glob('*ORIGINAL.json')},indent=2))
