"""Independent manually authored source reading. Helpers serialize, never infer semantics."""
import json, hashlib, datetime, pathlib, collections
import jsonschema
O=pathlib.Path(__file__).parent
N=pathlib.Path('F:/Sefaria_QA/resume_20261206/wave_queues/Megillah/block_01/NEUTRAL_SOURCE_JOB.json')
S=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json')
C=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
def sha(b): return hashlib.sha256(b).hexdigest()
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def freeze(name,obj):
    p=O/name
    b=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    with p.open('xb') as f:f.write(b)
    return sha(b)
pins={N:'829a016aceb53e8be3db2597cb5803b0fd7212f15bcf823355f3f3f3985a5756',S:'1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87',C/'schema.json':'43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa',C/'PROTOCOL.md':'ee727cd4cb9f19f893a2d4f2232c7df0e9e323647d7336c6eae3edbc86b1ceb2'}
for p,h in pins.items():assert sha(p.read_bytes())==h,str(p)
n=json.loads(N.read_bytes()); source=json.loads(S.read_bytes())
rows={r['ref'].replace('Megillah ',''):r for r in n['core']+n['read_only_context']}
for r in rows.values():
    i,j=r['source_index']; assert source['text'][i][j]==r['text']; assert sha(r['text'].encode())==r['text_sha256']
core=n['core']; assert [r['ref'] for r in core]==['Megillah 11a:'+str(x) for x in range(15,25)]+['Megillah 11b:'+str(x) for x in range(1,11)]
R=[]; U={}; Q={}; ids={}; notes={}
def ev(ref,quote=None):
    r=rows[ref];t=r['text'];q=t if quote is None else quote;a=t.index(q)
    return dict(segment_id=r['id'],start_char=a,end_char=a+len(q),quote=q)
def rec(key,layer,ref,content,quote=None,origin='source_paraphrase',unc=(),links=(),evidence=None):
    rid='ind.m01.'+key
    assert rid not in ids
    r=dict(id=rid,layer=layer,evidence=evidence or [ev(ref,quote)],content=content,origin=origin,uncertainty=list(unc),links=list(links))
    R.append(r);ids[rid]=r;return rid
def claim(key,ref,prop,holder='anonymous exposition',quote=None,mode='asserted',conditions=(),unc=(),role='exegesis',surface=None,chain=()):
    u=rec(key+'.u','utterances',ref,dict(textual_voice=holder,discourse_role=role,composition='atomic'),quote,unc=unc)
    c=rec(key+'.c','claims',ref,dict(proposition=prop,conditions=list(conditions),scope='Megillah '+ref,assertion_mode=mode),quote,unc=unc,links=[u])
    candidates=holder.split('|')
    atrole='anonymous' if holder.startswith('anonymous') else 'speaker'
    rec(key+'.a','attributions',ref,dict(surface=surface or holder,role=atrole,candidates=candidates,scope=u,transmission_chain=list(chain)),quote,origin='editorial_inference' if surface is None else 'source_paraphrase',unc=unc,links=[u,c])
    p=rec(key+'.p','positions',ref,dict(holder_candidates=candidates,claim_id=c,question_id=None,conditions=list(conditions),local_status=mode),quote,unc=unc,links=[c])
    U[key]=c;return c
def question(key,ref,text,quote,conditions=()):
    u=rec(key+'.u','utterances',ref,dict(textual_voice='anonymous dialectical voice',discourse_role='question_or_objection',composition='atomic'),quote)
    q=rec(key+'.q','questions',ref,dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status='partial'),quote,links=[u]);Q[key]=q;return q
def edge(key,ref,a,b,relation,quote=None,explicit=True):
    return rec(key,'edges',ref,dict(source_id=a,target_id=b,relation=relation,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),quote,origin='source_paraphrase' if explicit else 'editorial_inference',links=[a,b])

# Primary partitions are manually grouped by the source's successive topics.
groups=[('name',['11a:15','11a:16'],'Explanations of Ahasuerus name','closed'),('identity',['11a:17','11a:18'],'Continuity of wickedness, righteousness and humility','closed'),('selfrule',['11a:19'],'Self-accession: praise or blame','closed'),('extent',['11a:20','11a:21'],'Two anonymous interpretations of geographical extent and parallel','closed'),('provinces',['11a:22'],'127 provinces and surplus wording','closed'),('worldrule',['11a:23','11a:24']+['11b:'+str(i) for i in range(1,6)],'Three world rulers and exclusions','closed'),('chronology',['11b:'+str(i) for i in range(6,11)],'Seventy-year calculations, continuing into context','open_right')]
for key,refs,title,boundary in groups:
    rec('structure.'+key,'structure',refs[0],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]),evidence=[ev(x) for x in refs])

claim('rav_name','11a:15','Ahasuerus is described as brother and contemporary/peer of the head, Nebuchadnezzar.','Rav',quote='אחשורוש אמר רב אחיו של ראש ובן גילו של ראש',surface='רב',unc=['בן גילו is preserved as the source formulation; chronological equivalence is not independently asserted.'])
claim('head','11a:15','The head is Nebuchadnezzar, identified through Daniel 2:38.','anonymous exposition',quote='אחיו של ראש אחיו של נבוכדנצר הרשע שנקרא ראש שנאמר (דניאל ב, לח) אנת הוא רישא די דהבא')
claim('kill','11a:15','Nebuchadnezzar killed; Ahasuerus sought to kill.','anonymous exposition',quote='בן גילו של ראש הוא הרג הוא ביקש להרוג')
claim('destroy','11a:15','Nebuchadnezzar destroyed; Ahasuerus sought destruction, with Ezra 4:6 cited.','anonymous exposition',quote='הוא החריב הוא ביקש להחריב שנאמר (עזרא ד, ו) ובמלכות אחשורוש בתחלת מלכותו כתבו שטנה על יושבי יהודה וירושלם')
for k in ['head','kill','destroy']:edge('explain_'+k,'11a:15',U[k],U['rav_name'],'support')
claim('shmuel_name','11a:16','The name evokes Israelite faces blackened like a pot in his days.','Shmuel',quote='ושמואל אמר שהושחרו פניהם של ישראל בימיו כשולי קדרה',surface='שמואל')
claim('yohanan_name','11a:16','Whoever remembers him says ach to his head.','Rabbi Yohanan',quote='ורבי יוחנן אמר כל שזוכרו אמר אח לראשו',surface='רבי יוחנן')
claim('hanina_name','11a:16','All became impoverished in his days; Esther 10:1 supports this reading.','Rabbi Hanina',quote='ורבי חנינא אמר שהכל נעשו רשין בימיו שנאמר (אסתר י, א) וישם המלך אחשורוש מס',surface='רבי חנינא')
for key,quote,prop in [
('ahas_wicked','הוא אחשורוש הוא ברשעו מתחילתו ועד סופו','Ahasuerus remained wicked throughout.'),
('esau_wicked','(בראשית לו, מג) הוא עשו הוא ברשעו מתחילתו ועד סופו','Esau remained wicked throughout.'),
('dathan_wicked','(במדבר כו, ט) הוא דתן ואבירם הן ברשען מתחילתן ועד סופן','Dathan and Abiram remained wicked throughout.'),
('ahaz_wicked','(דברי הימים ב כח, כב) הוא המלך אחז הוא ברשעו מתחילתו ועד סופו','Ahaz remained wicked throughout.')]:claim(key,'11a:17',prop,quote=quote)
claim('abraham','11a:18','Abraham remained righteous throughout.',quote='(דברי הימים א א, כז) אברם הוא אברהם הוא בצדקו מתחילתו ועד סופו')
claim('aaron_moses','11a:18','Aaron and Moses remained righteous throughout.',quote='(שמות ו, כו) הוא אהרן ומשה הן בצדקן מתחילתן ועד סופן')
claim('david','11a:18','David retained humility: before his reign toward those greater in Torah, and during his reign toward those greater in wisdom.',quote='(שמואל א יז, יד) ודוד הוא הקטן הוא בקטנותו מתחילתו עד סופו כשם שבקטנותו הקטין עצמו אצל מי שגדול ממנו בתורה כך במלכותו הקטין עצמו אצל מי שגדול ממנו בחכמה')
claim('selfrule','11a:19','The participle המולך indicates that he became king by himself.','Rav',quote='המולך אמר רב שמלך מעצמו',surface='רב')
claim('praise','11a:19','The favorable version explains self-accession by the lack of anyone comparably worthy to rule.','anonymous favorable version',quote='אמרי לה לשבח דלא הוה איניש דחשיב למלכא כוותיה',conditions=['favorable reading of self-accession'])
claim('blame','11a:19','The unfavorable version explains self-accession by great payment despite unfitness for royalty.','anonymous unfavorable version',quote='ואמרי לה לגנאי דלא הוה חזי למלכותא וממונא יתירא הוא דיהב וקם',conditions=['unfavorable reading of self-accession'])
for k in ['praise','blame']:edge('self_'+k,'11a:19',U[k],U['selfrule'],'qualification')
for ref,key,a,b in [('11a:20','india','הודו','כוש'),('11a:21','tipsah','תפסח','עזה')]:
    quote1=('חד אמר '+a+' בסוף העולם ו'+b+' בסוף העולם')
    quote2=rows[ref]['text'][rows[ref]['text'].index('וחד אמר'):]
    claim(key+'_far',ref,a+' and '+b+' stand at opposite ends of the world.','Rav|Shmuel',quote=quote1,surface='רב ושמואל חד אמר',unc=['Anonymous alternative: no individual assignment by name order.'])
    claim(key+'_near',ref,a+' and '+b+' are adjacent; rule over them illustrates rule over the whole world.','Rav|Shmuel',quote=quote2,surface='רב ושמואל וחד אמר',unc=['Anonymous alternative: no individual assignment by name order.'])
edge('parallel_far','11a:21',U['tipsah_far'],U['india_far'],'analogy')
edge('parallel_near','11a:21',U['tipsah_near'],U['india_near'],'analogy')
claim('province_stages','11a:22','Ahasuerus ruled first seven provinces, then twenty, then one hundred.','Rav Hisda',quote='שבע ועשרים ומאה מדינה אמר רב חסדא בתחילה מלך על שבע ולבסוף מלך על עשרים ולבסוף מלך על מאה',surface='רב חסדא')
question('amram','11a:22','Would the same interpretation apply to the numerical wording of Amram lifespan?','אלא מעתה (שמות ו, כ) ושני חיי עמרם שבע ושלשים ומאת שנה מאי דרשת ביה')
claim('surplus','11a:22','Here the province count is surplus after India-to-Cush, permitting derashah; the Amram comparison does not defeat this.',quote='שאני הכא דקרא יתירא הוא מכדי כתיב מהודו ועד כוש שבע ועשרים ומאה מדינה למה לי ש"מ לדרשה:')
question('why_count','11a:22','Why give the province count after India-to-Cush?','מכדי כתיב מהודו ועד כוש שבע ועשרים ומאה מדינה למה לי')
edge('amram_objection','11a:22',Q['amram'],U['province_stages'],'objection')
edge('amram_answer','11a:22',U['surplus'],Q['amram'],'answer')
edge('count_answer','11a:22',U['surplus'],Q['why_count'],'answer')
claim('three','11a:23','A baraita lists Ahab, Ahasuerus and Nebuchadnezzar as the three who ruled the world.','anonymous baraita',quote='תנו רבנן שלשה מלכו בכיפה ואלו הן אחאב ואחשורוש ונבוכדנצר',surface='תנו רבנן')
claim('ahab_witness','11a:23','Ahab sent to every nation and kingdom to seek Elijah, demanding oaths, as the cited verse reports.',quote="אחאב דכתיב (מלכים א יח, י) חי ה' אלהיך אם יש גוי וממלכה אשר לא שלח אדוני שם לבקשך וגו'")
question('ahab_oaths','11a:23','How could Ahab demand their oaths unless he ruled them?','ואי לא דהוה מליך עלייהו היכי מצי משבע להו')
claim('ahab_inference','11a:23','The power to exact oaths is used to infer Ahab dominion over those kingdoms.',quote='ואי לא דהוה מליך עלייהו היכי מצי משבע להו')
edge('ahab_support','11a:23',U['ahab_inference'],U['three'],'support')
edge('ahab_witness_support','11a:23',U['ahab_witness'],U['ahab_inference'],'support')
claim('nebuchadnezzar_world','11a:24','Jeremiah 27:8 is adduced for Nebuchadnezzar worldwide dominion.',quote='נבוכדנצר דכתיב (ירמיהו כז, ח) והיה הגוי והממלכה אשר לא יתן את צוארו בעול מלך בבל')
claim('ahas_world','11a:24','Ahasuerus worldwide dominion refers back to the preceding exposition.',quote='אחשורוש הא דאמרן')
for k in ['nebuchadnezzar_world','ahas_world']:edge(k+'_support','11a:24',U[k],U['three'],'support')
edge('ahas_backref','11a:24',U['india_near'],U['ahas_world'],'support',explicit=False)
question('solomon','11b:1','Why is Solomon absent if only three ruled universally?','ותו ליכא והא איכא שלמה')
claim('solomon_end','11b:1','Solomon is initially excluded because his reign did not endure to completion.',quote='לא סליק מלכותיה',mode='challenged',unc=['The next segment challenges adequacy for the restored-kingship version.'])
edge('solomon_obj','11b:1',Q['solomon'],U['three'],'objection')
edge('solomon_firstanswer','11b:1',U['solomon_end'],Q['solomon'],'answer')
claim('solomon_version1','11b:2','One unnamed view has Solomon king then commoner.','anonymous king-then-commoner view',quote='למ"ד מלך והדיוט',conditions=['the version considered by הניחא'])
claim('solomon_version2','11b:2','Another unnamed view has Solomon king, then commoner, then king again.','anonymous restored-kingship view',quote='למ"ד מלך והדיוט ומלך',conditions=['the alternative version'])
question('solomon_restored','11b:2','How does the exclusion work if Solomon returned to kingship?','הניחא למ"ד מלך והדיוט אלא למ"ד מלך והדיוט ומלך מאי איכא למימר',conditions=['king-commoner-king account'])
claim('solomon_unique','11b:2','Solomon is a different case because he ruled upper and lower realms; sitting on the throne of the Lord is cited.',quote="שלמה מילתא אחריתי הוה ביה שמלך על העליונים ועל התחתונים שנאמר (דברי הימים א כט, כג) וישב שלמה על כסא ה'")
edge('restored_obj','11b:2',Q['solomon_restored'],U['solomon_end'],'objection')
edge('restored_answer','11b:2',U['solomon_unique'],Q['solomon_restored'],'answer')
question('sennacherib','11b:3','Why not include Sennacherib given the claim about all lands?','והא הוה סנחריב דכתיב (ישעיהו לו, כ) מי בכל אלהי הארצות האלה אשר הצילו את ארצם מידי')
claim('jerusalem','11b:3','Sennacherib did not conquer Jerusalem.',quote='הא איכא ירושלים דלא כבשה')
question('darius','11b:4','Why not include Darius, whose decree addresses all peoples over the earth?','והא איכא דריוש דכתיב (דניאל ו, כו) דריוש מלכא כתב לכל עממיא אומיא ולישניא די דיירין בכל ארעא שלמכון יסגא')
claim('darius_seven','11b:4','Darius lacked dominion over seven; his appointment of 120 satraps is cited.',quote='הא איכא שבע דלא מלך עלייהו דכתיב (דניאל ו, ב) שפר קדם דריוש והקים על מלכותא לאחשדרפניא מאה ועשרין')
question('cyrus','11b:5','Why not include Cyrus, who says God gave him all earthly kingdoms?',"והא איכא כורש דכתיב (עזרא א, ב) כה אמר כורש מלך פרס כל ממלכות הארץ נתן לי ה'")
claim('cyrus_boast','11b:5','Cyrus statement is self-praise rather than accepted proof of universal rule.',quote='התם אשתבוחי הוא דקא משתבח בנפשיה:')
for q,c,ref in [('sennacherib','jerusalem','11b:3'),('darius','darius_seven','11b:4'),('cyrus','cyrus_boast','11b:5')]:
    edge(q+'_objection',ref,Q[q],U['three'],'objection');edge(q+'_answer',ref,U[c],Q[q],'answer')
claim('verse_tension','11b:6','The exposition juxtaposes כשבת המלך with בשנת שלש למלכו.',quote='(אסתר א, ב) בימים ההם כשבת המלך וכתיב בתריה בשנת שלש למלכו',role='scriptural_juxtaposition')
question('settled','11b:6','What does כשבת mean in this juxtaposition?','מאי כשבת')
claim('settled_answer','11b:6','כשבת refers to the settling of Ahasuerus mind.','Rava',quote='אמר רבא מאי כשבת לאחר שנתיישבה דעתו',surface='רבא')
claim('ahas_belief','11b:6','Ahasuerus says Belshazzar calculated incorrectly, whereas he will calculate without error.','Ahasuerus represented within Rava exposition',quote='אמר בלשצר חשב וטעה אנא חשיבנא ולא טעינא',mode='rejected',surface='אמר',unc=['Narrative speaker Ahasuerus; his confidence is subsequently rejected in 11b:13.'])
edge('settled_answer_edge','11b:6',U['settled_answer'],Q['settled'],'answer')
edge('settled_reason','11b:6',U['ahas_belief'],U['settled_answer'],'support')
question('calculation','11b:7','What calculation is meant?','מאי היא')
claim('seventy_babel','11b:7','Jeremiah promises visitation after seventy years for Babylon.',quote='דכתיב (ירמיהו כט, י) כי לפי מלאת לבבל שבעים שנה אפקוד אתכם',role='scriptural_citation')
claim('seventy_ruins','11b:7','Daniel cites seventy years for the ruins of Jerusalem.',quote='וכתיב (דניאל ט, ב) למלאות לחרבות ירושלם שבעים שנה',role='scriptural_citation')
claim('belshazzar_sum','11b:7','Belshazzar reckoned 45 years of Nebuchadnezzar, 23 of Evil-merodach and two of his own, totaling seventy.','Belshazzar as narrated',quote='חשוב ארבעין וחמש דנבוכדנצר ועשרים ותלת דאויל מרודך ותרתי דידיה הא שבעים',mode='rejected',unc=['The arithmetic sum is distinguished from the rejected identification of the prophetic terminal date.'])
claim('vessels_first','11b:7','Belshazzar brought out and used Temple vessels after his calculation.',quote='אפיק מאני דבי מקדשא ואשתמש בהו',role='narration')
edge('calculation_answer','11b:7',U['belshazzar_sum'],Q['calculation'],'answer')
question('fortyfive','11b:8','What establishes 45 years for Nebuchadnezzar?','ונבוכדנצר מנלן דארבעין וחמש שנין מלך')
claim('exile_report','11b:8','An unnamed master reports exiles in years seven/eight and eighteen/nineteen.','unnamed cited master',quote='דאמר מר גלו בשבע גלו בשמונה גלו בשמונה עשרה גלו בתשע עשרה',surface='דאמר מר',role='quoted_authority',unc=['Do not identify the unnamed master.'])
claim('exile_jehoiachin','11b:9','Jehoiachin exile occurred seven years from Jehoiakim conquest, the eighth of Nebuchadnezzar.',quote='גלו בשבע לכיבוש יהויקים גלות יהויכין שהיא שמונה לנבוכדנצר')
claim('exile_zedekiah','11b:9','Zedekiah exile occurred eighteen years from Jehoiakim conquest, the nineteenth of Nebuchadnezzar.',quote='גלו בשמונה עשרה לכיבוש יהויקים גלות צדקיהו שהיא תשע עשרה לנבוכדנצר')
claim('nineveh','11b:9','The cited master reports Nineveh conquest in the first year and Jehoiakim conquest in the second.','unnamed cited master',quote='דאמר מר שנה ראשונה כיבש נינוה שניה כיבש יהויקים',surface='דאמר מר',role='quoted_authority')
claim('release','11b:9','Jeremiah 52:31 dates Jehoiachin release by Evil-merodach to the 37th year of his exile.',quote='וכתיב (ירמיהו נב, לא) ויהי בשלשים ושבע שנה לגלות יהויכין מלך יהודה בשנים עשר חדש בעשרים וחמשה לחדש נשא אויל מרודך מלך בבל [בשנת מלכותו] את ראש יהויכין מלך יהודה ויוצא אותו מבית הכלא',role='scriptural_citation')
for k in ['exile_jehoiachin','exile_zedekiah']:edge(k+'_explain','11b:9',U[k],U['exile_report'],'distinction')
edge('conquest_support','11b:9',U['nineveh'],U['exile_jehoiachin'],'support')
claim('fortyfive_sum','11b:10','Eight plus thirty-seven produces forty-five years for Nebuchadnezzar.',quote='תמני ותלתין ושבע הרי ארבעין וחמש דנבוכדנצר')
claim('evil_23','11b:10','The 23 years of Evil-merodach are received tradition.',quote='ועשרין ותלת דאויל מרודך גמרא',unc=['גמרא marks received knowledge here, not a named transmitter.'])
claim('own_two','11b:10','Adding two of Belshazzar yields seventy.',quote='ותרתי דידיה הא שבעין')
claim('no_redemption','11b:10','Belshazzar concluded that Israel would certainly no longer be redeemed.','Belshazzar as narrated',quote='אמר השתא ודאי תו לא מיפרקי',mode='rejected',surface='אמר',unc=['Reported mistaken royal conclusion, not the narrator endorsement.'])
claim('vessels_repeat','11b:10','The narration repeats Belshazzar taking out and using Temple vessels.',quote='אפיק מאני דבי מקדשא ואשתמש בהו',role='narration')
edge('45answer','11b:10',U['fortyfive_sum'],Q['fortyfive'],'answer')
edge('release_support','11b:9',U['release'],U['fortyfive_sum'],'support')
edge('exile_support','11b:9',U['exile_jehoiachin'],U['fortyfive_sum'],'support')
edge('tradition_support','11b:10',U['evil_23'],U['belshazzar_sum'],'support')
edge('45_support','11b:10',U['fortyfive_sum'],U['belshazzar_sum'],'support')
edge('two_support','11b:10',U['own_two'],U['belshazzar_sum'],'support')
edge('royal_inference','11b:10',U['belshazzar_sum'],U['no_redemption'],'support',explicit=False)

# Necessary continuation is represented natively but earns zero coverage cells.
claim('ctx_belshazzar_end','11b:11','Daniel rebuked Belshazzar for the vessels; he was killed that night and Darius received the kingdom.',role='narration')
claim('ctx_ahas_count','11b:12','Ahasuerus counted from Babylon exile, supplementing eight years with one of Belshazzar, five of Darius/Cyrus and two of his own.','Ahasuerus as narrated',mode='rejected',unc=['Royal calculation, rejected in next segment.'])
claim('ctx_vashti','11b:12','After the vessels were used, Satan danced among them and Ahasuerus killed Vashti.',quote='בא שטן וריקד ביניהן והרג את ושתי',role='narration')
question('ctx_correct','11b:13','Did Ahasuerus not calculate correctly?','והא שפיר חשיב')
claim('ctx_wrong_start','11b:13','He too erred: he should have counted from Jerusalem destruction.',quote='איהו נמי מיטעא טעי דאיבעי ליה למימני מחרבות ירושלים')
question('ctx_fourteen','11b:14','With eleven years missing and fourteen years of his reign, why was the Temple work still halted?','סוף סוף כמה בצירן (חדיסר) איהו כמה מלך ארביסר בארביסר דידיה איבעי ליה למיבני בית המקדש אלמה כתיב (עזרא ד, כד) באדין בטילת עבידת בית אלהא די בירושלם')
claim('ctx_partial','11b:14','The counted reigns included partial years.','Rava',quote='אמר רבא שנים מקוטעות הוו',surface='רבא')
claim('ctx_baraita','12a:1','A supporting baraita says Babylon had one more year and Darius completed it.','anonymous baraita',surface='תניא נמי הכי')
claim('ctx_daniel','12a:2','Rava infers from Daniel later understanding that Daniel too had erred in the calculation.','Rava',surface='רבא')
question('ctx_verses','12a:3','How are seventy years for Babylon and for Jerusalem ruins reconciled?',rows['12a:3']['text'])
claim('ctx_visitation','12a:4','Rava assigns the Babylon prophecy to visitation only, exemplified by Cyrus commission to build.','Rava',surface='רבא')
claim('ctx_cyrus_shortfall','12a:5','Rav Nahman bar Rav Hisda expounds God complaint to the Messiah: Cyrus was charged to build and gather exiles but merely invited the people to go up.','Rav Nahman bar Rav Hisda',surface='רב נחמן בר רב חסדא',unc=['The Messiah is the addressee in the exposition; Cyrus is not silently identified as the Messiah.'])
edge('ctx_reject_ahas','11b:13',U['ctx_wrong_start'],U['ahas_belief'],'correction')
edge('ctx_reject_count','11b:13',U['ctx_wrong_start'],U['ctx_ahas_count'],'correction')
edge('ctx_answer_correct','11b:13',U['ctx_wrong_start'],Q['ctx_correct'],'answer')
edge('ctx_answer_fourteen','11b:14',U['ctx_partial'],Q['ctx_fourteen'],'answer')
edge('ctx_baraita_support','12a:1',U['ctx_baraita'],U['ctx_partial'],'support')
edge('ctx_answer_verses','12a:4',U['ctx_visitation'],Q['ctx_verses'],'answer')
edge('ctx_babel_distinction','12a:4',U['ctx_visitation'],U['seventy_babel'],'distinction')
edge('ctx_ruins_correction','11b:13',U['ctx_wrong_start'],U['belshazzar_sum'],'correction',explicit=False)

# Per-segment omission audit: explicit manual review findings, not term matching.
audit=[
'Name exposition: Rav report and anonymous expansions preserved; head verse, killing and destruction distinguished. No explicit question or adversarial edge between alternative etymologies.',
'Three individually named etymologies retained. Their coexistence is not converted into objection edges; poverty verse remains evidence for Hanina.',
'All four wickedness examples retained. Formulaic parallels do not establish an argumentative objection or explicit question.',
'All righteousness examples retained, including David Torah/wisdom condition across pre-reign/reign. No explicit question or directed argument.',
'Rav self-accession separated from two anonymous evaluative versions. No assignment of favorable/unfavorable version to Rav himself beyond his base statement.',
'Both geographical alternatives retained with Rav/Shmuel candidate sets; continuation offers no individual resolution. No explicit question; no unsupported objection edge.',
'Both parallel geographical alternatives and analogy to previous passage retained; no individual name assignment or new unique-topic collapse.',
'Hisda sequence, Amram reductio, surplus-wording distinction and embedded why-count question preserved; final answer limits interpretation to redundant wording.',
'Baraita list, Ahab citation and rhetorical oath question/inference retained. List scrutiny continues across folio boundary.',
'Nebuchadnezzar evidence and Ahasuerus back-reference retained separately. No explicit new question; back-reference target is editorially mapped.',
'Solomon objection and provisional exclusion retained. Mnemonic שסדך is not an independent proposition; following segment prevents finalizing initial answer.',
'Both unnamed Solomon histories, conditional challenge and upper/lower-realm exclusion retained. Neither unnamed view assigned to an external authority.',
'Sennacherib inclusion challenge with scriptural evidence and Jerusalem exception retained.',
'Darius inclusion challenge, 120 officials citation and seven-kingdom deficit retained; no invented name for the anonymous answer.',
'Cyrus inclusion challenge distinguished from the narrator self-boasting answer; his universal claim is not endorsed.',
'Verse juxtaposition, explicit meaning question, Rava answer and represented royal confidence separated; Rava and Ahasuerus are distinct voices.',
'Explicit calculation question, both prophecies, Belshazzar chronology and vessel use retained. Calculation is a rejected prophetic interpretation, not denial of addition.',
'45-year source question and unnamed master exile report retained; following segment identifies counting baselines, not the master name.',
'Two exile baselines, two conquests and release verse preserved. Unnamed master distinct from quoted biblical source; support links reach native numerical claim.',
'45 sum, traditional 23, own two, royal no-redemption conclusion and repeated vessel use retained. Subsequent failure and correction read through 12a:5; chronology structure stays open at core right boundary.'
]
layers=n['required_passes'];coverage=[];inventory=[]
for row,note in zip(core,audit):
    relevant=[r for r in R if any(e['segment_id']==row['id'] for e in r['evidence'])]
    for layer in layers:
        rr=[r['id'] for r in relevant if r['layer']==layer]
        if layer=='reconciliation':rr=[r['id'] for r in relevant]
        rationale=note if layer=='reconciliation' else ('Source pass retained '+str(len(rr))+' native '+layer+' record(s). '+note if rr else 'Source pass found no '+layer+' record: '+note)
        coverage.append(dict(segment_id=row['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if rr else 'none_found_after_pass',record_ids=rr,rationale=rationale))
    inventory.append(dict(ref=row['ref'],segment_id=row['id'],omission_review=note,retained_record_ids=[r['id'] for r in relevant]))
proposal=dict(schema_version='2.0.0-production',tractate='Megillah',owner='independent_source_only_reader',epoch=1,source_sha256=pins[S],protocol_sha256=pins[C/'PROTOCOL.md'],schema_sha256=pins[C/'schema.json'],execution=dict(route='interactive_agent',agent_id='/root/megillah_cycle4_fresh_reader',model_id=None),records=R,coverage=coverage,open_tails=['ind.m01.structure.chronology'])
# Freeze the reading before validation so even a rejected first reading survives.
first_utc=utc(); ph=freeze('FIRST_READING.json',proposal)
ih=freeze('OMISSION_INVENTORY.json',dict(actual_utc=utc(),core=inventory,context_core_credit=0,context_semantically_read=['11a:13-14','11b:11-14','12a:1-5'],additional_context_displayed='Neutral packet and focused display also exposed later context; no block2/3 core activated.',boundary='Core chronology open_right; its local calculations are explained by context through 12a:5. New banquet exposition at 12a:6 marks local transition.',attribution='No named resolution of the 11a:20-21 alternatives in the read continuation.',limitations=['AI provisional; unreviewed; not ML eligible.','Source-only reading; no independent comparison has occurred.']))
errors=[]
try:jsonschema.Draft202012Validator(json.loads((C/'schema.json').read_bytes())).validate(proposal)
except Exception as e:errors.append('schema: '+str(e))
allrows={r['id']:r for r in rows.values()}
for r in R:
    for e in r['evidence']:
        t=allrows[e['segment_id']]['text']
        if t[e['start_char']:e['end_char']]!=e['quote'] or not 0<=e['start_char']<e['end_char']<=len(t):errors.append('evidence '+r['id'])
    for link in r['links']:
        if link not in ids:errors.append('dangling '+link)
    if r['layer']=='edges':
        c=r['content']
        if any(ids[c[k]]['layer'] not in ['claims','utterances','questions','positions'] for k in ['source_id','target_id']):errors.append('edge endpoint '+r['id'])
    if r['layer']=='positions' and ids[r['content']['claim_id']]['layer']!='claims':errors.append('position '+r['id'])
for row in core:
    spans=sorted((e['start_char'],e['end_char']) for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==row['id'])
    cursor=0
    for a,b in spans:
        if a!=cursor:errors.append('partition gap/overlap '+row['ref'])
        cursor=b
    if cursor!=len(row['text']):errors.append('partition end '+row['ref'])
assert len(coverage)==160
assert len({(c['segment_id'],c['layer']) for c in coverage})==160
for c in coverage:
    for rid in c['record_ids']:
        assert any(e['segment_id']==c['segment_id'] for e in ids[rid]['evidence'])
        assert c['layer']=='reconciliation' or ids[rid]['layer']==c['layer']
v=dict(actual_utc=utc(),passed=not errors,errors=errors,core_segments=20,core_cells=160,context_core_cells=0,record_counts=dict(collections.Counter(r['layer'] for r in R)),checks=['pinned hashes','all neutral rows versus original source','exact core coordinates','schema','literal Unicode half-open evidence','foreign keys','native edge endpoint types','primary full character partitions','160 unique core pass cells','coverage evidence in scope'],scholarly_certification=False)
vh=freeze('VALIDATION_FIRST.json',v)
mh=freeze('FIRST_FREEZE_MANIFEST.json',dict(actual_freeze_utc=utc(),first_reading_written_utc=first_utc,files={'FIRST_READING.json':ph,'OMISSION_INVENTORY.json':ih,'VALIDATION_FIRST.json':vh,'build_first_reading.py':sha(pathlib.Path(__file__).read_bytes()),'START_ACK.json':sha((O/'START_ACK.json').read_bytes())},inputs={str(p):h for p,h in pins.items()},comparison_exposure=False,producer_exposure=False,session_id=None,cost_telemetry=None,telemetry_status='unknown',canonical_writes=False,first_reading_preserved=True,validation_passed=not errors,review_state='unreviewed',ml_eligible=False))
print(json.dumps(dict(manifest_sha256=mh,proposal_sha256=ph,validation=v),ensure_ascii=False))
