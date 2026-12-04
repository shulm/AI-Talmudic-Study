import json, hashlib, sys, importlib.util, shutil
from pathlib import Path

OUT=Path(__file__).resolve().parent
JOB=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_CAPACITY_20261203_002/NEUTRAL_JOB.json')
AGENT='/root/ta_capacity_reader_20261203'
AUTH='9fc2a26f5a2d5ac83149ca53c20c00679ed87e1f2e478d236061663ec2656bc4'
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def save(name,x):
    b=x if isinstance(x,bytes) else enc(x)
    p=OUT/name
    if p.exists():
        assert p.read_bytes()==b, 'Immutable conflict '+name
    else:
        with p.open('xb') as f: f.write(b)
    return sha(b)
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
job=read(JOB)
assert sha(JOB.read_bytes())=='a74977872ed0661e315acf5e0e089460c05c9fc3924170d7867b0f295f96f63a'
pins=[job['source'],job['original_source_schema'],job['native_validator']]+job['common_documents']
for x in pins: assert sha(Path(x['path']).read_bytes())==x['sha256'], x['path']
source=read(job['source']['path'])
assert source['title']=='Taanit' and source['versionTitle']=='Wikisource Talmud Bavli' and source['language']=='he'
segments={}
def seg(ref):
    ref=ref.replace('Taanit ','')
    page,line=ref.split(':'); i=(int(page[:-1])-1)*2+(page[-1]=='b'); j=int(line)-1
    t=source['text'][i][j]
    sid='seg_'+sha(f'Taanit|Wikisource Talmud Bavli|{i}|{j}'.encode())[:20]
    r=dict(id=sid,ref='Taanit '+ref,source_index=[i,j],text=t,text_sha256=sha(t.encode()))
    segments[sid]=r
    return r
for m in job['source_coordinate_manifest']:
    s=seg(m['ref'])
    assert all(s[k]==m[k] for k in m)
core=[r.replace('Taanit ','') for r in job['core_refs']]
records=[]; byid={}; structures={}; counts={}; labels={}; notes={}
def evidence(ref,q=None):
    s=seg(ref); t=s['text']
    if q is None: a,b=0,len(t)
    else:
        assert t.count(q)==1,(ref,q,t.count(q))
        a=t.index(q); b=a+len(q)
    return dict(segment_id=s['id'],start_char=a,end_char=b,quote=t[a:b])
def add(ref,layer,content,q=None,links=None,origin='source_paraphrase',unc=None,label=None):
    k=(ref,layer); counts[k]=counts.get(k,0)+1
    rid='ind.ta.'+ref.replace(':','.')+'.'+layer+'.'+str(counts[k])
    r=dict(id=rid,layer=layer,evidence=[evidence(ref,q)],content=content,origin=origin,uncertainty=unc or [],links=links or [])
    records.append(r); byid[rid]=r
    if label: assert label not in labels; labels[label]=rid
    return rid
def st(ref,title,boundary='closed'):
    rid=add(ref,'structure',dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),origin='editorial_inference')
    structures[ref]=rid
    return rid
def utt(ref,q=None,voice='anonymous',role='narration',composition='atomic'):
    return add(ref,'utterances',dict(textual_voice=voice,discourse_role=role,composition=composition),q,links=[structures[ref]])
def claim(ref,q,p,holder=None,conditions=None,mode='asserted',label=None,unc=None,role='speaker',chain=None):
    u=utt(ref,q,holder or 'anonymous','reported teaching' if holder else 'narrative or anonymous assertion')
    c=add(ref,'claims',dict(proposition=p,conditions=conditions or [],scope=structures[ref],assertion_mode=mode),q,links=[u,structures[ref]],unc=unc,label=label)
    add(ref,'attributions',dict(surface=holder or 'anonymous',role=role if holder else 'anonymous',candidates=[holder] if holder else [],scope=c,transmission_chain=chain or []),q,links=[c,u],origin='source_paraphrase',unc=unc)
    if holder:
        add(ref,'positions',dict(holder_candidates=[holder],claim_id=c,question_id=None,conditions=conditions or [],local_status=mode),q,links=[c],unc=unc)
    return c
def question(ref,q,p,label,holder=None,origin='explicit',conditions=None):
    u=utt(ref,q,holder or 'anonymous','question')
    rid=add(ref,'questions',dict(formulation=p,question_origin=origin,conditions=conditions or [],answer_set_status='partial'),q,links=[u,structures[ref]],origin='source_paraphrase' if origin=='explicit' else 'editorial_inference',label=label)
    add(ref,'attributions',dict(surface=holder or 'anonymous',role='speaker' if holder else 'anonymous',candidates=[holder] if holder else [],scope=rid,transmission_chain=[]),q,links=[rid,u])
    return rid
def edge(ref,q,a,b,relation,explicitness='source_explicit'):
    a=labels.get(a,a); b=labels.get(b,b)
    return add(ref,'edges',dict(source_id=a,target_id=b,relation=relation,explicitness=explicitness),q,links=[a,b],origin='source_paraphrase' if explicitness=='source_explicit' else 'editorial_inference')

titles={
'25b:4':('Thirteen fasts and public weeping','closed'),
'25b:5':('Eliezer and Akiva prayer episode and heavenly explanation','closed'),
'25b:6':('Rain quantity allowing cessation of fasting','closed'),
'25b:7':('Rain and rising deep: apparent conflicting measurements','closed'),
'25b:8':('Water libation and the call of the deep','closed'),
'25b:9':('Rabbah reports seeing Ridya','closed'),
'25b:10':('Rain arrival time and completing a fast','open_right'),
'25b:11':('Yose nine-hour threshold and Ahab precedent','open_left'),
'25b:12':('Ami corrects a plan; Shmuel HaKatan first episode begins','open_right'),
'25b:13':('Shmuel HaKatan first parable','open_left'),
'25b:14':('Shmuel HaKatan second episode and parable','closed'),
'25b:15':('What would constitute communal praise','closed'),
'25b:16':('Why Hallel was not recited before eating','open_right'),
'26a:1':('Hallel after satiation and Mehoza exception','open_left'),
'26a:2':('Chapter colophon','closed'),
'26a:3':('Mishnah priestly blessing times','open_right'),
'26a:4':('Rationale for maamadot','open_right'),
'26a:5':('Institution of twenty-four watches','open_both'),
'26a:6':('Watches ascending and local Israelite assembly and fasts','open_both'),
'26a:7':('Daily creation readings','open_both')}
for ref in core:
    st(ref,*titles[ref])
    utt(ref,voice='anonymous',role='source passage including narrative and reported voices' if ref!='26a:2' else 'chapter colophon',composition='composite' if ref!='26a:2' else 'atomic')

claim('25b:4','ת"ר מעשה ברבי אליעזר שגזר שלש עשרה תעניות על הצבור ולא ירדו גשמים','A baraita reports that Rabbi Eliezer decreed thirteen communal fasts without rain.',label='el13')
claim('25b:4','באחרונה התחילו הצבור לצאת','At the last fast the public began to leave.',label='leaving')
claim('25b:4','אמר להם תקנתם קברים לעצמכם','Rabbi Eliezer tells the departing public that they have prepared graves for themselves.','רבי אליעזר',label='graves',unc=['Unpunctuated wording can carry a rhetorical question; not a report that graves were physically dug.'])
claim('25b:4','געו כל העם בבכיה וירדו גשמים','All the people burst into tears and rain fell.',label='weeping')
edge('25b:4','אמר להם תקנתם קברים לעצמכם געו כל העם בבכיה וירדו גשמים','graves','weeping','support','editorial_reconstruction')
notes['25b:4']='Reread all narrative transitions: thirteen unsuccessful fasts, departure, rebuke, weeping and rain. No explicit analytic question or rival named position; the grave statement is preserved with rhetorical uncertainty, not converted to a literal burial event. The temporal sequence is retained; causal support is marked editorial.'

claim('25b:5',"שוב מעשה בר' אליעזר שירד לפני התיבה ואמר עשרים וארבע ברכות ולא נענה",'Rabbi Eliezer recited twenty-four blessings before the ark and was not answered.',label='el24')
claim('25b:5','ירד רבי עקיבא אחריו','Rabbi Akiva descended before the ark after Eliezer.')
claim('25b:5','אבינו מלכנו אין לנו מלך אלא אתה','Akiva addresses God: our Father, our King, we have no king but You.','רבי עקיבא',label='akiva1')
claim('25b:5','אבינו מלכנו למענך רחם עלינו','Akiva petitions God to have mercy for His own sake.','רבי עקיבא',label='akiva2',unc=['A prayer petition, not a halachic rule or competing legal opinion.'])
claim('25b:5','וירדו גשמים הוו מרנני רבנן','Rain fell; the rabbis murmured.',label='murmur',unc=['The exact contents of their murmuring are not quoted.'])
claim('25b:5','לא מפני שזה גדול מזה','The heavenly voice denies that the outcome is because one is greater than the other.','בת קול',mode='rejected',label='notgreater')
claim('25b:5','אלא שזה מעביר על מדותיו וזה אינו מעביר על מדותיו','The heavenly voice explains the differing outcomes through forbearance: one overlooks personal affronts and the other does not.','בת קול',label='forbearance',unc=['Pronouns are retained; connection of the successful petitioner with the first description is contextual inference, not a second explicit name.'])
edge('25b:5','לא מפני שזה גדול מזה אלא שזה מעביר על מדותיו וזה אינו מעביר על מדותיו','forbearance','notgreater','correction')
notes['25b:5']='Preserved failed/successful prayers, prayer wording, murmuring with unspecified content, denial of greatness inference and replacement explanation. No independent explicit question. Do not label Eliezer as generally inferior, or turn the two pronouns into explicit named quotations.'

question('25b:6','עד מתי יהו הגשמים יורדין והצבור פוסקין מתעניתם','What quantity of rainfall permits the public to stop fasting?','rainqty')
claim('25b:6','כמלא ברך המחרישה דברי רבי מאיר','Rain must reach the depth of the knee of a plough.','רבי מאיר',label='plough')
claim('25b:6','וחכמים אומרים בחרבה טפח','The sages require one handbreadth in dry ground.','חכמים',['dry ground'],label='dry')
claim('25b:6','בבינונית טפחיים','The sages require two handbreadths in intermediate ground.','חכמים',['intermediate ground'],label='middle')
claim('25b:6','בעבודה שלשה טפחים','The sages require three handbreadths in cultivated ground.','חכמים',['cultivated ground'],label='worked')
for x in ['plough','dry','middle','worked']: edge('25b:6',None,x,'rainqty','answer')
notes['25b:6']='Quantity question and four conditioned thresholds preserved. חכמים scope extends across all three soil conditions. No downstream harmonization of Rabbi Meir and the sages was found in the reviewed local continuation; do not erase their alternative formulations.'

claim('25b:7','תניא רבי שמעון בן אלעזר אומר אין לך טפח מלמעלה שאין תהום יוצא לקראתו שלשה טפחים','For every handbreadth from above the deep rises three handbreadths to meet it.','רבי שמעון בן אלעזר',label='deep3')
claim('25b:7','והא תניא טפחיים','A conflicting baraita teaches two handbreadths.',mode='challenged',label='deep2')
question('25b:7','והא תניא טפחיים','How can the three-handbreadth teaching stand when a baraita teaches two?','deepq')
claim('25b:7','לא קשיא כאן בעבודה כאן בשאינה עבודה','The apparent conflict is distinguished by cultivated versus uncultivated ground.',mode='reconciled',label='deepdist',unc=['The text supplies the two contexts without repeating the numbers; matching three to worked and two to unworked follows local sequence and remains contextual.'])
edge('25b:7','והא תניא טפחיים','deep2','deep3','objection')
edge('25b:7','לא קשיא כאן בעבודה כאן בשאינה עבודה','deepdist','deepq','answer')
edge('25b:7','לא קשיא כאן בעבודה כאן בשאינה עבודה','deepdist','deep3','distinction')
notes['25b:7']='Kept three and two measurements, explicit objection and לא קשיא distinction. No second named authority invented. Context mapping of quantities is qualified rather than presented as repeated explicit wording; reconciliation is not a persistent named dispute.'

claim('25b:8','א"ר אלעזר כשמנסכין את המים בחג תהום אומר לחבירו אבע מימיך קול שני ריעים אני שומע','Rabbi Elazar says that during festival water libation one deep calls to the other to let its waters spring forth, hearing the sound of two companions.','רבי אלעזר',['festival water libation'],label='libation')
claim('25b:8','שנאמר (תהלים מב, ח) תהום אל תהום קורא לקול צנוריך וגו\'','Psalm 42:8 is quoted as support for the deep calling to deep.',label='psalm')
edge('25b:8','שנאמר (תהלים מב, ח) תהום אל תהום קורא לקול צנוריך וגו\'','psalm','libation','support')
notes['25b:8']='Distinguished Rabbi Elazar from Rabbi Eliezer of earlier stories; preserved embedded speech of the deep and cited Psalm. No explicit question, rival opinion, or retraction.'

claim('25b:9','אמר רבה לדידי חזי לי האי רידיא דמי לעיגלא (תלתא) ופירסא שפוותיה וקיימא בין תהומא תתאה לתהומא עילאה','Rabbah reports seeing Ridya, calf-like with spread lips, standing between the lower and upper deep.','רבה',label='ridya',unc=['Parenthetical תלתא is preserved in evidence; no unsupported numerical interpretation is supplied.'])
claim('25b:9','לתהומא עילאה א"ל חשור מימיך','Ridya tells the upper deep to pour its waters.','רידיא',label='upper',chain=['רבה'])
claim('25b:9','לתהומא תתאה א"ל אבע מימיך','Ridya tells the lower deep to make its waters spring forth.','רידיא',label='lower',chain=['רבה'])
claim('25b:9','שנא\' (שיר השירים ב, יב) הנצנים נראו בארץ וגו\'','Song of Songs 2:12 is cited for the report.',label='song')
edge('25b:9','שנא\' (שיר השירים ב, יב) הנצנים נראו בארץ וגו\'','song','ridya','support')
notes['25b:9']='Preserved first-person report by רבה, distinct embedded commands to upper and lower deep, unusual parenthetical text, and citation. No question or reversal. Ridya is an embedded textual speaker, not a human amora or an inferred independent halachic disputant.'

claim('25b:10',"קודם הנץ החמה לא ישלימו לאחר הנץ החמה ישלימו דברי ר' מאיר",'Rabbi Meir distinguishes rainfall before sunrise, when they do not complete the fast, from rainfall after sunrise, when they complete it.','רבי מאיר',label='meirtime')
claim('25b:10',"ר' יהודה אומר קודם חצות לא ישלימו לאחר חצות ישלימו",'Rabbi Yehuda distinguishes rainfall before noon, when they do not complete the fast, from rainfall after noon, when they complete it.','רבי יהודה',label='yehudatime')
notes['25b:10']='Copied mishnah lemma and baraita framing retained in composite utterance. Two explicit alternative temporal rules; no explicit interrogative. Before/after conditions are disaggregated in additive atomic claims below; boundary equality is not stated.'
claim('25b:11',"רבי יוסי אומר קודם ט' שעות לא ישלימו לאחר ט' שעות ישלימו",'Rabbi Yose distinguishes rainfall before nine hours, when they do not complete the fast, from rainfall after nine hours, when they complete it.','רבי יוסי',label='yosetime')
claim('25b:11','שכן מצינו באחאב מלך ישראל שהתענה מתשע שעות ולמעלה','Ahab king of Israel is cited as having fasted from nine hours onward.','רבי יוסי',label='ahab')
claim('25b:11','שנאמר (מלכים א כא, כט) הראית כי נכנע אחאב וגו\'','I Kings 21:29 is cited for Ahab having humbled himself.','רבי יוסי',label='ahabverse',role='quoted_authority')
edge('25b:11','שכן מצינו באחאב מלך ישראל שהתענה מתשע שעות ולמעלה','ahab','yosetime','support')
edge('25b:11','שנאמר (מלכים א כא, כט) הראית כי נכנע אחאב וגו\'','ahabverse','ahab','support')
edge('25b:11',None,structures['25b:10'],structures['25b:11'],'continuation')
notes['25b:11']='Continuation supplies Rabbi Yose as a third named alternative, with Ahab example and scriptural support. No explicit question. The verse is not presented as explicitly saying the ninth hour; that time belongs to Yose\'s accompanying teaching.'

claim('25b:12',"ר' יהודה נשיאה גזר תעניתא וירדו להם גשמים לאחר הנץ החמה",'Rabbi Yehuda Nesia decreed a fast and rain fell after sunrise.',label='nesiaevent')
claim('25b:12','סבר לאשלומינהו','Rabbi Yehuda Nesia intended to have them complete the fast.','רבי יהודה נשיאה',mode='challenged',label='nesiaplan')
claim('25b:12','א"ל רבי אמי קודם חצות ואחר חצות שנינו','Rabbi Ami responds that the taught dividing line is before and after noon.','רבי אמי',label='aminoon')
edge('25b:12','א"ל רבי אמי קודם חצות ואחר חצות שנינו','aminoon','nesiaplan','correction')
edge('25b:12','א"ל רבי אמי קודם חצות ואחר חצות שנינו','aminoon','yehudatime','quotation','editorial_reconstruction')
claim('25b:12','שמואל הקטן גזר תעניתא וירדו להם גשמים קודם הנץ החמה','Shmuel HaKatan decreed a fast and rain fell before sunrise.',label='earlyrain')
claim('25b:12','כסבורין העם לומר שבחו של צבור הוא','The people supposed that the early rain was praise of the community.',holder='העם',mode='rejected',label='earlypraise')
notes['25b:12']='Two distinct stories kept. רבי יהודה נשיאה is not Rabbi Yehuda of the baraita; Ami corrects the intended completion with noon wording. שמואל הקטן is not the amora Shmuel. Public praise interpretation continues and is rejected through the following parable; no invented question.'

claim('25b:13','אמר להם אמשול לכם [משל] למה הדבר דומה לעבד שמבקש פרס מרבו','Shmuel HaKatan offers an analogy to a servant requesting a gift from his master.','שמואל הקטן',label='parableearly',unc=['Speaker supplied by unbroken continuation from 25b:12.'])
claim('25b:13','אמר להם תנו לו ואל אשמע קולו','In the parable the master orders that the servant be given the gift so the master need not hear him.','רבו',label='masterearly',chain=['שמואל הקטן'])
edge('25b:13',None,'masterearly','earlypraise','objection')
edge('25b:13',None,'parableearly','earlyrain','analogy')
edge('25b:13',None,structures['25b:12'],structures['25b:13'],'continuation')
notes['25b:13']='Inherited speaker checked against previous segment; embedded master is kept separate from Shmuel HaKatan. למה הדבר דומה introduces a parable rather than a separate open research question. The parable rebuts the public\'s praise inference; it does not prove rain itself is bad.'

claim('25b:14','שוב שמואל הקטן גזר תעניתא וירדו להם גשמים לאחר שקיעת החמה','In a second episode Shmuel HaKatan decreed a fast and rain fell after sunset.',label='laterain')
claim('25b:14','כסבורים העם לומר שבחו של צבור הוא','The people supposed that late rain was praise of the community.','העם',mode='rejected',label='latepraise')
claim('25b:14','אמר להם שמואל לא שבח של צבור הוא','Shmuel HaKatan denies that this is praise of the community.','שמואל הקטן',label='notlatepraise')
claim('25b:14','אלא אמשול לכם משל למה הדבר דומה לעבד שמבקש פרס מרבו','He compares the episode to a servant asking a gift from his master.','שמואל הקטן',label='parablelate')
claim('25b:14','ואמר להם המתינו לו עד שיתמקמק ויצטער ואחר כך תנו לו','The parable\'s master orders delay until the servant languishes and suffers, then giving the gift.','רבו',label='masterlate',chain=['שמואל הקטן'])
edge('25b:14','אמר להם שמואל לא שבח של צבור הוא','notlatepraise','latepraise','objection')
edge('25b:14',None,'masterlate','notlatepraise','support')
edge('25b:14',None,'parablelate','laterain','analogy')
notes['25b:14']='Second sunset episode, erroneous public inference, explicit denial and delayed-gift analogy all preserved. Short שמואל inherits שמואל הקטן, not the amora Shmuel. Parable form is not treated as a new unanswered analytical question.'

question('25b:15','ולשמואל הקטן שבחו של צבור היכי דמי','What would count as praise of the public according to Shmuel HaKatan?','praiseq')
claim('25b:15','אמר משיב הרוח ונשב זיקא','Praise would be wind arising as one says “He makes the wind blow.”',label='wind',unc=['Anonymous answer describes the criterion according to Shmuel HaKatan; אמר need not identify him as the grammatical speaker.'])
claim('25b:15','אמר מוריד הגשם ואתא מיטרא','Praise would be rain arriving as one says “He brings down rain.”',label='instant',unc=['Anonymous answer; do not attribute a new direct quotation to Shmuel HaKatan by name order.'])
edge('25b:15',None,'wind','praiseq','answer'); edge('25b:15',None,'instant','praiseq','answer')
notes['25b:15']='Explicit anonymous question and two coordinated immediate-response criteria preserved. שמואל הקטן is the person whose criterion is sought, not automatically the explicit speaker of the following אמר.'

question('25b:16','ונימא הלל מעיקרא','Why not recite Hallel at the outset, before eating?','hallelq')
claim('25b:16','אביי ורבא דאמרי תרווייהו לפי שאין אומרים הלל','Abaye and Rava jointly explain: Hallel is not recited except under the condition completed in 26a:1.','אביי',label='hallelstart',unc=['Syntactically incomplete until 26a:1; Rava is a co-speaker, not a transmitter.'])
add('25b:16','attributions',dict(surface='רבא',role='speaker',candidates=['רבא'],scope=labels['hallelstart'],transmission_chain=[]),'אביי ורבא דאמרי תרווייהו',links=[labels['hallelstart']])
add('25b:16','positions',dict(holder_candidates=['רבא'],claim_id=labels['hallelstart'],question_id=labels['hallelq'],conditions=[],local_status='asserted'),'אביי ורבא דאמרי תרווייהו',links=[labels['hallelstart'],labels['hallelq']])
notes['25b:16']='Mishnah lemma points back to Lod story; checked original 19a:11. Explicit question and joint Abaye/Rava answer are preserved without inventing a disagreement; answer crosses the page boundary. No independent legal conclusion from this truncated half-sentence.'
claim('26a:1','אלא על נפש שבעה וכרס מלאה','Abaye and Rava say Hallel is recited only with a sated person and full belly.','אביי',label='sated',unc=['Joint attribution comes from immediately preceding 25b:16.'])
add('26a:1','attributions',dict(surface='רבא',role='speaker',candidates=['רבא'],scope=labels['sated'],transmission_chain=[]),'אלא על נפש שבעה וכרס מלאה',links=[labels['sated']])
add('26a:1','positions',dict(holder_candidates=['רבא'],claim_id=labels['sated'],question_id=labels['hallelq'],conditions=[],local_status='qualified by Mehoza exception'),'אלא על נפש שבעה וכרס מלאה',links=[labels['sated'],labels['hallelq']])
question('26a:1','איני והא רב פפא איקלע לבי כנישתא דאבי גובר וגזר תענית וירדו להם גשמים עד חצות ואמר הלל ואחר כך אכלו ושתו','Does Rav Pappa\'s Hallel before eating contradict the satiation requirement?','pappaq')
claim('26a:1','רב פפא איקלע לבי כנישתא דאבי גובר וגזר תענית','Rav Pappa visited the synagogue of Avi Govar and decreed a fast.',label='pappafast')
claim('26a:1','וירדו להם גשמים עד חצות','Rain fell for them by noon.',label='papparain')
claim('26a:1','ואמר הלל ואחר כך אכלו ושתו','He recited Hallel before they ate and drank.',label='pappaorder')
claim('26a:1','שאני בני מחוזא דשכיחי בהו שכרות','The people of Mehoza are different because drunkenness is common among them.',mode='reconciled',label='mehoza')
edge('26a:1','אלא על נפש שבעה וכרס מלאה','sated','hallelq','answer')
edge('26a:1','איני והא רב פפא איקלע לבי כנישתא דאבי גובר וגזר תענית וירדו להם גשמים עד חצות ואמר הלל ואחר כך אכלו ושתו','pappaorder','sated','objection')
edge('26a:1','שאני בני מחוזא דשכיחי בהו שכרות','mehoza','pappaq','answer')
edge('26a:1','שאני בני מחוזא דשכיחי בהו שכרות','mehoza','sated','qualification')
edge('26a:1',None,structures['25b:16'],structures['26a:1'],'continuation')
notes['26a:1']='Completed joint answer across page; preserved Pappa counterexample, rain-by-noon circumstance, Hallel-before-food order, and Mehoza drunkenness exception. This is a distinction, not a blanket retraction of Abaye/Rava or a Rav/Shmuel disagreement.'
notes['26a:2']='Exact markup-bearing colophon retained as primary structure and literary utterance. הדרן עלך סדר תעניות אלו contains no substantive legal/narrative claim, named teaching attribution, analytical question, position, or supported argument relation; zero cells are deliberate, not missing extraction.'

claim('26a:3','פרקים בשנה כהנים נושאין את כפיהן ארבע פעמים ביום בשחרית במוסף במנחה ובנעילת שערים בתעניות ובמעמדות וביום הכפורים','The Mishnah initially states four daily priestly blessings at three yearly occasions: fasts, maamadot and Yom Kippur, listing morning, musaf, afternoon and closing prayer.',label='mishfour',unc=['Literal surface is corrected at 26b:7: not every occasion has musaf. Authority is identified downstream, not by insertion into this anonymous wording.'])
notes['26a:3']='Anonymous Mishnah wording retained as a surface formulation, not an unqualified practical rule. Read 26b:7–15: חסורי מיחסרא correction, Meir attribution through Nahman/Rabbah bar Avuha, Yehuda and Yose alternatives and final local Yose ruling. Context does not add core cells.'
claim('26a:4','אלו הן מעמדות לפי שנאמר (במדבר כח, ב) צו את בני ישראל את קרבני לחמי','The Mishnah introduces maamadot with Numbers 28:2 concerning My offering, My bread.',label='maamadverse')
question('26a:4','וכי היאך קרבנו של אדם קרב והוא אינו עומד על גביו','How can a person\'s offering be brought without that person standing over it?','offeringq')
notes['26a:4']='Preserved verse and rhetorical rationale question. The definition/rationale transition is clarified explicitly at 27a:3; institution answer follows in core26a:5, not invented from verse alone.'
claim('26a:5','התקינו נביאים הראשונים עשרים וארבעה משמרות','The early prophets instituted twenty-four watches.',label='watches')
claim('26a:5','על כל משמר ומשמר היה מעמד בירושלים של כהנים של לוים ושל ישראלים','For each watch there was a maamad in Jerusalem comprising priests, Levites and Israelites.',label='maamad')
edge('26a:5',None,'maamad','offeringq','answer')
edge('26a:5',None,structures['26a:4'],structures['26a:5'],'continuation')
notes['26a:5']='Two institutional claims kept separately; prophets are agents of institution, not named transmitters of a direct saying. Read downstream development of watches including challenge and tannaitic fallback; do not collapse varying historical stages into a single Moses-founded twenty-four claim.'
claim('26a:6','הגיע זמן המשמר לעלות כהנים ולוים עולים לירושלים','When a watch\'s time arrives, its priests and Levites ascend to Jerusalem.',conditions=['the watch\'s appointed turn'],label='ascend')
claim('26a:6','וישראל שבאותו משמר מתכנסין לעריהן וקוראין במעשה בראשית','Israelites of that watch assemble in their cities and read the creation account.',conditions=['the watch\'s appointed turn'],label='creation')
claim('26a:6',"ואנשי המעמד היו מתענין ארבעה ימים בשבוע מיום ב' ועד יום חמישי",'Members of the maamad fast four weekdays, Monday through Thursday.',label='fourfasts',unc=['Parenthetical passage in the original string is retained as source text, not removed as editorial noise.'])
claim('26a:6','ולא היו מתענין ערב שבת מפני כבוד השבת','They do not fast on Friday because of the honor of Shabbat.',conditions=['Friday'],label='friday')
claim('26a:6','ולא באחד בשבת כדי שלא יצאו ממנוחה ועונג ליגיעה ותענית וימותו','They do not fast Sunday, lest transition from rest and enjoyment to toil and fasting cause death.',conditions=['Sunday'],label='sunday')
edge('26a:6',None,structures['26a:5'],structures['26a:6'],'continuation')
notes['26a:6']='Preserved ascent, local Israelites, creation reading, parenthetical four-day fast schedule and distinct Friday/Sunday reasons. 27b:3–9 supplies attributed rationale and alternative Sunday explanations; none silently replaces the parenthetical Mishnah reason. Rav Asi in transmission is not Rav.'
for q,p,key in [
('ביום הראשון בראשית ויהי רקיע','On Sunday they read Bereshit and Yehi raqia.','sunread'),
('בשני יהי רקיע ויקוו המים','On Monday they read Yehi raqia and Yiqavu hamayim.','monread'),
('בשלישי יקוו המים ויהי מאורות','On Tuesday they read Yiqavu hamayim and Yehi meorot.','tueread'),
('ברביעי יהי מאורות וישרצו המים','On Wednesday they read Yehi meorot and Yishretzu hamayim.','wedread'),
('בחמישי ישרצו המים ותוצא הארץ','On Thursday they read Yishretzu hamayim and Totze haaretz.','thuread'),
('בששי ותוצא הארץ ויכלו השמים','On Friday they read Totze haaretz and Vayekhulu hashamayim.','friread')]: claim('26a:7',q,p,label=key)
edge('26a:7',None,structures['26a:6'],structures['26a:7'],'continuation')
notes['26a:7']='Six day-specific pairs preserved individually, no seventh day supplied. Read 26a:8 and 27b:10–28a:3 for reader division and Rav/Shmuel options, objection and answer. Core schedule itself has no named dissent, explicit question or reversal.'

# Separate fully read context: source-only claims supporting core interpretation.
context_refs=['19a:11','25b:1','25b:2','25b:3','26a:8']+[f'26b:{i}' for i in range(7,18)]+[f'27a:{i}' for i in range(1,13)]+[f'27b:{i}' for i in range(1,16)]+['28a:1','28a:2','28a:3']
for ref in context_refs:
    st(ref,'Context for exact core reading','open_both')
    utt(ref,voice='anonymous',role='separately reviewed original-source context',composition='composite')

claim('19a:11',None,'In Lod, rain before noon prompted Rabbi Tarfon to tell people to eat, drink and celebrate; they later recited the great Hallel.',label='lod')
edge('25b:16','מעשה וגזרו תענית בלוד כו\'','hallelq','lod','quotation','editorial_reconstruction')
claim('26b:7','חסורי מיחסרא והכי קתני בשלשה פרקים כהנים נושאין את כפיהן כל זמן שמתפללין ויש מהן ארבעה פעמים ביום','The corrected formulation says priests bless at each prayer on the three occasions; some occasions have four prayers.',mode='reconciled',label='fourcorrect')
question('26b:7','תעניות ומעמדות מי איכא מוסף','Do fasts and maamadot have musaf?','musafq')
edge('26b:7','חסורי מיחסרא והכי קתני','fourcorrect','mishfour','correction')
edge('26b:7',None,'fourcorrect','musafq','answer')
claim('26b:8','א"ר נחמן אמר רבה בר אבוה זו דברי רבי מאיר','Rav Nahman reports Rabbah bar Avuha identifying the Mishnah as Rabbi Meir\'s view.','רבה בר אבוה',label='meirattrib',chain=['רב נחמן'])
add('26b:8','attributions',dict(surface='רב נחמן',role='transmitter',candidates=['רב נחמן'],scope=labels['meirattrib'],transmission_chain=['רב נחמן','רבה בר אבוה']),'א"ר נחמן אמר רבה בר אבוה',links=[labels['meirattrib']])
claim('26b:8','אבל חכמים אומרים שחרית ומוסף יש בהן נשיאת כפים מנחה ונעילה אין בהן נשיאת כפים','The sages allow priestly blessing at morning and musaf but not afternoon and closing prayer.','חכמים',label='sagesbless')
claim('26b:9',"מאן חכמים ר' יהודה היא",'The sages in that report are Rabbi Yehuda.',label='yehudaidentify')
claim('26b:9',"שחרית ומוסף מנחה ונעילה כולן יש בהן נשיאת כפים דברי ר\"מ",'Rabbi Meir permits priestly blessing at all four prayers.','רבי מאיר',label='meirbless')
claim('26b:9',"רבי יוסי אומר נעילה יש בה נשיאת כפים מנחה אין בה נשיאת כפים",'Rabbi Yose permits blessing at closing prayer but not afternoon.','רבי יוסי',label='yosebless')
edge('26b:8',None,'meirattrib','mishfour','qualification')
edge('26b:9',None,'yehudaidentify','sagesbless','qualification')
claim('26b:10',None,'Rabbi Meir reasons that the usual afternoon prohibition is because of drunkenness, absent on a fast.','רבי מאיר',label='meirreason')
claim('26b:11',None,'Rabbi Yehuda applies the decree to afternoon and closing prayer, associated with drunkenness on ordinary days; morning and musaf are exempt.','רבי יהודה',label='yehudareason')
claim('26b:12',None,'Rabbi Yose applies the decree to daily afternoon prayer but not to closing prayer, which is not daily.','רבי יוסי',label='yosereason')
claim('26b:13','אמר רב יהודה אמר רב הלכה כרבי מאיר','Rav Yehuda reports Rav ruling according to Rabbi Meir.','רב',label='ravmeir',chain=['רב יהודה'])
claim('26b:13','ורבי יוחנן אמר נהגו העם כרבי מאיר','Rabbi Yohanan says the people have practiced according to Rabbi Meir.','רבי יוחנן',label='yohanan')
claim('26b:13','ורבא אמר מנהג כרבי מאיר','Rava says the custom accords with Rabbi Meir.','רבא',label='ravacustom')
claim('26b:14',None,'The anonymous continuation distinguishes public teaching for halakha, instruction without public exposition for custom, and nonintervention without instruction for popular practice.',label='practicelevels')
claim('26b:15','ורב נחמן אמר הלכה כרבי יוסי','Rav Nahman rules according to Rabbi Yose.','רב נחמן',label='nahmanyose')
claim('26b:15','והלכה כרבי יוסי','The anonymous local ruling is according to Rabbi Yose.',label='localyose')
claim('26b:15','כיון דבסמוך לשקיעת החמה קא פרשי כתפלת נעילה דמיא','Current fast-day afternoon blessing is explained as resembling closing prayer because it occurs near sunset.',label='nearset')
edge('26b:15',None,'localyose','mishfour','qualification')
edge('26b:15',None,'nearset','yosebless','qualification')

claim('27a:3',None,'The Gemara clarifies the Mishnah introduction as both identifying maamadot and asking why they were instituted, grounding them in Numbers 28:2.',label='maamadintro')
edge('27a:3',None,'maamadintro','maamadverse','qualification')
claim('27a:5',None,'A baraita\'s count is corrected: twelve of the twenty-four watches were in Jericho; half ascended from elsewhere and half from Jericho to provide water and food.',label='jericho')
claim('27a:6','אמר רב יהודה אמר שמואל כהנים ולוים וישראלים מעכבין את הקרבן','Rav Yehuda reports Shmuel: priests, Levites and Israelites are indispensable to the offering.','שמואל',label='shmuelmaamad',chain=['רב יהודה'])
claim('27a:6','במתניתא תנא ר"ש בן אלעזר כהנים ולוים וכלי שיר מעכבין את הקרבן','A baraita attributes to Rabbi Shimon ben Elazar that priests, Levites and musical instruments are indispensable.','רבי שמעון בן אלעזר',label='rsbe')
claim('27a:6','מר סבר עיקר שירה בפה ומר סבר עיקר שירה בכלי','The distinction concerns whether the essential song is vocal or instrumental.',label='songdist',unc=['Unlabeled מר alternatives are not assigned by mere name order; the preceding explicitly listed requirements support the contrast.'])
claim('27a:7',None,'Rav Hama bar Gurya reports Rav: Moses instituted eight watches, Samuel expanded to sixteen, and David to twenty-four.','רב',label='eight',chain=['רב חמא בר גוריא'])
claim('27a:8',None,'An objection cites David and Samuel jointly establishing twenty-four; the answer reads this as establishment on their foundation.',label='foundation')
claim('27a:9',None,'Another baraita states Moses instituted sixteen, later expanded to twenty-four as Eleazar\'s descendants grew.',label='sixteen')
claim('27a:10',None,'The additional verse excludes the proposed alternative growth of Ithamar and challenges Rav Hama bar Gurya.',mode='challenged',label='hamaobjection')
claim('27a:11',None,'The response offered for Rav Hama bar Gurya is that tannaim differ and he follows the baraita stating eight.',mode='reconciled',label='hamafallback')
edge('27a:10',None,'hamaobjection','eight','objection'); edge('27a:11',None,'hamafallback','hamaobjection','answer')
claim('27b:1',None,'The prophets divided the four returning watches into twenty-four and allotted six shares to each.',label='returnwatches')
claim('27b:2',None,'The prophets stipulated that an earlier leading watch returning later would not displace Jedaiah from its allotted primary place.',label='watchpriority')
claim('27b:3','א"ר יעקב בר אחא אמר רב אסי אלמלא מעמדות לא נתקיימו שמים וארץ','Rabbi Yaakov bar Aha reports Rav Asi: without maamadot heaven and earth would not endure.','רב אסי',label='asimaamad',chain=['רבי יעקב בר אחא'])
edge('27b:3',None,'asimaamad','creation','support')
claim('27b:4',None,'In the reported Abraham dialogue, God denies destroying Israel as in the flood or dispersion and points to offerings.',label='abraham')
claim('27b:5',None,'The dialogue extends to absence of the Temple: reading the offerings is counted as offering them, with forgiveness.',label='sacrificereading')
claim('27b:6',None,'Watch members pray for acceptance of offerings; maamad members fast Monday through Thursday, including petitions for seafarers and desert travelers.',label='fastpurposes')
claim('27b:7',None,'Wednesday concerns childhood illness, Thursday pregnancy and nursing; Friday fasting is omitted for Shabbat honor, all the more Shabbat.',label='fastpurposes2')
claim('27b:8',"אמר ר' יוחנן מפני הנוצרים",'Rabbi Yohanan explains Sunday nonfasting as because of the Christians.','רבי יוחנן',label='christians')
claim('27b:8',"ר' שמואל בר נחמני אמר מפני שהוא שלישי ליצירה",'Rabbi Shmuel bar Nahmani explains it as the third day of creation.','רבי שמואל בר נחמני',label='creationthird')
claim('27b:9',None,'Resh Lakish explains Sunday nonfasting through loss of the additional soul given before Shabbat; he interprets שבת וינפש accordingly.','ריש לקיש',label='extrasoul')
for label in ['christians','creationthird','extrasoul']: edge('27b:8' if label!='extrasoul' else '27b:9',None,label,'sunday','qualification','editorial_reconstruction')
question('27b:10',None,'How can the five verses of Bereshit supply two readers when each must read at least three verses?','versesq')
claim('27b:11','רב אמר דולג','Rav says to repeat a verse.','רב',label='repeat')
claim('27b:11','ושמואל אמר פוסק','Shmuel says to divide a verse.','שמואל',label='divide')
claim('27b:11','קסבר כל פסוקא דלא פסקיה משה אנן לא פסקינן ליה','Rav refuses dividing a verse Moses did not divide.','רב',label='mosesdivision')
claim('27b:12',None,'The objection cites Hanina Qara\'s limited permission for schoolchildren; Shmuel answers that inability to do otherwise also applies here.','שמואל',label='impossible',unc=['Composite context summary preserves objection and answer; not a new core cell or exhaustive context claim extraction.'])
claim('27b:13',None,'Shmuel avoids repetition because of decrees concerning entrants and those leaving.','שמואל',label='entrants')
claim('27b:14',None,'A baraita on five/six-verse sections appears to demand extension into another section rather than repetition or division.',mode='challenged',label='readingchallenge')
claim('28a:1','דאית ליה רווחא','The distinction is that there there is room to extend the reading.',mode='reconciled',label='room')
edge('27b:11',None,'repeat','versesq','answer'); edge('27b:11',None,'divide','versesq','answer')
edge('27b:14',None,'readingchallenge','repeat','objection'); edge('27b:14',None,'readingchallenge','divide','objection')
edge('28a:1',None,'room','readingchallenge','answer')
edge('27b:10',None,'versesq','sunread','qualification')
question('28a:2',None,'Does the Mishnah prescribe written reading in morning and musaf or only morning, with oral reading later?','oralq')
claim('28a:3',None,'A baraita resolves written reading at morning and musaf; for afternoon Rabbi Yose rejects an individual\'s public oral Torah recitation and says all read orally as with Shema.',label='oralanswer')
edge('28a:3',None,'oralanswer','oralq','answer')

# Atomic conditions explicitly retained separately from the source's paired summaries.
for ref,q,p,h,condition,label in [
('25b:10','קודם הנץ החמה לא ישלימו','They do not complete the fast.','רבי מאיר','rain before sunrise','meirbefore'),
('25b:10','לאחר הנץ החמה ישלימו','They complete the fast.','רבי מאיר','rain after sunrise','meirafter'),
('25b:10','קודם חצות לא ישלימו','They do not complete the fast.','רבי יהודה','rain before noon','yehudabefore'),
('25b:10','לאחר חצות ישלימו','They complete the fast.','רבי יהודה','rain after noon','yehudaafter'),
('25b:11',"קודם ט' שעות לא ישלימו",'They do not complete the fast.','רבי יוסי','rain before nine hours','yosebefore'),
('25b:11',"לאחר ט' שעות ישלימו",'They complete the fast.','רבי יוסי','rain after nine hours','yoseafter')]: claim(ref,q,p,h,[condition],mode='conditional',label=label)

# Source-backed zero rationales distinguish missing explicit questions/positions/edges from absences of content.
zero={
'questions':{
'25b:4':'No punctuated interrogative or analytic challenge; graves wording retained as rhetorical uncertainty on the claim.',
'25b:5':'Prayer and heavenly explanation contain no explicit interrogative; murmuring content is unspecified.',
'25b:8':'Elazar asserts an explanation and quotes Scripture without a question.',
'25b:9':'Rabbah reports a vision and commands of Ridya without asking a question.',
'25b:10':'The baraita directly states before/after rules; no question wording occurs.',
'25b:11':'Yose adds a rule and precedent, not a question.',
'25b:12':'Ami\'s corrective שנינו is declarative; people\'s praise inference is likewise declarative.',
'25b:13':'למה הדבר דומה is the parable formula, not an independent unresolved question.',
'25b:14':'למה הדבר דומה introduces the stated analogy; no independent question is posed.',
'26a:3':'Mishnah directly lists times; explicit musaf challenge occurs only in 26b:7 context.',
'26a:5':'Institution of watches is an answer by narrative declaration, with no question in this segment.',
'26a:6':'Schedule and reasons are declared; Sunday question occurs only later in 27b:8.',
'26a:7':'Six day-specific reading pairs contain no question; verse-count problem is downstream context.'},
'positions':{
'26a:4':'Anonymous Mishnah rationale and question have no named holder here.',
'26a:5':'Prophets are institutional actors, not attributed speakers or holders of an alternative position.',
'26a:6':'Anonymous Mishnah schedule has no named authority in this segment.',
'26a:7':'Anonymous day-by-day schedule has no named holder in this segment.',
'25b:15':'Answer remains anonymous; seeking a criterion according to Shmuel HaKatan does not explicitly make him the speaker.',
'26a:3':'Anonymous Mishnah surface has no locally named holder; downstream identification is preserved separately.'},
'edges':{
'25b:10':'The baraita juxtaposes two threshold rules without an explicit argument or question; no unsupported objection/answer edge is manufactured. Continuation is anchored at25b:11 and Ami correction at25b:12.',
'26a:3':'Surface list contains no explicit internal argument; downstream correction edges are anchored in context26b:7/8/15.',
'26a:4':'Verse and rationale prepare the institution; answer relation is anchored in following26a:5.'}}
coverage=[]; omissions=[]
for ref in core:
    sid=seg(ref)['id']
    for layer in job['required_layers']:
        ids=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
        if layer=='reconciliation':
            ids=[]; rationale=notes[ref]; result='none_found_after_pass'
        elif ids: rationale=notes[ref]; result='records_found'
        else:
            rationale=notes[ref] if ref=='26a:2' else zero.get(layer,{}).get(ref)
            assert rationale,(ref,layer,'missing specific zero rationale')
            result='none_found_after_pass'
            omissions.append(dict(ref='Taanit '+ref,layer=layer,rationale=rationale))
        coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=rationale))
proposal=dict(schema_version='2.0.0-production',tractate='Taanit',owner=AGENT,epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id=AGENT,model_id=None),records=records,coverage=coverage,open_tails=[r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'])

def verify():
    p=read(OUT/'initial_reading.json')
    spec=importlib.util.spec_from_file_location('isolated_native',OUT/'native_runner.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    native=mod.validate_apply(mod.empty(),p,segments,{k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
    assert len(p['coverage'])==160 and {c['segment_id'] for c in p['coverage']}=={seg(r)['id'] for r in core}
    rs={r['id']:r for r in p['records']}
    for r in p['records']:
        c=r['content']; required=[]
        if r['layer']=='claims': required=[c['scope']]; assert rs[c['scope']]['layer']=='structure'
        if r['layer']=='attributions': required=[c['scope']]; assert rs[c['scope']]['layer'] in ['claims','questions','utterances','positions']
        if r['layer']=='positions': required=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
        if r['layer']=='edges': required=[c['source_id'],c['target_id']]
        assert all(x in r['links'] for x in required),(r['id'],'scope/link closure')
    for c in p['coverage']:
        if c['layer']=='reconciliation': continue
        expected={r['id'] for r in p['records'] if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
        assert set(c['record_ids'])==expected,'coverage reverse closure'
    return dict(status='PASS',native_entrypoint='exact pinned runner.validate_apply(empty(), proposal, source-derived segment map, neutral contract)',native_runner_sha256=sha((OUT/'native_runner.py').read_bytes()),initial_reading_sha256=sha((OUT/'initial_reading.json').read_bytes()),native_record_count=len(native['records']),core_segments=20,core_cells=160,context_segments=len(context_refs),checks=['Draft202012 schema via native runner','native quote/codepoint offsets','native duplicate ids','native typed foreign keys and argument/continuation endpoints','native links and active dependency validity','native exact primary partitions','native open_tails equality','native coverage types and evidence scope','supplemental scope/link and reverse coverage closure'],comparison_performed=False,canonical_submission=False,ml_eligible=False)

if '--verify-only' in sys.argv:
    receipt=verify()
    manifest=read(OUT/'FREEZE.json')
    for name,h in manifest['sha256'].items(): assert sha((OUT/name).read_bytes())==h,name
    print(json.dumps(receipt,ensure_ascii=False)); sys.exit(0)

save('NEUTRAL_JOB.json',JOB.read_bytes())
save('native_runner.py',Path(job['native_validator']['path']).read_bytes())
save('schema.json',Path(job['common_documents'][1]['path']).read_bytes())
save('PROTOCOL.md',Path(job['common_documents'][0]['path']).read_bytes())
save('initial_reading.json',proposal)
save('source_claim_inventory.json',[dict(id=r['id'],evidence=r['evidence'],content=r['content'],uncertainty=r['uncertainty'],core=any(segments[e['segment_id']]['ref'] in job['core_refs'] for e in r['evidence'])) for r in records if r['layer']=='claims'])
save('omission_inventory.json',dict(zero_cells=omissions,reconciliation=[dict(ref='Taanit '+ref,source_based_reread=notes[ref]) for ref in core],unsupported_inferences_excluded=['anonymous alternatives assigned by order','Shmuel HaKatan equated with Shmuel','Rabbi Elazar equated with Rabbi Eliezer','Rav Asi equated with Rav','Rabbi Yehuda Nesia equated with Rabbi Yehuda','joint Abaye/Rava explanation treated as dispute','Mishnah four-prayer surface treated as universal after correction','practical halakha inferred from a locally preserved rejected plan']))
save('context_inventory.json',dict(fully_reviewed_context=[seg(r) for r in context_refs],incidental_display_refs=[f'Taanit 19a:{i}' for i in range(12,16)]+[f'Taanit 26a:{i}' for i in range(9,15)]+[f'Taanit 26b:{i}' for i in range(1,7)]+[f'Taanit 28a:{i}' for i in range(4,19)],display_correction='A shell label incorrectly printed index36 as18a. Actual deterministic coordinate is19a; only19a:11 was used as reviewed Lod context. No18a source was read by that command.',limits='Context is read for core interpretation, not credited as full eight-layer context extraction. Relevant local continuations reach28a:3. No whole-tractate completeness or practical ruling certification is claimed.'))
save('exposure.json',dict(agent=AGENT,authorization_notice_sha256=AUTH,authorization_record_opened=False,source_only=True,producer_exposure=False,prior_reviews_opened=False,handoff_opened=False,coordinator_reported_parent_read_handoff=True,allowed_inputs=[dict(path=str(JOB),sha256=sha(JOB.read_bytes()))]+pins,core_refs=job['core_refs'],full_source_bytes_parsed_for_coordinate_access=True,semantic_display_only='core plus context inventory, including explicitly incidental page displays',comparison_performed=False,qualification='AI provisional source-only reading; not human scholarly certification; no production acceptance or ML qualification'))
save('native_mapping.json',dict(adapter=False,proposal_is_native=True,runner_original_sha256=job['native_validator']['sha256'],mapping={'neutral source coordinate manifest':'same deterministic IDs/ref/index/text hash', 'pinned common schema/protocol':'exact byte copies beside isolated native_runner.py', 'neutral source/hash/tractate':'native contract j containing the four fields consumed by validate_apply', 'source-only graph':'unchanged native proposal records/coverage/open_tails', 'state':'native empty(), no production accepted state'},execution='Import exact copied runner and invoke validate_apply; never init, submit, replay, load a production job or access a production manifest. All writes restricted to review output directory.'))
receipt=verify()
save('validation_receipt.json',receipt)
names=['build_initial.py','NEUTRAL_JOB.json','native_runner.py','schema.json','PROTOCOL.md','initial_reading.json','source_claim_inventory.json','omission_inventory.json','context_inventory.json','exposure.json','native_mapping.json','validation_receipt.json']
save('FREEZE.json',dict(status='SOURCE_ONLY_INITIAL_READING_FROZEN',agent=AGENT,sha256={n:sha((OUT/n).read_bytes()) for n in names},verify_only_command='python "'+str(OUT/'build_initial.py')+'" --verify-only',comparison_performed=False))
print(json.dumps(receipt,ensure_ascii=False))
