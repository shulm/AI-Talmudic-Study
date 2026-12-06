from pathlib import Path
import sys,copy,datetime,collections
R=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(R/'research/bavli_production_v1'));import runner as r
O=Path(__file__).parent;P=O.parent;J=P.parent/'bavli_bekhorot';j,ss=r.load(J);base=r.current(J);assert r.sha(r.encoded(base))=='ea994dd8d80f8954c9a0d87039d274ba48955fef3b82e7f914cb96168b77d940'
assert r.sha((P/'comparator/COMPARISON.json').read_bytes())=='526923ffeb8a111997c343996e22fd07f48fdf1fd41f22b04cc23161b506c81e'
old=r.read(P/'producer/PROPOSAL.json');p=copy.deepcopy(old);pre='beh.roll1.20261206.';newpre='beh.roll1.20261206r1.';records=p['records'];by={x['id'][len(pre):]:x for x in records};source={s['ref']:s for s in ss.values()};reasons={}
def change(k,why):reasons.setdefault(k,[]).append(why);return by[k]
def ev(n):s=source['Bekhorot 17a:'+str(n)];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,layer,n,content,why,links=None,unc=None):
 x=dict(id=pre+k,layer=layer,evidence=[ev(n)],content=content,origin='source_paraphrase',uncertainty=unc or [],links=[pre+a for a in (links or [])]);records.append(x);by[k]=x;reasons[k]=[why]
def edge(k,n,a,b,rel,why):add(k,'edges',n,dict(source_id=pre+a,target_id=pre+b,relation=rel,explicitness='source_explicit'),why,[a,b])
def claim(k,n,text,holder,why,conditions,unc=None):
 add(k,'claims',n,dict(proposition=text,conditions=conditions,scope='Bekhorot17a local argument; not practical ruling',assertion_mode='asserted'),why,unc=unc)
 add(k+'.p','positions',n,dict(holder_candidates=[holder],claim_id=pre+k,question_id=None,conditions=conditions,local_status='Reported asserted premise; not rejected by local argument'),why,[k],unc)
for n,q,a in [(7,'What case is being discussed in the proposed same-day slaughter interpretation?','c7_1'),(9,'What case is being discussed when returning to firstborn liability?','c9_1'),(12,'Who are the sages in Rav Ashi interpretation?','c12_2'),(13,'What is the reason for the new-moon goat requirement?','c13_2')]:
 k='qadded'+str(n);add(k,'questions',n,dict(formulation=q,question_origin='explicit',conditions=by[a]['content']['conditions'],answer_set_status='partial'),'D01 explicit interrogative previously missed');edge('eanswer'+str(n),n,a,k,'answer','D01 explicit answer')
for k,status in [('c5_1.p','Historical request to ask Rav Huna; not refuted by the subsequent interpretations.'),('c5_3.p','Cited ox-matching premise retained; its application to the initial case is challenged, not the premise itself.'),('c6_2.p','School of Rabbi Yishmael hard-wool teaching retained; first-fleece application to the disputed baraita is displaced.')]:change(k,'D02 distinguish retained request/premise from provisional application')['content']['local_status']=status
for n,holder in [(13,'Rabbi Meir'),(16,'All, unnamed consensus'),(17,'All, unnamed consensus'),(18,'All, unnamed consensus')]:
 change('c'+str(n)+'_1.p','D03 separate reported holder from reporter')['content']['holder_candidates']=[holder]
 add('atholder'+str(n),'attributions',n,dict(surface='ר"מ' if n==13 else 'הכל מודים',role='position_holder' if n==13 else 'collective',candidates=[holder],scope='Holder of reported concession or consensus; named amora remains reporter',transmission_chain=[]),'D03 holder distinct from reporter')
change('e9','D04 parallel dissent is distinction, not argumentative objection')['content']['relation']='distinction'
for e,t in [('e4','c2_1'),('e7','c3_1')]:
 x=change(e,'D05 emendation corrects cited wording, separate question-answer retained');x['content']['target_id']=pre+t;x['links']=[x['content']['source_id'],pre+t]
for n in [17,18]:edge('e_flax'+str(n),20,'c20_2','c'+str(n)+'_2','objection','D08 recurring unaltered-flax premise also challenged')
unc=['Unnamed respondent; Rav Ashi is only a contextual candidate. Wine/flax assignment is contextual interpretation of this/that, retained as inference.']
claim('c20wine',20,'In the reply, the wine has changed its smell.','Unnamed respondent', 'D08 disaggregate two smell cases',['Wine from vine trained over fig tree'],unc)
claim('c20flax',20,'In the reply, the flax has not changed its smell.','Unnamed respondent','D08 disaggregate two smell cases',['Flax trained over higa'],unc)
x=change('e38','D08 distinction between two smell cases, not answer versus challenge');x['content']['source_id']=pre+'c20wine';x['content']['target_id']=pre+'c20flax';x['links']=[pre+'c20wine',pre+'c20flax'];x['content']['explicitness']='editorial_reconstruction'
claim('c1rsg',1,'Rabban Shimon ben Gamliel exempts even up to ten generations.','Rabban Shimon ben Gamliel','D09 separate quoted exemption',['Iron-flock case; precise scope is the present dispute'])
claim('c1huna',1,'According to Rav Huna, the first tanna did not descend into successive generations in the general case.','Rav Huna','D09 separate assumed reported premise',['General iron-flock case distinguished from replacement case'])
# D10 shared default list bug polluted unrelated records; preserve every other uncertainty and exact evidence.
wool='צמרו refers contextually to altered wool in the preceding species/lineage discussion; no additional exact biological classification is asserted.'
woolids={source['Bekhorot 17a:'+str(n)]['id'] for n in [16,17,18]}
for k,x in by.items():
 prior=list(x['uncertainty']);relevant=any(e['segment_id'] in woolids for e in x['evidence'])
 x['uncertainty']=list(dict.fromkeys(u for u in prior if u!=wool or relevant))
 if x['uncertainty']!=prior:reasons.setdefault(k,[]).append('D10 shared mutable default caused repeated unrelated wool uncertainties; remove only this string outside16–18 evidence and deduplicate identical strings, retaining substantive uncertainties')
# IDs and dependencies remap consistently. Originals are detached, so lineage is separate, not native supersedes to nonaccepted IDs.
def remap(v):
 if isinstance(v,str):return v.replace(pre,newpre)
 if isinstance(v,list):return [remap(x) for x in v]
 if isinstance(v,dict):return {k:remap(x) for k,x in v.items()}
 return v
p=remap(p);records=p['records'];obs=[]
for c in p['coverage']:
 ids=[x['id'] for x in records if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
 relevant=[k for k,x in by.items() if k in reasons and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 note=' Revision reread: '+ '; '.join(sorted({v for k in relevant for v in reasons[k]}))
 if c['layer']=='questions' and ids:c['rationale']='Explicit questions extracted with source-anchored records.'+note
 else:c['rationale']+=note
 obs.append(dict(segment_id=c['segment_id'],layer=c['layer'],record_ids=ids,observation=c['rationale']))
lineage=[];oldmap={x['id'][len(pre):]:x for x in old['records']}
for x in records:
 k=x['id'][len(newpre):];prior=oldmap.get(k)
 lineage.append(dict(old=prior,new=x,old_id=prior['id'] if prior else None,new_id=x['id'],evidence_unchanged=prior['evidence']==x['evidence'] if prior else None,justification=reasons.get(k,['Namespace/dependency remapping only; no semantic change']),evidence=x['evidence']))
assert all(x['evidence_unchanged'] is not False for x in lineage)
try:result=r.validate_apply(base,p,ss,j)
except Exception as e:r.immutable(O/('FAILURE_'+datetime.datetime.now().strftime('%H%M%S')+'.json'),r.encoded(dict(error=repr(e),proposal=p)));raise
assert r.sha(r.encoded(r.current(J)))==r.sha(r.encoded(base))
for name,data in [('PROPOSAL.json',p),('LINEAGE.json',dict(original_sha256=r.sha((P/'producer/PROPOSAL.json').read_bytes()),comparison_sha256=r.sha((P/'comparator/COMPARISON.json').read_bytes()),records=lineage,D12='Anonymous surfaces and contextual inference qualifications retained; no forced named attribution')),('PRODUCTION_OBSERVATIONS.json',dict(observations=obs,postcomparison=True,core_count=20,coverage_cells=160)),('VALIDATION.json',dict(status='PASS',base_sha256=r.sha(r.encoded(base)),records=len(records),coverage_cells=len(p['coverage']),zero_cells=sum(not c['record_ids'] for c in p['coverage']),records_by_layer=dict(collections.Counter(x['layer'] for x in records)),canonical_write=False,unchanged_evidence=True)),('EXPOSURE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),postcomparison=True,seen='COMPARISON.json including quoted reader evidence; no separate reader files read',revision_scope='D01–05,D08–10; D12 retained',paid_api=False))]:r.immutable(O/name,r.encoded(data))
r.immutable(O/'FREEZE.json',r.encoded(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={f.name:r.sha(f.read_bytes()) for f in O.iterdir() if f.is_file() and f.name!='FREEZE.json'})))
print(r.read(O/'VALIDATION.json'));print('proposal',r.sha((O/'PROPOSAL.json').read_bytes()));print('freeze',r.sha((O/'FREEZE.json').read_bytes()));print('lineage',r.sha((O/'LINEAGE.json').read_bytes()))
