from pathlib import Path
import sys,datetime,collections
R=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(R/'research/bavli_production_v1'));import runner as r
O=Path(__file__).resolve().parent;P=O.parent;J=P.parent/'bavli_bekhorot';j,ss=r.load(J);base=r.current(J);assert r.sha(r.encoded(base))=='7c1177a70785e137fc37f6d0ebaf407ec725642247ba1c8369202858ebffeb64'
by={s['ref'].split(' ')[1]:s for s in ss.values()};core=list(ss.values())[561:581];pre='beh.n024.20261203.';records=[];notes={}
def ev(ref):
 s=by[ref];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,layer,refs,content,links=[],unc=[],origin='source_paraphrase'):
 if isinstance(refs,str):refs=[refs]
 records.append(dict(id=pre+k,layer=layer,evidence=[ev(v) for v in refs],content=content,origin=origin,uncertainty=unc,links=[x if x.startswith('beh.') else pre+x for x in links]));return k
def cl(k,ref,text,holder='Anonymous Gemara',mode='asserted',cond=[],status=None,unc=[]):
 add(k,'claims',ref,dict(proposition=text,conditions=cond,scope='Bekhorot '+ref+' local argument; not final practical ruling',assertion_mode=mode),unc=unc)
 add(k+'.p','positions',ref,dict(holder_candidates=[holder],claim_id=pre+k,question_id=None,conditions=cond,local_status=status or (mode+' locally; continuations and alternatives retained')),links=[k],unc=unc)
def q(k,ref,text,cond=[]):add(k,'questions',ref,dict(formulation=text,question_origin='explicit',conditions=cond,answer_set_status='partial'))
def edge(k,ref,a,b,rel,explicit='source_explicit'):
 a=a if a.startswith('beh.') else pre+a;b=b if b.startswith('beh.') else pre+b
 add(k,'edges',ref,dict(source_id=a,target_id=b,relation=rel,explicitness=explicit),links=[a,b])
def attr(k,ref,surface,role,candidates,scope,chain=[],unc=[],origin='source_paraphrase'):add(k,'attributions',ref,dict(surface=surface,role=role,candidates=candidates,scope=scope,transmission_chain=chain),unc=unc,origin=origin)
# Exact primary coverage partitions; separate fragments preserve open boundaries.
for k,refs,title,boundary in [
 ('s1',['16a:'+str(n) for n in range(9,15)],'Continuation of Abaye distinction and scriptural derivations of death','open_left'),
 ('s2',['16a:15','16b:1'],'Mishnah: iron-flock arrangement, generations and substitution','closed'),
 ('s3',['16b:2'],'Mishnah: species resemblance and partial identifying signs','closed'),
 ('s4',['16b:'+str(n) for n in range(3,9)],'Ownership inference, interest objection, Abaye proposal and Rava replacement','closed'),
 ('s5',['16b:'+str(n) for n in range(9,14)],'Rav Huna and Rav Yehuda on descendant generations; objections continue17a','open_right')]:add(k,'structure',refs,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
voices={
 '16a:9':('Continuation of Abaye reply from16a8','Analogy distinguishes sacred-offering substitutes from firstborn/tithe substitutes'),
 '16a:10':('Anonymous Gemara quoting baraita in support of Rav Nahman','Proof, objection and alternative verse allocation'),
 '16a:11':('Anonymous baraita and anonymous Gemara','Supporting citation, tradition objection and proposed reassignment'),
 '16a:12':('Anonymous Gemara','Objection to reassignment to guilt-offering substitute'),
 '16a:13':('Anonymous Gemara','Return to original derivation; complementary functions of verse and tradition'),
 '16a:14':('Anonymous alternative explanation','Alternative analogy between two verse categories'),
 '16a:15':('Anonymous Mishnah','Case heading whose predicate continues16b1'),
 '16b:1':('Anonymous Mishnah and Rabban Shimon ben Gamliel','Generation rules, replacement case and explicit dissent'),
 '16b:2':('Anonymous Mishnah','Species mismatch exemptions and partial-sign exception'),
 '16b:3':('Anonymous Gemara','Questioning inference from Mishnah'),
 '16b:4':('Anonymous Gemara quoting teaching','Interest-law objection and opposite ownership inference'),
 '16b:5':('Abaye','Proposed risk-allocation reconciliation, subsequently challenged'),
 '16b:6':('Rava addressing Abaye','Terminology and unqualified-distinction objections'),
 '16b:7':('Continuation of Rava objection, introduced by another furthermore','Challenge from structure of the cited teaching'),
 '16b:8':('Rava; explanatory continuation not separately voice-marked','Replacement explanation via creditor seizure interest'),
 '16b:9':('Quoted Mishnah, Rav Huna and Rav Yehuda','Different statements about descendant-generation exemption'),
 '16b:10':('Anonymous Gemara','Mishnah inference presented as refutation of Rav Yehuda'),
 '16b:11':('Anonymous reconstruction of Rav Yehuda reply','Reject exclusive inference; replacement case also exempt'),
 '16b:12':('Continuation of reconstructed Rav Yehuda reply','Creditor seizure explanation and generation cutoff'),
 '16b:13':('Anonymous Gemara quoting Rabban Shimon ben Gamliel','Begins comparison of fit to Rav Yehuda versus Rav Huna; continues17a1')}
for ref,(voice,role) in voices.items():add('u'+ref.replace(':','_'),'utterances',ref,dict(textual_voice=voice,discourse_role=role,composition='composite'))
cl('a9name','16a:9','This substitute retains the category name of its source: substitute of sacred offerings.','Abaye (continuation from16a8)')
cl('a9redeem','16a:9','As sacred offerings can be eaten only through redemption, their substitutes likewise require redemption before eating.','Abaye (continuation from16a8)')
cl('a9weak','16a:9','This substitute lacks sufficient sanctity to transfer to redemption money.','Abaye (continuation from16a8)')
attr('at9','16a:9','וזה','speaker',['Abaye'],'Continuation of explicitly named reply at16a8; name absent from this segment',unc=['Speaker carried across segment boundary from16a8, not newly named here.'],origin='editorial_inference')
edge('e9cont','16a:9','s1','beh.next20.20261202r2.s4','continuation','editorial_reconstruction')
# Existing claim IDs for cross-boundary links are resolved before validation below.
q('qa10','16a:10','What scriptural source establishes that a substitute of disqualified consecrated animals dies?')
cl('a10death','16a:10','A baraita derives death of the substitute of disqualified consecrated animals from the phrase concerning those that chew the cud: impure.','Anonymous supporting baraita')
cl('a10need','16a:10','The cited phrase appears needed for the five sin-offerings that die.',mode='challenged')
cl('a10other','16a:10','The five sin-offerings are derived from the separate phrase concerning those that divide the hoof: impure.')
attr('at10','16a:10','רב נחמן','quoted_authority',['Rav Nahman'],'Baraita said to support Rav Nahman; earlier report through Rabbah bar Avuha remains a distinct transmission')
edge('e10ans','16a:10','a10death','qa10','answer');edge('e10obj','16a:10','a10need','a10death','objection');edge('e10other','16a:10','a10other','a10need','answer')
q('qa11','16a:11','What verse establishes that the five sin-offerings die?')
cl('a11verse','16a:11','A baraita derives death of the five sin-offerings from the phrase concerning those that divide the hoof: impure.','Anonymous baraita')
cl('a11trad','16a:11','Death of the five sin-offerings is already a received halakhic tradition.',mode='challenged')
cl('a11guilt','16a:11','The verse is provisionally reassigned to a substitute of a guilt-offering.',mode='hypothetical',status='Proposed reassignment challenged at16a12 and replaced at16a13')
edge('e11answer','16a:11','a11verse','qa11','answer');edge('e11support','16a:11','a11verse','a10other','support');edge('e11obj','16a:11','a11trad','a11verse','objection');edge('e11reassign','16a:11','a11guilt','a11trad','answer')
cl('a12trad','16a:12','The rule for a guilt-offering substitute is also received tradition: in a corresponding case where a sin-offering dies, a guilt-offering grazes.',mode='challenged',cond=['Corresponding sin-offering case carries death'])
edge('e12obj','16a:12','a12trad','a11guilt','objection')
cl('a13return','16a:13','The verse concerns the five sin-offerings after all; both verse and tradition are needed.',mode='reconciled')
cl('a13verseonly','16a:13','With the verse alone one might have understood grazing rather than death.',mode='hypothetical')
cl('a13death','16a:13','The received tradition establishes death rather than grazing.')
cl('a13tradonly','16a:13','With tradition alone one might think improper eating of one of the five entails prohibition but no negative commandment.',mode='hypothetical',cond=['One transgresses and eats one of the five sin-offerings'])
cl('a13lav','16a:13','The verse establishes a negative commandment for such eating.',cond=['Eating one of the five sin-offerings'])
for k,a,b,rel in [('return','a13return','a11guilt','correction'),('death','a13death','a13verseonly','correction'),('lav','a13lav','a13tradonly','correction'),('need1','a13death','a13return','support'),('need2','a13lav','a13return','support')]:edge('e13'+k,'16a:13',a,b,rel)
cl('a14analogy','16a:14','Alternatively the verse compares the category derived from cud-chewers with the category derived from divided-hoof animals: as the latter entails death, so does the former.',status='Alternative explanation, not cancellation of preceding explanation',unc=['Names of the two derived categories are supplied by16a10–13 context, not repeated here.'])
edge('e14alt','16a:14','a14analogy','a13return','distinction');edge('e14support','16a:14','a14analogy','a10death','support')
cl('a15case','16a:15','The Mishnah introduces a recipient of a fixed-value iron-flock arrangement from a gentile.','Anonymous Mishnah',cond=['Fixed-value flock received from a gentile'],status='Case heading only; exemption predicates continue16b1')
for k,text,cond in [
 ('b1child','The offspring are exempt from firstborn obligation.',['Iron flock received from gentile; initial offspring generation']),
 ('b1grand','Offspring of those offspring are liable.',['Default Mishnah rule, before replacement case']),
 ('b1replace','When offspring are placed in their mothers stead, offspring of offspring are exempt.',['Offspring substituted for original mothers']),
 ('b1great','In the replacement case, offspring of offspring of offspring are liable.',['Offspring substituted for original mothers'])]:cl(k,'16b:1',text,'Anonymous Mishnah',cond=cond,status='Mishnah wording; generation application disputed by Rav Huna/Rav Yehuda below')
cl('b1rsg','16b:1','Rabban Shimon ben Gamliel exempts even up to ten generations because liability remains to the gentile.','Rabban Shimon ben Gamliel',cond=['Gentile retains the stated liability interest'],unc=['Application of this dissent to general generations versus replacement case is disputed in17a1 context.'])
attr('atb1','16b:1','רשב"ג','position_holder',['Rabban Shimon ben Gamliel'],'Exemption even through ten generations and its stated reason')
edge('eb1cont','16b:1','b1child','a15case','qualification');edge('eb1gen','16b:1','b1grand','b1child','distinction');edge('eb1replace','16b:1','b1replace','b1grand','qualification');edge('eb1great','16b:1','b1great','b1replace','distinction');edge('eb1rsg','16b:1','b1rsg','b1great','objection')
cl('b2ewe','16b:2','A ewe giving birth to goat-like young is exempt from firstborn obligation.','Anonymous Mishnah',cond=['Ewe produces goat-like young'])
cl('b2goat','16b:2','A goat giving birth to sheep-like young is exempt from firstborn obligation.','Anonymous Mishnah',cond=['Goat produces sheep-like young'])
cl('b2sign','16b:2','If it has some identifying signs of the relevant species, it is liable.','Anonymous Mishnah',cond=['Some relevant species signs are present'],unc=['Exact threshold and classification require later discussion; no biological inference beyond source.'])
edge('eb2e','16b:2','b2sign','b2ewe','qualification');edge('eb2g','16b:2','b2sign','b2goat','qualification')
q('qb3','16b:3','Does this imply that while the owner has not received the money, the flock remains in the owner jurisdiction?')
cl('b3infer','16b:3','The exemption appears to imply that before the owner receives payment the animals remain in the owner jurisdiction.',mode='queried',cond=['Owner has not received payment'])
edge('eb3','16b:3','b3infer','b1child','quotation','editorial_reconstruction')
cl('b4rule','16b:4','One may not accept an iron-flock arrangement from an Israelite because it constitutes interest.','Anonymous cited teaching',cond=['Lender/owner is Israelite'])
cl('b4infer','16b:4','The interest prohibition implies that the flock stands in the recipient jurisdiction.',mode='challenged')
q('qb4','16b:4','How can the ownership inference from firstborn exemption stand against the interest teaching implying recipient ownership?')
edge('eb4infer','16b:4','b4rule','b4infer','support');edge('eb4obj','16b:4','b4infer','b3infer','objection')
cl('b5dist','16b:5','Abaye proposes that one case involves acceptance of accident and depreciation risk and the other does not.','Abaye',mode='hypothetical',status='Proposed reconciliation challenged by Rava at16b6–7 and replaced16b8',unc=['Compressed הא/הא wording does not explicitly name case allocation or risk-bearing party; intended allocation is not fixed here beyond the contrast.'])
attr('atb5','16b:5','אביי','speaker',['Abaye'],'Risk-acceptance reconciliation')
edge('eb5ans','16b:5','b5dist','qb4','answer')
q('qb6name','16b:6','Would an arrangement accepting accident and depreciation risk be called iron flock?')
q('qb6split','16b:6','What warrants this unqualified division between the cases?')
cl('b6name','16b:6','Rava challenges calling the risk-accepting case an iron-flock arrangement.','Rava',mode='challenged')
cl('b6split','16b:6','Rava challenges the basis for Abaye categorical allocation of the cases.','Rava',mode='challenged')
attr('atb6','16b:6','רבא','speaker',['Rava'],'Objections addressed to Abaye')
edge('eb6name','16b:6','b6name','b5dist','objection');edge('eb6split','16b:6','b6split','b5dist','objection')
cl('b7gentile','16b:7','The teaching concludes that iron-flock arrangements may be accepted from a gentile.','Anonymous cited teaching',cond=['Counterparty gentile'])
cl('b7counter','16b:7','On Abaye distinction, the teaching could instead distinguish within the Israelite case: prohibition when risk is not accepted, permission when it is accepted.','Rava (continuing objection)',mode='hypothetical',status='Counterfactual objection to Abaye, not a separately accepted practical permission')
q('qb7','16b:7','Why distinguish gentile versus Israelite in the concluding clause rather than risk acceptance within the same Israelite case?')
attr('atb7','16b:7','ועוד','speaker',['Rava (continuation from16b6)'],'Further objection; voice carried across segment boundary',origin='editorial_inference')
edge('eb7obj','16b:7','b7counter','b5dist','objection');edge('eb7quote','16b:7','b7gentile','b7counter','quotation')
cl('b8both','16b:8','Rava states that neither case involves acceptance of accident and depreciation risk.','Rava',status='Replaces Abaye risk-allocation answer',unc=['Subject of risk acceptance is implicit in wording; do not turn it into an unqualified modern ownership rule.'])
cl('b8seize','16b:8','If the gentile demands money and is not paid, he seizes the animal.','Rava explanation',cond=['Gentile demands money; recipient does not pay'])
cl('b8young','16b:8','If the animal cannot be found, the gentile seizes its offspring.','Rava explanation',cond=['Unpaid demand; original animal unavailable'])
cl('b8interest','16b:8','This leaves the gentile with an intervening interest in the animals.','Rava explanation')
cl('b8rule','16b:8','Any intervening gentile interest exempts from firstborn obligation.','Rava explanation',cond=['Gentile interest intervenes'])
attr('atb8','16b:8','רבא','speaker',['Rava'],'Replacement explanation; reasons follow named speech without new speaker marker')
edge('eb8correct','16b:8','b8both','b5dist','correction');edge('eb8ans','16b:8','b8interest','qb4','answer');edge('eb8seize','16b:8','b8seize','b8interest','support');edge('eb8young','16b:8','b8young','b8interest','support');edge('eb8rule','16b:8','b8rule','b1child','support')
cl('b9lemma','16b:9','The quoted Mishnah says that placing offspring in their mothers stead exempts offspring of offspring.','Quoted Mishnah',cond=['Replacement of mothers with offspring'])
cl('b9h1','16b:9','Rav Huna states that offspring are exempt.','Rav Huna',status='Generation reference read with ensuing dispute; not Rav himself')
cl('b9h2','16b:9','Rav Huna states that offspring of offspring are liable.','Rav Huna',status='First formulation challenged and defended in17a continuation')
cl('b9y2','16b:9','Rav Yehuda states that offspring of offspring are also exempt.','Rav Yehuda',status='Challenged16b10; defended16b11–12; later variants17a2–3')
cl('b9y3','16b:9','Rav Yehuda states that offspring of offspring of offspring are liable.','Rav Yehuda')
attr('atb9h','16b:9','רב הונא','speaker',['Rav Huna'],'Offspring exemption and next-generation liability')
attr('atb9y','16b:9','רב יהודה','speaker',['Rav Yehuda'],'Additional-generation exemption and next cutoff')
edge('eb9h','16b:9','b9h2','b9h1','distinction');edge('eb9dispute','16b:9','b9y2','b9h2','objection');edge('eb9y','16b:9','b9y3','b9y2','distinction');edge('eb9lemma','16b:9','b9lemma','b1replace','quotation')
cl('b10quote','16b:10','The Mishnah exempts offspring of offspring when replacement was performed.','Quoted Mishnah',cond=['Replacement performed'])
cl('b10infer','16b:10','The objection infers that without replacement the exemption does not apply.',mode='challenged',cond=['Replacement not performed'],status='Exclusive inference challenged by reconstructed Rav Yehuda reply16b11')
cl('b10refute','16b:10','This inference is presented as a refutation of Rav Yehuda.',mode='challenged',status='Local objection only, not final refutation after continuation')
edge('eb10infer','16b:10','b10quote','b10infer','support');edge('eb10refute','16b:10','b10infer','b9y2','objection')
cl('b11general','16b:11','Rav Yehuda can reply that exemption applies even without replacement.','Rav Yehuda (reconstructed reply)',mode='reconciled',cond=['Replacement not performed'],unc=['אמר לך introduces a reconstructed defense, not a separately reported historical utterance.'])
cl('b11even','16b:11','The Mishnah teaches that exemption also applies even where replacement occurred.','Rav Yehuda (reconstructed reply)',cond=['Replacement performed'])
attr('atb11','16b:11','אמר לך רב יהודה','position_holder',['Rav Yehuda'],'Hypothetical defense reconstructed by Gemara, not direct new report',unc=['Reconstructed voice.'])
edge('eb11ans','16b:11','b11general','b10infer','answer');edge('eb11even','16b:11','b11even','b10quote','qualification')
cl('b12custom','16b:12','The gentile normally seizes the offspring, so the replacement case is treated as though replacement had not occurred.','Rav Yehuda (continued reconstructed reply)',unc=['Precise referent of בנה in generational sequence is compressed; preserve wording/context rather than inventing pedigree.'])
cl('b12exempt','16b:12','Offspring of offspring remain exempt.','Rav Yehuda (continued reconstructed reply)')
cl('b12liable','16b:12','Offspring of offspring of offspring are liable.','Rav Yehuda (continued reconstructed reply)')
edge('eb12reason','16b:12','b12custom','b11even','support');edge('eb12exempt','16b:12','b12exempt','b9y2','support');edge('eb12dist','16b:12','b12liable','b12exempt','distinction')
cl('b13rsg','16b:13','Rabban Shimon ben Gamliel is quoted exempting even ten generations because liability remains to the gentile.','Rabban Shimon ben Gamliel',cond=['Gentile liability interest persists'])
cl('b13y','16b:13','Rav Yehuda interpretation has the first tanna address successive generations, making the quoted dissent initially intelligible.','Anonymous Gemara',status='Incomplete argument at core boundary; Rav Huna objection and defense continue17a1')
attr('atb13r','16b:13','רבן שמעון בן גמליאל','quoted_authority',['Rabban Shimon ben Gamliel'],'Ten-generation exemption quoted again, distinct occurrence')
attr('atb13y','16b:13','רב יהודה','quoted_authority',['Rav Yehuda'],'Interpretation of first tanna as addressing generations')
edge('eb13quote','16b:13','b13rsg','b1rsg','quotation');edge('eb13fit','16b:13','b13y','b9y2','support')
edge('e9class','16a:9','a9name','beh.next20.20261202r2.c8class','support')
edge('e9dist','16a:9','a9redeem','beh.next20.20261202r2.c8subs','distinction')
edge('e10nahman','16a:10','a10death','beh.next20.20261202r2.c6die','support')
edge('e9reason','16a:9','a9weak','a9redeem','qualification');edge('e9analogy','16a:9','a9redeem','a9name','support')
# Source-specific omission observations after reread, one substantive note per core.
notes={
 '16a:9':'Continuation names sacred-offering substitutes, requires redemption and denies redemption efficacy; Abaye voice inherited from16a8, not newly named. Firstborn/tithe contrast remains in prior fragment.',
 '16a:10':'Baraita supports Rav Nahman; death derivation, five-sin-offering objection and alternate verse answer kept separate. No direct new Nahman utterance fabricated.',
 '16a:11':'Supporting baraita, received-tradition objection and provisional guilt-offering reassignment are separate; reassignment is not final.',
 '16a:12':'Guilt-offering substitute also governed by tradition; death-versus-grazing conditional distinction explicitly retained as objection.',
 '16a:13':'Return to five sin-offerings; verse-alone grazing counterfactual and tradition-alone no-negative-commandment counterfactual separated from death and negative-commandment conclusions.',
 '16a:14':'Alternative analogy preserved as alternative rather than retraction; derived category identification remains contextual.',
 '16a:15':'Mishnah marker and case heading only; predicate occurs16b1, so no exemption invented inside heading.',
 '16b:1':'Four anonymous generation/replacement rules plus named ten-generation dissent and liability reason; later interpretation of generations not flattened.',
 '16b:2':'Both directions of species mismatch retained independently and partial-sign exception qualifies both; no extra biological threshold assigned.',
 '16b:3':'Ownership implication is queried, not accepted final law; unpaid owner condition retained.',
 '16b:4':'Interest prohibition cited separately from inferred recipient jurisdiction; objection directed at preceding ownership inference.',
 '16b:5':'Abaye risk distinction is provisional; compressed allocation/subject uncertainty retained, later Rava rejection read.',
 '16b:6':'Two Rava objections preserved: terminology and basis for case division. Rava distinct from Abaye.',
 '16b:7':'Further Rava objection uses actual gentile clause and counterfactual same-Israelite-case division; conditional permission is hypothetical, not final ruling.',
 '16b:8':'Rava replaces risk distinction, preserves seizure of original then offspring on nonpayment, gentile interest and firstborn exemption rule.',
 '16b:9':'Quoted lemma separate from Rav Huna and Rav Yehuda positions. Do not normalize either to Rav; distinct generation cutoffs and opposing positions retained.',
 '16b:10':'Mishnah quotation, exclusive inference and purported refutation kept provisional because continuation replies; not final defeat.',
 '16b:11':'אמר לך marks reconstructed defense; exemption without replacement and even-with-replacement teaching distinct.',
 '16b:12':'Creditor seizure rationale and two generation outcomes retained; compressed בנה referent uncertainty explicit.',
 '16b:13':'Repeated RSG quotation retained; initial fit to Rav Yehuda is incomplete at17a boundary. Read17a1–3 defenses and alternative versions; no terminal victory assigned.'}
coverage=[];observations=[]
for s in core:
 ref=s['ref'].split(' ')[1]
 for layer in r.LAYERS:
  ids=[x['id'] for x in records if x['layer']==layer and any(e['segment_id']==s['id'] for e in x['evidence'])]
  zero='No separate '+layer+' record after this source-specific pass.'
  if layer=='reconciliation':zero='Omission reread completed against the original source and relevant continuation; substantive observations above, no reconciliation record type in schema.'
  rationale=notes[ref]+' Pass='+layer+'. '+('Exact source-anchored records listed.' if ids else zero)
  coverage.append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
  observations.append(dict(ref=s['ref'],segment_id=s['id'],layer=layer,record_ids=ids,observation=rationale,source_evidence=ev(ref),uncertainties=[u for x in records if x['id'] in ids for u in x['uncertainty']]))
p=dict(schema_version=j['schema_version'],tractate='Bekhorot',owner='/root/l01_bekhorot',epoch=2,source_sha256=j['source_sha256'],protocol_sha256=j['protocol_sha256'],schema_sha256=j['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=records,coverage=coverage,open_tails=base['open_tails']+[pre+'s1',pre+'s5'])
result=r.validate_apply(base,p,ss,j)
assert r.sha(r.encoded(r.current(J)))==r.sha(r.encoded(base))
for name,data in [('PROPOSAL.json',p),('PRODUCTION_OBSERVATIONS.json',dict(observations=observations,reader_findings_seen=False,core_count=20)),('DEPENDENCIES.json',dict(base_snapshot_sha256=r.sha(r.encoded(base)),same_and_existing_links={x['id']:x['links'] for x in records if x['links']},open_tails=p['open_tails'],context_refs=[x['ref'] for x in list(ss.values())[558:592] if x not in core],core_refs=[s['ref'] for s in core],context_credit=0,prior_context_overlap='16a9–14 previously seen; disclosed',native_boundary_policy='New primary fragments preserve prior fragment IDs/open tails; continuation link crosses canonical boundary, no silent closure')),('VALIDATION.json',dict(status='DETACHED_VALIDATE_APPLY_PASS',records=len(records),records_by_layer=dict(collections.Counter(x['layer'] for x in records)),coverage_cells=160,zero_cells=sum(not c['record_ids'] for c in coverage),base_unchanged=True,canonical_submit=False,pre_append_hash=r.sha(r.encoded(result))))]:r.immutable(O/name,r.encoded(data))
r.immutable(O/'FREEZE.json',r.encoded(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reader_findings_seen=False,files={f.name:r.sha(f.read_bytes()) for f in O.iterdir() if f.is_file() and f.name!='FREEZE.json'})))
print(r.encoded(r.read(O/'VALIDATION.json')).decode());print('PROPOSAL',r.sha((O/'PROPOSAL.json').read_bytes()));print('FREEZE',r.sha((O/'FREEZE.json').read_bytes()))
