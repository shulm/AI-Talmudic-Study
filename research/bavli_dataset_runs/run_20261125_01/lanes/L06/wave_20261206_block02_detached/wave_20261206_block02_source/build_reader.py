import json, hashlib, datetime, pathlib
D=pathlib.Path(__file__).parent
P=json.load(open('F:/Sefaria_QA/resume_20261206/wave_queues/Megillah/block_02/NEUTRAL_SOURCE_JOB.json',encoding='utf-8-sig'))
S={x['ref'].split(' ')[1]:x for x in P['core']+P['read_only_context']}
R=[]; claims={}; questions={}
def ev(ref,quote=None):
 s=S[ref]; t=s['text']; q=quote or t; start=t.index(q)
 return dict(segment_id=s['id'],start_char=start,end_char=start+len(q),quote=q)
def rec(id,layer,ref,content,quote=None,origin='source_paraphrase',uncertainty=None,links=None):
 R.append(dict(id=id,layer=layer,evidence=[ev(ref,quote)],content=content,origin=origin,uncertainty=uncertainty or [],links=links or []))
 return id
def c(key,ref,quote,holder,prop,conditions=None,mode='asserted',uncertainty=None,chain=None):
 conditions=conditions or []; hs=holder if isinstance(holder,list) else [holder]
 cid='r_c_'+key
 rec(cid,'claims',ref,dict(proposition=prop,conditions=conditions,scope='Megillah '+ref,assertion_mode=mode),quote,uncertainty=uncertainty)
 uid=rec('r_u_'+key,'utterances',ref,dict(textual_voice=' / '.join(hs),discourse_role='source assertion' if mode=='asserted' else mode,composition='atomic'),quote,uncertainty=uncertainty,links=[cid])
 rec('r_a_'+key,'attributions',ref,dict(surface=' / '.join(hs),role='anonymous' if hs==['anonymous sugya'] else ('quoted_authority' if chain else 'position_holder'),candidates=hs,scope=cid,transmission_chain=chain or []),quote,uncertainty=uncertainty,links=[uid,cid])
 if chain:
  rec('r_t_'+key,'attributions',ref,dict(surface=chain[0],role='transmitter',candidates=[chain[0]],scope=cid,transmission_chain=chain),quote,links=[cid])
 rec('r_p_'+key,'positions',ref,dict(holder_candidates=hs,claim_id=cid,question_id=None,conditions=conditions,local_status=mode),quote,uncertainty=uncertainty,links=[cid])
 claims[key]=cid
 return cid
def q(key,ref,quote,form,conditions=None):
 questions[key]=rec('r_q_'+key,'questions',ref,dict(formulation=form,question_origin='explicit',conditions=conditions or [],answer_set_status='partial'),quote)
 return questions[key]
def e(key,ref,quote,src,tgt,relation):
 return rec('r_e_'+key,'edges',ref,dict(source_id=src,target_id=tgt,relation=relation,explicitness='source_explicit'),quote,links=[src,tgt])
titles=['Belshazzar rebuked and killed; Darius succeeds','Ahasuerus recalculates and misuses Temple vessels','Ahasuerus counted from wrong terminus','Fourteenth-year objection and partial regnal years','Baraita supports incomplete-year calculation','Daniel too erred in calculation','Contradictory seventy-year verses','Visitation distinguished from completion','Cyrus and the divine complaint','Reciprocal Persian/Median offices','Priestly garments at royal display','Rav/Shmuel anonymous wise/foolish king alternatives','Students and Rashbi debate grounds of destruction','Outward worship and outward threat','Rav/Shmuel anonymous venue alternatives and baraita','Hur and karpas interpretations','Gold/silver couches disagreement','Bahat and shesh stones','Dar and soheret alternatives','Temple-vessel warning and aged wine']
for s,title in zip(P['core'],titles):
 ref=s['ref'].split(' ')[1]
 rec('r_s_'+ref.replace(':','_'),'structure',ref,dict(title=title,primary=True,boundary='open_left' if ref=='11b:11' else 'closed',legacy_ids=[]),origin='editorial_inference')

c('danrebuke','11b:11','ועל מרי שמיא התרוממת ולמאניא די בייתיה היתיו קדמך','Daniel (scriptural quotation)','Daniel rebukes Belshazzar for exalting himself against Heaven and bringing Temple vessels before him.')
c('beldeath','11b:11','ביה בליליא קטיל בלשאצר מלכא [כשדאי]','anonymous sugya','Belshazzar was killed that night, as Daniel 5:30 states.')
c('darius','11b:11','ודריוש מדאה קבל מלכותא כבר שנין שתין ותרתין','anonymous sugya','Darius the Mede received the kingdom at sixty-two, as Daniel 6:1 states.')
c('achcount','11b:12','אמר איהו מיטעא טעי אנא חשיבנא ולא טעינא','Ahasuerus (reported speech)','Ahasuerus claims Belshazzar erred but he himself will calculate without error.',mode='rejected',uncertainty=['Pronoun identified by 11b:6 continuation; historical speech represented by sugya.'])
q('babel','11b:12','מי כתיב למלכות בבל לבבל כתיב מאי לבבל','What does לבבל denote rather than the kingdom of Babylon?')
c('exilecount','11b:12','לגלות בבל','Ahasuerus (reported calculation)','The seventy years are counted from Babylonian exile.',mode='rejected')
c('eightyears','11b:12','כמה בצירן תמני חשיב ועייל חילופייהו חדא דבלשצר וחמש דדריוש וכורש ותרתי דידיה הא שבעין','Ahasuerus (reported calculation)','He replaces eight missing years with one of Belshazzar, five of Darius and Cyrus, and two of his own to reach seventy.',mode='rejected')
c('noredemption','11b:12','כיון דחזי דמלו שבעין ולא איפרוק אמר השתא ודאי תו לא מיפרקי','Ahasuerus (reported speech)','He concludes Israel will no longer be redeemed.',conditions=['His calculated seventy years elapsed without redemption'],mode='rejected')
c('vessels','11b:12','אפיק מאני דבי מקדשא ואשתמש בהו','anonymous sugya','Ahasuerus brought out and used Temple vessels.')
c('vashti','11b:12','בא שטן וריקד ביניהן והרג את ושתי','anonymous sugya','Satan came and danced among them, and Vashti was killed.',uncertainty=['Causative narrative; no independent historical validation.'])
q('correctcount','11b:13','והא שפיר חשיב','But did he not calculate correctly?')
c('ruins','11b:13','איהו נמי מיטעא טעי דאיבעי ליה למימני מחרבות ירושלים','anonymous sugya','Ahasuerus also erred: he should have counted from Jerusalem’s destruction.')
q('fourteenth','11b:14','סוף סוף כמה בצירן (חדיסר) איהו כמה מלך ארביסר בארביסר דידיה איבעי ליה למיבני בית המקדש אלמה כתיב (עזרא ד, כד) באדין בטילת עבידת בית אלהא די בירושלם','If eleven years remain and he ruled fourteen, why was Temple construction still suspended when it should have resumed in his fourteenth year?',conditions=['Assumption of complete regnal years'])
c('partialyears','11b:14','אמר רבא שנים מקוטעות הוו','Rava','The counted reigns included partial years; treating them as full years caused the discrepancy.')
c('baraitayear','12a:1','ועוד שנה אחרת לבבל ועמד דריוש והשלימה','anonymous baraita','One additional year remained for Babylon, completed by Darius.')
c('danielerror','12a:2','אמר רבא אף דניאל טעה בהאי חושבנא','Rava','Daniel too erred in this calculation.')
c('binoti','12a:2','מדקאמר בינותי מכלל דטעה','Rava / explanatory continuation','The word בינותי implies previous error.',uncertainty=['Explanatory continuation not separately named.'])
q('verses','12a:3','מ"מ קשו קראי אהדדי כתיב (ירמיהו כט, י) מלאות לבבל וכתיב (דניאל ט, ב) לחרבות ירושלם','How reconcile counting for Babylon with counting for Jerusalem’s ruins?')
c('visitation','12a:4','אמר רבא לפקידה בעלמא','Rava','The Babylonian deadline refers to visitation alone, not the completed rebuilding.',mode='reconciled')
c('cyrusedict','12a:4','והיינו דכתיב (עזרא א, ב) כה אמר כורש מלך פרס כל ממלכות הארץ נתן לי ה\' אלהי השמים והוא פקד עלי לבנות לו בית בירושלם','Cyrus (scriptural quotation)','Cyrus declares that God charged him to build a house in Jerusalem.')
q('messiah','12a:5','וכי כורש משיח היה','Was Cyrus the Messiah?')
c('complaint','12a:5','אלא א"ל הקב"ה למשיח קובל אני לך על כורש','God (homiletic quoted speech)','God addresses the Messiah with a complaint about Cyrus.',chain=['Rav Nahman bar Rav Hisda','God (homiletic speech)'])
c('cyrusfailure','12a:5','אני אמרתי הוא יבנה ביתי ויקבץ גליותי והוא אמר (עזרא א, ג) מי בכם מכל עמו ויעל','God (homiletic quoted speech)','Cyrus was meant to build God’s house and gather exiles, but merely invited individuals to ascend.',chain=['Rav Nahman bar Rav Hisda','God (homiletic speech)'])
q('persia','12a:6','חיל פרס ומדי הפרתמים וכתיב למלכי מדי ופרס','Why is Persia/Media ordered differently in the verses?')
c('persian','12a:6','אי מינן מלכי מינייכו איפרכי','Rava','The parties agreed that when kings come from one people, governors come from the other.',conditions=['Kings drawn from one of Persia/Media'])
c('median','12a:6','ואי מינייכו מלכי מינן איפרכי','Rava','The agreement is reciprocal when kings come from the other people.',conditions=['Kings drawn from the other of Persia/Media'])
c('garments','12a:7','א"ר יוסי בר חנינא מלמד שלבש בגדי כהונה','Rabbi Yosi bar Hanina','Ahasuerus wore priestly garments.')
c('tiferet','12a:7','כתיב הכא יקר תפארת גדולתו וכתיב התם (שמות כח, ב) לכבוד ולתפארת','Rabbi Yosi bar Hanina / explanatory continuation','The shared תפארת wording supports the priestly-garments interpretation.')
amb=['Rav','Shmuel']; u=['חד אמר / וחד אמר: named assignment unresolved; no assignment from order; inspected continuation does not identify either holder.']
c('wise','12a:8','חד אמר מלך פיקח היה',amb,'The king was wise.',uncertainty=u)
c('fool','12a:8','וחד אמר מלך טיפש היה',amb,'The king was foolish.',uncertainty=u)
c('wiserationale','12a:8','שפיר עבד דקריב רחיקא ברישא דבני מאתיה כל אימת דבעי מפייס להו',amb,'Inviting distant people first was sound, since townspeople could be appeased whenever desired.',conditions=['Wise-king alternative'],uncertainty=u)
c('foolrationale','12a:8','דאיבעי ליה לקרובי בני מאתיה ברישא דאי מרדו ביה הנך הני הוו קיימי בהדיה',amb,'Townspeople should have been invited first so they would stand with him if distant people rebelled.',conditions=['Foolish-king alternative','Possible rebellion by distant people'],uncertainty=u)
q('destruction','12a:9','מפני מה נתחייבו שונאיהן של ישראל שבאותו הדור כליה','Why did Israel in that generation incur destruction?')
c('banquet','12a:9','מפני שנהנו מסעודתו של אותו רשע','Students of Rabbi Shimon bar Yohai','Enjoying the wicked king’s banquet caused the liability.',mode='challenged')
c('localonly','12a:9','אם כן שבשושן יהרגו שבכל העולם כולו אל יהרגו','Rabbi Shimon bar Yohai','That explanation would implicate Shushan only, not Jews throughout the world.',conditions=['If banquet enjoyment were the cause'],mode='conditional')
c('image','12a:9','מפני שהשתחוו לצלם','Rabbi Shimon bar Yohai','Bowing to the image caused the liability.')
q('favor','12a:10','וכי משוא פנים יש בדבר','Does their eventual escape imply favoritism?')
c('outwardworship','12a:10','הם לא עשו אלא לפנים','Rabbi Shimon bar Yohai','Their bowing was only outward.')
c('outwardthreat','12a:10','אף הקב"ה לא עשה עמהן אלא לפנים','Rabbi Shimon bar Yohai','God likewise acted toward them only outwardly, resolving the favoritism objection.',mode='reconciled')
c('lament','12a:10','והיינו דכתיב (איכה ג, לג) כי לא ענה מלבו','Rabbi Shimon bar Yohai / explanatory continuation','Lamentations’ not afflicting from the heart supports the outward-threat interpretation.')
c('rankvenue','12a:11','חד אמר הראוי לחצר לחצר הראוי לגינה לגינה הראוי לביתן לביתן',amb,'Guests were placed in courtyard, garden, or pavilion according to their suitability.',conditions=['Guest suitable for the respective venue'],uncertainty=u)
c('expandvenue','12a:11','וחד אמר הושיבן בחצר ולא החזיקתן בגינה ולא החזיקתן עד שהכניסן לביתן והחזיקתן',amb,'They moved from courtyard to garden to pavilion because the first two could not contain them; the pavilion could.',conditions=['Earlier venue insufficient'],uncertainty=u)
c('openvenue','12a:11','במתניתא תנא הושיבן בחצר ופתח להם שני פתחים אחד לגינה ואחד לביתן','anonymous baraita','Guests sat in the courtyard with two openings, one to garden and one to pavilion.')
q('hur','12a:12','מאי חור','What is חור?')
c('ravhur','12a:12','רב אמר חרי חרי','Rav','חור is interpreted חרי חרי.',uncertainty=['Lexical gloss preserved without adding an unsupported material identification.'])
c('shmuelhur','12a:12','ושמואל אמר מילת לבנה הציע להם','Shmuel','White fine wool was spread for them.')
c('karpas','12a:12','כרפס אמר ר\' יוסי בר חנינא כרים של פסים','Rabbi Yosi bar Hanina','כרפס is interpreted as cushions of strips.')
c('rankcouch','12a:13','ר\' יהודה אומר הראוי לכסף לכסף הראוי לזהב לזהב','Rabbi Yehuda','Silver or gold couches were assigned according to suitability.',conditions=['Guest suitability for silver or gold'],mode='challenged',chain=['anonymous baraita','Rabbi Yehuda'])
c('jealousy','12a:13','אמר לו ר\' נחמיה א"כ אתה מטיל קנאה בסעודה','Rabbi Nehemiah','Differential couch assignment would introduce jealousy at the feast.',conditions=['If couches assigned by rank'])
c('silverlegs','12a:13','אלא הם של כסף ורגליהן של זהב','Rabbi Nehemiah','The couches themselves were silver and their legs gold.')
c('stones','12a:14','א"ר אסי אבנים שמתחוטטות על בעליהן','Rabbi Asi','בהט ושש are stones that מתחוטטות over their owners.',uncertainty=['Uncommon expression retained; not silently normalized or assigned to Rav.'])
c('stoneverse','12a:14','וכן הוא אומר (זכריה ט, טז) אבני נזר מתנוססות על אדמתו','Rabbi Asi / explanatory continuation','Zechariah’s crown-stones verse supports the stones interpretation.')
c('ravdar','12a:15','רב אמר דרי דרי','Rav','ודר וסוחרת is interpreted דרי דרי.',uncertainty=['Lexical expression retained without unsupported expansion.'])
c('shmueldar','12a:15','ושמואל אמר אבן טובה יש בכרכי הים ודרה שמה הושיבה באמצע סעודה ומאירה להם כצהרים','Shmuel','A precious stone named dara from coastal cities was placed centrally and illuminated the banquet like midday.')
c('freedom','12a:15','דבי רבי ישמעאל תנא שקרא דרור לכל בעלי סחורה','School of Rabbi Ishmael','The king proclaimed freedom for all merchants.',chain=['School of Rabbi Ishmael (tannaitic teaching)'])
q('vesselword','12a:16','משונים מיבעי ליה','Why שונים rather than משונים?')
c('voice','12a:16','אמר רבא יצתה בת קול ואמרה להם ראשונים כלו מפני כלים ואתם שונים בהם','heavenly voice (reported by Rava)','Earlier ones perished because of vessels, yet you repeat using them.',chain=['Rava','heavenly voice'])
c('wine','12a:16','אמר רב מלמד שכל אחד ואחד השקהו יין שגדול הימנו בשנים','Rav','Each guest was served wine older than himself.')

# Local, source-supported relations; alternatives are not converted to unsupported objections.
e('babelanswer','11b:12','מאי לבבל לגלות בבל',claims['exilecount'],questions['babel'],'answer')
e('countanswer','11b:13',None,claims['ruins'],questions['correctcount'],'answer')
e('countcorrection','11b:13',None,claims['ruins'],claims['exilecount'],'correction')
e('fourteenthanswer','11b:14','אמר רבא שנים מקוטעות הוו',claims['partialyears'],questions['fourteenth'],'answer')
e('baraitasupport','12a:1',None,claims['baraitayear'],claims['partialyears'],'support')
e('danielsupport','12a:2','מדקאמר בינותי מכלל דטעה',claims['binoti'],claims['danielerror'],'support')
e('verseanswer','12a:4',None,claims['visitation'],questions['verses'],'answer')
e('edicts','12a:4','והיינו דכתיב (עזרא א, ב) כה אמר כורש מלך פרס כל ממלכות הארץ נתן לי ה\' אלהי השמים והוא פקד עלי לבנות לו בית בירושלם',claims['cyrusedict'],claims['visitation'],'support')
e('messiahanswer','12a:5',None,claims['complaint'],questions['messiah'],'answer')
e('persiaanswer','12a:6',None,claims['persian'],questions['persia'],'answer')
e('reciprocal','12a:6','ואי מינייכו מלכי מינן איפרכי',claims['median'],claims['persian'],'qualification')
e('garmentsupport','12a:7',None,claims['tiferet'],claims['garments'],'support')
e('wisesupport','12a:8','מאן דאמר מלך פיקח היה שפיר עבד דקריב רחיקא ברישא דבני מאתיה כל אימת דבעי מפייס להו',claims['wiserationale'],claims['wise'],'support')
e('foolsupport','12a:8','ומאן דאמר טיפש היה דאיבעי ליה לקרובי בני מאתיה ברישא דאי מרדו ביה הנך הני הוו קיימי בהדיה',claims['foolrationale'],claims['fool'],'support')
e('banquetanswer','12a:9',None,claims['banquet'],questions['destruction'],'answer')
e('banquetobjection','12a:9','אם כן שבשושן יהרגו שבכל העולם כולו אל יהרגו',claims['localonly'],claims['banquet'],'objection')
e('imageanswer','12a:9','אמר להם מפני שהשתחוו לצלם',claims['image'],questions['destruction'],'answer')
e('favorobjection','12a:10','וכי משוא פנים יש בדבר',questions['favor'],claims['image'],'objection')
e('outwardqual','12a:10','הם לא עשו אלא לפנים',claims['outwardworship'],claims['image'],'qualification')
e('favoranswer','12a:10',None,claims['outwardthreat'],questions['favor'],'answer')
e('outwardanalogy','12a:10',None,claims['outwardthreat'],claims['outwardworship'],'analogy')
e('lamentsupport','12a:10','והיינו דכתיב (איכה ג, לג) כי לא ענה מלבו:',claims['lament'],claims['outwardthreat'],'support')
e('ravhuranswer','12a:12','רב אמר חרי חרי',claims['ravhur'],questions['hur'],'answer')
e('shmuelhuranswer','12a:12','ושמואל אמר מילת לבנה הציע להם',claims['shmuelhur'],questions['hur'],'answer')
e('jealousobjection','12a:13','אמר לו ר\' נחמיה א"כ אתה מטיל קנאה בסעודה',claims['jealousy'],claims['rankcouch'],'objection')
e('couchalternative','12a:13','אלא הם של כסף ורגליהן של זהב',claims['silverlegs'],claims['rankcouch'],'correction')
e('stonesupport','12a:14',None,claims['stoneverse'],claims['stones'],'support')
e('voiceanswer','12a:16',None,claims['voice'],questions['vesselword'],'answer')

# Attach explicit questions only when the text supports the answer relationship.
for edge in list(R):
 if edge['layer']=='edges' and edge['content']['relation']=='answer':
  a,b=edge['content']['source_id'],edge['content']['target_id']
  for position in R:
   if position['layer']=='positions' and position['content']['claim_id']==a:
    position['content']['question_id']=b
    if b not in position['links']: position['links'].append(b)

omissions={
'11b:11':'Read preceding 11b:6–10: this is Belshazzar, not Ahasuerus. Scriptural rebuke, death, and succession all retained; no fresh explicit question.',
'11b:12':'Preserved rejected royal calculation, eight-year arithmetic, nonredemption inference, vessels, and Vashti outcome. Pronoun recovered from 11b:6; no anonymous royal calculation assigned to Rava as direct speech.',
'11b:13':'Question and corrective terminus retained; downstream partial-year correction checked.',
'11b:14':'Eleven/fourteen-year objection and Ezra citation included in exact question evidence; Rava answer and next-page baraita support retained.',
'12a:1':'Support is to previous partial-years answer; context earns no extra core count.',
'12a:2':'Daniel-error claim and word-based inference separated.',
'12a:3':'Contradiction is an explicit question, not endorsed contradictory chronology; next segment resolves.',
'12a:4':'Visitation versus building distinction and supporting Cyrus quotation retained.',
'12a:5':'Homilist, divine voice, Messiah addressee and Cyrus quoted invitation distinguished in claim prose and chain; no Cyrus/Messiah identity asserted.',
'12a:6':'Both reciprocal conditions retained; groups not individually resolved beyond Persia/Media.',
'12a:7':'Interpretation and lexical scriptural support retained; no new question fabricated.',
'12a:8':'Both evaluations and distinct rationales retained. Named Rav/Shmuel assignment remains unresolved; subsequent text supplies no תסתיים or איפוך.',
'12a:9':'Students’ answer is challenged for geographic scope; Rashbi’s image answer retained. Conversational invitations אמרו אתם / אמור אתה inspected as control speech; see supplement.',
'12a:10':'Objection, outwardness qualification, symmetrical answer and Lamentations support retained. No unconditional theological rule inferred.',
'12a:11':'Three venue accounts retained; no invented rank-to-name mapping or final adjudication. No explicit question in segment.',
'12a:12':'Two named hur interpretations and independent karpas interpretation retained; unusual lexeme left literal.',
'12a:13':'Both named couch accounts and jealousy objection retained. Nehemiah’s correction is local alternative, not universally adjudicated victory.',
'12a:14':'Rabbi Asi is not Rav. Uncommon stone expression and supporting verse retained.',
'12a:15':'Rav, Shmuel, and school of Rabbi Ishmael alternatives all retained; lexeme uncertainty remains. No direct objection edge invented.',
'12a:16':'Rava reports heavenly voice; Rav holds aged-wine interpretation. Verse word רב is not a second transmitter. Following 12a:17–18 begins other verse interpretations; no correction of these claims.'}
coverage=[]
for s in P['core']:
 ref=s['ref'].split(' ')[1]
 for layer in P['required_passes']:
  ids=[r['id'] for r in R if r['layer']==layer and any(v['segment_id']==s['id'] for v in r['evidence'])]
  rationale=omissions[ref] if layer=='reconciliation' else ('Source-based pass; relevant native records linked.' if ids else 'Read source and continuation: no separate '+layer+' item justified; no inferred item fabricated.')
  coverage.append(dict(segment_id=s['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
native=dict(schema_version='2.0.0-production',tractate='Megillah',owner='independent_source_only_reader_L06_block02',epoch=1,source_sha256=P['source_sha256'],protocol_sha256=P['protocol_sha256'],schema_sha256='43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa',execution=dict(route='interactive_agent',agent_id='/root/megillah_wave01_block02_reader',model_id=None),records=R,coverage=coverage,open_tails=['Named allocation of Rav/Shmuel alternatives at 12a:8 and 12a:11 remains unresolved; no ordinal attribution.','חריי/דרי/מתחוטטות lexical senses remain literal rather than importing commentary.'])
def save(name,obj):
 path=D/name
 with path.open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
 return hashlib.sha256(path.read_bytes()).hexdigest()
if __name__=='__main__':
 import jsonschema
 schema=json.load(open('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1/schema.json',encoding='utf-8-sig'))
 jsonschema.validate(native,schema)
 assert len(coverage)==160
 for r in R:
  for v in r['evidence']:
   source=next(s for s in S.values() if s['id']==v['segment_id'])['text']
   assert source[v['start_char']:v['end_char']]==v['quote']
 ids={r['id'] for r in R}; assert len(ids)==len(R)
 assert all(x in ids for r in R for x in r['links'])
 h=save('FIRST_READING.json',native)
 manifest=dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),first_reading_sha256=h,producer_exposure=False,comparison_started=False,core_segments=20,coverage_cells=160,records=len(R),context_credit=0,source_edition='Wikisource Talmud Bavli via Sefaria export; CC-BY-SA, no numeric license version asserted',limitations=['AI provisional/unreviewed/ineligible for ML','Mandatory AGENT_HANDOFF historical exposure as recorded in START_ACK','Epoch 1 is local independent proposal metadata, not canonical ownership claim'],context_read=['Packet displayed in initial read (truncated)','11b:1–10 and 12a:17–19; 12b:1–20 explicitly displayed; no canonical credit'],checks=['schema validation','exact evidence offsets','160 coverage cells','unique IDs and resolved links'])
 mh=save('FIRST_FREEZE_MANIFEST.json',manifest)
 print(json.dumps(dict(first_sha256=h,manifest_sha256=mh,records=len(R),utc=manifest['actual_utc'])))
