from pathlib import Path
import sys,datetime,collections
R=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(R/'research/bavli_production_v1'));import runner as r
O=Path(__file__).resolve().parent;P=O.parent;J=P.parent/'bavli_bekhorot';j,ss=r.load(J);base=r.current(J);assert r.sha(r.encoded(base))=='ea994dd8d80f8954c9a0d87039d274ba48955fef3b82e7f914cb96168b77d940'
by={s['ref'].split(' ')[1]:s for s in ss.values()};core=list(ss.values())[581:601];pre='beh.roll1.20261206.';records=[];notes={}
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
for k,lo,hi,title,boundary in [('s1',1,3,'Generation dispute continued: defenses and alternate report','open_left'),('s2',4,12,'Species lineage dispute: rejected and alternative interpretations','closed'),('s3',13,15,'New-moon goat and two necessary scriptural exclusions','closed'),('s4',16,20,'Altered wool and wine: analogies, objection and distinction','closed')]:
 add(k,'structure',['17a:'+str(n) for n in range(lo,hi+1)],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
edge('continuation','17a:1','s1','beh.n024.20261203r1.s5','continuation','editorial_reconstruction')
# Individual propositions are authored from the source; numbering is only local indexing.
D={
1:[('The ten-generation dissent fits Rav Yehuda because the first tanna addresses generations.','Anonymous Gemara','asserted'),('For Rav Huna, why does Rabban Shimon ben Gamliel say even ten generations?','Anonymous Gemara','queried'),('Rav Huna can answer that Rabban Shimon ben Gamliel refers to the replacement case, which does address generations.','Reconstructed Rav Huna defense','reconciled')],
2:[('The cited iron-flock teaching exempts offspring but not offspring of offspring.','Anonymous cited teaching','asserted'),('That reading is presented as a refutation of Rav Yehuda.','Anonymous Gemara','challenged'),('Rav Yehuda can read the teaching as they and their offspring, preserving his generation interpretation.','Reconstructed Rav Yehuda defense','reconciled')],
3:[('An alternative report cites they and their offspring as exempt.','Anonymous alternative report','asserted'),('That wording is presented as a refutation of Rav Huna.','Anonymous alternative report','challenged'),('Rav Huna can read they and offspring are exempt, while offspring of offspring are liable.','Reconstructed Rav Huna defense','reconciled')],
4:[('Rav Oshaya brought from Nehardea a teaching about a ewe daughter of a goat and a goat daughter of a ewe.','Anonymous narrator','asserted'),('Rabbi Meir imposes liability in that teaching; the domain is initially unspecified.','Rabbi Meir','asserted'),('The sages exempt in that teaching; the domain is initially unspecified.','Sages','asserted')],
5:[('Rav Hoshaya tells Rabbah to ask Rav Huna what liability Rabbi Meir means.','Rav Hoshaya','queried'),('Firstborn liability is proposed as the domain.','Rav Hoshaya / dialogic argument','hypothetical'),('The ox-firstborn verse requires both the animal and its firstborn to be an ox, challenging that proposal.','Rav Hoshaya / dialogic argument','asserted')],
6:[('First fleece is proposed instead as the liability domain.','Dialogic argument continued','hypothetical'),('The school of Rabbi Yishmael exempts sheep with hard wool from first fleece, deriving the criterion from wool that warms.','School of Rabbi Yishmael','asserted')],
7:[('The reply proposes a ewe producing goat-like young whose father is a he-goat, in the law of slaughtering parent and young on one day.','Unnamed respondent, context suggests Rabbah','hypothetical'),('On this proposal Rabbi Meir takes paternal seed into account.','Rabbi Meir as provisionally interpreted','hypothetical'),('On this proposal the sages do not take paternal seed into account.','Sages as provisionally interpreted','hypothetical')],
8:[('If paternal seed is the issue, they should dispute it generally as Hananya and the sages do.','Anonymous Gemara','challenged')],
9:[('The explanation returns to firstborn law, now with a ewe daughter of a ewe daughter of a goat.','Anonymous Gemara','asserted'),('One view follows the mother and regards this animal as not anomalous.','Anonymous mar; liability view contextually Rabbi Meir','asserted')],
10:[('The other view follows the maternal grandmother and regards this animal as anomalous.','Anonymous mar; exemption view contextually sages','asserted')],
11:[('Alternatively the case is a ewe daughter of a goat daughter of a ewe.','Anonymous alternative explanation','asserted'),('One view holds that sheep identity has returned to its place.','Anonymous mar; liability view contextually Rabbi Meir','asserted'),('The other holds that sheep identity has not returned to its place.','Anonymous mar; exemption view contextually sages','asserted')],
12:[('Rav Ashi explains the case as one possessing some identifying signs.','Rav Ashi','asserted'),('The sages in this interpretation are Rabbi Shimon.','Rav Ashi','asserted'),('Rabbi Shimon requires the head and majority to resemble the mother.','Rabbi Shimon','asserted')],
13:[('Rabbi Yohanan says Rabbi Meir agrees that the new-moon he-goat must be the son of a she-goat.','Rabbi Yohanan reporting Rabbi Meir','asserted'),('The word one is expounded as the distinctive kind coming from the six days of creation.','Rabbi Yohanan / explanatory continuation','asserted')],
14:[('A prior verse excludes a crossbreed by ox or sheep and an anomalous animal by or goat.','Anonymous scriptural teaching','asserted'),('This prior derivation appears to make the new-moon derivation redundant.','Anonymous Gemara','challenged')],
15:[('Both derivations are necessary.','Anonymous Gemara','reconciled'),('From the general verse alone one might exclude only without descent through further generations, not when the case descends through generations.','Anonymous Gemara','hypothetical'),('From the new-moon verse alone one might limit the exclusion to obligatory offerings and not voluntary offerings.','Anonymous Gemara','hypothetical')],
16:[('Rabbi Aha bar Yaakov says all agree there are no lashes for this wool on account of mixed fabrics.','Rabbi Aha bar Yaakov','asserted'),('The prohibition compares wool to flax: as flax is unaltered, so the relevant wool must be unaltered.','Rabbi Aha bar Yaakov','asserted')],
17:[('Rav Pappa says all agree this wool is invalid for tekhelet.','Rav Pappa','asserted'),('The juxtaposition of mixed-fabric prohibition and fringes applies the unaltered-flax criterion to wool.','Rav Pappa','asserted')],
18:[('Rav Nahman bar Yitzhak says all agree this wool does not contract garment-affliction impurity.','Rav Nahman bar Yitzhak','asserted'),('The garment verse compares wool to flax and requires unaltered wool.','Rav Nahman bar Yitzhak','asserted')],
19:[('Rav Ashi adds that wine from a vine trained over a fig tree is invalid for libations.','Rav Ashi','asserted'),('Sacrifice and libations are compared: as sacrifice is unaltered, libations too must be unaltered.','Rav Ashi','asserted')],
20:[('Ravina challenges that flax trained over a higa plant should likewise change.','Ravina','hypothetical'),('If flax changes too, one cannot use the premise as flax is unaltered.','Ravina','challenged'),('The reply distinguishes the wine whose smell changed from the flax whose smell did not.','Unnamed respondent, context suggests Rav Ashi','reconciled')]
}
conditions={1:['Iron-flock arrangement; scope of replacement case disputed'],2:['Iron flock received from gentile; disputed generation wording'],3:['Alternative report, not cumulative final ruling'],4:['Ewe daughter of goat or goat daughter of ewe'],5:['Meaning of liability in17a4 under investigation'],6:['Proposed first-fleece interpretation; hard wool'],7:['Ewe produces goat-like young; sire is he-goat; same-day parent/young slaughter'],8:['If17a7 paternal-seed interpretation were correct'],9:['Ewe daughter of ewe daughter of goat; firstborn liability'],10:['Same three-generation case as17a9'],11:['Alternative ewe daughter of goat daughter of ewe'],12:['Some maternal identifying signs; head-and-majority threshold disputed'],13:['New-moon he-goat offering'],14:['Offering animal; crossbreed or anomalous form'],15:['General and new-moon derivations compared'],16:['Altered wool from the lineage/species case under discussion; lashes for mixed fabric'],17:['Same altered wool; use for tekhelet'],18:['Same altered wool; garment-affliction impurity'],19:['Vine trained over fig tree; wine for libations'],20:['Comparison of wine on fig tree and flax on higa']}
voices={1:'Anonymous continuation with reconstructed Rav Huna defense',2:'Anonymous citation and reconstructed Rav Yehuda defense',3:'Anonymous alternative report and reconstructed Rav Huna defense',4:'Narrator, transmitted baraita and Mishnah lemma',5:'Rav Hoshaya addressing Rabbah; intended consultation of Rav Huna',6:'Dialogic continuation citing school of Rabbi Yishmael',7:'Unnamed respondent',8:'Anonymous objection',9:'Anonymous replacement explanation',10:'Continuation of anonymous contrasting view',11:'Anonymous alternative explanation and two anonymous views',12:'Rav Ashi interpreting Rabbi Shimon',13:'Rabbi Yohanan reporting Rabbi Meir',14:'Anonymous objection citing scriptural teaching',15:'Anonymous necessity argument',16:'Rabbi Aha bar Yaakov',17:'Rav Pappa',18:'Rav Nahman bar Yitzhak',19:'Rav Ashi',20:'Ravina and unnamed respondent'}
for n,items in D.items():
 ref='17a:'+str(n)
 add('u'+str(n),'utterances',ref,dict(textual_voice=voices[n],discourse_role='; '.join(t[0] for t in items),composition='composite' if len(items)>1 else 'atomic'))
 for ix,(text,holder,mode) in enumerate(items,1):
  unc=[];status=None
  if n in [9,10,11] and ix>1 or n==10:unc=['Source uses mar without naming the holder; contextual liability/exemption mapping is inference, not name-order assignment.']
  if n in [7,20] and 'Unnamed' in holder:unc=['Respondent not named in אמר ליה; contextual candidate retained without certainty.']
  if n in [5,6,7]:status='Provisional interpretation; challenged and replaced by17a9–12, not final law.'
  cl('c'+str(n)+'_'+str(ix),ref,text,holder,mode,conditions[n],status,unc)
 # Every cell's voice attribution explicitly distinguishes report from direct speech.
 attr('a'+str(n),ref,by[ref]['text'].split(' ')[0],'anonymous' if n in [8,9,10,11,14,15] else 'speaker',[voices[n]],'Local discourse voice; individual holders/transmitters further specified below',unc=['Composite voice field is a discourse description, not a newly identified named speaker.'] if n in [1,2,3,4,5,6,7,20] else [])
for k,n,surface,role,candidates,scope,chain in [
 ('rsg',1,'רבן שמעון בן גמליאל','quoted_authority',['Rabban Shimon ben Gamliel'],'Ten-generation exemption interpreted against prior first-tanna discussion',[]),
 ('huna1',1,'אמר לך רב הונא','position_holder',['Rav Huna'],'Reconstructed defense; not a separately attested utterance',[]),
 ('yehuda2',2,'אמר לך רב יהודה','position_holder',['Rav Yehuda'],'Reconstructed text-reading defense',[]),
 ('huna3',3,'אמר לך רב הונא','position_holder',['Rav Huna'],'Reconstructed defense in alternate report',[]),
 ('osha4',4,'רב אושעיא מנהרדעא','transmitter',['Rav Oshaya'],'Brings baraita from Nehardea; not holder of its liability opinion',['Baraita','Rav Oshaya from Nehardea']),
 ('meir4',4,"ר' מאיר",'position_holder',['Rabbi Meir'],'Liability opinion in transmitted baraita',[]),
 ('sages4',4,'חכמים','collective',['Sages'],'Exemption opinion in transmitted baraita',[]),
 ('hosha5',5,'רב הושעיא','speaker',['Rav Hoshaya'],'Directs Rabbah to ask Rav Huna; spelling preserved, identity with Oshaya not forced',[]),
 ('huna5',5,'דרב הונא','quoted_authority',['Rav Huna'],'Intended consulted authority; no answer by him asserted here',[]),
 ('ish6',6,'דבי רבי ישמעאל','collective',['School of Rabbi Yishmael'],'Hard-wool first-fleece teaching',[]),
 ('han8',8,'חנניה ורבנן','quoted_authority',['Hananya','Sages'],'Previously known paternal-seed dispute; this segment does not assign their sides',[]),
 ('shimon12',12,'ר"ש','position_holder',['Rabbi Shimon'],'Head-and-majority resemblance threshold; identified by Rav Ashi',[]),
 ('yoh13',13,'רבי יוחנן','transmitter',['Rabbi Yohanan'],'Reports agreement of Rabbi Meir',['Rabbi Meir','Rabbi Yohanan'])]:attr('at'+k,'17a:'+str(n),surface,role,candidates,scope,chain)
for k,n,text in [('q1',1,'How does the ten-generation dissent fit Rav Huna?'),('q2',2,'Does the cited baraita refute Rav Yehuda?'),('q3',3,'Does the alternative wording refute Rav Huna?'),('q5',5,'In what domain does Rabbi Meir impose liability, and can it be firstborn law given the ox derivation?'),('q6',6,'Can liability mean first fleece given the hard-wool exemption?'),('q8',8,'Why not state the general paternal-seed dispute?'),('q14',14,'Why derive this from the new-moon verse if the general animal verse already excludes it?'),('q19',19,'Why is wine from the vine on a fig tree invalid for libations?'),('q20',20,'Would flax on higa also change, defeating the unaltered-flax premise?')]:q(k,'17a:'+str(n),text,conditions[n])
E=[(1,'c1_3','q1','answer'),(1,'c1_2','c1_1','distinction'),(2,'c2_1','c2_2','support'),(2,'c2_3','q2','answer'),(2,'c2_3','c2_2','correction'),(3,'c3_1','c3_2','support'),(3,'c3_3','q3','answer'),(3,'c3_3','c3_2','correction'),(3,'c3_1','c2_1','distinction'),(4,'c4_3','c4_2','objection'),(5,'c5_2','q5','answer'),(5,'c5_3','c5_2','objection'),(6,'c6_1','q5','answer'),(6,'c6_2','c6_1','objection'),(7,'c7_1','q5','answer'),(7,'c7_2','c7_3','distinction'),(8,'c8_1','c7_1','objection'),(9,'c9_1','c7_1','correction'),(9,'c9_1','q5','answer'),(10,'c10_1','c9_2','distinction'),(11,'c11_1','c9_1','distinction'),(11,'c11_3','c11_2','distinction'),(12,'c12_1','c9_1','distinction'),(12,'c12_3','c12_2','support'),(13,'c13_2','c13_1','support'),(14,'c14_1','c14_2','support'),(14,'c14_2','c13_2','objection'),(15,'c15_1','q14','answer'),(15,'c15_2','c15_1','support'),(15,'c15_3','c15_1','support'),(16,'c16_2','c16_1','support'),(17,'c17_2','c17_1','support'),(18,'c18_2','c18_1','support'),(19,'c19_2','c19_1','support'),(19,'c19_2','q19','answer'),(20,'c20_1','c19_1','objection'),(20,'c20_2','c16_2','objection'),(20,'c20_3','q20','answer'),(20,'c20_3','c20_1','distinction')]
for ix,(n,a,b,rel) in enumerate(E):edge('e'+str(ix),'17a:'+str(n),a,b,rel)
notes={
1:'Continues16b13: fit to Rav Yehuda, challenge to Rav Huna and reconstructed replacement-case defense. RSG quoted authority is distinct from Rav Huna interpreter; no terminal defeat.',
2:'Baraita wording, inferred refutation and Rav Yehuda emended reading separated. They and their offspring is preserved without silently translating generation indexing into an undisputed rule.',
3:'Alternative textual report reverses which amora is challenged; Rav Huna defense retained. This is not a sequential retraction of Rav Yehuda.',
4:'Mishnah lemma and newly brought baraita distinguished. Rav Oshaya is transmitter, Rabbi Meir and sages holders, liability domain awaits interpretation.',
5:'Hoshaya asks Rabbah to consult Huna; Huna has not spoken. Firstborn interpretation is provisional; ox proof is retained and later firstborn interpretation changes the case.',
6:'First fleece proposal and cited hard-wool exemption separated. School of Yishmael is quoted collective, not the anonymous current interlocutor.',
7:'Provisional same-day-slaughter interpretation preserves ewe mother, goat-like offspring and he-goat sire. Named Meir/sages paternal-seed sides explicit; unnamed reply speaker remains uncertain.',
8:'Objection to special case invokes Hananya/sages dispute without assigning their positions from name order.17a9 replaces this interpretation.',
9:'Return to firstborn law with ewe/ewe/goat lineage kept distinct from rejected paternal-seed account. Anonymous mar maps contextually to liability, not by name order.',
10:'Maternal-grandmother criterion contrasts with mother criterion. Anonymous holder is retained with contextual exemption mapping only.',
11:'Alternative ewe/goat/ewe lineage and return/nonreturn of sheep identity are not collapsed into17a9 lineage. Both anonymous views preserved.',
12:'Rav Ashi third interpretation uses partial signs and explicitly identifies sages as Rabbi Shimon. Head and majority threshold is stronger than merely some signs.',
13:'Yohanan reports Meir agreement about new-moon goat ancestry; creation-kind derivation recorded. No actual new Meir utterance invented.',
14:'Crossbreed exclusion and anomalous-animal exclusion both retained in cited derivation; redundancy objection targets need for17a13 verse.',
15:'Two counterfactual limitations explain why both verses are required: generation depth and obligatory versus voluntary offerings. Neither counterfactual is final limitation.',
16:'No lashes is the precise mixed-fabric result, not an unqualified permission to wear. Altered-wool contextual referent not given a fabricated biological threshold.',
17:'Invalidity for tekhelet is distinct from mixed-fabric lashes; juxtaposition of verses and unchanged-fiber analogy retained.',
18:'No garment-affliction susceptibility is a distinct domain. Rav Nahman bar Yitzhak not conflated with Rav Nahman.',
19:'Rav Ashi extends analogy to wine of vine trained over fig tree. It is support from sacrifice/libations, not an asserted horticultural mechanism.',
20:'Ravina objection addresses both wine analogy and unaltered-flax premise. Unnamed answer distinguishes smell change versus no smell change; attribution to Ashi remains contextual.17a21 begins a new Mishnah, so local argument closes.'}
# Preserve explicit local uncertainties rather than resolving compressed referents.
for x in records:
 if any(e['segment_id'] in [by['17a:'+str(n)]['id'] for n in [16,17,18]] for e in x['evidence']):x['uncertainty'].append('צמרו refers contextually to altered wool in the preceding species/lineage discussion; no additional exact biological classification is asserted.')
coverage=[];observations=[]
for s in core:
 ref=s['ref'].split(' ')[1];n=int(ref.split(':')[1])
 for layer in r.LAYERS:
  ids=[x['id'] for x in records if x['layer']==layer and any(e['segment_id']==s['id'] for e in x['evidence'])]
  if layer=='reconciliation':detail='Omission reread reconciled each local proposition, quoted source and boundary with16b9–17a21; reconciliation has no native record type.'
  elif not ids and layer=='questions':detail='No additional explicit interrogative in this segment; '+notes[n]
  elif not ids:detail='No distinct '+layer+' item beyond the source-specific observations: '+notes[n]
  else:detail='Source-specific '+layer+' records enumerate the anchored items; '+notes[n]
  coverage.append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=detail))
  observations.append(dict(ref=s['ref'],layer=layer,record_ids=ids,observation=notes[n]+' '+detail,evidence=ev(ref)))
p=dict(schema_version=j['schema_version'],tractate='Bekhorot',owner='/root/l01_bekhorot',epoch=2,source_sha256=j['source_sha256'],protocol_sha256=j['protocol_sha256'],schema_sha256=j['schema_sha256'],execution=dict(route='interactive_agent',agent_id='/root/bek_producer_dec6',model_id=None),records=records,coverage=coverage,open_tails=base['open_tails']+[pre+'s1'])
try:result=r.validate_apply(base,p,ss,j)
except Exception as e:
 r.immutable(O/('FAILURE_'+datetime.datetime.now().strftime('%H%M%S')+'.json'),r.encoded(dict(error=repr(e),proposal=p)));raise
assert r.sha(r.encoded(r.current(J)))==r.sha(r.encoded(base))
for name,data in [('PROPOSAL.json',p),('PRODUCTION_OBSERVATIONS.json',dict(observations=observations,reader_findings_seen=False,core_count=20)),('DEPENDENCIES.json',dict(base_snapshot_sha256=r.sha(r.encoded(base)),open_tails=p['open_tails'],context_read=['16b1–13','17a21–22','17b1–8'],incidentally_exposed='Neutral packet initial display showed later context through19b8; not credited',core_refs=[s['ref'] for s in core],context_credit=0,prior_context='Inherited lane summary includes prior block results and17a1–11 exposure disclosure; producer is not source-blind',boundary='Local generation fragment open_left linked to accepted prior s5; prior open tails preserved.17a20 reply ends before new Mishnah17a21.')),('VALIDATION.json',dict(status='DETACHED_VALIDATE_APPLY_PASS',records=len(records),records_by_layer=dict(collections.Counter(x['layer'] for x in records)),coverage_cells=160,zero_cells=sum(not c['record_ids'] for c in coverage),base_unchanged=True,canonical_submit=False,pre_append_hash=r.sha(r.encoded(result))))]:r.immutable(O/name,r.encoded(data))
start=datetime.datetime.fromisoformat(r.read(O/'ACK.json')['utc']);end=datetime.datetime.now(datetime.timezone.utc)
r.immutable(O/'TIMING.json',r.encoded(dict(start_utc=start.isoformat(),end_utc=end.isoformat(),elapsed_seconds=(end-start).total_seconds(),available_agent_time='Not exposed',token_usage='Not exposed',cost='Not exposed',paid_api_calls=0,failures=[f.name for f in O.glob('FAILURE*')],source_reading='Self-reported source exposure; not independent telemetry')))
r.immutable(O/'FREEZE.json',r.encoded(dict(utc=end.isoformat(),reader_findings_seen=False,files={f.name:r.sha(f.read_bytes()) for f in O.iterdir() if f.is_file() and f.name!='FREEZE.json'})))
print(r.encoded(r.read(O/'VALIDATION.json')).decode());print('PROPOSAL',r.sha((O/'PROPOSAL.json').read_bytes()));print('FREEZE',r.sha((O/'FREEZE.json').read_bytes()))
