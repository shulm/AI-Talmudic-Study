import copy,sys,datetime
from pathlib import Path
root=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner as r
out=Path(__file__).parent/'producer_v1';out.mkdir(exist_ok=True);job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');base=r.current(job);j,src=r.load(job);seg=list(src.values());old={x['id']:x for x in base['records'] if x['release_state']=='valid'}
ap=root/'research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/ARAKHIN_BLOCK02_ACTIVATION.json';a=r.read(ap);assert r.sha(ap.read_bytes())=='abc44e48f009d2143d03c487603c9b21e36b87282a98d849c90d32e71219f571';assert r.sha(r.encoded(base))==a['base_snapshot_sha256'];r.authorize(job,'L03/arakhin',3)
assert [s['id'] for s in seg[230:250]]==a['core_ids'];assert [s['text_sha256'] for s in seg[230:250]]==a['core_text_sha256'];assert r.sha(Path(a['neutral_packet']['path']).read_bytes())==a['neutral_packet']['sha256']
active=r.read(root/'research/bavli_dataset_runs/ACTIVE_RUN.json');contract=r.read(root/active['contract_path']);assert r.sha((root/active['contract_path']).read_bytes())==active['contract_sha256']
for f,h in contract['production_files'].items():assert r.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/arakhin',epoch=3,execution=dict(route='interactive_agent',agent_id='/root/arakhin_block01_producer',model_id=None),records=[],coverage=[],open_tails=['ar.e3.b013.toah_structure']);prefix='ar.e3.b013.'
helpers=Path('F:/Sefaria_QA/resume_20261206/wave_queues/Arakhin/block_01/returned_artifacts/build_producer.py').read_text(encoding='utf-8');exec(helpers[helpers.index('def ev(i)'):helpers.index('def prev(k)')])
def prev(k):return 'ar.e3.b012.'+k
oid=prev('valuation_structure');n={k:copy.deepcopy(v) for k,v in old[oid].items() if k not in ['release_state','review_state','ml_eligible']};n.update(id=prefix+'valuation_closed',supersedes=oid);n['content'].update(boundary='closed',title='Valuation bounds, available means and sequential/simultaneous pledges; closed at repeated-formula explanation');n['evidence'] += [ev(i) for i in range(230,241)];p['records'].append(n)
rec('toah_structure','structure',list(range(241,250)),dict(title='Uncertain menstrual cycle opening, day table and its interpretation; continues beyond core',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference')
# Freshly checked inherited230–233 claims retained; fill source voices, split propositions and rhetorical challenge.
at('meir_reason',[231],'דר"מ',['Rabbi Meir'],'quoted_authority','Anonymous Gemara explains Rabbi Meir’s five-sela rule')
at('sages_reason',[232],'ורבנן',['Sages'],'quoted_authority','Anonymous Gemara explains Sages’ minimum and available-means readings')
at('meir_reply',[233],'ור"מ',['Rabbi Meir'],'quoted_authority','Vower versus valued-person reading attributed in anonymous exposition')
at('sages_reply',[233],'ורבנן',['Sages'],'quoted_authority','Anonymous rhetorical rejoinder on available means')
sq=q('sages_implicit_question',[233],'Does the vower-means wording not itself imply taking from him when his means suffice?',['Sages reply to Rabbi Meir’s narrower verse use'])
edge('sages_question_basis',[233],prev('context.sages_implicit'),sq,'answer')
edge('sages_question_objection',[233],sq,prev('context.meir_noder'),'objection',u=['Challenges exclusive use of verse, not denial of vower/valued-person distinction.'])
minreading=cl('sages_min_reading',[232],'The shekel text requires every valuation to be no less than a shekel.','Sages as explained by anonymous Gemara',cond=['Reply to Meir either-fifty-or-shekel reading'])
meansreading=cl('sages_available_reading',[232],'When he has funds, אשר תשיג יד הנודר calls for what his hand can attain.','Sages as explained by anonymous Gemara',cond=['Actual available means'])
edge('sages_min_distinction',[231,232],minreading,prev('context.meir_either'),'objection',True)
edge('sages_five_reason',[228,232],meansreading,prev('sages_all'))
# Sequential obligations distinct from simultaneous unresolved question.
first=cl('four_second_one_first',[234],'If he has five sela, pledges his valuation and then pledges it again, giving four to the second obligation and one to the first discharges both.','Rav Adda bar Ahava',cond=['Two successive ערכי עלי declarations','Five sela initially','Four to second before one to first'])
at('adda_ruling',[234],'א"ר אדא בר אהבה',['Rav Adda bar Ahava'],'speaker','Successive pledges and second-first payment order')
why=q('sequential_why',[235],'Why does four to the second and one to the first discharge both?')
creditor=cl('later_creditor',[235],'A later creditor who collects first retains what was collected.','anonymous explanation',cond=['Applied to sequential valuation obligations'])
edge('creditor_answer',[235],creditor,why,'answer');edge('creditor_support',[234,235],creditor,first)
encumbered=cl('first_encumbrance',[236],'When four is paid to the second obligation, the funds are encumbered to the first.','anonymous explanation',cond=['Second payment made first in234'])
noleft=cl('first_payment_means',[236],'When he subsequently pays the first obligation, he no longer has the other funds.','anonymous explanation',cond=['Four already collected by second obligation'])
edge('encumbrance_explanation',[234,236],encumbered,first);edge('remaining_means_explanation',[234,236],noleft,first)
secondyes=cl('reverse_second_discharged',[237],'If four is paid to the first and one to the second, the second obligation is discharged.','continuation without renewed named attribution',cond=['Reverse payment order','Five sela originally'],status='Continuation of Adda report; scope of named attribution beyond234 not reasserted')
firstno=cl('reverse_first_not_discharged',[237],'In that order the first obligation is not discharged.','continuation without renewed named attribution',cond=['Four to first, one to second'])
allenc=cl('all_first_encumbered',[237],'All five were encumbered to the first obligation.','anonymous rationale',cond=['Reason first payment of four does not discharge first'])
edge('all_encumbrance_reason',[237],allenc,firstno);edge('order_distinction',[234,237],firstno,first,'distinction')
simq=q('simultaneous_question',[238],'With five sela and two valuations pledged simultaneously, how are funds assigned?',['Single simultaneous שני ערכי עלי declaration'])
at('adda_question',[238],'בעי רב אדא בר אהבה',['Rav Adda bar Ahava'],'speaker','Simultaneous pledge inquiry; explicit תיקו')
equal=cl('simultaneous_equal',[238],'One possibility is that simultaneous pledges seize equally, allowing two and a half sela to each.','question’s first alternative',cond=['Five sela','Simultaneous two valuations'],mode='hypothetical',status='Unresolved alternative; תיקו')
whole=cl('simultaneous_whole',[238],'The other possibility is that all five are available for each obligation.','question’s second alternative',cond=['Same simultaneous case'],mode='hypothetical',status='Unresolved alternative; no distribution adjudicated')
edge('equal_option',[238],equal,simq,'answer',u=['Proposed alternative only, not accepted answer.']);edge('whole_option',[238],whole,simq,'answer',u=['Proposed alternative only; תיקו.']);edge('simultaneous_unresolved',[238],equal,whole,'unresolved_outcome')
rq=q('repeat_question',[239],'Why is the minimum/maximum formula repeated?',['Repeated Mishnah formula228'])
interlow=cl('more_than_sela',[240],'The lower bound excludes less than one sela but permits more than one.','anonymous Gemara',cond=['Interpretation of repeated formula'])
interhigh=cl('less_than_fifty',[240],'The upper bound excludes more than fifty but permits less than fifty.','anonymous Gemara',cond=['Interpretation of repeated formula'])
anon=cl('anonymous_sages',[240],'The anonymous repeated formula follows the Sages.','anonymous Gemara',cond=['Intermediate sums allowed'],status='Identifies this anonymous formulation; does not remove Meir’s explicit earlier view')
for key,c in [('lower',interlow),('upper',interhigh),('identification',anon)]:edge('repeat_'+key,[239,240],c,rq,'answer')
edge('anonymous_identification',[228,240],anon,prev('repeated_bounds'),'local_resolution')
# Toah table: preserve technical petach, reported impure days, and context255 clarification.
low=cl('petach_min',[241],'For a woman uncertain of her cycle, the petach is not less than seven days.','anonymous Mishnah',cond=['Technical cycle-opening calculation'],u=['Petach is not simply a waiting period for immediate permissibility;255 distinguishes restoration to menstrual status/opening.'])
high=cl('petach_max',[241],'For that uncertain-cycle case, the petach is not more than seventeen days.','anonymous Mishnah',cond=['Same technical petach calculation'],u=['No modern or practical ruling inferred.'])
at('table_baraita',[242],'ת"ר',[],'anonymous','Baraita enumerating reported impure-day counts and petach values')
table=[(242,1,17),(243,2,17),(244,3,17),(245,4,16),(246,5,15),(246,6,14),(247,7,13),(248,8,12),(249,9,11),(250,10,10),(250,11,9),(251,12,8),(252,13,7)]
cases={}
for i,days,opening in table:
 key=('context.' if i>249 else '')+'table_'+str(days)
 cases[days]=cl(key,[i],f'For the uncertain-cycle woman reporting {days} impure day(s), the stated petach is {opening} days.','quoted anonymous baraita',cond=[f'Reported {days} impure day(s)','Uncertainty about cycle position','Technical petach; context255 distinguishes immediate release'],status='Enumerated case, not independent universal waiting instruction')
 if i<=249:at('reported_voice_'+str(days),[i],seg[i]['text'],[],'anonymous','Baraita models woman’s reported impure days; hypothetical report, no named historical speaker')
# Read-only continuation through258, with explicit opening question and corrected sacrifice wording.
bounds=cl('context.table_bounds',[253],'No petach is shorter than seven or longer than seventeen.','baraita summary',cond=['Enumerated uncertain-cycle cases'])
edge('context.lower_bound',[241,253],bounds,low);edge('context.upper_bound',[241,253],bounds,high)
ask=q('context.seven_question',[254],'Why require all this calculation; let her count seven and be permitted?',['Challenge to petach table as if immediate release were the aim'])
at('context.adda_to_rabbah',[254],'אמר ליה רב אדא בר אהבה לרבה',['Rav Adda bar Ahava'],'speaker','Asks Rabbah about counting seven',u=['Rabbah is addressee; do not turn into Rav/Rava.'])
release=cl('context.seven_proposal',[254],'The challenge proposes counting seven and becoming permitted.','Rav Adda bar Ahava',mode='hypothetical',status='Question rests on a different aim from the table;255 clarifies')
restore=cl('context.restore_cycle',[255],'The discussion concerns restoring her to menstrual status and her petach.','reply to Rav Adda, contextually Rabbah',cond=['Purpose of table, rather than merely permission after seven'],u=['Answer says אמר ליה without repeating name; recipient in254 supplies contextual candidate.'])
at('context.reply',[255],'אמר ליה',['Rabbah'],'speaker','Contextual attribution from addressee254; name not repeated',u=['Contextual attribution, not literal name quotation.'])
edge('context.seven_basis',[254],release,ask);edge('context.table_question',[241,254],ask,high,'objection',u=['Questions purpose of table, not a rejection of bounds.']);edge('context.restore_answer',[255],restore,ask,'answer')
for key,c in [('minimum',low),('maximum',high)]:edge('context.restore_'+key,[241,255],restore,c,'qualification')
initial=cl('context.initial_zavot_wording',[256],'The initial baraita wording calls all uncertain women zavot who bring a sacrifice that is not eaten, except petach seven/eight cases where it is eaten.','initial baraita wording',mode='challenged',status='257 challenges universal wording;258 restricts to zavot who are uncertain')
allq=q('context.all_zavot_q',[257],'Are all women uncertain of their cycle zavot?')
onedayq=q('context.short_reports_q',[257],'Can one-day or two-day reports require a sacrifice?',['Objection to blanket initial wording'])
restricted=cl('context.corrected_sacrifice',[258],'Zavot who are uncertain bring a sacrifice which is not eaten, except petach seven/eight cases.','corrected baraita wording',cond=['Already zavot and uncertain; not every uncertain woman'])
exception=cl('context.edible_exception',[258],'Zavot whose petach is seven or eight bring a sacrifice that is eaten.','corrected baraita',cond=['Petach seven/eight exceptions','Restricted zavot population'])
for key,qq in [('all',allq),('short',onedayq)]:edge('context.sacrifice_objection_'+key,[256,257],qq,initial,'objection');edge('context.sacrifice_answer_'+key,[257,258],restricted,qq,'answer')
edge('context.wording_correction',[256,258],restricted,initial,'correction');edge('context.edible_qualification',[258],exception,restricted,'qualification')
notes={
230:('Continuation supplies maximum verse basis.','Anonymous verse exposition.','Written fifty establishes maximum.','No explicit question here; completes previous exposition.','Maximum does not change minimum or means dispute.','Inherited maximum-verse support.','Retain fifty bound and distinction from minimum229.'),
231:('Mishnah lemma and question on Meir reason.','Anonymous narrator attributes reasoning to Rabbi Meir.','Fifty/shekel read as alternative fixed sums.','Explicit מ״ט asks Meir reason.','Meir explanation, challenged by Sages reading next.','Inherited answer and rationale; later opposing reading.','Do not conflate Meir with anonymous speaker or final consensus.'),
232:('Sages respond with minimum and available means.','Anonymous exposition of Sages.','Shekel is minimum; available means from אשר תשיג יד הנודר.','No new explicit question; answers Meir reading.','Sages’ five-sela position supported.','Distinct minimum objection and available-means support.','Two verse uses split; condition available means retained.'),
233:('Meir verse-use reply and Sages rhetorical rejoinder.','Anonymous exposition assigns respective arguments to Meir and Sages.','Vower means not valued-person means; Sages infer collection when able.','Explicit לאו ממילא rhetorical question retained.','Alternative verse uses, no invented retraction.','Objection to exclusive use and rhetorical answer.','Vower versus valued person and implicit availability inference both preserved.'),
234:('Sequential two-pledge ruling.','Literal א"ר אדא בר אהבה names Rav Adda bar Ahava.','Five funds; four to second then one to first discharges both.','No explicit question here; why follows235.','Sequential pledges, unlike simultaneous238.','Reasons235–236 support exact order.','Both declarations and payment order retained; no generalized allocation rule.'),
235:('Explicit why and later-creditor rule.','Anonymous explanatory voice.','Later creditor collecting first retains collection.','Explicit מ״ט asks basis of234.','Applied reason, not newly named ruling.','Answer and support links.','Distinguish rule from chronological facts in236.'),
236:('Two payment-time explanations.','Anonymous continuation.','Funds encumbered to first when second paid; other funds absent when first paid.','No explicit question in this segment.','Different times; not contradictory encumbrance assertions.','Both explanations support234.','Keep encumbrance and later resources separate.'),
237:('Reverse payment-order contrast.','Continuation without renewed named attribution; anonymous rationale.','Four first and one second: second discharged, first not; all encumbered to first.','No explicit question in this segment.','Reverse order differs from234.','Reason and contrast, no contradiction between different cases.','Split two outcomes and reason; do not give both discharge.'),
238:('Simultaneous pledge inquiry with תיקו.','Rav Adda bar Ahava explicitly asks.','Equal two-and-half allocation versus all five available to each.','Explicit simultaneous-case question.','Both alternatives hypothetical, unresolved.','Alternative answers marked provisional; unresolved outcome edge.','Retain simultaneous condition, numeric amounts and תיקו; no chosen answer.'),
239:('Repeated formula lemma questioned.','Anonymous Gemara.','Quoted bounds occurrence, explanation next240.','Explicit why repetition needed.','Question about wording, not rejection of bounds.','Answers supplied240.','Keep repeated occurrence and explicit question.'),
240:('Repeated bounds interpreted and anonymous Mishnah aligned.','Anonymous Gemara.','More than one and less than fifty allowed; anonymous formula follows Sages.','Answers239.','Named Meir earlier preserved, not retracted.','Three explanatory answers and identification.','Separate lower/upper intermediate allowance and Sages identification.'),
241:('New Mishnah on technical petach bounds.','Anonymous Mishnah.','Petach minimum seven and maximum seventeen.','No explicit question in Mishnah; challenge254 context.','Uncertain cycle; not immediate permission wait.','Context summary and purpose qualification.','Both bounds retained;255 meaning restriction required.')}
for i in range(242,250):
 pairs=[(d,o) for ii,d,o in table if ii==i];formula='; '.join(f'{d} impure days -> petach {o}' for d,o in pairs)
 notes[i]=('Baraita enumerated uncertain-cycle case(s).','Anonymous baraita with modeled first-person woman report.',formula+'.','No explicit question in this table row.','Conditioned table case(s); technical petach, not automatic permission after this count.','No explicit argument relation in isolated row; purpose255 qualifies table context.','Retain exact reported days/petach mapping: '+formula+'. '+('Two separate cases share original segment246.' if i==246 else 'Do not merge adjacent source rows.'))
for i in range(230,250):
 st,att,claims,ques,pos,ed,recon=notes[i];rec('utterance'+str(i),'utterances',[i],dict(textual_voice=att,discourse_role=st,composition='composite'));at('frame'+str(i),[i],seg[i]['text'],[],'anonymous','Narrative framing distinct from named voices: '+att)
live={k:v for k,v in old.items() if k!=oid};live.update({x['id']:x for x in p['records']})
for x in old.values():assert oid not in x['links']
for c in base['coverage']:
 if oid in c['record_ids']:
  d={k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'};d['record_ids']=[n['id'] if k==oid else k for k in d['record_ids']];p['coverage'].append(d)
observations=[]
for i in range(230,250):
 st,att,claims,ques,pos,ed,recon=notes[i];layers=dict(structure=st,utterances=st+' '+att,claims=claims,attributions=att,questions=ques,positions=pos,edges=ed,reconciliation=recon);observations.append(dict(ordinal=i,ref=seg[i]['ref'],segment_id=seg[i]['id'],source_index=seg[i]['source_index'],evidence=ev(i),layers=layers))
 for layer in r.LAYERS:
  ids=[k for k,x in live.items() if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==seg[i]['id'] for e in x['evidence'])];p['coverage'].append(dict(segment_id=seg[i]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=layers[layer]+' Context read227–261; core230–249 only.'))
for note in observations:
 for layer in r.LAYERS:
  cell=next(c for c in p['coverage'] if c['segment_id']==note['segment_id'] and c['layer']==layer);assert cell['rationale'].startswith(note['layers'][layer])
  if layer=='questions' and note['layers'][layer].startswith('No explicit question'):assert not cell['record_ids']
r.immutable(out/'INITIAL_PROPOSAL.json',r.encoded(p));candidate=r.validate_apply(base,p,src,j);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph];r.immutable(out/'CANDIDATE.json',r.encoded(candidate));r.immutable(out/'AUTHORIZATION.json',ap.read_bytes());r.immutable(out/'PINS.json',r.encoded(dict(base_snapshot_sha256=a['base_snapshot_sha256'],proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(candidate)),owner=r.read(job/'OWNER.json'),source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],active_run=active,authorization_sha256=r.sha(ap.read_bytes()),independent_reading_seen=False,canonical_submission=False,producer_execution_agent='/root/arakhin_block01_producer',semantic_start_utc='2026-12-06T19:11:00.740776+00:00',telemetry='Agent path only; separate session ID and compute usage unknown')))
r.immutable(out/'PRODUCER_SOURCE_OBSERVATIONS.json',r.encoded(dict(core_observations=observations,source_sha256=j['source_sha256'],context_read_ordinals=list(range(227,262)),independent_review=False)))
r.immutable(out/'DIFF.json',r.encoded(dict(new_core_count=20,new_coverage_cells=160,inherited_cells=len(p['coverage'])-160,superseded_structure=oid,successor_structure=n['id'],open_tail=p['open_tails'],rationale_notes_consistency_checked=True,prior_history_preserved=True,source_continuation='Valuation closes240 before newMishnah241; toah table extends250–253 and interpretation254–258, nextMishnah259; only230–249 core')))
template=Path('F:/Sefaria_QA/resume_20261206/wave_queues/Arakhin/block_01/returned_artifacts/producer_v4/verify_package.py').read_text();template=template.replace('block_01/returned_artifacts/producer_v4','block_02/returned_artifacts/producer_v1').replace('==230','==250').replace('ar.e3.b012.obs.','ar.e3.b013.obs.').replace("next_ref='Arakhin 7b:18'","next_ref='Arakhin 8a:14'");(out/'verify_package.py').write_text(template,encoding='utf-8');print(ph,r.sha(r.encoded(candidate)))
