import sys,pathlib,json
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
job=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/bavli_megillah');j,ss=r.load(job);old=r.current(job);br={x['ref']:x for x in ss.values()};recs=[]
def ev(ref):
 x=br['Megillah '+ref];return dict(segment_id=x['id'],start_char=0,end_char=len(x['text']),quote=x['text'])
def add(k,l,rs,c,links=[],u=[],origin='source_paraphrase'):
 id='mg29d_'+k;recs.append(dict(id=id,layer=l,evidence=[ev(x) for x in rs],content=c,origin=origin,uncertainty=u,links=links));return id
def cl(k,rs,p,mode='asserted',holder='anonymous Gemara',conds=[],u=[]):
 id=add('c_'+k,'claims',rs,dict(proposition=p,conditions=conds,scope='Altars, enduring sanctity, alternate transmissions and opening vayehi claim',assertion_mode=mode),u=u);add('p_'+k,'positions',rs,dict(holder_candidates=[holder],claim_id=id,question_id=None,conditions=conds,local_status=mode+' in specified version'),links=[id],u=u);return id
def q(k,rs,t):return add('q_'+k,'questions',rs,dict(formulation=t,question_origin='explicit',conditions=[],answer_set_status='unreviewed_alternatives'))
def e(k,rs,a,b,rel):return add('e_'+k,'edges',rs,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),links=[a,b])

out=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_next20_detached_20261202')
base='48e96c4e3cad6c86dfe097a72762d23baa90fe739557b5af876bddd51f268d46'
r.need(r.sha(r.encoded(old))==base,'base changed');r.authorize(job,'/root/bava_kamma_owner',2)
refs=['9b:'+str(i) for i in range(15,20)]+['10a:'+str(i) for i in range(1,12)]+['10b:'+str(i) for i in range(1,5)]
for k,rs,t,b in [('altars',refs[:3],'Great/small altar: Pesach-like fixed obligations','closed'),('sites',refs[3:6],'Shiloh/Jerusalem eating boundaries and later altar permission','closed'),('sanctity',refs[6:19],'Retracted Honio report and alternatives for enduring sanctity','closed'),('vayehi',refs[19:],'Opening vayehi maxim; later qualification outside authorized core','open_right')]:
 add('s_'+k,'structure',rs,dict(title=t,primary=True,boundary=b,legacy_ids=[]),origin='editorial_inference')
for ref in refs:
 add('u_'+ref.replace(':','_'),'utterances',[ref],dict(textual_voice='Mishnah, cited teachings or anonymous argument',discourse_role='comparison, report, inference, challenge, correction or version alternative',composition='composite'))
 add('a_'+ref.replace(':','_'),'attributions',[ref],dict(surface='anonymous frame',role='anonymous',candidates=[],scope='Unattributed narration and reasoning only; named voices below',transmission_chain=[]))
C15a=cl('altardifference',['9b:15'],'The Mishnah distinguishes the great altar from the small altar by Pesach offerings.',holder='anonymous Mishnah',u=['Pesach wording explicitly expanded to Pesach-like offerings next segment.'])
C15b=cl('vowed',['9b:15'],'Offerings that may be vowed or freely donated may be offered at the altar; those not so eligible may not.',holder='anonymous Mishnah',u=['Small/private-altar scope inferred from comparison and following communal qualification.'])
Q16=q('pesachonly',['9b:16'],'Only Pesach offerings, and nothing else?')
C16=cl('pesachlike',['9b:16'],'Read the difference as offerings like Pesach.');e('pesachchallenge',['9b:16'],Q16,C15a,'objection');e('pesachanswer',['9b:16'],C16,Q16,'answer');e('pesachcorrect',['9b:16'],C16,C15a,'correction')
Q17=q('author',['9b:17'],'Whose view is this?')
C17a=cl('shimon',['9b:17'],'The Mishnah is attributed to Rabbi Shimon.')
C17b=cl('communal',['9b:17'],'Rabbi Shimon says even the community offered only Pesach offerings and obligations with a fixed time.',holder='רבי שמעון')
C17c=cl('unfixed',['9b:17'],'Communal obligations without a fixed time were offered at neither altar.',holder='רבי שמעון',conds=['Obligation has no fixed time']);e('authoranswer',['9b:17'],C17a,Q17,'answer');e('shimonbasis',['9b:17'],C17b,C16,'support')
C18a=cl('shilohfood',['9b:18'],'At Shiloh lesser-sacred offerings and second tithe are eaten throughout the area from which it is visible.',holder='anonymous Mishnah')
C18b=cl('jerusalemfood',['9b:18'],'At Jerusalem those are eaten within the wall.',holder='anonymous Mishnah')
C19=cl('mostholy',['9b:19'],'At both sites the most-sacred offerings are eaten within the curtains.',holder='anonymous Mishnah')
C1a=cl('shilohpermission',['9b:19','10a:1'],'After Shiloh’s sanctity there is renewed altar permission.',holder='anonymous Mishnah')
C1b=cl('jerusalempermission',['10a:1'],'After Jerusalem’s sanctity there is no renewed altar permission.',holder='anonymous Mishnah')
C2a=cl('honio',['10a:2'],'Rabbi Yitzhak reports hearing that sacrifices may be offered at the house of Honio at the present time.',holder='רבי יצחק',u=['Initially reported teaching; denial and explicit retraction explanation follow10a:4–5. Not current practical guidance.'])
C2b=cl('notidolatry',['10a:2'],'The narrator explains the report as assuming the house of Honio is not an idolatrous temple.')
C2c=cl('temporary',['10a:2'],'The narrator also infers initial sanctification was effective for its time but not for the future.')
e('honioassumption',['10a:2'],C2b,C2a,'support');e('honiosanctity',['10a:2'],C2c,C2a,'support')
C3a=cl('restinheritance',['10a:3'],'The derivation identifies rest as Shiloh and inheritance as Jerusalem.')
C3b=cl('analogy',['10a:3'],'It compares inheritance to rest: as later permission follows Shiloh, later permission would follow Jerusalem.','hypothetical');e('analogy',['10a:3'],C3b,C2a,'support')
Q4=q('said',['10a:4'],'They ask Rabbi Yitzhak whether he said this.')
C4a=cl('denial',['10a:4'],'Rabbi Yitzhak denies saying it.',holder='רבי יצחק in reported dialogue');e('denial',['10a:4'],C4a,Q4,'answer');e('retraction',['10a:4','10a:5'],C4a,C2a,'retraction')
C4b=cl('ravaconfirms',['10a:4'],'Rava insists with an oath that Rabbi Yitzhak said it and that he learned it from him.',holder='רבא');e('ravaconfirms',['10a:4'],C4b,C4a,'objection')
Q5=q('whyretract',['10a:5'],'Why did he retract?')
C5a=cl('mari',['10a:5'],'Rav Mari objects from the Mishnah distinguishing renewed permission after Shiloh from no renewed permission after Jerusalem.',holder='רב מרי')
C5b=cl('othermishnah',['10a:5'],'An additional Mishnah says that arrival at Jerusalem prohibited the altars permanently, Jerusalem being the inheritance.',holder='cited Mishnah')
e('mariobjection',['10a:5'],C5a,C2a,'objection');e('otherobjection',['10a:5'],C5b,C2a,'objection');e('retractreason',['10a:5'],C5a,Q5,'answer')
C6a=cl('tannaiticproposal',['10a:6'],'The issue is proposed as tannaitic disagreement.','hypothetical')
C6b=cl('eliezercurtains',['10a:6'],'Rabbi Eliezer reports that rebuilding used curtains for sanctuary and courtyard, building the sanctuary from outside and courtyard from inside.',holder='רבי אליעזר')
C7a=cl('yehoshuasacrifice',['10a:7'],'Rabbi Yehoshua reports sacrificing although no Temple building stands.',holder='רבי יהושע')
C7b=cl('yehoshuafood',['10a:7'],'He reports eating most-sacred offerings without curtains, and lesser-sacred offerings and second tithe without a wall.',holder='רבי יהושע')
C7c=cl('yehoshuareason',['10a:7'],'His reason is that initial sanctification sanctified for its time and for the future.',holder='רבי יהושע');e('yehoshuareason',['10a:7'],C7c,C7a,'support');e('foodreason',['10a:7'],C7c,C7b,'support')
C7d=cl('eliezerno',['10a:7'],'The narrator infers Rabbi Eliezer denies future sanctity.','hypothetical',u=['Inference challenged next; not a settled Rabbi Eliezer position.']);e('eliezertannaim',['10a:7'],C7d,C6a,'support')
Q8a=q('ravina',['10a:8'],'Ravina asks Rav Ashi how that inference follows: perhaps both hold enduring sanctity and each reports only what he heard.')
C8a=cl('bothenduring',['10a:8'],'Ravina proposes that both hold initial sanctity enduring, and each reports his received teaching.','hypothetical','רבינא');e('ravinachallenge',['10a:8'],Q8a,C7d,'objection');e('bothenduring',['10a:8'],C8a,C7d,'correction')
Q8b=q('curtainswhy',['10a:8'],'If so, why did Rabbi Eliezer require curtains?')
C8b=cl('privacy',['10a:8'],'The reply proposes the curtains were merely for privacy.','hypothetical','רבינא continuation');e('privacy',['10a:8'],C8b,Q8b,'answer')
C9a=cl('replacementtannaim',['10a:9'],'The discussion replaces that evidence with the following tannaitic reports.');e('replacementtannaim',['10a:9'],C9a,C6a,'correction')
Q9=q('countcities',['10a:9'],'In Rabbi Yishmael bar Rabbi Yosei’s first report, why did the Sages enumerate these cities?')
C9b=cl('firstcities',['10a:9'],'His first report says returning exiles found these cities and sanctified them, while the original sanctities lapsed with the land’s loss.',holder='רבי ישמעאל ברבי יוסי in first report');e('firstcities',['10a:9'],C9b,Q9,'answer')
C9c=cl('firstinference',['10a:9'],'This first report implies sanctification for its time but not the future.');e('firstinference',['10a:9'],C9c,C9b,'qualification')
Q10a=q('onlycities',['10a:10'],'In the contrasting report, were these the only cities, given the verses listing sixty fortified cities?')
Q10b=q('secondcount',['10a:10'],'Why then did the Sages enumerate these cities?')
C10a=cl('secondwording',['10a:10'],'The second report initially says returning exiles found these cities and sanctified them.','hypothetical','רבי ישמעאל ברבי יוסי in second report',u=['The word sanctified is challenged and corrected to enumerated at10a:11–10b:1; preserve first wording.']);e('secondwording',['10a:10'],C10a,Q10b,'answer')
Q11=q('sanctified',['10a:11'],'Sanctified them?')
Qb1=q('noneeded',['10b:1'],'But this position says they did not require sanctification.')
Cb1=cl('enumerated',['10b:1'],'Correct the wording to they found these cities and enumerated them.');e('sanctifiedchallenge',['10a:11'],Q11,C10a,'objection');e('noneeded',['10b:1'],Qb1,C10a,'objection');e('enumerated',['10b:1'],Cb1,C10a,'correction');e('enumeratedanswer',['10b:1'],Cb1,Q11,'answer')
Cb2a=cl('traditioncities',['10b:2'],'The second report extends the laws to any city with ancestral tradition of a wall from Joshua son of Nun’s days, because initial sanctity endures.',holder='רבי ישמעאל ברבי יוסי in second report',conds=['Ancestral tradition of Joshua-era wall'])
Qb2=q('sameauthority',['10b:2'],'The two Rabbi Yishmael reports contradict each other.');e('sameauthority',['10b:2'],Cb2a,C9b,'objection');e('onlycitiesanswer',['10b:2'],Cb2a,Q10a,'answer')
Cb3a=cl('twotransmitters',['10b:3'],'One resolution gives two tannaim transmitting different versions of Rabbi Yishmael bar Rabbi Yosei.');e('twotransmitters',['10b:3'],Cb3a,Qb2,'answer')
Cb3b=cl('alternateauthor',['10b:3'],'Alternatively the latter teaching belongs to Rabbi Elazar bar Yosei.',u=['Alternative author reassignment, not an assertion both resolutions are simultaneously settled.']);e('alternateauthor',['10b:3'],Cb3b,Qb2,'answer')
Cb3c=cl('formerwall',['10b:3'],'Rabbi Elazar bar Yosei reads אשר לוא חומה to include a city that lacks a wall now but had one formerly.',holder='רבי אלעזר בר יוסי');e('formerwall',['10b:3'],Cb3c,Cb3b,'support')
Cb4=cl('vayehi',['10b:4'],'Rabbi Levi, alternatively Rabbi Yonatan, reports a tradition from the Great Assembly that every ויהי denotes distress.',holder='רבי לוי or רבי יונתן',u=['Explicit ואיתימא attribution unresolved. Opening broad maxim is narrowed by Rav Ashi at10b:11: ordinary ויהי can be either; ויהי בימי denotes distress. Outside-core continuation read, not extracted as another core.'])
for k,rs,name,role,scope,chain in [('shimon',['9b:17'],'רבי שמעון','position_holder','Fixed-time communal offerings',[]),('yitzhak',['10a:2','10a:4'],'רבי יצחק','speaker','Initial heard ruling and subsequent denial',[]),('rava',['10a:4'],'רבא','transmitter','Claims direct learning from Rabbi Yitzhak',['רבא','רבי יצחק']),('mari',['10a:5'],'רב מרי','speaker','Mishnah objection',[]),('eliezer',['10a:6'],'רבי אליעזר','speaker','Curtain rebuilding report; contrary sanctity is narrator inference',[]),('yehoshua',['10a:7'],'רבי יהושע','speaker','Sacrifice/eating without structures and reason',[]),('ravina',['10a:8'],'רבינא','speaker','Challenge addressed to Rav Ashi, not spoken by Rav Ashi',[]),('yishmael',['10a:9','10a:10','10b:2'],'רבי ישמעאל ברבי יוסי','quoted_authority','Two conflicting reports with later version/reassignment alternatives',[]),('elazar',['10b:3'],'רבי אלעזר בר יוסי','quoted_authority','Alternate source for former-wall teaching',[])]:
 add('named_'+k,'attributions',rs,dict(surface=name,role=role,candidates=[name],scope=scope,transmission_chain=chain))
add('named_vayehi','attributions',['10b:4'],dict(surface='רבי לוי ואיתימא רבי יונתן',role='transmitter',candidates=['רבי לוי','רבי יונתן'],scope='Alternative transmitter identity of Great Assembly tradition',transmission_chain=[]),u=['No serial Levi→Yonatan chain; alternative names retained.'])
add('assembly','attributions',['10b:4'],dict(surface='אנשי כנסת הגדולה',role='collective',candidates=['אנשי כנסת הגדולה'],scope='Attributed source of tradition through unresolved Levi/Yonatan transmitter',transmission_chain=[]))

notes={
'9b:15':'Mishnah offers Pesach contrast and vowed/donated general rule; Pesach exclusivity is corrected next, and altar scope follows communal/private contrast.',
'9b:16':'פסחים ותו לא is an explicit objection; אימא כעין פסחים expands the prior wording rather than a new independent ruling.',
'9b:17':'מני asks authorship; Rabbi Shimon permits communal fixed-time obligations and excludes unfixed obligations at both altars.',
'9b:18':'Shiloh visibility boundary and Jerusalem wall boundary govern lesser-sacred offerings and second tithe; declarative contrast without argumentative question.',
'9b:19':'Equal most-sacred eating boundary precedes an unfinished Shiloh-sanctity clause completed at10a:1; no independent question in this fragment.',
'10a:1':'Completes Shiloh permission and contrasts Jerusalem permanent prohibition; the sentence starts in previous daf, so no invented isolated opening.',
'10a:2':'Rabbi Yitzhak heard a Honio permission; anonymous קסבר twice supplies non-idolatry and nonenduring-sanctity assumptions; later denial/retraction retained.',
'10a:3':'Rest/Shiloh and inheritance/Jerusalem mapping supports analogy to later permission; this is derivational support, not an interrogative.',
'10a:4':'אמרת is question, לא denial, Rava oath testimony contradicts denial and claims direct learning; historical first report is not erased.',
'10a:5':'מאי טעמא asks reason for retraction; Rav Mari and another Mishnah oppose later Jerusalem permission, with both occurrences retained.',
'10a:6':'תנאי היא proposes disagreement and Rabbi Eliezer reports curtain construction; opposite enduring-sanctity position is only inferred next and challenged.',
'10a:7':'Rabbi Yehoshua allows sacrifice and two eating categories without structures due enduring sanctity; מכלל inference about Rabbi Eliezer remains provisional.',
'10a:8':'Ravina addresses Rav Ashi with ממאי and possible shared enduring-sanctity position; curtain necessity question answered by privacy, not named Rav Ashi speech.',
'10a:9':'Replacement tannaitic evidence: first Rabbi Yishmael report includes why enumerated, returnees sanctified, prior sanctity lapsed; inference distinct from quotation.',
'10a:10':'Contrasting Rabbi Yishmael report asks only these and why enumerate; sixty fortified cities proof retained, sanctified wording subsequently corrected.',
'10a:11':'Single-word קידשום is a challenge to previous wording, not a fresh affirmative sanctification claim; its reply crosses to10b:1.',
'10b:1':'Question says no sanctification needed; אלא corrects קידשום to מנאום. Bracketed הא remains verbatim in evidence.',
'10b:2':'Ancestral Joshua-era wall tradition extends all these laws, with enduring-sanctity reason; explicit contradiction between two Rabbi Yishmael reports follows.',
'10b:3':'Two alternatives: divergent tannaim under Rabbi Yishmael, or reassignment to Rabbi Elazar bar Yosei; former-wall verse supports latter, without collapsing alternatives.',
'10b:4':'Opening tradition has unresolved Levi/Yonatan transmitter and Great Assembly source. Broad ויהי rule later narrowed10b:11 after counterexamples10b:8–10; this core stays open.'}
coverage=[]
for ref in refs:
 sid=ev(ref)['segment_id']
 for layer in r.LAYERS:
  ids=[x['id'] for x in recs if (x['layer']==layer or layer=='reconciliation') and any(v['segment_id']==sid for v in x['evidence'])]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=notes[ref]+(' All seven preceding layer inventories cross-checked; qualifications retained.' if layer=='reconciliation' else ' '+layer+' source pass; '+('findings represented.' if ids else 'no additional feature of this layer in this exact segment.'))))
p=dict(schema_version=r.VERSION,tractate=j['tractate'],owner='/root/bava_kamma_owner',epoch=2,source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],execution=dict(route='interactive_agent',agent_id='/root/bava_kamma_owner',model_id=None),records=recs,coverage=coverage,open_tails=old['open_tails']+['mg29d_s_vayehi'])
proposal_path=out/'proposal.json';r.immutable(proposal_path,r.encoded(p));ph=r.sha(proposal_path.read_bytes())
candidate=r.validate_apply(old,p,ss,j);candidate['proposals']=old['proposals']+[ph];sh=r.sha(r.encoded(candidate));r.immutable(out/'candidate_snapshot.json',r.encoded(candidate))
from datetime import datetime,timezone
import hashlib
now=datetime.now(timezone.utc).isoformat()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
active=[x for x in candidate['records'] if x['release_state']=='valid']
hashes={x['id']:digest(x) for x in active}
obs=[]
for cell in coverage:
 if cell['layer']!='reconciliation' and cell['record_ids']:continue
 sid=cell['segment_id'];row=ss[sid];ref=row['ref'].replace('Megillah ','');layer=cell['layer'];in_scope=[x for x in active if any(v['segment_id']==sid for v in x['evidence'])]
 spans=[dict(segment_id=sid,start=0,end=len(row['text']),quote=row['text'])]
 matched={x['id']:hashes[x['id']] for x in in_scope if (layer=='reconciliation' or x['layer']==layer)}
 assessment=notes[ref]
 if not matched:
  absence={'questions':'No additional explicit interrogative or rhetorical challenge is present here; the source wording serves the statement/narrative/derivation described above.','claims':'This exact one-word segment is an interrogative challenge, not a further asserted proposition; the questioned wording and later correction are separate source occurrences.','positions':'This exact one-word challenge introduces no new authority-held proposition; the disputed earlier wording remains separately recorded.','edges':'These clauses state the institutional contrast or opening tradition; no further explicit argumentative link is asserted within this segment. Structural/source continuation is retained separately.'}
  assessment+=' '+absence.get(layer,'The source feature does not introduce another record for this layer.')
 finding=dict(kind='source_pass_observation',observer_id='/root/bava_kamma_owner',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,coverage_cell_sha256=digest(dict(cell,proposal_execution=p['execution'])),segment_id=sid,layer=layer,start=0,end=len(row['text']),quote=row['text'],observed_features=[notes[ref]],limitations='Producer source-based observation only; independent comparison, coordinator approval and admission remain pending. Boundary10b:4 depends on read-only continuation10b:5–12; alternative attributions and rejected readings are preserved in native uncertainty.',observations=[dict(observation_id='mg29d_obs_'+ref.replace(':','_')+'_'+layer,source_spans=spans,feature_kind='reasoning' if layer=='reconciliation' else 'other_explicit_source_feature',assessment=assessment,disposition='represented' if matched else 'not_applicable_to_layer',record_hashes=matched)],pass_disposition='complete_no_additional_omission')
 if layer=='reconciliation':finding.update(checked_layers=r.LAYERS[:-1],checked_record_hashes={x['id']:hashes[x['id']] for x in in_scope})
 path=out/'observations'/(ref.replace(':','_')+'_'+layer+'.json');r.immutable(path,r.encoded(finding));obs.append(dict(segment_id=sid,layer=layer,source_pass_evidence=dict(path=str(path.relative_to(out)).replace('\\','/'),sha256=r.sha(path.read_bytes()))))
observations=dict(kind='source_omission_pass',job_id='bavli_megillah',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,frozen_at=now,cells=obs,core_refs=['Megillah '+x for x in refs],reader_output_access='none',status='producer_observations_unapproved_pending_independent_comparison')
r.immutable(out/'production_observations.json',r.encoded(observations))
context_refs=['9b:14']+['10b:'+str(i) for i in range(5,13)]
context=[dict(ref='Megillah '+ref,**ev(ref)) for ref in context_refs]
deps=dict(kind='detached_dependency_inventory',base_snapshot_sha256=base,proposal_sha256=ph,candidate_snapshot_sha256=sh,frozen_at=now,core_ids=[ev(x)['segment_id'] for x in refs],core_refs=['Megillah '+x for x in refs],source_sha256=j['source_sha256'],new_records=[dict(record_id=x['id'],record_sha256=hashes[x['id']],layer=x['layer'],source_ids=sorted(set(v['segment_id'] for v in x['evidence'])),dependencies=sorted(set(x['links']+([x['content']['claim_id']] if x['layer']=='positions' else [])+([x['content']['source_id'],x['content']['target_id']] if x['layer']=='edges' else []))),uncertainty=x['uncertainty']) for x in recs],context_only_source_spans=context,context_requirements=[dict(core_ref='Megillah10b:4',continuation_refs=['Megillah10b:'+str(i) for i in range(5,13)],consequence='Do not release opening universal ויהי maxim as final general rule; Rav Ashi narrows at10b:11, after objections. No extra core coverage authorized.')],preserved_base_open_tails=old['open_tails'],added_open_tails=['mg29d_s_vayehi'],parallel_candidates=[dict(source='mg29d_c_jerusalempermission',target='mg29d_c_mari',type='same_mishnah_requoted_as_objection'),dict(source='mg29d_c_firstcities',target='mg29d_c_secondwording',type='contrasting_reports_same_authority_not_collapsed'),dict(source='mg29d_c_secondwording',target='mg29d_c_enumerated',type='explicit_wording_correction_original_retained')],canonical_mutation_authorized=False,independent_reader_output_access='none')
r.immutable(out/'dependencies.json',r.encoded(deps))
freeze=dict(kind='detached_producer_freeze',frozen_at=now,base_snapshot_sha256=base,proposal_sha256=ph,production_observations_sha256=r.sha((out/'production_observations.json').read_bytes()),dependency_inventory_sha256=r.sha((out/'dependencies.json').read_bytes()),candidate_snapshot_sha256=sh,authorization_sha256='7e3d95294b46ed4c97b60a0123abbd4eca69bb43f2ed45c6797777a17f98d02e',independent_reader_output_access='none',canonical_promotion=False,core_count=20)
r.immutable(out/'FREEZE.json',r.encoded(freeze));print(freeze)
