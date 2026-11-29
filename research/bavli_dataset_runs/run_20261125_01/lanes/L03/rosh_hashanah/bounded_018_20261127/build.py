"""Manual source-first RH018; no independent labels consulted."""
import json,sys,copy
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_rosh_hashanah');BASE='d2c644610100244f4cff5191bff6c32e19f830798fde59b3ce6af4ee0a2f333f'
job,segs=runner.load(J);state=runner.current(J);assert runner.sha(runner.encoded(state))==BASE;runner.authorize(J,'L03/rosh_hashanah',3)
S={s['ref'].removeprefix('Rosh Hashanah '):s for s in segs.values()};old={r['id']:r for r in state['records']};P='rh.e3.b018.';PRE='rh.e3.b017.'
p={k:job[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/rosh_hashanah',epoch=3,execution={'route':'interactive_agent','agent_id':'/root/rosh_hashanah','model_id':None},records=[],coverage=[],open_tails=[])
refs=['13a:'+str(i) for i in range(8,17)]+['13b:'+str(i) for i in range(1,12)]
def ev(ref):
 s=S[ref];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,l,rr,c,links=(),unc=(),origin='source_paraphrase'):
 if isinstance(rr,str):rr=[rr]
 r=dict(id=P+k,layer=l,evidence=[ev(x) for x in rr],content=c,links=list(links),uncertainty=list(unc),origin=origin);p['records'].append(r);return r['id']
C={};Q={}
def claim(k,rr,text,holder='anonymous Gemara',cond=(),mode='asserted',status='Local stated interpretation; no external factual or legal certification',unc=()):
 C[k]=add(k,'claims',rr,dict(proposition=text,conditions=list(cond),scope='Local one-third proof continuation and rooting/mixing/year classification discussion; original occurrences retained',assertion_mode=mode),unc=unc)
 add(k+'.p','positions',rr,dict(holder_candidates=[holder],claim_id=C[k],question_id=None,conditions=list(cond),local_status=status),links=[C[k]],unc=unc);return C[k]
def q(k,rr,text):Q[k]=add(k,'questions',rr,dict(formulation=text,question_origin='explicit',conditions=[],answer_set_status='partial'));return Q[k]
def edge(k,rr,a,b,rel):return add(k,'edges',rr,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),links=[a,b])
def attr(k,rr,surface,role,scope,candidates=(),chain=(),unc=()):return add(k,'attributions',rr,dict(surface=surface,role=role,scope=scope,candidates=list(candidates),transmission_chain=list(chain)),unc=unc)
r=copy.deepcopy(old[PRE+'third']);r['id']=P+'third';r['supersedes']=PRE+'third'
for k in ['review_state','release_state','ml_eligible']:r.pop(k,None)
r['evidence'] += [ev(x) for x in refs[:11]];r['content']['boundary']='closed';r['content']['title']='One-third crop threshold: entry omer, failed harvest proof and replacement derivation';p['records'].append(r)
for c in state['coverage']:
 if PRE+'third' in c['record_ids']:
  c=copy.deepcopy(c);c.pop('proposal_execution',None);c['record_ids']=[P+'third' if x==PRE+'third' else x for x in c['record_ids']];c['rationale']+=' One-third derivation closed through13b2 with immutable successor.';p['coverage'].append(c)
add('mixing','structure',refs[11:],dict(title='Rooting classification, mixture proposal and Shmuel rulings requiring continuation',primary=True,boundary='open_right',legacy_ids=[]),origin='editorial_inference');p['open_tails']=[P+'mixing']
# Eleven original cores already have context records; preserve actual occurrences and add narrow omissions only.
q('entry_repeat','13a:8','From where did they offer the entry omer, after establishing that they offered it?')
edge('entry_repeat_answer',['13a:8','13a:9'],PRE+'context.before_third',Q['entry_repeat'],'answer')
claim('no_growth_possible','13a:11','The entry crop may have had no growth at all before Israel’s possession.',mode='hypothetical',status='Alternative undermining precision inference, not asserted historical fact')
claim('quarter_not_proven','13a:11','Knowledge in a no-growth case would not establish ability to distinguish one-third from a quarter-grown crop.',mode='hypothetical',status='Conditional challenge to inference')
edge('no_growth_precision',['13a:10','13a:11'],C['quarter_not_proven'],PRE+'context.knowledge','objection')
roles={'13b:3':'Quoted Mishnah rooting-year crop outcomes','13b:4':'Rabbah lists classification standards and asks about these crops','13b:5':'Rabbah replies successive harvest units require rooting','13b:6':'Abaye proposes heaping and proportional mixing','13b:7':'Abaye cites Yose ben Kiper reporting Shimon Shezuri','13b:8':'Heaping procedure and same-year separations','13b:9':'Reply limits citation to Shimon Shezuri mixing view','13b:10':'Sages reject mixture premise','13b:11':'Yitzhak bar Nahmani reports Shmuel ruling; Zeira challenges from Shmuel mixture statement'}
for ref,role in roles.items():add('u'+ref,'utterances',ref,dict(textual_voice='Quoted Mishnah' if ref=='13b:3' else 'Gemara with explicit attributions recorded separately',discourse_role=role,composition='composite'))
attr('mishnah','13b:3','תנן התם','anonymous','Mishnah rooting outcomes')
for typ,name in [('rice','rice'),('millet','millet'),('poppy','פרגין'),('sesame','sesame')]:
 for suffix,text,condition in [('prior_tithe','is tithed for the preceding year','Rooted before New Year'),('seventh_permit','is permitted in the seventh year','Rooted before New Year'),('seventh_forbid','is forbidden in the seventh year','Did not root before New Year'),('next_tithe','is tithed for the following year','Did not root before New Year')]:
  claim(typ+'_'+suffix,'13b:3',name+' '+text+'.',holder='quoted Mishnah',cond=[condition],unc=['Raw crop term פרגין retained without botanical normalization.'] if typ=='poppy' else [])
attr('rabbah',['13b:4','13b:5'],'אמר רבה; הדר אמר רבה','speaker','Classification summary, question and rooting explanation',['Rabbah (printed רבה, not רבא)'])
for k,thing,stage in [('tree','tree produce','fruit formation (חנטה)'),('grain','grain','one-third growth'),('olives','olives','one-third growth'),('vegetable','vegetables','picking')]:claim(k+'_stage','13b:4','Sages classify '+thing+' by '+stage+'.',holder='Rabbah reporting sages')
q('crop_class','13b:4','Under which of those classifications did the sages place these crops?')
claim('successive','13b:5','These crops are harvested in separate successive units, פרכין פרכין.',holder='Rabbah',unc=['Preserve printed characterization; no invented harvest schedule.'])
claim('rooting','13b:5','Because of that successive harvesting, sages use rooting for these crops.',holder='Rabbah');edge('successive_reason','13b:5',C['successive'],C['rooting'],'support');edge('rooting_answer',['13b:4','13b:5'],C['rooting'],Q['crop_class'],'answer')
q('heap','13b:6','Why not heap the harvested produce together and separate new from its new portion and old from its old portion?')
attr('abaye','13b:6','א״ל אביי','speaker','Heaping proposal addressed to preceding Rabbah',['Abaye'])
claim('heap_new','13b:6','With heaping, new produce could be separated for new produce within it.',holder='Abaye proposal',mode='hypothetical',cond=['Mixture represents its constituent years; challenged in reply'])
claim('heap_old','13b:6','With heaping, old produce could be separated for old produce within it.',holder='Abaye proposal',mode='hypothetical',cond=['Mixture represents its constituent years; challenged in reply'])
q('baraita_heap','13b:7','Does not the Egyptian-bean baraita support heaping?')
attr('yosi_shimon','13b:7','רבי יוסי בן כיפר אמר משום ר״ש שזורי','transmitter','Egyptian-bean rooting and mixing teaching',['Rabbi Yosi ben Kiper','Rabbi Shimon Shezuri'],['Rabbi Yosi ben Kiper','Rabbi Shimon Shezuri'])
claim('bean_case','13b:7','The Egyptian bean was sown for seed, with some rooted before New Year and some afterward.',holder='Rabbi Yosi ben Kiper reporting Shimon Shezuri',mode='hypothetical',cond=['Sown for seed'])
for k,act,direction in [('teruma_new_old','terumah','new for old'),('teruma_old_new','terumah','old for new'),('tithe_new_old','tithing','new for old'),('tithe_old_new','tithing','old for new')]:claim(k,'13b:7','One may not separate '+act+' from '+direction+'.',holder='Shimon Shezuri via Yosi ben Kiper',cond=['Egyptian bean for seed','Rooting occurred on both sides of New Year'])
q('bean_method','13b:8','How should one proceed in that bean case?')
claim('bean_heap','13b:8','Heap the harvested beans together.',holder='Shimon Shezuri teaching',cond=['Egyptian bean for seed with split rooting years'])
for k,act,year in [('teruma_new','terumah','new'),('teruma_old','terumah','old'),('tithe_new','tithing','new'),('tithe_old','tithing','old')]:
 claim(k,'13b:8','The separation of '+act+' is from '+year+' for '+year+' within the heap.',holder='Shimon Shezuri teaching',cond=['After heaping split-rooting-year Egyptian bean crop'])
 edge(k+'_result','13b:8',C['bean_heap'],C[k],'support')
edge('bean_method_answer','13b:8',C['bean_heap'],Q['bean_method'],'answer');edge('baraita_support',['13b:7','13b:8'],C['bean_heap'],Q['heap'],'support')
claim('shimon_mixing','13b:9','Shimon Shezuri holds there is effective mixture.',holder='Reply to Abaye about Shimon Shezuri')
claim('sages_no_mixing','13b:10','The sages hold there is no effective mixture.',holder='sages as reported in reply')
attr('reply_frame',['13b:9','13b:10'],'א״ל ר״ש שזורי קאמרת; ורבנן סברי','anonymous','Reply to Abaye distinguishes cited Shimon from sages',unc=['Reply follows Rabbah/Abaye dialogue but no fresh explicit personal name for reply.'])
edge('shimon_qualification',['13b:8','13b:9'],C['shimon_mixing'],C['bean_heap'],'qualification');edge('sages_answer',['13b:6','13b:10'],C['sages_no_mixing'],Q['heap'],'answer');edge('mixing_distinction',['13b:9','13b:10'],C['sages_no_mixing'],C['shimon_mixing'],'distinction')
claim('shmuel_ruling','13b:11','Shmuel rules like Yosi ben Kiper’s report in Shimon Shezuri’s name.',holder='Shmuel via Rabbi Yitzhak bar Nahmani',unc=['Continuation grounds agreement in completion of fruit, not acceptance of Shimon’s mixing premise.'])
attr('yitzhak_shmuel','13b:11','א״ר יצחק בר נחמני אמר שמואל','transmitter','Ruling as reported Shimon Shezuri teaching',['Rabbi Yitzhak bar Nahmani','Shmuel'],['Rabbi Yitzhak bar Nahmani','Shmuel'])
q('shmuel_conflict','13b:11','Did Shmuel rule thus despite saying no effective mixing except wine and oil?')
attr('zeira','13b:11','מתקיף לה רבי זירא','speaker','Challenge to Shmuel ruling',['Rabbi Zeira'])
claim('shmuel_no_mix','13b:11','Shmuel denies effective mixing for other substances.',holder='Shmuel cited by Zeira',cond=['Except wine and oil'])
claim('shmuel_wine','13b:11','Shmuel recognizes effective mixing for wine.',holder='Shmuel cited by Zeira')
claim('shmuel_oil','13b:11','Shmuel recognizes effective mixing for oil.',holder='Shmuel cited by Zeira')
edge('shmuel_objection','13b:11',C['shmuel_no_mix'],C['shmuel_ruling'],'objection')
# Necessary uncounted continuation prevents false agreement in explanatory premise.
for ref,role in [('13b:12','Forgotten Shmuel completion criterion resolves tension'),('14a:1','Need no-mixture statement to block inference from ruling'),('14a:2','Need ruling to block inference of sages outcome'),('14a:3','Need completion criterion to resolve paired statements'),('14a:4','Need limited ruling to exclude grain/olives overgeneralization'),('14a:5','Need no-mixture wording to teach wine/oil exceptions')]:add('context.u'+ref,'utterances',ref,dict(textual_voice='Anonymous Gemara explaining Shmuel statements',discourse_role=role,composition='composite'))
claim('context.forgotten','13b:12','The challenger overlooked Shmuel’s statement that all follows completion of fruit.',unc=['Challenger is Zeira from preceding explicit challenge.'])
claim('context.completion','13b:12','Shmuel classifies the disputed crop by completion of fruit.',holder='Shmuel',cond=['Disputed Egyptian-bean crop;14a4 expressly prevents extension to grain and olives'])
attr('context.shmuel','13b:12','הא דאמר שמואל','quoted_authority','Completion-of-fruit criterion',['Shmuel'])
edge('context.conflict_answer',['13b:11','13b:12'],C['context.completion'],Q['shmuel_conflict'],'answer');edge('context.ruling_scope',['13b:11','13b:12'],C['context.completion'],C['shmuel_ruling'],'qualification')
claim('context.mixing_inference','14a:1','If only the ruling like Shezuri were taught, one might infer Shmuel accepts effective mixing.',mode='hypothetical',status='Rejected counterfactual inference')
edge('context.mixing_blocks',['13b:11','14a:1'],C['shmuel_no_mix'],C['context.mixing_inference'],'correction')
claim('context.sages_inference','14a:2','If only no effective mixing were taught, one might infer Shmuel follows sages in the disputed outcome.',mode='hypothetical',status='Rejected counterfactual inference')
edge('context.sages_blocks',['13b:11','14a:2'],C['shmuel_ruling'],C['context.sages_inference'],'correction')
claim('context.conflict_inference','14a:3','With only those two statements, one would find Shmuel contradicting himself.',mode='hypothetical',status='Apparent contradiction answered by completion criterion')
edge('context.completion_resolves',['13b:12','14a:3'],C['context.completion'],C['context.conflict_inference'],'local_resolution')
claim('context.grain_inference','14a:4','With only completion criterion, one might extend it even to grain.',mode='hypothetical',status='Rejected scope extension')
claim('context.olive_inference','14a:4','With only completion criterion, one might extend it even to olives.',mode='hypothetical',status='Rejected scope extension')
claim('context.limited','14a:4','The ruling like Shezuri limits the completion criterion to the matter disputed.',holder='anonymous explanation of Shmuel')
for k in ['grain_inference','olive_inference']:edge('context.'+k+'_blocks','14a:4',C['context.limited'],C['context.'+k],'correction')
edge('context.limit_completion',['13b:12','14a:4'],C['context.limited'],C['context.completion'],'qualification')
q('context.two_enough','14a:5','Why not state only the ruling and completion criterion; why also no mixing?')
claim('context.wine_exception','14a:5','The no-mixing statement is needed to teach effective mixture for wine.')
claim('context.oil_exception','14a:5','The no-mixing statement is needed to teach effective mixture for oil.')
for k in ['wine_exception','oil_exception']:edge('context.'+k+'_answer','14a:5',C['context.'+k],Q['context.two_enough'],'answer')
rationales=['Offering occurrence proved by eating sequence; repeated source question now distinct.','Kahana before-third answer reused with source evidence.','Precision claim and question reused, no duplicate occurrence.','No-growth alternative and limits of quarter/third inference explicit.','Jordan date and five-day challenge reused.','Quarter/sixth alternative and swift-land answer applies to both branches.','Hanina challenge and threshing waste premise reused.','Zeira withdraws initial proof; no forced preservation of failed derivation.','Replacement Yonatan derivation starts.','Crossfolio read-three-as-third completes.','Literal-need question and alternative verse answer; primary closes.','Four crop kinds each have prior/next tithe and seventh-year permitted/prohibited conditions.','Four classification standards and explicit crop question.','Rabbah successive units explanation and rooting answer.','Abaye heap proposal; new/old constituents preserved.','Yosi→Shimon report, seed purpose, split rooting years and four prohibitions.','Heaping instruction and four same-year operation outcomes.','Shimon mixing premise qualifies prior proposed proof.','Sages no-mixing answer contrasts the premise.','Shmuel ruling, reporting chain, Zeira objection and three mixing classes; full following completion criterion prevents false premise agreement.']
combined={r['id']:r for r in state['records'] if r['release_state']=='valid' and r['id']!=PRE+'third'};combined.update({r['id']:r for r in p['records']})
for ref,why in zip(refs,rationales):
 sid=S[ref]['id']
 for layer in runner.LAYERS:
  ids=[r['id'] for r in combined.values() if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  reason=why+' Actual '+layer+' source pass; original array positions retained and context through14a5 read.'
  if layer=='reconciliation':reason='Omission reread: '+reason+' Previously produced13a8–13b2 context reused without duplicate occurrence claims. Future context not coverage.'
  elif not ids:reason+=' No additional supported record after pass; explicit reported authority inherited from adjacent source where applicable.'
  p['coverage'].append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=reason))
runner.validate_apply(state,p,segs,job);runner.immutable(OUT/'INITIAL_PROPOSAL.json',runner.encoded(p));runner.immutable(OUT/'SOURCE_RECONCILIATION.json',runner.encoded({'base_snapshot':BASE,'core_refs':refs,'source_indices':[S[x]['source_index'] for x in refs],'omission_rationales':dict(zip(refs,rationales)),'context_read':'13a4–7 preceding, full13b12–14a5 Shmuel continuation;14a6–8 following unit inspected','reused_records':'Prior context13a8–13b2, including rejected harvest proof and replacement, reused without duplicate occurrence.','uncertainties':['פרגין retained raw.','Rabbah is רבה, not Rava.','Shmuel agrees outcome via completion, not mixing premise.','Criterion expressly limited against grain/olives.','No new fresh-cohort claim.'],'next_source':'Rosh Hashanah13b:12','open_tail':P+'mixing','independent_reading_seen':False}));print(json.dumps({'rows':len(p['records']),'proposal':runner.sha(runner.encoded(p))}))
