import json, hashlib, pathlib, datetime, sys
sys.dont_write_bytecode=True
O=pathlib.Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20b_20261203')
J=pathlib.Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261203_053/NEUTRAL_JOB.json')
j=json.loads(J.read_text(encoding='utf-8-sig')); sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(J.read_bytes())=='978b756034c57494125d8c8b64776636b140f000eec1e918a8a15b0bc994516d'
for item in j['common_documents']+[j['native_validator'],j['source'],j['original_source_schema']]: assert sha(pathlib.Path(item['path']).read_bytes())==item['sha256']
src=json.loads(pathlib.Path(j['source']['path']).read_text(encoding='utf-8-sig'))
segments={}; refs={}
for x in j['source_coordinate_manifest']:
 t=src['text'][x['source_index'][0]][x['source_index'][1]]; assert sha(t.encode())==x['text_sha256']; segments[x['id']]=dict(x,text=t);refs[x['ref'].split(' ')[1]]=x['id']
def save(name,x):
 p=O/name; b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode();assert not p.exists(),name;p.write_bytes(b);return sha(b)
R=[]; units={}
def ev(ref,q=None):
 sid=refs[ref];t=segments[sid]['text'];q=t if q is None else q;a=t.index(q);return dict(segment_id=sid,start_char=a,end_char=a+len(q),quote=q)
def add(key,layer,e,c,links=None,unc=None,origin='source_paraphrase'):
 rid='nd073.'+key; assert rid not in {r['id'] for r in R}; R.append(dict(id=rid,layer=layer,evidence=e if isinstance(e,list) else [e],content=c,origin=origin,uncertainty=unc or [],links=links or []));return rid
def att(key,e,speaker,scope,role=None,chain=None):
 return add(key+'.a','attributions',e,dict(surface=speaker,role=role or ('anonymous' if speaker.startswith('Anonymous') else 'speaker'),candidates=[] if speaker.startswith('Anonymous') else [speaker],scope=scope,transmission_chain=chain or []),[scope])
def C(key,ref,q,proposition,speaker='Anonymous narrator',conditions=None,mode='asserted',position=False,unc=None,role='statement',chain=None):
 e=ev(ref,q);u=add(key+'.u','utterances',e,dict(textual_voice=speaker,discourse_role=role,composition='atomic'),unc=unc)
 c=add(key+'.c','claims',e,dict(proposition=proposition,conditions=conditions or [],scope='Nedarim '+ref,assertion_mode=mode),[u],unc)
 att(key,e,speaker,c,chain=chain)
 if position:add(key+'.p','positions',e,dict(holder_candidates=[] if speaker.startswith('Anonymous') else [speaker],claim_id=c,question_id=None,conditions=conditions or [],local_status=mode+' in this passage; no later practical ruling inferred'),[c],unc)
 units[key]=c;return c
def Q(key,ref,q,formulation,speaker='Anonymous Gemara',conditions=None,status='partial',unc=None):
 e=ev(ref,q);u=add(key+'.u','utterances',e,dict(textual_voice=speaker,discourse_role='explicit question',composition='atomic'),unc=unc)
 z=add(key+'.q','questions',e,dict(formulation=formulation,question_origin='explicit',conditions=conditions or [],answer_set_status=status),[u],unc);att(key,e,speaker,z);units[key]=z;return z
def E(key,ref,q,a,b,rel,explicit=True,unc=None):
 return add(key,'edges',ev(ref,q),dict(source_id=units.get(a,a),target_id=units.get(b,b),relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),[units.get(a,a),units.get(b,b)],unc,origin='source_paraphrase' if explicit else 'editorial_inference')
# Exact primary ownership is per textual discussion block, including original markup/spaces.
blocks=[('s1',['65b:4','65b:5'],'Mishnah: ketubah opening and Akiva narrative'),('s2',['65b:6','65b:7','66a:1'],'Gemara: movable property and whether debtor is left provisions'),('s3',['66a:2','66a:3','66a:4','66a:5','66a:6'],'Mishnah: partial release, linked formulations and mistaken harms'),('s4',['66a:7','66a:8'],'Gemara: identification of the last-person rule'),('s5',['66a:9'],'Gemara: wine opening and additional benefit'),('s6',['66a:10'],'Gemara: onion opening and additional benefit'),('s7',['66a:11'],'Mishnah: honor of oneself and children as opening'),('s8',['66a:12'],'Mishnah: erroneous description versus subsequent change'),('s9',['66a:13','66a:14'],'Mishnah: Ishmael beautification narrative and lament'),('s10',['66a:15','66b:1'],'Gemara: objection, reconstructed Ishmael view, tooth and epitaph')]
for k,rs,title in blocks:add(k,'structure',[ev(r) for r in rs],dict(title=title,primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
C('k01','65b:4','פותחין לאדם בכתובת אשתו','A person may be offered an opening based on his wife’s ketubah.',speaker='Anonymous Mishnah',position=True)
C('k02','65b:5','ומעשה באחד שנדר מאשתו הנאה','A man is reported to have vowed regarding benefit from his wife.',role='narrative',unc=['Direction of benefit is preserved as שנדר מאשתו הנאה; no further paraphrased direction imposed.'])
C('k03','65b:5',"והיתה כתובתה ת' דינרים",'Her ketubah was four hundred dinars.',role='narrative')
C('k04','65b:5','ובא לפני ר"ע וחייבו ליתן לה כתובתה','He came before Rabbi Akiva, who obligated him to give her the ketubah.',role='narrative ruling')
C('k05','65b:5',"אמר לו רבי ח' מאות דינרין הניח אבא נטל אחי ד' מאות ואני ד' מאות",'The man reports an inheritance of eight hundred dinars divided equally between himself and his brother.',speaker='Unnamed vower',role='reported first-person speech')
Q('k06','65b:5','לא דיה שתטול היא מאתים ואני מאתים','Would it not suffice that she take two hundred and I two hundred?',speaker='Unnamed vower',conditions=['His share is four hundred dinars.'])
C('k07','65b:5','א"ל ר"ע אפי\' אתה מוכר שער ראשך אתה נותן לה כתובתה','Rabbi Akiva insists that he give her the ketubah, even with the stated extremity of selling his hair.',speaker='ר"ע',position=True,unc=['Interpretation of hair sale is clarified in 65b:6; literal initial saying retained.'])
C('k08','65b:5','אמר לו אילו הייתי יודע שהוא כן לא הייתי נודר','The vower says that had he known this, he would not have vowed.',speaker='Unnamed vower',conditions=['Had he known the ketubah consequence.'],mode='conditional')
C('k09','65b:5','והתירה רבי עקיבא','Rabbi Akiva released the vow in this narrative.',role='narrative outcome')
E('e01','65b:5','א"ל ר"ע אפי\' אתה מוכר שער ראשך אתה נותן לה כתובתה','k07','k06','answer')
E('e02','65b:5','אמר לו אילו הייתי יודע שהוא כן לא הייתי נודר והתירה רבי עקיבא','k08','k09','support')
E('e03','65b:5','ומעשה באחד שנדר מאשתו הנאה','k09','k01','support',False)
Q('k10','65b:6','מטלטלי מי משתעבדי לכתובה','Are movable assets subject to the ketubah lien?')
C('k11','65b:6',"אמר אביי קרקע שוה ח' מאות דינר",'Abaye identifies the eight hundred dinars as the value of land.',speaker='אביי',position=True)
Q('k12','65b:6','והקתני שער ראשו ושער ראשו מטלטלי הוא','But the text mentions the hair on his head, which is movable property.')
C('k13','65b:6','ה"ק אפי\' אתה מוכר שער ראשך ואוכל','The saying is explained as: even if you sell your hair and eat from it.',speaker='Anonymous Gemara',position=True,unc=['This explains how the man sustains himself; it is not a statement that hair is attached to the ketubah lien.'])
E('e04','65b:6',"אמר אביי קרקע שוה ח' מאות דינר",'k11','k10','answer')
E('e05','65b:6','והקתני שער ראשו ושער ראשו מטלטלי הוא','k12','k11','objection')
E('e06','65b:6','ה"ק אפי\' אתה מוכר שער ראשך ואוכל','k13','k12','answer')
E('e07','65b:6','ה"ק אפי\' אתה מוכר שער ראשך ואוכל','k13','k07','qualification')
Q('k14','65b:7','שמעת מינה אין מסדרין לבעל חוב','Does this imply that provisions are not arranged for a debtor?',unc=['Interrogative inferential challenge; not a settled rule.'])
C('k15','65b:7','שמעת מינה אין מסדרין לבעל חוב','The passage proposes inferring that provisions are not arranged for a debtor.',speaker='Anonymous Gemara',mode='challenged',unc=['The following explanation limits the inference; no maintained conclusion recorded.'])
# One atomic response crosses the daf boundary; exact evidence includes introduction and response.
e=[ev('65b:7','אמר רב נחמן ברבי יצחק'),ev('66a:1','לומר שאין מקרעין שטר כתובה')]
u=add('k16.u','utterances',e,dict(textual_voice='רב נחמן ברבי יצחק',discourse_role='limiting explanation',composition='atomic'))
c=add('k16.c','claims',e,dict(proposition='The intended point is that the ketubah document is not torn up.',conditions=[],scope='Nedarim 65b:7–66a:1',assertion_mode='asserted'),[u]);att('k16',e,'רב נחמן ברבי יצחק',c);units['k16']=c
add('k16.p','positions',e,dict(holder_candidates=['רב נחמן ברבי יצחק'],claim_id=c,question_id=units['k14'],conditions=[],local_status='Limiting answer; does not endorse the proposed no-provisions inference'),[c,units['k14']])
E('e08','66a:1','לומר שאין מקרעין שטר כתובה','k16','k14','answer')
E('e09','66a:1','לומר שאין מקרעין שטר כתובה','k16','k15','qualification')
C('v01','66a:2','פותחין בימים טובים ובשבתות','Openings may be made on the basis of festivals and Sabbaths.',speaker='Anonymous Mishnah',position=True)
C('v02','66a:2','בראשונה היו אומרים  אותן הימים מותרין ושאר כל הימים אסורין','The earlier formulation permitted those days but prohibited the other days.',speaker='Anonymous earlier authorities',conditions=['A vow was released with respect to festivals or Sabbaths.'],mode='rejected',position=True,unc=['Earlier historical position displaced in this passage by Akiva’s teaching; no named holders supplied.'])
C('v03','66a:2','עד שבא ר"ע ולימד  שהנדר שהותר מכללו הותר כולו','Rabbi Akiva taught that a vow released in part is released entirely.',speaker='ר"ע',conditions=['The vow has been released in part.'],position=True)
E('e10','66a:2','עד שבא ר"ע ולימד  שהנדר שהותר מכללו הותר כולו','v03','v02','correction')
Q('v04','66a:3','כיצד','How does release of the whole by release of a part operate?',speaker='Anonymous Mishnah',status='topic_inventory')
C('v05','66a:3','אמר קונם שאיני נהנה לכולכם הותר אחד מהן הותרו כולן','For a collective vow denying benefit from all of you, release of one releases them all.',speaker='Anonymous Mishnah',conditions=['Formula: קונם שאיני נהנה לכולכם','One of the included persons is released.'],position=True)
E('e11','66a:3','אמר קונם שאיני נהנה לכולכם הותר אחד מהן הותרו כולן','v05','v04','answer')
E('e12','66a:3','הותר אחד מהן הותרו כולן','v05','v03','support',False)
C('v06','66a:4','שאיני נהנה לזה ולזה הותר הראשון הותרו כולן','With the linked formula denying benefit from this one and this one, release of the first releases all.',speaker='Anonymous Mishnah',conditions=['Formula: שאיני נהנה לזה ולזה','The first person is released.'],position=True)
C('v07','66a:4','הותר האחרון האחרון מותר וכולן אסורין','If the last is released, only the last is permitted and all the others remain prohibited.',speaker='Anonymous Mishnah',conditions=['Linked formula לזה ולזה','Only the last is released.'],position=True)
C('v08','66a:4','(הותר האמצעי הימנו ולמטה מותר הימנו ולמעלה אסור)','The parenthetical text permits the middle person and those below him, while those above remain prohibited.',speaker='Anonymous Mishnah',conditions=['Linked formula לזה ולזה','The middle person is released.'],position=True,unc=['Parenthetical status in pinned source preserved; no external textual adjudication.'])
C('v09','66a:5','שאני נהנה לזה קרבן ולזה קרבן צריכין פתח לכל אחד ואחד','Repeating korban for each person requires a separate opening for each.',speaker='Anonymous Mishnah',conditions=['Formula: שאני נהנה לזה קרבן ולזה קרבן'],position=True)
E('e13','66a:4','הותר האחרון האחרון מותר וכולן אסורין','v07','v06','distinction')
E('e14','66a:4','(הותר האמצעי הימנו ולמטה מותר הימנו ולמעלה אסור)','v08','v06','distinction')
E('e15','66a:5','שאני נהנה לזה קרבן ולזה קרבן צריכין פתח לכל אחד ואחד','v09','v06','distinction',False)
C('v10','66a:6','קונם יין שאני טועם שהיין רע למעיים','A model vower forbids tasting wine on the stated ground that wine harms the intestines.',speaker='Hypothetical vower',conditions=['Model wine vow'],mode='hypothetical')
Q('v11','66a:6','אמרו לו  והלא המיושן יפה למעיים','Is not aged wine beneficial for the intestines?',speaker='Anonymous interlocutors',conditions=['Wine vow motivated by intestinal harm.'])
C('v12','66a:6','הותר במיושן','He is released regarding aged wine.',speaker='Anonymous Mishnah',conditions=['Wine vow and the aged-wine opening.'],position=True)
C('v13','66a:6','ולא במיושן בלבד הותר אלא בכל היין','Release extends beyond aged wine to all wine.',speaker='Anonymous Mishnah',conditions=['Release regarding aged wine in the stated vow.'],position=True)
C('v14','66a:6','קונם בצל שאני טועם שהבצל רע ללב','A model vower forbids tasting onion because onion harms the heart.',speaker='Hypothetical vower',conditions=['Model onion vow'],mode='hypothetical')
Q('v15','66a:6','אמרו לו  הלא הכופרי יפה ללב','Is not the kofri onion beneficial for the heart?',speaker='Anonymous interlocutors',conditions=['Onion vow motivated by heart harm.'],unc=['כופרי retained without unsupported botanical identification.'])
C('v16','66a:6','הותר בכופרי','He is released regarding the kofri variety.',speaker='Anonymous Mishnah',conditions=['Onion vow and the kofri opening.'],position=True)
C('v17','66a:6','ולא בכופרי בלבד הותר אלא בכל הבצלים','Release extends beyond kofri to all onions.',speaker='Anonymous Mishnah',conditions=['Release regarding kofri in the stated vow.'],position=True)
C('v18','66a:6','מעשה היה והתירו ר"מ בכל הבצלים','An incident is reported in which Rabbi Meir released him with regard to all onions.',role='narrative ruling',unc=['The exact spelling והתירו ר"מ is preserved; no text emendation.'])
att('v18.h',ev('66a:6','מעשה היה והתירו ר"מ בכל הבצלים'),'ר"מ',units['v18'],role='position_holder')
E('e16','66a:6','הותר במיושן  ולא במיושן בלבד הותר אלא בכל היין','v13','v12','qualification')
E('e17','66a:6','הותר בכופרי  ולא בכופרי בלבד הותר אלא בכל הבצלים','v17','v16','qualification')
E('e18','66a:6','מעשה היה והתירו ר"מ בכל הבצלים','v18','v17','support')
E('e19','66a:6','אמרו לו  והלא המיושן יפה למעיים','v11','v10','objection')
E('e20','66a:6','אמרו לו  הלא הכופרי יפה ללב','v15','v14','objection')
C('v19','66a:7','הותר האחרון האחרון מותר וכולן אסורין','The Gemara quotes the Mishnah’s last-person rule.',speaker='Anonymous Gemara',conditions=['Only the last in the linked formula is released.'],role='quotation')
Q('v20','66a:7','מאן תנא','Who is the tanna of this last-person rule?')
C('v21','66a:8','אמר רבא  ר"ש היא','Rava identifies the tanna as Rabbi Shimon.',speaker='רבא',position=True)
C('v22','66a:8','ר"ש היא דאמר  עד שיאמר שבועה לכל אחד ואחד','Rabbi Shimon’s cited rule requires saying an oath for each one individually.',speaker='ר"ש',conditions=['Individual oath formulation in the cited rule.'],position=True,chain=['רבא','ר"ש'],unc=['Immediate quotation does not fully state the liability framework; do not invent its unstated details.'])
att('v22.t',ev('66a:8','אמר רבא  ר"ש היא דאמר  עד שיאמר שבועה לכל אחד ואחד'),'רבא',units['v22'],role='transmitter',chain=['רבא','ר"ש'])
E('e21','66a:7','הותר האחרון האחרון מותר וכולן אסורין','v19','v07','quotation')
E('e22','66a:8','אמר רבא  ר"ש היא','v21','v20','answer')
E('e23','66a:8','דאמר  עד שיאמר שבועה לכל אחד ואחד','v22','v21','support')
Q('v23','66a:9','ותיפוק ליה דאין רע','For wine, why not suffice with the fact that it is not harmful?',conditions=['The quoted wine vow.'])
C('v24','66a:9',"אמר ר' אבא  ועוד יפה קתני",'Rabbi Abba explains that the text additionally teaches that aged wine is beneficial.',speaker="ר' אבא",position=True,conditions=['Wine opening.'])
Q('v25','66a:10','ותיפוק ליה דאין רע','For onion, why not suffice with the fact that it is not harmful?',conditions=['The quoted onion vow.'])
C('v26','66a:10',"אמר ר' אבא  ועוד יפה קתני",'Rabbi Abba explains that the text additionally teaches that kofri is beneficial.',speaker="ר' אבא",position=True,conditions=['Onion opening.'])
E('e24','66a:9',"אמר ר' אבא  ועוד יפה קתני",'v24','v23','answer')
E('e25','66a:10',"אמר ר' אבא  ועוד יפה קתני",'v26','v25','answer')
C('h01','66a:11','פותחין לאדם בכבוד עצמו ובכבוד בניו','An opening may be based on the honor of oneself and one’s children.',speaker='Anonymous Mishnah',position=True)
C('h02','66a:11','אומרים לו  אילו היית יודע שלמחר אומרין עליך כך היא ווסתו של פלוני מגרש את נשיו','The vower is presented with the anticipated accusation that it is his habit to divorce his wives.',speaker='Anonymous opening formulators',conditions=['Hypothetical foreknowledge of future reputational harm.'],mode='hypothetical')
C('h03','66a:11','ועל בנותיך יהו אומרין בנות גרושות הן','The opening includes anticipated talk that his daughters are daughters of a divorced woman.',speaker='Anonymous opening formulators',conditions=['Hypothetical anticipated comments about daughters.'],mode='hypothetical')
Q('h04','66a:11','מה ראתה אמן של אלו להתגרש','What caused the mother of these daughters to be divorced?',speaker='Hypothetical future speakers',conditions=['Question embedded in predicted public talk; not an inquiry resolved by the Gemara.'],status='none')
C('h05','66a:11','ואמר  אילו הייתי יודע שכן לא הייתי נודר','The vower says he would not have vowed had he known these consequences.',speaker='Hypothetical vower',conditions=['Foreknowledge of the stated reputational effects.'],mode='conditional')
C('h06','66a:11','ה"ז מותר','Such a vower is released.',speaker='Anonymous Mishnah',conditions=['He states he would not have vowed had he known the reputational effects.'],position=True)
E('e26','66a:11','ואמר  אילו הייתי יודע שכן לא הייתי נודר ה"ז מותר','h05','h06','support')
C('i01','66a:12','קונם שאני נושא את פלונית כעורה והרי היא נאה','The model vow against marrying a particular woman assumes she is ugly, but she is beautiful.',speaker='Anonymous Mishnah',conditions=['Description mistaken at time of vow.'],mode='hypothetical')
C('i02','66a:12','שחורה והרי היא לבנה','A parallel model assumes she is dark, but she is light.',speaker='Anonymous Mishnah',conditions=['Description mistaken at time of vow.'],mode='hypothetical')
C('i03','66a:12','קצרה והרי היא ארוכה','A parallel model assumes she is short, but she is tall.',speaker='Anonymous Mishnah',conditions=['Description mistaken at time of vow.'],mode='hypothetical')
C('i04','66a:12','מותר בה','He is permitted to marry her in the stated erroneous-description cases.',speaker='Anonymous Mishnah',conditions=['The vow’s description was already mistaken.'],position=True)
C('i05','66a:12','לא מפני שהיא כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה','The permission is not on account of a subsequent change from ugly to beautiful, dark to light, or short to tall.',speaker='Anonymous Mishnah',conditions=['Contrast with actual post-vow transformation.'],position=True)
C('i06','66a:12','אלא שהנדר טעות','The ground is that the vow is mistaken.',speaker='Anonymous Mishnah',conditions=['Stated erroneous-description cases.'],position=True)
E('e27','66a:12','אלא שהנדר טעות','i06','i04','support')
E('e28','66a:12','לא מפני שהיא כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה','i05','i04','qualification')
C('i07','66a:13','ומעשה באחד שנדר מבת אחותו הנייה','A man is reported to have vowed against benefit from his sister’s daughter.',role='narrative')
C('i08','66a:13',"והכניסוה לבית ר' ישמעאל וייפוה",'They brought her into Rabbi Ishmael’s house and beautified her.',role='narrative')
Q('i09','66a:13',"אמר לו ר' ישמעאל  בני מזו נדרת",'My son, did you vow regarding this woman?',speaker="ר' ישמעאל")
C('i10','66a:13','אמר לו  לאו','The man answered no.',speaker='Unnamed vower',role='answer')
C('i11','66a:13',"והתירה ר' ישמעאל",'Rabbi Ishmael released the vow.',role='narrative outcome')
E('e29','66a:13','אמר לו  לאו','i10','i09','answer')
E('e30','66a:13',"אמר לו  לאו והתירה ר' ישמעאל",'i10','i11','support')
C('i12','66a:14',"באותה שעה בכה ר' ישמעאל",'Rabbi Ishmael wept at that time.',role='narrative')
C('i13','66a:14','ואמר  בנות ישראל נאות הן אלא שהעניות מנוולתן','Rabbi Ishmael said that the daughters of Israel are beautiful, but poverty disfigures them.',speaker="ר' ישמעאל",role='reported explanation')
C('i14','66a:14',"וכשמת ר' ישמעאל היו בנות ישראל נושאות קינה",'At Rabbi Ishmael’s death, the daughters of Israel raised a lament.',role='narrative')
C('i15','66a:14',"ואומרות  בנות ישראל על ר' ישמעאל בכינה",'The daughters’ lament called upon the daughters of Israel to weep for Rabbi Ishmael.',speaker='בנות ישראל',role='lament quotation')
C('i16','66a:14','וכן הוא אומר בשאול (שמואל ב א, כד) בנות ישראל על שאול בכינה','The passage cites the biblical call to the daughters of Israel to weep for Saul (II Samuel 1:24).',speaker='Anonymous Mishnah',role='scriptural quotation')
att('i16.q',ev('66a:14','(שמואל ב א, כד) בנות ישראל על שאול בכינה'),'שמואל ב א, כד',units['i16'],role='quoted_authority')
E('e31','66a:14','וכן הוא אומר בשאול (שמואל ב א, כד) בנות ישראל על שאול בכינה','i16','i15','analogy')
Q('i17','66a:15','מעשה לסתור','Does the story contradict the preceding rule?',conditions=['The prior Mishnah distinguishes error from subsequent beautification.'])
C('i18','66a:15','חסורי מחסרא והכי קתני','The anonymous Gemara answers by reconstructing missing wording in the teaching.',speaker='Anonymous Gemara',role='textual reconstruction',unc=['This is a source-attested editorial reconstruction, not independently restored manuscript text.'])
C('i19','66a:15',"ר' ישמעאל אומר אפילו כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה",'In the Gemara’s reconstructed wording, Rabbi Ishmael permits even the cases of subsequent beautification, change in complexion, or change in stature.',speaker="ר' ישמעאל",conditions=['Actual subsequent change in one of the three specified features.'],position=True,unc=['Permission is supplied from local context; wording itself gives the cases after אפילו. Attribution is within the anonymous Gemara’s reconstruction.'])
att('i19.t',ev('66a:15',"חסורי מחסרא והכי קתני  ר' ישמעאל אומר אפילו כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה"),'Anonymous Gemara',units['i19'],role='transmitter',chain=['Anonymous Gemara',"ר' ישמעאל"])
C('i20','66a:15',"מעשה באחד שנדר מבת אחותו והכניסוה לבית ר' ישמעאל וייפוה וכו'",'The Gemara repeats the niece beautification story as the case attached to the reconstructed Ishmael view.',speaker='Anonymous Gemara',role='repeated narrative quotation')
E('e32','66a:15','מעשה לסתור','i17','i11','objection')
E('e33','66a:15','חסורי מחסרא והכי קתני','i18','i17','answer')
E('e34','66a:15',"ר' ישמעאל אומר אפילו כעורה ונעשת נאה שחורה ונעשת לבנה קצרה ונעשת ארוכה",'i19','i05','distinction')
E('e35','66a:15',"מעשה באחד שנדר מבת אחותו והכניסוה לבית ר' ישמעאל וייפוה וכו'",'i20','i19','support')
E('e36','66a:15',"מעשה באחד שנדר מבת אחותו והכניסוה לבית ר' ישמעאל וייפוה וכו'",'i20','i08','quotation')
C('i21','66b:1','תנא שן תותבת היתה לה','A tannaitic report states that she had a replacement tooth.',speaker='Anonymous tannaitic report',role='narrative detail',unc=['Source says שן תותבת; material and condition of the original tooth are not supplied.'])
C('i22','66b:1','ועשה לה רבי ישמעאל שן של זהב משלו','Rabbi Ishmael made her a gold tooth from his own resources.',speaker='Anonymous tannaitic report',role='narrative detail')
C('i23','66b:1','כי שכיב רבי ישמעאל פתח עליה ההוא ספדנא הכי','At Rabbi Ishmael’s death an unnamed eulogist opened his eulogy as follows.',role='narrative frame')
C('i24','66b:1',"בנות ישראל על ר' ישמעאל בכינה המלבישכן וכו'",'The eulogist called upon the daughters of Israel to weep for Rabbi Ishmael, continuing with “who clothes you” and an abbreviated continuation.',speaker='ההוא ספדנא',role='eulogy quotation',unc=['וכו׳ marks an abbreviated quotation; omitted text is not reconstructed.'])
E('e37','66b:1','ועשה לה רבי ישמעאל שן של זהב משלו','i22','i08','qualification')
E('e38','66b:1',"בנות ישראל על ר' ישמעאל בכינה המלבישכן וכו'",'i24','i15','analogy',False)
# Layer-specific absence observations are anchored in the actual passage, not generated negative scholarly claims.
notes={
'65b:4':'A single anonymous Mishnah rule introduces ketubah openings. No interrogative or named transmitter occurs in this segment; narrative illustration begins in 65b:5.',
'65b:5':'Reread every narrative clause, inheritance report, rhetorical proposal, Akiva reply, counterfactual regret and release. Akiva is distinct from the unnamed vower; financial numbers retained. Hair interpretation is deferred to 65b:6.',
'65b:6':'Two objections and two answers: movable property/Abaye land, then hair/anonymous eating explanation. The second anonymous answer is not silently attributed to Abaye.',
'65b:7':'The no-provisions inference is challenged, not endorsed. Rav Nahman bar Yitzhak’s attribution begins here and reaches 66a:1; the whole response has two evidence spans.',
'66a:1':'Only the completion of Rav Nahman bar Yitzhak’s response occurs here: document not torn up. No new question, speaker or independent alternative is introduced.',
'66a:2':'Holiday/Sabbath opening, earlier restricted release and Akiva’s whole-release teaching all retained. Earlier anonymous holders remain unnamed; no explicit question in this segment.',
'66a:3':'כיצד is the actual introductory question; the all-of-you formula and one-person release answer it. No unsupported extra formula is inferred.',
'66a:4':'First, last and parenthetical middle cases kept separately with linked-formula condition; parenthetical textual status retained. No explicit question or named authority here.',
'66a:5':'Repeating korban for each person requires separate openings; the prior linked formula is contrasted. No actual interrogative, named authority or narrative is present.',
'66a:6':'Both wine and onion vow premises, beneficial-variety objections, limited then total release, and Meir’s occurrence retained separately. Botanical identification of kofri is not invented.',
'66a:7':'Quoted last-person rule is distinct from מאן תנא question; identification occurs in 66a:8. No named answer occurs in 66a:7 itself.',
'66a:8':'Rava identifies Rabbi Shimon and transmits his individual-oath formulation. Speaker/transmitter and holder differ. No new question; no broader unstated liability details invented.',
'66a:9':'Wine question and Rabbi Abba answer form an occurrence distinct from the onion parallel. Source retains abbreviated lemma וכו׳; no expansion of omitted words.',
'66a:10':'Onion question and Rabbi Abba answer remain a separate occurrence. Shared wording does not collapse source counts; no new tannaitic identity is supplied.',
'66a:11':'Honor opening includes own reputation, daughters’ reputation, embedded future question, conditional regret and permission. Hypothetical public speech is not presented as historical fact.',
'66a:12':'Three mistaken descriptions, permission, explicit exclusion of subsequent changes and error rationale retained. The later Ishmael reconstruction is not retrojected as this anonymous Mishnah view.',
'66a:13':'Niece vow, beautification, Ishmael question, man’s negative response and release all retained. The story’s apparent tension is addressed only in 66a:15.',
'66a:14':'Ishmael’s weeping and poverty explanation, daughters’ lament and Saul biblical analogy all retained. שמואל ב is a book reference, not the amora Shmuel.',
'66a:15':'Explicit contradiction challenge, חסורי מחסרא answer, reconstructed Ishmael allowance and repeated story preserved. No claim of manuscript restoration; supported disagreement stays local.',
'66b:1':'Tooth detail, Ishmael’s own gold resources, narrator’s eulogy frame and anonymous eulogist quotation retained. Abbreviated eulogy stays abbreviated; 66b:2–3 begin a new incident.'}
coverage=[]
for ref,sid in refs.items():
 for layer in j['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  if layer=='reconciliation':
   ids=[];rat='Source-based omission reread: '+notes[ref]+' Checked all eight layers against full original segment and local continuation; uncertainties remain attached to the affected records.'
  else:rat=layer+' pass: '+notes[ref]+(' Exact source-supported records in this cell are listed.' if ids else ' No independent '+layer+' record is supported here after this reread; this is a cell-level observation, not a universal negative claim.')
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rat))
p=dict(schema_version='2.0.0-production',tractate='Nedarim',owner='independent_source_only_nd073',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/nd073_source_reader',model_id=None),records=R,coverage=coverage,open_tails=[])
h=save('INITIAL_READING.json',p)
save('INITIAL_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reading_sha256=h,records=len(R),core_cells=len(coverage),stage='Independent initial source reading frozen before additive self-audit repairs',original_bytes_preserved=True))
save('SOURCE_EXPOSURE.json',dict(neutral_job=dict(path=str(J),sha256=sha(J.read_bytes())),common_documents=j['common_documents'],native_validator=j['native_validator'],original_source=j['source'],original_schema_hash_checked_only=j['original_source_schema'],core_refs=j['core_refs'],fully_reviewed_context=['Nedarim 65b:3'],incidental_display=['Nedarim 66b:2','Nedarim 66b:3'],semantic_exposure='Only exact core and listed context from pinned original; no author artifacts, production state, prior reviews, findings or handoffs.',core_count=20,core_cells=160,context_credit=0,source_edition='Wikisource Talmud Bavli via Sefaria Export',license='CC-BY-SA; numeric version not asserted'))
print(json.dumps(dict(initial_sha256=h,records=len(R),cells=len(coverage))))
