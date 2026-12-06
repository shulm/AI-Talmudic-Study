"""Explicit manual detached reading; build only on --build. No canonical writes."""
from pathlib import Path
import sys,json,hashlib,copy
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'research/bavli_production_v1/runner.py').exists())
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim')
BASE='b6957f499debcf2b7cab2ed75f47e7881217a0b19fd5f89a9037ad885733a7a1'
def build():
 j,ss=r.load(JOB); state=r.current(JOB)
 assert r.sha(r.encoded(state))==BASE and len(state['proposals'])==74
 assert r.read(JOB/'OWNER.json')==dict(epoch=3,owner='L04/nedarim_resume_20261126')
 auth=r.read(HERE/'AUTHORIZATION_040.json')
 assert r.sha((HERE/'AUTHORIZATION_040.json').read_bytes())=='96285546b160d3d58341bdb1d2c33e375cd6d86faaea2a86c4343b9e8c7b19bf'
 refs={s['ref'].split(' ')[1]:s for s in ss.values()}; rows=[]
 def ev(ref,quote=None):
  s=refs[ref]; t=s['text']; quote=t if quote is None else quote
  assert t.count(quote)==1,(ref,quote)
  a=t.index(quote);return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
 def add(key,layer,content,evidence,links=(),unc=(),origin='source_paraphrase'):
  ident='nd.r073.'+key;rows.append(dict(id=ident,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(unc),origin=origin));return ident
 def speech(key,ref,quote,holder=None,role=None,chain=(),act='assertion',comp='atomic',unc=(),extra=()):
  es=[ev(ref,quote)]; u=add(key+'.u','utterances',dict(textual_voice=holder or 'anonymous discussion',discourse_role=act,composition=comp),es,unc=unc)
  add(key+'.a','attributions',dict(surface=holder or 'anonymous',role=role or ('speaker' if holder else 'anonymous'),candidates=[holder] if holder else [],scope=u,transmission_chain=list(chain)),es+[ev(*x) for x in extra],[u],unc)
  return u
 def c(key,ref,quote,text,holder=None,mode='asserted',conditions=(),scope='Local source statement, not a later halachic decision',q=None,**kw):
  u=speech(key,ref,quote,holder,act=mode,**kw);es=[ev(ref,quote)]
  cid=add(key+'.c','claims',dict(proposition=text,conditions=list(conditions),scope=scope,assertion_mode=mode),es,[u],kw.get('unc',()))
  add(key+'.p','positions',dict(holder_candidates=[holder] if holder else [],claim_id=cid,question_id=q,conditions=list(conditions),local_status=mode+' in the local discussion'),es,[cid]+([q] if q else []),kw.get('unc',()))
  return cid
 def q(key,ref,quote,text,holder=None,conditions=(),**kw):
  u=speech(key,ref,quote,holder,act='explicit question',**kw)
  return add(key+'.q','questions',dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status='none'),[ev(ref,quote)],[u],kw.get('unc',()))
 def e(key,src,tgt,rel,ref,quote=None,editorial=False):
  if rel=='answer':
   target=next(x for x in rows if x['id']==tgt)
   if target['layer']=='questions':target['content']['answer_set_status']='partial'
  return add(key,'edges',dict(source_id=src,target_id=tgt,relation=rel,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[ev(ref,quote)],[src,tgt],origin='editorial_inference' if editorial else 'source_paraphrase')
 groups=[('ketubah','Ketubah opening, asset objection and preservation of the debt document',['65b:4','65b:5','65b:6','65b:7','66a:1']),('partial','Partial release: days, people, wine and onions, and interpretive continuations',['66a:2','66a:3','66a:4','66a:5','66a:6','66a:7','66a:8','66a:9','66a:10']),('honor','Own and children’s honor as a vow opening',['66a:11']),('beauty','Mistaken description, beautified niece, Ishmael reconstruction and eulogies',['66a:12','66a:13','66a:14','66a:15','66b:1'])]
 for key,title,rr in groups:add(key+'.s','structure',dict(title=title,primary=True,boundary='closed',legacy_ids=[]),[ev(x) for x in rr])
 opening=c('opening','65b:4','פותחין לאדם בכתובת אשתו','A vow may be opened through the obligation of the wife’s ketubah.',scope='Anonymous Mishnah rule; illustrated by the following narrated case')
 case=c('case','65b:5',"ומעשה באחד שנדר מאשתו הנאה והיתה כתובתה ת' דינרים ובא לפני ר\"ע וחייבו ליתן לה כתובתה",'A man who vowed concerning benefit from his wife, whose ketubah was four hundred dinars, came to Rabbi Akiva, who required payment of her ketubah.',comp='composite',scope='Narrated case; wording of the benefit prohibition is retained without supplying an unstated formula')
 assets=c('assets','65b:5',"אמר לו רבי ח' מאות דינרין הניח אבא נטל אחי ד' מאות ואני ד' מאות",'The man tells Rabbi Akiva that his father left eight hundred dinars, split equally between him and his brother.',holder='unnamed vower',comp='composite',scope='The man’s account, not a claim yet that the estate consisted of movables',extra=[('65b:5',None)])
 half=q('half','65b:5','לא דיה שתטול היא מאתים ואני מאתים','Would it not suffice for her to take two hundred and him two hundred?',holder='unnamed vower',conditions=['his inherited share is four hundred'],extra=[('65b:5',None)])
 hair=c('hair','65b:5','א"ל ר"ע אפי\' אתה מוכר שער ראשך אתה נותן לה כתובתה','Rabbi Akiva insists that even if the man sells the hair of his head he must give her the ketubah.',holder='רבי עקיבא',q=half,conditions=['the narrated four-hundred-dinar ketubah obligation'],scope='Exact severe formulation;65b6 explains selling hair for sustenance rather than attaching hair as movable security')
 regret=c('regret','65b:5','אמר לו אילו הייתי יודע שהוא כן לא הייתי נודר','The man says he would not have vowed had he known this.',holder='unnamed vower',mode='conditional',conditions=['prior knowledge of the ketubah consequence'],extra=[('65b:5',None)])
 released=c('released','65b:5','והתירה רבי עקיבא','Rabbi Akiva releases the vow.',scope='Narrator reports the release following the man’s counterfactual statement')
 e('hair.answer',hair,half,'answer','65b:5');e('regret.support',regret,released,'support','65b:5');e('case.illustration',case,opening,'support','65b:5',editorial=True)
 movables=q('movables','65b:6','מטלטלי מי משתעבדי לכתובה','Are movable assets subject to the ketubah lien?')
 e('movables.objection',movables,case,'objection','65b:6')
 land=c('land','65b:6',"אמר אביי קרקע שוה ח' מאות דינר",'Abaye explains that the inheritance was land worth eight hundred dinars.',holder='אביי',q=movables,scope='Interpretation of the narrated inheritance; does not make Rav or Rava the speaker')
 e('land.answer',land,movables,'answer','65b:6')
 objection=c('hairchallenge','65b:6','והקתני שער ראשו ושער ראשו מטלטלי הוא','The discussion objects that the teaching speaks of his hair, and hair is movable property.',scope='Anonymous declarative objection, not a new independent final ketubah ruling')
 hairquote=speech('hairquote','65b:6','והקתני שער ראשו',act='repeated fragment of Rabbi Akiva’s quoted wording',holder='רבי עקיבא',role='quoted_authority',extra=[('65b:5','א"ל ר"ע אפי\' אתה מוכר שער ראשך אתה נותן לה כתובתה')])
 e('hairquote.quotation',hairquote,hair,'quotation','65b:6','והקתני שער ראשו');e('hairchallenge.objection',objection,land,'objection','65b:6')
 sustenance=c('sustenance','65b:6','ה"ק אפי\' אתה מוכר שער ראשך ואוכל','The anonymous explanation reads the statement as selling one’s hair to eat.',scope='Explanatory paraphrase of Rabbi Akiva’s obligation; not attachment of hair to the ketubah',comp='composite')
 e('sustenance.answer',sustenance,objection,'answer','65b:6');e('sustenance.qualification',sustenance,hair,'qualification','65b:6')
 inference=c('inference','65b:7','שמעת מינה אין מסדרין לבעל חוב','The discussion proposes inferring that subsistence provision is not arranged for a debtor.',mode='hypothetical',scope='Proposed inference from Rabbi Akiva’s wording; the following answer limits that inference')
 e('inference.support',hair,inference,'support','65b:7',editorial=True)
 debt=c('debt','66a:1','לומר שאין מקרעין שטר כתובה','Rav Nahman bar Rabbi Yitzhak explains that the point is that the ketubah document is not torn up.',holder='רב נחמן ברבי יצחק',extra=[('65b:7','אמר רב נחמן ברבי יצחק')],scope='Name/introduction at65b7 continues into66a1; preserves outstanding document, not an asserted general denial of debtor provision')
 # The utterance spans the split introductory clause and its completion.
 next(x for x in rows if x['id']=='nd.r073.debt.u')['evidence'].insert(0,ev('65b:7','אמר רב נחמן ברבי יצחק'))
 e('debt.correction',debt,inference,'correction','66a:1')
 days=c('days','66a:2','פותחין בימים טובים ובשבתות','Festival days and Sabbaths may be used as openings for a vow.')
 earlier=c('earlier','66a:2','בראשונה היו אומרים  אותן הימים מותרין ושאר כל הימים אסורין','Originally they said that those days are permitted while all other days remain prohibited.',conditions=['release as to festival days and Sabbaths'],scope='Earlier anonymous teaching, explicitly superseded locally by Rabbi Akiva’s lesson',comp='composite')
 akiva=c('akiva','66a:2','עד שבא ר"ע ולימד  שהנדר שהותר מכללו הותר כולו','Rabbi Akiva taught that a vow released in part is released in its entirety.',holder='רבי עקיבא',role='quoted_authority',conditions=['a part of the vow is released'],scope='Mishnah reports this later lesson; application depends on the formulations that follow')
 e('akiva.correction',akiva,earlier,'correction','66a:2')
 how=q('how','66a:3','כיצד','How is the partial-release rule illustrated?')
 allpersons=c('allpersons','66a:3','אמר קונם שאיני נהנה לכולכם הותר אחד מהן הותרו כולן','For a vow forbidding benefit from all of you, release of one releases all.',mode='conditional',conditions=['single collective wording לכולכם','one member is released'],scope='Collective formulation distinguished from chained and repeated-formula cases')
 e('allpersons.answer',allpersons,how,'answer','66a:3');e('allpersons.qualification',allpersons,akiva,'qualification','66a:3')
 first=c('first','66a:4','שאיני נהנה לזה ולזה הותר הראשון הותרו כולן','With the formulation forbidding benefit from this one and this one, release of the first releases all.',mode='conditional',conditions=['linked לזה ולזה wording','first member released'])
 last=c('last','66a:4','הותר האחרון האחרון מותר וכולן אסורין','If the last is released, the last is permitted while the others remain prohibited.',mode='conditional',conditions=['linked לזה ולזה wording','last member released'])
 middle=c('middle','66a:4','(הותר האמצעי הימנו ולמטה מותר הימנו ולמעלה אסור)','If the middle is released, that member and those below are permitted while those above remain prohibited.',mode='conditional',conditions=['linked wording','middle member released'],unc=['This branch is parenthesized in the pinned edition; preserved without a textual-witness claim.'])
 for key,v in [('first',first),('last',last),('middle',middle)]:e(key+'.qualification',v,akiva,'qualification','66a:4')
 repeated=c('repeated','66a:5','שאני נהנה לזה קרבן ולזה קרבן צריכין פתח לכל אחד ואחד','When korban is repeated for this person and for that person, each needs a separate opening.',conditions=['separate קרבן formulation for each person'],scope='Formula-sensitive limit; does not contradict the collective-vow rule')
 e('repeated.distinction',repeated,allpersons,'distinction','66a:5')
 winevow=c('winevow','66a:6','קונם יין שאני טועם שהיין רע למעיים','The hypothetical vower forbids tasting wine because wine is bad for the intestines.',holder='hypothetical vower',mode='hypothetical',conditions=['wine described as bad for intestines'],scope='Stated reason in a vow, not an independently endorsed medical assertion')
 winegood=q('winegood','66a:6','אמרו לו  והלא המיושן יפה למעיים','They challenge the vower: is not aged wine good for the intestines?',holder='unnamed interlocutors')
 winerelease=c('winerelease','66a:6','הותר במיושן  ולא במיושן בלבד הותר אלא בכל היין','Release with respect to aged wine releases not only aged wine but all wine.',conditions=['the stated intestinal-harm vow','release in aged wine'],comp='composite')
 onionvow=c('onionvow','66a:6','קונם בצל שאני טועם שהבצל רע ללב','The hypothetical vower forbids tasting onion because onion is bad for the heart.',holder='hypothetical vower',mode='hypothetical',conditions=['onion described as bad for heart'],scope='Vower’s stated reason, not independent medical advice')
 oniongood=q('oniongood','66a:6','אמרו לו  הלא הכופרי יפה ללב','They challenge the vower: is not the kufri onion good for the heart?',holder='unnamed interlocutors')
 onionrelease=c('onionrelease','66a:6','הותר בכופרי  ולא בכופרי בלבד הותר אלא בכל הבצלים','Release with respect to kufri onions releases not only that variety but all onions.',conditions=['the stated heart-harm vow','release in kufri onions'],comp='composite')
 meir=c('meir','66a:6','מעשה היה והתירו ר"מ בכל הבצלים','An actual case is reported in which Rabbi Meir permitted all onions.',scope='Narrated application; not another unique topic or an unstated report chain')
 for key,g,v,out in [('wine',winegood,winevow,winerelease),('onion',oniongood,onionvow,onionrelease)]:
  e(key+'.objection',g,v,'objection','66a:6');e(key+'.support',g,out,'support','66a:6');e(key+'.rule',out,akiva,'qualification','66a:6')
 e('meir.support',meir,onionrelease,'support','66a:6')
 lastquote=c('lastquote','66a:7','הותר האחרון האחרון מותר וכולן אסורין','The Gemara quotes the final-member release rule: only the last is permitted, the others remain prohibited.',conditions=['last member released in the linked formulation'],scope='Distinct quotation occurrence of66a4')
 e('lastquote.quotation',lastquote,last,'quotation','66a:7')
 whose=q('whose','66a:7','מאן תנא','Who is the tanna of this formulation-sensitive teaching?')
 rava=c('rava','66a:8','אמר רבא  ר"ש היא','Rava identifies the teaching as Rabbi Shimon’s.',holder='רבא',q=whose,scope='Attribution by Rava; Rava is not silently identified with Rabbah')
 shimon=c('shimon','66a:8','ר"ש היא דאמר  עד שיאמר שבועה לכל אחד ואחד','Rabbi Shimon is quoted as requiring that an oath formula be said for each person separately.',holder='רבי שמעון',role='quoted_authority',chain=['רבא','רבי שמעון'],conditions=['separate oath liability/formula for each person in the quoted rule'],scope='Quoted explanatory comparison; source does not name another tanna’s contrary position here')
 add('rava.reporter','attributions',dict(surface='רבא',role='transmitter',candidates=['רבא'],scope=shimon,transmission_chain=['רבא','רבי שמעון']),[ev('66a:8',None)],[shimon])
 e('rava.answer',rava,whose,'answer','66a:8');e('shimon.support',shimon,rava,'support','66a:8');e('shimon.analogy',shimon,repeated,'analogy','66a:8',editorial=True)
 for key,ref,lemma,original in [('winewhy','66a:9',"קונם יין שאני טועם וכו'",winevow),('onionwhy','66a:10',"קונם בצל שאני טועם שהבצל וכו'",onionvow)]:
  u=speech(key+'lemma',ref,lemma,act='abbreviated repeated Mishnah lemma')
  e(key+'.quotation',u,original,'quotation',ref,lemma)
  qq=q(key,ref,'ותיפוק ליה דאין רע','Why is it not sufficient that this variety is not harmful?')
  answer=c(key+'abba',ref,"אמר ר' אבא  ועוד יפה קתני",'Rabbi Abba explains that the teaching adds that it is also beneficial.',holder='רבי אבא',q=qq,scope='Separate answer occurrence for '+('aged wine' if key=='winewhy' else 'kufri onions')+'; does not deny that absence of harm suffices')
  e(key+'.answer',answer,qq,'answer',ref)
 honor=c('honor','66a:11','פותחין לאדם בכבוד עצמו ובכבוד בניו','A person’s own honor and the honor of his children may serve as openings.')
 honorq=q('honorq','66a:11','אומרים לו  אילו היית יודע שלמחר אומרין עליך כך היא ווסתו של פלוני מגרש את נשיו ועל בנותיך יהו אומרין בנות גרושות הן מה ראתה אמן של אלו להתגרש','They put to him the counterfactual of people saying he habitually divorces his wives and disparaging his daughters as children of a divorced woman while asking why their mother was divorced.',holder='hypothetical releasers',comp='composite',conditions=['anticipated public speech about repeated divorce and daughters'])
 reputation=c('reputation','66a:11','כך היא ווסתו של פלוני מגרש את נשיו','The imagined public says that this man habitually divorces his wives.',holder='hypothetical public',mode='hypothetical',scope='Nested anticipated speech in an opening; not narrator assertion of the man’s actual history')
 daughters=c('daughters','66a:11','ועל בנותיך יהו אומרין בנות גרושות הן','The imagined public calls the daughters children of a divorced woman.',holder='hypothetical public',mode='hypothetical',scope='Anticipated stigma in the opening, not adopted judgment about the daughters')
 mother=q('mother','66a:11','מה ראתה אמן של אלו להתגרש','What led their mother to be divorced?',holder='hypothetical public',conditions=['imagined future speech about the daughters'])
 honorregret=c('honorregret','66a:11','ואמר  אילו הייתי יודע שכן לא הייתי נודר','The vower says he would not have vowed had he known this.',holder='hypothetical vower',mode='conditional',q=honorq,conditions=['knowledge of stated reputational consequences'])
 honorrelease=c('honorrelease','66a:11','ה"ז מותר','He is permitted following the stated opening and counterfactual response.',conditions=['the stated counterfactual regret'],scope='Conditional local release, not blanket release on social pressure')
 e('honorregret.answer',honorregret,honorq,'answer','66a:11');e('honorregret.support',honorregret,honorrelease,'support','66a:11')
 # Nested public speech is part of, not the named author of, the releasers’ question.
 next(x for x in rows if x['id']=='nd.r073.honorq.u')['links'] += [reputation,daughters,mother]
 mistaken=c('mistaken','66a:12','קונם שאני נושא את פלונית כעורה והרי היא נאה שחורה והרי היא לבנה קצרה והרי היא ארוכה מותר בה','A vow against marrying a woman described as ugly, dark or short permits her when she is actually beautiful, light or tall.',conditions=['the initial descriptions are mistaken'],comp='composite',scope='Three alternative description/fact pairs; no later transformation required')
 notlater=c('notlater','66a:12','לא מפני שהיא כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה אלא שהנדר טעות','The permission is not because she later became beautiful, light or tall, but because the vow was mistaken.',comp='composite',scope='Explicit denial of later-change rationale; following narrative appears to conflict until66a15')
 e('notlater.qualification',notlater,mistaken,'qualification','66a:12')
 niece=c('niece','66a:13',"ומעשה באחד שנדר מבת אחותו הנייה והכניסוה לבית ר' ישמעאל וייפוה",'A man vowed against benefit from his sister’s daughter; she was brought into Rabbi Ishmael’s house and beautified.',comp='composite',scope='Narrated sequence; neither the vower’s name nor an additional vow formula is supplied')
 ishq=q('ishq','66a:13',"אמר לו ר' ישמעאל  בני מזו נדרת",'Rabbi Ishmael asks the man: my son, was it from this woman that you vowed?',holder='רבי ישמעאל')
 no=c('no','66a:13','אמר לו  לאו','The man answers no.',holder='unnamed vower',q=ishq,extra=[('66a:13',None)])
 ishrelease=c('ishrelease','66a:13',"והתירה ר' ישמעאל",'Rabbi Ishmael releases the vow.',scope='Narrated release; its relation to the prior rule is expressly examined in66a15')
 e('no.answer',no,ishq,'answer','66a:13');e('no.support',no,ishrelease,'support','66a:13')
 tears=c('tears','66a:14',"באותה שעה בכה ר' ישמעאל",'At that moment Rabbi Ishmael weeps.',scope='Narrated reaction; no additional motive beyond the ensuing speech invented')
 poverty=c('poverty','66a:14','בנות ישראל נאות הן אלא שהעניות מנוולתן','Rabbi Ishmael says that the daughters of Israel are beautiful but poverty makes them appear unattractive.',holder='רבי ישמעאל',extra=[('66a:14',"באותה שעה בכה ר' ישמעאל ואמר")],scope='His attributed compassionate statement, not a modern factual assessment')
 lament=c('lament','66a:14',"וכשמת ר' ישמעאל היו בנות ישראל נושאות קינה ואומרות",'When Rabbi Ishmael dies, the daughters of Israel raise a lament.',scope='Narrative report introducing quoted lament')
 lamentwords=c('lamentwords','66a:14',"בנות ישראל על ר' ישמעאל בכינה",'The daughters of Israel lament: daughters of Israel, weep for Rabbi Ishmael.',holder='בנות ישראל',role='collective',extra=[('66a:14',"היו בנות ישראל נושאות קינה ואומרות")],scope='Quoted exhortative lament, distinct from66b1 eulogizer’s later quoted occurrence; asserted means the utterance is reported, not an empirical proposition')
 saul=c('saul','66a:14','וכן הוא אומר בשאול (שמואל ב א, כד) בנות ישראל על שאול בכינה','The text compares the lament to the scriptural call for the daughters of Israel to weep for Saul.',scope='Anonymous scriptural citation; the book label Samuel is not an amora named Shmuel',comp='composite')
 e('saul.analogy',saul,lamentwords,'analogy','66a:14')
 contradiction=q('contradiction','66a:15','מעשה לסתור','Is the cited incident contradicting the preceding rule?')
 e('contradiction.objection',contradiction,notlater,'objection','66a:15')
 repair=c('repair','66a:15','חסורי מחסרא והכי קתני','The anonymous discussion answers by proposing missing text and the reconstructed wording that follows.',q=contradiction,scope='Explicit Gemara reconstruction, not silent alteration of the preceding Mishnah')
 ishmael=c('ishmael','66a:15',"ר' ישמעאל אומר אפילו כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה",'In the reconstructed teaching Rabbi Ishmael permits even where she was ugly and became beautiful, dark and became light, or short and became tall.',holder='רבי ישמעאל',role='quoted_authority',conditions=['actual subsequent change of one of the three described attributes'],comp='composite',scope='Named position supplied by the Gemara’s explicit reconstruction; contrasted with the preceding anonymous mistaken-vow rule')
 repeatedniece=c('repeatedniece','66a:15',"מעשה באחד שנדר מבת אחותו והכניסוה לבית ר' ישמעאל וייפוה וכו'",'The reconstructed teaching repeats the incident of the sister’s daughter being brought to Rabbi Ishmael and beautified.',comp='composite',scope='Second occurrence, abbreviated with וכו; not another unique case')
 e('repair.answer',repair,contradiction,'answer','66a:15');e('ishmael.qualification',ishmael,repair,'qualification','66a:15');e('ishmael.distinction',ishmael,notlater,'distinction','66a:15');e('repeatedniece.quotation',repeatedniece,niece,'quotation','66a:15');e('repeatedniece.support',repeatedniece,ishmael,'support','66a:15')
 tooth=c('tooth','66b:1','תנא שן תותבת היתה לה ועשה לה רבי ישמעאל שן של זהב משלו','A teaching reports that she had an artificial tooth and Rabbi Ishmael made her a gold tooth from his own means.',comp='composite',scope='Anonymous supplementary teaching explaining the beautification; no unstated diagnosis or historical verification',unc=['שן תותבת is retained as printed; no manuscript variant or further defect in the tooth is inferred.'])
 e('tooth.qualification',tooth,niece,'qualification','66b:1')
 eulogist=c('eulogist','66b:1','כי שכיב רבי ישמעאל פתח עליה ההוא ספדנא הכי','When Rabbi Ishmael died, an unnamed eulogizer opened with the ensuing words.',scope='Narrative introduction; the eulogizer is not equated with the collective daughters in66a14')
 eulogy=c('eulogy','66b:1',"בנות ישראל על ר' ישמעאל בכינה המלבישכן וכו'",'The unnamed eulogizer calls on the daughters of Israel to weep for Rabbi Ishmael, continuing “who clothes you” and an abbreviation.',holder='unnamed eulogizer',extra=[('66b:1','פתח עליה ההוא ספדנא הכי')],scope='Exact abbreviated exhortative occurrence; missing words after וכו are not reconstructed; asserted means reported utterance')
 e('eulogy.analogy',eulogy,saul,'analogy','66b:1',editorial=True)
 for key in ['lamentwords','eulogy']:
  next(x for x in rows if x['id']=='nd.r073.'+key+'.u')['content']['discourse_role']='quoted exhortative lament'
 notes={
 '65b:4':'Reread the single anonymous ketubah-opening rule. This segment introduces the unit, supplies neither an interrogative nor a directed argument; narrative illustration begins65b5.',
 '65b:5':'Reread the four-hundred ketubah, eight-hundred inheritance split with brother, two-hundred bargaining question, Akiva’s full-payment/hair response, counterfactual regret and release. Narrative report differs from man’s assets account and Akiva’s speech; do not assume movable estate before Abaye’s explanation.',
 '65b:6':'Reread movable-lien question, Abaye’s land interpretation, repeated hair quotation and anonymous movable-hair objection, then the anonymous hair-for-food explanation. Preserve the repeated quotation separately from its objector. No named speaker for ה"ק is supplied.',
 '65b:7':'Reread proposed no-debtor-provision inference and exact introductory אמר רב נחמן ברבי יצחק. His answer is not missing: it completes in66a1. שמעת מינה is retained as a proposed inference rather than forced into a binary interrogative.',
 '66a:1':'Reread the cross-page completion about not tearing the ketubah document. Attribution comes from65b7; this segment has no new question. It limits the prior inference without asserting the opposite general debtor rule.',
 '66a:2':'Reread Sabbath/festival opening, earlier restricted release, and Akiva’s later whole-vow release. Explicit temporal teaching change retained without inventing anonymous names. No interrogative in this declarative rule history.',
 '66a:3':'Reread explicit כיצד and לכולכם collective vow with one/all release. Preserve exact formulation and condition; do not generalize to separately repeated korban formulas.',
 '66a:4':'Reread linked לזה ולזה formula and first/all, last/only-last, and parenthesized middle/down versus above branches. All three outcomes retained. Declarative conditional examples are not new questions; printed parentheses retained with uncertainty.',
 '66a:5':'Reread repeated קרבן for each person and the requirement of an individual opening. This is a formula-dependent distinction from collective release, not a new question or an unconditional denial of Akiva’s rule.',
 '66a:6':'Reread wine/intestines and onion/heart vow reasons, both rhetorical beneficial-variety challenges, partial then whole release, and Meir’s actual onion case. Medical language remains reported vow reasoning. No unstated answer by the vower is invented; rhetorical questions retain none inventory without a negative no-answer claim.',
 '66a:7':'Reread the distinct final-member quotation and מאן תנא question. Answer arrives66a8, not a named author inferred solely from the lemma.',
 '66a:8':'Reread Rava’s author identification separately from Rabbi Shimon’s embedded oath-formula dictum. Rava reporter and Shimon quoted holder are explicit. No new question here and no invented opposing tanna.',
 '66a:9':'Reread wine lemma, absence-of-harm sufficiency challenge, and Rabbi Abba’s additional-benefit explanation. Distinct occurrence retained; no inference that mere non-harm is insufficient.',
 '66a:10':'Reread onion lemma and its separate sufficiency challenge/Abba reply. Parallel occurrence retained without an extra unique topic; identical wording does not erase the onion referent.',
 '66a:11':'Reread own/children honor, hypothetical releasers’ counterfactual, nested public habitual-divorcer and daughters stigma speech, nested mother-divorce question, vower’s regret and conditional permission. The public’s rhetorical question has no separately curated answer inventory, not an assertion of source answer absence.',
 '66a:12':'Reread all three mistaken description/fact pairs and explicit denial of later transformation. No interrogative here. Later Ishmael narrative and reconstructed dissent at66a15 remain distinct, so no silent harmonization of initial Mishnah wording.',
 '66a:13':'Reread sister’s daughter narrative, beautification, Ishmael’s מזו נדרת question, vower’s no, and release. No unstated identity or motive. Apparent tension with preceding rule is addressed in66a15.',
 '66a:14':'Reread weeping, Ishmael’s poverty/beauty statement, daughters’ lament on his death and explicit Saul analogy. Narrator, Ishmael and collective daughters kept distinct; no interrogative and no amora Shmuel inferred from biblical book label.',
 '66a:15':'Reread explicit contradiction question, חסורי מחסרא reconstruction, named Ishmael later-change position in all three branches, and repeated abbreviated niece incident. Reconstruction is Gemara’s proposal, not altered source bytes; repeated story retained separately.',
 '66b:1':'Reread anonymous supplementary tooth teaching, gold tooth from Ishmael’s own means, death/eulogizer introduction and abbreviated lament. No question, and no continuation reconstructed after וכו. Next66b2 begins a different husband-wife vow/food narrative; scope closes here.'}
 core=[x['ref'].split(' ')[1] for x in auth['core_coordinates']]
 cov=[]
 for ref in core:
  sid=refs[ref]['id']
  for layer in r.LAYERS:
   ids=[x['id'] for x in rows if x['layer']==layer and any(v['segment_id']==sid for v in x['evidence'])]
   rationale=notes[ref]+' '+({'reconciliation':'Omission reread covers all source clauses, role distinctions, conditions, quotation occurrences and relevant continuations; reconciliation is a completed pass rather than a semantic-record type.','questions':'Questions pass distinguishes explicit and rhetorical interrogatives from declarative examples/inferences. None denotes no separately represented answer inventory, never a negative claim about original source answers.','edges':'Relations pass retains evidenced argument, quotation and interpretive relations; narrative succession alone creates no argument edge.'}.get(layer,layer+' pass retains evidence-scoped records for the source distinctions just described.'))
   cov.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 p=dict(schema_version=r.VERSION,tractate='Nedarim',owner='L04/nedarim_resume_20261126',epoch=3,source_sha256=j['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/nd073_writer',model_id=None),records=rows,coverage=cov,open_tails=[])
 r.immutable(HERE/'proposal_073.json',r.encoded(p))
 context=dict(actual_start_utc='2026-12-03 21:11:23 UTC',core_refs=['Nedarim '+x for x in core],fully_reviewed_context_refs=['Nedarim 65b:3','Nedarim 66b:2'],incidental_display_only_refs=['Nedarim 65b:1','Nedarim 65b:2']+['Nedarim 66b:'+str(x) for x in range(3,11)]+['Nedarim 67a:'+str(x) for x in range(1,7)],context_extraction_credit=0,reused_context_records=[],boundaries='65b3 closes preceding charity-opening argument.65b4 opens ketubah unit.65b7 attribution continues66a1.66a2-10 is a nontruncated rule/application/explanation unit.66a11 honor opening closes locally.66a12-66b1 includes all mistaken-description/Ishmael narrative continuations;66b2 opens distinct food-tasting narrative. No new open structure tail.',source_notes=notes,answer_inventory_policy='ND121 retained: partial only for exact represented answers; none never proves no source answer; no bulk relabeling or choice-QA grant.',uncertainties=['Parenthesized66a4 middle branch retained as printed.','Narrative and lexical descriptions remain provisional source paraphrase, not historical certification.','Reconstructed Ishmael position is not silently inserted into original Mishnah.','All prior review restrictions remain unchanged.'],fresh_reader_material_accessed=False,engineering_reference_files=['../detached_20261203_071/author_071.py','../detached_20261203_071/verify_071.py','../detached_20261203_072/repair_072.py','../detached_20261203_072/verify_072.py'])
 r.immutable(HERE/'scope_073.json',r.encoded(context))
 print(json.dumps(dict(records=len(rows),coverage=len(cov),proposal_sha256=r.sha(r.encoded(p)))))
if __name__=='__main__':
 assert sys.argv[1:]==['--build'];build()
