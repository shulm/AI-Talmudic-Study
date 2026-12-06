import json, hashlib, pathlib, sys, importlib.util, datetime
sys.dont_write_bytecode=True
OUT=pathlib.Path(__file__).parent
JOB=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_CAPACITY_20261203_005/NEUTRAL_JOB_V2.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def freeze(name,x):
 p=OUT/name; b=enc(x)
 if p.exists(): assert p.read_bytes()==b, 'immutable conflict '+name
 else:
  with p.open('xb') as f:f.write(b)
 return sha(b)
j=read(JOB)
assert sha(JOB.read_bytes())=='322eda0d0ef3a53433f993fad04088b6e225e62f6493e23652cdcaf1447bd67b'
for x in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]: assert sha(pathlib.Path(x['path']).read_bytes())==x['sha256']
src=read(j['source']['path']); rows={}; byref={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+sha('|'.join(['Bava Batra','Wikisource Talmud Bavli',str(i),str(k)]).encode())[:20]
  r=dict(id=sid,ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',source_index=[i,k],text=t,text_sha256=sha(t.encode()))
  rows[sid]=r; byref[r['ref']]=r
for m in j['source_coordinate_manifest']:
 assert all(rows[m['id']][k]==v for k,v in m.items())
records=[]; labels={}; inventories=[]
def E(ref,quote=None):
 r=byref['Bava Batra '+ref]; t=r['text']; q=quote or t; a=t.index(q)
 return dict(segment_id=r['id'],start_char=a,end_char=a+len(q),quote=q)
def R(label,layer,ev,content,links=[],uncertainty=[],origin='source_paraphrase'):
 rid='bb_ind_'+label; assert label not in labels;labels[label]=rid
 records.append(dict(id=rid,layer=layer,evidence=ev,content=content,origin=origin,uncertainty=uncertainty,links=list(links)))
 return rid
def unit(label,ref,q,prop,holder=None,mode='asserted',conditions=[],role='statement',uncertainty=[],pos=True):
 ev=[E(ref,q)]
 u=R(label+'_u','utterances',ev,dict(textual_voice=holder or 'anonymous',discourse_role=role,composition='atomic'),uncertainty=uncertainty)
 c=R(label,'claims',ev,dict(proposition=prop,conditions=conditions,scope='Bava Batra '+ref,assertion_mode=mode),[u],uncertainty)
 R(label+'_a','attributions',ev,dict(surface=holder or 'סתמא',role='speaker' if holder else 'anonymous',candidates=[holder] if holder else [],scope=c,transmission_chain=[]),[u,c],uncertainty)
 if pos:R(label+'_p','positions',ev,dict(holder_candidates=[holder] if holder else [],claim_id=c,question_id=None,conditions=conditions,local_status=mode),[c],uncertainty)
 inventories.append(dict(claim_id=c,ref='Bava Batra '+ref,proposition=prop,mode=mode,conditions=conditions,source_evidence=ev))
 return c
def Q(label,ref,q,form,holder=None,conditions=[]):
 ev=[E(ref,q)]; u=R(label+'_u','utterances',ev,dict(textual_voice=holder or 'anonymous',discourse_role='question',composition='atomic'))
 z=R(label,'questions',ev,dict(formulation=form,question_origin='explicit',conditions=conditions,answer_set_status='partial'),[u])
 R(label+'_a','attributions',ev,dict(surface=holder or 'סתמא',role='speaker' if holder else 'anonymous',candidates=[holder] if holder else [],scope=z,transmission_chain=[]),[z,u]);return z
def edge(label,ref,q,a,b,rel,explicit=True):
 return R(label,'edges',[E(ref,q)],dict(source_id=labels[a],target_id=labels[b],relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),[labels[a],labels[b]],origin='source_paraphrase' if explicit else 'editorial_inference')

# Independently authored atomic source reading; no producer files are inputs.
Q('buyout_q','13a:2','אין בהן כדי לזה וכדי לזה מהו','What is the remedy when an asset cannot provide the required portion to each partner?')
unit('ry_buyout','13a:2','רב יהודה אמר אית דינא דגוד או אגוד','The buy-or-sell demand is legally available.','רב יהודה',conditions=['Asset lacks enough for each partner'])
unit('rn_no_buyout','13a:2','רב נחמן אמר לית דינא דגוד או אגוד','The buy-or-sell demand is not legally available.','רב נחמן',conditions=['Asset lacks enough for each partner'])
Q('inherit_q','13a:3','א"ל רבא לרב נחמן לדידך דאמרת לית דינא דגוד או אגוד בכור ופשוט שהניח להן אביהן עבד ובהמה טמאה כיצד עושין','How do a firstborn and ordinary heir use their inherited slave and unclean animal under Rav Nahman’s rule?','רבא',['Firstborn and ordinary heir','Inherited slave and unclean animal'])
unit('days','13a:3','א"ל שאני אומר עובד לזה יום אחד ולזה שני ימים','Service is allocated one day to one heir and two days to the other.','רב נחמן',conditions=['Firstborn and ordinary heir'],uncertainty=['The text does not identify each heir in the answer; allocation of two days to the firstborn follows the question.'])
unit('bh_days','13a:4','מי שחציו עבד וחציו בן חורין עובד את רבו יום אחד ואת עצמו יום אחד דברי בית הלל','A half-slave half-free person serves the master one day and himself one day.','בית הלל','retracted',conditions=['Half-slave half-free'],uncertainty=['Retraction is explicit in 13a:5.'])
unit('bs_defect','13a:4','בית שמאי אומרים תקנתם את רבו את עצמו לא תקנתם','The alternating-days arrangement benefits the master but does not remedy the person’s situation.','בית שמאי',role='objection')
unit('cannot_slave','13a:4','לישא שפחה אינו יכול','He cannot marry a slave woman.','בית שמאי',conditions=['Half-slave half-free'])
unit('cannot_free','13a:4','לישא בת חורין אינו יכול','He cannot marry a free woman.','בית שמאי',conditions=['Half-slave half-free'])
Q('idle_q','13a:4','יבטל והלא לא נברא העולם אלא לפריה ורביה','Should he remain without marriage despite the world’s purpose of procreation?','בית שמאי')
unit('procreation','13a:4','והלא לא נברא העולם אלא לפריה ורביה שנאמר (ישעיהו מה, יח) לא תהו בראה לשבת יצרה','The world was created for procreation; Isaiah 45:18 is adduced.','בית שמאי',role='scriptural support')
unit('free_compel','13a:5','אלא כופין את רבו ועושין אותו בן חורין','The master is compelled to emancipate the person.','בית שמאי',conditions=['Half-slave half-free'])
unit('half_debt','13a:5','וכותבין שטר על חצי דמיו','A debt instrument is written for half his value.','בית שמאי',conditions=['Compelled emancipation of half-slave half-free'])
unit('bh_retract','13a:5','וחזרו ב"ה להורות כדברי ב"ש','Beit Hillel retracted and taught according to Beit Shammai.',role='reported retraction',pos=False)
unit('slave_dist','13a:6','שאני הכא דאגוד איכא גוד ליכא','The half-free case differs: buying the remaining share is possible, but selling his free self is not.','',conditions=['Half-slave half-free'],role='distinction',uncertainty=['Expansion of agud/gud into purchase/sale is contextual paraphrase, not literal wording.'])
unit('bath_narr','13a:7','שני אחין אחד עני ואחד עשיר והניח להן אביהן מרחץ ובית הבד','Two brothers, one poor and one rich, inherit a bathhouse and olive press.',role='case introduction',pos=False)
unit('bath_rent','13a:7','עשאן לשכר השכר לאמצע','If the father made them for rental, rental income is shared.',conditions=['Father designated facilities for rental'])
unit('bath_self','13a:7','עשאן לעצמו הרי עשיר אומר לעני','If the father made them for his own use, the rich brother may address the poor brother as continued in 13b:1.',conditions=['Father designated facilities for personal use'],role='case condition')
unit('bath_servants','13b:1','קח לך עבדים וירחצו במרחץ','The rich brother may tell the poor brother to obtain servants to bathe in the bathhouse.',conditions=['Inherited facilities made for personal use'],uncertainty=['Rich brother is a case participant, not a named sage.'])
unit('bath_olives','13b:1','קח לך זיתים ובא ועשה בבית הבד','He may tell the poor brother to obtain olives and use the press.',conditions=['Inherited facilities made for personal use'])
unit('bath_dist','13b:1','התם נמי גוד איכא אגוד ליכא','There too the poor brother can offer sale but lacks the means to buy; the bilateral buy-or-sell option is absent.',role='distinction',conditions=['Poor brother in inherited bathhouse/press case'])
unit('named_split','13b:2','כל שאילו יחלק ושמו עליו חולקין','An asset is divided if each divided portion retains its name.',role='quoted baraita')
unit('price','13b:2','אם לאו מעלין אותו בדמים','If it would not retain its name, it is assessed in money.',conditions=['Division destroys the asset’s name'],role='quoted baraita')
unit('tannaim','13b:2','תנאי היא','An anonymous proposed response makes the buy-or-sell question a tannaitic dispute.',mode='challenged',role='proposed reconciliation',uncertainty=['The reconstruction supporting this response is rejected in 13b:4.'])
unit('less_yes','13b:2','טול אתה שיעור ואני פחות שומעין לו','An offer that the other take the required measure while the offeror takes less is accepted.',conditions=['Offeror voluntarily takes less than required measure'],role='quoted baraita')
unit('less_no','13b:2','רבן שמעון בן גמליאל אומר אין שומעין לו','The offer is not accepted.','רבן שמעון בן גמליאל',conditions=['Offeror proposes other receive measure and himself less'])
Q('rsbg_q','13b:3','היכי דמי אילימא כדתני מאי טעמא דרשב"ג','On the literal reading, what explains Rabban Shimon ben Gamliel’s refusal?')
unit('reconstruct_yes','13b:3','טול אתה שיעור ואני פחות שומעין לו וגוד או אגוד נמי שומעין לו','A proposed expanded baraita accepts both the lesser-share offer and buy-or-sell demand.',mode='rejected',role='hypothetical textual reconstruction',uncertainty=['Not an accepted emendation; 13b:4 rejects the reconstruction.'])
unit('reconstruct_no','13b:3','ואתא רשב"ג למימר אין שומעין לו','The reconstruction would interpret Rabban Shimon ben Gamliel as rejecting buy-or-sell.',mode='rejected',role='hypothetical attribution',uncertainty=['Do not register this as Rabban Shimon ben Gamliel’s maintained view.'],pos=False)
unit('literal_restore','13b:4','לא לעולם כדקתני','The baraita can remain as literally taught without the proposed expansion.',role='rejection')
unit('no_money','13b:4','אי בדמי לית לי דמי למיתן לך','The recipient can refuse compensation for the extra share because he lacks money.',conditions=['Explaining Rabban Shimon ben Gamliel','Extra share for payment'],role='reconstructed case speech')
unit('no_gift','13b:4','במתנה לא ניחא לי דכתיב (משלי טו, כז) ושונא מתנות יחיה','The recipient may refuse a gift, invoking Proverbs 15:27 that one who hates gifts lives.',conditions=['Explaining Rabban Shimon ben Gamliel','Extra share as gift'],role='reconstructed case speech')
unit('abaye_shmuel','13b:5','א"ל אביי לרב יוסף הא דרב יהודה דשמואל היא','Abaye proposes to Rav Yosef that Rav Yehuda’s buy-or-sell rule derives from Shmuel.','אביי','challenged',role='inferential attribution',uncertainty=['An inference, not an explicit transmission chain; Rav Shalman supplies a consensual reading.'])
unit('sacred_mishna','13b:5','דדתנן' if False else 'דתנן וכתבי הקודש אע"פ ששניהם רוצים לא יחלוקו','Sacred writings may not be divided even when both owners consent.',role='Mishnah quotation')
unit('shmuel_one','13b:5','ואמר שמואל לא שנו אלא בכרך אחד','Shmuel restricts the prohibition to a single roll.','שמואל',conditions=['Sacred writings in one roll'])
unit('shmuel_two','13b:5','אבל בשני כריכות חולקין','Two separate rolls may be divided.','שמואל',conditions=['Sacred writings in two rolls'],uncertainty=['Consent supplied by Rav Shalman at 13b:6.'])
Q('shmuel_q','13b:5','ואי ס"ד לית דינא דגוד או אגוד מאי איריא בכרך אחד אפילו בשני כריכין נמי','Without buy-or-sell, why permit division of two rolls?','אביי')
unit('consent','13b:6','תרגמא רב שלמן בששניהן רוצין','Rav Shalman interprets Shmuel’s permission as applying when both consent.','רב שלמן',conditions=['Both partners consent'],role='qualification')
unit('ameimar','13b:7','אמר אמימר הלכתא אית דינא דגוד או אגוד','Ameimar rules that buy-or-sell is available.','אמימר',role='local halakhic ruling')
Q('ashi_rn','13b:7','אמר ליה רב אשי לאמימר הא דרב נחמן מאי','What of Rav Nahman’s contrary view?','רב אשי')
unit('not_heard','13b:7','אמר ליה לא שמיעא לי','Ameimar replies that he has not heard it.','אמימר',role='answer',uncertainty=['Literal formula is immediately interpreted by the narrator as disagreement.'])
unit('not_accept','13b:7','כלומר לא סבירא לי','The narrator explains Ameimar’s formula as not accepting the view.',role='editorial gloss',pos=False)
unit('maids_narr','13b:7','רבין בר חיננא ורב דימי בר חיננא שבק להו אבוה תרתי אמהתא חדא ידעא אפיא ובשולי וחדא ידעא פילכא ונוולא','Ravin bar Hinena and Rav Dimi bar Hinena inherited two maidservants: one skilled in baking/cooking, the other in spinning/weaving.',role='narrative',pos=False)
unit('rava_maids','13b:7','ואתו לקמיה דרבא ואמר להו לית דינא דגוד או אגוד','Rava denied a buy-or-sell demand in the brothers’ maidservant case.','רבא',conditions=['Two maidservants with complementary skills'],uncertainty=['13b:8 narrows the case; not a general denial.'])
unit('both_need','13b:8','שאני התם דלמר מיבעי ליה תרוייהו ולמר מיבעי ליה תרוייהו','The maidservant case differs because each brother needs both.',role='distinction')
unit('one_each','13b:8','כי קאמר ליה שקול את חדא ואנא חדא לאו גוד או אגוד הוא','An offer that each take one maidservant is not a buy-or-sell offer.',conditions=['Each needs both complementary servants'],role='qualification')
Q('books_objection','13b:8','(וכי לא מצי למימר הכי) והא כתבי הקדש דתרוייהו מיבעי להו','How does the distinction work given that both sacred writings are needed?',conditions=['Parenthetical wording preserved; editorial status in source not resolved'])
unit('shmuel_repeat','13b:8','ואמר שמואל לא שנו אלא בכרך אחד אבל בשני כריכין חולקין','Shmuel’s single-roll versus two-roll distinction is quoted again.','שמואל',conditions=['Sacred writings'],role='repeated quotation')
unit('consent_repeat','13b:8','הא תרגמא רב שלמן בשרצו','The previously stated consent restriction answers the objection.','רב שלמן',conditions=['Both consent'],role='repeated interpretation')
unit('rm_join','13b:9','מדביק אדם תורה נביאים וכתובים כאחד דברי רבי מאיר','One may join Torah, Prophets and Writings together.','רבי מאיר',role='baraita position')
unit('rj_separate','13b:9',"ר' יהודה אומר תורה בפני עצמה נביאים בפני עצמן וכתובים בפני עצמן",'Torah, Prophets and Writings are each kept as a separate category.','רבי יהודה',role='baraita position')
unit('sages_separate','13b:9','וחכמים אומרים כל אחד ואחד בפני עצמו','Each individual book is kept separate.','חכמים',role='baraita position')
unit('boethus','13b:10','ואמר רבי יהודה מעשה בביתוס בן זונין שהיו לו שמנה נביאים מדובקין כאחד על פי ר"א בן עזריה','Rabbi Yehuda reports that Boethus ben Zonin possessed eight joined Prophets with Rabbi Elazar ben Azariah’s authorization.','רבי יהודה',role='reported precedent',pos=False)
unit('some_say','13b:10','ויש אומרים לא היו לו אלא אחד אחד בפני עצמו','An alternative report says the books were each separate.',role='alternative narrative',pos=False,uncertainty=['Anonymous alternative; do not reconcile away the competing narrative.'])
unit('rabbi_case','13b:10','אמר רבי מעשה והביאו לפנינו תורה נביאים וכתובים מדובקים כאחד והכשרנום','Rabbi reports that joined Torah, Prophets and Writings were brought before them and they approved them.','רבי',role='reported precedent')
unit('torah_lines','13b:11','בין חומש לחומש של תורה ארבעה שיטין','Leave four lines between Torah books.')
unit('prophet_lines','13b:11','וכן בין כל נביא לנביא','Likewise leave four lines between Prophets.')
unit('twelve_lines','13b:11',"ובנביא של שנים עשר ג' שיטין",'Leave three lines between books within the Twelve.')
unit('end_start','13b:11','ומסיים מלמטה ומתחיל מלמעלה','One ends at the bottom and begins at the top.',uncertainty=['The terse rule’s precise scope is not expanded beyond source wording.'])
unit('join_baraita','13b:12','תנו רבנן הרוצה לדבק תורה נביאים וכתובים כאחד מדבק','A person wishing to join Torah, Prophets and Writings may do so.',role='baraita rule')
unit('front','13b:12','ועושה בראשו כדי לגול עמוד','Leave at the beginning enough material to wrap a roller.')
unit('back','13b:12','ובסופו כדי לגול היקף','Leave at the end enough material to wrap the circumference.')
unit('end_start_repeat','13b:12','ומסיים מלמטה ומתחיל מלמעלה','One ends at the bottom and begins at the top.',role='repeated baraita rule')
unit('cut','14a:1','ואם בא לחתוך חותך','If one wishes to cut the joined books apart, one may cut.',role='baraita continuation')
Q('cut_q','14a:1','מאי קאמר','What does the cutting clause mean?')
unit('cut_explain','14a:1','הכי קאמר שאם בא לחתוך חותך','The rule is formulated so that if one wishes to cut, one can cut.',role='explanation',uncertainty=['The facilitative meaning is paraphrase of the explanatory reformulation, not an additional prohibition.'])
unit('wrap_baraita','14a:2','תחלת ספר וסופו כדי לגול','A cited baraita requires wrapping material at both the beginning and the end.',role='contradictory baraita')
Q('wrap_q','14a:2','כדי לגול מאי','What measure is meant by enough to wrap?')
unit('wrap_roller','14a:2','אי כדי לגול עמוד קשיא הקף','If both ends mean enough for a roller, the circumference requirement is difficult.',mode='hypothetical',conditions=['Interpreting both ends as roller measure'],role='objection')
unit('wrap_circ','14a:2','אי כדי לגול הקף קשיא עמוד','If both mean enough for the circumference, the roller requirement is difficult.',mode='hypothetical',conditions=['Interpreting both ends as circumference measure'],role='objection')
# Continuation context, never counted as additional completed core cells.
unit('rnbi_answer','14a:3','א"ר נחמן בר יצחק לצדדין קתני','Rav Nahman bar Yitzhak explains the two ends distributively, each with its respective measure.','רב נחמן בר יצחק',role='answer')
unit('ashi_answer','14a:4','רב אשי אמר כי תניא ההיא בספר תורה','Rav Ashi locates the cited baraita specifically in a Torah scroll.','רב אשי',conditions=['Cited start/end baraita concerns a Torah scroll'],role='alternative answer')
unit('other_rolls','14a:4','כדתניא כל הספרים נגללים מתחלתן לסופן','Other books roll from beginning toward end.',role='supporting baraita')
unit('torah_roll','14a:4','וס"ת נגלל לאמצעיתו','A Torah scroll rolls toward its middle.',role='supporting baraita')
unit('two_rollers','14a:4','ועושה לו עמוד אילך ואילך','A Torah scroll receives a roller on each side.',role='supporting baraita')
unit('jerusalem','14a:4','א"ר אליעזר בר\' צדוק כך היו כותבי ספרים שבירושלים עושין ספריהם','Rabbi Eliezer bar Tzadok reports that Jerusalem scribes made their books this way.','רבי אליעזר ברבי צדוק',role='reported practice',uncertainty=['Name expanded from source abbreviation; attribution surface retained separately.'])

# Explicit transmission/authority roles supplement speakers; narrative actors are not sages’ positions.
R('boethus_authority','attributions',[E('13b:10','על פי ר"א בן עזריה')],dict(surface='ר"א בן עזריה',role='quoted_authority',candidates=['רבי אלעזר בן עזריה'],scope=labels['boethus'],transmission_chain=['רבי יהודה']),[labels['boethus']],['Expansion of ר"א as אלעזר is a conventional identification; source abbreviation preserved.'])
R('boethus_transmitter','attributions',[E('13b:10','ואמר רבי יהודה')],dict(surface='רבי יהודה',role='transmitter',candidates=['רבי יהודה'],scope=labels['boethus'],transmission_chain=['רבי יהודה']),[labels['boethus']])
R('bh_final_holder','attributions',[E('13a:5','וחזרו ב"ה להורות כדברי ב"ש')],dict(surface='ב"ה',role='position_holder',candidates=['בית הלל'],scope=labels['free_compel'],transmission_chain=[]),[labels['free_compel'],labels['bh_retract']])
R('bh_final','positions',[E('13a:5')],dict(holder_candidates=['בית הלל'],claim_id=labels['free_compel'],question_id=None,conditions=['Half-slave half-free'],local_status='adopted after retraction'),[labels['free_compel'],labels['bh_retract']])

edge('answer_ry','13a:2','רב יהודה אמר','ry_buyout','buyout_q','answer')
edge('answer_rn','13a:2','רב נחמן אמר','rn_no_buyout','buyout_q','answer')
edge('answer_days','13a:3','א"ל שאני אומר','days','inherit_q','answer')
edge('challenge_days','13a:4','מיתיבי','bs_defect','days','objection')
edge('bs_challenge','13a:4','תקנתם את רבו את עצמו לא תקנתם','bs_defect','bh_days','objection')
edge('support_marriage1','13a:4','לישא שפחה אינו יכול','cannot_slave','bs_defect','support')
edge('support_marriage2','13a:4','לישא בת חורין אינו יכול','cannot_free','bs_defect','support')
edge('support_procreation','13a:4','והלא לא נברא העולם אלא לפריה ורביה','procreation','free_compel','support')
edge('retraction','13a:5','וחזרו ב"ה להורות כדברי ב"ש','bh_retract','bh_days','retraction')
edge('new_rule','13a:5','וחזרו ב"ה להורות כדברי ב"ש','bh_retract','free_compel','local_resolution')
edge('slave_answer','13a:6',None,'slave_dist','days','distinction')
edge('bath_challenge','13a:7','תא שמע','bath_self','ry_buyout','objection')
edge('bath_answer','13b:1','התם נמי','bath_dist','bath_self','distinction')
edge('price_challenge','13b:2','ת"ש','price','rn_no_buyout','objection')
edge('tannaitic_reply','13b:2','תנאי היא','tannaim','price','answer')
edge('reconstruct_support','13b:3','אלא לאו חסורי מחסרא','reconstruct_yes','tannaim','support')
edge('reject_reconstruct','13b:4','לא לעולם כדקתני','literal_restore','reconstruct_yes','correction')
edge('reject_attribution','13b:4','לא לעולם כדקתני','literal_restore','reconstruct_no','correction')
edge('money_answer','13b:4','אי בדמי','no_money','rsbg_q','answer')
edge('gift_answer','13b:4','במתנה','no_gift','rsbg_q','answer')
edge('abaye_support','13b:5','ואמר שמואל','shmuel_two','abaye_shmuel','support')
edge('shmuel_qualify','13b:6',None,'consent','shmuel_two','qualification')
edge('abaye_answer','13b:6',None,'consent','shmuel_q','answer')
edge('ameimar_reply','13b:7','אמר ליה לא שמיעא לי','not_heard','ashi_rn','answer')
edge('gloss','13b:7','כלומר לא סבירא לי','not_accept','not_heard','qualification')
edge('rava_challenge','13b:7','ולא והא','rava_maids','ameimar','objection')
edge('maid_answer','13b:8','שאני התם','both_need','rava_maids','distinction')
edge('maid_qualification','13b:8','לאו גוד או אגוד הוא','one_each','rava_maids','qualification')
edge('books_challenge','13b:8','והא כתבי הקדש','books_objection','one_each','objection')
edge('consent_answer','13b:8','הא תרגמא','consent_repeat','books_objection','answer')
edge('alternative_report','13b:10','ויש אומרים','some_say','boethus','correction',False)
edge('cut_answer','14a:1','הכי קאמר','cut_explain','cut_q','answer')
edge('wrap_challenge','14a:2','ורמינהי','wrap_baraita','front','objection')
edge('roller_difficulty','14a:2','קשיא הקף','wrap_roller','back','objection')
edge('circ_difficulty','14a:2','קשיא עמוד','wrap_circ','front','objection')
edge('rnbi_resolution','14a:3',None,'rnbi_answer','wrap_q','answer')
edge('ashi_resolution','14a:4','רב אשי אמר כי תניא ההיא בספר תורה','ashi_answer','wrap_q','answer')
edge('torah_support','14a:4','כדתניא','torah_roll','ashi_answer','support')
edge('rollers_support','14a:4','ועושה לו עמוד אילך ואילך','two_rollers','ashi_answer','support')
edge('practice_support','14a:4','כך היו כותבי ספרים שבירושלים עושין ספריהם','jerusalem','two_rollers','support')

# Primary ownership follows exact segment coordinates; structural continuation is explicit.
core=j['core_refs']; context=['Bava Batra 14a:3','Bava Batra 14a:4']
groups=[core[:14],core[14:16],core[16:17],core[17:]+context]
titles=['Indivisible property and buy-or-sell: challenges, retractions, consent and complementary use','Joining sacred books: three rules and alternative precedents','Spacing between books','Joined-scroll margins, cutting and alternate resolutions']
for group,title in zip(groups,titles):
 for n,ref in enumerate(group):
  boundary='closed' if len(group)==1 else ('open_right' if n==0 else 'open_left' if n==len(group)-1 else 'open_both')
  R('s_'+ref.split()[-1].replace(':','_'),'structure',[E(ref.replace('Bava Batra ',''))],dict(title=title,primary=True,boundary=boundary,legacy_ids=[]))
 for a,b in zip(group,group[1:]):
  al='s_'+a.split()[-1].replace(':','_');bl='s_'+b.split()[-1].replace(':','_')
  edge('cont_'+al,b.replace('Bava Batra ',''),None,al,bl,'continuation')

notes={
'13a:2':'Distinguish Rav Yehuda from Rav himself; actual opposition is Rav Yehuda/Rav Nahman, not Rav/Shmuel.',
'13a:3':'Rava is questioner; Rav Nahman answers with proportional service, not ownership division.',
'13a:4':'Preserve the quoted objection, both marital impossibilities and scriptural purpose; Beit Hillel’s view is later retracted.',
'13a:5':'Record compelled freedom, half-value debt and explicit Beit Hillel retraction separately.',
'13a:6':'Asymmetric purchase/sale is a distinction, not a new named authority.',
'13a:7':'Case facts, rental condition and personal-use condition continue into 13b:1.',
'13b:1':'Both practical invitations retained; the asymmetry answer is separate from the quoted rich brother’s speech.',
'13b:2':'Money valuation objection and proposed tannaitic answer retained; hypothetical reconstruction does not become accepted text.',
'13b:3':'Question and rejected reconstruction retained with no maintained Rabban Shimon ben Gamliel buyout attribution.',
'13b:4':'Literal baraita restored; lack of money and aversion to gifts are distinct reasons.',
'13b:5':'Abaye’s Shmuel derivation is an inference challenged by consensual interpretation, not a transmission chain.',
'13b:6':'Rav Shalman restricts permission to consent; no blanket opposition to buyout inferred.',
'13b:7':'Ameimar ruling, Rav Ashi question, narrator gloss and brothers’ narrative remain separate; Rava’s case is narrowed next.',
'13b:8':'Complementary need and non-buyout offer distinguish Rava; repeated Shmuel and Rav Shalman occurrences retained.',
'13b:9':'Three named/collective positions are all retained; anonymous baraita introducer is not an additional position.',
'13b:10':'Rabbi Yehuda reports, Rabbi Elazar ben Azariah authorizes, Boethus owns; anonymous alternative and Rabbi’s separate precedent retained.',
'13b:11':'Four lines for Torah/Prophets, three for Twelve, and bottom/top rule retained independently.',
'13b:12':'Joining permission, roller margin, circumference margin and bottom/top retained; continues to 14a:1–4.',
'14a:1':'Literal cutting clause, explicit question and explanatory reformulation retained.',
'14a:2':'Both hypothetical margin objections retained; answers are in fully reviewed context 14a:3–4, outside core denominator.'}
coverage=[]; omissions=[]
for ref in core:
 sid=byref[ref]['id'];short=ref.replace('Bava Batra ',''); local=[r for r in records if any(e['segment_id']==sid for e in r['evidence'])]
 for layer in j['required_layers']:
  rs=local if layer=='reconciliation' else [r for r in local if r['layer']==layer]
  rationale=notes[short]
  if not rs:
   rationale+=' Source-only reread: '+({'questions':'No additional explicit interrogative occurs in this segment; an introduced objection is represented by utterance/edge rather than fabricated question.','positions':'Only narrative or interrogative material occurs here; no supported additional holder-position assertion.','edges':'No independent argumentative relation is asserted in this segment; comparisons of juxtaposed opinions remain editorial rather than fabricated source relations.'}.get(layer,'No additional source-supported record for this layer.'))
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if rs else 'none_found_after_pass',record_ids=[r['id'] for r in rs],rationale=rationale))
  omissions.append(dict(ref=ref,layer=layer,record_ids=[r['id'] for r in rs],source_based_reread=rationale,zero_record=not bool(rs)))
p=dict(schema_version='2.0.0-production',tractate='Bava Batra',owner='independent_source_only',epoch=1,source_sha256=j['source']['sha256'],schema_sha256=j['common_documents'][1]['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/bb_capacity_reader_20261203',model_id=None),records=records,coverage=coverage,open_tails=[r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'])
assert len(coverage)==160

def validate(p):
 spec=importlib.util.spec_from_file_location('pinned_native_validator',j['native_validator']['path']);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 # Only schema location is redirected to the exact neutral-pinned common schema; validator code unchanged.
 mod.HERE=pathlib.Path(j['common_documents'][1]['path']).parent
 selected={byref[r]['id']:byref[r] for r in core+context}
 state=mod.validate_apply(mod.empty(),p,selected,{k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
 ids={r['id']:r for r in p['records']}
 for r in p['records']:
  if r['layer']=='attributions':assert r['content']['scope'] in ids
  if r['layer']=='positions': assert r['content']['claim_id'] in r['links']
 assert {(c['segment_id'],c['layer']) for c in p['coverage']}=={(byref[r]['id'],l) for r in core for l in j['required_layers']}
 return dict(native_validate_apply='PASS',json_schema='PASS',supplemental_scope_and_link_closure='PASS',core_segments=20,completed_core_cells=160,records=len(p['records']),records_by_layer={l:sum(r['layer']==l for r in records) for l in j['required_layers'][:-1]},open_tails=len(p['open_tails']),native_state_sha256=sha(mod.encoded(state)),validator_sha256=j['native_validator']['sha256'],schema_path_override='Exact neutral-pinned common schema directory; no validator code changes',submission=False)
if '--verify-only' in sys.argv:
 manifest=read(OUT/'FROZEN_MANIFEST.json')
 for name,h in manifest['artifacts'].items():assert sha((OUT/name).read_bytes())==h,name
 print(json.dumps(validate(read(OUT/'INITIAL_READING.json')),ensure_ascii=False));sys.exit()
validation=validate(p)
artifacts={}
artifacts['INITIAL_READING.json']=freeze('INITIAL_READING.json',p)
artifacts['SOURCE_CLAIM_INVENTORY.json']=freeze('SOURCE_CLAIM_INVENTORY.json',inventories)
artifacts['OMISSION_INVENTORY.json']=freeze('OMISSION_INVENTORY.json',omissions)
exposure=dict(actual_execution_start_utc='2026-12-03 19:29:16 UTC',agent='/root/bb_capacity_reader_20261203',producer_exposure=False,authorization_notice_sha256='e1cb3a3dfe4afb5c1c4c35a8bd48b3188e6fc3380601be165096c34e03c573c9',neutral_job_sha256=sha(JOB.read_bytes()),source_and_tool_inputs=j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']],fully_reviewed_core=core,fully_reviewed_context=['Bava Batra 11a:8','Bava Batra 11a:9','Bava Batra 14a:3','Bava Batra 14a:4'],incidental_display=['Bava Batra 11a:7','Bava Batra 11a:10','Bava Batra 12b (partly truncated)','Bava Batra 13a:1','Bava Batra 14a:5–15','Bava Batra 14b:1–12','Bava Batra 15a:1–17'],boundary='14a:3–4 resolves the margin question. 14a:5 begins a new Torah-scroll proportion discussion and is not claimed as fully reviewed context.',writes='This isolated output directory only',source_attribution='Wikisource Talmud Bavli via Sefaria Export; CC-BY-SA, numeric version not asserted',limitations=['Source-only independent AI reading, not human scholarly certification.','No producer comparison or production acceptance decision.','No additional core credit for context.','Anonymous alternatives and source parenthesis preserved; name expansions explicitly uncertain where applicable.'])
artifacts['EXPOSURE.json']=freeze('EXPOSURE.json',exposure)
artifacts['VALIDATION.json']=freeze('VALIDATION.json',validation)
artifacts['build_reading.py']=sha(pathlib.Path(__file__).read_bytes())
freeze('FROZEN_MANIFEST.json',dict(artifacts=artifacts,verify_only_command='python "'+str(OUT/'build_reading.py')+'" --verify-only',status='Frozen initial source-only reading; future corrections additive only'))
print(json.dumps(validation,ensure_ascii=False)); print(json.dumps(artifacts,indent=2))
