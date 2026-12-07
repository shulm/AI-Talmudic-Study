import json,hashlib,copy
from pathlib import Path
root=Path.cwd();out=Path(__file__).parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_yevamot');r=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=r(Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/ACTIVE_RUN.json'));cp=root/a['contract_path'];assert h(cp)==a['contract_sha256'];contract=r(cp)
for f,sha in contract['production_files'].items():assert h(root/f)==sha
assert r(job/'OWNER.json')=={'owner':'L03/yevamot','epoch':2};cur=r(job/'CURRENT.json')['snapshot_sha256'];assert cur=='a5c5e81fa42b10012a6703b1aa4da19dc823fe98e027b01a674a6258870a5514';assert h(job/'snapshots'/(cur+'.json'))==cur;state=r(job/'snapshots'/(cur+'.json'));assert state['open_tails']==['yev013.sotah'];src=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nashim/Yevamot/Hebrew/Wikisource Talmud Bavli.json');ss=Path('F:/Sefaria-Export-master/schemas/Yevamot.json');assert h(src)=='e3f2ddea9c75119de9dd032ca9cf91108d55c332ca8eeab4fb0997ed1eca5a07';assert h(ss)=='e3dd6cc777b473fbe6e45be722dd0294885429ea29215fb776cfb3e09a948e23';inv=r(job/'source_inventory.json');raw=r(src)['text'];core=inv[258:278]
for s in inv[255:289]:i,j=s['source_index'];assert raw[i][j]==s['text']
meta=r(job/'JOB.json');p={k:meta[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/yevamot',epoch=2,execution=dict(route='interactive_agent',agent_id='/root/yevamot',model_id=None),records=[],coverage=[],open_tails=['yev014.returned_divorcee'])
def ev(i,q=None):
 s=inv[i];t=s['text'];a=0 if q is None else t.index(q);b=len(t) if q is None else a+len(q);return dict(segment_id=s['id'],start_char=a,end_char=b,quote=t[a:b])
def rec(k,l,inds,c,links=None,u=None,origin='source_paraphrase'):
 rid='yev014.'+k;p['records'].append(dict(id=rid,layer=l,evidence=[ev(*i) if isinstance(i,tuple) else ev(i) for i in inds],content=c,origin=origin,links=list(links or []),uncertainty=list(u or [])));return rid
def claim(k,inds,text,cond=None,holder='anonymous Gemara',mode='asserted',u=None):
 cid=rec(k,'claims',inds,dict(proposition=text,conditions=list(cond or []),scope='Local dialogue or marked continuation interpretation; unresolved alternatives preserved',assertion_mode=mode),u=u);rec(k+'.p','positions',inds,dict(holder_candidates=[holder],claim_id=cid,question_id=None,conditions=list(cond or []),local_status=mode+' at this stage; explicit later alternatives remain distinct'),[cid],u);return cid
def q(k,inds,text):return rec(k,'questions',inds,dict(formulation=text,question_origin='explicit',conditions=[],answer_set_status='partial'))
def edge(k,inds,x,y,rel):return rec(k,'edges',inds,dict(source_id=x,target_id=y,relation=rel,explicitness='source_explicit'),[x,y])
def attr(k,inds,surface,role,candidates,scope,chain=None):return rec(k,'attributions',inds,dict(surface=surface,role=role,candidates=list(candidates),scope=scope,transmission_chain=list(chain or [])))
gone={x['supersedes'] for x in state['records'] if 'supersedes'in x};old={x['id']:x for x in state['records'] if x['id'] not in gone};changes={}
def rev(k):
 if k not in changes:
  n={f:copy.deepcopy(old[k][f]) for f in ['id','layer','evidence','content','origin','uncertainty','links']};n['id']='yev014.revised.'+k;n['supersedes']=k;changes[k]=n
 return changes[k]
s=rev('yev013.sotah');s['evidence']=[ev(i) for i in range(257,269)];s['content'].update(boundary='closed',title='Sotah co-wife: Torah/rabbinic and certain/doubtful distinctions, verse allocation and negative prohibition');s['uncertainty']=['Bracketed attribution supplied by edition remains marked; context258–268 now receives original-index core coverage.']
rec('returned_divorcee','structure',list(range(269,278)),dict(title='Returned divorcee co-wife inquiry: alternative versions and attempted proofs; continues beyond core',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference',u=['Continuation278–287 read and extracted as context; next minor-refusal topic288 inspected.'])
roles=['Sotah impurity wording grounds co-wife prohibition','Rav Hisda Rabbi Shimon counterexample','Torah-level versus rabbinic sotah distinction','Why challenger analogized rabbinic enactment','Rav Ashi seclusion baraita challenge','Crossfolio no-yibbum; certain/doubtful distinction','Impurity objection and Yosi ben Kifer marital distinction','Sages both marriage/betrothal prohibited; sotah allocation','Seclusion interpreted euphemistically; redundant impurity question','Additional negative commandment and Yosi ben Kifer exclusion','Marital wording explains verse scope','Rav Yehuda asks Rav Sheshet co-wife question; first-version Yosi settled','First-version היא excludes children, not co-wife','First-version sages inquiry: plain meaning persists?','Removal alternative; second version sages settled','Second-version Yosi inquiry: co-wife versus children exclusion','Rav Sheshet cites preferred chalitzah/yibbum choices','What eligible/ineligible means; proposed general eligibility','Proposed eligibility to this brother and returned-divorcee identification','General eligibility restored; Rav Yosef rationale continues']
for i,role in zip(range(258,278),roles):
 rec('u'+str(i),'utterances',[i],dict(textual_voice='Gemara with quoted teachings, named reports and explicit alternate versions',discourse_role=role,composition='composite'))
 if not any(x['layer']=='attributions' and any(e['segment_id']==inv[i]['id'] for e in x['evidence']) for x in old.values()):attr('anon'+str(i),[i],'anonymous framing','anonymous',[],role)
# Already extracted context258–268 is reused; add explicit questions and scope links without duplicating claims.
qsecluded=q('why_secluded',[266],'Why describe actual intercourse as seclusion here?');edge('euphemism_reply',[266],'yev013.context.seclusion_euphemism',qsecluded,'answer')
edge('certain_answer_to_impurity',[263,264,265,266],'yev013.context.seclusion_euphemism','yev013.context.doubt_impurity_q','answer')
edge('certain_scope_of_baraita',[262,263],'yev013.context.doubt_countercase','yev013.context.doubt_chalitzah','qualification')
edge('rabbinic_chalitzah_scope',[259,260],'yev013.context.rabbinic_countercase','yev013.context.shimon_chalitzah','qualification')
# Two versions of Rav Yehuda's question must remain separately queryable.
mainq=q('cowife_question',[269],'If a man took back his divorced wife after she married another and then died, what is the status of her co-wife?')
attr('yehuda_asks',[269],'בעא מיניה רב יהודה מרב ששת','speaker',['Rav Yehuda'],'Question addressed to Rav Sheshet; not Rav Yehuda reporting Rav')
attr('sheshet_recipient',[269],'מרב ששת','interlocutor',['Rav Sheshet'],'Recipient of Rav Yehuda inquiry')
yosi_settled=claim('v1.yosi_cowife',[269],'In the first version, Rabbi Yosi ben Kifer’s view is not in doubt: her co-wife has her status.',['Returned divorcee after subsequent marriage and husband death; first version'],'first-version analysis')
yosi_imp=claim('v1.yosi_impurity',[269],'Rabbi Yosi ben Kifer places the impurity wording in the returned-divorcee case.',['Basis of first-version settled outcome'],'Rabbi Yosi ben Kifer')
edge('v1.impurity_basis',[269],yosi_imp,yosi_settled,'support')
qexclude=q('v1.exclusion_q',[270],'Does תועבה היא limit the result to the woman herself?')
children1=claim('v1.children_excluded',[270],'The first version reads היא to exclude her children from the abomination designation.',['First-version reading; no categorical claim that every consequence is identical'],'first-version analysis')
cowife1=claim('v1.cowife_included',[270],'That reading leaves the co-wife within the designation.',['First version; distinct from the alternate co-wife-excluding interpretation'],'first-version analysis')
edge('v1.exclusion_answer',[270],children1,qexclude,'answer');edge('v1.cowife_scope',[269,270],cowife1,yosi_settled,'support')
sagesq=q('v1.sages_question',[271,272],'Under the sages, does the plain meaning still govern the returned-divorcee co-wife, or was that meaning removed entirely?')
sages_sotah=claim('v1.sages_sotah',[271],'The sages assign the impurity wording to sotah.',['Premise common to the first-version inquiry'],'sages')
plain=claim('v1.plain_meaning',[271],'One possibility retains the plain meaning of the verse despite its sotah interpretation.',['First-version unresolved alternative'],'first-version analysis','hypothetical')
removed=claim('v1.removed',[272],'The other possibility treats the returned-divorcee impurity reading as removed once redirected.',['First-version unresolved alternative'],'first-version analysis','hypothetical')
edge('v1.plain_branch',[271],plain,sagesq,'answer');edge('v1.removed_branch',[271,272],removed,sagesq,'answer')
sages_settled=claim('v2.sages_settled',[272],'In the alternate version the sages’ case is not in doubt: the impurity reading was removed.',['איכא דאמרי version; do not merge with first-version open question'],'alternate-version analysis')
edge('versions_sages',[271,272],sages_settled,sagesq,'qualification')
yosiq=q('v2.yosi_question',[273],'Under Rabbi Yosi ben Kifer, does היא exclude the co-wife or only her children?')
exclude_cowife=claim('v2.cowife_exclusion',[273],'One possibility reads היא to exclude the co-wife from the designation.',['Second-version open alternative'],'alternate-version analysis','hypothetical')
exclude_children=claim('v2.children_exclusion',[273],'The other possibility reads היא to exclude her children.',['Second-version open alternative'],'alternate-version analysis','hypothetical')
include_cowife=claim('v2.cowife_inclusion',[273],'On the children-exclusion alternative, the co-wife remains included.',['Second-version second branch'],'alternate-version analysis','hypothetical')
edge('v2.excludes_answer',[273],exclude_cowife,yosiq,'answer');edge('v2.children_answer',[273],exclude_children,yosiq,'answer');edge('v2.inclusion_branch',[273],include_cowife,exclude_children,'qualification');edge('versions_yosi',[269,273],yosiq,yosi_settled,'qualification')
# Rav Sheshet's first attempted source and its rejection.
chal=claim('baraita.prefer_ineligible_chalitzah',[274],'With one eligible and one ineligible woman, if he performs chalitzah he performs it with the ineligible woman.',['Conditional procedure choice; meaning of eligibility disputed in following argument'],'cited teaching')
yib=claim('baraita.prefer_eligible_yibbum',[274],'If he performs yibbum he does so with the eligible woman.',['Alternative procedure, not a simultaneous second duty'],'cited teaching')
attr('sheshet_answer',[274],'א״ל תניתוה','speaker',['Rav Sheshet'],'Reply to Rav Yehuda; cited source, not new attributed original baraita')
qelig=q('eligibility_q',[275],'What do eligible and ineligible mean in the cited teaching?')
general_hyp=claim('general_eligibility_hyp',[275],'Initial interpretation makes eligibility relative to others generally.',['First attempted interpretation'],'anonymous Gemara','challenged')
qimpact=q('general_impact_q',[275],'If both are suitable for him, what difference would general eligibility make to him?')
local_hyp=claim('local_eligibility_hyp',[276],'The proposed inference instead makes eligibility relative to this brother.',['Tentative proof of the co-wife rule, then rejected'],'anonymous Gemara','rejected')
divorce_hyp=claim('returned_divorcee_identification',[276],'The ineligible woman is proposed to be the returned divorcee.',['Tentative identification in attempted proof'],'anonymous Gemara','rejected')
permitted_hyp=claim('cowife_yibbum_proof',[276],'On that identification the instruction to perform yibbum with the eligible woman would permit the co-wife.',['Tentative proof; alternative explanation follows'],'anonymous Gemara','rejected')
edge('local_elig_answer',[275,276],local_hyp,qelig,'answer');edge('local_identification',[276],divorce_hyp,local_hyp,'qualification');edge('co_yibbum_support',[274,276],yib,permitted_hyp,'support');edge('co_identification_support',[276],divorce_hyp,permitted_hyp,'support');edge('proof_to_question',[269,276],permitted_hyp,mainq,'answer')
general_final=claim('general_eligibility_restored',[277],'The teaching can concern eligibility to others generally.',['Rejection of the returned-divorcee proof; reason follows in continuation'])
edge('eligibility_corrects',[276,277],general_final,local_hyp,'correction');edge('proof_rejected',[276,277],general_final,permitted_hyp,'objection');edge('general_scope_chal',[274,277],general_final,chal,'qualification');edge('general_scope_yib',[274,277],general_final,yib,'qualification')
# Continuation required to resolve the proof and retain distinct inquiry versions.
water=claim('context.water_principle',[278],'Rav Yosef says Rabbi taught here that one should not pour out the water of one’s well when others need it.',['Metaphor giving reason to preserve the otherwise eligible woman for others'],'Rav Yosef reporting Rabbi',u=['Raw רבי left unexpanded; metaphor distinguished from an independent water-use regulation.'])
attr('context.yosef',[278],'דאמר רב יוסף כאן שנה רבי','speaker',['Rav Yosef'],'Explains the teaching with attributed Rabbi maxim; Rabbi identity not independently expanded')
edge('context.water_answer',[275,277,278],water,qimpact,'answer');edge('context.general_reason',[277,278],water,general_final,'support')
barboth=claim('context.both_chalitzah_quote',[279],'The cited wording says the returned divorcee after remarriage and her co-wife perform chalitzah.',['Literal initial wording immediately challenged'],'cited teaching','challenged')
qboth=q('context.both_q',[279],'Can the wording really require both her and the co-wife to perform chalitzah?')
firstrepair=claim('context.either_chalitzah',[279],'First correction reads either she or her co-wife performs chalitzah.',['Proposed repaired reading; bracketed אלא retained'],'anonymous Gemara','provisional')
edge('context.first_repair',[279],firstrepair,barboth,'correction');edge('context.first_answer',[279],firstrepair,qboth,'answer')
qrepair=q('context.repair_q',[280],'Since the wording is already being corrected, why not use the alternative correction?')
shechal=claim('context.she_chalitzah',[280],'The alternate repair states that she performs chalitzah.',['Returned divorcee herself; alternate reading of cited source'])
cochal=claim('context.cowife_chalitzah',[280],'Her co-wife may perform chalitzah.',['One option in alternate repaired reading'])
coyib=claim('context.cowife_yibbum',[280],'Her co-wife may instead undergo yibbum.',['Alternative option in alternate repaired reading; not both duties'])
for key,cid in [('she',shechal),('cochal',cochal),('coyib',coyib)]:edge('context.repair_answer_'+key,[280],cid,qrepair,'answer')
edge('context.alternate_corrects',[279,280],coyib,firstrepair,'qualification')
yohq=q('context.yohanan_v1_q',[281],'Rabbi Yohanan asks about the co-wife of a returned divorcee after remarriage.')
attr('context.hiyya_v1',[281],"אמר רבי חייא בר אבא רבי יוחנן בעי",'transmitter',['Rabbi Hiyya bar Abba'],'Reports Rabbi Yohanan inquiry, first version',['Rabbi Hiyya bar Abba','Rabbi Yohanan'])
amiq=q('context.ami_ask_herself',[281],'Rabbi Ami asks why not inquire about the woman herself?')
attr('context.ami_v1',[281],'אמר ליה רבי אמי','speaker',['Rabbi Ami'],'Challenges inquiry scope in first report')
herselffixed=claim('context.yohanan_herself_settled',[281,282],'In the first report the woman herself is not in doubt because the a-fortiori prohibits her.',['First report of Rabbi Yohanan inquiry'],'reported reply')
af=claim('context.yohanan_af',[282],'If she is forbidden to the one otherwise permitted to her, then all the more to the one otherwise forbidden to her.',['A-fortiori used for the returned divorcee herself; co-wife extension separately questioned'])
coafq=q('context.cowife_af_q',[282],'Is that a-fortiori strong enough to exclude the co-wife?')
edge('context.herself_reason',[281,282],af,herselffixed,'support');edge('context.herself_answer',[281,282],herselffixed,amiq,'answer');edge('context.question_refinement',[281,282],coafq,yohq,'qualification')
attr('context.nahman_variant',[283],'רב נחמן בר יצחק מתני הכי','transmitter',['Rav Nahman bar Yitzhak'],'Alternate report of Hiyya bar Abba reporting Yohanan',['Rav Nahman bar Yitzhak','Rabbi Hiyya bar Abba','Rabbi Yohanan'])
yohq2=q('context.yohanan_v2_q',[283],'In Rav Nahman bar Yitzhak’s version, Rabbi Yohanan asks about the returned divorcee herself.')
amiq2=q('context.ami_ask_cowife',[283],'Rabbi Ami asks why not inquire about the co-wife?')
cofixed=claim('context.cowife_settled',[283],'In the alternate report, the co-wife is not in doubt because an a-fortiori is not strong enough to exclude her.',['Alternate inquiry version'],'reported reply')
herselfafq=q('context.herself_af_q',[283],'Is the a-fortiori strong enough to operate in place of the yibbum commandment for the woman herself?')
edge('context.cowife_answer',[283],cofixed,amiq2,'answer');edge('context.herself_refinement',[283],herselfafq,yohq2,'qualification');edge('context.versions_scope',[281,283],yohq2,yohq,'distinction')
# Repeated proof cycle in the later report remains a separate source occurrence.
chal2=claim('context.repeat_chalitzah',[284],'If choosing chalitzah with one eligible and one ineligible woman, use the ineligible one.',['Repeated cited teaching in later inquiry'],'cited teaching')
yib2=claim('context.repeat_yibbum',[284],'If choosing yibbum, use the eligible woman.',['Repeated cited teaching; separate option'],'cited teaching')
qmeaning2=q('context.repeat_eligibility_q',[284],'What do eligible/ineligible mean, and why would general eligibility matter if she is fit for him?')
local2=claim('context.repeat_local_hyp',[285],'The repeated proof proposes eligibility relative to this brother.',['Tentative identification, rejected by following reply'],'anonymous Gemara','rejected')
identity2=claim('context.repeat_identity_hyp',[285],'The repeated proof identifies the ineligible woman as the returned divorcee.',['Tentative identification; following reply rejects it'],'anonymous Gemara','rejected')
proof2=claim('context.repeat_cowife_proof',[285],'The proposed identification would show yibbum with the eligible co-wife.',['Repeated tentative proof, not final ruling'],'anonymous Gemara','rejected')
edge('context.repeat_proof_support',[284,285],yib2,proof2,'support');edge('context.repeat_identity',[285],local2,proof2,'support')
general2=claim('context.repeat_general',[286],'The reply restores general eligibility.',['Repeated rejection of attempted source'])
water2=claim('context.repeat_water',[286],'Rav Yosef says Rabbi teaches not to pour out well water when others need it.',['Repeated metaphor explaining consideration for others'],'Rav Yosef reporting Rabbi',u=['Raw Rabbi left unexpanded.'])
edge('context.repeat_water_basis',[286],water2,general2,'support')
edge('context.repeat_identity_basis',[285],identity2,proof2,'support')
edge('context.repeat_identity_rejected',[285,286],general2,identity2,'objection')
edge('context.repeat_answer',[284,286],general2,qmeaning2,'answer');edge('context.repeat_correction',[285,286],general2,local2,'correction');edge('context.repeat_proof_reject',[285,286],general2,proof2,'objection')
quoted2=claim('context.repeat_both',[287],'The repeated cited wording assigns chalitzah to her and her co-wife.',['Literal wording immediately questioned'],'cited teaching','challenged')
qboth2=q('context.repeat_both_q',[287],'Can both be required to perform chalitzah?')
either2=claim('context.repeat_either',[287],'First repair says either she or her co-wife performs chalitzah.',['First proposed correction'],'anonymous Gemara','provisional')
qalt2=q('context.repeat_repair_q',[287],'Since wording is being repaired, why not instead differentiate the woman and co-wife?')
she2=claim('context.repeat_she',[287],'The alternative repair assigns chalitzah to the returned divorcee herself.',['Second repaired reading'])
coch2=claim('context.repeat_cochal',[287],'The alternative repair permits chalitzah for the co-wife.',['One option'])
coy2=claim('context.repeat_coyib',[287],'The alternative repair permits yibbum for the co-wife.',['Other option'])
edge('context.repeat_first',[287],either2,quoted2,'correction');edge('context.repeat_first_answer',[287],either2,qboth2,'answer')
for key,cid in [('she',she2),('cochal',coch2),('coyib',coy2)]:edge('context.repeat_second_'+key,[287],cid,qalt2,'answer')
edge('context.repeat_alt',[287],coy2,either2,'qualification')

def strings(x):
 if isinstance(x,str):return {x}
 if isinstance(x,list):return set().union(*(strings(y) for y in x)) if x else set()
 if isinstance(x,dict):return strings(list(x.values()))
 return set()
while True:
 more=[k for k,x in old.items() if k not in changes and strings([x['content'],x['links']])&set(changes)]
 if not more:break
 for k in more:rev(k)
mp={k:x['id'] for k,x in changes.items()}
def repl(x):
 if isinstance(x,str):return mp.get(x,x)
 if isinstance(x,list):return [repl(y) for y in x]
 if isinstance(x,dict):return {k:repl(y) for k,y in x.items()}
 return x
for x in changes.values():x['content']=repl(x['content']);x['links']=repl(x['links']);p['records'].append(x)
for c in state['coverage']:
 if set(c['record_ids'])&set(changes):p['coverage'].append(repl({k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'}))
active={k:x for k,x in old.items() if k not in changes};active.update({x['id']:x for x in p['records']})
for s,role in zip(core,roles):
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  matches=[x['id'] for x in active.values() if x['layer']==layer and any(e['segment_id']==s['id'] for e in x['evidence'])]
  if layer=='reconciliation':matches=[x['id'] for x in active.values() if x['layer'] in ['claims','edges','structure'] and any(e['segment_id']==s['id'] for e in x['evidence'])]
  p['coverage'].append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if matches else 'none_found_after_pass',record_ids=matches,rationale=role+'. Full source/continuation read through12a4; prior accepted context258–268 reused. Counterclaims, named transmission, alternatives and omission check retained. '+('Evidence-bearing '+layer+' rows.' if matches else 'No explicit '+layer+' finding after pass; no fabricated findings.')))
for x in p['records']:
 for e in x['evidence']:
  s=next(s for s in inv if s['id']==e['segment_id']);assert s['text'][e['start_char']:e['end_char']]==e['quote']
 for k in x['links']:assert k in active
for c in p['coverage']:
 for k in c['record_ids']:assert any(e['segment_id']==c['segment_id'] for e in active[k]['evidence'])
(out/'INITIAL_PROPOSAL.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'PINS.json').write_text(json.dumps(dict(parent_snapshot=cur,source_path=str(src),source_sha256=h(src),source_schema_path=str(ss),source_schema_sha256=h(ss),contract_sha256=h(cp),actual_active_run=a,core_refs=[s['ref'] for s in core],core_indices=[s['source_index'] for s in core],revision_map=mp,independent_reading_seen=False,context_refs=[s['ref'] for s in inv[278:288]],uncertainties=['Prior258–268 semantic context reused, including bracketed attribution and euphemistic seclusion clarification.','First and second inquiry versions invert settled/open status; do not merge their questions or proof branches.','Rav Yehuda asks Rav Sheshet here; not a Rav Yehuda-to-Rav transmission.','Eligible/ineligible proof identification rejected; general eligibility restored by Rav Yosef maxim in context.','Two repeated proof cycles remain separate occurrences, not duplicate topics merged.','Rabbi identity in maxim unexpanded.','Later Yohanan inquiry versions preserve uncertainty about strength of a-fortiori; no definitive global co-wife ruling manufactured.','Open core structure has futurecontext278–287 not counted toward coverage.']),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(proposal=h(out/'INITIAL_PROPOSAL.json'),records=len(p['records']),revisions=len(changes))))
