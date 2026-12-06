"""Explicit comparator-authored assessment; --build creates bounded derived artifacts only."""
from pathlib import Path
import json,hashlib,sys,collections
O=Path(__file__).parent
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
L=ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126'
P=L/'nedarim/detached_20261203_071'
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20_20261203')
J=L/'audit/ND_NEXT20_READINESS_20261203_027/NEUTRAL_JOB.json'
def rd(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,x):
 b=enc(x);p=O/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
p=rd(P/'proposal_071b.json');r=rd(R/'STATE.final.json');scope=rd(R/'SOURCE_SCOPE.initial.json');j=rd(J)
ps={x['id']:x for x in p['records']};rs={x['id']:x for x in r['records'] if x['release_state']=='valid'}
core=scope['core'];byref={x['ref']:x for x in core};bysid={x['id']:x for x in core}
def pid(s):return 'nd.r071.'+s
def rid(s):return 'nd71.'+s
def evidence(ref,quote):
 s=byref['Nedarim '+ref];start=s['text'].index(quote)
 return dict(segment_id=s['id'],ref=s['ref'],quote=quote,start_char=start,end_char=start+len(quote))
F=[]
def finding(id,category,refs,layers,pp,rr,observation,repair,quotes):
 F.append(dict(id=id,category=category,refs=['Nedarim '+x for x in refs],layers=layers,producer_ids=[pid(x) for x in pp],reader_ids=[rid(x) for x in rr],observation=observation,required_repair=repair,evidence=[evidence(a,b) for a,b in quotes]))
finding('P1','producer_only',['64b:2','64b:3','65b:1'],['utterances','attributions','claims','reconciliation'],['fitabaye.u','ravawhy.u','hunafit.u','duplicate.u'],['07.claims.abayequoted','07.attributions.abayequoted','audit.08.claims.rava','audit.08.attributions.rava','audit.18.claims.huna','audit.18.claims.yohanan'],
 'Four embedded repeated named explanations are quoted inside producer anonymous atomic utterances. Their original substantive positions survive elsewhere and their words survive evidence, but quotation-scoped named roles at these occurrences are absent. Anonymous application must remain distinct from the embedded quoted authority.',
 'Add exact repeated-quotation utterances/attributions (or explicit composite subscopes) for Abaye, Rava, Rav Huna and Rabbi Yohanan; retain anonymous application/question records. Do not assign the whole anonymous statement to the named sage. Claims may be linked/repeated without inflating unique-topic counts; update affected coverage/reconciliation.',
 [('64b:2','לאביי דאמר אם כן אין נדרים ניתרין'),('64b:3','לרבא דאמר אם כן אין נדרים נשאלין לחכם'),('65b:1','לרב הונא דאמר נעשה כתולה נדרו בדבר'),('65b:1',"לר' יוחנן דאמר כבר מת וכבר עשה תשובה")])
finding('R1','reader_only',['64a:3','65a:5','65b:2'],['questions','utterances','attributions','edges','reconciliation'],['hownew.q','casesq.q','torahq.q','person.answer','father.answer','torahregret.answer'],['03.claims.scribe','03.claims.marry','16.claims.fatherdeath','16.claims.dog','19.claims.revenge','19.claims.permit'],
 'Reader questions coverage incorrectly says no explicit question found at two כיצד passages and the addressed counterfactual opening. Examples, Torah norms and regret survive, but typed questions and their answer links do not. This is not a missing underlying substantive example.',
 'Add the two כיצד question occurrences and the counterfactual opening question, anonymous/releaser voices, and exact example/regret answer links; supersede zero-question coverage and omission reread statements. Preserve conditions and do not invent comparable alternatives.',
 [('64a:3','כיצד'),('65a:5','כיצד'),('65b:2','ואומרין לו אילו היית יודע שאתה עובר')])
finding('R2','reader_only',['65a:5'],['utterances','claims','attributions','positions','edges','reconciliation'],['category.c','repeateddisagree.c','repeateddisagree.objection'],['16.claims.category','16.claims.disagree'],
 'Reader encodes the opening category and first sages disagreement only. The concluding הרי הן category and second ואין חכמים מודים לו occurrence have no semantic occurrence record; original evidence for existing records ends before the examples.',
 'Preserve the concluding category and repeated disagreement as distinct occurrences, with supported holder/scope and relation; do not count them as a new unique dispute.',
 [('65a:5','הרי הן כנולד ואינו כנולד ואין חכמים מודים לו')])
finding('R3','reader_only',['64b:4','65a:6'],['utterances','attributions','reconciliation'],['newlemma.u','newlemma.a','doglemma.u'],['09.questions.reason','17.questions.death'],
 'Reader lacks the opening repeated Mishnah lemma occurrences; its full primary structures preserve source bytes but do not encode these quoted utterance roles. Producer retains both lemmas explicitly.',
 'Add the quoted Eliezer lemma at64b4 and abbreviated dog-house lemma at65a6 with exact evidence, preserving quotation versus fresh speech. No requirement to fabricate new independent claims.',
 [('64b:4',"ועוד אמר רבי אליעזר פותחין בנולד כו'"),('65a:6',"קונם שאני נכנס לבית זה שהכלב וכו'")])
finding('R4','reader_only',['65a:2','65a:3'],['edges','reconciliation'],['released.rebelanswer','released.c'],['13.edges.story','13.claims.hare','13.questions.rebellion','14.claims.disclose'],
 'Reader answer edge targets the rebellion question from the claim that Zedekiah saw the king eating a hare. Discovery precedes the oath and is not the rebellion; oath release and disclosure in the next segment complete the answer. This is an incorrect edge source endpoint, despite correct individual narrative claims.',
 'Supersede the hare-as-answer edge; link the disclosure/release episode (or explicit multi-clause narrative answer unit) to the rebellion question with both source segments and cautious explicitness. Keep the hare event as narrative setup.',
 [('65a:2','מאי מרדותיה'),('65a:3','איתשיל אשבועתיה ואמר')])
finding('U1','unresolved',['65a:1','65b:1'],['attributions','positions'],['oathlex.a','abba.reporter','duplicate.a'],['12.attributions.oath','18.attributions.abba','18.attributions.qobjection'],
 'Reader carries Rav Nahman as holder of the oath lexical continuation whereas producer leaves that continuation anonymous. Reader also scopes Rabbi Abba directly to the final duplication question while an anonymous attribution on that same question acknowledges uncertain continuity. The local source explicitly introduces Nahman and Abba, but does not rename every subsequent clause.',
 'Retain explicit scope uncertainty: distinguish named introductory derivation/objection from possibly anonymous continuation. Do not resolve with name order or copy one reader label as settled fact. A future repair should bound Abba speaker scope to the introduced objection/quoted teaching while retaining uncertainty over the final formulation.',
 [('65a:1','דכתיב (שמות ב, כא) ויואל משה אין אלה אלא שבועה'),('65b:1','מתיב רבי אבא'),('65b:1','למה לי למתני תרי זימני נדר טעות')])
finding('U2','unresolved',['65a:6'],['questions'],['deathchallenge.c','huna.answer','yohanan.answer'],['17.questions.death','17.edges.huna','17.edges.yohanan'],
 'Producer treats מת נולד הוא as a declarative objection and reader treats it as an explicit rhetorical question. Both preserve the challenge and two replies. The reader expanded how-can-this-qualify wording is not literally interrogative in this printed clause.',
 'Retain both representations as a question-origin/representation uncertainty, not a source omission. If retaining a question record, clarify that interrogative formulation is reconstructed from an objection. No automatic enum migration.',
 [('65a:6','מת נולד הוא')])
finding('U3','unresolved',['64a:2','64b:6'],['edges'],['nonv.objection','four.support'],['audit.02.edges.consequence','11.edges.poverty'],
 'The אם כן consequence is directly present but its attachment as objection to a separately spoken proposal is interpretive because the clause speaker is unresolved. Likewise the adjacent baraita supports the childlessness comparison substantively, while the reader emphasizes poverty support; these relations need explicitness qualification rather than invented speaker resolution.',
 'Prefer editorial_reconstruction or explicit uncertainty where the graph isolates an inference not named by the source. Preserve the consequence, baraita and prooftexts. Do not treat the two support targets as mutually exclusive.',
 [('64a:2','אם כן אין נדרים'),('64b:6','ותניא ארבעה חשובין כמת')])
finding('G1','granularity',['64a:3','64a:4','64b:4','64b:6','65a:1','65a:3','65a:5','65b:1','65b:2','65b:3'],['claims','questions','positions','utterances','structure'],['person.c','regret.c','hasda.c','childless.c','nahman.c','released.c','summoned.c','father.c','animal.c','mistake.c','notchanged.c','torahq.q','excuse.q'],['03.claims.scribe','03.claims.marry','09.claims.death','09.claims.nolad','09.claims.infer','11.claims.rachel','12.claims.midian','12.claims.release','14.claims.release','14.claims.disclose','16.claims.fatherdeath','16.claims.repent','16.claims.dog','16.claims.snake','18.claims.mistake','18.claims.color','18.claims.height','19.claims.support','20.claims.share'],
 'Producer composite claims versus reader split cases/supports preserve the substantive alternatives, conditions, quotations and narrative events. Torah norms inside a producer question and the communal-share proposal inside another question are valid cross-layer counterparts to reader claims. Reader optional null position question links are not mandatory omissions. Five producer versus six reader primary structures are different grouping conventions with exact partitions.',
 'No forced atomization, added alternatives, bulk relabeling, or numerical record-count equality. Preserve exceptions P1/R1-R4 separately. Named practical conclusions are not inferred from local assertion labels.',
 [('64a:3','ונעשה סופר או שהיה משיא את בנו'),('65a:3','איתשיל אשבועתיה ואמר'),('65b:1','אלא שהנדר טעות'),('65b:2','שהוא עני ואין אתה יכול לפרנסו')])
# Each entry is an explicit semantic counterpart judgment, not a lexical overlap heuristic.
MAP={
'elhon.c':['01.claims.allow'],'sahon.c':['01.claims.forbid'],'zadok.c':['02.claims.divine'],'nonv.c':['02.claims.novows'],'exception.c':['02.claims.concede'],
'elnew.c':['03.claims.allow'],'sanew.c':['03.claims.forbid'],'person.c':['03.claims.scribe','03.claims.marry'],'regret.c':['03.claims.scribe','03.claims.marry'],
'synagogue.c':['04.claims.house'],'synregret.c':['04.claims.house'],'elpermit.c':['04.claims.allow'],'saprohibit.c':['04.claims.forbid'],
'abaye.c':['05.claims.abaye'],'rava.c':['06.claims.rava'],'citedexception.c':['07.claims.cite'],'fitabaye.c':['07.claims.bold','07.claims.abayequoted'],
'localanswer.c':['08.claims.answer'],'hasda.c':['09.claims.death','09.claims.nolad','09.claims.infer'],'identify.c':['10.claims.identity'],'poverty.c':['10.claims.poor'],
'childless.c':['11.claims.childless','11.claims.rachel'],'four.c':['11.claims.four'],'poorproof.c':['11.claims.poor'],'leperproof.c':['11.claims.leper'],'blindproof.c':['11.claims.blind'],'childproof.c':['11.claims.child'],
'presence.c':['12.claims.presence'],'nahman.c':['12.claims.midian','12.claims.release'],'oathlex.c':['12.claims.oath'],
'rebellion.c':['13.claims.verse'],'rabbit.c':['13.claims.hare'],'demand.c':['13.claims.secrecy'],'sworn.c':['13.claims.swore'],
'troubled.c':['14.claims.distress'],'released.c':['14.claims.release','14.claims.disclose'],'summoned.c':['14.claims.hear','14.claims.summon'],'releasedreply.c':['14.claims.answer'],
'yes.c':['15.claims.yes'],'presentreply.c':['15.claims.presence'],'silence.c':['15.claims.elders'],'cushions.c':['15.claims.cushions'],
'meirqnew.c':['16.claims.category'],'sagesdisagree.c':['16.claims.disagree'],'father.c':['16.claims.fatherdeath','16.claims.repent'],'animal.c':['16.claims.dog','16.claims.snake'],
'category.c':[],'repeateddisagree.c':[],'deathchallenge.c':['17.questions.death'],'huna.c':['17.claims.huna'],'yohanan.c':['17.claims.yohanan'],
'mistake.c':['18.claims.mistake','18.claims.color','18.claims.height'],'notchanged.c':['18.claims.mistake','18.claims.color','18.claims.height'],'hunafit.c':['18.claims.hunaok','audit.18.claims.huna'],'difficulty.c':['18.claims.difficulty'],
'torah.c':['19.claims.opening'],'torahregret.c':['19.claims.permit','audit.19.utterances.regret'],'torahpermit.c':['19.claims.permit'],'firstneed.c':['20.claims.answer'],
'ravawhy.q':['audit.08.claims.rava'],'duplicate.q':['audit.18.claims.yohanan'],'torahq.q':['19.claims.revenge','19.claims.grudge','19.claims.hatred','19.claims.love','19.claims.support'],'excuse.q':['20.claims.share']}
NOTES=[
'Opposing parental-honor permissions explicitly named; no question; exception in next segment limits general prohibition.',
'Tzadok analogy, ambiguous אם כן voice, and parental concession retained; no inferred speaker resolution.',
'Scribe/marriage alternatives and counterfactual regret retained; reader lacks כיצד question (R1).',
'House-to-synagogue example and repeated named positions retained; answers preceding כיצד; split regret is granularity.',
'Explicit מאי, Abaye proper-release explanation, and Rava answer next segment; no psychological mechanism added.',
'Rava is distinct from Rav; named alternate explanation answers prior question, without new local question.',
'Repeated parental concession, embedded Abaye quotation and anonymous audacity application; quotation-scoped role gap P1.',
'Embedded Rava quotation, objection and limited exception answer; no retraction; quotation-scoped role gap P1.',
'Repeated Eliezer lemma (R3), reason question, death premise, verse and inference read with sages challenge next segment.',
'Sages reason and death challenge; Yohanan transmits Shimon ben Yohai, Dathan/Abiram and Resh Lakish poverty reading. No name-order inference.',
'Named childlessness comparison distinct from anonymous fourfold baraita; all four prooftexts and repeated Rachel occurrence retained.',
'Presence rule (not consent), source question, Moses/Midian interpretation and oath lexical chain; continuation attribution U1.',
'Scripture introduction, rebellion question, hare discovery, secrecy demand and sworn oath; discovery edge alone fails R4.',
'Distress, release, disclosure, mockery report, summons, accusation and unnamed release response preserved; answer completes previous segment.',
'Bracketed release question, yes, presence alternative and answer, unanswered rebuke, silence verse and cushions interpretation; no invented verbal answer.',
'Meir category, first disagreement, father-death/repentance and dog/snake cases preserved; concluding repetition absent reader R2 and כיצד absent R1.',
'Abbreviated lemma R3; death objection U2; Huna contingency versus Yohanan preexisting-state interpretation. Later difficulty is retained.',
'Abba introduces mistaken-vow teaching with three alternatives and explicit denial of later change; Huna distinction, Yohanan repetition objection and קשיא. No rejection/retraction invented.',
'Five Torah norms, poverty/inability-to-support condition, counterfactual regret and permission retained; reader question omission R1. No unconditional permission.',
'Full Rav Huna bar Rav Ketina patronymic; proposed communal-share excuse and unnamed collector reply; next Mishnah at65b4 closes scope.'
]
def build():
 # Freeze exact external inputs, including initial mistakes and additive repairs.
 pins={str(P/'FREEZE_071.json'):'16af5b7dab90048f7e1455602346630c2fd63c7a95b01e2885e44212a0171fea',str(P/'proposal_071b.json'):'184da9afec88fab383f4d12768b07b132ca3809c9b1d176c5812ab1f723f3c47',str(R/'FINAL_RECEIPT.json'):'2a97becd73f1cf03b60adf1bcc7c251756aa885d08eb444966a914ec63f64b6a',str(J):'60afe16dca685981309a8369b28faf576483270ceb3879f543318f4506c2bdde'}
 for directory,receipt in [(P,'FREEZE_071.json'),(R,'FINAL_RECEIPT.json'),(R,'FREEZE.initial.json')]:
  for n,h in rd(directory/receipt)['files'].items():pins[str(directory/n)]=h
 for x in [j['source'],j['original_source_schema'],j['native_validator']]+j['common_documents']:pins[x['path']]=x['sha256']
 for n in ['ND121_LOCAL_REVIEW_RESTRICTIONS.json','ND121_ENGINEERING_POLICY/ANSWER_SET_STATUS_001.json','ND121_ENGINEERING_POLICY/ANSWER_SET_STATUS_ND121_002.json']:pins[str(L/'audit'/n)]=sha(L/'audit'/n)
 assert all(sha(Path(n))==h for n,h in pins.items())
 put('INPUT_PINS.json',pins)
 for f in F:
  f['producer_records']=[ps[n] for n in f['producer_ids']];f['reader_records']=[rs[n] for n in f['reader_ids']]
 put('FINDINGS.json',dict(exact_version='ND071-proposal071b-vs-initial-plus-additive',findings=F,counts=dict(collections.Counter(x['category'] for x in F)),shared=[],shared_assessment='No confirmed shared defect identified in this exact20 comparison; not a claim of exhaustive scholarly accuracy.',canonical_changes=False,admission=False,ml_eligible=False))
 mappings=[]
 for a,bb in MAP.items():
  pa=ps[pid(a)];rb=[rs[rid(b)] for b in bb]
  refs={bysid[e['segment_id']]['ref'] for e in pa['evidence']}
  ff=[f['id'] for f in F if refs.intersection(f['refs']) and (pa['id'] in f['producer_ids'] or any(x['id'] in f['reader_ids'] for x in rb))]
  mappings.append(dict(producer_id=pa['id'],reader_ids=[x['id'] for x in rb],producer_record=pa,reader_records=rb,judgment='missing reader repeated occurrence' if not rb else 'substantive counterpart; exact role/occurrence findings remain controlling',finding_ids=ff))
 assert {x['id'] for x in ps.values() if x['layer']=='claims'} <= {x['producer_id'] for x in mappings}
 assert {x['id'] for x in rs.values() if x['layer']=='claims'} <= {y for x in mappings for y in x['reader_ids']}
 reverse=[dict(reader_id=x['id'],producer_ids=[m['producer_id'] for m in mappings if x['id'] in m['reader_ids']]) for x in rs.values() if x['layer']=='claims']
 put('CLAIM_MAPPING.json',dict(method='Explicit source-read semantic mapping, including cross-layer counterparts; no lexical matching establishes agreement.',forward=mappings,reverse=reverse,producer_claims=sum(x['layer']=='claims' for x in ps.values()),reader_claims=len(reverse)))
 cells=[]
 for i,s in enumerate(core):
  for layer in j['required_layers']:
   pc=next(c for c in p['coverage'] if c['segment_id']==s['id'] and c['layer']==layer)
   rc=next(c for c in r['coverage'] if c['segment_id']==s['id'] and c['layer']==layer)
   ff=[f for f in F if s['ref'] in f['refs'] and layer in f['layers']]
   cells.append(dict(ref=s['ref'],segment_id=s['id'],layer=layer,producer_cell=pc,reader_cell=rc,producer_records=[ps[x] for x in pc['record_ids']],reader_records=[rs[x] for x in rc['record_ids']],source_based_assessment=NOTES[i],finding_ids=[f['id'] for f in ff],classifications=sorted(set(f['category'] for f in ff)) or ['shared_supported_content'],zero_rationale_checked=True,bidirectional_review=True))
 assert len(cells)==160
 put('CELL_MATRIX.json',cells)
 source=rd(Path(j['source']['path']))
 for s in core:assert s['text']==source['text'][s['source_index'][0]][s['source_index'][1]]
 put('SOURCE_BOUNDARIES.json',dict(core=core,fully_reviewed_context=[dict(ref='Nedarim 63b:9',text=source['text'][125][8],reason='Explicit chapter close before64a1 Mishnah'),dict(ref='Nedarim 65b:4',text=source['text'][129][3],reason='Fresh ketubah Mishnah after resolved charity answer')],context_credit=0,denominator=20,layer_cells=160,producer_structures=[x for x in ps.values() if x['layer']=='structure'],reader_structures=[x for x in rs.values() if x['layer']=='structure'],assessment='Both partitions close source-resolved units. Different first-unit grouping is granularity. קשיא is a terminal unresolved outcome at65b1, not an unprocessed continuation. No source beyond listed context reviewed by comparator.'))
 questions=[]
 for side,rows in [('producer',ps),('reader',rs)]:
  for x in rows.values():
   if x['layer']=='questions':
    edges=[v for v in rows.values() if v['layer']=='edges' and v['content']['target_id']==x['id']]
    questions.append(dict(side=side,question=x,incoming_relations=edges,assessment='none is represented-inventory status, not source-answer absence; partial is not complete/comparable or choice-QA eligibility; R1/R4/U2 remain controlling'))
 put('QUESTION_STATUS_AUDIT.json',dict(questions=questions,bulk_relabel=False,none_negative_source_claim=False,inherited_ND121_restrictions_preserved=True))
 put('SEMANTIC_REVIEW.json',dict(status='COMPARISON_COMPLETE_REPAIRS_REQUIRED_NOT_ADMISSION',notes=[dict(ref=s['ref'],assessment=NOTES[i]) for i,s in enumerate(core)],initial_mistakes_preserved=True,reader_errata_not_erased=True,source_claims_distinct_from_inferences=True,no_human_certification=True,context_credit=0,ml_eligible=False))
if __name__=='__main__':
 assert sys.argv[1:]==['--build'];build();print('Derived comparison artifacts built; no source or canonical writes.')
