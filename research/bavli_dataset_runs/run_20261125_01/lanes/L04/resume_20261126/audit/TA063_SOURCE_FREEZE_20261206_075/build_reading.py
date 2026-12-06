import json,hashlib,datetime,importlib.util
from pathlib import Path
OUT=Path(__file__).parent
NEUTRAL=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261206_065/NEUTRAL_JOB.json')
J=json.loads(NEUTRAL.read_text()); D=json.loads(Path(J['source']['path']).read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def save(n,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode();p=OUT/n
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 return sha(b)
R=[]; rows={}; titles={}; notes={}
def row(ref):
 page,n=ref.split(':'); i=(int(page[:-1])-1)*2+(page[-1]=='b'); k=int(n)-1;t=D['text'][i][k];sid='seg_'+sha(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode())[:20]
 rows[sid]=dict(id=sid,ref='Taanit '+ref,source_index=[i,k],text=t,text_sha256=sha(t.encode()));return sid,t
def ev(ref,q=None):
 sid,t=row(ref);q=t if q is None else q;a=t.index(q);return dict(segment_id=sid,start_char=a,end_char=a+len(q),quote=q)
def rec(id,layer,ref,c,q=None,links=[],u=[]):
 R.append(dict(id=id,layer=layer,evidence=[ev(ref,q)],content=c,origin='source_paraphrase',uncertainty=u,links=list(links)));return id
def claim(id,ref,q,p,holder='anonymous',conditions=[],mode='asserted',qid=None,status='locally asserted',chain=[]):
 rec(id,'claims',ref,dict(proposition=p,conditions=conditions,scope='Taanit '+ref,assertion_mode=mode),q)
 rec(id+'.u','utterances',ref,dict(textual_voice=holder,discourse_role=status,composition='atomic'),q)
 rec(id+'.a','attributions',ref,dict(surface=holder,role='anonymous' if holder=='anonymous' else 'position_holder',candidates=[] if holder=='anonymous' else [holder],scope=id,transmission_chain=chain),q,[id])
 rec(id+'.p','positions',ref,dict(holder_candidates=[] if holder=='anonymous' else [holder],claim_id=id,question_id=qid,conditions=conditions,local_status=status),q,[id]+([qid] if qid else []))
def question(id,ref,q,p,holder='anonymous',conditions=[]):
 rec(id,'questions',ref,dict(formulation=p,question_origin='explicit',conditions=conditions,answer_set_status='topic_inventory'),q)
 rec(id+'.u','utterances',ref,dict(textual_voice=holder,discourse_role='question',composition='atomic'),q)
 rec(id+'.a','attributions',ref,dict(surface=holder,role='anonymous' if holder=='anonymous' else 'speaker',candidates=[] if holder=='anonymous' else [holder],scope=id,transmission_chain=[]),q,[id])
def edge(id,ref,q,a,b,rel,explicit='source_explicit'):
 rec(id,'edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness=explicit),q,[a,b])
spec=[('27b:5','Sacrificial recitation after destruction','open_left','Abraham and God identified by 27b:4; report transmitted via R. Yaakov bar Aha in name of Rav Asi at 27b:3, not Rav.'),('27b:6','Guard prayer and weekday fasts','open_right','Baraita continues weekday purposes in next segment.'),('27b:7','Weekday purposes and Sabbath exemption','open_left','Wednesday disease, Thursday pregnancy/lactation, Friday honor and Sabbath a fortiori retained.'),('27b:8','Sunday fasting explanations','open_right','R. Yohanan and R. Shmuel bar Nahmani are named independently; latter is not Shmuel.'),('27b:9','Additional soul explanation','open_left','Resh Lakish supplies third explanation and verse exposition, without resolution among reasons.'),('27b:10','Five verses and two readers','open_right','Anonymous difficulty contrasts three verses of firmament with five of creation and three-verse minimum.'),('27b:11','Rav and Shmuel reading strategies','open_both','Rav repeats; Shmuel divides. Anonymous rationale assigned explicitly to Rav.'),('27b:12','Verse splitting challenge and necessity','open_both','R. Hanina reader reports R. Hanina the Great; schoolchildren exception differs from present necessity analogy.'),('27b:13','Why Shmuel rejects repetition','open_both','Separate entering/leaving decrees preserved; no invention of exact mistaken inference.'),('27b:14','Baraita on adjacent sections','open_both','Six verses/two readers, five/single reader, remainder plus next section, and alternative three verses retained.'),('27b:15','Challenge to both strategies','open_right','Answer syntactically completes in 28a:1; neither Rav nor Shmuel retracts.'),('28a:1','Room in another section','open_left','Distinguishes baraita because adjacent section is available.'),('28a:2','Ambiguous schedule of written reading','open_right','Two grammatical alternatives, not attributed named opinions.'),('28a:3','Baraita and R. Yose correction','open_left','Morning and musaf written reading support first option; R. Yose rejects individual public oral reading.'),('28a:4','Different suspension of maamad','closed','Mishnah 26a:9–10 includes reversal; deictic Torah/scribal wording retained without overassigning hallel status.'),('28a:5','Origin of wood-donation dates','open_right','Historical returnees narrative is retained as claim, not omitted as nonlegal.'),('28a:6','Prophetic guarantee to wood donors','open_left','Full chamber does not remove donors privilege; Nehemiah cited.'),('28a:7','Identity of named families','open_right','Baraita inquiry answered by narrative 28a:8–12.'),('28a:8','Royal ban and roadblocks','open_both','Both wood and first-fruit prohibitions preserved with Jeroboam analogy.'),('28a:9','Concealing first fruits','open_right','Question and deceptive reply are narrative voices, not narrator endorsed factual destination; closure 28a:10–12 context.')]
for ref,title,bound,note in spec:
 titles[ref]=title;notes[ref]=note;rec('s.'+ref,'structure',ref,dict(title=title,primary=True,boundary=bound,legacy_ids=[]))
question('q.ab','27b:5','בזמן שאין בית המקדש קיים מה תהא עליהם','What will happen to Israel when the Temple does not exist?','Abraham',['Temple absent'])
claim('c.recite','27b:5','כבר תקנתי להם סדר קרבנות בזמן שקוראין בהן לפני מעלה אני עליהם כאילו הקריבום לפני','Reading the instituted sacrificial order counts as offering sacrifices before God.','God',['when they read the sacrificial order'],qid='q.ab',chain=['R. Yaakov bar Aha','Rav Asi'])
claim('c.forgive','27b:5','ואני מוחל להם על כל עונותיהם','God forgives all their transgressions.','God',['sacrificial recitation'],qid='q.ab',chain=['R. Yaakov bar Aha','Rav Asi'])
edge('e.ab','27b:5',None,'c.recite','q.ab','answer')
claim('c.guard','27b:6','אנשי משמר היו מתפללין על קרבן אחיהם שיתקבל ברצון','Guard members pray for favorable acceptance of their brethren’s sacrifice.','baraita')
claim('c.fast','27b:6',"ואנשי מעמד מתכנסין לבית הכנסת ויושבין ד' תעניות בשני בשבת בשלישי ברביעי ובחמישי",'Maamad members gather in synagogue and fast Monday through Thursday.','baraita')
for id,ref,q,p in [('sea','27b:6','בשני על יורדי הים','Monday for seafarers.'),('desert','27b:6','בשלישי על הולכי מדברות','Tuesday for desert travelers.'),('disease','27b:7','ברביעי על אסכרא שלא תיפול על התינוקות','Wednesday against askara striking children.'),('preg','27b:7','עוברות שלא יפילו','Thursday for pregnant women not to miscarry.'),('milk','27b:7','מיניקות שיניקו את בניהם','Thursday for nursing women to nurse their children.'),('fri','27b:7','ובערב שבת לא היו מתענין מפני כבוד השבת','They do not fast Friday because of Sabbath honor.'),('sat','27b:7','ק"ו בשבת עצמה','A fortiori they do not fast on Sabbath itself.')]:claim('c.'+id,ref,q,p,'baraita')
edge('e.sat','27b:7','ק"ו בשבת עצמה','c.fri','c.sat','support')
question('q.sun','27b:8','באחד בשבת מ"ט לא','Why do they not fast Sunday?')
claim('c.christ','27b:8',"אמר ר' יוחנן מפני הנוצרים",'Because of the Christians.','R. Yohanan',qid='q.sun')
claim('c.third','27b:8',"ר' שמואל בר נחמני אמר מפני שהוא שלישי ליצירה",'Because Sunday is third from creation.','R. Shmuel bar Nahmani',qid='q.sun')
claim('c.soulreason','27b:9','ריש לקיש אמר מפני נשמה יתירה','Because of the additional soul.','Resh Lakish',qid='q.sun')
claim('c.soul','27b:9',"נשמה יתירה ניתנה בו באדם בע\"ש במוצאי שבת נוטלין אותה ממנו",'An additional soul is given on Friday and removed after Sabbath.','Resh Lakish')
claim('c.soulverse','27b:9','שבת וינפש כיון ששבת וי אבדה נפש','The phrase shavat vayinafash is expounded as lament for the lost soul after Sabbath.','Resh Lakish')
for id,ref in [('christ','27b:8'),('third','27b:8'),('soulreason','27b:9')]:edge('e.'+id,ref,None,'c.'+id,'q.sun','answer')
edge('e.soul','27b:9',None,'c.soul','c.soulreason','support');edge('e.soulverse','27b:9',None,'c.soulverse','c.soul','support')
claim('c.tworeaders','27b:10','תנא בראשית בשנים יהי רקיע באחד','Creation is read by two, firmament by one.','tanna')
claim('c.minimum','27b:10',"הקורא בתורה אל יפחות מג' פסוקים",'A Torah reader must read at least three verses.','quoted mishnah')
question('q.five','27b:10',"אלא בראשית בשנים (מ\"ט) ה' פסוקי הויין (ותנן) הקורא בתורה אל יפחות מג' פסוקים",'How can five creation verses supply two readers each requiring three?')
claim('c.rav','27b:11','רב אמר דולג','Rav says repeat a verse.','Rav',qid='q.five')
claim('c.shmuel','27b:11','ושמואל אמר פוסק','Shmuel says divide a verse.','Shmuel',qid='q.five')
question('q.rav','27b:11','ורב דאמר דולג מ"ט לא אמר פוסק','Why does Rav not permit dividing?')
claim('c.nosplit','27b:11','קסבר כל פסוקא דלא פסקיה משה אנן לא פסקינן ליה','We do not divide a verse Moses did not divide.','Rav',qid='q.rav')
edge('e.rav','27b:11',None,'c.rav','q.five','answer');edge('e.shmuel','27b:11',None,'c.shmuel','q.five','answer');edge('e.nosplit','27b:11',None,'c.nosplit','q.rav','answer')
question('q.split','27b:12','ומי פסקינן','May verses be divided?')
claim('c.teacher','27b:12',"והאמר רבי חנינא קרא צער גדול היה לי אצל ר' חנינא הגדול ולא התיר לי לפסוק אלא לתינוקות של בית רבן הואיל ולהתלמד עשוין",'R. Hanina the reader reports that R. Hanina the Great allowed him division only for schoolchildren learning.','R. Hanina the Great',['schoolchildren learning'],chain=['R. Hanina the reader','R. Hanina the Great'])
rec('a.transmitter','attributions','27b:12',dict(surface='רבי חנינא קרא',role='transmitter',candidates=['R. Hanina the reader'],scope='c.teacher',transmission_chain=['R. Hanina the reader','R. Hanina the Great']),'רבי חנינא קרא',['c.teacher'])
claim('c.need','27b:12','ושמואל התם טעמא מאי משום דלא אפשר הכא נמי לא אפשר','Shmuel’s answer: the schoolchildren exception is due to impossibility, which also applies here.','Shmuel',['no possible alternative'],qid='q.split',status='anonymous defense of Shmuel')
edge('e.teacher','27b:12',None,'c.teacher','c.shmuel','objection');edge('e.need','27b:12',None,'c.need','q.split','answer');edge('e.needanalog','27b:12',None,'c.need','c.teacher','analogy')
question('q.repeat','27b:13','מ"ט לא אמר דולג','Why does Shmuel not repeat?')
claim('c.enter','27b:13','גזירה משום הנכנסין','Repeating is barred because of those entering.','Shmuel',qid='q.repeat')
claim('c.leave','27b:13','וגזירה משום היוצאין','Repeating is barred because of those leaving.','Shmuel',qid='q.repeat')
edge('e.enter','27b:13',None,'c.enter','q.repeat','answer');edge('e.leave','27b:13',None,'c.leave','q.repeat','answer')
for id,q,p,holder in [('six','פרשה של ששה פסוקים קורין אותה בשנים','A six-verse section is read by two.','baraita'),('five','ושל חמשה [ביחיד ואם]','A five-verse section is read by one; bracketed source wording retained.','baraita'),('adjacent',"הראשון קורא ג' השני קורא שנים מפרשה זו ואחד מפרשה אחרת",'If the first reads three, the second reads two here and one from another section.','baraita first opinion'),('three',"וי\"א ג' לפי שאין מתחילין בפרשה פחות משלשה פסוקין",'Others require three from the next section because a section is not begun with fewer than three verses.','יש אומרים')]:claim('c.bar.'+id,'27b:14',q,p,holder,conditions=['first reader has read three'] if id in ['adjacent','three'] else [])
question('q.both','27b:15','למ"ד דולג לידלוג ולמאן דאמר פוסק ליפסוק','Why not repeat according to one view or split according to the other?')
claim('c.room','28a:1','דאית ליה רווחא:','The baraita case differs because another section provides room.','anonymous',['another section available'],qid='q.both',mode='reconciled')
edge('e.room','28a:1',None,'c.room','q.both','answer');edge('e.bothrav','27b:15',None,'q.both','c.rav','objection');edge('e.bothsh','27b:15',None,'q.both','c.shmuel','objection')
question('q.schedule','28a:2','איבעיא להו היכי קאמר','Which punctuation/schedule does the mishnah intend?')
claim('c.schedule1','28a:2','בשחרית ובמוסף קורין אותה בספר ובמנחה קורין אותה על פה כקורין את שמע','Morning and musaf from a scroll; afternoon orally like Shema.','anonymous',mode='hypothetical',qid='q.schedule',status='first interpretive alternative supported by following baraita')
claim('c.schedule2','28a:2','בשחרית קורין אותה בספר ובמוסף ובמנחה קורין אותה על פה כקורין את שמע','Morning from scroll; musaf and afternoon orally like Shema.','anonymous',mode='hypothetical',qid='q.schedule',status='second alternative displaced by following baraita')
claim('c.morn','28a:3','בשחרית ובמוסף נכנסין לבית הכנסת וקורין כדרך שקורין כל השנה','Morning and musaf readings follow ordinary synagogue reading.','baraita')
claim('c.individual','28a:3','ובמנחה יחיד קורא אותה על פה','At afternoon an individual reads orally.','baraita first voice',mode='challenged',status='challenged by R. Yose')
question('q.yose','28a:3','וכי יחיד יכול לקרות דברי תורה על פה בצבור','Can one individual read Torah orally in public?','R. Yose')
claim('c.all','28a:3','אלא כולן נכנסין וקורין אותה על פה כקורין את שמע:','All enter and read orally like Shema.','R. Yose',qid='q.yose',status='R. Yose corrective reading')
edge('e.schedule','28a:3',None,'c.morn','c.schedule1','support');edge('e.yose','28a:3',None,'q.yose','c.individual','objection');edge('e.all','28a:3',None,'c.all','c.individual','correction')
question('q.difference','28a:4','מה הפרש בין זה לזה','What distinguishes the cases of suspended maamad?')
claim('c.torah','28a:4','הללו דברי תורה והללו דברי סופרים:','These are Torah matters and those scribal matters.','anonymous',qid='q.difference',status='deictic distinction; referent mapping remains explicitly cautious')
R[-4]['uncertainty']=['The abbreviated lemma does not explicitly name both referents; Mishnah 26a:9–10 supplies musaf/wood contrast and R. Akiva reversal. No claim here that all Hallel is Torah law.']
edge('e.difference','28a:4',None,'c.torah','q.difference','answer')
question('q.wood','28a:5','למה הוצרכו לומר זמן עצי כהנים והעם','Why specify the times of priests’ and people’s wood?','baraita')
claim('c.noWood','28a:5','כשעלו בני הגולה לא מצאו עצים בלשכה','Returnees found no wood in the chamber.','baraita narrative')
claim('c.donated','28a:5','ועמדו אלו והתנדבו משלהם','These donors volunteered their own wood.','baraita narrative')
claim('c.privilege','28a:6',"וכך התנו נביאים שביניהן שאפי' לשכה מלאה עצים יהיו אלו מתנדבין משלהן",'Prophets stipulated that these donors may give their own even when the wood chamber is full.','prophets among the returnees',['even when chamber is full'],qid='q.wood')
claim('c.verseWood','28a:6','והגורלות הפלנו על קרבן העצים הכהנים הלוים והעם להביא לבית אלהינו לבית אבותינו לעתים מזומנים שנה בשנה לבער על מזבח ה\' אלהינו ככתוב בתורה:','Nehemiah describes lots and fixed yearly times for the priests’, Levites’, and people’s wood offering.','Nehemiah quotation')
edge('e.privilege','28a:6',None,'c.privilege','q.wood','answer');edge('e.verseWood','28a:6',None,'c.verseWood','c.privilege','support');edge('e.origin','28a:5',None,'c.donated','q.wood','answer')
question('q.families','28a:7','מה היו בני גונבי עלי ובני קוצעי קציעות','Who were the pestle-stealers and fig-cutters?','baraita')
claim('c.banWood','28a:8','שלא יביאו עצים למערכה','The kingdom banned bringing altar wood.','baraita narrative')
claim('c.banFruit','28a:8','ושלא יביאו בכורים לירושלים','The kingdom banned bringing first fruits to Jerusalem.','baraita narrative')
claim('c.guards','28a:8','והושיבו פרוזדאות על הדרכים','The kingdom stationed road guards.','baraita narrative')
claim('c.jeroboam','28a:8','כדרך שהושיב ירבעם בן נבט שלא יעלו ישראל לרגל','The roadblocks are compared to Jeroboam’s obstruction of pilgrimage.','baraita narrative')
edge('e.jeroboam','28a:8',None,'c.jeroboam','c.guards','analogy')
question('q.action','28a:9','מה עשו כשרין (שבאותו הדור ויראי חטא)','What did the righteous of that generation do?','baraita narrator')
claim('c.cover','28a:9','הביאו סלי בכורים וחיפום בקציעות ונטלום ועלי על כתפיהן','They covered first-fruit baskets with dried figs and carried a pestle on their shoulders.','baraita narrative')
question('q.destination','28a:9','להיכן אתם הולכין','Where are you going?','road guards')
claim('c.pretext','28a:9','לעשות שני עיגולי דבילה במכתשת שלפנינו ובעלי שעל כתפינו','They said they were going to make two fig cakes with the mortar ahead and pestle on their shoulders.','righteous travelers',qid='q.destination',status='reported concealment pretext, not factual destination')
claim('c.arrived','28a:9','כיון שעברו מהן עיטרום בסלים והביאום לירושלים','After passing the guards they adorned the first fruits in baskets and brought them to Jerusalem.','baraita narrative',['after passing road guards'])
edge('e.pretext','28a:9',None,'c.pretext','q.destination','answer');edge('e.action','28a:9',None,'c.cover','q.action','answer');edge('e.families','28a:9',None,'c.cover','q.families','answer')
# Structural continuity is supported by the printed discourse, with context-only endpoints retained separately.
for a,b in [('27b:6','27b:7'),('27b:8','27b:9'),('27b:10','27b:11'),('27b:11','27b:12'),('27b:12','27b:13'),('27b:13','27b:14'),('27b:14','27b:15'),('27b:15','28a:1'),('28a:2','28a:3'),('28a:5','28a:6'),('28a:7','28a:8'),('28a:8','28a:9')]:edge('cont.'+a,a,None,'s.'+a,'s.'+b,'continuation')
zero={'questions':{'27b:6':'The baraita states prayer and Monday/Tuesday fasting purposes; no interrogative or problem is posed.','27b:7':'Wednesday/Thursday purposes and Sabbath exemption are assertions, not questions.','27b:9':'Resh Lakish answers the preceding Sunday question; the verse exposition does not ask a new question.','27b:14':'מיתיבי introduces a cited objection, not a separately worded inquiry until 27b:15.','28a:1':'The short clause supplies the reason answering 27b:15, without a new inquiry.','28a:6':'The prophetic condition and verse supply an answer to 28a:5; no new question.','28a:8':'Royal decrees and Jeroboam analogy are narrative assertions; the action question comes in 28a:9.'},'claims':{'28a:7':'The lemma and identity inquiry name families but assert no independent answer; narrative answer follows.'},'positions':{'28a:7':'No answer proposition is asserted here to support a holder/claim position; question voice retained.'},'edges':{'27b:7':'The a-fortiori relation is retained; no zero expected.','28a:7':'Continuation to narrative is retained; no zero expected.'}}
coverage=[]
for ref,title,bound,note in spec:
 sid,_=row(ref)
 for layer in J['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  rationale=note+' Omission reread: '+({'structure':'Every original character is owned once by the primary segment span; cross-segment discussion remains marked open.','utterances':'Named, anonymous, quoted and narrative voices were checked against each clause.','claims':'Assertions, conditions, narrative events and hypothetical/challenged status were checked clause by clause.','attributions':'Holder versus reporter and narrative speakers checked; no name-order assignment.','questions':'Explicit inquiries checked separately from answers and rhetorical claims.','positions':'Positions link actual claim IDs with local status; narrated action is not generalized to enduring doctrine.','edges':'Answers, objections, reasons and continuation endpoints checked; adjacency alone not treated as dispute.','reconciliation':'Source reread against all seven layers; bounded context and deictic uncertainty retained; no omitted independent clause identified in this initial pass.'}[layer])
  if not ids and layer!='reconciliation':rationale+=' Zero disposition: '+zero.get(layer,{}).get(ref,'This segment supplies the '+title.lower()+' material recorded in other layers; no additional '+layer+' relation or item is explicitly licensed locally. Cross-segment relations are anchored at their statement/answer, not duplicated by adjacency.')
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
P=dict(schema_version='2.0.0-production',tractate='Taanit',owner='independent-source-only-ta063',epoch=1,source_sha256=J['source']['sha256'],protocol_sha256=J['common_documents'][0]['sha256'],schema_sha256=J['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/ta063_source_reader',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
save('INITIAL_READING.json',P)
save('EXPOSURE_CONTEXT_LOG.json',dict(actual_start_utc='2026-12-06 18:47:42 UTC',blind=True,producer_exposure=False,allowed_documents=[str(NEUTRAL)]+[x['path'] for x in J['common_documents']]+[J['source']['path'],J['original_source_schema']['path'],J['native_validator']['path']],core_refs=J['core_refs'],fully_reviewed_context=['Taanit 27b:3','Taanit 27b:4']+['Taanit 28a:'+str(i) for i in range(10,13)]+['Taanit 26a:'+str(i) for i in range(6,14)],incidental_display=['Taanit 27b:1','Taanit 27b:2','Taanit 26a:3','Taanit 26a:4','Taanit 26a:5','Taanit 26a:14'],denominator=160,context_findings=['Abraham dialogue transmitted through R. Yaakov bar Aha / Rav Asi, not Rav.','28a:10 identifies the same people with sons of Salmai, then wood concealment narrative at 10–11 and moral verse at 12 close continuation. These are context-only, not core coverage.','26a:10 explicitly records R. Akiva retracting to Ben Azzai’s report of R. Yehoshua; no unqualified initial R. Akiva rule adopted.'],failures=[dict(type='display_encoding',detail='First Python print failed with cp1252 UnicodeEncodeError before Hebrew display; no source or output mutation. Rerun with PYTHONIOENCODING=utf-8 succeeded.')],limitations=['AI provisional source-only reading; no producer comparison, scholarly certification or publication.','Source-only exact-next20 cohort is not probability sample.']))
save('INITIAL_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={n:sha((OUT/n).read_bytes()) for n in ['INITIAL_READING.json','EXPOSURE_CONTEXT_LOG.json','build_reading.py']},core_segments=20,completed_cells=len(coverage),records=len(R)))
print(json.dumps(dict(records=len(R),cells=len(coverage),initial_sha256=sha((OUT/'INITIAL_READING.json').read_bytes()))))
