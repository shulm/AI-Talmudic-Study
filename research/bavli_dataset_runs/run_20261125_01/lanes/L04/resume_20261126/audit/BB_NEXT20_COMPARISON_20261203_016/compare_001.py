"""Frozen nonblind comparison. Semantic judgments below are manually authored, not inferred by matching.
Run with --verify-only to reproduce artifacts and native checks without writes.
"""
import json, hashlib, pathlib, sys, importlib.util, collections
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent
W=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126'
D=L/'bava_batra/detached_20261203_037'
R=O.parent
J=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def save(n,x):
 b=enc(x);p=O/n
 if '--verify-only' in sys.argv or p.exists():assert p.read_bytes()==b,n
 else:
  with p.open('xb') as f:f.write(b)
 return sha(b)
expected={D/'PROPOSAL_037.json':'10f1a0f2fd3dbd38391f81b00d66de78e0711cbcc33b95a5263a42eb17e3d1e3',D/'DETACHED_SNAPSHOT_037.json':'b7a5bae4df2967db233b7b470e10bf3a958dab556d34b51c62e51c79777bc5b1',D/'FREEZE_037.json':'87bed97fee561dca4d2ebaeedf0990341a4e129ff1f4d443c05421c5ae47a5d4',R/'INITIAL_READING.json':'d93b8552cadbb0eaf6910a8950b5eb54af9ce8352a9ba45b709f628ccaaa01f0',R/'EFFECTIVE_READING_V2.json':'e62cfd6700a214d95e78c878c83c07f9acbf9bb2da8b10c1498e69654165713a',R/'SELF_AUDIT_MANIFEST.json':'3a4e5d0380f91fa694f204b3565ca1435f0949840c5613457fc4a1aea58bcf5c',R/'FROZEN_MANIFEST.json':'5e7b87c543a55fa624631b0eb8d19943c4a5f086d9ba3bfe4a5766b68c03c0b0',L/'audit/BB_NEXT20_INTAKE395_20261203_013/MANIFEST.json':'e2d0fb198df2652c82648023c30020b38b6c76137687b04828f935edbeee6507'}
for p,h in expected.items():assert sha(p.read_bytes())==h,str(p)
for path,key in [(D/'FREEZE_037.json','files'),(R/'FROZEN_MANIFEST.json','artifacts'),(R/'SELF_AUDIT_MANIFEST.json','artifacts'),(L/'audit/BB_NEXT20_INTAKE395_20261203_013/MANIFEST.json','files')]:
 for n,h in read(path)[key].items():assert sha((path.parent/n).read_bytes())==h,n
A=read(D/'AUTHORIZATION_021.json');N=read(L/'audit/BB_NEXT20_CAPACITY_20261203_005/NEUTRAL_JOB_V2.json')
assert sha((D/'AUTHORIZATION_021.json').read_bytes())=='e1cb3a3dfe4afb5c1c4c35a8bd48b3188e6fc3380601be165096c34e03c573c9'
for x in N['common_documents']+[N['source'],N['original_source_schema'],N['native_validator']]:assert sha(pathlib.Path(x['path']).read_bytes())==x['sha256']
assert sha((L/'audit/BB_NEXT20_CAPACITY_20261203_005/NEUTRAL_JOB_V2.json').read_bytes())==A['neutral_job']['sha256']
P=read(D/'PROPOSAL_037.json');Q=read(R/'EFFECTIVE_READING_V2.json')
spec=importlib.util.spec_from_file_location('native_compare',W/'research/bavli_production_v1/runner.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
meta,S=m.load(J)
basepath=J/'snapshots'/f"{A['base_snapshot_sha256']}.json"
assert sha(basepath.read_bytes())==A['base_snapshot_sha256']
B=read(basepath);assert set(m.report(B,S)['completed_by_layer'].values())=={317}
C=m.validate_apply(B,P,S,meta);C['proposals']=B['proposals']+[sha(m.encoded(P))]
assert m.encoded(C)==(D/'DETACHED_SNAPSHOT_037.json').read_bytes()
RS=m.validate_apply(m.empty(),Q,S,{k:Q[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
core=A['core_coordinates']; byref={s['ref'].replace('Bava Batra ',''):s for s in S.values()}; coreids={c['id'] for c in core}
for c in core:assert all(S[c['id']][k]==v for k,v in c.items())
def ev(ref,q):
 s=byref[ref];assert s['text'].count(q)==1,(ref,q);a=s['text'].index(q)
 return dict(ref=s['ref'],segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
maps={side:{r['id']:r for r in x['records']} for side,x in [('producer',P),('reader',Q)]}
def typedcheck(x,allrows):
 ids={r['id']:r for r in allrows};assert len(ids)==len(allrows)
 for r in x['records']:
  assert set(r['links'])<=ids.keys()
  c=r['content'];l=r['layer']
  if l=='attributions':assert c['scope'] in r['links'] and ids[c['scope']]['layer'] in ['utterances','claims','questions']
  if l=='positions':assert c['claim_id'] in r['links'] and ids[c['claim_id']]['layer']=='claims';assert c['question_id'] is None or ids[c['question_id']]['layer']=='questions'
  if l=='edges':assert c['source_id'] in r['links'] and c['target_id'] in r['links']
  for e in r['evidence']:assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
 assert len(x['coverage'])==160 and {(c['segment_id'],c['layer']) for c in x['coverage']}=={(s,l) for s in coreids for l in m.LAYERS}
 for c in x['coverage']:
  wanted={r['id'] for r in x['records'] if (r['layer']==c['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
  assert set(c['record_ids'])==wanted
  assert c['rationale'].strip()
typedcheck(P,C['records']);typedcheck(Q,Q['records'])

# Human-readable judgments authored after reading all twenty original segments and continuation.
notes={
'13a:2':'Both retain the explicit question and opposing Rav Yehuda/Rav Nahman answers, with indivisibility condition. Neither confuses Rav Yehuda with Rav. Two answer edges are supported; no later enduring scholar preference inferred.',
'13a:3':'Both retain Rava as questioner and Rav Nahman as respondent, firstborn/ordinary heir, slave and unclean animal, and one/two-day allocation. Reader explicitly marks contextual allocation uncertainty. Composite versus atomic utterance is granularity.',
'13a:4':'Both preserve initial Beit Hillel rule as retracted, Beit Shammai objection, two marriage impossibilities, rhetorical question and procreation/Isaiah rationale. Producer splits verse from rationale, acceptable. Attribution and challenge endpoint defects are recorded below.',
'13a:5':'Both retain compulsion, half-value instrument and explicit retraction. Reader preserves narrator versus adopting school and adds adopted-holder position. Producer confuses these roles. No new interrogative: zero questions accepted.',
'13a:6':'Both retain opposite directions of the half-free asymmetry and its distinction from ordinary reciprocal buyout. No new question. Reader targets days directly; exact argumentative endpoint is too compressed and is qualified below.',
'13a:7':'Rental and personal-use branches, wealthy/poor brothers and inherited bath/press are retained. Reader separates case introduction; producer includes it in composite rental claim/evidence/conditions. This is not a missing narrative. Producer challenge source uses the wrong branch.',
'13b:1':'Both retain servants/bath and olives/press invitations and reverse asymmetry, with personal-use condition. Sentence depends on13a:7. Neither converts the case participants into named sages. Nested quoted voice merits explicit modeling qualification.',
'13b:2':'Both retain name-preserving division, valuation otherwise, proposed tannaitic response, lesser-share offer and Rabban Shimon ben Gamliel refusal. Support to Yehuda versus objection to Nahman are compatible functions, not opposite rulings. Reconstruction remains challenged.',
'13b:3':'Both retain hypothetical supplementation and hypothetical attribution as rejected, never maintained Rabban Shimon ben Gamliel buyout position. Producer separates what-case and reason questions; reader combines them. This is reasonable granularity, not missing source content.',
'13b:4':'Both restore literal baraita and distinguish inability to pay from declining gift. Producer separates Proverbs support; reader combines it. Repeated reason-question is anaphoric reprise, so zero newly extracted questions is defensible with this explicit rationale. Reader payment wording needs clarification.',
'13b:5':'Both preserve Abaye inference to Rav Yosef, cited Mishnah and Shmuel one/two-roll distinction and challenge. Neither invents Rav Yehuda-to-Shmuel transmission. Consent remains available through13b:6, preventing unsupported coercive ruling. Reader quoted-role precision is deficient.',
'13b:6':'Both retain Rav Shalman and consent qualification/answer, without making him oppose buyout generally. Producer adds an editorial correction relation to Abaye inference; reader challenged status plus answer conveys same restriction. No new question.',
'13b:7':'Both retain Ameimar local halakhic ruling, Rav Ashi question, literal not-heard formula and narrator disagreement gloss, brothers/skills and Rava case ruling. Reader combines narrative facts; producer adds standalone ולא question. No historical ignorance inferred. Rava qualification follows13b:8.',
'13b:8':'Both retain complementary needs and why one-each is not buyout, book analogy, parenthesized wording, repeated Shmuel occurrence and Rav Shalman consent. Producer separates parenthetical question; reader combines it. Repetition is not a new unique topic. Reader quoted authority role requires correction.',
'13b:9':'Both preserve three different named/collective binding rules. No new interrogative or explicit argumentative marker; zero questions/edges is defensible. A disagreement edge could be editorial but is not required to invent an explicit relation.',
'13b:10':'Both preserve Rabbi Yehuda report, Boethus owner, abbreviated approving authority, anonymous alternative and Rabbi/group approval. Alternative is neither correction nor retraction. Reader initial wrong correction edge removed in V2, retained in history. Producer distinction edge is not supersession; support edges are explicitly editorial. Producer role/chain issue remains.',
'13b:11':'Both retain four-line Torah and Prophets rules, three-line Twelve and bottom/top instruction. Producer broader structural span versus reader local closed unit is granularity. Reader zero-edge rationale overlooks explicit וכן relation; no question is present.',
'13b:12':'Both retain joining permission, beginning roller margin, end circumference margin and repeated bottom/top instruction. Reader zero edges versus producer contrast edge is modeling granularity: paired instructions contrast but no argument is forced. Continuation into14a:1 is preserved.',
'14a:1':'Both retain cutting permission, explicit meaning question and explanatory reformulation. Producer adds connection to preceding layout; reader structure continuation and paraphrase preserve it. No independent new prohibition inferred.',
'14a:2':'Both retain competing baraita, wrapping question and both hypothetical difficulties, targeting beginning/end correctly. Asserted versus challenged baraita status reflects quotation versus dialectical role, not retraction.14a:3 gives side-specific interpretation and14a:4 Torah-scroll alternative with supporting baraita/practice. Producer open-right and reader context graph prevent terminal-unresolved interpretation; context earns zero core credit.'}
findings=[]
def finding(fid,side,category,severity,refs,ids,readerids,quote,judgment,action,status='OPEN_REWORK'):
 findings.append(dict(id=fid,responsibility=side,category=category,severity=severity,refs=['Bava Batra '+r for r in refs],producer_ids=ids,reader_ids=readerids,evidence=[ev(r,q) for r,q in quote],judgment=judgment,proposed_action=action,resolution_state=status))
def family(names,suffixes):return ['bb.d037.'+n+'.'+s for n in names for s in suffixes if 'bb.d037.'+n+'.'+s in maps['producer']]
finding('P01','producer','inherited_speaker_scope','major',['13a:4','13a:5'],family(['maid','free','idle','world','verse','debt'],['u','a','p']),['bb_ind_cannot_slave_a','bb_ind_cannot_free_a','bb_ind_idle_q_a','bb_ind_procreation_a','bb_ind_half_debt_a'],[('13a:4','בית שמאי אומרים תקנתם את רבו את עצמו לא תקנתם לישא שפחה אינו יכול לישא בת חורין אינו יכול יבטל והלא לא נברא העולם אלא לפריה ורביה שנאמר (ישעיהו מה, יח) לא תהו בראה לשבת יצרה'),('13a:5','וכותבין שטר על חצי דמיו')],'Producer labels the continuing Beit Shammai argument anonymous in utterance/attribution/holder fields even while claim scope identifies it as their argument. The debt clause also continues their remedy. Typed attribution therefore loses known inherited speaker.','Revise affected utterances/attributions/positions with collective Beit Shammai scope, preserve embedded scripture as cited support, and include antecedent evidence across segment boundary.')
finding('P02','producer','narrator_holder_confusion','major',['13a:5'],family(['return'],['u','a','p'])+['bb.d037.force.p'],['bb_ind_bh_retract_a','bb_ind_bh_final_holder','bb_ind_bh_final'],[('13a:5','וחזרו ב"ה להורות כדברי ב"ש')],'Report of Beit Hillel retraction is narrated, not an utterance by Beit Hillel asserting that they retracted. Producer collective attribution and self-report position conflate narrator with holder; their adoption of remedy is only expressed indirectly through edge.','Use narrated event attribution and explicit adopted-holder relation/position for remedy, keeping original retracted view and retraction edge.')
finding('P03','producer','wrong_argument_source','major',['13a:4','13a:5','13a:6'],['bb.d037.half_challenge','bb.d037.hillel.c','bb.d037.days.c'],['bb_ind_challenge_days','bb_ind_slave_answer'],[('13a:4','מיתיבי מי שחציו עבד וחציו בן חורין עובד את רבו יום אחד ואת עצמו יום אחד דברי בית הלל'),('13a:5','אלא כופין את רבו ועושין אותו בן חורין'),('13a:6','שאני הכא דאגוד איכא גוד ליכא')],'The initial Beit Hillel alternating-days claim supports the analogous arrangement, not an objection to it. The objection arises from the eventual compelled emancipation/adopted rule in the quoted unit. Marking the edge editorial does not make its contradictory source correct.','Retarget objection to the operative quoted remedy or whole quoted challenge, preserving subsequent distinction and retraction.')
finding('P04','producer','wrong_argument_source','major',['13a:7','13b:1'],['bb.d037.rent_objection','bb.d037.rent.c','bb.d037.private.c'],['bb_ind_bath_challenge'],[('13a:7','עשאן לשכר השכר לאמצע עשאן לעצמו הרי עשיר אומר לעני'),('13b:1','קח לך עבדים וירחצו במרחץ קח לך זיתים ובא ועשה בבית הבד')],'Shared rental income does not challenge Yehuda buyout rule. The personal-use rich-brother refusal/poor-brother incapacity branch supplies the challenge. Producer edge attaches it to rental claim.','Retarget challenge to personal-use branch and continuation, retain poor-brother asymmetry answer.')
finding('P05','producer','reported_authority_vs_transmission','major',['13b:10'],['bb.d037.precedent.a','bb.d037.precedent.p'],['bb_ind_boethus_authority','bb_ind_boethus_transmitter'],[('13b:10','ואמר רבי יהודה מעשה בביתוס בן זונין שהיו לו שמנה נביאים מדובקין כאחד על פי ר"א בן עזריה')],'Producer claim correctly distinguishes reporter/owner/approver, but attribution only registers Yehuda and encodes approver in a transmission chain. על פי supports approving authority, not a reported teaching-transmission link from him to Yehuda. No typed approving-authority attribution exists.','Separate reporter and quoted approving authority, retain exact abbreviation and uncertainty of expansion; do not fabricate teaching transmission.')
finding('R01','reader','quoted_authority_role','moderate',['13b:5','13b:8'],['bb.d037.shone.a','bb.d037.shtwo.a','bb.d037.repeat.a','bb.d037.repeatcons.a'],['bb_ind_shmuel_one_a','bb_ind_shmuel_two_a','bb_ind_shmuel_repeat_a','bb_ind_consent_repeat_a'],[('13b:5','ואמר שמואל לא שנו אלא בכרך אחד אבל בשני כריכות חולקין'),('13b:8','הא תרגמא רב שלמן בשרצו')],'Reader generic speaker fields flatten cited Shmuel and recalled Shalman into current speakers. The repeated-interpretation utterance helps, but role remains inaccurate for the recalled intervention. Producer quoted_authority is better.','Use quoted_authority with anonymous recalling voice as appropriate; preserve two distinct occurrences.')
finding('R02','reader','overexplicit_compressed_argument_scope','moderate',['13a:4','13a:6'],['bb.d037.half_distinction'],['bb_ind_challenge_days','bb_ind_slave_answer'],[('13a:4','מיתיבי'),('13a:6','שאני הכא דאגוד איכא גוד ליכא')],'Reader projects Beit Shammai defect statement directly as source-explicit objection to Rav Nahman days, and distinction directly to days. Actual quoted challenge includes adopted compulsory remedy. Relation exists at passage level, but these exact atomic endpoints are interpretive compression.','Qualify endpoint reconstruction or attach full operative quoted challenge/compelled remedy. Do not treat reader edge as unquestioned gold.',status='OPEN_ENDPOINT_INTERPRETATION')
finding('R03','reader','edge_omission_zero_rationale','moderate',['13b:11'],['bb.d037.prophets_analogy'],[],[('13b:11','בין חומש לחומש של תורה ארבעה שיטין וכן בין כל נביא לנביא')],'Reader zero-edge rationale says no independent relation; וכן explicitly imports the four-line rule into Prophets. Claims preserve content, but required relation pass misses supported analogy/reference.','Add supported analogy/reference relation and revise zero-edge rationale; do not claim a missing legal rule.')
finding('R04','reader','paraphrase_payment_direction','minor',['13b:4'],['bb.d037.cash.c'],['bb_ind_no_money'],[('13b:4','אי בדמי לית לי דמי למיתן לך')],'Reader says recipient can refuse compensation, which can mean refusing to receive money; source means lacking money to pay for the extra share. Conditions help but proposition is ambiguous.','Clarify cannot pay the other partner for extra share; retain distinction from refusing gift.')
finding('S01','shared','nested_case_voice','moderate',['13a:7','13b:1'],family(['bath','olive'],['u','a']),['bb_ind_bath_servants_u','bb_ind_bath_servants_a','bb_ind_bath_olives_u','bb_ind_bath_olives_a'],[('13a:7','הרי עשיר אומר לעני'),('13b:1','קח לך עבדים וירחצו במרחץ קח לך זיתים ובא ועשה בבית הבד')],'Both correctly paraphrase permission but type quoted direct speech as anonymous without nested rich-brother case voice. This is a shared modeling omission, not an unidentified named sage. Anonymous legal narrator and unnamed identifiable case speaker are distinct.','Represent case-speaker role or explicitly composite/nested voice while retaining anonymous baraita legal authority.',status='OPEN_MODELING_SCOPE')
finding('S02','shared','surface_normalization','minor',['13b:9'],['bb.d037.ysep.a'],['bb_ind_rj_separate_a'],[('13b:9',"ר' יהודה אומר")],'Both surface fields expand literal ר\' יהודה to רבי יהודה. Candidates may normalize identity, but surface should preserve original spelling. Exact evidence still passes; this is field-level surface fidelity, not source corruption.','Keep literal surface and normalized candidate separate; audit same abbreviation pattern in affected attribution layer.')
finding('G01','neither','boundary_and_atomicity_granularity','none',[c['ref'].replace('Bava Batra ','') for c in core],['bb.d037.division','bb.d037.binding','bb.d037.layout'],['bb_ind_s_13a_2','bb_ind_s_13b_11','bb_ind_s_14a_2'],[('13b:11','ומסיים מלמטה ומתחיל מלמעלה'),('14a:2','ורמינהי תחלת ספר וסופו כדי לגול')],'Producer groups multi-segment primary units; reader partitions by segment with continuation edges. Both exact partitions preserve core boundaries. Reader includes context claims14a:3–4; producer keeps open tail plus explicit context note. Record totals349/371 are not accuracy or topic counts.','Preserve both segmentations; no change solely to equalize counts.',status='ACCEPT_REASONABLE_GRANULARITY')
finding('G02','neither','rhetorical_question_granularity','none',['13b:3','13b:7','13b:8'],['bb.d037.case.q','bb.d037.no.q','bb.d037.parenthetical.q'],['bb_ind_rsbg_q','bb_ind_rava_challenge','bb_ind_books_objection'],[('13b:3','היכי דמי אילימא כדתני מאי טעמא דרשב"ג'),('13b:7','ולא והא'),('13b:8','(וכי לא מצי למימר הכי)')],'Producer separates short rhetorical prompts; reader combines them with following objection. Evidence and discourse retain challenge content. Parenthetical status preserved, no text-critical resolution claimed.','Do not count as missing substantive claims merely because question totals differ.',status='ACCEPT_REASONABLE_GRANULARITY')

# Expand exact affected dependency scopes; all original records remain immutable.
def closure(side,seeds,reverse=False):
 rows=maps[side];seen=set(seeds);assert seen<=rows.keys()
 while True:
  nxt=set(seen)
  if reverse:
   nxt|={i for i,r in rows.items() if set(r['links'])&seen}
  else:
   for i in seen:nxt.update(rows[i]['links'])
  if nxt==seen:return sorted(seen)
  seen=nxt
for f in findings:
 f['original_records']={side:[maps[side][i] for i in f[key]] for side,key in [('producer','producer_ids'),('reader','reader_ids')]}
 f['dependency_scope']={side:dict(forward_ids=closure(side,f[key]),reverse_ids=closure(side,f[key],True)) for side,key in [('producer','producer_ids'),('reader','reader_ids')]}

# Explicit source-claim inventory correspondence. One-to-many is intentional and never called identity.
claimmap={
'ry_buyout':['yehuda'],'rn_no_buyout':['nahman'],'days':['days'],'bh_days':['hillel'],'bs_defect':['shammai'],'cannot_slave':['maid'],'cannot_free':['free'],'procreation':['world','verse'],'free_compel':['force'],'half_debt':['debt'],'bh_retract':['return'],'slave_dist':['asymmetry'],'bath_narr':['rent'],'bath_rent':['rent'],'bath_self':['private'],'bath_servants':['bath'],'bath_olives':['olive'],'bath_dist':['poverty'],'named_split':['name'],'price':['value'],'tannaim':['tannaitic'],'less_yes':['less'],'less_no':['gamliel'],'reconstruct_yes':['emend','supplement','less'],'reconstruct_no':['supplement_g'],'literal_restore':['literal'],'no_money':['cash'],'no_gift':['gift','hate'],'abaye_shmuel':['infer'],'sacred_mishna':['books'],'shmuel_one':['shone'],'shmuel_two':['shtwo'],'consent':['consent'],'ameimar':['amemar'],'not_heard':['heard'],'not_accept':['gloss'],'maids_narr':['inherit','skills'],'rava_maids':['rava'],'both_need':['need'],'one_each':['notbuy'],'shmuel_repeat':['repeat'],'consent_repeat':['repeatcons'],'rm_join':['meir'],'rj_separate':['ysep'],'sages_separate':['sages'],'boethus':['precedent'],'some_say':['variant'],'rabbi_case':['rebbi'],'torah_lines':['four'],'prophet_lines':['prophets'],'twelve_lines':['twelve'],'end_start':['bottom'],'join_baraita':['join'],'front':['start'],'back':['end'],'end_start_repeat':['finish'],'cut':['cut'],'cut_explain':['purpose'],'wrap_baraita':['contr'],'wrap_roller':['pole'],'wrap_circ':['circ']}
rc={r['id'] for r in Q['records'] if r['layer']=='claims' and any(e['segment_id'] in coreids for e in r['evidence'])}
assert {'bb_ind_'+k for k in claimmap}==rc and len(rc)==61
correspondence=[]
for k,vals in claimmap.items():
 rid='bb_ind_'+k;pids=['bb.d037.'+v+'.c' for v in vals]
 assert all(i in maps['producer'] for i in pids)
 correspondence.append(dict(reader_claim_id=rid,producer_claim_ids=pids,assessment='Source proposition represented; see attribution/edge/wording exceptions and segment matrix; not a semantic identity assertion.',evidence=maps['reader'][rid]['evidence'],finding_ids=[f['id'] for f in findings if rid in f['reader_ids'] or set(pids)&set(f['producer_ids'])]))

matrix=[]
for c in core:
 ref=c['ref'].replace('Bava Batra ','')
 for layer in m.LAYERS:
  pcs=next(x for x in P['coverage'] if x['segment_id']==c['id'] and x['layer']==layer);rcs=next(x for x in Q['coverage'] if x['segment_id']==c['id'] and x['layer']==layer)
  ids=set(pcs['record_ids'])|set(rcs['record_ids']);fs=[f['id'] for f in findings if c['ref'] in f['refs'] and (layer=='reconciliation' or any(maps[side][i]['layer']==layer for side,key in [('producer','producer_ids'),('reader','reader_ids')] for i in f[key]) or (f['id']=='R03' and layer=='edges'))]
  zero=None
  if not pcs['record_ids'] or not rcs['record_ids']:
   zero=('New question absent; repeated question phrase at13b:4 is anaphoric reprise of13b:3, not a newly posed question.' if layer=='questions' else 'Three juxtaposed positions do not force an explicit argumentative edge.' if ref=='13b:9' else 'Reader zero contradicted by explicit וכן; see R03.' if ref=='13b:11' else 'Paired beginning/end instructions support optional contrast edge; reader zero is reasonable granularity.')
  matrix.append(dict(ref=c['ref'],segment_id=c['id'],layer=layer,producer_cell=pcs,reader_cell=rcs,producer_record_ids=pcs['record_ids'],reader_record_ids=rcs['record_ids'],source_reread_note=notes[ref],zero_cell_assessment=zero,finding_ids=fs,assessment='REVIEWED_WITH_NAMED_EXCEPTIONS' if any(f not in ['G01','G02'] for f in fs) else 'REVIEWED_NO_ADDITIONAL_DEFECT_IDENTIFIED_NOT_CERTIFICATION'))
assert len(matrix)==160
inputs={str(p):sha(p.read_bytes()) for p in expected}
for p in [basepath,D/'AUTHORIZATION_021.json',D/'INHERITED_QUALIFICATIONS.json',D/'ATTEMPT_001_ERROR.txt',D/'ATTEMPT_002_ERROR.txt',W/'AGENT_HANDOFF.md',L/'audit/BB_NEXT20_CAPACITY_20261203_005/NEUTRAL_JOB_V2.json',R/'SOURCE_CLAIM_INVENTORY.json',R/'OMISSION_INVENTORY.json',R/'ERRATA_001.json',W/'research/bavli_production_v1/runner.py',W/'research/bavli_production_v1/schema.json',W/'research/bavli_production_v1/PROTOCOL.md']:
 if p.exists():inputs[str(p)]=sha(p.read_bytes())
for x in N['common_documents']+[N['source'],N['original_source_schema']]:inputs[x['path']]=x['sha256']
receipt=dict(mechanical_status='PASS',semantic_status='REWORK_TARGETED',producer_native_actual_base_reproduction=True,base_sha256=A['base_snapshot_sha256'],proposal_sha256=sha(m.encoded(P)),candidate_sha256=sha(m.encoded(C)),reader_effective_native_state_sha256=sha(m.encoded(RS)),checks=['Exact original source hash and coordinate manifests','Both original freeze members and reader additive self-audit members','Native validate_apply actual317-cell-per-pass base plus proposal reproduces candidate bytes','Native reader validate_apply from empty state','All quote Unicode half-open offsets','Typed scope/claim/edge links and forward dependencies','Bidirectional160-cell record/evidence coverage including zeros','Core primary partitions and open tails via native validator','Finding-specific forward/reverse dependency closures'],producer_records=len(P['records']),reader_records=len(Q['records']),core_segments=20,core_cells=160,reader_core_claim_denominator=61,reader_context_claims=6,producer_completed_each_pass=337,context_core_credit=0,admission=False,ml_eligible=False,task_eligible_counts=0)
comparison=dict(role='NONBLIND_DISTINCT_COMPARATOR',agent='/root/bb_capacity_comparator_20261203',status='REWORK_TARGETED',cohort='prospective_exact_next20_not_probability_sample',scope='Bava Batra13a:2–14a:2;20segments160cells',findings=findings,source_claim_correspondence=correspondence,claim_omission_result='All61 independently inventoried core propositions have represented counterparts at claim/content/evidence level; this does not erase typed attribution, edge, surface, or wording omissions. No recall percentage or whole-tractate estimate.',shared_error_search='Read original source against agreements, not only mismatches. S01 and S02 record shared modeling/surface defects; R03 shows reader itself can omit a relation. Rejected premises/retractions/versions preserved.',preserved_reader_initial_error=read(R/'ERRATA_001.json'),preserved_producer_prefreeze_errors=[(D/n).read_text() for n in ['ATTEMPT_001_ERROR.txt','ATTEMPT_002_ERROR.txt']],inherited_qualifications=read(D/'INHERITED_QUALIFICATIONS.json'),limitations=['AI nonblind comparison, not human scholarly certification.','No full-tractate review or probability-sample inference.','No producer or reader repairs performed.','Changed annotations require exact-version recheck; no qualification inherited.','Potential nested-voice and compressed-endpoint questions explicitly remain open rather than counted as confirmed semantic errors.','All8layers read for all20core segments; contextual14a:3–4 read without additional core credit.'],admission=False,promotion_authorized=False,ml_eligible=False)
exposure=dict(agent='/root/bb_capacity_comparator_20261203',role='NONBLIND',prior_capacity_probe='UTC-only2026-12-03 19:23:03 UTC; no files read',activation='Separate exact parent authorization after both freezes and source-only intake395; actual start acknowledged before first file read',producer_and_reader_exposed=True,fully_read_core=[c['ref'] for c in core],fully_read_context=['Bava Batra14a:3','Bava Batra14a:4'],context_evidence=[ev('14a:3',byref['14a:3']['text']),ev('14a:4',byref['14a:4']['text'])],not_claimed=['Independent blind reading by comparator','Human review','Original reader extra11a context review by comparator','Whole tractate semantic review'],writes_only=str(O),input_hashes=inputs)
files={}
for name,x in [('INITIAL_COMPARISON_001.json',comparison),('MATRIX_160_001.json',matrix),('RECEIPT_001.json',receipt),('EXPOSURE_001.json',exposure)]:files[name]=save(name,x)
files['compare_001.py']=sha(pathlib.Path(__file__).read_bytes())
manifest=dict(files=files,input_hashes=inputs,status='FROZEN_NONBLIND_INITIAL_COMPARISON_REWORK_TARGETED',verify_only_command='python -B -X utf8 "'+str(O/'compare_001.py')+'" --verify-only',mechanical_not_semantic_pass=True,admission=False,ml_eligible=False)
save('FROZEN_COMPARISON_MANIFEST_001.json',manifest)
print(json.dumps(dict(status=manifest['status'],files=files,mechanical='PASS',findings=len(findings),matrix_cells=len(matrix)),indent=2))
