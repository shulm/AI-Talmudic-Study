import json,hashlib,copy
from pathlib import Path
root=Path.cwd();out=Path(__file__).parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_nazir');r=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=r(out.parent/'bounded_001_20261127/PINS.json');a=r(Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/ACTIVE_RUN.json'));cp=root/a['contract_path'];assert h(cp)==a['contract_sha256']==pins['contract_sha256'];contract=r(cp)
for f,sha in contract['production_files'].items():assert h(root/f)==sha
assert h(Path(pins['source_path']))==pins['source_sha256'];assert h(Path(pins['source_schema_path']))==pins['source_schema_sha256'];assert r(job/'OWNER.json')==pins['owner'];cur=r(job/'CURRENT.json')['snapshot_sha256'];assert cur=='ac5716e058444e85f01c14acae5eb787dbdb41ec92f283a9eb999d42856782b7';assert h(job/'snapshots'/(cur+'.json'))==cur;state=r(job/'snapshots'/(cur+'.json'));assert state['open_tails']==['naz005.lifelong_interval'];inv=r(job/'source_inventory.json');raw=r(Path(pins['source_path']))['text'];core=inv[90:110]
for s in inv[90:131]:i,j=s['source_index'];assert raw[i][j]==s['text']
meta=r(job/'JOB.json');p={k:meta[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='/root/lead_l01_l03',epoch=1,execution=dict(route='interactive_agent',agent_id='/root/yevamot',model_id=None),records=[],coverage=[],open_tails=['naz006.duration_gemara'])
def ev(i,q=None):
 s=inv[i];t=s['text'];a=0 if q is None else t.index(q);b=len(t) if q is None else a+len(q);return dict(segment_id=s['id'],start_char=a,end_char=b,quote=t[a:b])
def rec(k,l,inds,c,links=None,u=None,origin='source_paraphrase'):
 rid='naz006.'+k;p['records'].append(dict(id=rid,layer=l,evidence=[ev(*i) if isinstance(i,tuple) else ev(i) for i in inds],content=c,origin=origin,links=list(links or []),uncertainty=list(u or [])));return rid
def claim(k,inds,text,cond=None,holder='anonymous Gemara',mode='asserted',u=None):
 cid=rec(k,'claims',inds,dict(proposition=text,conditions=list(cond or []),scope='Local formula explanation, quoted rule or marked continuation context',assertion_mode=mode),u=u);rec(k+'.p','positions',inds,dict(holder_candidates=[holder],claim_id=cid,question_id=None,conditions=list(cond or []),local_status=mode+' at this source stage; alternatives preserved'),[cid],u);return cid
def q(k,inds,text):return rec(k,'questions',inds,dict(formulation=text,question_origin='explicit',conditions=[],answer_set_status='partial'))
def edge(k,inds,x,y,rel):return rec(k,'edges',inds,dict(source_id=x,target_id=y,relation=rel,explicitness='source_explicit'),[x,y])
def attr(k,inds,surface,role,candidates,scope,chain=None):return rec(k,'attributions',inds,dict(surface=surface,role=role,candidates=list(candidates),scope=scope,transmission_chain=list(chain or [])))
gone={x['supersedes'] for x in state['records'] if 'supersedes'in x};old={x['id']:x for x in state['records'] if x['id'] not in gone};changes={}
def revise(oid,content=None,inds=None):
 if oid not in changes:
  n={k:copy.deepcopy(old[oid][k]) for k in ['id','layer','evidence','content','origin','uncertainty','links']};n['id']='naz006.revised.'+oid;n['supersedes']=oid;changes[oid]=n
 n=changes[oid]
 if content:n['content'].update(content)
 if inds is not None:n['evidence']=[ev(i) for i in inds]
 return n['id']
revise('naz005.lifelong_interval',dict(title='Absalom interval alternatives, lexical objections, practical differences and forty-year interpretation',boundary='closed'),list(range(84,99)))
rec('duration_mishnah','structure',[99],dict(title='Unspecified naziriteship thirty days: Mishnah',primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
rec('duration_gemara','structure',list(range(100,110)),dict(title='Rav Matna and Bar Padda duration derivations and Mishnah objections; continuation remains',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference',u=['Full continuation read through7a1; next Mishnah7a2 boundary. Context110–129 uncounted.'])
roles=['Thirty-day alternative and months lexical filter','Yamim/yamimah alternative and exact-form preference','School Yishmael return/arrival equivalence objection','Prefer matching expression where available','Alternative inquiry on distribution of four annual intervals','Nehorai thirty-day hair-weight reason','Yosi weekly interval practical difference question','Two practical differences: festival and Friday timing','Forty years since king request; transmission and Samuel chronology','Mishnah unspecified naziriteship thirty days','Source question; Rav Matna יהיה numerical value','Bar Padda twenty-nine נזיר/נזרו occurrences','Why Rav Matna not use occurrence count','Rav Matna exegetical uses: commanded wine and overlapping vows','Bar Padda count-use answer','Mishnah thirty challenges Bar Padda','Bar Padda includes shaving/offering day in Mishnah count','Day31 shaving Mishnah challenges Bar Padda','Day30 valid ending supports Bar Padda; complete-days first clause','Rav Matna partial-day-as-whole answer']
for i,role in zip(range(90,110),roles):
 rec('u'+str(i),'utterances',[i],dict(textual_voice='Mishnah and Gemara with named derivations and quoted teachings',discourse_role=role,composition='composite'))
 if not any(x['layer']=='attributions' and any(e['segment_id']==inv[i]['id'] for e in x['evidence']) for x in old.values()):attr('anon'+str(i),[i],'anonymous framing','anonymous',[],role)
# Prior90–98 source-first context is retained. Add explicit Nehorai reason question, not duplicate claims.
qweight=q('nehorai_reason',[95],'What is Rabbi Nehorai’s reason for a thirty-day haircut interval?');edge('weight_answer',[95],'naz005.context.priest_weight',qweight,'answer')
mishnah=claim('thirty_mishnah',[99],'Unspecified naziriteship is thirty days.',['Mishnah wording; competing explanations of its counting follow'],'anonymous Mishnah')
qsource=q('duration_source',[100],'From where is the stated duration derived?')
matna=claim('matna_thirty',[100],'Rav Matna derives thirty from the numerical value of יהיה in קדוש יהיה.',['Thirty-day derivation; partial-day qualification follows'],'Rav Matna')
attr('matna',[100],'אמר רב מתנא','speaker',['Rav Matna'],'יהיה numerical derivation')
edge('matna_source_answer',[100],matna,qsource,'answer');edge('matna_mishnah_basis',[99,100],matna,mishnah,'support')
padda=claim('padda_twenty_nine',[101],'Bar Padda derives twenty-nine from the occurrences of נזיר/נזרו in the Torah.',['Count asserted by source; not independently recounted Torah tokens'],'Bar Padda')
attr('padda',[101],'בר פדא אמר','speaker',['Bar Padda'],'Occurrence-count derivation; source spelling preserved')
edge('padda_source_answer',[100,101],padda,qsource,'answer');edge('duration_difference',[100,101],padda,matna,'distinction')
qcount=q('matna_count_q',[102],'Why does Rav Matna not also derive from נזיר/נזרו?')
uses=claim('matna_exegesis',[103],'Rav Matna’s reply treats these expressions as needed for derivation.',['Reply in his voice, not an independently named transmitter'],'reply on Rav Matna’s behalf')
wine=claim('commanded_wine',[103],'מיין ושכר יזיר prohibits commanded wine as it does discretionary wine.',['Quoted exegetical use; exact referent of wine of commandment not resolved here'],'Rav Matna explanation')
vows=claim('vow_on_vow',[103],'נזיר להזיר teaches that naziriteship can take effect upon naziriteship.',['Quoted exegetical use; later scheduling mechanics not invented'],'Rav Matna explanation')
edge('exegesis_answer',[102,103],uses,qcount,'answer');edge('wine_exegesis',[103],wine,uses,'support');edge('vow_exegesis',[103],vows,uses,'support')
freecount=claim('padda_count_basis',[104],'Bar Padda’s reply treats at least one occurrence as available for counting, and from that treats all as counted.',['Source’s rhetorical ליכא חד... argument; does not deny that some expressions have exegetical uses'],'reply on Bar Padda’s behalf')
edge('count_reply',[103,104],freecount,uses,'objection');edge('count_basis',[101,104],freecount,padda,'support')
qthirty=q('padda_mishnah_q',[105],'The Mishnah says thirty; how does that fit Bar Padda?')
thirtyrepeat=claim('thirty_quote',[105],'The cited Mishnah states unspecified naziriteship is thirty days.',['Repeated occurrence of current Mishnah'],'anonymous Mishnah')
edge('thirty_challenge',[101,105],thirtyrepeat,padda,'objection')
shaveday=claim('padda_shaving_day',[106],'Day thirty is the shaving day in Bar Padda’s explanation.',['Explains Mishnah thirty label'],'reply on Bar Padda’s behalf')
offerday=claim('padda_offering_day',[106],'Offerings are brought on day thirty in that explanation.',['Same explanation, separate act'],'reply on Bar Padda’s behalf')
countthirty=claim('padda_mishnah_label',[106],'The Mishnah says thirty because it includes that day of shaving and offerings.',['Interpretation of Mishnah count, not abandonment of twenty-nine basis'],'reply on Bar Padda’s behalf')
edge('padda_mishnah_answer',[105,106],countthirty,qthirty,'answer');edge('shaving_label_basis',[106],shaveday,countthirty,'support');edge('offer_label_basis',[106],offerday,countthirty,'support');edge('mishnah_label_scope',[99,106],countthirty,mishnah,'qualification')
day31=claim('day31_shaving',[107],'One who says הריני נזיר shaves on day thirty-one in the cited first clause.',['Quoted first clause; completion-language interpretation follows'],'cited Mishnah')
q31=q('padda_day31_q',[107],'Day thirty-one fits Rav Matna but how does it fit Bar Padda?')
edge('day31_challenge',[101,107],day31,padda,'objection')
day30=claim('day30_valid',[108],'The cited ending says that if he shaved on day thirty he fulfilled the requirement.',['After-the-fact validity, not initial instruction to shave then'],'cited Mishnah')
fullfirst=claim('padda_complete_first',[108],'Bar Padda reads the first clause as though he had specified complete days.',['First-clause interpretation under Bar Padda'],'reply on Bar Padda’s behalf')
edge('day30_padda_support',[101,108],day30,padda,'support');edge('complete_first_scope',[107,108],fullfirst,day31,'qualification');edge('day31_answer',[107,108],fullfirst,q31,'answer')
qmatna=q('matna_day30_q',[109],'How does the day-thirty-valid ending fit Rav Matna?')
partial=claim('matna_partial_day',[109],'Rav Matna treats part of a day as the whole day.',['Explains day-thirty after-the-fact validity; not all explicit-complete-days cases'],'Rav Matna explanation')
edge('partial_answer',[109],partial,qmatna,'answer');edge('partial_validity',[108,109],partial,day30,'support');edge('matna_scope',[100,109],partial,matna,'qualification')
# Continuation distinguishes explicit-complete declarations and two successive naziriteships.
explicit30=claim('context.explicit30_invalid',[110],'For הריני נזיר שלשים יום, shaving on day thirty does not fulfill the requirement in the cited teaching.',['Quoted case subsequently read as complete days'],'cited Mishnah')
full30=claim('context.complete30',[110],'That teaching concerns one who says complete days.',['Restriction of quoted failure rule'])
edge('context.complete_scope',[110],full30,explicit30,'qualification');edge('context.partial_exception',[109,110],full30,partial,'qualification')
first31=claim('context.two_first31',[111],'For two naziriteships the first shaving is on day thirty-one.',['Quoted initial instruction'],'cited Mishnah')
second61=claim('context.two_second61',[111],'The second shaving is on day sixty-one.',['Same two-vow schedule'],'cited Mishnah')
qpair=q('context.padda_pair_q',[111,112],'The two-vow schedule fits Rav Matna; how does it fit Bar Padda?')
first30=claim('context.two_first30',[113],'If the first shaving took place on day thirty, the ending allows it as the starting schedule for the second.',['Conditional case quoted by Bar Padda'],'cited Mishnah')
second60=claim('context.two_second60',[113],'On that condition the second shaving is on day sixty.',['First shaved day thirty'],'cited Mishnah')
fullpair=claim('context.pair_complete',[113],'Bar Padda reads the initial two-vow schedule as complete-days declarations.',['Reply preserves first-clause and ending distinction'],'reply on Bar Padda’s behalf')
edge('context.pair_answer',[112,113],fullpair,qpair,'answer');edge('context.pair_first_scope',[111,113],fullpair,first31,'qualification');edge('context.pair_second_scope',[111,113],fullpair,second61,'qualification');edge('context.pair_padda_support',[101,113],second60,padda,'support')
qmatpair=q('context.matna_pair_q',[114],'How does Rav Matna explain the second schedule?')
double30=claim('context.day30_both',[114],'Day thirty counts for both the end of the first and beginning of the second naziriteship.',['Rav Matna cites the ending'],'reply on Rav Matna’s behalf')
edge('context.matna_pair_answer',[114],double30,qmatpair,'answer')
qnovel=q('context.partial_novelty',[115],'If the point is part-day-as-whole, has it not already been stated?')
singleonly=claim('context.single_only_hyp',[115],'One might restrict part-day-as-whole to one naziriteship and not apply it across two.',['Rejected limitation'],'anonymous Gemara','rejected')
twoapply=claim('context.two_partial',[115],'The teaching applies part-day-as-whole to the two-naziriteship case as well.',['Specific added application'])
edge('context.two_corrects',[115],twoapply,singleonly,'correction');edge('context.novelty_answer',[115],twoapply,qnovel,'answer');edge('context.two_support',[114,115],twoapply,double30,'support')
second59=claim('context.day59_valid',[116],'If the second shaving is on day fifty-nine, the cited teaching says it is valid.',['Two-naziriteship setting'],'cited Mishnah')
thirtycount=claim('context.thirty_counted',[116],'Day thirty counts in the calculation.',['Given reason for day-fifty-nine validity'],'cited Mishnah')
q59=q('context.padda59_q',[116],'Why does Bar Padda need this teaching if he already holds twenty-nine?')
paddarely=claim('context.padda_relies',[117],'Bar Padda says this teaching is itself what he relies on.',['Source for his twenty-nine interpretation'],'reply on Bar Padda’s behalf')
edge('context.padda59_answer',[117],paddarely,q59,'answer');edge('context.padda59_source',[101,116,117],second59,padda,'support');edge('context.count59_reason',[116],thirtycount,second59,'support')
impure30=claim('context.impure30_all',[118],'For an unspecified vow, impurity on day thirty overturns the entire count.',['Quoted first opinion'],'cited Mishnah')
qimpure=q('context.padda_impure_q',[118],'This fits Rav Matna, but how does it fit Bar Padda?')
edge('context.impure_objection',[101,118],impure30,padda,'objection')
eliezer7=claim('context.eliezer_seven',[119],'Rabbi Eliezer says only seven are overturned in the day-thirty case.',['Cited ending; Bar Padda invokes it'],'Rabbi Eliezer')
attr('context.eliezer',[119,121],'רבי אליעזר','quoted_authority',['Rabbi Eliezer'],'Seven-day and hundred-day thirty-reset positions; source fully spells name')
qall=q('context.eliezer_all_q',[119],'If thirty complete days are required, why would all not be overturned?')
partial_el=claim('context.eliezer_partial_hyp',[120],'The proposed explanation assigns part-day-as-whole to Rabbi Eliezer.',['Provisional explanation challenged by hundred-day case'],'anonymous Gemara','challenged')
edge('context.eliezer_answer',[119,120],partial_el,qall,'answer')
hundred_all=claim('context.hundred_all',[121],'For a hundred-day vow, impurity on day hundred overturns the whole count in the first opinion.',['Quoted teaching'],'cited Mishnah')
hundred30=claim('context.hundred_eliezer30',[121],'Rabbi Eliezer overturns only thirty in that hundred-day case.',['Distinct from his seven-day result in the other case'],'Rabbi Eliezer')
q7=q('context.hundred_seven_q',[121],'If Rabbi Eliezer uses part-day-as-whole, why not overturn only seven?')
q100=q('context.hundred_all_q',[121],'If he does not use that rule, why not overturn the entire hundred?')
edge('context.partial_challenge',[120,121],hundred30,partial_el,'objection')
notpartial=claim('context.no_partial',[122],'The reply does not use part-day-as-whole in this explanation of Rabbi Eliezer.',['Replaces provisional explanation at this stage'])
edge('context.partial_correction',[120,122],notpartial,partial_el,'correction')
qwhole=q('context.then_whole_q',[122],'Then why not overturn the entire count?')
rl=claim('context.rl_completion_rule',[122],'Resh Lakish explains Rabbi Eliezer: impurity on the completion day receives the law of a nazirite from זאת תורת הנזיר ביום מלאת ימי נזרו.',['Scriptural explanation of thirty-day reset; local completion-day case'],'Resh Lakish')
attr('context.rl',[122],'אמר ריש לקיש','speaker',['Resh Lakish'],'Explains Rabbi Eliezer completion-day reset')
edge('context.rl_answer',[122],rl,qwhole,'answer');edge('context.rl_thirty',[121,122],rl,hundred30,'support')
# Suggested tannaitic alignment is expressly qualified by Rav Matna's alternative reading.
qtann=q('context.tannaim_q',[123],'Can the duration dispute be aligned with the following tannaitic dispute?')
two=claim('context.days_two_hyp',[123,124],'עד מלאת הימים could initially suggest the minimal plural, two days.',['Rejected initial reading in quoted baraita'],'baraita','rejected')
hair30=claim('context.yoshiyah_hair',[124],'Rabbi Yoshiyah derives from קדוש יהיה גדל פרע that hair growth is not less than thirty days.',['Quoted derivation'],'Rabbi Yoshiyah')
yonatan=claim('context.yonatan_complete',[125],'Rabbi Yonatan derives thirty from days requiring completion in עד מלאת הימים.',['Alternative quoted derivation'],'Rabbi Yonatan')
attr('context.yoshiyah',[124],'רבי יאשיה','quoted_authority',['Rabbi Yoshiyah'],'Hair-growth thirty-day derivation');attr('context.yonatan',[125],'רבי יונתן','quoted_authority',['Rabbi Yonatan'],'Days requiring completion derivation')
edge('context.two_corrects',[124],hair30,two,'correction')
qalign=q('context.alignment_q',[126],'Does Rav Matna align with Rabbi Yoshiyah and Bar Padda with Rabbi Yonatan?')
alignmat=claim('context.matna_alignment_hyp',[126],'The proposed alignment pairs Rav Matna with Rabbi Yoshiyah.',['Tentative alignment answered next'],'anonymous Gemara','challenged')
alignpad=claim('context.padda_alignment_hyp',[126],'The proposed alignment pairs Bar Padda with Rabbi Yonatan.',['Tentative alignment answered next'],'anonymous Gemara','challenged')
all30=claim('context.matna_all30',[127],'Rav Matna replies that both tannaim require thirty.',['His alternative interpretation; not proof Bar Padda accepts it'],'reply on Rav Matna’s behalf')
yosh_excl=claim('context.yoshiyah_until',[127],'In that explanation Rabbi Yoshiyah reads עד as excluding the endpoint.',['Rav Matna interpretation'],'Rabbi Yoshiyah as interpreted by Rav Matna')
yon_incl=claim('context.yonatan_until',[127],'Rabbi Yonatan reads עד as including the endpoint.',['Rav Matna interpretation'],'Rabbi Yonatan as interpreted by Rav Matna')
edge('context.alignment_answer',[126,127],all30,qalign,'answer');edge('context.padda_pair_rejected',[126,127],all30,alignpad,'objection');edge('context.matna_pair_qualified',[126,127],all30,alignmat,'qualification');edge('context.until_distinction',[127],yon_incl,yosh_excl,'distinction')
qweek=q('context.week_q',[128],'Why not interpret the completion-days expression as a week?')
week=claim('context.week_no_deficit',[128],'A week has no deficient form in this comparison.',['Reply to week proposal'])
edge('context.week_answer',[128],week,qweek,'answer')
qyear=q('context.year_q',[129],'Why not a year?')
months=claim('context.months_year',[129],'The sages of Caesarea derive from לחדשי השנה that years are reckoned in months.',['Quoted calendrical derivation'],'sages of Caesarea')
notdays=claim('context.not_days_year',[129],'Years are not reckoned in days in that derivation.',['Counter to year proposal'],'sages of Caesarea')
attr('context.caesarea',[129],'רבנן דקיסרי','quoted_authority',['sages of Caesarea'],'Months rather than days for years')
edge('context.year_answer',[129],notdays,qyear,'answer');edge('context.months_basis',[129],months,notdays,'support')

edge('context.padda_impure_reply',[118,119],eliezer7,qimpure,'answer')

def strings(x):
 if isinstance(x,str):return {x}
 if isinstance(x,list):return set().union(*(strings(y) for y in x)) if x else set()
 if isinstance(x,dict):return strings(list(x.values()))
 return set()
while True:
 more=[k for k,x in old.items() if k not in changes and strings([x['content'],x['links']])&set(changes)]
 if not more:break
 for k in more:revise(k)
mp={k:x['id'] for k,x in changes.items()}
def repl(x):
 if isinstance(x,str):return mp.get(x,x)
 if isinstance(x,list):return [repl(y) for y in x]
 if isinstance(x,dict):return {k:repl(y) for k,y in x.items()}
 return x
for x in changes.values():x['content']=repl(x['content']);x['links']=repl(x['links']);p['records'].append(x)
for x in p['records']:x['content']=repl(x['content']);x['links']=repl(x['links'])
for c in state['coverage']:
 if set(c['record_ids'])&set(changes):p['coverage'].append(repl({k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'}))
active={k:x for k,x in old.items() if k not in changes};active.update({x['id']:x for x in p['records']})
for s,role in zip(core,roles):
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  matches=[x['id'] for x in active.values() if x['layer']==layer and any(e['segment_id']==s['id'] for e in x['evidence'])]
  if layer=='reconciliation':matches=[x['id'] for x in active.values() if x['layer'] in ['claims','edges','structure'] and any(e['segment_id']==s['id'] for e in x['evidence'])]
  p['coverage'].append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if matches else 'none_found_after_pass',record_ids=matches,rationale=role+'. Source-first reread through7a1; new Mishnah7a2 boundary inspected. Prior90–98 context reused; exact original indices retained. '+('Evidence-bearing '+layer+' rows after omission check.' if matches else 'No explicit '+layer+' finding after pass; no invented position/question.')))
for x in p['records']:
 for e in x['evidence']:
  s=next(s for s in inv if s['id']==e['segment_id']);assert s['text'][e['start_char']:e['end_char']]==e['quote']
 for k in x['links']:assert k in active
 assert not strings([x['content'],x['links']])&set(changes)
for c in p['coverage']:
 for k in c['record_ids']:assert any(e['segment_id']==c['segment_id'] for e in active[k]['evidence'])
(out/'INITIAL_PROPOSAL.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'PINS.json').write_text(json.dumps(dict(pins=pins,parent_snapshot=cur,core_refs=[s['ref'] for s in core],core_indices=[s['source_index'] for s in core],revision_map=mp,independent_reading_seen=False,context_refs=[s['ref'] for s in inv[110:130]],uncertainties=['Prior90–98 source context reused; alternate distribution inquiry remains unresolved.','Thirty-day Mishnah label and twenty-nine-day Bar Padda count are separate formulations with quoted explanation.','Torah occurrence count reported by source, not independently enumerated here.','Commanded wine referent not externally settled by this passage; no unsupported ritual example added.','Part-day principle qualified by complete-days declarations and successive vows.','Rabbi Eliezer provisional part-day rationale challenged and replaced by completion-day verse explanation; not merged with Rav Matna position.','Tannaitic alignment proposal is qualified by Rav Matna alternative reading requiring thirty for both.','Context110–129 remains uncounted; open structure continues until all future cores receive eight passes.']),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
import sys
sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
j,segments=runner.load(job);runner.validate_apply(copy.deepcopy(state),p,segments,j)
print(json.dumps(dict(proposal=h(out/'INITIAL_PROPOSAL.json'),records=len(p['records']),revisions=len(changes),validate_apply=True)))
