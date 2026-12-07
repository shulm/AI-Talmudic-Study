import copy,json,sys,datetime
from pathlib import Path
root=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner as r
out=Path(__file__).parent/'producer_v1';out.mkdir(exist_ok=True)
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');base=r.current(job);j,src=r.load(job);seg=list(src.values());old={x['id']:x for x in base['records'] if x['release_state']=='valid'}
ap=root/'research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/rolling_wave_001/ARAKHIN_ROLLING_BLOCK_01_AUTHORITY.json';a=r.read(ap);assert r.sha(ap.read_bytes())=='bfa55e0d9ddc5640988968b6531ad5271d4d9b2efd504bd2f097819239713aca';assert r.sha(r.encoded(base))==a['base_snapshot_sha256'];r.authorize(job,'L03/arakhin',3)
assert [{k:v for k,v in s.items() if k!='text'} for s in seg[210:230]]==a['core_coordinates']
ticket=Path(a['worker_ticket']['path']);assert r.sha(ticket.read_bytes())==a['worker_ticket']['sha256']
active=r.read(root/'research/bavli_dataset_runs/ACTIVE_RUN.json');contract=r.read(root/active['contract_path']);assert r.sha((root/active['contract_path']).read_bytes())==active['contract_sha256']
for f,h in contract['production_files'].items():assert r.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/arakhin',epoch=3,execution=dict(route='interactive_agent',agent_id='/root/arakhin_block01_producer',model_id=None),records=[],coverage=[],open_tails=['ar.e3.b012.valuation_structure']);prefix='ar.e3.b012.'
def ev(i):s=seg[i];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def rec(k,l,ii,c,links=None,u=None,origin='source_paraphrase'):
 rid=prefix+k;p['records'].append(dict(id=rid,layer=l,evidence=[ev(i) for i in ii],content=c,links=links or [],uncertainty=u or [],origin=origin));return rid
def cl(k,ii,t,holder='anonymous Gemara',cond=None,mode='asserted',status='Local source claim in its branch; no global adjudication',u=None):
 cid=rec(k,'claims',ii,dict(proposition=t,conditions=cond or [],scope='Exact local case, version and dialectical stage',assertion_mode=mode),u=u);rec(k+'.p','positions',ii,dict(holder_candidates=[holder],claim_id=cid,question_id=None,conditions=cond or [],local_status=status),[cid],u);return cid
def q(k,ii,t,cond=None):return rec(k,'questions',ii,dict(formulation=t,question_origin='explicit',conditions=cond or [],answer_set_status='partial'))
def edge(k,ii,x,y,rel='support',editorial=False,u=None):return rec(k,'edges',ii,dict(source_id=x,target_id=y,relation=rel,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[x,y],u,'editorial_inference' if editorial else 'source_paraphrase')
def at(k,ii,surface,candidates,role,scope,chain=None,u=None):return rec(k,'attributions',ii,dict(surface=surface,candidates=candidates,role=role,scope=scope,transmission_chain=chain or []),u=u)
def prev(k):return 'ar.e3.b011.context.'+k
replacements={}
def supersede(oid,key,changes):
 n={k:copy.deepcopy(v) for k,v in old[oid].items() if k not in ['release_state','review_state','ml_eligible']};n.update(id=prefix+key,supersedes=oid);n['content'].update(changes);p['records'].append(n);replacements[oid]=n['id'];return n
n=supersede('ar.e3.b011.woman_structure','woman_closed',dict(boundary='closed',title='Condemned woman, death order, rescue and alternative hair explanations; closes before chapter colophon'));n['evidence'] += [ev(i) for i in range(210,226)]
supersede(prev('nahman_shmuel'),'nahman_shmuel_literal',dict(surface='א"ר נחמן אמר שמואל'))
supersede(prev('yosi_hanina'),'yosi_hanina_literal',dict(surface="ר' יוסי בר' חנינא"))
rec('chapter_end','structure',[226],dict(title='End of הכל מעריכין chapter colophon',primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
rec('valuation_structure','structure',[227,228,229],dict(title='Minimum and maximum valuation, means assessment and Meir/Sages dispute; continues through 8a4',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference')
# Existing context proposals are retained after fresh source reading. Add omissions, literal speakers and dialectical links.
at('shmuel_authority',[212],'אמר שמואל',['Shmuel'],'quoted_authority','Rescue statement transmitted by Rav Nahman; not a statement of Rav himself')
cut=cl('cutting_dead_flesh',[212,213],'The obviousness challenge treats the incision as cutting dead flesh.','anonymous challenge premise',cond=['Woman has died during labor on Shabbat'],status='Rabbah responds that transporting the knife through public domain is the novelty')
edge('cutting_obviousness',[212,213],cut,prev('rescue_obvious_q'))
edge('doubt_challenges_transport',[213,214],prev('doubt_q'),prev('knife_public'),'objection',u=['Challenge to novelty, not rejection of rescue rule.'])
priorlife=cl('rubble_prior_life',[215],'The hypothetical distinction grants the rubble victim a prior presumption of life.','anonymous hypothetical',cond=['Rubble comparison214'],mode='hypothetical',status='Proposed distinction fails to bar rescue of the fetus')
edge('prior_life_distinction',[215],priorlife,prev('no_prior_life_hyp'),'distinction')
at('rav_hair',[216,217],'אמר רב',['Rav'],'speaker','Give-hair declaration and wig explanation; Rav himself')
at('nahman_alternative',[222],'א"ר נחמן',['Rav Nahman'],'speaker','Alternative prohibition timing; source223/225 associates supporting tradition with Rav Nahman bar Yitzhak',u=['Source naming variation unresolved; do not silently add bar Yitzhak to222.'])
at('levi',[223],'תני לוי',['Levi'],'transmitter','Recites support for Rav and for Rav Nahman bar Yitzhak',['Levi'],u=['Quoted baraitot remain anonymous authorities.'])
at('rav_support',[223],'כוותיה דרב',['Rav'],'quoted_authority','Rav branch supported by Levi baraita')
at('nahman_yitzhak_support',[223,225],'רב נחמן בר יצחק',['Rav Nahman bar Yitzhak'],'quoted_authority','Support tradition;223 has abbreviation דר"נ בר יצחק and225 full name',u=['Full surface anchored225;223 abbreviation preserved in evidence.'])
wigq=q('wig_inference_q',[217,218],'How can the attached-wig inference be settled when Yosi bar Hanina asks about righteous women’s hair?',['Interpretative challenge from cited inquiry'])
edge('wig_inquiry_objection',[217,218],wigq,prev('attached_no_declaration'),'objection')
edge('configuration_answer',[218,219,220],prev('attached_case'),wigq,'answer')
own=cl('own_body_analogy',[221],'The animal analogy would require the woman clause to refer to her own body.','Rav Nahman bar Yitzhak',mode='challenged',status='Objection to Rav wig explanation; alternative222 responds')
edge('own_body_basis',[221],own,prev('analogyq') if prev('analogyq') in old else prev('animal_analogy_q'))
trivial=q('dead_prohibition_obvious',[224],'Is the prohibition of benefit from a dead person not obvious?',['Levi baraita223 explanation'])
edge('dead_wording_challenge',[223,224],trivial,prev('levi_rav'),'objection',u=['Questions baraita explanatory novelty, not its requested gift rule.'])
edge('ornament_answer',[224],prev('dead_ornaments'),trivial,'answer')
nohairdeath=cl('hair_not_changed_by_death',[222,225],'In the alternative branch, the woman’s hair remains permitted despite the death that prohibits her body.','alternative baraita explanation',cond=['Alternative to Rav wig branch'],status='Inference from permission and distinction; not harmonized with Rav',u=['Explanatory inference; source states timing distinction and permission without expressly saying hair does not die.'])
edge('alternative_permission_reason',[222,225],prev('woman_death'),prev('woman_hair_alternative'),'support',True,u=['Inference explaining juxtaposed timing; hair’s lack of death is not an explicit source quotation.'])
# New chapter Mishnah and its adjacent interpretation (context only230–240).
minimum=cl('minimum',[227,229],'A valuation payment is not less than one sela.','anonymous Mishnah and Gemara',cond=['Valuation assessment, not general monetary vow'])
maximum=cl('maximum',[227,230],'A valuation payment is not more than fifty sela.','anonymous Mishnah and Gemara',cond=['Maximum of statutory valuation schedule'])
paid=cl('paid_sela_enriched',[227],'One who paid a sela and subsequently became wealthy owes nothing further.','anonymous Mishnah',cond=['Completed minimum payment before enrichment'])
under=cl('under_sela_enriched',[227],'One who paid less than a sela and subsequently became wealthy pays fifty sela.','anonymous Mishnah',cond=['Source’s stated fifty-sela case','Prior payment below minimum did not discharge obligation'],u=['Do not generalize fifty to every age/sex valuation category.'])
meir=cl('meir_one',[228],'With five sela available, Rabbi Meir says to give only one.','Rabbi Meir',cond=['Five sela means-assessment case'])
sages=cl('sages_all',[228],'With five sela available, the Sages say to give all five.','Sages',cond=['Five sela means-assessment case'])
repeat=cl('repeated_bounds',[228,240],'The repeated minimum/maximum formula permits intermediate sums and is read as the Sages’ anonymous rule.','anonymous Mishnah explained by Gemara240',cond=['Repeated formula; intermediate sums between one and fifty'],status='Context240 explanation; does not erase Rabbi Meir’s named position')
at('meir',[228],'ר"מ',['Rabbi Meir'],'speaker','Mishnah five-sela case');at('sages',[228],'וחכמים',['Sages'],'speaker','Mishnah five-sela case')
minq=q('minimum_basis_q',[229],'What is the source of the minimum of one sela?')
verse=cl('minimum_verse',[229],'וכל ערכך יהיה בשקל הקדש is interpreted as requiring every valuation to be at least a shekel.','anonymous Gemara verse exposition')
edge('minimum_answer',[229],verse,minq,'answer');edge('minimum_support',[227,229],verse,minimum)
edge('meir_sages_dispute',[228],sages,meir,'objection',True)
maxverse=cl('context.maximum_verse',[230],'The written fifty supplies the maximum.','anonymous exposition');edge('context.maximum_support',[227,230],maxverse,maximum)
mq=q('context.meir_basis_q',[231],'What is Rabbi Meir’s reason?')
either=cl('context.meir_either',[231],'Fifty and shekel are read as either fifty or one shekel.','Rabbi Meir as explained by anonymous Gemara')
edge('context.meir_answer',[231],either,mq,'answer');edge('context.meir_reason',[228,231],either,meir)
means=cl('context.sages_means',[232],'The Sages read the shekel as minimum and אשר תשיג יד הנודר as requiring his available means.','Sages as explained by Gemara',cond=['His hand can attain this amount'])
edge('context.sages_reason',[228,232],means,sages)
noder=cl('context.meir_noder',[233],'Rabbi Meir uses the means verse for the vower’s means rather than the person valued.','Rabbi Meir as explained by Gemara')
implicit=cl('context.sages_implicit',[233],'The Sages answer that available means are also implicitly learned from that verse.','Sages as explained by Gemara')
edge('context.verse_use',[232,233],noder,means,'objection',True);edge('context.implicit_answer',[233],implicit,noder,'answer')
# Notes are source-specific omission checks; never counted outside authorized cores.
notes={
210:('Death-order distinction continues prior inheritance challenge.','Anonymous explanation.','Natural death fetus first, weaker vitality/death-droplet imagery; execution mother first.','Answers207 death-order challenge.','Death modes distinct; source physiology only.','Qualification, answer and distinction retained.','Keep death-droplet image and mode restriction; no modern medical validation.'),
211:('Narrated movement objection and tail analogy.','Anonymous narrative and answer.','Three movements do not prove life; lizard-tail comparison.','Movement challenges death-order account.','Observation versus interpretation distinguished.','Objection, basis and answer retained.','Movement count three and analogy preserved, no new attributed speaker.'),
212:('Labor-death Shabbat rescue statement and obviousness challenge.','Rav Nahman transmits Shmuel; literal א"ר abbreviation.','Bring knife, open abdomen and remove fetus after woman dies during labor.','Why is cutting a dead body non-obvious?','Shmuel authority, Nahman reporter; historical procedural source.','Obviousness and later public-domain qualification.','Labor/death/Shabbat conditions; do not turn into current clinical advice.'),
213:('Continuation of dead-flesh challenge; knife transport answer.','Rabbah, source רבה.','Cutting dead flesh premise; novelty is public-domain knife transport.','Completes212 challenge.','Rabbah not Rava; retains source circumstance.','Premise supports question; answer qualifies rescue.','Do not omit dead-flesh premise or public-domain restriction.'),
214:('Previously taught doubtful rescue objection.','Anonymous question cites Mishnah.','Rubble removed despite presence, life and gentile/Israelite doubts.','What novelty in overriding Shabbat for doubtful life?','Quoted rescue case distinguished from new fetal case.','Mishnah basis and novelty objection.','All three uncertainty axes retained in quoted evidence and source claim.'),
215:('Rejected prior-life-presumption distinction.','Anonymous hypothetical and קמ״ל.','Rubble victim has prior life presumption, fetus lacks it; proposed denial rejected.','Answers why fetal rescue needed teaching.','Hypothetical prohibition not final law.','Distinction and rescue correction retained.','Preserve novelty without asserting no fetal life; final permission unchanged.'),
216:('Hair lemma, benefit challenge, Rav declaration answer and hand objection.','Rav explicit; anonymous hand question.','Give hair to daughter declaration; hand counterexample.','Why permitted? Would giving hand declaration help?','Rav branch not unqualified own-hair permission.','Answer and objection, later wig answer.','Keep daughter/request condition; both questions and Rav identity.'),
217:('Rav wig specification and no-declaration implication.','Rav himself.','Wig; absent declaration attached wig deemed body and prohibited.','Answers hand objection, implication challenged218.','Attached condition clarified220.','Answer, qualification and subsequent challenge.','Do not generalize all detached wigs or merge alternative own-body branch.'),
218:('Righteous-women hair inquiry challenges inference.','Literal ר\' יוסי בר\' חנינא, not expanded quotation.','Cited uncertainty about righteous women hair.','What is righteous women hair status; how settled here?','Question remains distinct from anonymous challenge use.','Objection and configurations219–220.','Preserve textual inquiry; do not invent surrounding city context absent this excerpt.'),
219:('Rava configuration distinction with parenthetical variant.','Rava source רבא.','Wig hanging on peg configuration.','Explains cited inquiry, not new independently named question.','Parenthetical (לא) unresolved.','Distinction to attached case220.','No silent textual emendation or Rabbah/Rava merger.'),
220:('Attached wig and declaration resolution.','Anonymous clarification of Rav branch.','Attached wig; declaration permits, absent declaration body prohibition.','Answers challenge218.','Conditioned Rav account.','Configuration answer and qualification.','Both declaration branches represented.'),
221:('Animal analogy objection to wig.','Rav Nahman bar Yitzhak.','Analogy suggests woman own body, like animal.','Should woman clause also concern own body?','Objection prompts alternative222.','Analogy basis and objection.','Do not label Rav and Shmuel dispute from nearby names.'),
222:('Alternative prohibition timing.','Literal א"ר נחמן; later support names bar Yitzhak.','Woman death prohibits body; animal final judgment prohibits it.','Answers own-body analogy.','Alternative to Rav wig, naming variation unresolved.','Answer and distinction; explanatory support inferred.','No harmonization of names or alternatives; inferred hair rationale qualified.'),
223:('Levi transmits support for both branches; Rav baraita.','Levi transmitter, Rav and Nahman bar Yitzhak supported authorities.','Requested hair given before death, not after; dead prohibited.','Wording obviousness follows224.','Rav support interpreted as ornaments224.','Support for Rav declaration;224 qualifier.','Both support notices retained, no invented named baraita author.'),
224:('Obviousness question and ornaments correction.','Anonymous question and clarification.','Prohibition here concerns ornaments of dead.','Is dead-person prohibition not obvious?','Refines Levi baraita rationale.','Question/answer and qualification.','Do not omit explicit פשיטא or treat ornaments as all hair branches.'),
225:('Supporting baraita for alternative branch.','Anonymous baraita supports Rav Nahman bar Yitzhak.','Dead woman hair benefit; executed animal prohibited; distinct prohibition events.','Asks difference and supplies timing distinction in baraita.','Alternative remains alongside Rav, no global adjudication.','Distinction and qualification of Mishnah hair permission.','Woman dead vs animal executed conditions; repeated occurrence kept.'),
226:('Explicit chapter-ending colophon.','Editorial chapter colophon.','No legal proposition in colophon.','No question after source pass.','No attributed legal position.','No argumentative edge in colophon.','Retain original position and markup; chapter end not empty page.'),
227:('New Mishnah minimum/maximum and enrichment examples.','Anonymous Mishnah.','One minimum, fifty maximum; paid one then rich owes no more; below one then rich pays fifty.','No explicit question in this Mishnah segment.','Separate payment/enrichment cases.','Verse support later229–230.','Four rules and temporal payment conditions; fifty case not universal age/sex value.'),
228:('Five-sela named dispute and repeated bounds.','Rabbi Meir versus Sages.','Meir only one, Sages all five; repeated minimum/maximum.','No explicit question here; reasons231–233.','Actual explicit dispute, anonymous repetition read as Sages240.','Modeled opposition and distinct verse reasons.','Do not merge repeated formula occurrence or erase named minority.'),
229:('Gemara asks source of minimum.','Anonymous verse exposition.','Every valuation at least shekel from וכל ערכך.','Whence minimum?','Statutory valuation minimum.','Verse answer and support.','Minimum only; max explanation230 context does not earn credit.')}
q('alternative_difference_q',[225],'What is the difference between the dead woman’s hair and the executed animal?')
edge('alternative_difference_answer',[225],prev('woman_death'),prefix+'alternative_difference_q','answer')
for i in range(210,230):
 st,att,claims,ques,pos,ed,recon=notes[i];rec('utterance'+str(i),'utterances',[i],dict(textual_voice=att,discourse_role=st,composition='composite'));at('frame'+str(i),[i],seg[i]['text'],[],'anonymous','Segment framing distinct from named voices: '+att)
live={k:v for k,v in old.items() if k not in replacements};live.update({x['id']:x for x in p['records']})
for x in old.values():assert not set(replacements).intersection(x['links']), 'Unexpected dependency'
for c in base['coverage']:
 if set(replacements).intersection(c['record_ids']):
  d={k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'};d['record_ids']=[replacements.get(k,k) for k in d['record_ids']];p['coverage'].append(d)
observations=[]
for i in range(210,230):
 st,att,claims,ques,pos,ed,recon=notes[i];layers=dict(structure=st,utterances=st+' '+att,claims=claims,attributions=att,questions=ques,positions=pos,edges=ed,reconciliation=recon);observations.append(dict(ordinal=i,ref=seg[i]['ref'],segment_id=seg[i]['id'],source_index=seg[i]['source_index'],evidence=ev(i),layers=layers))
 for layer in r.LAYERS:
  ids=[k for k,x in live.items() if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==seg[i]['id'] for e in x['evidence'])];p['coverage'].append(dict(segment_id=seg[i]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=layers[layer]+' Context read202–241; core only210–229.'))
r.immutable(out/'INITIAL_PROPOSAL.json',r.encoded(p));candidate=r.validate_apply(base,p,src,j);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph];r.immutable(out/'CANDIDATE.json',r.encoded(candidate))
r.immutable(out/'AUTHORIZATION.json',ap.read_bytes());r.immutable(out/'PINS.json',r.encoded(dict(base_snapshot_sha256=a['base_snapshot_sha256'],proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(candidate)),owner=r.read(job/'OWNER.json'),source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],active_run=active,authorization_sha256=r.sha(ap.read_bytes()),independent_reading_seen=False,canonical_submission=False,producer_execution_agent='/root/arakhin_block01_producer',semantic_start_utc='2026-12-06T18:28:17.056059+00:00',telemetry='Agent path only; model/session ID and compute usage unknown')))
r.immutable(out/'PRODUCER_SOURCE_OBSERVATIONS.json',r.encoded(dict(core_observations=observations,source_sha256=j['source_sha256'],context_read_ordinals=list(range(202,242)),independent_review=False)))
r.immutable(out/'DIFF.json',r.encoded(dict(new_core_count=20,new_coverage_cells=160,inherited_cells=len(p['coverage'])-160,replacements=replacements,open_tail=p['open_tails'],closure='Woman discussion closes225 before explicit chapter colophon226; valuation227–229 open in core, continuation read through240/nextMishnah241',preserved_all_prior_restrictions=True,independent_reading_seen=False)))
print(ph,r.sha(r.encoded(candidate)))
