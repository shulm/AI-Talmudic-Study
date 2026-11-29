import copy,json,sys
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path(__file__).resolve().parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');base=runner.current(job)
assert runner.sha(runner.encoded(base))=='a8fd4a1f06ac982097c7eb950e3874975ccdfefcc095e9b617cd3cd2982c333d';runner.authorize(job,'/root/lead_l01_l03',1);j,src=runner.load(job);seg=list(src.values());old={r['id']:r for r in base['records'] if r['release_state']=='valid'}
coord=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');active=runner.read(coord/'research/bavli_dataset_runs/ACTIVE_RUN.json');contract=runner.read(coord/active['contract_path']);assert runner.sha((coord/active['contract_path']).read_bytes())==active['contract_sha256']
for f,h in contract['production_files'].items():assert runner.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='/root/lead_l01_l03',epoch=1,execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=[],coverage=[],open_tails=['tam009.tables_structure']);repl={}
def ev(i):
 s=seg[i];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def rec(k,l,inds,c,links=None,u=None,origin='source_paraphrase',sup=None):
 rid='tam009.'+k;r=dict(id=rid,layer=l,evidence=[ev(i) for i in inds],content=c,links=links or [],uncertainty=u or [],origin=origin)
 if sup:r['supersedes']=sup;repl[sup]=rid
 p['records'].append(r);return rid
def cl(k,inds,txt,holder='anonymous Gemara',cond=None,mode='asserted',u=None,sup=None):
 c=rec(k,'claims',inds,dict(proposition=txt,conditions=cond or [],scope='Local daily-offering procedure and source reports; not external historical validation',assertion_mode=mode),u=u,sup=sup)
 rec(k+'.p','positions',inds,dict(holder_candidates=[holder] if holder else [],claim_id=c,question_id=None,conditions=cond or [],local_status=mode+' at cited stage'),[c],u,sup=sup+'.p' if sup and sup+'.p' in old else None);return c
def q(k,inds,txt):return rec(k,'questions',inds,dict(formulation=txt,question_origin='explicit',conditions=[],answer_set_status='partial'))
def e(k,inds,a,b,rel='support'):return rec(k,'edges',inds,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),[a,b])
def at(k,inds,surface,who,scope,role='speaker',chain=None,u=None):return rec(k,'attributions',inds,dict(surface=surface,role=role,candidates=who,scope=scope,transmission_chain=chain or []),u=u)
def clean(r):return {k:copy.deepcopy(v) for k,v in r.items() if k not in ['release_state','review_state','ml_eligible']}


closed=clean(old['tam008.slaughter_structure']);closed.update(id='tam009.slaughter_closed',supersedes='tam008.slaughter_structure');closed['evidence'] += [ev(i) for i in range(130,146)];closed['content']['boundary']='closed';p['records'].append(closed);repl['tam008.slaughter_structure']=closed['id']
rec('tables_structure','structure',list(range(146,150)),dict(title='Thirteen Temple tables, sanctity direction and marble rationale in continuation',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference')
roles={130:'Slaughter, blood reception, two corner placements and remaining blood',131:'Hanging without breaking the leg',132:'Skinning, head and lower-leg allocation, heart blood',133:'Forelegs, right hind leg and opening carcass',134:'Fat cap and distinct stomach/innards washing',135:'Lung/liver separation and chest allocation',136:'Right side separation and liver attachment',137:'Neck portion with ribs and organs',138:'Left side rib margins and corresponding other side',139:'Left-side versus named large right side; tail and left leg; line of carriers',140:'First and second carriers: orientation and hands',141:'Third through sixth carriers and detailed portions',142:'Seventh through ninth; ramp placement, salting, Shema destination',143:'Hand/foot binding like Isaac',144:'Why no כופתין; Huna/Hisda unassigned explanations',145:'Difference examples silk or golden material',146:'Thirteen Temple tables; eight marble slaughterhouse tables',147:'Two western ramp tables, differentiated materials and uses',148:'Two inside vestibule tables and incoming/outgoing showbread',149:'Ascend sanctity principle and inner gold showbread table'}
for i,role in roles.items():
 rec('u'+str(i),'utterances',[i],dict(textual_voice='Mishnah' if i<143 else 'Gemara and quoted teachings',discourse_role=role,composition='composite'));at('frame'+str(i),[i],'anonymous framing',[],role,'anonymous')
def m(k,i,t,cond=None,u=None):return cl(k,[i] if isinstance(i,int) else i,t,'anonymous Mishnah' if (i if isinstance(i,int) else i[0])<143 else 'quoted teaching',cond=cond,u=u)
rows=[
(130,'slaughter','The slaughterer slaughters the lamb.'),(130,'receive','The receiver receives its blood.'),(130,'ne_corner','He comes to the northeastern corner.'),(130,'ne_blood','He places blood eastward and northward.'),(130,'sw_blood','At the southwestern corner he places blood westward and southward.'),(130,'remainder','He pours the remaining blood at the southern foundation.'),
(131,'no_break','He does not break the leg.'),(131,'pierce','He pierces through its ערקוב.'),(131,'hang','He hangs it by that opening.'),
(132,'skin_down','He skins downward until reaching the chest.'),(132,'head_cut','At the chest he cuts off the head and gives it to its allotted recipient.'),(132,'lowerlegs','He cuts the כרעים and gives them to their allotted recipient.'),(132,'finish_skin','He completes the skinning.'),(132,'heart','He opens the heart and removes its blood.'),
(133,'forelegs','He cuts off the forelegs and gives them to their allotted recipient.'),(133,'rightleg','He cuts the right hind leg and gives it to its allotted recipient.'),(133,'testicles','The two testicles accompany the right hind leg.'),(133,'open','He opens the carcass so that all is exposed before him.'),
(134,'fat_head','He places the פדר over the upper slaughter-cut area of the head.'),(134,'innards_handoff','He gives the innards to their allotted recipient for washing.'),(134,'stomach_place','They wash the stomach in the washing chamber.'),(134,'stomach_extent','They wash the stomach as much as required.'),(134,'innards_three','They wash the innards at least three times.'),(134,'innards_marble','They wash the innards on the marble tables between the posts.'),
(135,'lung_liver','He takes the knife and separates the lung from the liver.'),(135,'liver_finger','He separates the finger of the liver from the liver.'),(135,'not_move','The account adds ולא היה מזיזה ממקומה.'),(135,'chest','He pierces/cuts out the chest and gives it to its allotted recipient.'),
(136,'rightside_cut','He cuts down the right side toward the spine.'),(136,'spine_avoid','He does not touch the spine until reaching between the two thin ribs.'),(136,'rightside_give','He cuts the right side away and gives it to its allotted recipient.'),(136,'right_liver','The liver remains attached to the right side.'),
(137,'neck_ribs','At the neck portion he leaves two ribs on each side.'),(137,'neck_give','He cuts the neck portion away and gives it to its allotted recipient.'),(137,'neck_trachea','The trachea remains attached to that portion.'),(137,'neck_heart','The heart remains attached to that portion.'),(137,'neck_lung','The lung remains attached to that portion.'),
(138,'left_upper','At the left side he leaves two thin ribs above.'),(138,'left_lower','He leaves two thin ribs below.'),(138,'matching_side','He leaves corresponding ribs on the other side.'),(138,'rib_summary','The source summarizes two above and two/two below.'),
(139,'left_give','He cuts off the left side and gives it to its allotted recipient.'),(139,'left_spine','The spine accompanies the left side.'),(139,'left_spleen','The spleen remains attached to the left side.'),(139,'left_larger','The left side is actually the larger one.'),(139,'right_called_large','The right side is called large because the liver is attached to it.'),(139,'tail_give','He cuts off the tail portion and gives it to its allotted recipient.'),(139,'tail_fat','The fat tail accompanies the tail portion.'),(139,'tail_liverfinger','The finger of the liver accompanies the tail portion.'),(139,'tail_kidneys','The two kidneys accompany the tail portion.'),(139,'leftleg_give','He cuts off the left hind leg and gives it to its allotted recipient.'),(139,'line','All stand in a line holding the limbs.'),
(140,'first_pair','The first carrier holds the head and right hind leg.'),(140,'head_right','He holds the head in his right hand.'),(140,'snout','The head’s snout points toward his arm.'),(140,'horns','The horns are between his fingers.'),(140,'cut_upper','The slaughter-cut surface faces upward.'),(140,'fat_cover','The פדר covers that surface.'),(140,'leg_left_hand','The right hind leg is in his left hand.'),(140,'first_skin','Its skin-side faces outward.'),(140,'second','The second carrier holds the two forelegs.'),(140,'second_right','The right foreleg is in his right hand.'),(140,'second_left','The left foreleg is in his left hand.'),(140,'second_skin','Their skin-sides face outward.'),
(141,'third','The third carrier holds the tail portion and left hind leg.'),(141,'tail_right','The tail portion is in his right hand.'),(141,'tail_fingers','The fat tail hangs between his fingers.'),(141,'third_organs','The finger of the liver and two kidneys accompany it.'),(141,'third_left','The left hind leg is in his left hand.'),(141,'third_skin','Its skin-side faces outward.'),(141,'fourth','The fourth carrier holds the chest and neck portion.'),(141,'chest_right','The chest is in his right hand.'),(141,'neck_left','The neck portion is in his left hand.'),(141,'neck_fingers','Its ribs lie between two fingers.'),(141,'fifth','The fifth carrier holds both sides.'),(141,'fifth_right','The right side is in his right hand.'),(141,'fifth_left','The left side is in his left hand.'),(141,'fifth_skin','Their skin-sides face outward.'),(141,'sixth','The sixth carrier holds innards placed in a בזך.'),(141,'sixth_legs','The כרעים lie above the innards.'),
(142,'seventh','The seventh carrier holds fine flour.'),(142,'eighth','The eighth holds griddle cakes.'),(142,'ninth','The ninth holds wine.'),(142,'ramp','They place the offerings on the western side of the lower half of the ramp.'),(142,'salt','They salt them.'),(142,'descend','They descend and enter the Chamber of Hewn Stone to recite Shema.'),
(146,'thirteen','There were thirteen tables in the Temple.'),(146,'eight_marble','Eight marble tables were in the slaughterhouse.'),(146,'eight_use','They washed the innards on those tables.'),
(147,'ramp_two','Two tables stood west of the ramp.'),(147,'ramp_marble','One was marble.'),(147,'ramp_silver','One was silver.'),(147,'ramp_limbs','They placed limbs on the marble table.'),(147,'ramp_vessels','They placed service vessels on the silver table.'),
(148,'vestibule_two','Two tables stood inside the vestibule by the entrance.'),(148,'vestibule_silver','One was silver.'),(148,'vestibule_gold','One was gold.'),(148,'bread_in','They placed incoming showbread on the silver table.'),(148,'bread_out','They placed outgoing showbread on the gold table.'),
(149,'inner_gold','One gold table stood inside.'),(149,'bread_always','The showbread remained continually on that inner table.')]
for i,k,t in rows:m(k,i,t,u=['Source anatomical or count wording retained; no external reconstruction.'] if k in ['not_move','rib_summary','chest','pierce','lowerlegs','sixth_legs'] else None)
principle=cl('ascend',[149],'One ascends in sanctity and does not descend.','quoted teaching')
e('bread_direction',[148,149],principle,'tam009.bread_out','support')
e('large_name_reason',[139],'tam009.right_liver','tam009.right_called_large','support')
# Prior008 context has the explicit binding questions, unassigned explanations, difference examples,
# and full table/location continuation. Reuse those unchanged source occurrences.
for oid in ['tam008.context.hand_foot','tam008.context.binding_why','tam008.context.pair','tam008.context.dignity','tam008.context.custom','tam008.context.difference','tam008.context.silk','tam008.context.gold','tam008.context.heat','tam008.context.heat_chain','tam008.context.morning_lemma','tam008.context.morning','tam008.context.afternoon']:assert oid in old
e('tables_marble_reason',[146,150],'tam008.context.heat','tam009.eight_marble','support')
# A context-only structural unit retains the printed morning-lemma conflict at31b12–14.
rec('context.location_structure','structure',[151,152,153],dict(title='Repeated slaughter-location derivation and conflicting morning lemma',primary=False,boundary='closed',legacy_ids=[]),origin='editorial_inference',u=['Not added to core coverage; conflicting lemma already preserved in008.'])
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
   n=clean(r);n.update(id='tam009.dep.'+oid,supersedes=oid);p['records'].append(n);repl[oid]=n['id'];changed=True
 if not changed:break
for r in p['records']:r['links']=remap(r['links']);r['content']=remap(r['content'])
live={rid:r for rid,r in old.items() if rid not in repl};live.update({r['id']:r for r in p['records']})
for cell in base['coverage']:
 if set(cell['record_ids'])&set(repl):
  n=remap({k:copy.deepcopy(v) for k,v in cell.items() if k!='proposal_execution'});p['coverage'].append(n)
for i in range(130,150):
 for layer in runner.LAYERS:
  ids=[rid for rid,r in live.items() if (layer=='reconciliation' or r['layer']==layer) and any(e['segment_id']==seg[i]['id'] for e in r['evidence'])]
  p['coverage'].append(dict(segment_id=seg[i]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=roles[i]+'. Actual '+layer+' pass, raw-source omission reread and necessary continuation through31b14; subsequent Alexander unit boundary read. Prior008 context promoted without duplicate semantic claims. No skipped original positions.'))
runner.validate_apply(base,p,src,j);runner.immutable(out/'PROPOSAL.json',runner.encoded(p));runner.immutable(out/'PINS.json',runner.encoded(dict(base_snapshot=runner.sha(runner.encoded(base)),active_run=active,contract_sha256=active['contract_sha256'],production_git_commit=contract['production_git_commit'],source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],owner=runner.read(job/'OWNER.json'),core_refs=[seg[130]['ref'],seg[149]['ref']],core_indices=[seg[130]['source_index'],seg[149]['source_index']],next_ref=seg[150]['ref'],new_rows=len(p['records']),replacements=repl,exposure='Root ongoing producer;008context reused explicitly. Independent009 reading remains unopened before initial freeze.')))
print(json.dumps(dict(proposal=runner.sha((out/'PROPOSAL.json').read_bytes()),rows=len(p['records']),superseded=len(repl))))
