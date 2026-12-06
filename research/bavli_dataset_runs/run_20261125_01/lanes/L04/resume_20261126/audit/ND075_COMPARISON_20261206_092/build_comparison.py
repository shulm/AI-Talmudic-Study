from verify_only import *
p=read(P/'proposal_075.json');initial=read(R/'initial.native.json');add=read(R/'additive.native.json')
pr={x['id']:x for x in p['records']};rr={x['id']:x for x in initial['records']+add['records']};sup={x['supersedes'] for x in add['records'] if x.get('supersedes')};rr={k:v for k,v in rr.items() if k not in sup}
# Manually adjudicated correspondence groups, including split/compound and cross-layer representations.
pairs='''tastevow|taste.vow
tasted|taste.act
peace|taste.reason,audit.torah_rule
af|taste.reason
refused|refuse.act
firm|refuse.stance
deterrent|refuse.reason
spitvow|spit.vow
spat|spit.act
great|spit.answer
blemvow|blemish.vow
fitting|beauty.fit
release|beauty.release
migration|dialect.setup
two|dialect.two
measure|dialect.measure
lamps|dialect.request
cooked|dialect.cooktwo,dialect.anger
quantity|dialect.cookmeasure
brought|dialect.lamps
break|dialect.break
judge|dialect.judge
broke|dialect.strike
commanded|dialect.explain
fulfilled|dialect.obey
blessing|dialect.bless
joint|joint
onefather|fatheronly
onehusband|husbandonly
confirm|confirmed
either|either
teaches|either.exclude
confirmargument|confirmation.reason
needed|confirmation.needed
rescissioncase|confirmation.case
erased|confirmation.hyp
together|confirmation.joint
verse|derive.rabbah
derived|derive.rabbah
married|derive.married
separate|derive.other
house|derive.other
both|derive.both
prior|derive.prior
kiddushin|derive.havaya
fatheralone|alone.father
fatherlogic|alone.fatherlogic
asymmetric|alone.arus,audit.father_depends,audit.arus_independent
confirmpower|alone.confirm
stronger|alone.aruslogic'''
for key in ['head','hair','eyes','ears','nose','lips','neck','belly','feet','name']:pairs+='\n'+key+'answer|reply.'+key
mapping={}
for line in pairs.splitlines():
 a,b=line.split('|');pk='nd.r075.'+a+'.c';vs=['ind77.'+x+('' if x.startswith('audit.') else '.c') for x in b.split(',')];assert pk in pr and all(x in rr for x in vs),(pk,vs);mapping[pk]=vs
assert set(mapping)=={k for k,v in pr.items() if v['layer']=='claims'}
reverse={k:[a for a,b in mapping.items() if k in b] for k,v in rr.items() if v['layer']=='claims'}
reverse['ind77.spit.challenge.c']=['nd.r075.humili.q'];reverse['ind77.derive.implicit.c.r2']=['nd.r075.implicit.q']
core={x['segment_id'] for x in p['coverage']}
for k,v in reverse.items():
 assert v or all(e['segment_id'] not in core for e in rr[k]['evidence']),k
maps={'producer_to_reader':[{'producer_id':k,'reader_ids':v,'producer_record':pr[k],'reader_records':[rr[x] for x in v],'disposition':'Source content retained; split/compound granularity where multiple IDs. Predicate, attribution and condition qualifications in cell audit/findings.'} for k,v in mapping.items()], 'reader_to_producer':[{'reader_id':k,'producer_ids':v,'reader_record':rr[k],'disposition':'context_only_outside_producer_core' if not v else ('cross_layer_question_representation' if any(pr[x]['layer']=='questions' for x in v) else 'matched_source_content')} for k,v in reverse.items()]}
dump('CLAIM_MAPS.json',maps)
print('maps',len(mapping),len(reverse))
notes={
'66b:2':'The benefit prohibition names both Judah and Shimon. Judah actually tastes. His Torah quotation is a premise about marital peace under doubt; the personal a-fortiori conclusion follows. Neither release nor an interrogative is printed.',
'66b:3':'Shimon does not taste, gives the severe widow-sons declaration, and adds the anti-habituation rationale. Treat this as attributed rhetoric, not a judicial death sentence. Contrast of actions is editorial, not a direct reported debate.',
'66b:4':'Vow condition, spitting on garment, Aha of Difti objection, and Ravina answer are all present. Great humiliation answers the concern; no formal permission/release phrase occurs. The garment is not his body.',
'66b:5':'This is a distinct vow naming Ishmael son of Yosei; the condition is מום יפה. The speaker of the next segment inherits this identity, not the Ishmael of66b1.',
'66b:6':'Ten perhaps-questions have ten responses: head, hair, eyes, ears, nose, lips, neck, belly, feet, name. The fitting-name rationale precedes narrated release. Voice of the narrator must remain distinct from the sage who releases; reader lacks that explicit holder link. Descriptions remain attributed and lexical uncertainty retained.',
'66b:7':'Migration and marriage introduce successive commands and responses. Two talfei, griva, butzinei/lamps remain distinct. Anger follows first cooking; no invented intended vegetable, proof relation, or interrogative is justified. Splitting cooking and anger is finer granularity.',
'66b:8':'The command uses resha de-bava; Bava ben Buta is judging at the entrance; she breaks lamps on his head. His question receives her report of the command. His conciliatory assertion and blessing are not a general permission or fulfilled birth prediction.',
'66b:9':'Markup surrounds a chapter colophon. Rabbi Eliezer is in the title, not a speaking authority. No claim, question, position, or argument is warranted. Partition must include markup.',
'66b:10':'Mishnah addresses specifically a betrothed maiden and joint father/husband annulment. It states a rule, not its derivation; no question or argumentative link is explicit here.',
'67a:1':'Two reciprocal one-party annulment failures share the final אינו מופר; confirmation by one makes failure more obvious. Betrothed-maiden scope comes from66b10. Subsequent rescission case is not supplied as an exception here.',
'67a:2':'Redundancy question invokes the opening rule. Either-party-alone reading is floated and excluded by קמל; it is not an accepted alternative ruling. Quoted lemma and objection/answer are represented.',
'67a:3':'The confirmation lemma is repeated, with two why formulations and a premise about one-sided annulment. צריכא למיתני introduces the reply; full case is67a4. No premature no-answer conclusion.',
'67a:4':'One annuls, other confirms, confirmer seeks release. Hypothesis that uprooting confirmation repairs the situation is rejected in favor of joint annulment בבת אחת. No exact clock simultaneity imported. Reader wording explicitly describes combining annulments; producer scope marks its sufficiency inference rejected.',
'67a:5':'Question מנלן, printed רבה, Numbers30:7 quotation, joint-annulment derivation, and anonymous marriage proposal. Reader combines citation/derivation; producer splits them. Anonymous objection is not Rabbah speaking; later printed רבא remains unharmonized.',
'67a:6':'Separate marriage verse Numbers30:11 answers the preceding proposal. Both-verses-marriage alternative is followed by why-two-verses question and earlier-vows allocation. This allocation is challenged next; substantive exclusion of earlier vows is not itself rejected.',
'67b:1':'Elliptical ולאו ממילא שמעת מינה challenges prior allocation. Producer represents a question; reader revised overly explicit claim to literal-bound unresolved wording. No absent derivation or precise omitted object supplied.',
'67b:2':'איבעית אימא provides alternative lexical response: הויה means betrothal. This is an anonymous answer, not a new question or newly named authority. It counters the marriage interpretation.',
'67b:3':'Father-alone proposal faces father-house verse redundancy and an a-fortiori rhetorical challenge. Conditional father power with arus is a premise; without arus is the interrogative consequence. Reader compound claim corresponds to producer premise plus question. Scriptural words occur inside the challenge, with no independent tanna speech.',
'67b:4':'Asymmetric hypothesis has father needing arus and arus alone annulling; father-mention objection gets effective-confirmation answer within the hypothesis. Both limbs remain rejected in continuation. Reader additive atomic splits duplicate retained compound, not new alternatives.',
'67b:5':'Marriage-house-verse redundancy and a-fortiori premise/question challenge arus-alone hypothesis.67b6 gives a proposed earlier-vows answer;67b7 contrasts arus;67b8 concludes father partnership. Producer open tail is correct; reader closes only because its structure contains through68a2.'}
layernotes={
'structure':'Checked source ownership, markup and discussion boundaries; core end is midargument, reader includes context through68a2.',
'utterances':'Checked narrated action versus quoted speech, imperatives versus questions, and repeated lemma/quotation.',
'claims':'Source-derived propositions compared bidirectionally; questions can carry the same challenge without duplicate claims. See explicit maps.',
'attributions':'Checked actual textual voice, contextual holder, quoted authority, anonymous proposals and transmission. Empty anonymous candidates are not automatically missing named speakers.',
'questions':'Counted explicit interrogatives and rhetorical challenges; אימא may be a proposal claim or interrogative representation. No complete alternative set inferred.',
'positions':'Checked holder, conditions and local hypothetical/rejected status. Narrative event records need not all generate scholar-choice positions. Null question links remain ND121 interface uncertainty.',
'edges':'Checked endpoint content, direction, support versus answer/objection, and source-explicit versus editorial relations. Context-only edges do not earn core extraction credit.',
'reconciliation':'Reread original string for material absent from both readings, not only retained row agreement; narrative, conditions and uncertainty included.'}
job=read(ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json')
source=read(job['source']['path']); cells=[]
for coord in job['source_coordinate_manifest']:
 sid=coord['id'];ref=coord['ref'].split(' ')[1];i,k=coord['source_index'];text=source['text'][i][k]
 for layer in job['required_layers']:
  ps=[x['id'] for x in pr.values() if x['layer']==layer and any(e['segment_id']==sid for e in x['evidence'])];rs=[x['id'] for x in rr.values() if x['layer']==layer and any(e['segment_id']==sid for e in x['evidence'])]
  cells.append(dict(ref=coord['ref'],segment_id=sid,layer=layer,source_text=text,producer_ids=ps,reader_ids=rs,source_reread=notes[ref],layer_audit=layernotes[layer],zero_disposition=('No standalone item warranted beyond the stated source inventory; see source-specific observations and cross-layer map.' if not ps or not rs else None),uncertainty=('Reader release-holder missing: R01.' if ref=='66b:6' and layer in ['attributions','positions'] else 'No new unresolved named-identity assignment; retained lexical/ellipsis and field-contract limitations apply.'),disposition='REVIEWED_NONBLIND_NO_CREDIT'))
assert len(cells)==160
dump('CELL_AUDIT_160.json',cells)
def finding(id,side,category,refs,ids,explanation,action,severity='bounded',state='OPEN'):
 return dict(id=id,side=side,category=category,refs=refs,record_ids=ids,explanation=explanation,required_action=action,severity=severity,resolution_state=state,evidence=[dict(ref='Nedarim '+r,quote=source['text'][int(r.split(':')[0][:-1])*2-2+(r.split(':')[0][-1]=='b')][int(r.split(':')[1])-1]) for r in refs])
findings=[finding('R01','reader','missing_explicit_contextual_release_holder',['66b:5','66b:6'],['ind77.beauty.release.c','ind77.beauty.release.a'],'Narrated ושרייה has the same sage as the preceding dialogue, Ishmael son of Yosei. Reader claim says only He permitted her and has only anonymous narrator attribution; no holder attribution/position connects this act. Producer release.holder.a and release.p correctly separate narrator and holder. This is a reader graph omission, not a missing producer release claim.','Add a bounded holder attribution with66b5 contextual evidence while preserving narrator and original bytes.'),
finding('U01','reader','answer_inventory_field_uncertainty',['67a:3','67b:1','67b:3','67b:5'],['ind77.confirmation.reason.q','ind77.derive.implicit.q','ind77.alone.father.q','ind77.alone.fatherverse.q','ind77.audit.father_rhetoric','ind77.audit.arus_rhetoric'],'Reader assigns partial to rhetorical/proposal questions that lack represented answer edges, while some have support or objection relations. Producer uses none for several rhetorical questions and represents ima as claims. Under ND121 this is not a schema violation or evidence that the source has no answer. Prospective represented-answer interpretation needs explicit metadata reconciliation.','Document intended field meaning or add justified answer edges; do not mechanically relabel to full/none or certify alternatives.',state='UNRESOLVED_FIELD_CONTRACT'),
finding('U02','both','quoted_authority_granularity',['67a:5','67a:6','67b:3'],['nd.r075.fatherverse.u','ind77.derive.rabbah.u','ind77.derive.other.u','ind77.alone.fatherverse.u'],'Both preserve exact scripture inside quotations. Producer has separate quoted-authority nodes at67a5/6 but not67b3; reader preserves citation within anonymous or Rabbah utterances without separate Torah attribution. This is a nested-voice representation improvement, not misattribution of the anonymous challenge to Torah.','If downstream quoted-authority inventory requires distinct nodes, add exact nested scopes; do not count Torah as an amora.',state='REPRESENTATIONAL_LIMITATION'),
finding('G01','both','reasonable_granularity',['66b:7','67b:3','67b:4','67b:5'],['nd.r075.cooked.c','nd.r075.asymmetric.c','ind77.dialect.cooktwo.c','ind77.dialect.anger.c','ind77.audit.father_depends','ind77.audit.arus_independent'],'Producer combines cooking/anger and both asymmetric limbs; reader splits them. Reader fatherlogic/aruslogic combine premise and rhetorical consequence, producer splits claim and question. No substantive proposition is absent.','Retain many-to-many mappings; atomic split may improve retrieval but is not missing content.',state='RESOLVED_GRANULARITY'),
finding('G02','both','ellipsis_preserved',['67b:1'],['nd.r075.implicit.q','ind77.derive.implicit.c','ind77.derive.implicit.c.r2'],'Producer question carries rebuttal without manufactured claim. Reader original overexpanded object; additive unresolved literal-bound revision preserved original and fixes this. Preceding earlier-vows proposal is the discourse target, not a license to invent omitted derivation.','Preserve original reader failure and additive chronology; no new producer correction required.',state='READER_CORRECTED_BEFORE_COMPARISON')]
dump('FINDINGS.json',findings)
# Exact all-layer inventories permit replay of attribution/utterance/edge inspection beyond claim map.
dump('RECORDS_COMPARED.json',dict(producer=list(pr.values()),reader_active=list(rr.values()),reader_superseded_ids=sorted(sup)))
dump('SOURCE_OMISSION_AUDIT.json',dict(method='Nonblind reread all20 pinned originals plus66b1 and67b6–68a2. Each cell includes an independent source observation; maps are not an automated semantic comparison.',producer_new_substantive_claim_omissions=[],reader_omissions=['R01'],shared_inventory_limitations=['U02'],retained_uncertainty=['67b1 elliptical referent','printed רבה at67a5 and רבא at68a2','לאידך דרבא not expanded','precise בבת אחת mechanics not inferred','dialect glosses not imported'],context_refs=['Nedarim 66b:1','Nedarim 67b:6','Nedarim 67b:7','Nedarim 67b:8','Nedarim 68a:1','Nedarim 68a:2'],context_credit=0,claim_map_note='fatherlogic and stronger producer claims correspond jointly with without.q and nofather.q to reader compound logic claims; spitting intent and elliptical rebuttal reader claims map to producer questions.'))
print('cells',len(cells),'findings',len(findings))
