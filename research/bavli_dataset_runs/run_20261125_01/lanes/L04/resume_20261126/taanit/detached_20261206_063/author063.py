"""Detached exact-scope authoring; never submits, locks or writes canonical job."""







from pathlib import Path







import sys,json,copy







ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')







sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))







import runner as r







OUT=Path(__file__).resolve().parent







JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')







AUTH=r.read(OUT/'AUTHORIZATION_063.json')







BASE=AUTH['base_snapshot_sha256']







j,ss=r.load(JOB)







assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE







assert r.read(JOB/'OWNER.json')==AUTH['owner']







base=r.read(JOB/"snapshots"/(BASE+".json"))







assert r.sha(r.encoded(base))==BASE







ix={s['ref'].removeprefix('Taanit '):s for s in ss.values()}







contract=r.read(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')







assert r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'







for path,h in contract['production_files'].items():assert r.sha((ROOT/path).read_bytes())==h,path







for key in ['capacity','neutral_job','verification']:







 d=AUTH[key];assert r.sha(Path(d['path']).read_bytes())==d['sha256'],key







neutral=r.read(AUTH['neutral_job']['path'])







for d in neutral['common_documents']+[neutral['source'],neutral['original_source_schema'],neutral['native_validator']]:assert r.sha(Path(d['path']).read_bytes())==d['sha256']







for d in AUTH['core_coordinates']:







 s=ss[d['id']];assert all(s[k]==v for k,v in d.items())







assert len(AUTH['core_coordinates'])==20



assert len(base['proposals'])==64



assert r.sha((OUT/'AUTHORIZATION_063.json').read_bytes())=='587b7e1aa39595c43f27391a152098e65769a2284a6476a9f6c127f2fc5be5c1'







assert set(r.report(base,ss)['completed_by_layer'].values())=={781}







# Replay raw accepted bytes, not recanonicalized inputs; no canonical lock or write.







history=r.empty()







for h in base['proposals']:







 raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h







 previous=history['proposals'];history=r.validate_apply(history,json.loads(raw),ss,j);history['proposals']=previous+[h]







assert r.encoded(history)==r.encoded(base)







P={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}







P.update(owner=AUTH['owner']['owner'],epoch=3,execution=dict(route='interactive_agent',agent_id='/root/ta063_writer',model_id=None),records=[],coverage=[],open_tails=list(base['open_tails']))







active={x['id']:x for x in base['records'] if x['release_state']=='valid'}







def ev(ref,text=None):







 s=ix[ref];text=s['text'] if text is None else text







 assert s['text'].count(text)==1,(ref,text)







 a=s['text'].index(text);return dict(segment_id=s['id'],start_char=a,end_char=a+len(text),quote=text)







def add(key,layer,ref,content,text=None,links=(),unc=(),origin='source_paraphrase'):







 ident='ta.det063.'+key







 P['records'].append(dict(id=ident,layer=layer,evidence=[ev(ref,text)],content=content,links=list(links),uncertainty=list(unc),origin=origin));return ident







def row(ident):return next(x for x in P['records'] if x['id']==ident)







def attr(key,ref,target,who,text=None,role=None,chain=(),surface=None):







 return add(key,'attributions',ref,dict(surface=surface or who or 'anonymous Mishnah/Gemara',role=role or ('speaker' if who else 'anonymous'),candidates=[who] if who else [],scope=target,transmission_chain=list(chain)),text,[target])







def c(key,ref,text,prop,who=None,conditions=(),mode='asserted',voice=None,status='Source-local assertion; not an independently adjudicated ruling',unc=(),composition='atomic',position=True,role=None):







 ident=add(key,'claims',ref,dict(proposition=prop,conditions=list(conditions),scope='Taanit '+ref+' local occurrence',assertion_mode=mode),text,unc=unc)







 add(key+'.u','utterances',ref,dict(textual_voice=voice or who or 'anonymous Mishnah/Gemara',discourse_role='narrative' if not position else mode,composition=composition),text,[ident],unc)







 attr(key+'.a',ref,ident,who,text,role=role)







 if position:add(key+'.p','positions',ref,dict(holder_candidates=[who] if who else [],claim_id=ident,question_id=None,conditions=list(conditions),local_status=status),text,[ident],unc)







 return ident







def q(key,ref,text,prop,who=None,status='partial',conditions=()):







 ident=add(key,'questions',ref,dict(formulation=prop,question_origin='explicit',conditions=list(conditions),answer_set_status=status),text,unc=['Local source question; no exhaustive mutually comparable answer-set eligibility inferred.'])







 add(key+'.u','utterances',ref,dict(textual_voice=who or 'anonymous Mishnah/Gemara',discourse_role='question',composition='atomic'),text,[ident]);attr(key+'.a',ref,ident,who,text);return ident







def edge(key,ref,text,a,b,relation='support',explicitness='source_explicit'):







 return add(key,'edges',ref,dict(source_id=a,target_id=b,relation=relation,explicitness=explicitness),text,[a,b])







def extra(ident,ref,text=None,family=True):







 for x in P['records']:







  if x['id']==ident or (family and x['id'] in [ident+'.u',ident+'.a',ident+'.p']):x['evidence'].append(ev(ref,text))







def scripture(key,ref,text,prop):return c(key,ref,text,prop,who='Scripture',voice='quoted Scripture',role='quoted_authority',status='Cited scriptural language, not a named amora ruling')







# Source-read 27b3-28a12, plus 26a Mishnah antecedents for28a4.


# The existing27b5 context records were checked against raw source and are reused unchanged.


watch=c('watch.prayer','27b:6','אנשי משמר היו מתפללין על קרבן אחיהם שיתקבל ברצון','Members of the watch prayed for their brothers offering to be accepted favorably.',voice='anonymous baraita',position=False)


fast=c('maamad.fasts','27b:6',"ואנשי מעמד מתכנסין לבית הכנסת ויושבין ד' תעניות בשני בשבת בשלישי ברביעי ובחמישי",'Maamad members assembled in the synagogue for four fasts, Monday through Thursday.',voice='anonymous baraita',conditions=['maamad members'])


sea=c('monday','27b:6','בשני על יורדי הים','Monday prayer/fast concerns seafarers.',voice='anonymous baraita',conditions=['Monday maamad fast'])


desert=c('tuesday','27b:6','בשלישי על הולכי מדברות','Tuesday prayer/fast concerns desert travelers.',voice='anonymous baraita',conditions=['Tuesday maamad fast'])


c('wednesday','27b:7','ברביעי על אסכרא שלא תיפול על התינוקות','Wednesday prayer is against croup falling on children.',voice='anonymous baraita',conditions=['Wednesday maamad fast'])


preg=c('thursday.pregnant','27b:7','עוברות שלא יפילו','For pregnant women, the prayer is that they not miscarry.',voice='anonymous baraita',conditions=['Thursday maamad fast','pregnant women']);extra(preg,'27b:7','בחמישי על עוברות ומיניקות')


nurse=c('thursday.nursing','27b:7','מיניקות שיניקו את בניהם','For nursing women, the prayer is that they nurse their children.',voice='anonymous baraita',conditions=['Thursday maamad fast','nursing women']);extra(nurse,'27b:7','בחמישי על עוברות ומיניקות')


fri=c('friday','27b:7','ובערב שבת לא היו מתענין מפני כבוד השבת','They did not fast on Friday out of honor for Shabbat.',voice='anonymous baraita',conditions=['Friday'])


sat=c('saturday','27b:7','ק"ו בשבת עצמה','All the more they did not fast on Shabbat itself.',voice='anonymous baraita',conditions=['Shabbat'])


edge('saturday.afortiori','27b:7','ובערב שבת לא היו מתענין מפני כבוד השבת ק"ו בשבת עצמה',fri,sat,'support')


sunq=q('sunday.q','27b:8','באחד בשבת מ"ט לא','Why did they not fast on Sunday?',conditions=['maamad fast schedule'])


yoh=c('sunday.christians','27b:8',"אמר ר' יוחנן מפני הנוצרים",'Rabbi Yohanan explains the Sunday omission as on account of the Christians.','Rabbi Yohanan',conditions=['Sunday fast omission'],unc=['Exact text says מפני הנוצרים; no unstated causal mechanism supplied.'])


shm=c('sunday.creation','27b:8',"ר' שמואל בר נחמני אמר מפני שהוא שלישי ליצירה",'Rabbi Shmuel bar Nahmani explains that Sunday is the third day after creation of man.','Rabbi Shmuel bar Nahmani',conditions=['Sunday fast omission'],unc=['Man as referent of creation is contextual interpretation; no physiological rationale is explicit here.'])


lak=c('sunday.soul','27b:9','ריש לקיש אמר מפני נשמה יתירה','Resh Lakish explains the Sunday omission on account of the additional soul.','Resh Lakish',conditions=['Sunday fast omission'])


for k,z,ref in [('yohanan',yoh,'27b:8'),('shmuel',shm,'27b:8'),('lakish',lak,'27b:9')]:edge('sunday.answer.'+k,ref,ix[ref]['text'],z,sunq,'answer')


give=c('soul.given','27b:9','נשמה יתירה ניתנה בו באדם בע"ש','An additional soul is given to a person on Friday.','Resh Lakish',conditions=['Friday']);extra(give,'27b:9','דאמר ריש לקיש')


take=c('soul.taken','27b:9','במוצאי שבת נוטלין אותה ממנו','The additional soul is taken from the person after Shabbat.','Resh Lakish',conditions=['end of Shabbat']);extra(take,'27b:9','דאמר ריש לקיש')


sv=scripture('soul.verse','27b:9','(שמות לא, יז) שבת וינפש','Exodus31:17 says Shabbat and vayinafash.')


sd=c('soul.derash','27b:9','כיון ששבת וי אבדה נפש','The exposition hears woe for the lost soul when Shabbat has ceased.','Resh Lakish',status='Source wordplay supporting additional-soul teaching')


edge('soul.verse.support','27b:9',ix['27b:9']['text'],sv,sd);edge('soul.exegesis','27b:9',ix['27b:9']['text'],sd,take);edge('soul.reason','27b:9',ix['27b:9']['text'],take,lak)


def lemma(key,ref,text):


 z=add(key,'utterances',ref,dict(textual_voice='quoted Mishnah',discourse_role='lemma',composition='composite'),text);attr(key+'.a',ref,z,None,text);return z


lemma('reading.lemma','27b:10','ביום הראשון בראשית ויהי רקיע:')


b2=c('bereshit.two','27b:10','תנא בראשית בשנים','The taught allocation gives Bereshit to two readers.',voice='anonymous tanna',conditions=['first day maamad reading'])


r1=c('raqia.one','27b:10','תנא בראשית בשנים יהי רקיע באחד','Yehi raqia is allocated to one reader.',voice='anonymous tanna',conditions=['first day maamad reading'])


r3=c('raqia.three','27b:10','בשלמא יהי רקיע באחד תלתא פסוקי הוו','The raqia allocation is understandable because it has three verses.')


b5=c('bereshit.five','27b:10',"ה' פסוקי הויין",'Bereshit has five verses.')


minimum=c('verse.minimum','27b:10',"הקורא בתורה אל יפחות מג' פסוקים",'A Torah reader must read no fewer than three verses.',voice='quoted Mishnah',conditions=['individual Torah reader'])


bq=q('bereshit.q','27b:10','אלא בראשית בשנים (מ"ט)','How can Bereshit be divided between two readers?',conditions=['five verses total','minimum three verses per reader'])


edge('raqia.support','27b:10',ix['27b:10']['text'],r3,r1)


for k,z in [('five',b5),('minimum',minimum)]:edge('bereshit.difficulty.'+k,'27b:10',ix['27b:10']['text'],z,bq,'support')


rv=c('rav.repeat','27b:11','רב אמר דולג','Rav says to repeat/overlap a verse between the readers.','Rav',conditions=['five-verse Bereshit split between two readers'],status='Named local solution; later general-section objection distinguished by available room')


sh=c('shmuel.split','27b:11','ושמואל אמר פוסק','Shmuel says to divide a verse.','Shmuel',conditions=['five-verse Bereshit split between two readers'],status='Named local solution justified by necessity, not general permission')


for k,z in [('rav',rv),('shmuel',sh)]:edge('bereshit.answer.'+k,'27b:11',ix['27b:11']['text'],z,bq,'answer')


rq=q('rav.why.q','27b:11','ורב דאמר דולג מ"ט לא אמר פוסק','Why does Rav not choose verse division?','anonymous Gemara')


rule=c('rav.no.split','27b:11','קסבר כל פסוקא דלא פסקיה משה אנן לא פסקינן ליה','The Gemara explains Rav: we do not divide a verse Moses did not divide.','Rav',voice='anonymous Gemara explaining Rav',conditions=['verse not divided by Moses'],status='Rav rationale in anonymous explanatory voice')


row(rule+'.a')['content']['role']='position_holder'


edge('rav.reason.answer','27b:11',ix['27b:11']['text'],rule,rq,'answer');edge('rav.reason','27b:11',ix['27b:11']['text'],rule,rv)


sq=q('split.allowed.q','27b:12','ומי פסקינן','May we divide a verse?',conditions=['Shmuel solution'])


edge('split.objection','27b:12','ושמואל אמר פוסק ומי פסקינן',sq,sh,'objection')


han=c('hanina.exception','27b:12',"והאמר רבי חנינא קרא צער גדול היה לי אצל ר' חנינא הגדול ולא התיר לי לפסוק אלא לתינוקות של בית רבן הואיל ולהתלמד עשוין",'Rabbi Hanina Qara reports great difficulty obtaining permission from Rabbi Hanina the Great, who allowed division only for schoolchildren because they learn.',who='Rabbi Hanina Qara',conditions=['reported permission for schoolchildren learning'],composition='composite',status='Reported restrictive precedent used as objection; report and permission-holder distinguished')


attr('hanina.great.holder','27b:12',han,'Rabbi Hanina the Great',"ר' חנינא הגדול ולא התיר לי לפסוק אלא לתינוקות של בית רבן הואיל ולהתלמד עשוין",'position_holder',surface="ר' חנינא הגדול")


edge('hanina.objection','27b:12',ix['27b:12']['text'],han,sh,'objection')


necessq=q('necessity.q','27b:12','התם טעמא מאי','What is the reason for permission there?',conditions=['schoolchildren learning','Gemara response for Shmuel'])


necess=c('shmuel.necessity','27b:12','משום דלא אפשר הכא נמי לא אפשר','The answer for Shmuel is that impossibility there also applies here.','Shmuel',voice='anonymous Gemara presenting Shmuel response',conditions=['cannot otherwise accomplish required reading'],status='Necessity analogy responding to Hanina precedent')


row(necess+'.a')['content']['role']='position_holder'


edge('necessity.answer','27b:12',ix['27b:12']['text'],necess,necessq,'answer');edge('split.answer','27b:12',ix['27b:12']['text'],necess,sq,'answer');edge('necessity.support','27b:12',ix['27b:12']['text'],necess,sh,'support');edge('necessity.analogy','27b:12',ix['27b:12']['text'],han,necess,'analogy')


shq=q('shmuel.why.q','27b:13','ושמואל אמר פוסק מ"ט לא אמר דולג','Why does Shmuel not choose repetition?')


enter=c('shmuel.entrants','27b:13','גזירה משום הנכנסין','The answer invokes a decree because of those entering.','Shmuel',voice='anonymous Gemara explaining Shmuel',conditions=['overlapping reading'],unc=['Miscounting mechanism is not explicit in this excerpt.']);row(enter+'.a')['content']['role']='position_holder'


leave=c('shmuel.leavers','27b:13','וגזירה משום היוצאין','The answer also invokes a decree because of those leaving.','Shmuel',voice='anonymous Gemara explaining Shmuel',conditions=['overlapping reading'],unc=['Miscounting mechanism is not explicit in this excerpt.']);row(leave+'.a')['content']['role']='position_holder'


for k,z in [('entrants',enter),('leavers',leave)]:edge('shmuel.answer.'+k,'27b:13',ix['27b:13']['text'],z,shq,'answer');edge('shmuel.reason.'+k,'27b:13',ix['27b:13']['text'],z,sh)


six=c('baraita.six','27b:14','פרשה של ששה פסוקים קורין אותה בשנים','A section with six verses is read by two readers.',voice='anonymous baraita',conditions=['section of six verses'])


five=c('baraita.five','27b:14','ושל חמשה [ביחיד ואם]','A five-verse section is read by one, according to the printed bracketed wording.',voice='anonymous baraita',conditions=['five-verse section'],unc=['Bracketed ביחיד ואם preserved; no unprinted witness choice made.'])


nextone=c('baraita.next.one','27b:14',"הראשון קורא ג' השני קורא שנים מפרשה זו ואחד מפרשה אחרת",'If the first read three, the second reads two from this section and one from another.',voice='anonymous first baraita view',conditions=['first reader read three in a five-verse section'])


nextthree=c('baraita.next.three','27b:14',"וי\"א ג'",'Others say the second reads three from the next section.',voice='anonymous others',conditions=['first reader read three in five-verse section'],unc=['Others remain anonymous.'])


nobegin=c('baraita.begin.minimum','27b:14','לפי שאין מתחילין בפרשה פחות משלשה פסוקין','The others reason that one does not begin a section with fewer than three verses.',voice='anonymous others',conditions=['beginning another section'])


edge('nextthree.reason','27b:14',ix['27b:14']['text'],nobegin,nextthree)


repeatq=q('baraita.repeat.q','27b:15','למ"ד דולג לידלוג','Why not repeat according to the repetition view?',conditions=['baraita five-verse section'])


splitq=q('baraita.split.q','27b:15','ולמאן דאמר פוסק ליפסוק','Why not divide according to the division view?',conditions=['baraita five-verse section'])


edge('baraita.rav.objection','27b:15',ix['27b:15']['text'],repeatq,rv,'objection');edge('baraita.shmuel.objection','27b:15',ix['27b:15']['text'],splitq,sh,'objection')


room=c('baraita.room','27b:15','שאני התם','That baraita case differs because there is room to read further.',conditions=['other sections available in the baraita case'],status='Anonymous local distinction; does not retract Rav or Shmuel in restricted Creation reading');extra(room,'28a:1','דאית ליה רווחא:')


for k,z in [('repeat',repeatq),('split',splitq)]:edge('room.answer.'+k,'28a:1',ix['28a:1']['text'],room,z,'answer')


edge('room.distinction','28a:1',ix['28a:1']['text'],room,nextone,'distinction')


lemma('oral.lemma','28a:2',"פרשה גדולה קורין אותה בשנים בשחרית ובמוסף ובמנחה קורין על פיהן כו':")


oq=q('oral.syntax.q','28a:2','איבעיא להו היכי קאמר','How should the Mishnah schedule be parsed?')


o1=c('oral.option.one','28a:2','בשחרית ובמוסף קורין אותה בספר ובמנחה קורין אותה על פה כקורין את שמע','First proposed parsing: Shacharit and Musaf from a scroll; Mincha orally like Shema.',mode='hypothetical',conditions=['first parsing of Mishnah'],composition='composite',status='First alternative supported by following baraita')


o2=c('oral.option.two','28a:2','או דלמא הכי קתני בשחרית קורין אותה בספר ובמוסף ובמנחה קורין אותה על פה כקורין את שמע','Second proposed parsing: Shacharit from a scroll; Musaf and Mincha orally like Shema.',mode='hypothetical',conditions=['second parsing of Mishnah'],composition='composite',status='Second alternative not selected by following proof; preserve proposed stage')


for k,z in [('one',o1),('two',o2)]:edge('oral.option.edge.'+k,'28a:2',ix['28a:2']['text'],z,oq,'answer')


scroll=c('oral.baraita.scroll','28a:3','בשחרית ובמוסף נכנסין לבית הכנסת וקורין כדרך שקורין כל השנה','At Shacharit and Musaf they enter the synagogue and read as throughout the year.',voice='anonymous baraita',conditions=['Shacharit and Musaf maamad reading'],status='Proof for first parsing')


individual=c('oral.baraita.individual','28a:3','ובמנחה יחיד קורא אותה על פה','The initial baraita formulation says an individual reads it orally at Mincha.',voice='anonymous baraita',conditions=['Mincha'],status='Initial wording challenged and corrected by Rabbi Yosi')


yq=q('yosi.oral.q','28a:3',"אמר ר' יוסי וכי יחיד יכול לקרות דברי תורה על פה בצבור",'Can an individual read Torah orally before the congregation?','Rabbi Yosi',conditions=['individual public oral reading'])


allread=c('yosi.all.read','28a:3','אלא כולן נכנסין וקורין אותה על פה כקורין את שמע','Instead, all enter and read it orally like Shema.','Rabbi Yosi',conditions=['Mincha maamad reading'],status='Explicit replacement of individual-reader wording')


edge('oral.proof','28a:3',ix['28a:3']['text'],scroll,o1,'support');edge('oral.answer','28a:3',ix['28a:3']['text'],scroll,oq,'answer');edge('yosi.objection','28a:3',ix['28a:3']['text'],yq,individual,'objection');edge('yosi.answer','28a:3',ix['28a:3']['text'],allread,yq,'answer');edge('yosi.correction','28a:3',ix['28a:3']['text'],allread,individual,'correction')


lemma('hallel.lemma','28a:4',"כל יום שיש בו הלל אין בו מעמד כו':")


hq=q('hallel.difference.q','28a:4','מה הפרש בין זה לזה','What is the difference between these cases?',conditions=['Hallel/maamad lemma'],status='partial')


hc=c('hallel.difference','28a:4','הללו דברי תורה והללו דברי סופרים','The answer distinguishes Torah matters from scribal matters; the bare demonstratives do not explicitly name their referents.',conditions=['local comparison introduced by Hallel/maamad lemma'],composition='composite',unc=['Referents of הללו/הללו left unresolved in this source-only annotation; no external commentary imported or ungrounded named allocation.'])


edge('hallel.answer','28a:4',ix['28a:4']['text'],hc,hq,'answer')


lemma('wood.lemma','28a:5',"זמן עצי כהנים והעם כו'")


wq=q('wood.time.q','28a:5','ת"ר למה הוצרכו לומר זמן עצי כהנים והעם','Why was it necessary to specify the priests and people wood times?',conditions=['wood offering calendar'])


lack=c('wood.absent','28a:5','אמרו כשעלו בני הגולה לא מצאו עצים בלשכה','When the returning exiles arrived they found no wood in the chamber.',voice='anonymous baraita',position=False)


vol=c('wood.volunteers','28a:5','ועמדו אלו והתנדבו משלהם','These families arose and volunteered wood of their own.',voice='anonymous baraita',position=False)


priv=c('wood.privilege','28a:6','וכך התנו נביאים שביניהן שאפי\' לשכה מלאה עצים יהיו אלו מתנדבין משלהן','The prophets stipulated that these donors may bring their own even if the chamber is full of wood.',who='Prophets among the returnees',voice='anonymous baraita reporting prophets',role='collective',conditions=['designated donor families','even when wood chamber full'],status='Reported prophetic stipulation')


wv=scripture('wood.verse','28a:6',"(נחמיה י, לה) והגורלות הפלנו על קרבן העצים הכהנים הלוים והעם להביא לבית אלהינו לבית אבותינו לעתים מזומנים שנה בשנה לבער על מזבח ה' אלהינו ככתוב בתורה:",'Nehemiah10:35 describes allotted wood offerings by priests, Levites and people at fixed annual family times for the altar.')


edge('wood.verse.support','28a:6',ix['28a:6']['text'],wv,priv);edge('wood.answer','28a:6',ix['28a:6']['text'],priv,wq,'answer');edge('wood.context.answer','28a:5',ix['28a:5']['text'],vol,wq,'answer')


lemma('families.lemma','28a:7',"ועמהם כהנים ולוים וכל מי כו':")


fq=q('families.names.q','28a:7','תנו רבנן מה היו בני גונבי עלי ובני קוצעי קציעות','Who were the descendants named Gonvei Eli and Kotzei Ketziot?')


banwood=c('decree.wood','28a:8','שלא יביאו עצים למערכה','The kingdom forbade Israel to bring wood for the altar.',voice='anonymous baraita narrator',position=False);extra(banwood,'28a:8','אמרו פעם אחת גזרה המלכות גזירה על ישראל')


banfruit=c('decree.fruit','28a:8','ושלא יביאו בכורים לירושלים','The kingdom forbade bringing first fruits to Jerusalem.',voice='anonymous baraita narrator',position=False);extra(banfruit,'28a:8','אמרו פעם אחת גזרה המלכות גזירה על ישראל')


guards=c('decree.guards','28a:8','והושיבו פרוזדאות על הדרכים','The kingdom stationed guards on the roads.',voice='anonymous baraita narrator',position=False)


jer=c('jeroboam','28a:8','כדרך שהושיב ירבעם בן נבט שלא יעלו ישראל לרגל','The account compares those guards with Jeroboam son of Nebat preventing Israel pilgrimage.',voice='anonymous baraita narrator',position=False)


edge('guards.analogy','28a:8',ix['28a:8']['text'],jer,guards,'analogy')


actionq=q('righteous.action.q','28a:9','מה עשו כשרין (שבאותו הדור ויראי חטא)','What did the righteous and sin-fearing of that generation do?')


conceal=c('fruit.concealed','28a:9','הביאו סלי בכורים וחיפום בקציעות','They brought baskets of first fruits and covered them with dried figs.',voice='anonymous baraita narrator',position=False)


pestle=c('fruit.pestles','28a:9','ונטלום ועלי על כתפיהן','They carried them with pestles on their shoulders.',voice='anonymous baraita narrator',position=False)


guardq=q('guards.destination.q','28a:9','וכיון שהגיעו אצל פרוזדאות אמרו להם להיכן אתם הולכין','The guards asked where they were going.','Road guards',conditions=['reaching the road guards'])


cover=c('fruit.cover.story','28a:9','אומרין להם לעשות שני עיגולי דבילה במכתשת שלפנינו ובעלי שעל כתפינו','They told the guards they were going to make two cakes of figs using the mortar ahead and their pestles.',who='Righteous travelers',conditions=['answer to guards'],mode='asserted',status='Narrated cover story; not narrator assertion of actual destination',composition='composite',position=False)


deliver=c('fruit.delivered','28a:9','כיון שעברו מהן עיטרום בסלים והביאום לירושלים','After passing them they adorned them in baskets and brought them to Jerusalem.',voice='anonymous baraita narrator',conditions=['after passing guards'],position=False)


edge('action.answer','28a:9',ix['28a:9']['text'],conceal,actionq,'answer');edge('guards.answer','28a:9',ix['28a:9']['text'],cover,guardq,'answer');edge('families.answer','28a:9',ix['28a:9']['text'],deliver,fq,'answer')


# Fully read continuation28a10-12; record relevant context and keep zero extra coverage.


ident=c('context.salmay','28a:10','תנא הן הן בני סלמאי הנתופתי','A tanna identifies these with the descendants of Salmai the Netophathite.',voice='anonymous tanna',conditions=['preceding families narrative'],unc=['The source joins identifications without explaining all genealogical details.'])


lad=c('context.ladders','28a:11','הביאו גזיריהן ועשו סולמות והניחו על כתפיהם','The sin-fearing made ladders of their logs and carried them on their shoulders.',voice='anonymous baraita narrator',position=False)


ld=c('context.wood.delivered','28a:11','כיון שעברו מהן פירקום והביאום והעלום לירושלים','After passing the guards they dismantled the ladders and brought the wood to Jerusalem.',voice='anonymous baraita narrator',position=False)


pr=scripture('context.praise','28a:12','(משלי י, ז) זכר צדיק לברכה','Proverbs10:7 praises the memory of the righteous.')


curse=scripture('context.condemnation','28a:12','ושם רשעים ירקב:','The same verse says the name of the wicked rots.')


edge('context.praise.applied','28a:12',ix['28a:12']['text'],pr,ld,'quotation');edge('context.condemnation.applied','28a:12',ix['28a:12']['text'],curse,jer,'quotation')


core=[d['ref'].removeprefix('Taanit ') for d in AUTH['core_coordinates']]


groups=[('abraham',['27b:5'],'open_left','Conclusion of Abraham dialogue; incoming27b3-4'),('fast',['27b:'+str(n) for n in range(6,10)],'closed','Maamad prayer/fast schedule and Sunday reasons'),('division',['27b:'+str(n) for n in range(10,16)]+['28a:1'],'closed','Rav and Shmuel reading solutions, objections and room distinction'),('oral',['28a:2','28a:3'],'closed','Mishnah parsing and Yosi oral-reading correction'),('hallel',['28a:4'],'closed','Hallel and maamad difference with unresolved demonstratives'),('wood',['28a:5','28a:6'],'closed','Wood donor calendar and prophetic stipulation'),('families',['28a:7','28a:8','28a:9'],'open_right','Family names and evasion narrative continuing28a10-12')]


for k,refs,boundary,title in groups:


 z=add('structure.'+k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference');row(z)['evidence']=[ev(t) for t in refs]


 if boundary!='closed':P['open_tails'].append(z)


edge('structure.incoming','27b:5',ix['27b:5']['text'],'ta.det062.structure.creation','ta.det063.structure.abraham','continuation')


ct=add('structure.context.families','structure','28a:10',dict(title='Context continuation of evasion and praise narrative',primary=False,boundary='open_left',legacy_ids=[]),origin='editorial_inference');row(ct)['evidence']=[ev('28a:'+str(n)) for n in range(10,13)];P['open_tails'].append(ct)


edge('structure.outgoing','28a:10',ix['28a:10']['text'],'ta.det063.structure.families',ct,'continuation')


notes={


'27b:5':'Raw-source reread confirms prior062 context question, divine order, conditional reading equivalence and pardon plus answer edges. Reuse exact rows; new primary partition and incoming edge, no duplicate doctrine.',


'27b:6':'Watch prayer and maamad fasting distinct groups; Monday seafarers, Tuesday desert travelers, four-day schedule; Wednesday/Thursday content continues next segment.',


'27b:7':'Wednesday illness/children, Thursday pregnancy and nursing outcomes separated. Friday honor reason and Sabbath a-fortiori inference retained.',


'27b:8':'Sunday question answered by Yohanan and Shmuel bar Nahmani, distinct from Shmuel. Christians reason kept literal without extra mechanism; creation referent marked contextual.',


'27b:9':'Resh Lakish third Sunday answer and independent extra-soul report, Friday gift/end-Shabbat removal, scriptural wordplay all retained. No final rejection of the three Sunday reasons.',


'27b:10':'Mishnah lemma, two/one allocation, three/five verse counts, minimum-three rule and arithmetic question. No conflation of scripture count with actual reader allotment.',


'27b:11':'Rav repeat versus Shmuel divide explicitly named. Rav why-question and Moses-division prohibition explained anonymously for him; holder distinct from textual voice.',


'27b:12':'Permission challenge, Hanina Qara report of Hanina the Great schoolchildren exception, necessity question/answer and analogy. Shmuel response is Gemara presentation, not independent blanket permission.',


'27b:13':'Shmuel why-not-repeat question answered separately for entrants and leavers. Text does not spell out their mistaken calculations, so no extra causal content.',


'27b:14':'Baraita six/five allocation, printed bracketed wording, next-section one versus anonymous others three, and no-start-under-three reason; objection develops next segment.',


'27b:15':'Both solution-specific objections and beginning of anonymous distinction; actual answer predicate crosses to28a1. No outcome reversing Rav or Shmuel.',


'28a:1':'Room-to-continue predicate completes27b15 distinction; shared claim/utterance/attribution/position evidence spans both segments. Only final answer fragment here.',


'28a:2':'Explicit parsing question and two composite schedules retained as hypotheses; subsequent baraita supports scroll at Shacharit/Musaf, not the second parsing.',


'28a:3':'Baraita scroll schedule resolves prior parsing; individual oral Mincha formulation challenged by Yosi, replaced by all reading orally like Shema. No permanent accepted individual permission.',


'28a:4':'Lemma, explicit difference question and Torah/scribal answer retained. Demonstrative referents unresolved in base text; do not import Rashi as literal Gemara or invent named alternatives.',


'28a:5':'Calendar lemma/question, returnees lack of wood and volunteer action; answer completed by next-segment privilege. Narrative actions retained without invented debate.',


'28a:6':'Prophetic privilege conditional even on chamber full; Nehemiah verse evidence and answer to prior question. Donor families distinguished from prophets as stipulators.',


'28a:7':'Mishnah lemma and baraita naming question; no new asserted identity until narrative answer/28a10.',


'28a:8':'Royal wood and first-fruit prohibitions, road guards and explicit Jeroboam analogy. Historical actors not sages or valid halakhic position holders.',


'28a:9':'Rhetorical action question, concealment/pestles, guards destination question and travelers cover story, successful Jerusalem delivery.28a10-12 read fully for linked Salmai identity, ladder episode and praise/condemnation; context no core credit.'}


zero={('28a:5','positions'):'Returnee wood shortage and volunteer actions are narrative; the calendar question is interrogative. Prophetic stipulation is asserted at28a6, not here.',('27b:6','questions'):'Baraita schedule and purposes, no interrogative.',('27b:6','edges'):'Schedule/list is not argumentative causation; no source-supported directed inference between the listed fast purposes.',('27b:7','questions'):'Purpose clauses and a-fortiori inference are statements, not questions.',('27b:9','questions'):'Third reason and supporting soul teaching; Sunday question is at27b8.',('27b:14','questions'):'Cited objection consists of declarative baraita rules; interrogatives arise27b15.',('28a:1','questions'):'Final predicate of answer, no independent question.',('28a:6','questions'):'Stipulation and proof verse, question occurred28a5.',('28a:7','claims'):'Only lemma and naming question; no affirmative identity given here.',('28a:7','positions'):'Naming question and lemma do not assert a holder position.',('28a:7','edges'):'Question begins discussion; answer supplied later, with its evidence there.',('28a:8','questions'):'Narrated decree and explicit analogy; no interrogative.',('28a:8','positions'):'Historical prohibitions are royal actions, not endorsed halakhic positions.',('28a:9','positions'):'Narrative actions and cover-story reply are retained without doctrinal position inference.'}



allactive=list(active.values())+P['records']



for ref in core:



 sid=ix[ref]['id']



 for layer in r.LAYERS:



  ids=[x['id'] for x in allactive if x['layer']==layer and any(e['segment_id']==sid for e in x['evidence'])]



  if layer=='reconciliation':rationale='Actual source-based omission reread: '+notes[ref]+' All seven record layers checked; pinned schema has no reconciliation record type. Completed pass preserves uncertainty, not adjudication.'



  elif not ids:



   assert (ref,layer) in zero,(ref,layer)



   rationale='Completed zero-result '+layer+' pass: '+zero[ref,layer]+' Omission check: '+notes[ref]



  else:



   lens={'structure':'Full raw-character primary partition, including punctuation, with semantic grouping and cross-boundary continuation.','utterances':'Checked source speech, narrative, quoted material and anonymous discussion independently of claim holders.','claims':'Checked positive/negative propositions, hypothetical/rejected stages, conditions and composite claims.','attributions':'Checked speaker, holder, reporter, quoted authority, anonymous voice and alternate identities.','questions':'Only actual interrogatives and rhetorical questions retained; no inferred answer-choice questions.','positions':'Checked claim holder and local standing, keeping narrative and intermediate dialectical stages separate.','edges':'Checked direction, typed endpoints and evidence-supported argument/continuation; no proximity inference.'}



   rationale=lens[layer]+' Source-based omission check: '+notes[ref]



   if any(i in active for i in ids):rationale+=' Exact active-base context records reused; no duplicate textual occurrence or new review credit.'



  P['coverage'].append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))



assert len(P['coverage'])==160



state=r.validate_apply(base,P,ss,j)



state['proposals']=base['proposals']+[r.sha(r.encoded(P))]



report=r.report(state,ss)



assert set(report['completed_by_layer'].values())=={801}



assert set(report['next_unprocessed_by_layer'].values())=={'Taanit 28a:10'}



assert {(x['segment_id'],x['layer']) for x in P['coverage']}=={(x['id'],l) for x in AUTH['core_coordinates'] for l in r.LAYERS}



assert len({x['id'] for x in P['records']})==len(P['records'])



A={x['id']:x for x in state['records'] if x['release_state']=='valid'}



# Native validation already checks every accepted graph and quote. Extra scope checking is explicitly scoped.



def deps(x):



 d=list(x['links']);c=x['content']



 if x['layer']=='attributions':d.append(c['scope'])



 if x['layer']=='positions':d += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])



 if x['layer']=='edges':d += [c['source_id'],c['target_id']]



 return set(d)



seedids={x['id'] for x in P['records']}|{i for cv in P['coverage'] for i in cv['record_ids']}



closure=set(seedids);pending=list(seedids)



while pending:



 x=A[pending.pop()]



 for dep in deps(x):



  assert dep in A,(x['id'],dep)



  assert dep in x['links'],('typed dependency absent from links',x['id'],dep)



  if dep not in closure:closure.add(dep);pending.append(dep)



for x in P['records']:



 if x['layer']=='attributions':assert A[x['content']['scope']]['layer'] in ['claims','utterances','questions','positions']



for cv in P['coverage']:



 if cv['layer']!='reconciliation':assert set(cv['record_ids'])=={x['id'] for x in A.values() if x['layer']==cv['layer'] and any(e['segment_id']==cv['segment_id'] for e in x['evidence'])}



assert all(r.encoded(A[k])==r.encoded(v) for k,v in active.items())



legacy_scope_failures=[dict(id=x['id'],scope=x['content']['scope'],scope_in_active=x['content']['scope'] in A,scope_in_links=x['content']['scope'] in x['links']) for x in active.values() if x['layer']=='attributions' and (x['content']['scope'] not in A or x['content']['scope'] not in x['links'])]



reused=sorted(seedids & set(active))



receipt=dict(status='PASS_NATIVE_FULL64_REPLAY_AND_DETACHED_APPLY_SCOPED_SUPPLEMENT',base_snapshot_sha256=BASE,accepted_proposals_replayed=64,raw_history_replay='PASS',proposal_sha256=r.sha(r.encoded(P)),candidate_sha256=r.sha(r.encoded(state)),new_records=len(P['records']),completed_each_pass=801,next_unprocessed='Taanit 28a:10',new_core_segments=20,core_cells=160,context_coverage=0,scoped_dependency_count=len(closure),scoped_dependency_ids=sorted(closure),scoped_typed_dependency_check='PASS',whole_history_attribution_scope='NOT_CLEAN; inherited defects enumerated, not repaired by TA062',inherited_scope_failures=legacy_scope_failures,reused_active_records=[dict(id=i,record_sha256=r.sha(r.encoded(active[i])),base_snapshot_sha256=BASE) for i in reused],checks=['64raw accepted proposal hashes and exact base replay','pinned source/schema/protocol/production/authority hashes','native full graph plus candidate','new and core-evidenced reused typed transitive closure','exact quote codepoint offsets','160typed cells and reverse core coverage','primary partition of every core character','all prior active rows unchanged','open tails exactly active nonclosed structures'],ml_eligible=False,admission=False,independent_review='pending')



assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE



assert r.read(JOB/'OWNER.json')==AUTH['owner']



outputs={'proposal.json':r.encoded(P),'detached_snapshot.json':r.encoded(state),'VALIDATION.json':r.encoded(receipt)}



if '--verify-only' in sys.argv:



 for name,data in outputs.items():assert (OUT/name).read_bytes()==data,name



 freeze=r.read(OUT/'FREEZE.json');assert freeze['author_sha256']==r.sha(Path(__file__).read_bytes())



 for name,data in outputs.items():assert freeze['artifacts'][name]==r.sha(data)



 print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',proposal_sha256=receipt['proposal_sha256'],candidate_sha256=receipt['candidate_sha256'],core_cells=160,new_records=len(P['records']),scoped_dependency_count=len(closure),legacy_scope_failures=len(legacy_scope_failures),canonical_unchanged=True)))



else:



 from datetime import datetime,timezone



 for name,data in outputs.items():r.immutable(OUT/name,data)



 freeze=dict(status='INDEPENDENT_PRODUCER_FROZEN_DETACHED_ONLY',frozen_at_utc=datetime.now(timezone.utc).isoformat(),actual_start_utc='2026-12-06T18:47:52+00:00',author_sha256=r.sha(Path(__file__).read_bytes()),authorization_sha256=r.sha((OUT/'AUTHORIZATION_063.json').read_bytes()),base_snapshot_sha256=BASE,artifacts={name:r.sha(data) for name,data in outputs.items()},core_refs=core,core_cells=160,new_core_count=20,projected_completed_each_pass=801,canonical_completed_each_pass=781,context_coverage=0,context_fully_examined=['Taanit26a:6–13','Taanit27b:3–4','Taanit28a:10–12'],context_incidental='Displayed27a1–12,27b1–2,28a13–18,28b1–16. No eight-layer complete pass outside core. Context-only28a10–12 records are selective continuation records.',source_exposure='Pinned original source. AGENT_HANDOFF, assignment, contract, protocol, schema, neutral job, authority, native runner,062engineering script and inherited history,449correction/457/463/466 qualification bindings, exact accepted core-evidenced rows. No063reader or comparator outputs accessed.',boundary_note='Incoming062creation edge to063abraham primary; retain old context structure unchanged. Outgoing family narrative to context28a10–12.27b15–28a1 answer shares evidence; all prior open tails preserved. No wider core or tractate claim.',inherited_qualifications='See INHERITED_QUALIFICATIONS.json. Preserve TA105/Rashi, original449copiedBBqualification invalidation/additive correction,433/439/444,457/463G01–G05/U01–U03 and composite26b15, four inherited attribution scope defects, prior errors/failures. No whole-history scope or semantic PASS.',independent_review='pending',ml_eligible=False,admission=False,canonical_unchanged=True)



 r.immutable(OUT/'FREEZE.json',r.encoded(freeze))



 print(json.dumps(dict(status='FROZEN',new_records=len(P['records']),proposal_sha256=receipt['proposal_sha256'],candidate_sha256=receipt['candidate_sha256'],freeze_sha256=r.sha((OUT/'FREEZE.json').read_bytes()))))



