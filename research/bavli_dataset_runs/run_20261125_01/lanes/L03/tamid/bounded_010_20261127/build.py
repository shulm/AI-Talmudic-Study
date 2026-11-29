import copy,json,sys
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path(__file__).resolve().parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');base=runner.current(job)
assert runner.sha(runner.encoded(base))=='80dcb20e83ab15a11e69d2320ed884f4956bfb73bdef8dd7db782c5e51863a9f';runner.authorize(job,'/root/lead_l01_l03',1);j,src=runner.load(job);seg=list(src.values());old={r['id']:r for r in base['records'] if r['release_state']=='valid'}
coord=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');active=runner.read(coord/'research/bavli_dataset_runs/ACTIVE_RUN.json');contract=runner.read(coord/active['contract_path']);assert runner.sha((coord/active['contract_path']).read_bytes())==active['contract_sha256']
for f,h in contract['production_files'].items():assert runner.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='/root/lead_l01_l03',epoch=1,execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=[],coverage=[],open_tails=['tam010.alexander_structure']);repl={}
def ev(i):
 s=seg[i];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def rec(k,l,inds,c,links=None,u=None,origin='source_paraphrase',sup=None):
 rid='tam010.'+k;r=dict(id=rid,layer=l,evidence=[ev(i) for i in inds],content=c,links=links or [],uncertainty=u or [],origin=origin)
 if sup:r['supersedes']=sup;repl[sup]=rid
 p['records'].append(r);return rid
def cl(k,inds,txt,holder='anonymous Gemara',cond=None,mode='asserted',u=None,sup=None):
 c=rec(k,'claims',inds,dict(proposition=txt,conditions=cond or [],scope='Local daily-offering procedure and source reports; not external historical validation',assertion_mode=mode),u=u,sup=sup)
 rec(k+'.p','positions',inds,dict(holder_candidates=[holder] if holder else [],claim_id=c,question_id=None,conditions=cond or [],local_status=mode+' at cited stage'),[c],u,sup=sup+'.p' if sup and sup+'.p' in old else None);return c
def q(k,inds,txt):return rec(k,'questions',inds,dict(formulation=txt,question_origin='explicit',conditions=[],answer_set_status='partial'))
def e(k,inds,a,b,rel='support'):return rec(k,'edges',inds,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),[a,b])
def at(k,inds,surface,who,scope,role='speaker',chain=None,u=None):return rec(k,'attributions',inds,dict(surface=surface,role=role,candidates=who,scope=scope,transmission_chain=chain or []),u=u)
def clean(r):return {k:copy.deepcopy(v) for k,v in r.items() if k not in ['release_state','review_state','ml_eligible']}



closed=clean(old['tam009.tables_structure']);closed.update(id='tam010.tables_closed',supersedes='tam009.tables_structure');closed['evidence'].append(ev(150));closed['content']['boundary']='closed';p['records'].append(closed);repl['tam009.tables_structure']=closed['id']
loc=clean(old['tam009.context.location_structure']);loc.update(id='tam010.location_structure',supersedes=loc['id']);loc['content']['primary']=True;p['records'].append(loc);repl['tam009.context.location_structure']=loc['id']
rec('alexander_structure','structure',list(range(154,170)),dict(title='Alexander and the southern elders; women’s city narrative; following Eden continuation',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference')
roles={150:'Marble-table rationale and explicit transmission chain',151:'Conflicting morning lemma; Hisda scriptural derivation',152:'Baraita support and alternative daily-duty reading rejected',153:'Morning/afternoon second-ring baraita',154:'Narrative introduction ten questions to southern elders',155:'Distance question and elders solar-visibility reasoning',156:'Sages equal-distance alternative and visibility answer',157:'Heavens/earth creation-order question and verse',158:'Light/dark question, nonanswer and Gemara challenge',159:'Fear of further cosmological questions',160:'Why prior creation-order answer was given; changing assessment',161:'Wise/strong/rich questions and answers',162:'Life/death paradoxes and political acceptance alternatives',163:'Sea/land habitation question and reason',164:'Wisdom comparison, unity answer and confrontation exchange',165:'Death threat, kingship/honesty reply and gifts',166:'Africa journey blocked by dark mountains; insistence and route request',167:'Special donkeys and ropes for return journey',168:'Women’s city battle dilemma and gold bread request',169:'Crossfolio gold-bread rebuke and Alexander inscription'}
for i,role in roles.items():
 rec('u'+str(i),'utterances',[i],dict(textual_voice='Gemara, cited teachings or explicitly framed narrative dialogue',discourse_role=role,composition='composite'));at('frame'+str(i),[i],'anonymous framing',[],role,'anonymous')
# Prior008 semantic context150–153 retained unchanged, including unresolved morning-lemma conflict.
for oid in ['tam008.context.marble_q','tam008.context.heat','tam008.context.heat_chain','tam008.context.morning_lemma','tam008.context.location_q','tam008.context.day','tam008.context.baraita_day','tam008.context.day_alt','tam008.context.obligation','tam008.context.morning','tam008.context.afternoon']:assert oid in old
cl('ten_questions',[154],'The narrative introduces ten matters Alexander of Macedon asked the elders of the south.','anonymous narrator',u=['The later dialogue continues beyond this numbered introduction; do not force all exchanges into ten unique questions.'])
at('alexander.a',list(range(154,170)),'אלכסנדרוס מוקדון',['Alexander of Macedon'],'Narrative questioner, challenger and actor; no historical authentication','speaker')
at('elders.a',list(range(154,168)),'זקני הנגב',['elders of the south'],'Narrative respondents; distinguish later sages and city women','speaker')
def nc(k,inds,t,holder='elders of the south',cond=None,u=None):return cl(k,inds,t,holder,cond=cond,u=['Reported narrative or attributed teaching, not independent empirical/historical certification.']+(u or []))
def answer(k,i,text,response,holder='elders of the south'):
 qq=q(k+'_q',[i],text);cc=nc(k,[i],response,holder);e(k+'_answer',[i],cc,qq,'answer');return qq,cc
qd,dist=answer('distance',155,'Which distance is greater: heaven to earth or east to west?','The elders answer east to west is farther.')
sun_e=nc('sun_east',[155],'When the sun is in the east everyone can look at it.')
sun_w=nc('sun_west',[155],'When the sun is in the west everyone can look at it.')
sun_mid=nc('sun_mid',[155],'When the sun is in the middle of the sky not everyone can look at it.')
for k,c in [('east',sun_e),('west',sun_w),('mid',sun_mid)]:e('distance_'+k,[155],c,dist,'support')
equal=nc('equal',[156],'The sages say the two distances are equal.','sages')
at('sages.a',[156],'וחכמים אומרים',['sages'],'Alternative distance view, distinct from elders answer','quoted_authority')
psalm=nc('psalm_distances',[156],'The cited psalm uses both heaven-height and east-west distance as comparisons.','sages argument')
why_both=nc('why_both',[156],'If one distance were greater, both comparisons would use that greater distance.','sages argument')
e('equal_psalm',[156],psalm,equal);e('equal_argument',[156],why_both,equal);e('equal_alternative',[155,156],equal,dist,'objection');e('equal_answer',[155,156],equal,qd,'answer')
qsun=q('sun_visibility_q',[156],'Why then cannot everyone look at the sun in mid-sky?')
visible=nc('sun_direct',[156],'It is directly exposed with nothing covering it.','anonymous reply in sages discussion');e('sun_visibility_answer',[156],visible,qsun,'answer');e('sun_reply',[155,156],visible,sun_mid,'qualification')
qc,heavens=answer('creation',157,'Were heaven or earth created first?','Heaven was created first.')
verse=nc('creation_verse',[157],'בראשית ברא אלהים את השמים ואת הארץ is cited for the order.');e('creation_support',[157],verse,heavens)
qlight=q('light_q',[158],'Was light or darkness created first?')
nonanswer=nc('no_solution',[158],'The elders say this matter has no answer.');e('light_reply',[158],nonanswer,qlight,'answer')
challenge=q('darkness_challenge_q',[158],'Why not answer that darkness came first, since darkness precedes the command for light in the verses?')
darkness=nc('darkness_sequence',[158],'The Gemara points to darkness in the earth description before ויאמר אלהים יהי אור.','anonymous Gemara')
e('darkness_challenge',[158],darkness,nonanswer,'objection')
fear=nc('fear_cosmology',[159],'They fear he may ask what is above, below, before or after.','anonymous explanation of elders')
e('fear_answer',[158,159],fear,challenge,'answer');e('nonanswer_motive',[158,159],fear,nonanswer,'qualification')
qearlier=q('earlier_answer_q',[160],'If that is the concern, why did they answer the heaven/earth question?')
first=nc('initial_casual',[160],'Initially they thought he asked only casually.','anonymous explanation of elders')
later=nc('repeated_inquiry',[160],'Once he repeatedly asked, they chose not to answer lest he ask the further cosmological questions.','anonymous explanation of elders')
e('initial_answer_reason',[157,160],first,heavens,'qualification');e('earlier_answer',[160],first,qearlier,'answer');e('later_answer',[160],later,qearlier,'answer')
answer('wise',161,'Who is called wise?','The wise person sees what will develop.')
answer('strong',161,'Who is called strong?','The strong person conquers his inclination.')
answer('rich',161,'Who is called rich?','The rich person is happy with his portion.')
answer('live',162,'What should a person do to live?','The elders answer ימית עצמו.')
answer('die',162,'What should a person do to die?','The elders answer יחיה את עצמו.')
qa,avoid=answer('accepted',162,'What should a person do to be accepted by others?','He should dislike kingship and authority.')
politics=nc('alexander_politics',[162],'Alexander says his advice is better: love kingship and authority and do good to people.','Alexander of Macedon')
e('political_alternative',[162],politics,avoid,'objection');e('political_answer',[162],politics,qa,'answer')
ql,land=answer('habitation',163,'Is it better to dwell at sea or on dry land?','It is better to dwell on dry land.')
sailors=nc('sailors',[163],'Those who go down to sea are not at ease until they reach dry land.');e('land_reason',[163],sailors,land)
qw,allwise=answer('wisest',164,'Which among you is wisest?','All of us are equal together.')
one=nc('one_answer',[164],'They have answered every matter together with one answer.');e('wise_unity',[164],one,allwise)
answer('oppose',164,'Why have you opposed me?','The reply is סטנא נצח.')
threat=nc('death_threat',[165],'Alexander threatens to kill them by royal decree.','Alexander of Macedon')
royalpower=nc('royal_power',[165],'They reply that authority is in the king’s hand.')
honesty=nc('royal_honesty',[165],'They add that falsehood is not fitting for a king.')
e('royal_reply',[165],honesty,threat,'objection')
for k,t in [('purple','He immediately clothes them in purple garments.'),('gold_chains','He places gold chains on their necks.')]:nc(k,[165],t,'anonymous narrator')
journey=nc('africa_intent',[166],'Alexander wants to travel to Africa.','Alexander of Macedon')
blocked=nc('dark_mountains',[166],'The elders say he cannot go because the mountains of darkness interrupt the route.')
e('journey_objection',[166],blocked,journey,'objection')
insist=nc('journey_insistence',[166],'He insists that he must go and says this is why he asks their advice.','Alexander of Macedon')
routeq=q('route_q',[166],'What should I do to make the journey?')
donkeys=nc('libyan_donkeys',[167],'They advise bringing Libyan donkeys described דפרשי בהברא.',u=['Animal capability phrase retained without a speculative zoological gloss.'])
ropes=nc('ropes',[167],'Bring bundles of ropes and tie them on this side.')
returnc=nc('return_rope',[167],'On returning he can take hold of them and return to his place.')
for k,c in [('donkeys',donkeys),('ropes',ropes),('return',returnc)]:e('route_'+k,[166,167],c,routeq,'answer')
nc('journey_done',[168],'He follows the advice and arrives at a city entirely of women.','anonymous narrator')
war=nc('war_intent',[168],'He wants to wage battle against them.','anonymous narrator')
womenkill=nc('women_killed',[168],'The women say: if you kill us, people will say he killed women.','women of the city',cond=['Alexander kills women'])
kingkill=nc('king_killed',[168],'If we kill you, people will say women killed the king.','women of the city',cond=['Women kill Alexander'])
at('women.a',[168,169],'אמרו ליה',['women of the city'],'War dilemma and bread rebuke; distinct from elders','speaker')
e('war_first_objection',[168],womenkill,war,'objection');e('war_second_objection',[168],kingkill,war,'objection')
nc('bread_request',[168],'Alexander asks them to bring bread.','Alexander of Macedon')
nc('gold_bread',[168],'They bring gold bread on a gold table.','anonymous narrator')
qb=q('gold_bread_q',[169],'Do people eat gold bread?')
rebuke=nc('bread_rebuke',[169],'They reply that if he wanted bread, he had bread at home; why travel here?','women of the city')
e('bread_answer',[168,169],rebuke,qb,'answer')
nc('inscription',[169],'On leaving he inscribes that Alexander of Macedon was foolish until reaching the African city of women and learning counsel from them.','anonymous narrator quoting Alexander',u=['Reported inscription, not external inscription evidence.'])
# The same journey narrative continues through32b4. Preserve versions and symbolic interpretation.
nc('context.fish',[170],'On the return journey he eats by a spring; washing salted fish gives them a scent.','anonymous narrator',u=['Exact local narrative retained; no natural-history mechanism inferred.'])
eden=nc('context.eden_inference',[170],'Alexander infers that the spring comes from Eden.','Alexander of Macedon');e('context.fish_inference',[170],'tam010.context.fish',eden,'support')
nc('context.face',[171],'One version says he takes some water and sprinkles it on his face.','first reported version')
nc('context.gate',[171],'Another version says he ascends along it to the entrance of Eden and requests entry.','alternate reported version')
nc('context.gate_reply',[171],'They reply with זה השער לה׳.','unnamed gate respondents')
nc('context.king_request',[171],'He says he too is an important king and requests something.','Alexander of Macedon')
nc('context.gulgalta',[171],'They give him a גולגלתא, which all his gold and silver cannot balance.','anonymous narrator',u=['Object term retained; following sages identify an eye-related interpretation.'])
qe=q('context.object_q',[172],'What is this object?')
eye=nc('context.eye',[172],'The sages explain it as גולגלתא לעינא of flesh and blood, which is never satisfied.','sages');e('context.eye_answer',[172],eye,qe,'answer')
qproof=q('context.eye_proof_q',[172],'What proves that explanation?')
dust=nc('context.dust',[172],'They cover it with a little dust and it immediately balances.','narrative sages demonstration');e('context.dust_answer',[172],dust,qproof,'answer');e('context.dust_support',[172],dust,eye)
proverb=nc('context.proverb',[172],'שאול ואבדון לא תשבענה is cited with the unsatisfied-eye explanation.','anonymous textual citation');e('context.proverb_support',[172],proverb,eye)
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
   n=clean(r);n.update(id='tam010.dep.'+oid,supersedes=oid);p['records'].append(n);repl[oid]=n['id'];changed=True
 if not changed:break
for r in p['records']:r['links']=remap(r['links']);r['content']=remap(r['content'])
live={rid:r for rid,r in old.items() if rid not in repl};live.update({r['id']:r for r in p['records']})
for cell in base['coverage']:
 if set(cell['record_ids'])&set(repl):p['coverage'].append(remap({k:copy.deepcopy(v) for k,v in cell.items() if k!='proposal_execution'}))
for i in range(150,170):
 for layer in runner.LAYERS:
  ids=[rid for rid,r in live.items() if (layer=='reconciliation' or r['layer']==layer) and any(e['segment_id']==seg[i]['id'] for e in r['evidence'])]
  p['coverage'].append(dict(segment_id=seg[i]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=roles[i]+'. Actual '+layer+' pass and raw omission reread; narrative continuation through32b4 extracted uncounted; adjacent teaching/chapter boundary32b5–7 read. No historical or empirical authentication inferred. Original positions preserved.'))
runner.validate_apply(base,p,src,j);runner.immutable(out/'PROPOSAL.json',runner.encoded(p));runner.immutable(out/'PINS.json',runner.encoded(dict(base_snapshot=runner.sha(runner.encoded(base)),active_run=active,contract_sha256=active['contract_sha256'],production_git_commit=contract['production_git_commit'],source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],owner=runner.read(job/'OWNER.json'),core_refs=[seg[150]['ref'],seg[169]['ref']],core_indices=[seg[150]['source_index'],seg[169]['source_index']],next_ref=seg[170]['ref'],new_rows=len(p['records']),replacements=repl,exposure='Root ongoing producer; prior150–153context reused. Independent010 source reading unseen before initial freeze.')))
print(json.dumps(dict(proposal=runner.sha((out/'PROPOSAL.json').read_bytes()),rows=len(p['records']),superseded=len(repl))))
