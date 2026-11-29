import copy,json,sys
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path(__file__).resolve().parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');base=runner.current(job)
assert runner.sha(runner.encoded(base))=='41c258e76698e2cd8e587cdefdc12ccb9136f5faba4c7b6073677007b8aa6fc6';runner.authorize(job,'/root/lead_l01_l03',1);j,src=runner.load(job);seg=list(src.values());old={r['id']:r for r in base['records'] if r['release_state']=='valid'}
coord=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');active=runner.read(coord/'research/bavli_dataset_runs/ACTIVE_RUN.json');contract=runner.read(coord/active['contract_path']);assert runner.sha((coord/active['contract_path']).read_bytes())==active['contract_sha256']
for f,h in contract['production_files'].items():assert runner.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='/root/lead_l01_l03',epoch=1,execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=[],coverage=[],open_tails=['tam011.incense_service_structure']);repl={}
def ev(i):
 s=seg[i];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def rec(k,l,inds,c,links=None,u=None,origin='source_paraphrase',sup=None):
 rid='tam011.'+k;r=dict(id=rid,layer=l,evidence=[ev(i) for i in inds],content=c,links=links or [],uncertainty=u or [],origin=origin)
 if sup:r['supersedes']=sup;repl[sup]=rid
 p['records'].append(r);return rid
def cl(k,inds,txt,holder='anonymous Gemara',cond=None,mode='asserted',u=None,sup=None):
 c=rec(k,'claims',inds,dict(proposition=txt,conditions=cond or [],scope='Local daily-offering procedure and source reports; not external historical validation',assertion_mode=mode),u=u,sup=sup)
 rec(k+'.p','positions',inds,dict(holder_candidates=[holder] if holder else [],claim_id=c,question_id=None,conditions=cond or [],local_status=mode+' at cited stage'),[c],u,sup=sup+'.p' if sup and sup+'.p' in old else None);return c
def q(k,inds,txt):return rec(k,'questions',inds,dict(formulation=txt,question_origin='explicit',conditions=[],answer_set_status='partial'))
def e(k,inds,a,b,rel='support'):return rec(k,'edges',inds,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),[a,b])
def at(k,inds,surface,who,scope,role='speaker',chain=None,u=None):return rec(k,'attributions',inds,dict(surface=surface,role=role,candidates=who,scope=scope,transmission_chain=chain or []),u=u)
def clean(r):return {k:copy.deepcopy(v) for k,v in r.items() if k not in ['release_state','review_state','ml_eligible']}




closed=clean(old['tam010.alexander_structure']);closed.update(id='tam011.alexander_closed',supersedes='tam010.alexander_structure');closed['evidence'] += [ev(i) for i in range(170,173)];closed['content']['boundary']='closed';p['records'].append(closed);repl['tam010.alexander_structure']=closed['id']
for k,inds,title,bound in [('teachings',[173,174],'Gehinnom alternatives and Torah/peace teachings','closed'),('heading1',[175],'Chapter-end heading','closed'),('prayers',[176,177],'Blessing and recitation sequence','closed'),('lotteries',[178,179],'Incense and limb lotteries; clothing','closed'),('vessels',[180,181,182,183,184],'Incense tools, coals and pesakhter uses','closed'),('signal',[185,186],'Magrefa signal and three uses','closed'),('heading2',[187],'Chapter-end heading','closed'),('incense_service_structure',[188,189],'Ascending, altar/menorah completion and ensuing incense service','open_right')]:rec(k,'structure',inds,dict(title=title,primary=True,boundary=bound,legacy_ids=[]),origin='editorial_inference')
roles={170:'Eden-spring inference in narrative',171:'Alternative journey reports, gate dialogue and object gift',172:'Eye interpretation, dust demonstration and verse',173:'Two Gehinnom location traditions',174:'Night Torah study and scholars’ peace teachings',175:'Chapter heading',176:'Single blessing and four recitations',177:'Three blessings and Sabbath outgoing-watch addition',178:'Newcomer incense lottery; limb lottery and alternative view',179:'Clothing removal and labelled storage windows',180:'Incense spoon and inner vessel begins',181:'Crossfolio heaped incense, lid and ornament',182:'Coal shovel exchange and scattered coals',183:'Sabbath covering; pesakhter capacity and two chains',184:'Three pesakhter uses',185:'Magrefa thrown and loudness report',186:'Three signal functions',187:'Chapter heading',188:'Ascent and inner-altar cleaner removes vessel/bows/exits',189:'Conditional western-lamp service and vessel removal'}
for i,role in roles.items():
 rec('u'+str(i),'utterances',[i],dict(textual_voice='Chapter heading' if i in [175,187] else 'Gemara narrative/teaching' if i<175 else 'Mishnah',discourse_role=role,composition='atomic' if i in [175,187] else 'composite'))
 if i not in [175,187]:at('frame'+str(i),[i],'anonymous framing',[],role,'anonymous')
# Prior010 narrative context170–172 is promoted unchanged, not replaced with a compressed retelling.
for oid in ['tam010.context.fish','tam010.context.eden_inference','tam010.context.face','tam010.context.gate','tam010.context.gate_reply','tam010.context.king_request','tam010.context.gulgalta','tam010.context.object_q','tam010.context.eye','tam010.context.eye_proof_q','tam010.context.dust','tam010.context.proverb']:assert oid in old
at('narrative_alexander',[170,171,172],'אמר ... אמר להון',['Alexander of Macedon'],'Continuing narrative dialogue from previous source unit; not independent historical identity evidence',u=['Speaker inferred from continuous narrative, not repeated proper name in each clause.'])
at('narrative_sages',[172],'לרבנן ... אמרי',['sages'],'Respond to object and proof questions, distinct from gate voices','speaker')
up=cl('gehinnom_above',[173],'The school of Elijah teaching places Gehinnom above the firmament.','school of Elijah',u=['Attributed cosmological teaching, not an empirical location assertion.'])
behind=cl('gehinnom_behind',[173],'Some say it is behind the mountains of darkness.','some say',u=['Alternative retained without forced harmonization.'])
at('elijah_school.a',[173],'תנא דבי אליהו',['school of Elijah'],'Location teaching','quoted_authority');at('gehinnom_some.a',[173],'וי״א',[],'Alternative location report','anonymous');e('gehinnom_alternative',[173],behind,up,'distinction')
night=cl('night_torah',[174],'Rabbi Hiyya teaches that one studying Torah at night has the Shekhinah opposite him.','Rabbi Hiyya',cond=['Studies Torah at night'])
nightverse=cl('night_verse',[174],'קומי רוני בלילה ... נכח פני ה׳ is cited for the night-study teaching.','Rabbi Hiyya citation')
at('hiyya.a',[174],'תנא רבי חייא',['Rabbi Hiyya'],'Night Torah teaching','quoted_authority');e('night_proof',[174],nightverse,night)
peace=cl('scholars_peace',[174],'The speaker printed ר״א בן עזריה says Torah scholars increase peace in the world.','ר״א בן עזריה',u=['Abbreviated given name preserved; no independent full-name resolution.'])
peaceverse=cl('peace_verse',[174],'וכל בניך לימודי ה׳ ורב שלום בניך supports the peace teaching.','ר״א בן עזריה citation')
at('azaria.a',[174],'ר״א בן עזריה',['ר״א בן עזריה'],'Scholars/peace teaching','quoted_authority',u=['Keep raw abbreviation.']);e('peace_proof',[174],peaceverse,peace)
def m(k,inds,t,cond=None,u=None):return cl(k,[inds] if isinstance(inds,int) else inds,t,'anonymous Mishnah',cond=cond,u=u)
m('bless_one',176,'The officer tells them to recite one blessing, and they do so.',u=['This local wording does not identify which blessing; do not supply an external resolution.'])
for k,t in [('commandments','Ten Commandments'),('shema','Shema'),('vehaya','והיה אם שמוע'),('vayomer','ויאמר')]:m('read_'+k,176,'They recite '+t+'.')
m('three_blessings',177,'They bless the people with three blessings.')
for k,t in [('emet','אמת ויציב'),('service','עבודה'),('priests','ברכת כהנים')]:m('blessing_'+k,177,'The three blessings include '+t+'.')
m('sabbath_watch',177,'On Sabbath they add one blessing for the outgoing watch.',['Sabbath','Outgoing watch'])
m('incense_new',178,'The officer invites those new to incense to take part in its lottery.');m('incense_winner',178,'They hold the lottery and its winner wins the duty.')
lottery=m('limbs_lottery',178,'The officer invites new and experienced priests to draw lots for raising limbs from the ramp to the altar.')
reuse=cl('yakov_same_priest',[178],'ר״א בן יעקב says the one who raised limbs to the ramp raises them onto the altar.','ר״א בן יעקב',u=['Given name abbreviation retained without expanding it.'])
at('yakov.a',[178],'ר״א בן יעקב',['ר״א בן יעקב'],'Alternative limb-transfer allocation','quoted_authority');e('limbs_alternative',[178],reuse,lottery,'distinction')
m('attendants',179,'They hand them over to the attendants.',u=['Local pronoun preserved without unsupported participant identity.'])
m('strip',179,'The attendants remove their garments, leaving only trousers.');m('windows',179,'There are storage windows there.');m('labels',179,'The uses of the vessels are written on those windows.')
for k,t in [('spoon','The incense winner takes the spoon.'),('spoon_gold','The spoon resembles a large golden תרקב.'),('spoon_capacity','It holds three kav.'),('bazakh_inside','The בזך is inside it.')]:m(k,180,t)
m('incense_heaped',[180,181],'The inner vessel is filled and heaped with incense.');m('lid',181,'It has a cover.');m('ornament',181,'Something resembling a מטוטלת is above it.',u=['Exact descriptive term retained without speculative shape/material.'])
for k,t in [('silver_shovel','The coal-shovel winner takes the silver shovel.'),('climb','He goes to the top of the altar.'),('clear','He clears the coals to this side and that.'),('inner_coals','He scoops from the consumed inner coals.'),('transfer','He descends and pours them into a gold shovel.'),('spill','About a kav of coals spills from it.'),('sweep','He sweeps the spilled coals into the channel.')]:m(k,182,t)
m('sabbath_cover',183,'On Sabbath they invert a פסכתר over the scattered coals.',['Sabbath'])
m('pesakhter_capacity',183,'The פסכתר is a large vessel holding a lethekh.');m('two_chains',183,'It has two chains.')
m('chain_pull',183,'One chain is used to pull it down.');hold=m('chain_hold',183,'The other is held from above.');prevent=m('no_roll',183,'Holding the upper chain prevents the vessel from rolling.');e('chain_reason',[183],prevent,hold,'support')
m('three_uses',184,'The vessel has three uses.')
m('cover_coals',184,'They cover coals with it.',['Use of פסכתר']);m('cover_sheretz',184,'They cover a sheretz with it on Sabbath.',['Sabbath']);m('lower_ashes',184,'They lower ashes from the altar in it.')
m('magrefa_throw',185,'Between the vestibule and altar, one takes the מגרפה and throws it between them.')
m('magrefa_loud',185,'The account says no person in Jerusalem can hear another’s voice because of its sound.',u=['Reported source assertion, not calibrated acoustic measurement.'])
m('three_signal_uses',186,'The מגרפה has three uses.')
m('priest_signal',186,'A priest hearing it knows his fellow priests are entering to prostrate and runs to join.',['Priest hears signal'])
m('levite_signal',186,'A Levite hearing it knows his fellow Levites are entering for song and runs to join.',['Levite hears signal'])
m('maamad_signal',186,'The head of the maamad stations the impure persons at the eastern gates.',u=['No additional reason for their presence supplied locally.'])
m('ascend',188,'They begin ascending the vestibule steps.');m('cleaners_ahead',188,'The inner-altar and menorah cleaners precede the others.')
for k,t in [('altar_enter','The inner-altar cleaner enters.'),('teni_take','He takes the טני.'),('altar_bow','He prostrates.'),('altar_exit','He exits.')]:m(k,188,t)
for k,t,condition in [('lamps_two','He finds two western lamps burning.','Initial found-burning case'),('east_clean','He cleans the eastern one.','Two western lamps are burning'),('west_leave','He leaves the western one burning.','Two western lamps are burning'),('evening_source','The western lamp supplies lighting for the afternoon menorah.','Western lamp left burning'),('west_out_clean','He cleans it.','He finds the western lamp extinguished'),('west_out_light','He lights it from the altar of the burnt offering.','He finds the western lamp extinguished')]:m(k,189,t,[condition],u=['Source’s two-western-lamps/eastern-member wording retained; no external orientation harmonization.'])
for k,t in [('kuz_take','He takes the כוז from the second step.'),('lamp_bow','He prostrates.'),('lamp_exit','He exits.')]:m(k,189,t)
# Following incense service read to chapter-end33a14; context-only until final batch.
for k,t in [('coals_pile','The shovel winner piles coals on the altar.'),('coals_spread','He spreads them with the bottom of the shovel.'),('coals_bow','He prostrates and exits.')]:m('context.'+k,190,t)
m('context.bazakh',191,'The incense winner removes the בזך from the spoon and gives it to a friend or relative.')
m('context.spilled',191,'Incense spilled into the spoon is given to him in his cupped hands.')
warn=m('context.warning',191,'They warn him not to begin on the side nearest himself.');burn=m('context.burn',191,'The warning aims to avoid being burned.');e('context.warning_reason',[191],burn,warn,'support')
m('context.spread_exit',192,'He begins spreading and exits.',u=['Local actor pronoun retained without forcing assignment beyond quoted sequence.'])
m('context.wait',192,'The incense offerer does not offer until the officer says הקטר.')
m('context.high_priest',192,'If he is the high priest the officer says אישי כהן גדול הקטר.',['High priest offers incense'])
for k,t in [('people_depart','The people withdraw.'),('offer','He offers the incense.'),('bow_exit','He prostrates and exits.')]:m('context.'+k,193,t)
def remap(v):
 if isinstance(v,str):return repl.get(v,v)
 if isinstance(v,list):return [remap(x) for x in v]
 if isinstance(v,dict):return {k:remap(x) for k,x in v.items()}
 return v
while True:
 changed=False
 for oid,r in old.items():
  if oid in repl:continue
  if remap(r['links'])!=r['links'] or remap(r['content'])!=r['content']:
   n=clean(r);n.update(id='tam011.dep.'+oid,supersedes=oid);p['records'].append(n);repl[oid]=n['id'];changed=True
 if not changed:break
for r in p['records']:r['links']=remap(r['links']);r['content']=remap(r['content'])
live={rid:r for rid,r in old.items() if rid not in repl};live.update({r['id']:r for r in p['records']})
for cell in base['coverage']:
 if set(cell['record_ids'])&set(repl):p['coverage'].append(remap({k:copy.deepcopy(v) for k,v in cell.items() if k!='proposal_execution'}))
for i in range(170,190):
 for layer in runner.LAYERS:
  ids=[rid for rid,r in live.items() if (layer=='reconciliation' or r['layer']==layer) and any(e['segment_id']==seg[i]['id'] for e in r['evidence'])]
  p['coverage'].append(dict(segment_id=seg[i]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else ('not_applicable' if i in [175,187] else 'none_found_after_pass'),record_ids=ids,rationale=roles[i]+'. Actual '+layer+' pass and raw omission reread; incense continuation through33a14 read; final chapter boundary inspected. Prior170–172 narrative context reused; exact heading positions preserved.'))
runner.validate_apply(base,p,src,j);runner.immutable(out/'PROPOSAL.json',runner.encoded(p));runner.immutable(out/'PINS.json',runner.encoded(dict(base_snapshot=runner.sha(runner.encoded(base)),active_run=active,contract_sha256=active['contract_sha256'],production_git_commit=contract['production_git_commit'],source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],owner=runner.read(job/'OWNER.json'),core_refs=[seg[170]['ref'],seg[189]['ref']],core_indices=[seg[170]['source_index'],seg[189]['source_index']],next_ref=seg[190]['ref'],new_rows=len(p['records']),replacements=repl,exposure='Root ongoing producer;010context reused. Independent011 reading remains unopened before initial freeze.')))
print(json.dumps(dict(proposal=runner.sha((out/'PROPOSAL.json').read_bytes()),rows=len(p['records']),superseded=len(repl))))
