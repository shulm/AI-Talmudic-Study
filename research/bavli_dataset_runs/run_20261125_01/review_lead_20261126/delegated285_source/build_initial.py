import json, hashlib, pathlib, datetime
import jsonschema
ROOT=pathlib.Path(__file__).resolve().parent
JOB=ROOT.parent/'jobs/bavli_sotah_next285.json'
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def out(name,obj):
 p=ROOT/name
 if p.exists(): raise RuntimeError('Immutable output exists: '+str(p))
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 return p
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert h(JOB)=='40d4e3a6c675cb5ccbb69bfec731f2f62de2fde74d5cbd43d704d041867b227a'
assert h(j['source']['path'])==j['source']['sha256']
for d in j['common_documents']: assert h(d['path'])==d['sha256']
s=json.loads(pathlib.Path(j['source']['path']).read_text(encoding='utf-8-sig'))
refs={}; ids={}
for i in (8,9,10):
 for k,t in enumerate(s['text'][i]):
  r=f'Sotah {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
  sid='seg_'+hashlib.sha256(f'Sotah|{s["versionTitle"]}|{i}|{k}'.encode()).hexdigest()[:20]
  refs[r]=(sid,t,[i,k]); ids[sid]=r
for d in j['source_coordinates']:
 assert refs[d['ref']][2]==d['source_index']
 assert hashlib.sha256(refs[d['ref']][1].encode()).hexdigest()==d['text_sha256']
rec=[]; named={}
def ev(r,quote=None):
 sid,t,_=refs['Sotah '+r if not r.startswith('Sotah ') else r]
 if quote is None: quote=t
 start=t.index(quote)
 return dict(segment_id=sid,start_char=start,end_char=start+len(quote),quote=quote)
def add(key,layer,r,content,quote=None,origin='source_paraphrase',links=(),uncertainty=()):
 rid='blind285.'+key
 assert key not in named
 named[key]=rid
 rec.append(dict(id=rid,layer=layer,evidence=[ev(r,quote)],content=content,origin=origin,uncertainty=list(uncertainty),links=[named.get(x,x) for x in links],supersedes=None))
 return key
def unit(key,r,quote,voice,prop,conditions=(),mode='asserted',holders=None,chain=(),unc=(),question=None,status=None,role='assertion'):
 u=add(key+'.u','utterances',r,dict(textual_voice=voice,discourse_role=role,composition='atomic'),quote,uncertainty=unc)
 c=add(key+'.c','claims',r,dict(proposition=prop,conditions=list(conditions),scope=r,assertion_mode=mode),quote,links=[u],uncertainty=unc)
 a=add(key+'.a','attributions',r,dict(surface=voice,role='anonymous' if voice.startswith('anonymous') else 'position_holder',candidates=holders or ([] if voice.startswith('anonymous') else [voice]),scope=prop,transmission_chain=list(chain)),quote,links=[u,c],uncertainty=unc)
 if chain:
  add(key+'.t','attributions',r,dict(surface=chain[0],role='transmitter',candidates=[chain[0]],scope=prop,transmission_chain=list(chain)),quote,links=[u,c])
 add(key+'.p','positions',r,dict(holder_candidates=holders or ([] if voice.startswith('anonymous') else [voice]),claim_id=named[c],question_id=named.get(question) if question else None,conditions=list(conditions),local_status=status or mode),quote,links=[c,a]+([question] if question else []),uncertainty=unc)
 return c
def q(key,r,quote,text,conditions=(),origin='explicit'):
 return add(key,'questions',r,dict(formulation=text,question_origin=origin,conditions=list(conditions),answer_set_status='partial'),quote,origin='editorial_inference' if origin!='explicit' else 'source_paraphrase')
def edge(key,r,quote,a,b,rel,explicit=True):
 return add(key,'edges',r,dict(source_id=named[a],target_id=named[b],relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),quote,origin='source_paraphrase' if explicit else 'editorial_inference',links=[a,b])
titles=[
('5a:14','Divine incompatibility with arrogance; alternate lashon hara version','closed'),
('5a:15','Arrogance and the wind analogy','closed'),
('5a:16','A small measure of scholar pride; embellishment and paired bans','open_right'),
('5a:17','R. Nahman b. Isaac rejects any measure','open_left'),
('5a:18','Prayer and a flesh-like heart','closed'),
('5a:19','Flesh healing contrasted with adam','closed'),
('5a:20','Human-name acronyms with alternate shin expansion','closed'),
('5a:21','Rav Ashi on diminution, proof continues','open_right'),
('5b:1','Continuation of Rav Ashi proof','open_left'),
('5b:2','Humility, sacrifices and prayer','closed'),
('5b:3','Appraising ones ways and salvation','closed'),
('5b:4','Apparent contradiction in warning against speech','open_right'),
('5b:5','Second half of apparent contradiction','open_both'),
('5b:6','Abaye distinguishes warning and conduct','open_left'),
('5b:7','Why chalitzah rather than yibbum','open_right'),
('5b:8','Rav Yosef first explanation','open_both'),
('5b:9','Abaye challenge and Rav Yosef response','open_both'),
('5b:10','Alternative Rav Yosef explanation: household destruction','open_both'),
('5b:11','Abaye challenges permission to marry another','open_both'),
('5b:12','Response attribution continues onto next folio','open_both'),
('6a:1','Completion: remarriage is not imposed','open_both'),
('6a:2','Third Rav Yosef explanation of another','open_both'),
('6a:3','Abaye challenge and local answer','open_both'),
('6a:4','Rava offers a fortiori argument','open_both'),
('6a:5','Abaye widow counterexample','open_both'),
('6a:6','Rejection of widow counterexample premises','open_both'),
('6a:7','Alternative violated priest-wife counterexample','open_both'),
('6a:8','Distinction closes local counterexample','open_left')]
for r,t,b in titles: add('s'+r.replace(':','.'),'structure',r,dict(title=t,primary=True,boundary=b,legacy_ids=[]),origin='editorial_inference')
for a,b in [('5a:16','5a:17'),('5a:21','5b:1'),('5b:4','5b:5'),('5b:5','5b:6')]+list(zip(['5b:7','5b:8','5b:9','5b:10','5b:11','5b:12','6a:1','6a:2','6a:3','6a:4','6a:5','6a:6','6a:7'],['5b:8','5b:9','5b:10','5b:11','5b:12','6a:1','6a:2','6a:3','6a:4','6a:5','6a:6','6a:7','6a:8'])):
 edge('cont'+a.replace(':','.'),b,None,'s'+a.replace(':','.'),'s'+b.replace(':','.'),'continuation',False)

unit('arrogance','5a:14','אמר רב חסדא ואיתימא מר עוקבא כל אדם שיש בו גסות הרוח אמר הקב"ה אין אני והוא יכולין לדור בעולם','רב חסדא ואיתימא מר עוקבא','God says He and an arrogant person cannot dwell together in the world.',holders=['רב חסדא','מר עוקבא'],unc=['Alternative attribution; no selection between Rav Hisda and Mar Ukva. Divine speech is quoted within their teaching.'])
unit('withhim','5a:14','שנא\' (תהלים קא, ה) מלשני בסתר רעהו אותו אצמית גבה עינים ורחב לבב אותו לא אוכל אל תקרי אותו אלא אתו לא אוכל','רב חסדא ואיתימא מר עוקבא','Read אותו as אתו to support inability to dwell with him.',holders=['רב חסדא','מר עוקבא'],role='scriptural support',unc=['Inherited alternative attribution.'])
unit('slander','5a:14','איכא דמתני לה אמספרי לשון הרע שנא\' מלשני בסתר רעהו אותו אצמית','anonymous alternate tradents','Some transmit this teaching concerning tellers of slander.',unc=['Alternative application, not a second named speaker or an established named dispute.'])
edge('withhimproof','5a:14','אל תקרי אותו אלא אתו לא אוכל','withhim.c','arrogance.c','support')
edge('slanderversion','5a:14','איכא דמתני לה אמספרי לשון הרע','slander.c','arrogance.c','qualification')
unit('wind','5a:15','א"ר אלכסנדרי כל אדם שיש בו גסות הרוח אפילו רוח קימעא עוכרתו','רבי אלכסנדרי','Even a slight wind disturbs an arrogant person.')
unit('sea','5a:15','שנאמר (ישעיהו נז, כ) והרשעים כים נגרש ומה ים שיש בו כמה רביעיות רוח קימעא עוכרתו אדם שאין בו אלא רביעית אחת עאכ"ו','רבי אלכסנדרי','If a slight wind disturbs the many reviiyot of the sea, all the more a human having only one reviit.',role='a fortiori support')
edge('seaproof','5a:15','ומה ים שיש בו כמה רביעיות רוח קימעא עוכרתו אדם שאין בו אלא רביעית אחת עאכ"ו','sea.c','wind.c','support')
q('prideq','5a:16',None,'What measure of pride, if any, is appropriate for a Torah scholar?',origin='editorial_reconstruction')
unit('ravpride','5a:16','א"ר חייא בר אשי אמר רב ת"ח צריך שיהא בו אחד משמונה בשמינית','רב','A Torah scholar requires one eighth of an eighth of pride.',conditions=['Torah scholar'],chain=['רבי חייא בר אשי','רב'],question='prideq',unc=['Pride supplied from surrounding topic; no practical-halakhic ruling inferred.'])
unit('crown','5a:16','א"ר הונא בריה דרב יהושע ומעטרא ליה כי סאסא לשבולתא','רב הונא בריה דרב יהושע','That measure adorns him like the awn of a grain stalk.',conditions=['Scholar and small measure under discussion'],question='prideq')
unit('banwith','5a:16','אמר רבא בשמתא דאית ביה','רבא','A ban is pronounced on one who has it.',question='prideq',unc=['Threshold or excess is not specified explicitly by this clause.'])
unit('banwithout','5a:16','ובשמתא דלית ביה','רבא','A ban is also pronounced on one who lacks it.',question='prideq',unc=['Inherited Rava attribution; the paired formulation is not silently resolved into a numeric threshold.'])
unit('none','5a:17','א"ר נחמן בר יצחק לא מינה ולא מקצתה','רב נחמן בר יצחק','Neither pride itself nor any portion of it is acceptable.',question='prideq')
unit('abomination','5a:17','מי זוטר דכתיב ביה (משלי טז, ה) תועבת ה\' כל גבה לב','רב נחמן בר יצחק','The verse calling every haughty heart an abomination is sufficient reason for rejecting any portion.',role='rhetorical scriptural objection')
q('abominationq','5a:17','מי זוטר דכתיב ביה (משלי טז, ה) תועבת ה\' כל גבה לב','Is the verse describing every haughty heart as an abomination a small matter?')
edge('crownsupport','5a:16','ומעטרא ליה כי סאסא לשבולתא','crown.c','ravpride.c','support',False)
edge('noneobjection','5a:17','לא מינה ולא מקצתה','none.c','ravpride.c','objection')
edge('abominproof','5a:17',None,'abomination.c','none.c','support')
unit('heart','5a:18',None,'חזקיה','A persons prayer is heard only if he makes his heart like flesh; all flesh comes to bow before God.',conditions=['Heart made like flesh'],mode='conditional',unc=['Verse is evidence within the same teaching; flesh metaphor is not a medical proposition.'])
unit('healing','5a:19',None,'רבי זירא','The text writes ונרפא concerning בשר, but does not write ונרפא concerning אדם.',unc=['The statement contrasts scriptural terms, not empirical healing capacity.'])
unit('adam','5a:20','א"ר יוחנן אד"ם א"פר ד"ם מ"רה','רבי יוחנן','אדם is expounded as אפר דם מרה.')
unit('basar','5a:20','בש"ר ב"ושה ס"רוחה ר"מה','רבי יוחנן','בשר is expounded as בושה סרוחה רמה.')
unit('sheol','5a:20','איכא דאמרי שאול דכתיב בשין','anonymous alternate tradents','An alternate version substitutes שאול because the word is written with shin.',unc=['Not attributed separately to a named holder; preserves alternate reading against סרוחה.'])
edge('sheolcorrection','5a:20','איכא דאמרי שאול דכתיב בשין','sheol.c','basar.c','correction')
unit('diminished','5a:21',None,'רב אשי','Anyone with arrogance eventually becomes diminished.',unc=['Proof is syntactically continued in 5b:1.'])
unit('seet','5b:1','(ויקרא יד, נו) ולשאת ולספחת ואין שאת אלא לשון גבוה שנא\' (ישעיהו ב, יד) ועל [כל] ההרים הרמים ועל [כל] הגבעות הנשאות','רב אשי','שאת denotes height.',role='inherited scriptural exposition')
unit('sapachat','5b:1','ואין ספחת אלא טפילה שנאמר (שמואל א ב, לו) ספחני נא אל אחת הכהונות לאכל פת לחם','רב אשי','ספחת denotes subordinate attachment.',role='inherited scriptural exposition')
edge('seetproof','5b:1',None,'seet.c','diminished.c','support')
edge('sapachatproof','5b:1',None,'sapachat.c','diminished.c','support')
unit('offering','5b:2','שבשעה שבית המקדש קיים אדם מקריב עולה שכר עולה בידו מנחה שכר מנחה בידו','רבי יהושע בן לוי','When the Temple stands, offering an olah gives its reward and offering a minchah gives its reward.',conditions=['Temple standing'])
unit('humble','5b:2','אבל מי שדעתו שפלה מעלה עליו הכתוב כאילו הקריב כל הקרבנות כולם שנאמר (תהלים נא, יט) זבחי אלהים רוח נשברה','רבי יהושע בן לוי','Scripture accounts the humble-minded person as having offered all offerings.',conditions=['Humble mind'])
unit('prayer','5b:2','ולא עוד אלא שאין תפלתו נמאסת שנאמר (תהלים נא, יט) לב נשבר ונדכה אלהים לא תבזה','רבי יהושע בן לוי','The prayer of that humble person is not rejected.',conditions=['Humble mind'])
edge('humblecontrast','5b:2','אבל מי שדעתו שפלה','humble.c','offering.c','distinction')
unit('ways','5b:3',None,'רבי יהושע בן לוי','One who appraises his ways in this world merits seeing Gods salvation; ושם is reread in the verse.',conditions=['Appraises his ways in this world'],unc=['Unvocalized source spells both readings ושם; the pronunciation distinction is not represented by the consonantal text.'])
q('speechq','5b:4',None,'How can the warning against speech imply seclusion while later speech leaves her permitted?')
unit('speechhyp','5b:4','אמרת אמר לה בפני שנים אל תדברי עם איש פלוני זה אלמא דבור סתירה הוא','anonymous dialectical narrator','The initial wording seems to imply that speech counts as seclusion.',conditions=['Warning before two not to speak to this man'],mode='rejected',question='speechq',status='Initial inference challenged by next clause and replaced by Abayes construction')
unit('speechpermitted','5b:5',None,'anonymous narrator quoting Mishnah','The later clause permits her to her household and terumah after speaking with him, implying speech does not count.',conditions=['She spoke with him'],question='speechq')
edge('speechcontradiction','5b:5',None,'speechpermitted.c','speechhyp.c','objection')
unit('warnspeech','5b:6','אמר אביי הכי קאמר אל תדברי ודברה אל תדברי ונסתרה (ולא כלום)','אביי','A warning not to speak, followed by speech or by seclusion, has no effect.',conditions=['Warning was אל תדברי'],question='speechq',unc=['The no-effect phrase is parenthesized in this edition; retained literally.'])
unit('warnseclusionspeech','5b:6','אל תסתרי ודברה עמו עדיין מותרת לביתה ומותרת לאכול בתרומה','אביי','After a warning not to seclude, mere speech leaves her permitted to household and terumah.',conditions=['Warning against seclusion','Only speech occurred'],question='speechq')
unit('warnseclusion','5b:6','נכנסה עמו לבית הסתר ושהתה כדי טומאה אסורה לביתה ואסורה לאכול בתרומה','אביי','Seclusion lasting enough time for defilement prohibits household and terumah.',conditions=['Warning against seclusion inherited','Entered private place with him','Remained כדי טומאה'],question='speechq')
edge('speechanswer','5b:6','אמר אביי הכי קאמר','warnspeech.c','speechq','answer')
edge('speechanswer2','5b:6',None,'warnseclusionspeech.c','speechq','answer')
edge('speechanswer3','5b:6',None,'warnseclusion.c','speechq','answer')
q('yibbumq','5b:7','אמאי תתייבם נמי יבומי','Why does she require chalitzah rather than also being eligible for yibbum?',conditions=['Husband died after the sotah circumstances'])
unit('chalitzah','5b:7','ואם מת חולצת','anonymous quoted Mishnah','If he dies she performs chalitzah.',conditions=['Husband died in the sotah case'],question='yibbumq')
unit('other','5b:8',None,'רב יוסף','לאיש אחר excludes the yavam.',conditions=['Sotah case under discussion'],question='yibbumq',status='First reported explanation; not replaced merely because alternatives follow')
edge('otheranswer','5b:8',None,'other.c','yibbumq','answer')
q('nochalitzahq','5b:9','א"ל אביי אלא מעתה חליצה נמי לא תיבעי','On that explanation, why require chalitzah at all?')
unit('nochalitzah','5b:9','א"ל אביי אלא מעתה חליצה נמי לא תיבעי','אביי','The exclusion would seemingly also eliminate chalitzah.',mode='challenged',question='nochalitzahq',status='Objection consequence, not Abayes maintained ruling')
unit('get','5b:9','א"ל אילו איתיה לבעל מי לא בעיא גט השתא נמי תיבעי חליצה','רב יוסף','Since she would require a get if the husband were alive, she now requires chalitzah.',conditions=['Husband deceased'],question='nochalitzahq',unc=['Reply speaker inferred from dialogue, not newly named.'])
edge('nochalobjection','5b:9','א"ל אביי אלא מעתה חליצה נמי לא תיבעי','nochalitzah.c','other.c','objection')
edge('getanswer','5b:9','השתא נמי תיבעי חליצה','get.c','nochalitzahq','answer')
edge('getanalogy','5b:9','אילו איתיה לבעל מי לא בעיא גט השתא נמי תיבעי חליצה','get.c','chalitzah.c','analogy')
unit('destroy','5b:10',None,'רב יוסף','In another version, Scripture sends her to another so she should not destroy this household; yibbum would defeat that.',conditions=['Alternative version of Rav Yosefs explanation'],question='yibbumq',unc=['Do not combine multiple versions into a single verbatim speech.'])
edge('destroyanswer','5b:10',None,'destroy.c','yibbumq','answer')
q('remarryq','5b:11',None,'Would this reasoning also prohibit marriage to another, lest she destroy his household?')
unit('noremarry','5b:11',None,'אביי','By that reasoning she should not marry another lest she destroy his household.',mode='challenged',question='remarryq',status='Challenge consequence; not maintained prohibition')
edge('remarryobjection','5b:11',None,'noremarry.c','destroy.c','objection')
add('reply.u','utterances','5b:12',dict(textual_voice='unnamed reply in Rav Yosef–Abaye dialogue',discourse_role='response introduction; content at 6a:1',composition='uncertain'),origin='literal',uncertainty=['Only אמר ליה is present in this segment.'])
add('reply.a','attributions','5b:12',dict(surface='אמר ליה',role='speaker',candidates=['רב יוסף'],scope='Reply completed at 6a:1',transmission_chain=[]),links=['reply.u'],uncertainty=['Identity inferred from dialogue alternation; not explicit in this segment.'])
unit('notforced','6a:1',None,'רב יוסף','We do not impose her on another husband against his will.',question='remarryq',unc=['Inherited reply marker at 5b:12; rhetorical question functions as distinction.'])
q('forcedq','6a:1',None,'Do we impose her on him against his will?')
edge('notforcedanswer','6a:1',None,'notforced.c','remarryq','answer')
edge('notforceddistinction','6a:1',None,'notforced.c','destroy.c','distinction')
unit('thirdversion','6a:2',None,'רב יוסף','Another version calls the second man אחר because unlike the first, who removed a wicked woman, he brings one in; yibbum is therefore challenged.',conditions=['Third Rav Yosef version'],question='yibbumq')
edge('thirdanswer','6a:2',None,'thirdversion.c','yibbumq','answer')
q('seconddeathq','6a:3','אמר ליה אביי אלא מעתה נשאת לאחר ומת בלא בנים לא תתיבם דהכתוב קראו אחר','Should she not also be barred from yibbum if she remarried and that husband died childless?')
unit('seconddeath','6a:3','אמר ליה אביי אלא מעתה נשאת לאחר ומת בלא בנים לא תתיבם דהכתוב קראו אחר','אביי','The reasoning would also prohibit yibbum after death of a subsequent childless husband.',conditions=['Remarried','Second husband died childless'],mode='challenged',question='seconddeathq',status='Objection consequence')
unit('goodname','6a:3','גביה דהאי מיהא בשם טוב הוה קיימא','anonymous response','With respect to this second husband she at least stood in good reputation.',question='seconddeathq',unc=['No explicit reply marker or name; may represent Rav Yosefs response but not forced.'])
edge('secondobjection','6a:3',None,'seconddeath.c','thirdversion.c','objection')
edge('goodnameanswer','6a:3','גביה דהאי מיהא בשם טוב הוה קיימא','goodname.c','seconddeathq','answer')
unit('rava','6a:4',None,'רבא','If she became prohibited to the one permitted to her, all the more to one ordinarily prohibited to her.',conditions=['Sotah case','Yavam ordinarily prohibited as brothers wife'],question='yibbumq')
edge('ravaanswer','6a:4',None,'rava.c','yibbumq','answer')
q('widowq','6a:5',None,'Would that also bar a widow betrothed to a high priest from yibbum with his ordinary-priest brother?')
unit('widow','6a:5',None,'אביי','The same a fortiori would appear to bar that widow from the ordinary-priest brother.',conditions=['High priest betrothed widow and died','Brother is ordinary priest'],mode='rejected',question='widowq',status='Counterexample rejected on premise mismatch')
unit('widowreject','6a:6',None,'anonymous dialectical narrator','The widow was already prohibited to the high priest; he was not one permitted to her.',question='widowq')
edge('widowobjection','6a:5',None,'widow.c','rava.c','objection')
edge('widowrejection','6a:6',None,'widowreject.c','widow.c','correction')
q('rapeexampleq','6a:7',None,'Would the priests wife who was raped be barred from yibbum with his chalal brother?')
unit('rapeexample','6a:7',None,'anonymous reformulated objection','Instead consider a priests wife who was raped, whose husband dies with a chalal brother; the same reasoning seems to prohibit yibbum.',conditions=['Priests wife raped','Husband died','Brother is chalal'],mode='challenged',question='rapeexampleq',unc=['Continuation of Abayes objection sequence; reformulation itself has no new explicit name.'])
unit('rapeanswer','6a:8',None,'anonymous response','Rape leaves a woman permitted in relation to an Israelite, and with respect to this brother there is no such prohibition.',conditions=['Chalal brother of priest','Woman raped'],question='rapeexampleq',unc=['Do not label anonymous reply Rava with certainty.'])
edge('rapeobjection','6a:7',None,'rapeexample.c','rava.c','objection')
edge('rapeansweredge','6a:8',None,'rapeanswer.c','rapeexampleq','answer')
edge('rapedistinction','6a:8',None,'rapeanswer.c','rapeexample.c','distinction')

layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
cov=[]
annotated={r for r,_,_ in titles}
for r,(sid,t,coord) in refs.items():
 core=r in j['core_refs']; annotated_here=r.removeprefix('Sotah ') in annotated
 for layer in layers:
  rr=[x['id'] for x in rec if (x['layer']==layer or layer=='reconciliation') and any(e['segment_id']==sid for e in x['evidence'])]
  if core:
   state='completed'; result='records_found' if rr else 'none_found_after_pass'
   why='Source-only pass on exact core. '+('Reconciliation reread checked attributed speech, proof texts, alternative versions, conditions, objection-only consequences and continuation; no additional independent assertion found.' if layer=='reconciliation' else 'Exact source evidence and local continuation read.')
   if not rr: why={'questions':'No separate question occurs here beyond the linked discussion; no invented explicit interrogative.','edges':'No independently evidenced relation requiring an edge in this segment beyond adjacent contextual organization.','claims':'This segment only introduces a reply; propositional content is at 6a:1.','positions':'Reply introduction alone has no independent position.'}.get(layer,'No further record found after source pass.')
  else:
   state='in_progress'; result='records_found' if rr else 'none_found_after_pass'
   why='Context read only; no core credit and no claim of exhaustive eight-layer context annotation. '+('Selected continuation annotations support core interpretation.' if annotated_here else 'Original context inspected; independent full extraction not performed.')
  cov.append(dict(segment_id=sid,layer=layer,extraction_state=state,extraction_result=result,record_ids=rr,rationale=why))
p=dict(schema_version='2.0.0-production',tractate='Sotah',owner='source_only_blind285_no_production_authority',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_sotah285',model_id=None),records=rec,coverage=cov,open_tails=[x['id'] for x in rec if x['layer']=='structure' and x['content']['boundary']!='closed'])
jsonschema.Draft202012Validator(json.loads(pathlib.Path(j['common_documents'][1]['path']).read_text())).validate(p)
byid={x['id']:x for x in rec}; assert len(byid)==len(rec)
for x in rec:
 for e in x['evidence']:
  text=refs[ids[e['segment_id']]][1]; assert text[e['start_char']:e['end_char']]==e['quote']
 for link in x['links']: assert link in byid
 if x['layer']=='positions':
  assert byid[x['content']['claim_id']]['layer']=='claims'
  if x['content']['question_id']: assert byid[x['content']['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  allow={'structure'} if x['content']['relation']=='continuation' else {'claims','utterances','questions','positions'}
  for key in ['source_id','target_id']: assert byid[x['content'][key]]['layer'] in allow
for r in j['core_refs']:
 sid,t,_=refs[r]; spans=sorted((e['start_char'],e['end_char']) for x in rec if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==sid)
 pos=0
 for a,b in spans: assert a==pos; pos=b
 assert pos==len(t)
for c in cov:
 for rid in c['record_ids']:
  x=byid[rid]; assert c['layer']=='reconciliation' or x['layer']==c['layer']; assert any(e['segment_id']==c['segment_id'] for e in x['evidence'])
assert len(p['open_tails'])==len(set(p['open_tails']))
assert len([c for c in cov if ids[c['segment_id']] in j['core_refs'] and c['extraction_state']=='completed'])==160
reading=out('initial_reading.json',p)
exposure=out('exposure_declaration.json',dict(artifact_kind='agent_declared_source_only_exposure_not_platform_telemetry',agent='/root/blind_sotah285',blind_scope=j['core_refs'],inputs=[dict(path=str(JOB),sha256=h(JOB))]+j['common_documents']+[j['source']],source_read_refs=list(refs),core_count=20,minimum_context_union_count=len(j['minimum_context_refs']),actual_read_union_count=len(refs),context_only_count=len(refs)-20,context_extension_refs=[r for r in refs if r not in j['minimum_context_refs']],other_inputs=['Task instruction and supplied general workspace instructions; generic handoff not opened by explicit blindness instruction.','Local Python jsonschema dependency imported for validation; no project validator or producer read.','This authored build script; no other project content opened.'],producer_access=False,prior_review_access=False,limitations=['Self-declaration is not telemetry.','All readings AI provisional; no scholarly certification or production authority.','Context 6a:9–19 was read incidentally in original-source page display; its new sugya is not fully reviewed or counted as core.','Owner/epoch fields are schema envelope placeholders, not production ownership credentials.']))
validation=out('validation.json',dict(schema=True,pinned_input_hashes=True,core_source_coordinate_hashes=True,unicode_codepoint_offsets=True,unique_record_ids=True,active_links_and_typed_foreign_keys=True,typed_edge_endpoints=True,open_tails_exact=True,core_primary_partition=True,coverage_ids_and_evidence=True,core_completed_cells=160,core_segments=20,read_union_segments=len(refs),context_only_segments=len(refs)-20,records=len(rec),layer_counts={l:sum(x['layer']==l for x in rec) for l in layers},scope='Independent local mechanical validation, not production runner acceptance or scholarly accuracy certification'))
notes=out('reading_notes.json',dict(source_metadata={k:v for k,v in s.items() if k!='text'},core_refs=j['core_refs'],context_only_refs=[r for r in refs if r not in j['core_refs']],uncertainties=['5a:14 Rav Hisda/Mar Ukva alternative preserved, with separate alternative application to slander.','5a:16 Rav is the holder transmitted by R. Hiyya bar Ashi; Rav Huna son of Rav Yehoshua and Rava are separate voices. Ravas paired bans are preserved without inserting an unstated threshold.','5a:20 shin alternative retained anonymously.','5b:4 initial inference that speech is seclusion is rejected by Abayes reconstruction.','5b:8–6a:3 Rav Yosefs three versions remain distinct; reply identities where only אמר ליה occurs are inferred and marked.','6a:5 counterexample is rejected; 6a:7 alternative counterexample is distinguished. Neither is promoted to a maintained ruling.'],reconciliation='Reread all cores against preceding arrogance discussion, then through 6a:8 closing the yibbum argument before the new Mishnah. Checked wording, transmission, alternative versions, condition inheritance and absence of new proposition in 5b:12. No name-order assignment was made for context 5a:6–7.',open_tail_policy='Open boundary means a local segment structure joins other evidence, not that a named scholar has an unresolved ultimate position. Exact IDs are enumerated in open_tails.',eligibility='No production certification, scholarly certification or downstream eligibility awarded.'))
manifest=out('immutable_manifest.json',dict(artifact_kind='frozen_initial_source_only_reading',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),job_sha256=h(JOB),files=[dict(path=str(x),sha256=h(x)) for x in [pathlib.Path(__file__),reading,exposure,validation,notes]],policy='Originals immutable; all corrections require new versioned files; no comparison performed.'))
print(json.dumps(dict(manifest=str(manifest),sha256=h(manifest),records=len(rec)),indent=2))
