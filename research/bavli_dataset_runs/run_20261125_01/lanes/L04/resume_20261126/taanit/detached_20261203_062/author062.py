"""Detached exact-scope authoring; never submits, locks or writes canonical job."""

from pathlib import Path

import sys,json,copy

ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')

sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))

import runner as r

OUT=Path(__file__).resolve().parent

JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')

AUTH=r.read(OUT/'AUTHORIZATION_037.json')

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
assert len(base['proposals'])==63
assert r.sha((OUT/'AUTHORIZATION_037.json').read_bytes())=='39a600873cd4ad00930c5062117c52e4e1a949726d6cdc68cd18e7ec771a9424'

assert set(r.report(base,ss)['completed_by_layer'].values())=={761}

# Replay raw accepted bytes, not recanonicalized inputs; no canonical lock or write.

history=r.empty()

for h in base['proposals']:

 raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h

 previous=history['proposals'];history=r.validate_apply(history,json.loads(raw),ss,j);history['proposals']=previous+[h]

assert r.encoded(history)==r.encoded(base)

P={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}

P.update(owner=AUTH['owner']['owner'],epoch=3,execution=dict(route='interactive_agent',agent_id='/root/ta062_writer',model_id=None),records=[],coverage=[],open_tails=list(base['open_tails']))

active={x['id']:x for x in base['records'] if x['release_state']=='valid'}

def ev(ref,text=None):

 s=ix[ref];text=s['text'] if text is None else text

 assert s['text'].count(text)==1,(ref,text)

 a=s['text'].index(text);return dict(segment_id=s['id'],start_char=a,end_char=a+len(text),quote=text)

def add(key,layer,ref,content,text=None,links=(),unc=(),origin='source_paraphrase'):

 ident='ta.det062.'+key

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

# Independently authored TA062 semantics. Existing core-evidenced context reused below.
# Distinctions at26b14 already have exact accepted claims, utterances, anonymous attributions,
# positions and qualified named-status targets. Add pairwise source-supported distinctions.
for k,a,b in [('halakha.custom','halakha','custom'),('custom.practiced','custom','practiced')]:
 edge('status.'+k,'26b:14',ix['26b:14']['text'],'ta.det060.context.ruling.'+a,'ta.det060.context.ruling.'+b,'distinction')
# Preserve inherited composite ruling; explicitly isolate the two textual voices without duplicating claims.
u=add('ruling.anonymous.u','utterances','26b:15',dict(textual_voice='anonymous Gemara',discourse_role='local conclusion',composition='atomic'),'והלכה כרבי יוסי',['ta.det058.context.local.ruling'])
attr('ruling.anonymous.a','26b:15',u,None,'והלכה כרבי יוסי')
u=add('ruling.nachman.u','utterances','26b:15',dict(textual_voice='Rav Nachman',discourse_role='named ruling',composition='atomic'),'ורב נחמן אמר הלכה כרבי יוסי',['ta.det058.context.local.ruling'])
attr('ruling.nachman.a','26b:15',u,'Rav Nachman','ורב נחמן אמר הלכה כרבי יוסי')
pq=q('mincha.practice.q','26b:15','והאידנא מ"ט פרשי כהני ידייהו במנחתא דתעניתא','Why do priests now bless at fast-day Mincha despite the Yosi ruling?',conditions=['current fast-day Mincha practice'])
edge('mincha.practice.answer','26b:15','כיון דבסמוך לשקיעת החמה קא פרשי כתפלת נעילה דמיא','ta.det058.context.late.mincha',pq,'answer')
# Common premise and two analogical derivations; later asmakhta classification limits both.
drunk=c('drunk.common','26b:16','דכולי עלמא מיהת שכור אסור בנשיאת כפים','All sides agree that a drunk person may not perform priestly blessing.',conditions=['drunkenness','priestly blessing'],voice='anonymous Gemara',unc=['Common premise is scoped to the just-discussed parties, not a corpus-wide universal consensus.'])
dq=q('drunk.basis.q','26b:16','מנהני מילי','What is the source for the drunkenness restriction?',conditions=['shared priestly-blessing prohibition'])
nq=q('nazir.adjacency.q','26b:16','למה נסמכה פרשת כהן מברך לפרשת נזיר','Why is the priestly-blessing passage adjacent to the Nazirite passage?','Bar Qappara')
na=c('nazir.wine','26b:16','לומר מה נזיר אסור ביין אף כהן מברך אסור ביין','As a Nazirite is forbidden wine, so a priest giving the blessing is forbidden wine.','Bar Qappara',conditions=['priest performing blessing'],status='Analogy later classified as rabbinic asmakhta at27a2')
for z in [nq,na]:
 row(z+'.a')['content'].update(role='quoted_authority',surface='בר קפרא',transmission_chain=['Rabbi Yehoshua ben Levi','Bar Qappara'])
 extra(z,'26b:16','אמר רבי יהושע בן לוי משום בר קפרא')
 attr(z.split('ta.det062.')[1]+'.transmitter','26b:16',z,'Rabbi Yehoshua ben Levi','אמר רבי יהושע בן לוי משום בר קפרא','transmitter',['Rabbi Yehoshua ben Levi','Bar Qappara'],surface='רבי יהושע בן לוי')
edge('nazir.answer','26b:16','לומר מה נזיר אסור ביין אף כהן מברך אסור ביין',na,nq,'answer');edge('drunk.answer','26b:16',ix['26b:16']['text'],na,dq,'answer');edge('drunk.analogy','26b:16',ix['26b:16']['text'],na,drunk,'analogy')
gq=q('grapeseed.objection','26b:17','אי מה נזיר אסור בחרצן אף כהן מברך אסור בחרצן','Would the Nazirite analogy also prohibit a grape seed to a priest giving the blessing?',status='partial')
row(gq+'.a')['content'].update(surface='אבוה דרבי זירא ואמרי לה אושעיא בר זבדא',role='speaker',candidates=['Father of Rabbi Zeira','Oshaya bar Zavda'])
row(gq+'.u')['content']['textual_voice']='Father of Rabbi Zeira, alternatively Oshaya bar Zavda'
for z in [gq,gq+'.u',gq+'.a']:row(z)['uncertainty'].append('Explicit alternative attribution ואמרי לה: do not select one named speaker or merge both into joint authorship.')
extra(gq,'26b:17','מתקיף לה אבוה דרבי זירא ואמרי לה אושעיא בר זבדא')
edge('grapeseed.challenges','26b:17',ix['26b:17']['text'],gq,na,'objection')
svc=scripture('service.verse','26b:17','לשרתו ולברך בשמו','Scripture juxtaposes serving Him and blessing in His name.')
seed=c('grapeseed.allowed','26b:17','מה משרת מותר בחרצן אף כהן מברך מותר בחרצן','Yitzhak derives from the serving priest that the blessing priest is permitted a grape seed.','Rabbi Yitzhak',conditions=['grape seed, not intoxication'],status='Lenient analogy later classified as asmakhta')
extra(seed,'26b:17','א"ר יצחק אמר קרא')
edge('service.support','26b:17',ix['26b:17']['text'],svc,seed);edge('grapeseed.answer','26b:17',ix['26b:17']['text'],seed,gq,'answer')
bq=q('blemish.objection','27a:1','אי מה משרת בעל מום לא אף כהן מברך בעל מום לא','Would the service analogy also disqualify a blemished priest from blessing?',conditions=['proposed extrapolation from service'])
bc=c('blemish.nazir','27a:1','הא איתקש לנזיר','The answer invokes the Nazirite analogy to resist extending the service disqualification to a blemished blessing priest.',conditions=['blemish objection'],status='Local analogical answer; not unrestricted permission for every visible blemish or every context',unc=['The passage does not specify every type of blemish or other laws of priestly blessing.'])
edge('blemish.challenges','27a:1',ix['27a:1']['text'],bq,seed,'objection');edge('blemish.answer','27a:1',ix['27a:1']['text'],bc,bq,'answer')
lq=q('leniency.q','27a:2','ומאי חזית דמקשת לקולא אקיש לחומרא','Why choose lenient analogies rather than stringent ones?',conditions=['two selective analogies'])
asm=c('asmakhta','27a:2','אסמכתא נינהו מדרבנן ולקולא','The textual comparisons are supports for rabbinic rules, and are applied leniently.',conditions=['these priestly-blessing comparisons'],composition='composite',status='Anonymous local resolution; earlier derivations retain this limitation')
edge('leniency.challenge','27a:2',ix['27a:2']['text'],lq,bc,'objection');edge('leniency.answer','27a:2',ix['27a:2']['text'],asm,lq,'answer')
for k,z in [('wine',na),('seed',seed),('blemish',bc)]:edge('asmakhta.'+k,'27a:2',ix['27a:2']['text'],asm,z,'qualification')
# Maamad institution: duplicated Mishnah quotation is a new textual occurrence, not a new historical event.
lemma=add('maamad.lemma','utterances','27a:3',dict(textual_voice='quoted Mishnah',discourse_role='lemma',composition='composite'),"אלו הן מעמדות לפי שנאמר צו את בני ישראל כו':")
attr('maamad.lemma.a','27a:3',lemma,None,"אלו הן מעמדות לפי שנאמר צו את בני ישראל כו':")
mq=q('maamad.wording.q','27a:3','מאי קאמר','What does the Mishnah formulation mean?')
mc=c('maamad.reconstruction','27a:3','ה"ק אלו הן מעמדות ומה טעם תיקנו מעמדות לפי שנאמר','The text is read as introducing maamadot and asking why they were instituted, with the offering verse as its ground.',composition='composite',status='Anonymous explicit reconstruction of Mishnah wording')
mwhy=q('maamad.why.q','27a:3','ומה טעם תיקנו מעמדות','Why were maamadot instituted?',conditions=['question within reconstructed Mishnah'])
mv=scripture('maamad.verse','27a:3','(במדבר כח, ב) צו את בני ישראל ואמרת אליהם את קרבני לחמי לאשי','Numbers28:2 commands Israel concerning the divine offering.')
edge('maamad.wording.answer','27a:3',ix['27a:3']['text'],mc,mq,'answer');edge('maamad.verse.ground','27a:3',ix['27a:3']['text'],mv,mc)
stand=q('offering.presence.q','27a:4','והיאך קרבנו של אדם קרב והוא אינו עומד על גביו','How can a person’s offering be brought when that person is not standing over it?',conditions=['premise for public representation'])
inst=c('watches.institution','27a:4','התקינו נביאים הראשונים עשרים וארבעה משמרות','The early prophets instituted twenty-four watches.',voice='quoted Mishnah narrative',position=False)
ma=c('maamad.members','27a:4',"על כל משמר ומשמר היה מעמד בירושלים של כהני' ושל לוים ושל ישראלים",'Each watch had a Jerusalem maamad of priests, Levites and Israelites.',conditions=['each watch'],voice='quoted Mishnah',composition='composite')
asc=c('watch.ascent','27a:4','הגיע זמן משמר לעלות כהנים ולוים עולין לירושלים','When its watch’s turn arrived, priests and Levites ascended to Jerusalem.',conditions=['arrival of watch turn'],voice='quoted Mishnah narrative',position=False)
edge('institution.answer','27a:4',ix['27a:4']['text'],inst,stand,'answer');edge('institution.reason','27a:4',ix['27a:4']['text'],inst,mwhy,'answer')
# Numerical wording is challenged, then corrected; do not accept36 distinct watches.
raw=c('watches.baraita.raw','27a:5','ת"ר עשרים וארבעה משמרות בארץ ישראל ושתים עשרה ביריחו','The baraita initially states24 watches in the Land and12 in Jericho.',voice='cited baraita',mode='challenged',status='Initial wording is immediately corrected; not a final count of36',composition='composite')
wq=q('watches.count.q','27a:5','שתים עשרה ביריחו נפישן להו טובא','Would twelve additional watches in Jericho make the total too large?')
wc=c('watches.jericho.subset','27a:5','אלא שתים עשרה מהן ביריחו','Twelve of the24 watches are in Jericho.',voice='anonymous correction',status='Corrected subset reading, not additional twelve')
wa=c('watches.ascent.halves','27a:5','הגיע זמן המשמר לעלות חצי המשמר היה עולה מארץ ישראל לירושלים וחצי המשמר היה עולה מיריחו','At the watch’s time half ascends from the Land to Jerusalem and half from Jericho.',conditions=['watch’s appointed ascent'],voice='cited baraita narrative',position=False,composition='composite')
wp=c('watches.provisions','27a:5','כדי שיספקו מים ומזון לאחיהם שבירושלים','The arrangement supplies water and food to their brothers in Jerusalem.',conditions=['watch ascent arrangement'],voice='cited baraita')
edge('watches.count.objection','27a:5',ix['27a:5']['text'],wq,raw,'objection');edge('watches.count.answer','27a:5',ix['27a:5']['text'],wc,wq,'answer');edge('watches.count.correction','27a:5',ix['27a:5']['text'],wc,raw,'correction');edge('watches.purpose','27a:5',ix['27a:5']['text'],wp,wa)
# Transmission and opposed enumerations are explicit. Anonymous mar-savar explanations remain unnamed.
sh=c('obstruction.shmuel','27a:6','כהנים ולוים וישראלים מעכבין את הקרבן','Shmuel says priests, Levites and Israelites are indispensable to the offering.','Shmuel',conditions=['offering validity/indispensability'],composition='composite')
extra(sh,'27a:6','אמר רב יהודה אמר שמואל');row(sh+'.a')['content'].update(role='quoted_authority',surface='שמואל',transmission_chain=['Rav Yehuda','Shmuel'])
attr('obstruction.transmitter','27a:6',sh,'Rav Yehuda','אמר רב יהודה אמר שמואל','transmitter',['Rav Yehuda','Shmuel'],surface='רב יהודה')
rs=c('obstruction.shimon','27a:6','ר"ש בן אלעזר כהנים ולוים וכלי שיר מעכבין את הקרבן','The baraita has Rabbi Shimon ben Elazar list priests, Levites and musical instruments as indispensable.','Rabbi Shimon ben Elazar',voice='baraita reporting Rabbi Shimon ben Elazar',role='quoted_authority',composition='composite')
oq=q('song.dispute.q','27a:6','במאי קמיפלגי','What accounts for the difference between the two indispensable-component lists?')
oral=c('song.oral','27a:6','מר סבר עיקר שירה בפה','One view holds that the essence of the song is vocal.',voice='anonymous explanation of an unnamed side',unc=['מר סבר is not explicitly named. Association with Shmuel’s list is an inference, not speaker-order identification.'])
instr=c('song.instrumental','27a:6','ומר סבר עיקר שירה בכלי','The other view holds that the essence of song is instrumental.',voice='anonymous explanation of an unnamed side',unc=['Explicit instrument list suggests the baraita side, but no named mar-savar assignment is asserted as source-explicit.'])
edge('obstruction.distinction','27a:6',ix['27a:6']['text'],rs,sh,'distinction')
for k,z in [('oral',oral),('instrumental',instr)]:edge('song.'+k+'.answer','27a:6',ix['27a:6']['text'],z,oq,'answer')
edge('song.distinction','27a:6',ix['27a:6']['text'],instr,oral,'distinction')
# Historical institution accounts; Rav report challenged, reinterpretation then tannaitic defense.
r8=c('rav.moses.eight','27a:7','משה תיקן להם לישראל שמונה משמרות ארבעה מאלעזר וד\' מאיתמר','Rav reports that Moses instituted eight watches, four from Elazar and four from Itamar.','Rav',voice='Rav reported by Rav Hama bar Gurya',composition='composite',status='Later challenged by sixteen-watch baraita; defended as following eight-watch tanna')
r16=c('rav.samuel.sixteen','27a:7','בא שמואל והעמידן על שש עשרה','In Rav’s report Samuel the prophet increased the watches to sixteen.','Rav',voice='Rav reported by Rav Hama bar Gurya',status='Stage in reported chronology, not amora Shmuel speaking')
r24=c('rav.david.twentyfour','27a:7','בא דוד והעמידן על עשרים וארבעה','In Rav’s report David increased the watches to twenty-four.','Rav',voice='Rav reported by Rav Hama bar Gurya')
for z in [r8,r16,r24]:
 extra(z,'27a:7','אמר רב חמא בר גוריא אמר רב');row(z+'.a')['content'].update(role='quoted_authority',surface='רב',transmission_chain=['Rav Hama bar Gurya','Rav'])
 attr(z.split('ta.det062.')[1]+'.reporter','27a:7',z,'Rav Hama bar Gurya','אמר רב חמא בר גוריא אמר רב','transmitter',['Rav Hama bar Gurya','Rav'],surface='רב חמא בר גוריא')
rv=scripture('david.year.verse','27a:7','(דברי הימים א כו, לא) בשנת הארבעים למלכות דוד נדרשו וימצא בהם גבורי החיל ביעזר גלעד','Chronicles26:31 is cited with the search in David’s fortieth regnal year and mighty men at Jazer Gilead.')
edge('david.verse.support','27a:7',ix['27a:7']['text'],rv,r24)
b8=c('baraita.moses.eight','27a:8','משה תיקן להם לישראל שמונה משמרות ארבעה מאלעזר וארבעה מאיתמר','The objection baraita likewise has Moses institute eight watches, four from each line.',voice='cited baraita',composition='composite')
b24=c('baraita.david.samuel','27a:8','בא דוד ושמואל והעמידן על עשרים וארבע','Its wording credits David and Samuel with increasing them to twenty-four.',voice='cited baraita',status='Surface wording challenged against the sequential chronology; subsequently interpreted')
bv=scripture('foundation.verse','27a:8','(דברי הימים א ט, כב) המה יסד דוד ושמואל הרואה באמונתם','Chronicles9:22 credits David and Samuel the seer with their foundation.')
reint=c('foundation.reinterpretation','27a:8','הכי קאמר מיסודו של דוד ושמואל הרמתי העמידום על עשרים וארבע','The answer interprets the24-watch arrangement as based on the foundation of David and Samuel of Ramah.',status='Local reconciliation of baraita wording with staged account; does not erase subsequent sixteen/eight dispute')
edge('chronology.objection','27a:8',ix['27a:8']['text'],b24,r16,'objection');edge('foundation.support','27a:8',ix['27a:8']['text'],bv,b24);edge('foundation.reconcile','27a:8',ix['27a:8']['text'],reint,b24,'qualification');edge('chronology.resolution','27a:8',ix['27a:8']['text'],reint,r16,'local_resolution')
b16=c('baraita.moses.sixteen','27a:9','משה תיקן להם לישראל שש עשרה משמרות שמונה מאלעזר ושמונה מאיתמר','Another baraita has Moses institute sixteen watches, eight from Elazar and eight from Itamar.',voice='second cited baraita',composition='composite',status='Distinct tannaitic version; not silently harmonized with eight-watch version')
growth=c('baraita.elazar.growth','27a:9','וכשרבו בני אלעזר על בני איתמר חלקום והעמידום על עשרים וארבע','When Elazar’s descendants outnumbered Itamar’s, the watches were divided to total twenty-four.',voice='second cited baraita',conditions=['Elazar’s numerical growth'],position=False)
vone=scripture('division.verse.one','27a:9','(דברי הימים א כד, ד) וימצאו בני אלעזר רבים לראשי הגברים מן בני איתמר ויחלקום לבני אלעזר ראשים לבית אבות ששה עשר ולבני איתמר לבית אבותם שמונה','Chronicles24:4 gives sixteen heads for Elazar and eight for Itamar.')
vtwo=scripture('division.verse.two','27a:9','(דברי הימים א כד, ו) בית אב אחד אחוז לאלעזר ואחוז אחוז לאיתמר','Chronicles24:6 is cited concerning one ancestral house for Elazar and אחוז אחוז for Itamar.')
edge('division.support','27a:9',ix['27a:9']['text'],vone,growth)
vq=q('second.verse.q','27a:10','מאי ואומר','Why is the second scriptural citation added?')
hyp=c('itamar.hypothesis','27a:10','וכי תימא כי היכי דנפישי בני אלעזר הכא נמי דנפישי בני איתמר שמנה מעיקרא ארבעה הוו','One might propose that Itamar also increased and its eight had originally been four.',mode='hypothetical',conditions=['attempt to preserve eight initial watches'],status='Hypothesis rejected by the second verse, not an accepted historical claim')
proof=c('itamar.verse.answer','27a:10','ת"ש בית אב אחד אחוז לאלעזר ואחוז אחוז לאיתמר','The repeated verse is invoked to block the claim that Itamar’s eight originated as four.',status='Anonymous explanation of second citation; precise numerical reading represented as local exegesis')
refute=c('hama.refutation','27a:10','תיובתא דרב חמא בר גוריא','The discussion declares a refutation of Rav Hama bar Gurya’s report.',status='Intermediate תיובתא;27a11 supplies a tannaitic defense, not an erased failure')
edge('itamar.hypothesis.targets','27a:10',ix['27a:10']['text'],hyp,b16,'objection');edge('itamar.reject','27a:10',ix['27a:10']['text'],proof,hyp,'objection');edge('second.verse.answer','27a:10',ix['27a:10']['text'],proof,vq,'answer');edge('refutation.support','27a:10',ix['27a:10']['text'],proof,refute);edge('refutation.target','27a:10',ix['27a:10']['text'],refute,r8,'objection')
defense=c('hama.defense','27a:11','אמר לך רב חמא בר גוריא תנאי היא ואנא דאמרי כי האי תנא דאמר שמונה','Rav Hama bar Gurya could answer that the issue is tannaitic and his report follows the tanna who says eight.','Rav Hama bar Gurya',voice='anonymous Gemara formulating Rav Hama bar Gurya’s reply',role='position_holder',status='Dialectical אמר לך defense, not an independently reported spoken retraction',unc=['אמר לך is represented as a reconstructed reply; it does not identify a named tanna beyond the prior eight-watch baraita.'])
attr('hama.defense.narrator','27a:11',defense+'.u',None,'אמר לך רב חמא בר גוריא')
edge('hama.defense.reply','27a:11',ix['27a:11']['text'],defense,refute,'answer');edge('hama.defense.support','27a:11',ix['27a:11']['text'],b8,defense);edge('hama.version.distinction','27a:11',ix['27a:11']['text'],b16,b8,'distinction')
# Return from exile: four groups expanded to24; persons are narrative actors, not speaking authorities.
ret=c('return.four','27a:12','ת"ר ארבעה משמרות עלו מן הגולה','Four watches returned from exile.',voice='cited baraita narrator',position=False)
for k,quote in [('yedayah','ידעיה'),('harim','[חרים]'),('pashhur','פשחור'),('immer','ואימר')]:
 c('return.'+k,'27a:12',quote,'Returned watch: '+quote.strip('[]').removeprefix('ו')+'.',voice='cited baraita narrator',position=False,conditions=['one of four returning watches'],unc=['Brackets around Harim are retained as printed source surface.'] if k=='harim' else [])
expand=c('return.expand','27b:1','וחלקום והעמידום על עשרים וארבעה','The prophets divided the returned watches and established twenty-four.',voice='cited baraita narrator',position=False)
extra(expand,'27a:12','עמדו נביאים שביניהם')
lot=c('return.lottery','27b:1','בללום ונתנום בקלפי','They mixed the lots and placed them in a ballot box.',voice='cited baraita narrator',position=False)
for k,quote,prop in [('yedayah','בא ידעיה ונטל חלקו וחלק חבריו שש','Yedayah took his own and his fellows’ shares, six in total.'),('harim','בא [חרים] ונטל חלקו וחלק חבריו שש','Harim likewise took six shares.'),('pashhur','וכן פשחור','Pashhur likewise received the six-share allocation.'),('immer','וכן אימר','Immer likewise received the six-share allocation.')]:
 z=c('lot.'+k,'27b:1',quote,prop,voice='cited baraita narrator',position=False,conditions=['allocation of24watches among4returning groups'])
 if k in ['pashhur','immer']:extra(z,'27b:1','בא ידעיה ונטל חלקו וחלק חבריו שש')
stip=c('return.stipulation','27b:2','וכן התנו נביאים שביניהם שאפי\' (יהוידיב) ראש משמרת עולה לא ידחה ידעיה ממקומו אלא ידעיה עיקר (ויהוידיב) טפל לו','The prophets stipulated that even if the head watch Yehoyadiv returns, Yedayah is not displaced: Yedayah remains principal and Yehoyadiv subordinate.',who='prophets among the returnees',role='collective',voice='baraita narrator reporting prophetic stipulation',conditions=['return of the previously senior watch'],composition='composite',unc=['Preserve parenthetical source spelling יהוידיב/ויהוידיב; no orthographic normalization changes quoted bytes.'])
# Creation reading lemma and transmitted support. Rav Asi must not be collapsed into Rav.
reading=c('creation.reading','27b:3','וישראל שבאותו משמר מתכנסין בעריהן וקורין במעשה בראשית','The Israelites of that watch assemble in their towns and read the Creation account.',voice='quoted Mishnah',conditions=['Israelites of the current watch'],composition='composite')
cq=q('creation.basis.q','27b:3','מנהני מילי','What is the basis for this maamad/Creation-reading institution?')
cosmos=c('creation.cosmos','27b:3','אלמלא מעמדות לא נתקיימו שמים וארץ','Rav Asi teaches that without maamadot heaven and earth would not endure.','Rav Asi',voice='Rav Asi reported by Rabbi Yaakov bar Aha',status='Aggadic conditional claim; not modern empirical cosmology')
extra(cosmos,'27b:3','א"ר יעקב בר אחא אמר רב אסי');row(cosmos+'.a')['content'].update(role='quoted_authority',surface='רב אסי',transmission_chain=['Rabbi Yaakov bar Aha','Rav Asi'])
attr('creation.transmitter','27b:3',cosmos,'Rabbi Yaakov bar Aha','א"ר יעקב בר אחא אמר רב אסי','transmitter',['Rabbi Yaakov bar Aha','Rav Asi'],surface='רבי יעקב בר אחא')
cv=scripture('abraham.verse','27b:3','(בראשית טו, ב) ויאמר ה\' אלהים במה אדע כי אירשנה','The printed source cites Abraham asking how he will know that he will inherit.',)
row(cv)['uncertainty'].append('Pinned source prints Genesis15:2 with במה אדע כי אירשנה; citation/text mismatch is preserved, not silently corrected or externally verified.')
edge('creation.answer','27b:3',ix['27b:3']['text'],cosmos,cq,'answer');edge('creation.scripture','27b:3',ix['27b:3']['text'],cv,cosmos)
# Narrated Abraham/divine dialogue retains named dramatic voices, not a historical recording claim.
aq=q('abraham.sin.q','27b:4','אמר אברהם רבש"ע שמא ישראל חוטאין לפניך אתה עושה להם כדור המבול וכדור הפלגה','Abraham asks whether, if Israel sins, God will treat them as the Flood generation and dispersion generation.','Abraham',conditions=['Israel sins'],status='partial')
no=c('divine.no','27b:4','א"ל לאו','The divine answer says no to that feared destruction.','God in narrated dialogue',conditions=['Abraham’s proposed destruction analogy'],status='Aggadic narrated assurance')
inherit=q('abraham.inheritance.q','27b:4','אמר לפניו רבש"ע הודיעני במה אירשנה','Abraham asks to be told by what he will inherit.','Abraham')
animals=c('divine.animals','27b:4','א"ל (בראשית טו, ט) קחה לי עגלה משולשת ועז משולשת וגו\'','The divine reply cites Genesis15:9, instructing Abraham to take a threefold heifer and goat, with the citation abbreviated.',who='God in narrated dialogue',status='Quoted scriptural command inside aggadic dialogue; וגו is not expanded into unquoted animals',composition='composite')
edge('abraham.no.answer','27b:4','א"ל לאו',no,aq,'answer');edge('abraham.animals.answer','27b:4',ix['27b:4']['text'],animals,inherit,'answer');edge('creation.dialogue.support','27b:4',ix['27b:4']['text'],animals,cosmos,'support')
future=q('context.temple.absent.q','27b:5','אמר לפניו רבש"ע תינח בזמן שבית המקדש קיים בזמן שאין בית המקדש קיים מה תהא עליהם','Abraham asks what becomes of Israel when the Temple no longer exists.','Abraham',conditions=['Temple absent'])
order=c('context.sacrificial.order','27b:5','אמר לו כבר תקנתי להם סדר קרבנות','The divine reply says an order of sacrifices has already been established for them.','God in narrated dialogue',conditions=['Temple absent'],status='Narrative reply continuing core dialogue')
read=c('context.reading.equivalence','27b:5','בזמן שקוראין בהן לפני מעלה אני עליהם כאילו הקריבום לפני','When they read the sacrificial passages before God, God credits them as if they offered the sacrifices.','God in narrated dialogue',conditions=['reading sacrificial passages before God','Temple absent'],status='Aggadic equivalence, not assertion that every practical sacrifice obligation is discharged')
pardon=c('context.pardon','27b:5','ואני מוחל להם על כל עונותיהם','The divine reply promises forgiveness for all their sins in that reading setting.','God in narrated dialogue',conditions=['preceding sacrificial reading setting'],status='Narrated promise; preserve conditional antecedent')
for k,z in [('order',order),('read',read),('pardon',pardon)]:edge('context.temple.answer.'+k,'27b:5',ix['27b:5']['text'],z,future,'answer')
edge('context.temple.qualifies','27b:5',ix['27b:5']['text'],read,animals,'qualification')
# Primary ownership is precisely the20core segments. No context denominator inflation.
core=[d['ref'].removeprefix('Taanit ') for d in AUTH['core_coordinates']]
groups=[('status',['26b:14','26b:15'],'open_left','Distinguished status terms and final Yosi ruling'),('wine',['26b:16','26b:17','27a:1','27a:2'],'closed','Wine, grape seeds, blemish and rabbinic analogies'),('maamad',['27a:3','27a:4','27a:5'],'closed','Maamad institution and corrected Jericho watch count'),('song',['27a:6'],'closed','Indispensable offering participants and song medium'),('watch.history',['27a:'+str(n) for n in range(7,12)],'closed','Eight/sixteen watches, scriptural objections and tannaitic defense'),('return',['27a:12','27b:1','27b:2'],'closed','Four returnee watches, lottery and priority stipulation'),('creation',['27b:3','27b:4'],'open_right','Creation reading and Abraham dialogue continuing27b5')]
for k,refs,boundary,title in groups:
 z=add('structure.'+k,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference');row(z)['evidence']=[ev(t) for t in refs]
 if boundary!='closed':P['open_tails'].append(z)
edge('structure.incoming','26b:14',ix['26b:14']['text'],'ta.det060.structure.blessing','ta.det062.structure.status','continuation')
ct=add('structure.context.abraham','structure','27b:5',dict(title='Context-only conclusion of Abraham dialogue',primary=False,boundary='open_left',legacy_ids=[]),origin='editorial_inference');P['open_tails'].append(ct)
edge('structure.outgoing','27b:5',ix['27b:5']['text'],'ta.det062.structure.creation',ct,'continuation')
notes={
'26b:14':'Three status terms carry different teaching/instruction consequences; exact060 context claims are reused, with pairwise distinction edges. Anonymous explanation is not newly attributed to Rav/Yohanan/Rava. Preceding26b13 read for antecedents.',
'26b:15':'Rav Nachman ruling and anonymous conclusion both favor Yosi. Inherited composite claim retained but separate literal voice units added. Fast-Mincha practice question and sunset/Neila answer are linked; not blanket permission for all Mincha.',
'26b:16':'Common drunkenness prohibition; source question; Bar Qappara adjacency question/analogy transmitted by Yehoshua ben Levi. Nazir/wine comparison is qualified by27a2 asmakhta outcome.',
'26b:17':'Explicit alternate objector Father of Zeira/Oshaya bar Zavda retained. Grape-seed extrapolation is challenged by Yitzhak service/blessing verse and permitted-seed comparison; this does not permit wine intoxication.',
'27a:1':'Anonymous service-to-blemish objection answered by Nazirite comparison. The answer is local, not categorical permission for every blemish.27a2 challenges selective leniency.',
'27a:2':'Question demands stringent rather than lenient analogy; rabbinic asmakhta resolution qualifies both comparisons. No independent third opinion or named respondent invented.',
'27a:3':'Mishnah lemma, explicit wording question, reconstructed institution question and Numbers28:2 evidence separately retained. This Gemara occurrence does not erase prior Mishnah occurrence.',
'27a:4':'Owner-presence rhetorical question, early-prophets24watch institution, three maamad constituent groups and timed priest/Levite ascent. Prophets act in narrative; named amora not invented.',
'27a:5':'Initial24plus12 wording challenged and corrected to12of24. Two halves ascend; water/food supply is explicit purpose. Initial36reading remains challenged, never final numeric fact.',
'27a:6':'Rav Yehuda transmits Shmuel, distinct from baraita Shimon ben Elazar. Three-component lists preserved; mar-savar vocal/instrumental rationales remain anonymous, with no name-order attribution. No Rav/Shmuel dispute.',
'27a:7':'Rav via Hama bar Gurya gives Moses8(4+4), Samuel16, David24 and40th-year verse. Samuel is historical prophet in narrative, not a second amora speaker. Later challenge and defense retained.',
'27a:8':'Baraita8(4+4) and David/Samuel24 formulation objects to staged report. Foundation verse and explicit reinterpretation reconcile local wording, not all later versions.',
'27a:9':'Different baraita begins16(8+8), increases Elazar to total24, cites16/8verse and additional ancestral-house verse. Opposed initial counts remain separate versions.',
'27a:10':'Why second verse question; hypothetical Itamar4→8 rejected by repeated verse. תיובתא of Hama report is preserved as intermediate stage before27a11 defense, not silently discarded.',
'27a:11':'אמר לך presents a Gemara-formulated reply for Hama: tannaitic disagreement, follows eight-watch tanna. Anonymous explanatory voice and position holder separated. No named tanna invented.',
'27a:12':'Four returnee watches named with printed Harim brackets. Prophets rise; their division action continues27b1 and shares antecedent evidence. Narrative group names not treated as sages speaking.',
'27b:1':'Prophetic division establishes24; mixed lots placed in box; Yedayah, Harim, Pashhur, Immer receive6each, with וכן antecedents explicit. Narrative actions, no invented debate.',
'27b:2':'Prophetic conditional stipulation preserves Yedayah priority even on return of senior Yehoyadiv; parenthetical spelling retained. Actors and reported stipulators distinct.',
'27b:3':'Mishnah Creation reading, explicit basis question, Yaakov bar Aha→Rav Asi conditional cosmic claim, printed Genesis15:2 citation. Citation/text mismatch flagged; Rav Asi not Rav.',
'27b:4':'Abraham fear-of-sin question, divine no, inheritance request and animal command. Named dramatic dialogue voices retained as narrated aggadah.27b5 resolves Temple-absence/readings/forgiveness continuation; no context coverage.'}
zero={('26b:14','questions'):'Three explanations of terms, no interrogative; מאן דאמר is not a question.',('27a:7','questions'):'Reported historical stages and proof verse; objection arrives27a8, not a new question here.',('27a:8','questions'):'מיתיבי introduces an objection by cited statement, not an independent interrogative formulation.',('27a:9','questions'):'Alternative baraita and two citations; why-second-verse question belongs27a10.',('27a:11','questions'):'Formulated answer only, not a new question.',('27a:12','questions'):'Baraita returnee list and narrative transition, no interrogative.',('27b:1','questions'):'Distribution narrative and lottery, no question.',('27b:2','questions'):'Conditional stipulation, not interrogative.',('27a:12','positions'):'Returnee list and prophetic action are narrative claims without an independently asserted doctrinal holder position.',('27b:1','positions'):'Narrative allocations and lot actions do not warrant speaker-holder positions.',('27a:12','edges'):'Narrative list and cross-segment syntactic continuation are captured by shared claim evidence and primary structure, not invented causal argument.',('27b:1','edges'):'Sequential lottery actions are not argument links; the arithmetic grouping is retained as claims, not a proof inferred merely from succession.',('27b:2','edges'):'Stipulation states its condition and hierarchy directly; no separate proof or objection is asserted against an invented earlier priority rule.'}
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
assert set(report['completed_by_layer'].values())=={781}
assert set(report['next_unprocessed_by_layer'].values())=={'Taanit 27b:5'}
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
receipt=dict(status='PASS_NATIVE_FULL63_REPLAY_AND_DETACHED_APPLY_SCOPED_SUPPLEMENT',base_snapshot_sha256=BASE,accepted_proposals_replayed=63,raw_history_replay='PASS',proposal_sha256=r.sha(r.encoded(P)),candidate_sha256=r.sha(r.encoded(state)),new_records=len(P['records']),completed_each_pass=781,next_unprocessed='Taanit 27b:5',new_core_segments=20,core_cells=160,context_coverage=0,scoped_dependency_count=len(closure),scoped_dependency_ids=sorted(closure),scoped_typed_dependency_check='PASS',whole_history_attribution_scope='NOT_CLEAN; inherited defects enumerated, not repaired by TA062',inherited_scope_failures=legacy_scope_failures,reused_active_records=[dict(id=i,record_sha256=r.sha(r.encoded(active[i])),base_snapshot_sha256=BASE) for i in reused],checks=['63raw accepted proposal hashes and exact base replay','pinned source/schema/protocol/production/authority hashes','native full graph plus candidate','new and core-evidenced reused typed transitive closure','exact quote codepoint offsets','160typed cells and reverse core coverage','primary partition of every core character','all prior active rows unchanged','open tails exactly active nonclosed structures'],ml_eligible=False,admission=False,independent_review='pending')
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
 freeze=dict(status='INDEPENDENT_PRODUCER_FROZEN_DETACHED_ONLY',frozen_at_utc=datetime.now(timezone.utc).isoformat(),actual_start_utc='2026-12-03T20:55:10+00:00',author_sha256=r.sha(Path(__file__).read_bytes()),authorization_sha256=r.sha((OUT/'AUTHORIZATION_037.json').read_bytes()),base_snapshot_sha256=BASE,artifacts={name:r.sha(data) for name,data in outputs.items()},core_refs=core,core_cells=160,new_core_count=20,projected_completed_each_pass=781,canonical_completed_each_pass=761,context_coverage=0,context_fully_examined=['Taanit26a:3–7','Taanit26b:7–13','Taanit27b:5'],context_incidental='Displayed26b1–6,27b6–15,28a1–18; no eight-layer complete pass claimed outside core. Only27b5 receives new context records.',source_exposure='Pinned original source. AGENT_HANDOFF, assignment, contract, protocol, schema, readiness, authority, native runner, previous060engineering script and060qualifications/061disposition, exact accepted core-evidenced rows. No fresh062reader or comparator artifacts accessed.',boundary_note='Physical incoming edge from060blessing to062status; creation primary open_right joins context-only open_left27b5 whose dialogue conclusion was fully read. Retain inherited open tails; no scope widening or whole-tractate claim.',inherited_qualifications='All prior findings and limitations preserved including initial producer/reader/shared errors,405engineering-only publication,060prefreeze failure and061 bounded repairs. Inherited attribution-scope failures enumerated separately; no whole-history scope PASS.',independent_review='pending',ml_eligible=False,admission=False,canonical_unchanged=True)
 r.immutable(OUT/'FREEZE.json',r.encoded(freeze))
 print(json.dumps(dict(status='FROZEN',new_records=len(P['records']),proposal_sha256=receipt['proposal_sha256'],candidate_sha256=receipt['candidate_sha256'],freeze_sha256=r.sha((OUT/'FREEZE.json').read_bytes()))))
