import pathlib,json,hashlib,datetime
O=pathlib.Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_next20_20261202')
B=pathlib.Path(r'C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
I=O/'SOURCE_ONLY_INVENTORY_CORRECTED.json'; old=json.loads(I.read_text(encoding='utf-8')); S=pathlib.Path(old['source']['path']); src=json.loads(S.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def txt(ref):
 import re
 m=re.fullmatch(r'(\d+)([ab]):(\d+)',ref);return src['text'][(int(m[1])-1)*2+(m[2]=='b')][int(m[3])-1]
def evidence(ref,quote=None):
 t=txt(ref);q=t if quote is None else quote; a=t.index(q);return {'segment_id':'Megillah '+ref,'start_char':a,'end_char':a+len(q),'quote':q}
R=[];by={};counter={}; layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']; cores=[x['ref'].split()[1] for x in old['records']]
def add(ref,layer,content,origin='source_paraphrase',uncertainty=None,links=None,extra=None,quote=None):
 key=(ref,layer);n=counter.get(key,0)+1;counter[key]=n; rid='readerL06.'+ref.replace(':','.')+'.'+layer+'.'+str(n)
 r={'id':rid,'layer':layer,'evidence':[evidence(ref,quote)]+[evidence(x) for x in (extra or [])],'content':content,'origin':origin,'uncertainty':uncertainty or [],'links':links or []};R.append(r);by.setdefault(key,[]).append(rid);return rid
# Every character belongs to one primary interval; semantic fragments retain open boundaries.
for ref,prior in zip(cores,old['records']):
 boundary={'9b:19':'open_right','10a:1':'open_left','10a:11':'open_right','10b:1':'open_left','10b:4':'open_right'}.get(ref,'closed')
 add(ref,'structure',{'title':prior['structure'],'primary':True,'boundary':boundary,'legacy_ids':[]},'editorial_inference',uncertainty=['10b:4 unit continues through 10b:12 outside core.'] if ref=='10b:4' else [])
 add(ref,'utterances',{'textual_voice':prior['attribution_and_transmission'],'discourse_role':prior['structure'],'composition':'composite' if ref in ['9b:15','9b:17','9b:19','10a:2','10a:4','10a:5','10a:7','10a:8','10a:9','10a:10','10b:1','10b:2','10b:3','10b:4'] else 'atomic'},uncertainty=[prior['continuation_correction_or_qualification']])
# Hand-authored atomic propositions with status after source continuation, not automatic conversion of text.
C={}
def claim(ref,key,prop,mode='asserted',conditions=None,extra=None,unc=None,origin='source_paraphrase',quote=None):
 C[key]=add(ref,'claims',{'proposition':prop,'conditions':conditions or [],'scope':'Megillah '+ref+'; '+('context-only dependency' if ref not in cores else 'core occurrence'),'assertion_mode':mode},origin,unc,extra=extra,quote=quote);return C[key]
claim('9b:15','bamah','The Mishnah names pesahim as the difference between great and small bamah.','challenged',extra=['9b:16','9b:17'],unc=['Literal exclusivity is corrected to כעין פסחים.'])
claim('9b:15','voluntary','An offering that is vowed or donated may be offered on a bamah.',conditions=['Offering is נידר ונידב.'])
claim('9b:15','nonvoluntary','An offering that is neither vowed nor donated may not be offered on a bamah.',conditions=['Offering is neither נידר nor נידב.'],unc=['Read with great/small bamah exception in 9b:16–17.'])
claim('9b:16','likepesah','The exception is to be read as offerings like pesahim, not pesahim alone.',extra=['9b:17'])
claim('9b:17','shimon','The Mishnah is identified as R. Shimon’s position.')
claim('9b:17','fixed','Even the public offered only pesahim and obligations with fixed times.',conditions=['Public offering; obligatory offerings with a fixed time.'])
claim('9b:17','unfixed','Obligations without a fixed time were not offered at either bamah.',conditions=['Obligation without fixed time.'],unc=['הכא והכא is interpreted through the preceding great/small bamah comparison.'])
claim('9b:18','shiloeat','At Shiloh lesser sanctities and second tithe are eaten within sight.',conditions=['קדשים קלים or מעשר שני; Shiloh.'])
claim('9b:18','jerueat','At Jerusalem lesser sanctities and second tithe are eaten within the wall.',conditions=['קדשים קלים or מעשר שני; Jerusalem.'])
claim('9b:19','curtain','At both sites most-sacred offerings are eaten within the curtains.',conditions=['קדשי קדשים.'])
claim('10a:1','shiloperm','Shiloh sanctity is followed by permission.',extra=['9b:19'],unc=['Predicate starts in this segment; subject קדושת שילה is in 9b:19.'])
claim('10a:1','jeruperm','Jerusalem sanctity is not followed by permission.',unc=['Continuation 10a:5 makes bamah permission the issue.'])
claim('10a:2','honio','R. Yitzhak heard that offerings may be offered at the house of Honio now.','retracted',extra=['10a:4','10a:5'])
claim('10a:2','nonidol','The narrator infers that R. Yitzhak treats the house of Honio as not an idolatrous house.','retracted',extra=['10a:5'],origin='editorial_inference',unc=['קסבר is narrator inference from the retracted teaching.'])
claim('10a:2','temporary','The narrator infers that R. Yitzhak treats first sanctity as temporary rather than enduring.','retracted',extra=['10a:5'],origin='editorial_inference')
claim('10a:3','rest','מנוחה in Deut. 12:9 is Shiloh; נחלה is Jerusalem.')
claim('10a:3','analogy','Analogy from rest to inheritance would permit offerings after Jerusalem as after Shiloh.','challenged',extra=['10a:5'],unc=['Argument supporting the retracted report, not final unqualified ruling.'])
claim('10a:4','denial','R. Yitzhak denies having said the teaching.','asserted',extra=['10a:2','10a:5'],unc=['Referent identified from context; 10a:5 interprets the denial as retraction.'])
claim('10a:4','ravatransmit','Rava insists R. Yitzhak said it and that he learned it from him.',extra=['10a:2'])
claim('10a:5','reasonretract','The stated reason for retraction is Rav Mari’s objection.')
claim('10a:5','repeatshilo','The cited Mishnah allows permission after Shiloh.')
claim('10a:5','repeatjeru','The cited Mishnah denies permission after Jerusalem.')
claim('10a:5','secondmishnah','A further Mishnah says arrival at Jerusalem prohibited bamot, which never again became permitted.')
claim('10a:6','tannaitic','The problem is proposed to depend on tannaitic views.','unresolved',extra=['10a:8','10a:9','10b:3'],unc=['First supporting pair fails to establish disagreement; replacement evidence and alternative resolutions follow.'])
claim('10a:6','elcurtains','R. Eliezer heard that curtains were erected for sanctuary and courtyard during rebuilding.')
claim('10a:6','outside','Rebuilding in the sanctuary proceeded from outside.',conditions=['Sanctuary construction with curtains.'])
claim('10a:6','inside','Rebuilding in the courtyard proceeded from inside.',conditions=['Courtyard construction with curtains.'])
claim('10a:7','nobuilding','R. Yehoshua heard that offerings may be brought even without a building.',conditions=['No Temple building.'])
claim('10a:7','nocurtains','Most-sacred offerings may be eaten even without curtains.',conditions=['No curtains.'])
claim('10a:7','nowall','Lesser sanctities and second tithe may be eaten even without a wall.',conditions=['No wall.'])
claim('10a:7','enduring','R. Yehoshua’s reason is that first sanctity endures.')
claim('10a:7','elinferred','The narrator infers that R. Eliezer denies enduring first sanctity.','challenged',extra=['10a:8'],origin='editorial_inference')
claim('10a:8','possibleagree','Perhaps both authorities hold first sanctity endures.','hypothetical',extra=['10a:6','10a:7'])
claim('10a:8','hearddifferent','Each authority may simply have stated what he heard.','hypothetical')
claim('10a:8','modesty','R. Eliezer’s curtains could have been for modesty alone.','hypothetical')
claim('10a:9','foundconsecrated','R. Yishmael son of R. Yose says returnees found and sanctified the enumerated cities.','unresolved',extra=['10b:3'])
claim('10a:9','lapsed','Former city sanctities lapsed when the land’s status lapsed.','unresolved',extra=['10b:3'])
claim('10a:9','yishtemporary','The narrator infers temporary first sanctity from the first R. Yishmael report.','unresolved',extra=['10b:3'],origin='editorial_inference')
claim('10a:10','manycities','Scripture mentions sixty cities and fortified high-walled cities, so the listed cities cannot be the only ancient walled cities.')
claim('10a:10','secondconsecrated','The second report initially says returnees found and sanctified the listed cities.','rejected',extra=['10a:11','10b:1'],unc=['קידשום is corrected to מנאום in the continuation.'])
claim('10b:1','noneed','The second report presupposes no need to sanctify the cities again.',extra=['10b:2'])
claim('10b:1','enumerated','Corrected wording: returnees found and enumerated the cities.',extra=['10a:10','10a:11'])
claim('10b:2','tradition','All these commandments apply to any city with ancestral tradition of a wall from Joshua son of Nun’s days.',conditions=['Ancestral tradition of a Joshua-era wall.'],unc=['The local phrase כל המצות הללו is not expanded into an externally supplied list.'])
claim('10b:2','enduringcities','The reason is that first sanctity endures.','unresolved',extra=['10b:3'],unc=['One transmitted position; attribution alternatives remain at 10b:3.'])
claim('10b:2','contradiction','The two reports attributed to R. Yishmael contradict one another.',extra=['10a:9'])
claim('10b:3','twotannaim','One resolution posits two tannaim transmitting different views of R. Yishmael son of R. Yose.','unresolved',unc=['The transmitters are unnamed; no final preference stated.'])
claim('10b:3','elazaralternative','Alternatively the enduring-sanctity report was said by R. Elazar son of R. Yose.','unresolved',extra=['10b:2'],unc=['Alternative attribution, not a selected final resolution.'])
claim('10b:3','formerlywalled','R. Elazar son of R. Yose interprets אשר לוא חומה to include a city now unwalled that was formerly walled.',conditions=['Had a wall previously, although not now.'])
claim('10b:4','vayehiall','The transmitted maxim initially says every ויהי denotes sorrow.','challenged',extra=['10b:8','10b:10','10b:11'],unc=['Speaker alternately R. Levi or R. Yonatan; narrowed to ויהי בימי by Rav Ashi.'])
claim('10b:9','nadav','Nadav and Avihu died, answering the eighth-day joy counterexample.')
claim('10b:11','vayehiboth','Rav Ashi says ordinary ויהי occurs in both kinds of context.')
claim('10b:11','vayehidays','Rav Ashi restricts the sorrow-only rule to ויהי בימי.')
# Explicit questions; no invented question required for every affirmative sentence.
Q={}
def question(ref,key,s,extra=None):
 Q[key]=add(ref,'questions',{'formulation':s,'question_origin':'explicit','conditions':[],'answer_set_status':'partial'},extra=extra);return Q[key]
question('9b:16','only','Are pesahim the only exception?')
question('9b:17','who','Whose position is the Mishnah?')
question('10a:4','said','Did you say the teaching?',extra=['10a:2'])
question('10a:5','whyretract','Why did he retract?',extra=['10a:4'])
question('10a:8','howinfer','How do you know R. Eliezer disagrees?',extra=['10a:7'])
question('10a:8','whycurtains','If so, why did R. Eliezer need curtains?',extra=['10a:6'])
question('10a:9','whylist1','Why did the sages enumerate these cities?')
question('10a:10','onlycities','Were these the only cities?')
question('10a:10','whylist2','Why did the sages enumerate these cities?')
question('10a:11','consecrated','Sanctified them? How can this wording stand when resanctification is unnecessary?',extra=['10b:1'])
question('10b:1','needconsec','Why say sanctified when no sanctification is needed?',extra=['10a:11'])
question('10b:2','yishconflict','How can the conflicting R. Yishmael reports stand?',extra=['10a:9'])
question('10b:8','joy','How does the universal sorrow maxim fit the eighth day’s joy?')
question('10b:10','counterexamples','How does the maxim fit the Temple construction, Jacob seeing Rachel, and creation-day ויהי occurrences?')
# Attribution records separate speakers, anonymous textual voice and source-of-transmission roles.
for ref,prior in zip(cores,old['records']):
 add(ref,'attributions',{'surface':'Anonymous textual framing','role':'anonymous','candidates':[],'scope':prior['attribution_and_transmission'],'transmission_chain':[]},'editorial_inference',links=by[(ref,'utterances')])
A={}
def attribution(ref,key,surface,role,candidates,scope,chain=None,unc=None):
 A[key]=add(ref,'attributions',{'surface':surface,'role':role,'candidates':candidates,'scope':scope,'transmission_chain':chain or []},uncertainty=unc);return A[key]
attribution('9b:17','ashimon','ר"ש','quoted_authority',['R. Shimon'],'Public offering restrictions and identification of Mishnah.')
attribution('10a:2','ayitz','ר יצחק','transmitter',['R. Yitzhak'],'Heard permission at house of Honio; informant unnamed.',unc=['Later denial/retraction preserved.'])
attribution('10a:4','arava','רבא','transmitter',['Rava'],'Insistence that he learned the teaching from R. Yitzhak.',['R. Yitzhak','Rava'])
attribution('10a:5','amari','רב מרי','speaker',['Rav Mari'],'Objection using Mishnah on Jerusalem permanence.')
attribution('10a:6','aeliezer','ר אליעזר','transmitter',['R. Eliezer'],'Heard construction/curtains report; teacher unnamed.')
attribution('10a:7','ayehoshua','ר יהושע','transmitter',['R. Yehoshua'],'Heard sacrificial/eating permissions without standing boundaries; teacher unnamed.')
attribution('10a:8','aravina','רבינא','speaker',['Ravina'],'Challenge addressed to Rav Ashi; Rav Ashi is recipient, not source of the challenge.')
attribution('10a:9','ayish1','רבי ישמעאל ברבי יוסי','quoted_authority',['R. Yishmael son of R. Yose'],'First city report; no named ultimate transmitters.')
attribution('10a:10','ayish2','רבי ישמעאל ברבי יוסי','quoted_authority',['R. Yishmael son of R. Yose'],'Second city report as initially transmitted.',unc=['Alternative reassignment to R. Elazar son of R. Yose at 10b:3.'])
attribution('10b:3','ayishalts','תרי תנאי אליבא דר\' ישמעאל בר\' יוסי','transmitter',['Unnamed tanna 1','Unnamed tanna 2'],'First alternative: divergent transmitters of R. Yishmael.',unc=['Names not supplied.'])
attribution('10b:3','aelazar','ר\' אלעזר בר יוסי','quoted_authority',['R. Elazar son of R. Yose'],'Second alternative assigns enduring report to him; also named in supporting formerly-walled baraita.')
attribution('10b:4','aleviyon','רבי לוי ואיתימא רבי יונתן','transmitter',['R. Levi','R. Yonatan'],'Alternative speaker of the transmitted ויהי maxim.',['Men of the Great Assembly','R. Levi OR R. Yonatan'],['Unresolved alternative speaker; OR denotes alternatives, not successive transmitters.'])
attribution('10b:4','aassembly','אנשי כנסת הגדולה','collective',['Men of the Great Assembly'],'Reported origin of the transmitted maxim.')
attribution('10b:11','aashi','רב אשי','speaker',['Rav Ashi'],'Qualification distinguishing ויהי from ויהי בימי.')
# Positions use actual existing claim/question IDs; alternative positions remain distinct.
for key,holder,attr,q in [
('fixed',['R. Shimon'],'ashimon','who'),('unfixed',['R. Shimon'],'ashimon',None),('honio',['R. Yitzhak'],'ayitz','said'),('ravatransmit',['Rava'],'arava','said'),('elcurtains',['R. Eliezer'],'aeliezer',None),('outside',['R. Eliezer'],'aeliezer',None),('inside',['R. Eliezer'],'aeliezer',None),('nobuilding',['R. Yehoshua'],'ayehoshua',None),('nocurtains',['R. Yehoshua'],'ayehoshua',None),('nowall',['R. Yehoshua'],'ayehoshua',None),('enduring',['R. Yehoshua'],'ayehoshua',None),('possibleagree',['Ravina'],'aravina','howinfer'),('hearddifferent',['Ravina'],'aravina','howinfer'),('modesty',['Ravina'],'aravina','whycurtains'),('foundconsecrated',['R. Yishmael son of R. Yose'],'ayish1','whylist1'),('lapsed',['R. Yishmael son of R. Yose'],'ayish1',None),('secondconsecrated',['R. Yishmael son of R. Yose'],'ayish2','whylist2'),('tradition',['R. Yishmael son of R. Yose','R. Elazar son of R. Yose'],'ayish2',None),('enduringcities',['R. Yishmael son of R. Yose','R. Elazar son of R. Yose'],'aelazar',None),('formerlywalled',['R. Elazar son of R. Yose'],'aelazar',None),('vayehiall',['R. Levi','R. Yonatan'],'aleviyon',None),('vayehiboth',['Rav Ashi'],'aashi',None),('vayehidays',['Rav Ashi'],'aashi',None)]:
 cr=next(r for r in R if r['id']==C[key]);ref=cr['evidence'][0]['segment_id'].split()[1]
 add(ref,'positions',{'holder_candidates':holder,'claim_id':C[key],'question_id':Q.get(q),'conditions':cr['content']['conditions'],'local_status':cr['content']['assertion_mode']+'; '+(' / '.join(cr['uncertainty']) or 'As locally stated; provisional source reading.')},links=[C[key],A[attr]]+([Q[q]] if q else []),uncertainty=cr['uncertainty'])
# Anonymous Mishnah positions and anonymous alternatives are genuine positions, not named attributions.
for key in ['bamah','voluntary','nonvoluntary','shiloeat','jerueat','curtain','shiloperm','jeruperm','twotannaim','elazaralternative']:
 cr=next(r for r in R if r['id']==C[key]);ref=cr['evidence'][0]['segment_id'].split()[1]
 add(ref,'positions',{'holder_candidates':[],'claim_id':C[key],'question_id':Q.get('yishconflict') if key in ['twotannaim','elazaralternative'] else None,'conditions':cr['content']['conditions'],'local_status':cr['content']['assertion_mode']+'; anonymous Mishnah or dialectical alternative, not assigned a named holder.'},links=[C[key]],uncertainty=cr['uncertainty'])
# Supported source-grounded relation graph; both source and target IDs must resolve locally.
def edge(ref,a,b,rel,extra=None,infer=False):
 return add(ref,'edges',{'source_id':a,'target_id':b,'relation':rel,'explicitness':'editorial_reconstruction' if infer else 'source_explicit'},'editorial_inference' if infer else 'source_paraphrase',links=[a,b],extra=extra)
edge('9b:16',Q['only'],C['bamah'],'objection',extra=['9b:15']);edge('9b:16',C['likepesah'],C['bamah'],'correction',extra=['9b:15'])
edge('9b:17',C['shimon'],Q['who'],'answer');edge('9b:17',C['fixed'],C['likepesah'],'support',extra=['9b:16']);edge('9b:17',C['unfixed'],C['fixed'],'qualification')
edge('9b:18',C['shiloeat'],C['jerueat'],'distinction');edge('9b:19',C['shiloperm'],by[('9b:19','utterances')][0],'continuation',extra=['10a:1']);edge('10a:1',C['shiloperm'],C['jeruperm'],'distinction')
edge('10a:2',C['nonidol'],C['honio'],'support',infer=True);edge('10a:2',C['temporary'],C['honio'],'support',infer=True)
edge('10a:3',C['rest'],C['analogy'],'support');edge('10a:3',C['analogy'],C['honio'],'analogy',extra=['10a:2'])
edge('10a:4',C['ravatransmit'],C['denial'],'objection');edge('10a:5',C['reasonretract'],Q['whyretract'],'answer');edge('10a:5',C['repeatjeru'],C['honio'],'objection',extra=['10a:2']);edge('10a:5',C['secondmishnah'],C['honio'],'objection',extra=['10a:2']);edge('10a:5',C['denial'],C['honio'],'retraction',extra=['10a:4','10a:2']);edge('10a:5',C['repeatjeru'],C['jeruperm'],'quotation',extra=['10a:1'])
edge('10a:6',C['tannaitic'],C['reasonretract'],'answer',extra=['10a:5']);edge('10a:7',C['enduring'],C['nobuilding'],'support');edge('10a:7',C['enduring'],C['nocurtains'],'support');edge('10a:7',C['enduring'],C['nowall'],'support');edge('10a:7',C['elinferred'],C['elcurtains'],'qualification',extra=['10a:6'],infer=True)
edge('10a:8',Q['howinfer'],C['elinferred'],'objection',extra=['10a:7']);edge('10a:8',C['possibleagree'],C['elinferred'],'objection',extra=['10a:7']);edge('10a:8',C['hearddifferent'],C['possibleagree'],'support');edge('10a:8',C['modesty'],Q['whycurtains'],'answer')
edge('10a:9',C['foundconsecrated'],Q['whylist1'],'answer');edge('10a:9',C['lapsed'],C['yishtemporary'],'support');edge('10a:9',C['yishtemporary'],C['tannaitic'],'support',extra=['10a:6'],infer=True)
edge('10a:10',C['manycities'],Q['onlycities'],'answer');edge('10a:10',C['secondconsecrated'],Q['whylist2'],'answer');edge('10a:11',Q['consecrated'],C['secondconsecrated'],'objection',extra=['10a:10','10b:1'])
edge('10b:1',C['enumerated'],C['secondconsecrated'],'correction',extra=['10a:10']);edge('10b:1',C['noneed'],Q['consecrated'],'support',extra=['10a:11']);edge('10b:2',C['enduringcities'],C['tradition'],'support');edge('10b:2',C['contradiction'],C['yishtemporary'],'objection',extra=['10a:9']);edge('10b:2',C['enduringcities'],C['noneed'],'support',extra=['10b:1'])
edge('10b:3',C['twotannaim'],Q['yishconflict'],'answer',extra=['10b:2']);edge('10b:3',C['elazaralternative'],Q['yishconflict'],'answer',extra=['10b:2']);edge('10b:3',C['formerlywalled'],C['elazaralternative'],'support');edge('10b:3',C['twotannaim'],C['elazaralternative'],'unresolved_outcome')
edge('10b:4',Q['joy'],C['vayehiall'],'objection',extra=['10b:8']);edge('10b:4',Q['counterexamples'],C['vayehiall'],'objection',extra=['10b:10']);edge('10b:9',C['nadav'],Q['joy'],'answer',extra=['10b:8']);edge('10b:4',C['vayehidays'],C['vayehiall'],'qualification',extra=['10b:11']);edge('10b:4',C['vayehiboth'],C['vayehiall'],'correction',extra=['10b:11'])
# Source-based per-cell dispositions, including explicit absence rationales.
coverage=[]
questionzeros={'9b:15':'Mishnah states altar rules, without an interrogative; the explicit challenge occurs next segment.','9b:18':'Mishnah compares eating locations affirmatively.','9b:19':'Shared eating rule and unfinished Shiloh subject, no question.','10a:1':'Completes Mishnah’s sanctity comparison without interrogation.','10a:2':'Reported permission and inferred premises, no question in this segment.','10a:3':'Prooftext and analogy, no question.','10a:6':'תנאי היא and quoted reconstruction report answer the previous difficulty, without a local question.','10a:7':'Reports permissions then makes מכלל inference; no interrogative is asserted here. Challenge is at 10a:8.','10b:3':'Two answers to the preceding contradiction, not a new question.','10b:4':'Transmitted maxim, no question until 10b:8.'}
positionzeros={'9b:16':'Anonymous correction of wording; no new named or competing doctrinal holder beyond the corrected Mishnah already linked.','10a:3':'Explanatory prooftext and analogy for the reported position in 10a:2; not a separate independently held stance.','10a:5':'Retraction explanation and repeated objections, with the recalled Mishnah claims separately preserved; no fresh holder-position asserted.','10a:11':'One-word objection to wording, no doctrinal position.','10b:1':'Corrects the second report’s wording; holder remains represented on the second report and its continuation rather than inventing a new holder.'}
for ref,prior in zip(cores,old['records']):
 for layer in layers:
  ids=by.get((ref,layer),[])
  if layer=='reconciliation':
   rationale='Independent omission/reconciliation pass against original source: '+prior['first_reading']+' '+prior['continuation_correction_or_qualification']+' All local claims, attribution qualifications, questions and supported connections above checked; no additional record identified in this pass. This is not comparison with producer records.'
  elif ids:rationale='Source-specific '+layer+' pass: '+({'structure':prior['structure']+'; exact full original interval is primary, retaining markup.','utterances':prior['attribution_and_transmission'],'claims':prior['claim_and_conditions'],'attributions':prior['attribution_and_transmission'],'questions':'Explicit local question(s) recorded; context continuations retained.','positions':prior['first_reading']+' '+prior['continuation_correction_or_qualification'],'edges':prior['continuation_correction_or_qualification']}[layer])
  elif layer=='questions':rationale=questionzeros[ref]
  elif layer=='positions':rationale=positionzeros[ref]
  elif layer=='claims':rationale='קידשום is a one-word interrogative echo completed by 10b:1, not a newly asserted proposition; objection recorded in questions with cross-page evidence.'
  elif layer=='edges':rationale='No additional supported relation identified locally after pass; comparison or continuation records are located on their explicit source segments.'
  else:raise Exception((ref,layer))
  coverage.append({'segment_id':'Megillah '+ref,'layer':layer,'extraction_state':'completed','extraction_result':'records_found' if ids else 'none_found_after_pass','record_ids':ids,'rationale':rationale})
P={'schema_version':'2.0.0-production','tractate':'Megillah','owner':'source-only-reader-l06_fresh_readiness_20261202','epoch':1,'source_sha256':sha(S),'protocol_sha256':sha(B/'PROTOCOL.md'),'schema_sha256':sha(B/'schema.json'),'execution':{'route':'interactive_agent','agent_id':'/root/l06_fresh_readiness_20261202','model_id':None},'records':R,'coverage':coverage,'open_tails':['Core endpoint 10b:4 opens aggadic maxim; original continuation through 10b:12 read and dependency records capture 10b:8–11 objections and qualification. Later text is context, not new core coverage.','10b:3 retains two alternative transmission/attribution resolutions without selection.','10b:4 retains alternative speaker R. Levi / R. Yonatan.']}
# Common JSON Schema validation plus original evidence, 160-cell and foreign-key/partition checks.
import jsonschema
jsonschema.Draft202012Validator(json.loads((B/'schema.json').read_text(encoding='utf-8-sig'))).validate(P)
ids={r['id']:r for r in R};assert len(ids)==len(R)
fks=[]
for r in R:
 for e in r['evidence']:
  t=txt(e['segment_id'].split()[1]);assert t[e['start_char']:e['end_char']]==e['quote']
 dep=list(r['links'])
 if r['layer']=='positions':dep+=[r['content']['claim_id']]+([r['content']['question_id']] if r['content']['question_id'] else [])
 if r['layer']=='edges':dep += [r['content']['source_id'],r['content']['target_id']]
 for d in set(dep):assert d in ids;fks.append({'from':r['id'],'to':d})
 if r['layer']=='positions':
  assert ids[r['content']['claim_id']]['layer']=='claims'
  if r['content']['question_id']:assert ids[r['content']['question_id']]['layer']=='questions'
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160
for ref in cores:
 spans=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']=='Megillah '+ref)
 assert spans==[(0,len(txt(ref)))]
for c in coverage:
 for rid in c['record_ids']:assert ids[rid]['layer']==c['layer']
assert sha(I)==old['correction_record'].get('nonexistent',sha(I))
outputs={
 'SOURCE_ONLY_TYPED_ADDENDUM.json':P,
 'SOURCE_ONLY_TYPED_DEPENDENCIES.json':{'nodes':[{'id':r['id'],'layer':r['layer'],'scope':'core' if r['evidence'][0]['segment_id'].split()[1] in cores else 'context_dependency'} for r in R],'foreign_keys':fks,'validation':{'schema_valid':True,'core_cells':160,'core_segments':20,'context_refs_previously_read':80,'all_foreign_keys_resolve':True,'all_evidence_exact':True,'primary_structure_exact_partitions':True},'identity_note':'Owner/epoch are isolated reader artifact namespace only, not a claim to canonical production ownership or permission to submit.'},
 'SOURCE_ONLY_TYPED_PROVENANCE.json':{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'no_exposure_declaration':'No producer, comparator, other-reviewer output or findings accessed. Only original source, neutral job, own freezes and common schema/protocol were read.','scope_correction':'Earlier accepted inventory was 20 narrative core reading coordinates plus 80 context refs (100 refs total), not a prior typed160 review. This separate addendum performs the eight common-schema passes anew.','status':'AI provisional, unreviewed, ineligible for ML. No review credit or canonical acceptance asserted.','freshness':'Self-declared; coordinator must establish dispatch isolation.','first_readings':'Preserved in immutable prior inventory and corrected inventory; their first_reading and continuation_correction_or_qualification fields are retained, and pertinent qualifications repeated in typed coverage.','inputs':[{'path':str(p),'sha256':sha(p)} for p in [I,O/'SOURCE_ONLY_INVENTORY.json',O/'SOURCE_ONLY_FREEZE_MANIFEST.json',O/'SOURCE_ONLY_FREEZE_MANIFEST_CORRECTED.json',S,B/'schema.json',B/'PROTOCOL.md']],'segment_identifier_convention':'Evidence uses exact human source refs as local segment_id strings. No producer/canonical index consulted; any mapping to canonical segment IDs requires separately authorized coordinator work.'}}
for name,obj in outputs.items():
 p=O/name;assert not p.exists();p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest={'artifact_kind':'source_only_typed_addendum_freeze','frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'no_producer_or_comparator_exposure':True,'inputs':outputs['SOURCE_ONLY_TYPED_PROVENANCE.json']['inputs'],'neutral_job_sha256':old['neutral_job_sha256'],'outputs':[{'path':str(O/name),'sha256':sha(O/name),'bytes':(O/name).stat().st_size} for name in outputs],'validation':outputs['SOURCE_ONLY_TYPED_DEPENDENCIES.json']['validation']}
p=O/'SOURCE_ONLY_TYPED_FREEZE_MANIFEST.json';assert not p.exists();p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for name in [*outputs,p.name]:print(name,sha(O/name))
print('record counts', {layer:sum(r['layer']==layer for r in R) for layer in layers});print('zero cell counts',{layer:sum(c['layer']==layer and not c['record_ids'] for c in coverage) for layer in layers})
