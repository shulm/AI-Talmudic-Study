import copy,json,sys
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path(__file__).resolve().parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_eruvin');base=runner.current(job)
assert runner.sha(runner.encoded(base))=='2cd8f2e7b04858d52a2b3846160744bbdeda9672fe692c387dc71e128701d31f';runner.authorize(job,'L03/eruvin',2);j,src=runner.load(job);seg=list(src.values());old={r['id']:r for r in base['records'] if r['release_state']=='valid'}
coord=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');active=runner.read(coord/'research/bavli_dataset_runs/ACTIVE_RUN.json');contract=runner.read(coord/active['contract_path']);assert runner.sha((coord/active['contract_path']).read_bytes())==active['contract_sha256']
for f,h in contract['production_files'].items():assert runner.sha((root/f).read_bytes())==h
p={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/eruvin',epoch=2,execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=[],coverage=[],open_tails=['er024.rehava_structure']);repl={}
def ev(i):
 s=seg[i];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def rec(k,l,inds,c,links=None,u=None,origin='source_paraphrase',sup=None):
 rid='er024.'+k;r=dict(id=rid,layer=l,evidence=[ev(i) for i in inds],content=c,links=links or [],uncertainty=u or [],origin=origin)
 if sup:r['supersedes']=sup;repl[sup]=rid
 p['records'].append(r);return rid
def cl(k,inds,txt,holder='anonymous Gemara',cond=None,mode='asserted',u=None,sup=None):
 c=rec(k,'claims',inds,dict(proposition=txt,conditions=cond or [],scope='Local enclosure or authority-combination discussion; distinct stages and reported versions',assertion_mode=mode),u=u,sup=sup)
 rec(k+'.p','positions',inds,dict(holder_candidates=[holder] if holder else [],claim_id=c,question_id=None,conditions=cond or [],local_status=mode+' at cited stage; later qualifications separately linked'),[c],u,sup=sup+'.p' if sup and sup+'.p' in old else None);return c
def q(k,inds,txt):return rec(k,'questions',inds,dict(formulation=txt,question_origin='explicit',conditions=[],answer_set_status='partial'))
def e(k,inds,a,b,rel='support'):return rec(k,'edges',inds,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),[a,b])
def at(k,inds,surface,who,scope,role='speaker',chain=None,u=None):return rec(k,'attributions',inds,dict(surface=surface,role=role,candidates=who,scope=scope,transmission_chain=chain or []),u=u)
def clean(r):return {k:copy.deepcopy(v) for k,v in r.items() if k not in ['release_state','review_state','ml_eligible']}

closed=clean(old['er023.combination_structure']);closed.update(id='er024.combination_closed',supersedes='er023.combination_structure');closed['evidence'] += [ev(i) for i in range(170,177)];closed['content']['boundary']='closed';p['records'].append(closed);repl['er023.combination_structure']=closed['id']
rec('road_scope_structure','structure',list(range(177,181)),dict(title='Road/plaza/open-field scope and redundancy clarification',primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
rec('rehava_structure','structure',list(range(181,190)),dict(title='Alley ending in rehava: attribution challenge, eruv reconciliation and configuration qualifications',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference')
roles={170:'Rav Ada public-instruction version challenge',171:'Shizbi restricts combining prohibition to contradictory stringencies',172:'Spine and skull school thresholds illustrate contradiction',173:'Yehuda transmits Shmuel terefah parallel',174:'Noncontradictory stringencies can combine',175:'Mesharshia cites Akiva two-tithe apparent counterexample',176:'Akiva uncertainty within Hillel tradition explains two tithes',177:'Yosef before Huna recites Yehuda/Rav road and plaza scope',178:'Road/field and field/field remedy',179:'Redundancy challenge',180:'Clarification treats road/field like field/field',181:'Yehuda addition: alley ends at rehava',182:'Abaye proposes Shmuel attribution',183:'Yirmeya bar Abba/Rav courtyard teaching challenges attribution',184:'Yosef reports incident, admits uncertainty and conditionally allows Shmuel',185:'Sheshet explanation with two recipient variants',186:'Eruv participation reconciles Rav with Rav',187:'Retrospective question under abandoned initial dispute assumption',188:'No-eruv hypothetical dispute over outside-visible marker',189:'With-eruv hypothetical dispute over Yosef middle/side qualification'}
for i,role in roles.items():
 rec('u'+str(i),'utterances',[i],dict(textual_voice='Gemara and quoted teachings with named voices separately scoped',discourse_role=role,composition='composite'));at('frame'+str(i),[i],'anonymous framing',[],role,'anonymous')
# Previously extracted context170–180 is now promoted; preserve its exact initial records.
at('shizbi.a',[171],'אמר רב שיזבי',['Rav Shizbi'],'Restriction to contradictory combined stringencies')
for k in ['spine_bs','spine_bh','skull_bs','skull_bh']:
 e('example_'+k,[171,172],'er023.'+k,'er022.contradict_strict','support')
e('terefah_parallel',[172,173],'er023.terefah','er022.contradict_strict','qualification')
at('mesharsia.a',[175],'מתיב רב משרשיא',['Rav Mesharshia'],'Objects by Akiva etrog report')
cl('akiva_first',[175],'Rabbi Akiva gathered an etrog on the first of Shevat.','reported Rabbi Akiva incident')
cl('akiva_two_tithes',[175],'He applied two tithes, one in accordance with Beit Shammai and one in accordance with Beit Hillel.','reported Rabbi Akiva incident',u=['Continuation explains uncertainty about Hillel tradition, not settled allegiance to contradictory schools.'])
e('akiva_case_question',[175],'er024.akiva_two_tithes','er023.akiva_q','support');e('akiva_case_qualified',[175,176],'er022.akiva_uncertainty','er024.akiva_two_tithes','qualification')
rehava=cl('rehava_no_remedy',[181],'The addition in Rav Yehuda’s name says an alley ending at a rehava needs no further remedy.','Rav Yehuda report',cond=['Alley ends in rehava','Eruv participation and configuration qualifications follow'],u=['Upstream Rav versus Shmuel attribution is challenged then qualified; not settled at this clause.'])
at('yehuda_addition',[181],'משמיה דרב יהודה',['Rav Yehuda'],'Ending-at-rehava addition, upstream authority not assigned','quoted_authority',u=['Do not carry previous Rav chain into this disputed addition unconditionally.'])
shmuel=cl('abaye_shmuel',[182],'Abaye tells Rav Yosef that this Rav Yehuda teaching is Shmuel’s.','Abaye',mode='challenged',u=['Following eruv distinction removes proposed Rav contradiction; preserve as attribution proposal, not final established exclusive source.'])
at('abaye.a',[182],'אמר ליה אביי לרב יוסף',['Abaye'],'Attribution challenge addressed to Rav Yosef')
e('shmuel_proposal',[181,182],shmuel,rehava,'qualification')
contrq=q('rav_contradiction_q',[183],'If it is Rav’s, how can it stand with Rav’s teaching, and why not treat the alley as ending in a rehava?')
court=cl('rav_court_permitted',[183],'Rav permits the courtyard when an alley breaches fully into it and the courtyard breaches opposite.','Rav via Rav Yirmeya bar Abba',cond=['Alley fully breached into courtyard','Courtyard breached opposite'])
alley=cl('rav_alley_forbidden',[183],'In that case Rav forbids the alley.','Rav via Rav Yirmeya bar Abba',cond=['Alley fully breached into courtyard','Courtyard breached opposite','Eruv participation clarification follows'])
at('yirmeya_chain',[183],'אמר רב ירמיה בר אבא אמר רב',['Rav Yirmeya bar Abba'],'Courtyard and alley contrasting outcomes','transmitter',chain=['Rav Yirmeya bar Abba','Rav'])
e('alley_challenge',[181,183],alley,rehava,'objection');e('contradiction_support',[182,183],alley,shmuel,'support')
uncertain=cl('yosef_unknown',[184],'Rav Yosef answers that he does not know the upstream authority.','Rav Yosef')
incident=cl('dura_incident',[184],'At Dura of the shepherds an alley ended at a rehava; Rav Yehuda required no additional remedy.','Rav Yosef reporting Rav Yehuda incident')
conditional=cl('conditional_shmuel',[184],'If the teaching presents a difficulty in Rav’s name, let it be in Shmuel’s name and the difficulty disappears.','Rav Yosef',cond=['Conditional concession to alleged Rav contradiction'],u=['Not independent certainty of transmission from Shmuel.'])
at('yosef.a',[184],'אמר ליה אנא לא ידענא',['Rav Yosef'],'Reply to Abaye; narrative and conditional attribution',u=['Speaker identified by dialogue continuation, not explicit repeated name in this segment.'])
e('incident_basis',[181,184],incident,rehava,'support');e('uncertainty_reply',[182,184],uncertain,shmuel,'qualification');e('conditional_reply',[183,184],conditional,contrq,'answer')
sheshet=cl('sheshet_eruv',[185],'Rav Sheshet explains the distinction as where they made an eruv versus where they did not.','Rav Sheshet',u=['Local here/here explanatory contrast; next segment explicitly applies it to Rav.'])
at('sheshet.a',[185],'רב ששת לרב שמואל בר אבא ואמרי ליה לרב יוסף בר אבא',['Rav Sheshet'],'Speaker; listener is Rav Shmuel bar Abba or, in alternate report, Rav Yosef bar Abba',u=['Variant recipients are listeners, not extra transmission links or merged persons.'])
resolved=cl('rav_reconciled',[186],'Rav need not contradict himself: distinguish courtyard residents joining the alley’s eruv from not joining.','anonymous Gemara',cond=['Shared eruv participation versus no shared eruv'],u=['This removes the necessity of exclusive Shmuel reassignment; does not independently prove the historical upstream source.'])
e('sheshet_basis',[185,186],sheshet,resolved,'support');e('rav_resolution',[183,186],resolved,contrq,'answer');e('rav_alley_scope',[183,186],resolved,alley,'qualification');e('rehava_eruv_scope',[181,186],resolved,rehava,'qualification');e('attribution_necessity_removed',[182,186],resolved,shmuel,'qualification')
priorq=q('initial_assumption_q',[187],'Under the initial assumption that they differed both with and without an eruv, what was each dispute about?')
noeruv=cl('hyp_no_eruv',[188],'Under the initial assumption, without an eruv the dispute concerned what is visible outside but flush inside.','anonymous retrospective analysis',cond=['Abandoned initial dispute assumption','No eruv'],mode='hypothetical')
e('no_eruv_answer',[187,188],noeruv,priorq,'answer')
mid=cl('yosef_middle',[189],'Rav Yosef limits the permissive teaching to an alley ending in the middle of the rehava.','Rav Yosef',cond=['Ends in middle of rehava','Rabbah and Mesharshia further qualify in continuation'])
side=cl('yosef_side',[189],'If the alley ends at the side of the rehava it is forbidden.','Rav Yosef',cond=['Ends at side of rehava'])
at('yosef_rule.a',[189],'דאמר רב יוסף',['Rav Yosef'],'Middle versus side configuration qualification')
with_eruv=cl('hyp_with_eruv',[189],'Under the initial assumption, with an eruv the dispute concerned Rav Yosef’s middle-versus-side limitation.','anonymous retrospective analysis',cond=['Abandoned initial dispute assumption','With eruv'],mode='hypothetical')
e('with_eruv_answer',[187,189],with_eruv,priorq,'answer');e('middle_scope',[181,189],mid,rehava,'qualification');e('side_scope',[181,189],side,rehava,'qualification')
# Necessary configuration and evidentiary continuation, not counted as processed cores.
misalign=cl('context.nonopposite',[190],'Rabbah limits middle-rehava permission to openings not opposite one another.','Rabbah',cond=['Middle of rehava','Openings not aligned'])
aligned=cl('context.opposite',[190],'Aligned opposing openings are forbidden.','Rabbah',cond=['Opposing openings aligned'])
at('context.rabbah.a',[190],'אמר רבה',['Rabbah'],'Middle-rehava opening alignment; distinguish Rava')
e('context.alignment_scope',[189,190],misalign,mid,'qualification');e('context.aligned_scope',[189,190],aligned,mid,'qualification')
public=cl('context.public_rehava',[191],'Rav Mesharshia limits nonaligned permission to a public rehava.','Rav Mesharshia',cond=['Public rehava','Nonaligned openings'])
private=cl('context.private_rehava',[191],'A private rehava is restricted because its owner might build houses and leave the alley ending at its side.','Rav Mesharshia',cond=['Private rehava','Risk of later construction'])
at('context.mesharshia.a',[191],'אמר רב משרשיא',['Rav Mesharshia'],'Public/private future-building distinction')
e('context.public_scope',[190,191],public,misalign,'qualification');e('context.private_scope',[190,191],private,misalign,'qualification')
proofq=q('context.public_proof_q',[192],'What shows a distinction between public and private rehava?')
case=cl('context.sea_dump',[192],'An alley ended at the sea on one side and a rubbish heap on the other; Rabbi neither permitted nor prohibited it.','Ravin bar Rav Ada reporting Rabbi Yitzhak',u=['Reported suspension of ruling; do not infer permission from silence.'])
at('context.case_chain',[192],'רבין בר רב אדא אמר רבי יצחק',['Ravin bar Rav Ada'],'Reported case brought to Rabbi','transmitter',chain=['Ravin bar Rav Ada','Rabbi Yitzhak'])
wall=cl('context.no_prohibit',[193],'He did not prohibit because the partitions stood.','anonymous explanation of Rabbi')
riskdump=cl('context.dump_risk',[193],'He did not permit because the rubbish heap might be removed.','anonymous explanation of Rabbi')
risksea=cl('context.sea_risk',[193],'He did not permit because the sea might deposit a sandbank.','anonymous explanation of Rabbi')
for k,c in [('wall',wall),('dump',riskdump),('sea',risksea)]:e('context.case_'+k,[192,193],c,case,'qualification')
dumpq=q('context.dump_q',[194],'Do we fear removal of a rubbish heap given the teaching about throwing from a window onto one?')
dump_rule=cl('context.dump_rule',[194],'One may throw on Shabbat from the window onto a rubbish heap ten handbreadths high in public domain.','quoted Mishnah',cond=['Heap ten handbreadths high','Window above it'])
e('context.dump_challenge',[193,194],dump_rule,riskdump,'objection')
dumpdist=cl('context.dump_distinction',[195],'The heap teaching distinguishes a public heap from a private heap.','anonymous Gemara')
rehavadist=cl('context.rehava_distinction',[196],'Likewise distinguish public from private rehava.','anonymous Gemara')
e('context.dump_answer',[194,195],dumpdist,dumpq,'answer');e('context.rehava_analogy',[195,196],dumpdist,rehavadist,'analogy');e('context.proof_answer',[192,196],rehavadist,proofq,'answer');e('context.public_support',[191,196],rehavadist,public,'support')
sagesq=q('context.sages_q',[197],'What do the sages say about the sea/rubbish-heap case?')
sagesno=cl('context.sages_forbid',[198],'In one version the sages prohibit.','Rav Yosef bar Avdimi citing teaching',cond=['First reported version'])
nahmanyes=cl('context.nahman_law',[198],'In that version Rav Nahman rules in accordance with the sages.','Rav Nahman',cond=['First version: sages prohibit'])
sagesyes=cl('context.sages_permit',[198],'In the alternate version the sages permit.','Rav Yosef bar Avdimi citing teaching',cond=['איכא דאמרי alternate version'])
nahmanno=cl('context.nahman_notlaw',[198],'In the alternate version Rav Nahman does not rule in accordance with the sages.','Rav Nahman',cond=['Alternate version: sages permit'])
at('context.avdimi.a',[198],'אמר רב יוסף בר אבדימי תנא',['Rav Yosef bar Avdimi'],'Two alternative reports of sages; preserve versions','transmitter')
at('context.nahman.a',[198],'אמר רב נחמן',['Rav Nahman'],'Opposite wording of ruling tied to opposite sages reports')
e('context.sages_answer1',[197,198],sagesno,sagesq,'answer');e('context.sages_answer2',[197,198],sagesyes,sagesq,'answer');e('context.nahman_first',[198],nahmanyes,sagesno,'support');e('context.nahman_second',[198],nahmanno,sagesyes,'objection')
cl('context.meremar',[199],'Meremar blocked Sura with אוזלי because he feared the sea depositing a sandbank.','Meremar',u=['Material term retained without speculative identification.'])
at('context.meremar.a',[199],'מרימר',['Meremar'],'Action and reason reported in Sura')
e('context.meremar_reason',[193,199],risksea,'er024.context.meremar','support')
# Separate later reprise202–209 read for any changes to current courtyard claims; boundaries200–201 and210–211 inspected.
cl('context.court_passage',[205],'A courtyard traversed by the public is public domain for impurity but private domain for Shabbat.','quoted Mishnah',cond=['Public enter one side and leave the other'])
cl('context.throw_carry',[209],'The later explanation distinguishes a possible throwing-only reading from permission to carry.','anonymous Gemara',u=['Retrospective explanation of why another teaching is required; not a blanket ban on carrying.'])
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
   n=clean(r);n.update(id='er024.dep.'+oid,supersedes=oid);p['records'].append(n);repl[oid]=n['id'];changed=True
 if not changed:break
for r in p['records']:r['links']=remap(r['links']);r['content']=remap(r['content'])
live={rid:r for rid,r in old.items() if rid not in repl};live.update({r['id']:r for r in p['records']})
for cell in base['coverage']:
 if set(cell['record_ids'])&set(repl):p['coverage'].append(remap({k:copy.deepcopy(v) for k,v in cell.items() if k!='proposal_execution'}))
for i in range(170,190):
 for layer in runner.LAYERS:
  ids=[rid for rid,r in live.items() if (layer=='reconciliation' or r['layer']==layer) and any(e['segment_id']==seg[i]['id'] for e in r['evidence'])]
  p['coverage'].append(dict(segment_id=seg[i]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=roles[i]+'. Actual '+layer+' pass and raw omission reread. Necessary continuation through8a13 plus later courtyard reprise through8b3 read; new-unit boundary8b4–5 inspected. Prior170–180context reused transparently. Original indices unchanged; context does not add coverage.'))
runner.validate_apply(base,p,src,j);runner.immutable(out/'PROPOSAL.json',runner.encoded(p));runner.immutable(out/'PINS.json',runner.encoded(dict(base_snapshot=runner.sha(runner.encoded(base)),active_run=active,contract_sha256=active['contract_sha256'],production_git_commit=contract['production_git_commit'],source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],owner=runner.read(job/'OWNER.json'),core_refs=[seg[170]['ref'],seg[189]['ref']],core_indices=[seg[170]['source_index'],seg[189]['source_index']],next_ref=seg[190]['ref'],new_rows=len(p['records']),replacements=repl,exposure='Root ongoing producer; priorcontext170–180 reused. Independent004 reading not opened before initial freeze.')))
print(json.dumps(dict(proposal=runner.sha((out/'PROPOSAL.json').read_bytes()),rows=len(p['records']),superseded=len(repl))))
