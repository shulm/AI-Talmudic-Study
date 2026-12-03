import json,hashlib,pathlib,importlib.util,datetime
ROOT=pathlib.Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_cycle2_20261202')
JP=pathlib.Path(r'C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L06/readiness_cycle2_20261202/NEUTRAL_SOURCE_JOB.json')
j=json.loads(JP.read_text(encoding='utf-8-sig')); src=json.loads(pathlib.Path(j['source']['path']).read_text(encoding='utf-8-sig'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(JP.read_bytes())=='ff80f3aaad1860306f8792d4f8236a53c5281d89787bf11bc2ce473af648744e'
for f in [j['source']]+j['common_format_inputs']: assert sha(pathlib.Path(f['path']).read_bytes())==f['sha256']
ss={}
for ref in j['minimum_context_refs']:
 page,num=ref.split()[1].split(':'); i=(int(page[:-1])-1)*2+(page[-1]=='b'); k=int(num)-1;t=src['text'][i][k]
 ss[ref]=dict(id='reader2.Megillah.'+page+'.'+num,ref=ref,source_index=[i,k],text=t,text_sha256=sha(t.encode()),role='core' if ref in j['core_refs'] else 'context_only')
for co in j['core_coordinates']: assert ss[co['ref']]['text_sha256']==co['text_sha256']
def ref(n):return 'Megillah 10b:'+str(n)
def ev(n,q=None):
 s=ss[ref(n)]; t=s['text']; q=t if q is None else q;a=t.index(q); return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
R=[]; keys={}; count={}
def add(k,l,n,c,q=None,origin='source_paraphrase',links=None,unc=None,evidence=None):
 rid='reader2.'+k; assert rid not in keys.values();keys[k]=rid
 R.append(dict(id=rid,layer=l,evidence=evidence or [ev(n,q)],content=c,origin=origin,uncertainty=unc or [],links=links or [],supersedes=None));return rid
S={}
for a,b,title,bound in [(4,4,'Opening tradition: ויהי signifies sorrow','open_right'),(5,12,'Examples, objections, and Rav Ashi qualification of ויהי','open_left'),(13,15,'Amos and Amaziah; modest Tamar and her descendants','closed'),(16,17,'Ark space and miracle','closed'),(18,18,'R. Yonatan opening: Babylonian extinction','closed'),(19,23,'R. Shmuel bar Nachmani opening: replacements and Purim','closed'),(24,24,'R. Yehoshua ben Levi opening: rejoicing and destruction','open_right'),(25,27,'Objection and distinction: God causes others to rejoice','open_left')]:
 rid=add('s'+str(a),'structure',a,dict(title=title,primary=True,boundary=bound,legacy_ids=[]),origin='editorial_inference',evidence=[ev(x) for x in range(a,b+1)])
 for x in range(a,b+1):S[x]=rid

def C(k,n,q,p,h='anonymous sugya voice',mode='asserted',cond=None,unc=None,chain=None,role=None):
 u=add('u'+k,'utterances',n,dict(textual_voice=h,discourse_role='claim' if mode=='asserted' else mode,composition='atomic'),q,links=[S[n]],unc=unc)
 c=add('c'+k,'claims',n,dict(proposition=p,conditions=cond or [],scope=ref(n),assertion_mode=mode),q,links=[u],unc=unc)
 add('a'+k,'attributions',n,dict(surface=h,role=role or ('anonymous' if h=='anonymous sugya voice' else 'position_holder'),candidates=h.split(' OR '),scope=c,transmission_chain=chain or []),q,links=[c],unc=unc)
 add('p'+k,'positions',n,dict(holder_candidates=h.split(' OR '),claim_id=c,question_id=None,conditions=cond or [],local_status=mode),q,links=[c],unc=unc)
 return c

def Q(k,n,q,p,cond=None):
 u=add('uq'+k,'utterances',n,dict(textual_voice='anonymous sugya voice',discourse_role='question',composition='atomic'),q,links=[S[n]])
 return add('q'+k,'questions',n,dict(formulation=p,question_origin='explicit',conditions=cond or [],answer_set_status='partial'),q,links=[u])

def E(k,n,q,a,b,rel,explicit=True):return add('e'+k,'edges',n,dict(source_id=keys[a] if a in keys else a,target_id=keys[b] if b in keys else b,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),q,origin='source_paraphrase' if explicit else 'editorial_inference')
C('4',4,'כל מקום שנאמר ויהי אינו אלא לשון צער','Every occurrence of ויהי is an expression of sorrow.','רבי לוי OR רבי יונתן',unc=['ואיתימא preserves alternative named attribution.','Qualified at 10b:11; initial general rule retained.'],chain=['אנשי כנסת הגדולה'])
examples={5:[('ויהי בימי אחשורוש (אסתר א, א) הוה המן','Ahasuerus: Haman'),('ויהי בימי שפוט השופטים (רות א, א) הוה רעב','Judges: famine'),("ויהי כי החל האדם לרוב (בראשית ו, א) וירא ה\' כי רבה רעת האדם (בראשית ו, ה)",'Human multiplication: human wickedness')],6:[('ויהי בנסעם מקדם (בראשית יא, ב) הבה נבנה לנו עיר (בראשית יא, ד)','Journey east: city-building rebellion'),('ויהי בימי אמרפל (בראשית יד, א) עשו מלחמה (בראשית יד, ב)','Amraphel: war'),('ויהי בהיות יהושע ביריחו (יהושע ה, יג) וחרבו שלופה בידו','Joshua in Jericho: drawn sword'),("ויהי ה\' את יהושע (יהושע ו, כז) וימעלו בני ישראל (יהושע ז, א)",'God with Joshua: Israel trespassed'),("ויהי איש אחד מן הרמתים (שמואל א א, א) כי את חנה אהב וה\' סגר רחמה (שמואל א א, ה)",'Man of Ramathaim: Hannah was barren')],7:[('ויהי (כי) זקן שמואל ולא הלכו בניו בדרכיו (שמואל א ח, ג)','Samuel aged: his sons failed to follow his ways'),("ויהי דוד לכל דרכיו משכיל [וה\' עמו] (שמואל א יח, יד) ויהי שאול עוין את דוד (שמואל א יח, ט)",'David succeeded: Saul eyed David with hostility'),('ויהי כי ישב המלך בביתו (שמואל ב ז, א) רק אתה לא תבנה הבית (מלכים א ח יט)','King settled at home: denied building the Temple')]}
for n,arr in examples.items():
 for i,(q,p) in enumerate(arr,1):
  k=f'{n}_{i}';C(k,n,q,'ויהי sorrow example: '+p,unc=['Anonymous exemplification of the alternatively attributed tradition; no new named speaker assigned.']);E(k,n,q,'c'+k,'c4','support')
Q('8',8,'והכתיב (ויקרא ט, א) ויהי ביום השמיני','Does ויהי ביום השמיני contradict the sorrow rule?')
C('8joy',8,'אותו היום היתה שמחה לפני הקדוש ברוך הוא כיום שנבראו בו שמים וארץ','The eighth inauguration day brought joy before God comparable to creation.','anonymous baraita',role='collective')
C('8analogy',8,'כתיב הכא ויהי ביום השמיני וכתיב התם (בראשית א, ה) ויהי (בקר) יום אחד','The two ויהי verses ground the comparison of inauguration with creation.')
E('8challenge',8,'והכתיב','q8','c4','objection');E('8support',8,'ותניא','c8joy','q8','support');E('8analogy',8,'כתיב הכא ויהי ביום השמיני וכתיב התם (בראשית א, ה) ויהי (בקר) יום אחד','c8analogy','c8joy','analogy')
C('9',9,None,'Nadab and Abihu died on that day; sorrow is also present.');E('9',9,None,'c9','q8','answer')
for i,q in enumerate(['והכתיב (מלכים א ו, א) ויהי בשמונים שנה וארבע מאות שנה','והכתיב (בראשית כט, י) ויהי כאשר ראה יעקב את רחל','והכתיב ויהי ערב ויהי בקר יום אחד','והאיכא שני','והאיכא שלישי','והאיכא טובא'],1):
 Q('10_'+str(i),10,q,'Counterexample to unrestricted ויהי sorrow rule: '+q);E('10_'+str(i),10,q,'q10_'+str(i),'c4','objection')
C('11a',11,'כל ויהי איכא הכי ואיכא הכי','ויהי alone may indicate sorrow or otherwise.','רב אשי',mode='reconciled')
C('11b',11,'ויהי בימי אינו אלא לשון צער','ויהי בימי always indicates sorrow.','רב אשי',mode='reconciled',cond=['The formula includes בימי.'])
E('11qual',11,None,'c11a','c4','qualification');E('11dist',11,None,'c11b','c11a','distinction')
for i in range(1,7):E('11answer'+str(i),11,None,'c11a','q10_'+str(i),'answer')
C('12total',12,'חמשה ויהי בימי הוו','There are five occurrences of ויהי בימי.')
for i,q in enumerate(['ויהי בימי אחשורוש','ויהי בימי שפוט השופטים','ויהי בימי אמרפל','(ישעיהו ז, א) ויהי בימי אחז','(ירמיהו א, ג) ויהי בימי יהויקים'],1):
 C('12_'+str(i),12,q,'Listed occurrence: '+q);E('12_'+str(i),12,q,'c12_'+str(i),'c12total','support')
E('12scope',12,None,'c12total','c11b','support',False)
C('13',13,'אמוץ ואמציה אחים הוו','Amos and Amaziah were brothers.','רבי לוי',chain=['אבותינו'])
Q('13',13,'מאי קמ"ל','What does the Amos–Amaziah tradition teach?')
C('14k',14,'כל כלה שהיא צנועה בבית חמיה זוכה ויוצאין ממנה מלכים','A bride modest in her father-in-law’s house merits royal descendants.','רבי יונתן',cond=['Modesty in her father-in-law’s house.'],chain=['רבי שמואל בר נחמני','רבי יונתן'])
C('14p',14,'ונביאים','Such a modest bride merits prophetic descendants.','רבי יונתן',cond=['Modesty in her father-in-law’s house.'],chain=['רבי שמואל בר נחמני','רבי יונתן'])
Q('14proof',14,'מנלן','What is the source for the modest bride’s reward?')
C('14tamar',14,'מתמר','Tamar supplies the proof-example.')
C('14verse',14,'ויראה יהודה ויחשבה לזונה כי כסתה פניה','The cited verse says Judah considered her a prostitute because she covered her face.','Genesis 38:15',role='quoted_authority')
Q('14challenge',14,'משום דכסתה פניה ויחשבה לזונה','Why would covering her face make Judah think she was a prostitute?')
C('14initial',14,'משום דכסתה פניה ויחשבה לזונה','Her covering her face at the encounter caused her to be considered a prostitute.',mode='challenged',unc=['Questioned initial construal; corrected by 10b:15.'])
E('14initial',14,'משום דכסתה פניה ויחשבה לזונה','q14challenge','c14initial','objection')
E('14proof',14,'מתמר','c14tamar','q14proof','answer')
C('15cover',15,'אלא משום דכסתה פניה בבית חמיה','Tamar had covered her face in her father-in-law’s house.',mode='reconciled')
C('15unknown',15,'ולא הוה ידע לה','Judah did not recognize Tamar.',mode='reconciled',cond=['She had covered her face in his household.'])
C('15k',15,'זכתה ויצאו ממנה מלכים','Tamar merited royal descendants.')
C('15p',15,'ונביאים','Tamar merited prophetic descendants.')
C('15david',15,'מלכים מדוד','David establishes the royal descent.')
C('15repeat',15,'דא"ר לוי מסורת בידינו מאבותינו אמוץ ואמציה אחים היו','Amos and Amaziah were brothers.','רבי לוי',chain=['אבותינו'])
C('15isaiah',15,'וכתיב (ישעיהו א, א) חזון ישעיהו בן אמוץ','Isaiah is the son of Amos.','Isaiah 1:1',role='quoted_authority')
E('15correction',15,'אלא משום דכסתה פניה בבית חמיה','c15cover','c14initial','correction');E('15answer',15,'ולא הוה ידע לה','c15unknown','q14challenge','answer')
E('15k',15,'מלכים מדוד','c15david','c15k','support');E('15p',15,'נביאים דא"ר לוי מסורת בידינו מאבותינו אמוץ ואמציה אחים היו','c15repeat','c15p','support');E('15isaiah',15,'וכתיב (ישעיהו א, א) חזון ישעיהו בן אמוץ','c15isaiah','c15p','support')
E('15utility',15,None,'c15p','q13','answer');E('15modestk',15,None,'c15k','c14k','support');E('15modestp',15,None,'c15p','c14p','support')
C('16',16,'מקום ארון אינו מן המדה','The Ark’s place does not count within the room’s measured dimensions.','רבי לוי',chain=['אבותינו'])
C('17space',17,'ארון שעשה משה יש לו עשר אמות לכל רוח','Moses’ Ark had ten cubits of space in each direction.','anonymous baraita',role='collective')
C('17room',17,'ולפני הדביר עשרים אמה אורך','The inner chamber’s cited length is twenty cubits.','I Kings 6:20',role='quoted_authority')
C('17wing1',17,'כנף הכרוב האחד עשר אמות','The first cherub’s wing is ten cubits.','quoted scripture',role='quoted_authority')
C('17wing2',17,'וכנף הכרוב האחד עשר אמות','The other cherub’s wing is ten cubits.','quoted scripture',role='quoted_authority')
Q('17where',17,'ארון גופיה היכא הוה קאי','Where could the Ark itself stand within those dimensions?')
C('17miracle',17,'אלא לאו שמע מינה בנס היה עומד','The Ark stood miraculously.')
E('17baraita',17,'תניא נמי הכי','c17space','c16','support');E('17answer',17,'אלא לאו שמע מינה בנס היה עומד','c17miracle','q17where','answer');E('17resolution',17,'אלא לאו שמע מינה בנס היה עומד','c17miracle','c16','local_resolution')
for k in ['17room','17wing1','17wing2']:E(k,17,None,'c'+k,'q17where','support')
C('18opening',18,"ר' יונתן פתח לה פיתחא להאי פרשתא מהכא (ישעיהו יד, כב) וקמתי עליהם וגו' והכרתי לבבל שם ושאר ונין ונכד נאם ה'",'R. Yonatan opens the Esther exposition with Isaiah’s cutting off of Babylon’s name, remnant, offspring and progeny.','רבי יונתן')
for k,q,p in [('name','שם זה הכתב','Name means writing.'),('remnant','שאר זה לשון','Remnant means language.'),('offspring','נין זה מלכות','Offspring means kingship.'),('progeny','ונכד זו ושתי','Progeny means Vashti.')]:
 C('18'+k,18,q,p,'רבי יונתן');E('18'+k,18,q,'c18'+k,'c18opening','qualification')
C('19',19,None,'R. Shmuel bar Nachmani opens the Esther exposition with Isaiah’s replacement of thorn by cypress and nettle by myrtle.','רבי שמואל בר נחמני')
C('20haman',20,'תחת הנעצוץ תחת המן הרשע','The thorn represents wicked Haman.','רבי שמואל בר נחמני',unc=['Attribution carried from 10b:19; no fresh speaker marker.'])
C('20idol',20,'שעשה עצמו ע"ז','Haman made himself an object of idolatry.','רבי שמואל בר נחמני')
C('20proof',20,'דכתיב (ישעיהו ז, יט) ובכל הנעצוצים ובכל הנהלולים','Isaiah’s wording supplies the thorn/idolatry prooftext.','רבי שמואל בר נחמני')
E('20proof',20,'דכתיב (ישעיהו ז, יט) ובכל הנעצוצים ובכל הנהלולים','c20proof','c20idol','support');E('20reason',20,'שעשה עצמו ע"ז','c20idol','c20haman','support')
C('21mord',21,'יעלה ברוש זה מרדכי','The cypress represents Mordecai.','רבי שמואל בר נחמני')
C('21spice',21,'שנקרא ראש לכל הבשמים','Mordecai is called chief of all spices.','רבי שמואל בר נחמני')
C('21verse',21,'שנאמר (שמות ל, כג) ואתה קח לך בשמים ראש מר דרור','The cited Torah verse places pure myrrh among principal spices.','Exodus 30:23',role='quoted_authority')
C('21targum',21,'ומתרגמינן מרי דכי','The translation renders מר דרור as מרי דכי.','anonymous translation tradition',role='collective')
E('21reason',21,'שנקרא ראש לכל הבשמים','c21spice','c21mord','support');E('21verse',21,'שנאמר (שמות ל, כג) ואתה קח לך בשמים ראש מר דרור','c21verse','c21spice','support');E('21targum',21,'ומתרגמינן מרי דכי','c21targum','c21spice','support')
C('22vashti',22,'תחת הסרפד תחת ושתי הרשעה','The nettle represents wicked Vashti.','רבי שמואל בר נחמני')
C('22descent',22,'בת בנו של נבוכדנצר הרשע','Vashti is the daughter of wicked Nebuchadnezzar’s son.','רבי שמואל בר נחמני')
C('22burn',22,"ששרף רפידת בית ה'",'Nebuchadnezzar burned the Temple’s interior furnishing.','רבי שמואל בר נחמני')
C('22gold',22,'דכתיב (שיר השירים ג, י) רפידתו זהב','The cited verse says its furnishing is gold.','Song of Songs 3:10',role='quoted_authority')
E('22gold',22,'דכתיב (שיר השירים ג, י) רפידתו זהב','c22gold','c22burn','support');E('22burn',22,"ששרף רפידת בית ה'",'c22burn','c22vashti','support');E('22descent',22,'בת בנו של נבוכדנצר הרשע','c22descent','c22vashti','support')
C('23esther',23,'יעלה הדס זו אסתר הצדקת','The myrtle represents righteous Esther.','רבי שמואל בר נחמני')
C('23name',23,'שנקראת הדסה','Esther is named Hadassah.','רבי שמואל בר נחמני')
C('23verse',23,'שנאמר (אסתר ב, ז) ויהי אומן את הדסה','Esther’s Hadassah name is established by the cited verse.','Esther 2:7',role='quoted_authority')
C('23reading',23,"והיה לה' לשם זו מקרא מגילה",'A name for God means the reading of the Megillah.','רבי שמואל בר נחמני')
C('23purim',23,'לאות עולם לא יכרת אלו ימי פורים','An everlasting sign not cut off means the days of Purim.','רבי שמואל בר נחמני')
E('23name',23,'שנקראת הדסה','c23name','c23esther','support');E('23verse',23,'שנאמר (אסתר ב, ז) ויהי אומן את הדסה','c23verse','c23name','support')
for k,n in [('20haman',20),('21mord',21),('22vashti',22),('23esther',23),('23reading',23),('23purim',23)]:E(k+'opening',n,None,'c'+k,'c19','qualification')
C('24',24,None,'R. Yehoshua ben Levi opens the Esther exposition with the verse comparing joy in beneficence with causing joy in harming Israel.','רבי יהושע בן לוי',unc=['Meaning of ישיש resolved by 10b:25–27, not an assertion that God personally rejoices at the wicked’s fall.'])
Q('25',25,'ומי חדי הקב"ה במפלתן של רשעים','Does God rejoice at the downfall of the wicked?')
C('25verse',25,"והא כתיב (דברי הימים ב כ, כא) בצאת לפני החלוץ ואומרים הודו לה' כי לעולם חסדו",'The cited military thanksgiving omits כי טוב.','II Chronicles 20:21',role='quoted_authority')
C('25john',25,'לפי שאין הקב"ה שמח במפלתן של רשעים','God does not rejoice at the downfall of the wicked.','רבי יוחנן')
C('26angels',26,'בקשו מלאכי השרת לומר שירה','The ministering angels sought to sing.','רבי יוחנן')
C('26god',26,'אמר הקב"ה מעשה ידי טובעין בים ואתם אומרים שירה','God objected to song while His creatures were drowning.','הקב"ה',chain=['רבי יוחנן'],role='quoted_authority')
C('27not',27,'הוא אינו שש','God himself does not rejoice.','רבי אלעזר',mode='reconciled')
C('27others',27,'אבל אחרים משיש','God causes others to rejoice.','רבי אלעזר',mode='reconciled')
C('27word',27,'ודיקא נמי דכתיב כן ישיש ולא כתיב ישוש ש"מ','The causative ישיש, rather than ישוש, confirms the distinction.')
E('25objection',25,'ומי חדי הקב"ה במפלתן של רשעים','q25','c24','objection');E('25support',25,'לפי שאין הקב"ה שמח במפלתן של רשעים','c25john','q25','support');E('26support',26,None,'c26god','c25john','support');E('27answer',27,'הוא אינו שש אבל אחרים משיש','c27others','q25','answer');E('27dist',27,'הוא אינו שש אבל אחרים משיש','c27others','c27not','distinction');E('27resolution',27,None,'c27others','c24','local_resolution');E('27word',27,'ודיקא נמי דכתיב כן ישיש ולא כתיב ישוש ש"מ','c27word','c27others','support')
E('cont4',5,None,S[4],S[5],'continuation',False);E('cont24',24,None,S[24],S[25],'continuation',False)
# Additional attribution-level transmitter records preserve voice/holder distinction.
for k,n,q,h,target in [('14trans',14,'דא"ר שמואל בר נחמני אמר רבי יונתן','רבי שמואל בר נחמני','c14k'),('14transp',14,'דא"ר שמואל בר נחמני אמר רבי יונתן','רבי שמואל בר נחמני','c14p')]:
 add('a'+k,'attributions',n,dict(surface=h,role='transmitter',candidates=[h],scope=keys[target],transmission_chain=['רבי שמואל בר נחמני','רבי יונתן']),q,links=[keys[target]])
# Link positions to explicit local questions, retaining textually asserted statuses.
for r in R:
 if r['layer']=='positions':
  ck=r['content']['claim_id'].split('.')[-1]
  qk={'c9':'q8','c11a':'q10_1','c14tamar':'q14proof','c15unknown':'q14challenge','c15p':'q13','c17miracle':'q17where','c27others':'q25'}.get(ck)
  if qk:r['content']['question_id']=keys[qk];r['links'].append(keys[qk])
notes={5:'Three separate sorrow examples retained; continued attribution from 10b:4 is alternative, not a fresh named utterance.',6:'Five separate sorrow examples retained, including Joshua occurrences as distinct evidence.',7:'Three separate sorrow examples retained; biblical Samuel is not the amora Shmuel.',8:'Objection, baraita joy, and verbal analogy retained; answer at 10b:9.',9:'Nadab/Abihu death is the specific answer to the joyous eighth day.',10:'Six separate objections retained: Temple, Rachel, day one, day two, day three, and many more.',11:'Two atomic scopes retained: general ויהי variable; ויהי בימי sorrow. Rav Ashi is not Rav.',12:'Five-item inventory and count retained separately, including repeated earlier examples.',13:'Amos/Amaziah brotherhood and utility question; source tradition attributed to R. Levi.',14:'Royal and prophetic consequences split; transmitter and authority separated; initial facial-covering construal challenged.',15:'Correction locates covering in father-in-law household; nonrecognition, royal descent, prophecy descent, repeated tradition and Isaiah proof retained.',16:'R. Levi ancestral tradition: Ark space excluded from measure.',17:'Each dimension separately recorded, including repeated ten-cubit wings; spatial question and miracle conclusion retained.',18:'Opening verse and four distinct identifications retained.',19:'Opening belongs to R. Shmuel bar Nachmani, not Shmuel; its explanations continue through 23.',20:'Haman identification, self-idolatry, and thorn prooftext retained.',21:'Mordecai identification, spice leadership, Torah citation and Aramaic wordplay retained separately.',22:'Vashti identification, descent via Nebuchadnezzar’s son, burning and gold furnishing proof retained.',23:'Esther, Hadassah, prooftext, Megillah reading, and enduring Purim retained separately.',24:'Opening verse retained with context-only challenge and causative resolution at 25–27; does not assert divine joy at wicked downfall.'}
zero={
 'questions':'No explicit question in this segment; it supplies an example, assertion, interpretation, or answer rather than interrogative wording.',
 'edges':'No separately evidenced argument relation beyond those recorded in adjacent dependency segments.',
 'attributions':'No independently recoverable attribution beyond the contextual voice.',
 'positions':'No independent proposition-bearing position found after source pass.',
 'claims':'No assertion found after source pass.',
 'utterances':'No separate utterance found after source pass.'}
coverage=[]
for n in range(5,25):
 sid=ss[ref(n)]['id']
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  if layer=='reconciliation':rationale='Source-based omission reread: '+notes[n]+' Compared each quoted clause and its continuation with the inventory; no further unrecorded item identified.';result='none_found_after_pass'
  else:rationale=notes[n]+(' Typed records preserve the identified units for this pass.' if ids else ' '+zero.get(layer,'No item found in this pass.')+' Evidence inspected: '+ss[ref(n)]['text']);result='records_found' if ids else 'none_found_after_pass'
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result=result,record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Megillah',owner='independent_source_reader_cycle2',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_format_inputs'][1]['sha256'],schema_sha256=j['common_format_inputs'][0]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/megillah_cycle2_readiness',model_id=None),records=R,coverage=coverage,open_tails=[r['id'] for r in R if r['layer']=='structure' and r['content']['boundary']!='closed'])
# Call the pinned native semantic validator on a synthetic empty reader state only.
rp=pathlib.Path(j['common_format_inputs'][2]['path']);spec=importlib.util.spec_from_file_location('pinned_reader_runner',rp);runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
state=runner.validate_apply(runner.empty(),p,{x['id']:x for x in ss.values()},p)
assert len(coverage)==160 and {c['segment_id'] for c in coverage}=={ss[x]['id'] for x in j['core_refs']}
assert all(c['extraction_state']=='completed' for c in coverage)
files={}
def write(name,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode(); path=ROOT/name
 with path.open('xb') as f:f.write(b)
 files[name]=sha(b)
write('source_inventory.json',list(ss.values()))
write('typed_records.json',p)
write('dependencies.json',dict(context_only_refs=[x for x in ss if ss[x]['role']=='context_only'],record_bearing_context_refs=[ref(x) for x in [4,25,26,27]],dependencies=[dict(record_id=r['id'],links=r['links'],typed_foreign_keys={k:v for k,v in r['content'].items() if k in ['claim_id','question_id','source_id','target_id']}) for r in R],scope='Only 20 core refs receive coverage; context dependencies are not extra production core.'))
write('observations.json',dict(source_based_omission_notes=notes,first_reading_corrections=[dict(kind='source_correction_not_reader_rewrite',refs=['Megillah 10b:4','Megillah 10b:11'],description='Initial unrestricted ויהי claim retained; Rav Ashi restricts categorical sorrow to ויהי בימי.'),dict(kind='source_correction_not_reader_rewrite',refs=['Megillah 10b:14','Megillah 10b:15'],description='Face covering at encounter is challenged; correction locates modest covering at father-in-law household.'),dict(kind='continuation_resolution',refs=['Megillah 10b:24','Megillah 10b:25','Megillah 10b:27'],description='Opening verse does not settle whether God rejoices; continuation distinguishes causing others to rejoice.' )],reader_revisions=[],repeated_occurrences=['Amos/Amaziah brotherhood separately retained at 13 and 15.','ויהי examples at 5–7 and inventory at 12 separately retained.','Two ten-cubit wing statements separately retained at 17.'],limitations=['AI provisional, unreviewed, ineligible for ML.','Atomic editorial source paraphrases remain interpretive; no human scholarly approval.','Context beyond dependency records read but not exhaustively annotated.']))
write('exposure.json',dict(agent_id='/root/megillah_cycle2_readiness',actual_start='Authorized start message preceding first neutral-job read',read_inputs=[str(JP)]+[x['path'] for x in j['common_format_inputs']]+[j['source']['path']],source_refs_read=j['minimum_context_refs'],forbidden_inputs_read=[],label_exposure=False,prior_exposure='No prior source/artifact exposure before this task; inherited project instructions only.',method='Interactive independent source reading; no producer/canonical imports; pinned validator only; no paid API or alternate route.'))
write('validation.json',dict(native_validate_apply_pass=True,synthetic_empty_reader_state=True,schema_pass=True,evidence_offsets_pass=True,graph_endpoints_pass=True,foreign_keys_pass=True,primary_partitions_pass=True,exact_open_tails_pass=True,open_tails=p['open_tails'],core_segments=20,completed_cells=160,record_count=len(R),layer_counts={l:sum(r['layer']==l for r in R) for l in runner.LAYERS},canonical_writes=False))
write('manifest.json',dict(frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),job_id=j['job_id'],neutral_job_sha256=sha(JP.read_bytes()),source_sha256=j['source']['sha256'],common_format_inputs=j['common_format_inputs'],core_refs=j['core_refs'],files=dict(files),labels_exposed_before_freeze=False,status='source_only_frozen',scholarly_status='AI provisional; independent reading does not confer human scholarly approval'))
print(json.dumps(dict(files=files,records=len(R),cells=len(coverage),open_tails=p['open_tails']),indent=2))
