"""Manual source-first RH019; no independent labels consulted."""
import json,sys,copy
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_rosh_hashanah');BASE='8bdeb88dc3f672aa0102f1056b8b108206a4f02fa97207aae37ae89187b24f1f'
job,segs=runner.load(J);state=runner.current(J);assert runner.sha(runner.encoded(state))==BASE;runner.authorize(J,'L03/rosh_hashanah',3)
S={s['ref'].removeprefix('Rosh Hashanah '):s for s in segs.values()};old={r['id']:r for r in state['records']};P='rh.e3.b019.';PRE='rh.e3.b018.'
p={k:job[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/rosh_hashanah',epoch=3,execution={'route':'interactive_agent','agent_id':'/root/rosh_hashanah','model_id':None},records=[],coverage=[],open_tails=[])
refs=['13b:12']+['14a:'+str(i) for i in range(1,12)]+['14b:'+str(i) for i in range(1,9)]
def ev(ref):
 s=S[ref];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,l,rr,c,links=(),unc=(),origin='source_paraphrase'):
 if isinstance(rr,str):rr=[rr]
 r=dict(id=P+k,layer=l,evidence=[ev(x) for x in rr],content=c,links=list(links),uncertainty=list(unc),origin=origin);p['records'].append(r);return r['id']
C={};Q={}
def claim(k,rr,text,holder='anonymous Gemara',cond=(),mode='asserted',status='Local stated interpretation; no external factual or legal certification',unc=()):
 C[k]=add(k,'claims',rr,dict(proposition=text,conditions=list(cond),scope='Local water/year classifications, tree New Year and Akiva etrog episode; source occurrences retained',assertion_mode=mode),unc=unc)
 add(k+'.p','positions',rr,dict(holder_candidates=[holder],claim_id=C[k],question_id=None,conditions=list(cond),local_status=status),links=[C[k]],unc=unc);return C[k]
def q(k,rr,text):Q[k]=add(k,'questions',rr,dict(formulation=text,question_origin='explicit',conditions=[],answer_set_status='partial'));return Q[k]
def edge(k,rr,a,b,rel):return add(k,'edges',rr,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),links=[a,b])
def attr(k,rr,surface,role,scope,candidates=(),chain=(),unc=()):return add(k,'attributions',rr,dict(surface=surface,role=role,scope=scope,candidates=list(candidates),transmission_chain=list(chain)),unc=unc)
r=copy.deepcopy(old[PRE+'mixing']);r['id']=P+'mixing';r['supersedes']=PRE+'mixing'
for k in ['review_state','release_state','ml_eligible']:r.pop(k,None)
r['evidence'] += [ev(x) for x in refs[:6]];r['content']['boundary']='closed';r['content']['title']='Rooting, mixture and Shmuel completion criterion with full scope explanation';p['records'].append(r)
for cell in state['coverage']:
 if PRE+'mixing' in cell['record_ids']:
  cell=copy.deepcopy(cell);cell.pop('proposal_execution',None);cell['record_ids']=[P+'mixing' if x==PRE+'mixing' else x for x in cell['record_ids']];cell['rationale']+=' Shmuel continuation closed through14a5 with immutable successor.';p['coverage'].append(cell)
add('water','structure',refs[6:9],dict(title='Previous-year water versus majority-water crop classifications',primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
add('tree_reason','structure',refs[9:11],dict(title='Tree New Year rainfall and remaining season',primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
add('akiva','structure',refs[11:],dict(title='Akiva etrog double tithing, competing accounts and date challenge',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference');p['open_tails']=[P+'akiva']
roles={'14a:6':'Yosi the Galilean previous-year-water analogy','14a:7':'Akiva majority-water analogy','14a:8':'Difference question and Abbahu stopped-watering crop citation','14a:9':'Tree date and Elazar reporting Oshaya rainfall rationale','14a:10':'Clarify despite remaining season','14a:11':'Akiva first-Shevat double-tithe episode','14b:1':'Initial episode assigns tithes to Shammai/Hillel','14b:2':'Yosi barYehudah substitutes Gamliel/Eliezer account','14b:3':'Gamliel etrog classification quoted','14b:4':'Eliezer tree classification quoted','14b:5':'Double-stringency challenge and quoted school consistency rules','14b:6':'Akiva unsure which date Hillel taught','14b:7':'Yosi version repeated and first-Shevat date challenged','14b:8':'Hanina or Hananya previous-Shevat fruit explanation'}
for ref,role in roles.items():add('u'+ref,'utterances',ref,dict(textual_voice='Baraita or Gemara with separately recorded explicit authorities',discourse_role=role,composition='composite'))
attr('yosi','14a:6','רבי יוסי הגלילי אומר','quoted_authority','Previous-year-water analogy',['Rabbi Yosi the Galilean'])
attr('akiva_water','14a:7','ר״ע אומר','quoted_authority','Majority-water analogy',['Rabbi Akiva'],unc=['Conventional expansion of printed ר״ע; full name not printed here.'])
for prefix,ref,holder,basis in [('yosi','14a:6','Rabbi Yosi the Galilean','water of the previous year'),('akiva','14a:7','Rabbi Akiva','majority water (רוב מים)')]:
 claim(prefix+'_threshing_water',ref,'Produce of the threshing floor grows on '+basis+'.',holder=holder)
 claim(prefix+'_winepress_water',ref,'Produce of the winepress grows on '+basis+'.',holder=holder)
 claim(prefix+'_threshing_year',ref,'Threshing-floor produce is tithed for the previous year.',holder=holder)
 claim(prefix+'_winepress_year',ref,'Winepress produce is tithed for the previous year.',holder=holder)
 claim(prefix+'_general',ref,'Other produce growing on '+basis+' is likewise tithed for the previous year.',holder=holder,cond=['Matches the stated threshing-floor/winepress characteristic'])
 claim(prefix+'_vegetable_water',ref,'Vegetables grow on '+('water of the coming year' if prefix=='yosi' else 'all water (כל מים)')+'.',holder=holder)
 claim(prefix+'_vegetable_year',ref,'Vegetables are excluded and tithed for the coming year.',holder=holder)
 for k in ['threshing_water','winepress_water','threshing_year','winepress_year']:edge(prefix+'_'+k+'_analogy',ref,C[prefix+'_'+k],C[prefix+'_general'],'support')
 edge(prefix+'_vegetable_basis',ref,C[prefix+'_vegetable_water'],C[prefix+'_vegetable_year'],'support')
edge('water_alternatives',['14a:6','14a:7'],C['akiva_general'],C['yosi_general'],'distinction')
q('water_difference','14a:8','What practical difference separates the two water classifications?')
claim('difference_crops','14a:8','The difference concerns בצלים הסריסין and Egyptian bean.',holder='Abbahu',unc=['No unsupplied named assignment of each outcome to a tanna; crop term retained raw.'])
attr('abbahu','14a:8','א״ר אבהו','speaker','Practical difference answer',['Abbahu (א״ר title abbreviated)'])
edge('water_difference_answer','14a:8',C['difference_crops'],Q['water_difference'],'answer')
for typ,name in [('onions','בצלים הסריסין'),('bean','Egyptian bean')]:
 for suff,text,cond in [('prior','is tithed for the preceding year','Water withheld for30days before New Year'),('seventh_allow','is permitted in seventh year','Water withheld for30days before New Year'),('seventh_forbid','is forbidden in seventh year','Water not withheld for the specified30days before New Year'),('next','is tithed for the coming year','Water not withheld for the specified30days before New Year')]:claim(typ+'_'+suff,'14a:8',name+' '+text+'.',holder='quoted Mishnah',cond=[cond])
claim('tree_date','14a:9','The quoted tree New Year is first of Shevat.',holder='Mishnah lemma')
q('tree_why','14a:9','Why is that date tree New Year?')
claim('rain_majority','14a:9','Most of the year’s rains have already fallen.',holder='Elazar reporting Oshaya')
claim('season_remaining','14a:9','Most of the season still lies ahead.',holder='Elazar reporting Oshaya')
attr('elazar_oshaya','14a:9','אמר רבי אלעזר א״ר אושעיא','transmitter','Rain/season explanation',['Rabbi Elazar','Oshaya (א״ר title abbreviated)'],['Rabbi Elazar','Oshaya (א״ר title abbreviated)'])
edge('rain_answer','14a:9',C['rain_majority'],Q['tree_why'],'answer')
q('season_meaning','14a:10','What does the combination of rains past and season ahead mean?')
claim('despite_season','14a:10','The explanation is that most rain has fallen despite most of the season remaining.',holder='anonymous clarification')
edge('season_answer','14a:10',C['despite_season'],Q['season_meaning'],'answer');edge('rain_qualification',['14a:9','14a:10'],C['despite_season'],C['rain_majority'],'qualification')
claim('akiva_picking','14a:11','Akiva picked an etrog on first Shevat in the initial report.',holder='anonymous baraita',status='Reported episode; date revised in alternative Ravina account in14b9')
claim('two_tithes','14a:11','Akiva practiced two tithings on that etrog.',holder='anonymous baraita')
claim('shammai_tithe','14b:1','One tithing followed Beit Shammai.',holder='initial episode account')
claim('hillel_tithe','14b:1','One tithing followed Beit Hillel.',holder='initial episode account')
for k in ['shammai_tithe','hillel_tithe']:edge(k+'_scope',['14a:11','14b:1'],C[k],C['two_tithes'],'qualification')
attr('akiva_episode','14a:11','מעשה בר״ע','position_holder','Etrog episode agent',['Rabbi Akiva'],unc=['Conventional expansion of printed ר״ע; episode agent, not narrator.'])
claim('yby_not_schools','14b:2','Yosi bar Yehudah denies the two-school account of Akiva’s practice.',holder='Rabbi Yosi bar Yehudah')
claim('yby_gamliel','14b:2','On his account Akiva followed Rabban Gamliel’s practice for one tithing.',holder='Rabbi Yosi bar Yehudah')
claim('yby_eliezer','14b:2','On his account Akiva followed Rabbi Eliezer’s practice for the other.',holder='Rabbi Yosi bar Yehudah')
attr('yby','14b:2','ר׳ יוסי בר יהודה אומר','quoted_authority','Alternative episode account',['Rabbi Yosi bar Yehudah'])
for k in ['shammai_tithe','hillel_tithe']:edge('yby_reject_'+k,['14b:1','14b:2'],C['yby_not_schools'],C[k],'objection')
for k in ['yby_gamliel','yby_eliezer']:edge(k+'_scope',['14a:11','14b:2'],C[k],C['two_tithes'],'qualification')
for k,subject in [('orlah','orlah'),('revai','fourth-year produce'),('seventh','seventh-year law')]:claim('gamliel_'+k,'14b:3','Etrog is like a tree for '+subject+'.',holder='Rabban Gamliel')
claim('gamliel_tithe','14b:3','Etrog resembles vegetables for tithing: its tithe follows picking.',holder='Rabban Gamliel')
attr('gamliel','14b:3','דברי ר״ג','quoted_authority','Etrog classification',['Rabban Gamliel'],unc=['Conventional expansion of printed ר״ג, established by full name in14b2.'])
claim('eliezer_tree','14b:4','Etrog is like a tree in every respect.',holder='Rabbi Eliezer')
attr('eliezer','14b:4','ר׳ אליעזר אומר','quoted_authority','Etrog classification',['Rabbi Eliezer'])
edge('etrog_views',['14b:3','14b:4'],C['eliezer_tree'],C['gamliel_tithe'],'distinction')
q('two_stringencies','14b:5','May one practice two conflicting stringencies?')
claim('law_hillel','14b:5','The quoted baraita says the law is always like Beit Hillel.',holder='quoted baraita',unc=['Same citation also permits choosing a school; do not harmonize the textual juxtaposition beyond this passage.'])
claim('choose_shammai','14b:5','The citation says one wishing to follow Beit Shammai may do so.',holder='quoted baraita')
claim('choose_hillel','14b:5','The citation says one wishing to follow Beit Hillel may do so.',holder='quoted baraita')
claim('mixed_leniencies','14b:5','One combining the leniencies of both schools is called wicked.',holder='quoted baraita')
claim('mixed_stringencies','14b:5','One combining both schools’ stringencies is described by the fool-walking-in-darkness verse.',holder='quoted baraita')
claim('consistent_shammai','14b:5','Following Beit Shammai requires its leniencies and stringencies together.',holder='quoted baraita')
claim('consistent_hillel','14b:5','Following Beit Hillel requires its leniencies and stringencies together.',holder='quoted baraita')
edge('double_challenge',['14a:11','14b:5'],C['mixed_stringencies'],C['two_tithes'],'objection')
claim('akiva_unsure','14b:6','Akiva was uncertain about the teaching he had learned.',holder='anonymous explanation of Akiva')
claim('hillel_first_option','14b:6','One possibility in his uncertainty was Hillel taught first Shevat.',mode='hypothetical',holder='Akiva’s unresolved recollection')
claim('hillel_fifteenth_option','14b:6','The other possibility was Hillel taught fifteenth Shevat.',mode='hypothetical',holder='Akiva’s unresolved recollection')
edge('uncertainty_answer',['14b:5','14b:6'],C['akiva_unsure'],Q['two_stringencies'],'answer')
for k in ['hillel_first_option','hillel_fifteenth_option']:edge(k+'_scope','14b:6',C[k],C['akiva_unsure'],'qualification')
claim('yby_repeat_not','14b:7','Yosi bar Yehudah’s rejection of the two-school account is repeated.',holder='Rabbi Yosi bar Yehudah',status='Distinct repeated occurrence')
claim('yby_repeat_gamliel','14b:7','His account follows Rabban Gamliel for one side.',holder='Rabbi Yosi bar Yehudah',status='Distinct repeated occurrence')
claim('yby_repeat_eliezer','14b:7','His account follows Rabbi Eliezer for the other side.',holder='Rabbi Yosi bar Yehudah',status='Distinct repeated occurrence')
q('first_shammai','14b:7','Does not first Shevat follow Beit Shammai, contrary to that account?')
attr('yby_repeat','14b:7','ר׳ יוסי בר יהודה אומר','quoted_authority','Repeated alternative account',['Rabbi Yosi bar Yehudah'])
claim('prior_shevat','14b:8','The case concerns an etrog whose fruit formed before the fifteenth of the other/prior Shevat.',holder='Hanina or Hananya',cond=['Explanation retaining reported first-Shevat picking'],unc=['Preserve דאידך שבט; relative prior-year interpretation is contextual.'])
claim('earlier_possible','14b:8','In principle the same practice could have occurred even earlier.',holder='Hanina or Hananya')
claim('incident_date','14b:8','The stated date was simply how the incident occurred.',holder='Hanina or Hananya')
attr('hanina_variant','14b:8','א״ר חנינא ואיתימא ר׳ חנניא','speaker','Prior-Shevat fruit explanation',['Hanina','Hananya'],unc=['Explicit alternate attribution; do not choose a name or silently expand abbreviated titles.'])
for k in ['prior_shevat','earlier_possible','incident_date']:edge(k+'_answer',['14b:7','14b:8'],C[k],Q['first_shammai'],'answer')
# Ravina alternative completes episode in uncounted continuation; no overwrite of earlier report.
add('context.u14b9','utterances','14b:9',dict(textual_voice='Ravina alternative reconstruction',discourse_role='Join teaching and change episode date/account',composition='composite'))
claim('context.ravina_join','14b:9','Ravina says to combine the teaching.',holder='Ravina')
claim('context.not_first','14b:9','The incident was not on first Shevat in Ravina’s reconstruction.',holder='Ravina')
claim('context.fifteenth','14b:9','The incident was on fifteenth Shevat in that reconstruction.',holder='Ravina')
claim('context.not_schools','14b:9','The practice did not follow Shammai and Hillel in that reconstruction.',holder='Ravina')
claim('context.gamliel','14b:9','It followed Rabban Gamliel’s practice on one side.',holder='Ravina')
claim('context.eliezer','14b:9','It followed Rabbi Eliezer’s practice on the other side.',holder='Ravina')
attr('context.ravina','14b:9','רבינא אמר','speaker','Alternative combined teaching',['Ravina'])
edge('context.date_correction',['14a:11','14b:9'],C['context.fifteenth'],C['akiva_picking'],'correction');edge('context.date_alternative',['14b:8','14b:9'],C['context.fifteenth'],C['incident_date'],'distinction')
for k in ['shammai_tithe','hillel_tithe']:edge('context.reject_'+k,['14b:1','14b:9'],C['context.not_schools'],C[k],'objection')
for k in ['gamliel','eliezer']:edge('context.'+k+'_scope',['14a:11','14b:9'],C['context.'+k],C['two_tithes'],'qualification')
rationales=['Shmuel completion criterion and forgotten statement reused.','Rejected inference that ruling implies mixing reused.','Rejected inference of sages outcome reused.','Apparent Shmuel contradiction resolved by completion reused.','Separate grain/olive overgeneralizations blocked.','Explicit redundancy question and separate wine/oil exceptions.','Yosi water analogy, premises and vegetable exception.','Akiva majority/all-water alternative, no forced hydrological expansion.','Difference question and Abbahu crop answer;two crops xfour condition/outcome cells.','Tree-date question, rain majority, remaining season and exact report chain.','Despite-season clarification question and answer.','Akiva first-Shevat picking and double tithing initially reported; later Ravina alternative preserved.','Two school-specific tithings distinct across folio.','Yosi alternate Gamliel/Eliezer account rejects initial schools assignment.','Three tree classifications and picking-tithe classification split.','Eliezer all-tree view distinct.','Two-stringency question; quoted ruling/choice/consistency clauses kept without invented harmonization.','Akiva recollection uncertainty explains conduct, two Hillel dates remain alternatives.','Yosi repeated account preserved as new occurrence; first-Shevat objection.','Hanina/Hananya attribution alternatives, prior-Shevat formation and incidental-date explanation; Ravina reconstruction retained in context.']
combined={r['id']:r for r in state['records'] if r['release_state']=='valid' and r['id']!=PRE+'mixing'};combined.update({r['id']:r for r in p['records']})
for ref,why in zip(refs,rationales):
 sid=S[ref]['id']
 for layer in runner.LAYERS:
  ids=[r['id'] for r in combined.values() if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  reason=why+' Actual '+layer+' pass; original indices retained; full episode continuation through14b9 read.'
  if layer=='reconciliation':reason='Omission reread: '+reason+' Prior six context cores reused; later context not counted.'
  elif not ids:reason+=' No additional supported record after pass; existing reported voice scoped by adjacent records.'
  p['coverage'].append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=reason))
runner.validate_apply(state,p,segs,job);runner.immutable(OUT/'INITIAL_PROPOSAL.json',runner.encoded(p));runner.immutable(OUT/'SOURCE_RECONCILIATION.json',runner.encoded({'base_snapshot':BASE,'core_refs':refs,'source_indices':[S[x]['source_index'] for x in refs],'omission_rationales':dict(zip(refs,rationales)),'context_read':'13b11 prior;14b9 episode closure;14b10–15b7 further boundary context read but only14b9 produced','reused_records':'Six Shmuel context cores reused, no duplicate claims.','uncertainties':['Raw water and crop terms retained, no forced tanna outcome allocation.','Abbreviated titles and explicit Hanina/Hananya alternatives qualified.','Quoted Hillel law and choice clauses not silently reconciled.','Akiva episode has competing date/accounts, not one harmonized history.'],'next_source':'Rosh Hashanah14b:9','open_tail':P+'akiva','independent_reading_seen':False}));print(json.dumps({'rows':len(p['records']),'proposal':runner.sha(runner.encoded(p))}))
