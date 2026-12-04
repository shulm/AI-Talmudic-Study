import json, hashlib, importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).parent
JOB=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261203_027/NEUTRAL_JOB.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode('utf-8')
def save(n,x):
 b=enc(x); p=OUT/n
 if p.exists(): assert p.read_bytes()==b, 'immutable conflict '+n
 else: p.write_bytes(b)
 return sha(b)
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB.read_bytes())=='60afe16dca685981309a8369b28faf576483270ceb3879f543318f4506c2bdde'
for x in [j['source'],j['original_source_schema'],j['native_validator']]+j['common_documents']: assert sha(Path(x['path']).read_bytes())==x['sha256'],x['path']
src=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig'))
rows=[]
for m in j['source_coordinate_manifest']:
 t=src['text'][m['source_index'][0]][m['source_index'][1]]
 assert sha(t.encode())==m['text_sha256']
 rows.append(dict(m,text=t))
segments={r['id']:r for r in rows}
save('PLAN.initial.json',dict(start_utc='2026-12-03 20:17:39 UTC',authorization='coordinator033 notice c87aa2f2c5db5c9566260657047e65b63aebaed72618cfe13e0bce448ec88d89; authority contents not read',core_refs=j['core_refs'],core_segments=20,core_cells=160,cohort=j['cohort'],blind=True,comparison_exposure=False,context_fully_reviewed=['Nedarim 65b:4'],context_incidental=[],context_credit=0,scope='source-only independent initial reading, no production or prior review access',source_sha256=j['source']['sha256'],source_attribution='Wikisource Talmud Bavli via Sefaria Export; CC-BY-SA; no numeric license version inferred',uncertainty='AI provisional; not human certification, practical halakha or ML admission'))
records=[]; claims={}; questions={}
def ev(i,quote=None):
 t=rows[i]['text']; a=0 if quote is None else t.index(quote); q=t if quote is None else quote
 return dict(segment_id=rows[i]['id'],start_char=a,end_char=a+len(q),quote=q)
def rec(i,layer,key,content,links=(),unc=(),quote=None,origin='source_paraphrase'):
 rid=f'nd71.{i+1:02}.{layer}.{key}'
 records.append(dict(id=rid,layer=layer,evidence=[ev(i,quote)],content=content,origin=origin,uncertainty=list(unc),links=list(links)))
 return rid
# Source-only omission inventory: each row is an independently read source segment.
notes=[
 'Mishnah: parental honor opening permitted by Rabbi Eliezer, prohibited by sages; preserve two opposed holders.',
 'Rabbi Tzadok proposes divine honor by analogy; אם כן אין נדרים has unresolved local voice attachment. Sages concede parental honor for vows directly between child and parents. Gemara gives Abaye/Rava interpretations, not an emended Mishnah.',
 'Rabbi Eliezer permits newly arising circumstances; sages prohibit. Personal-benefit vow, later scribe or impending marriage, and counterfactual regret are separate conditions; marriage expression is preserved without resolving exact social role.',
 'House-entry vow followed by conversion to synagogue; counterfactual ignorance; repeated Eliezer/sages disagreement retained as occurrence, not independent new general topic.',
 'Explicit question on אין נדרים; Abaye answers that vows would not be properly released. Continuation supplies Rava and challenge.',
 'Rava interprets אין נדרים as no consultation with sage; distinct from Abaye, not later halakhic decision.',
 'Anonymous cites sages concession; resolves Abaye case through prior audacity toward parents. Repeated quoted attribution is distinguished from new speech by Abaye.',
 'Anonymous challenges Rava from parental case, then answers that ordinary vows still require sage. Local reconciliation; no retraction of Rava asserted.',
 'Question on Eliezer rationale; Rav Hisda cites death of persecutors and treats death as nolad. Biblical evidence is reported argument, later challenged by sages reading.',
 'Question on sages rationale; anonymous challenge to literal death; Rabbi Yohanan transmits Rabbi Shimon ben Yohai identification of nitzim/nitzavim as Dathan and Abiram. Resh Lakish says impoverishment. No literal-death conclusion survives as uncontested.',
 'Rabbi Yehoshua ben Levi says childlessness counts as death. Baraita lists poverty, leprosy, blindness, childlessness with separate prooftexts; these are figurative comparisons, not legal death statuses.',
 'Baraita requires presence of person from whom benefit is forbidden for release. Anonymous asks source; Rav Nahman cites Midian command, interpreted as releasing where sworn. Vayoel/oath and Ezekiel alah support preserved without supplementing missing textual steps.',
 'Biblical Zedekiah rebellion quotation and question; narrative discovery of Nebuchadnezzar eating live hare; demand for secrecy oath and oath taken. Narrative claims must not be erased as nonhalakhic.',
 'Zedekiah distress, release, disclosure; Nebuchadnezzar hears mockery and summons court/Zedekiah; accusatory question and response reporting release. Response speaker not securely named by plural אמר להון then א"ל.',
 'Bracketed question asks possibility of release; court affirms. Presence question answered before him; king rebukes omission to tell Zedekiah. Lamentations narrative and Rabbi Yitzhak cushions explanation. No invented legal ruling by king.',
 'Rabbi Meir permits categories like nolad yet not nolad; sages disagree. Father bad then death/repentance; dangerous dog/snake then death/killing. Timing intentionally unresolved until two Gemara readings.',
 'Anonymous challenges death as nolad. Rav Huna treats vow as conditional on stated factor; Rabbi Yohanan interprets report as already dead/repented. Preserve mutually distinct temporal readings.',
 'Rabbi Abba objection cites ugly/black/short mistaken-description vow permitted because mistaken originally, not later changed. Anonymous distinguishes two teachings for Rav Huna; redundancy challenges Rabbi Yohanan; קשיא unresolved, not definitive refutation.',
 'Rabbi Meir allows opening with Torah prohibitions revenge, grudge, hatred, love and sustaining poor brother; requires counterfactual regret response. Each norm and poverty condition retained; no blanket automatic dissolution.',
 'Rav Huna bar Rav Katina challenges rabbis: not all poverty falls personally on him, he can contribute alongside public. Unnamed reply says one fallen need not first fall to charity collector. Speaker not promoted to named authority; local answer does not quantify universal personal liability.'
]
save('OMISSION_REREAD.initial.json',[dict(ref=r['ref'],observation=notes[i],reread_performed=True,source_omission_check='Checked all narrative, anonymous, quoted, conditional, interrogative and named clauses against source; record inventory remains AI provisional.',uncertainty=('Pronoun/scope attachment retained where source does not name speaker.' if i in [1,13,14,19] else 'No external commentary consulted; local interpretation only.')) for i,r in enumerate(rows)])
# Whole-discussion primary structures own each source character exactly once.
groups=[(0,3,'Mishnah parental honor and newly arising circumstances'),(4,7,'Gemara interpretations of no vows and parental exception'),(8,10,'New circumstances, death and figurative death'),(11,14,'Release in presence and Zedekiah narrative'),(15,17,'Like nolad: condition or original error'),(18,19,'Torah openings and personal support')]
structures={}
for a,b,title in groups:
 rid=rec(a,'structure','unit',dict(title=title,primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
 records[-1]['evidence']=[ev(i) for i in range(a,b+1)]
 for i in range(a,b+1): structures[i]=rid
def C(i,key,prop,holder='anonymous',conditions=(),mode='asserted',quote=None,unc=(),chain=(),role=None):
 u=rec(i,'utterances',key,dict(textual_voice=holder,discourse_role='claim or narrative report',composition='atomic'),[structures[i]],unc,quote)
 c=rec(i,'claims',key,dict(proposition=prop,conditions=list(conditions),scope=rows[i]['ref'],assertion_mode=mode),[u,structures[i]],unc,quote)
 ar=role or ('anonymous' if holder=='anonymous' else 'position_holder')
 rec(i,'attributions',key,dict(surface=holder,role=ar,candidates=[] if holder=='anonymous' else [holder],scope=c,transmission_chain=list(chain)),[u,c],unc,quote)
 if holder not in ['anonymous','anonymous narrator']:
  rec(i,'positions',key,dict(holder_candidates=[holder],claim_id=c,question_id=None,conditions=list(conditions),local_status=mode+' in local source; no practical-halakhic decision inferred'),[c],unc,quote)
 claims[(i,key)]=c
 return c
def Q(i,key,form,quote=None,conditions=(),status='partial',holder='anonymous',unc=()):
 u=rec(i,'utterances','q'+key,dict(textual_voice=holder,discourse_role='question or objection',composition='atomic'),[structures[i]],unc,quote)
 q=rec(i,'questions',key,dict(formulation=form,question_origin='explicit',conditions=list(conditions),answer_set_status=status),[u],unc,quote)
 rec(i,'attributions','q'+key,dict(surface=holder,role='anonymous' if holder=='anonymous' else 'speaker',candidates=[] if holder=='anonymous' else [holder],scope=q,transmission_chain=[]),[q,u],unc,quote)
 questions[(i,key)]=q; return q
C(0,'allow','One may open a vow through honor of father and mother.','רבי אליעזר',quote='רבי</strong></big> אליעזר אומר פותחין לאדם בכבוד אביו ואמו')
C(0,'forbid','Parental honor may not be used as opening.','חכמים',quote='וחכמים אוסרין',role='collective')
C(1,'divine','Instead of parental honor, let divine honor be used as opening.','רבי צדוק',mode='hypothetical',quote='אמר רבי צדוק עד שפותחין לו בכבוד אביו ואמו יפתחו לו בכבוד המקום')
C(1,'novows','If so, there are no vows.',conditions=['proposed honor-based opening'],quote='אם כן אין נדרים',unc=['Whether these words remain Rabbi Tzadok speech or an anonymous reply is not settled by local punctuation.'])
C(1,'concede','Sages concede opening through parental honor.','חכמים',conditions=['vow concerns person and their father/mother directly'],quote="מודים חכמים לר' אליעזר בדבר שבינו לבין אביו ואמו שפותחין לו בכבוד אביו ואמו",role='collective')
C(2,'allow','One may open through newly arising circumstances.','רבי אליעזר',quote='ועוד אמר רבי אליעזר פותחין בנולד')
C(2,'forbid','Newly arising circumstances may not be used as opening.','חכמים',quote='וחכמים אוסרין',role='collective')
C(2,'scribe','Example: prohibition of benefit from someone who becomes a scribe, with regret conditional on prior knowledge.',conditions=['benefit vow','later becomes סופר','would not have vowed if known'],mode='hypothetical',unc=['סופר retained without externally choosing scholar/scribe specialization.'])
C(2,'marry','Example: benefit vow and another person marrying off his son soon, with counterfactual regret.',conditions=['benefit vow','משיא את בנו בקרוב','would not have vowed if known'],mode='hypothetical')
C(3,'house','Example: entry prohibition on house later converted to synagogue and counterfactual regret.',conditions=['entry vow','house becomes synagogue','would not have vowed if known'],mode='hypothetical')
C(3,'allow','Rabbi Eliezer permits release in stated newly arising examples.','רבי אליעזר',conditions=['preceding examples and regret'],quote='רבי אליעזר מתיר')
C(3,'forbid','Sages prohibit release on these stated grounds.','חכמים',conditions=['preceding examples'],quote='וחכמים אוסרין',role='collective')
Q(4,'meaning','What does אין נדרים mean?',quote='מאי אין נדרים')
C(4,'abaye','Vows would not be properly released.','אביי',conditions=['if honor opening allowed generally'],quote='אמר אביי אם כן אין נדרים ניתרין יפה')
C(5,'rava','Vows would not be brought to a sage for consultation.','רבא',conditions=['if honor opening allowed generally'])
C(6,'cite','The sages concede parental-honor opening for a vow directly concerning parents.','חכמים',conditions=['between child and parents'],role='quoted_authority',quote='תנן ומודין חכמים לרבי אליעזר בדבר שבינו לבין אביו ואמו שפותחים לו בכבוד אביו ואמו')
C(6,'abayequoted','Abaye interpreted no vows as no proper release.','אביי',role='quoted_authority',quote='לאביי דאמר אם כן אין נדרים ניתרין')
C(6,'bold','The parental exception fits Abaye because this person has already acted audaciously.',conditions=['direct parental vow'],quote='הכא כיון דאיחצף ליה הא איחצף ליה',mode='reconciled')
Q(7,'rava','For Rava, why allow parental-honor opening here?',quote='אלא לרבא דאמר אם כן אין נדרים נשאלין לחכם הכא אמאי פותחין')
C(7,'answer','Because other vows still require a sage, this parental opening is also allowed.',conditions=['all ordinary vows require sage','direct parental case'],quote='אמרי כיון דכל נדרי לא סגיא להון דלאו חכם הכא נמי פותחין',mode='reconciled')
Q(8,'reason','What is Rabbi Eliezer rationale?',quote='מ"ט דרבי אליעזר')
C(8,'death','The verse says all the men have died.','רב חסדא',role='speaker',quote='אמר רב חסדא דאמר קרא (שמות ד, יט) כי מתו כל האנשים')
C(8,'nolad','Death is a newly arising circumstance.','רב חסדא',quote='והא מיתה דנולד הוא',unc=['Continuation is within Rav Hisda argument, not a separate explicitly renamed speaker.'])
C(8,'infer','This verse supports opening through newly arising circumstances.','רב חסדא',quote='מכאן שפותחין בנולד',unc=['Argument for Rabbi Eliezer, not undisputed conclusion.'])
Q(9,'reason','What is sages rationale?',quote='ורבנן מאי טעמייהו')
Q(9,'dead','Did those people actually die?',quote='הנהו מי מייתי')
C(9,'identity','Wherever nitzim and nitzavim are said, they refer to Dathan and Abiram.','רבי שמעון בן יוחי',chain=["ר' יוחנן","ר' שמעון בן יוחי"],quote="והא אמר ר' יוחנן משום ר' שמעון בן יוחי כל מקום שנאמר נצים ונצבים אינן אלא דתן ואבירם",role='quoted_authority')
rec(9,'attributions','transmitter',dict(surface="ר' יוחנן",role='transmitter',candidates=["ר' יוחנן"],scope=claims[(9,'identity')],transmission_chain=["ר' יוחנן","ר' שמעון בן יוחי"]),[claims[(9,'identity')]],quote="אמר ר' יוחנן משום ר' שמעון בן יוחי")
C(9,'poor','They had become impoverished.','ריש לקיש',quote='אלא אמר ר"ל שירדו מנכסיהן',unc=['Name expanded from ר"ל conventionally; source surface preserved in quotation.'])
C(10,'childless','Anyone without children is considered as dead.','רבי יהושע בן לוי',quote='אריב"ל כל אדם שאין לו בנים חשוב כמת',unc=['Abbreviation expansion conventional; no biological death claim.'])
C(10,'rachel','Rachel verse supports childlessness comparison.',quote='שנאמר (בראשית ל, א) הבה לי בנים ואם אין מתה אנכי')
for key,prop,q in [('poor','A poor person is counted as dead; proof is כי מתו כל האנשים.','עני דכתיב כי מתו כל האנשים'),('leper','A leper is counted as dead; proof is אל נא תהי כמת.','מצורע דכתיב (במדבר יב, יב) אל נא תהי כמת'),('blind','A blind person is counted as dead; proof is במחשכים הושיבני כמתי עולם.','וסומא דכתיב (איכה ג, ו) במחשכים הושיבני כמתי עולם'),('child','A childless person is counted as dead; proof is הבה לי בנים ואם אין מתה אנכי.','ומי שאין לו בנים דכתיב הבה לי בנים ואם אין מתה אנכי')]: C(10,key,prop,'anonymous baraita',quote=q,role='anonymous')
C(10,'four','A baraita enumerates four counted as dead: poor, leper, blind, childless.','anonymous baraita',quote='ותניא ארבעה חשובין כמת עני ומצורע וסומא ומי שאין לו בנים',role='anonymous')
C(11,'presence','A vow prohibiting benefit from another is released only in that person presence.','anonymous baraita',conditions=['benefit prohibited from another'],quote='תניא המודר הנאה מחבירו אין מתירין לו אלא בפניו',role='anonymous')
Q(11,'source','From where is this rule derived?',quote='מנה"מ')
C(11,'midian','God commanded Moses in Midian to return to Egypt because his pursuers had died.','רב נחמן',quote="אמר רב נחמן דכתיב (שמות ד, יט) ויאמר ה' אל משה במדין לך שוב מצרים כי מתו כל האנשים",role='speaker')
C(11,'release','The command is interpreted: you vowed in Midian, go release your vow in Midian.','רב נחמן',quote='אמר לו במדין נדרת לך והתר נדרך במדין',unc=['God-to-Moses speech is interpretive reported speech in Rav Nahman exposition.'])
C(11,'oath','The vayoel citation and alah citation are used to establish an oath.','רב נחמן',quote='דכתיב (שמות ב, כא) ויואל משה אין אלה אלא שבועה דכתיב (יחזקאל יז, יג) ויבא אתו באלה',unc=['No missing lexical link supplied from another edition.'])
C(12,'verse','Zedekiah rebelled against Nebuchadnezzar, who had sworn him by God.','anonymous narrator',quote='(דברי הימים ב לו, יג) וגם במלך נבוכד נצר מרד אשר השביעו באלהים (חיים)',role='anonymous')
Q(12,'rebellion','What was his rebellion?',quote='מאי מרדותיה')
C(12,'hare','Zedekiah found Nebuchadnezzar eating a live hare.','anonymous narrator',quote='אשכחיה צדקיה לנבוכד נצר דהוה קאכיל ארנבא חיה',role='anonymous')
C(12,'secrecy','Nebuchadnezzar demanded an oath not to disclose the matter.','נבוכד נצר',quote='א"ל אישתבע לי דלא מגלית עילוי ולא תיפוק מילתא',role='speaker')
C(12,'swore','Zedekiah took the oath.','anonymous narrator',quote='אישתבע',role='anonymous',unc=['Evidence first occurrence substring is within demand; corrected by explicit occurrence selection below.'])
for r in records:
 if r['id'].startswith('nd71.13.') and r['id'].endswith('.swore'):
  t=rows[12]['text']; a=t.rindex('אישתבע'); r['evidence']=[dict(segment_id=rows[12]['id'],start_char=a,end_char=a+6,quote='אישתבע')]; r['uncertainty']=[]
C(13,'distress','Zedekiah later experienced bodily distress.','anonymous narrator',quote='לסוף הוה קא מצטער צדקיהו בגופיה',role='anonymous')
C(13,'release','Zedekiah sought release from his oath.','anonymous narrator',quote='איתשיל אשבועתיה',role='anonymous')
C(13,'disclose','Zedekiah disclosed the matter.','anonymous narrator',quote='ואמר',role='anonymous')
C(13,'hear','Nebuchadnezzar heard he was being mocked.','anonymous narrator',quote='שמע נבוכד נצר דקא מבזין ליה',role='anonymous')
C(13,'summon','Nebuchadnezzar summoned Sanhedrin and Zedekiah.','anonymous narrator',quote='שלח ואייתי סנהדרין וצדקיהו',role='anonymous')
Q(13,'oath','Have you seen Zedekiah conduct; did he not swear by Heaven not to reveal?',quote='אמר להון חזיתון מאי קא עביד צדקיהו לאו הכי אישתבע בשמא דשמיא דלא מגלינא',holder='נבוכד נצר')
C(13,'answer','The response reports seeking release from the oath.',quote='א"ל איתשלי אשבועתא',unc=['Respondent unnamed here; do not assign irrevocably to court or Zedekiah.'])
Q(14,'release','Can an oath be released?',quote='[א"ל מתשלין אשבועתא]',holder='נבוכד נצר',unc=['Question is bracketed in pinned edition.'])
C(14,'yes','The court answers yes, an oath may be released.','סנהדרין',quote='אמרי ליה אין',role='collective')
Q(14,'presence','In his presence or even outside his presence?',quote='אמר להו בפניו או אפילו שלא בפניו',holder='נבוכד נצר')
C(14,'presence','The court answers: in his presence.','סנהדרין',quote='אמרי ליה בפניו',role='collective')
Q(14,'rebuke','What did you do, and why did you not tell Zedekiah?',quote='אמר להון ואתון מאי עבדיתון מאי טעמא לא אמריתון לצדקיהו',holder='נבוכד נצר',status='none')
C(14,'elders','The narrative applies Lamentations elders sitting silently on earth.','anonymous narrator',quote='מיד (איכה ב, י) ישבו לארץ ידמו זקני בת ציון',role='anonymous')
C(14,'cushions','Cushions were pulled out from beneath them.','רבי יצחק',quote='אמר רבי יצחק ששמטו כרים מתחתיהם')
C(15,'category','Some circumstances resemble nolad but are not nolad.','רבי מאיר',quote='רבי מאיר אומר יש דברים שהן כנולד ואינן כנולד')
C(15,'disagree','Sages do not agree with Rabbi Meir.','חכמים',quote='ואין חכמים מודים לו',role='collective')
C(15,'fatherdeath','Marriage vow because father is bad: report that father died is an example.','רבי מאיר',conditions=['vow against marrying named woman because her father is bad','reported death'],mode='hypothetical')
C(15,'repent','Marriage vow because father is bad: report that father repented is an example.','רבי מאיר',conditions=['same marriage vow','reported repentance'],mode='hypothetical')
C(15,'dog','House-entry vow because dangerous dog is inside: dog death is an example.','רבי מאיר',conditions=['entry vow because dog is bad','reported dog death'],mode='hypothetical')
C(15,'snake','House-entry vow because snake is inside: snake killing is an example.','רבי מאיר',conditions=['entry vow because snake inside','reported snake killed'],mode='hypothetical')
Q(16,'death','Death is nolad: how can this example qualify?',quote='מת נולד הוא')
C(16,'huna','The vow is treated as dependent on the stated circumstance.','רב הונא',quote='א"ר הונא נעשה כתולה נדרו בדבר',conditions=['vow gives reason such as dangerous animal'])
C(16,'yohanan','They report that death or repentance had already occurred.','רבי יוחנן',quote="ור' יוחנן אמר כבר מת וכבר עשה תשובה קאמרי ליה",conditions=['fact already true when vow made'],unc=['Timing interpretation becomes subject of unresolved objection in 65b:1.'])
C(17,'mistake','Vow against woman described ugly though actually beautiful is permitted because mistaken.','anonymous quoted teaching',conditions=['original mistaken description, not later beautification'],role='anonymous')
C(17,'color','Vow against woman described black though actually white is permitted because mistaken.','anonymous quoted teaching',conditions=['original mistaken description, not later change'],role='anonymous')
C(17,'height','Vow against woman described short though actually tall is permitted because mistaken.','anonymous quoted teaching',conditions=['original mistaken description, not later growth'],role='anonymous')
Q(17,'objection','Why teach mistaken vows twice under Rabbi Yohanan interpretation?',quote="אלא לר' יוחנן דאמר כבר מת וכבר עשה תשובה למה לי למתני תרי זימני נדר טעות",holder='anonymous',status='none',unc=['Whole objection introduced by Rabbi Abba; anonymous formulation may continue his objection.'])
rec(17,'attributions','abba',dict(surface='רבי אבא',role='speaker',candidates=['רבי אבא'],scope=questions[(17,'objection')],transmission_chain=[]),[questions[(17,'objection')]],quote='מתיב רבי אבא')
C(17,'hunaok','For Rav Huna the two teachings differ: conditional vow and mistaken vow.',quote='בשלמא לרב הונא דאמר נעשה כתולה נדרו בדבר תנא תולה נדרו בדבר ותנא נדר טעות',mode='reconciled')
C(17,'difficulty','Difficulty remains against Rabbi Yohanan interpretation.',quote='קשיא',mode='unresolved')
C(18,'opening','Torah-written norms can be used as opening for a vow.','רבי מאיר',quote='ועוד אמר ר"מ פותחין לו מן הכתוב שבתורה')
for key,prop,q in [('revenge','The proposed opening asks whether he knew he violated not taking revenge.','לא תקום'),('grudge','The opening invokes not bearing a grudge.','לא תטור'),('hatred','The opening invokes not hating a brother in the heart.','לא תשנא את אחיך בלבבך'),('love','The opening invokes loving one neighbor as oneself.','ואהבת לרעך כמוך'),('support','The opening invokes sustaining one brother where he is poor and the vow prevents support.','וחי אחיך עמך שהוא עני ואין אתה יכול לפרנסו')]: C(18,key,prop,'רבי מאיר',conditions=['counterfactual opening presented to vower'],quote=q)
C(18,'permit','The vow is permitted when he says he would not have vowed had he known.','רבי מאיר',conditions=['he answers counterfactually that he would not have vowed'],quote='אמר אילו הייתי יודע שהוא כן לא הייתי נודר הרי זה מותר')
Q(19,'support','Could he respond that supporting every impoverished person is not entirely his burden?',quote='נימא כל דמעני לאו עלי נפיל',holder='רב הונא בר רב קטינא')
C(19,'share','The vower could say he will contribute his share together with the public.','רב הונא בר רב קטינא',quote='מאי דמטי לי לפרנסו בהדי כ"ע מפרנסנא ליה',mode='hypothetical',conditions=['proposed objection to support opening'])
C(19,'answer','The reply says one who falls does not fall into the charity collector hands first.',quote='א"ל אני אומר כל הנופל אינו נופל לידי גבאי תחלה',unc=['Reply speaker unnamed; relation to personal support is local answer, not quantified universal duty.'])
# Explicit local argument graph. All endpoints belong to this independent reading.
def E(i,key,a,b,rel,explicit='source_explicit'):
 return rec(i,'edges',key,dict(source_id=a,target_id=b,relation=rel,explicitness=explicit),[a,b],origin='source_paraphrase' if explicit=='source_explicit' else 'editorial_inference')
def c(i,k): return claims[(i,k)]
def q(i,k): return questions[(i,k)]
for i,k,a,b,r in [
 (0,'dispute',c(0,'forbid'),c(0,'allow'),'objection'),(1,'analogy',c(1,'divine'),c(0,'allow'),'analogy'),(1,'qualify',c(1,'concede'),c(0,'forbid'),'qualification'),(2,'dispute',c(2,'forbid'),c(2,'allow'),'objection'),(3,'repeat',c(3,'allow'),c(2,'allow'),'support'),(3,'dispute',c(3,'forbid'),c(3,'allow'),'objection'),
 (4,'abaye',c(4,'abaye'),q(4,'meaning'),'answer'),(5,'rava',c(5,'rava'),q(4,'meaning'),'answer'),(6,'explain',c(6,'bold'),c(4,'abaye'),'support'),(7,'challenge',q(7,'rava'),c(5,'rava'),'objection'),(7,'answer',c(7,'answer'),q(7,'rava'),'answer'),
 (8,'answer',c(8,'infer'),q(8,'reason'),'answer'),(8,'proof',c(8,'death'),c(8,'infer'),'support'),(8,'category',c(8,'nolad'),c(8,'infer'),'support'),(9,'challenge',q(9,'dead'),c(8,'death'),'objection'),(9,'identity',c(9,'identity'),q(9,'dead'),'support'),(9,'poor',c(9,'poor'),q(9,'reason'),'answer'),(9,'correct',c(9,'poor'),c(8,'death'),'correction'),(10,'poverty',c(10,'poor'),c(9,'poor'),'support'),(10,'rachel',c(10,'rachel'),c(10,'childless'),'support'),
 (11,'answer',c(11,'release'),q(11,'source'),'answer'),(11,'proof',c(11,'midian'),c(11,'release'),'support'),(11,'oath',c(11,'oath'),c(11,'release'),'support'),(12,'story',c(12,'hare'),q(12,'rebellion'),'answer'),(13,'answer',c(13,'answer'),q(13,'oath'),'answer'),(14,'yes',c(14,'yes'),q(14,'release'),'answer'),(14,'presence',c(14,'presence'),q(14,'presence'),'answer'),(14,'rule',c(14,'presence'),c(11,'presence'),'support'),(14,'interpret',c(14,'cushions'),c(14,'elders'),'qualification'),
 (15,'disagree',c(15,'disagree'),c(15,'category'),'objection'),(16,'huna',c(16,'huna'),q(16,'death'),'answer'),(16,'yohanan',c(16,'yohanan'),q(16,'death'),'answer'),(17,'challenge',q(17,'objection'),c(16,'yohanan'),'objection'),(17,'hunaok',c(17,'hunaok'),c(16,'huna'),'distinction'),(17,'unresolved',c(17,'difficulty'),q(17,'objection'),'unresolved_outcome'),(18,'condition',c(18,'permit'),c(18,'opening'),'qualification'),(19,'challenge',q(19,'support'),c(18,'support'),'objection'),(19,'share',c(19,'share'),q(19,'support'),'support'),(19,'answer',c(19,'answer'),q(19,'support'),'answer')]: E(i,k,a,b,r)
# Full 160-cell matrix with source-based explanations, including true zero-question cells.
coverage=[]
for i,row in enumerate(rows):
 for layer in j['required_layers']:
  ids=[r['id'] for r in records if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==row['id'] for e in r['evidence'])]
  rationale=notes[i]+' '+({'structure':'Primary ownership covers exact original text including markup; multi-segment local unit.', 'utterances':'Read named speech, anonymous discourse and narrative; no speaker inferred merely from nearby name.', 'claims':'Read factual, narrative and conditional propositions, including quoted or challenged assertions.', 'attributions':'Checked holder versus transmitter and anonymous voices; scope points to local claim/question.', 'questions':'Explicit interrogative/objection pass; zero means no explicit question found in this segment, not absence of an underlying topic.', 'positions':'Only source-attributed local positions/reporters represented; anonymous narrative is not silently assigned a scholar.', 'edges':'Checked answer, proof, objection, qualification and outcome relations; no relation inferred merely from adjacency.', 'reconciliation':'Source omission reread includes anonymous and narrative material, conditions, repeated occurrences, questions and unresolved outcomes; uncertainty remains explicit.'}[layer])
  coverage.append(dict(segment_id=row['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
p=dict(schema_version='2.0.0-production',tractate='Nedarim',owner='neutral-source-only-nd071',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/nd071_source_reader',model_id=None),records=records,coverage=coverage,open_tails=[])
save('READING.initial.json',p)
save('SOURCE_SCOPE.initial.json',dict(core=rows,context=[dict(ref='Nedarim 65b:4',text=src['text'][129][3],status='fully reviewed: new Mishnah begins; no credit')]))
save('FREEZE.initial.json',dict(files={n:sha((OUT/n).read_bytes()) for n in ['PLAN.initial.json','OMISSION_REREAD.initial.json','READING.initial.json','SOURCE_SCOPE.initial.json','build_reading.py']},comparison_exposure=False,limits=['No producer comparison or admission','No external commentary','Question attribution and narrative pronouns uncertain where documented','Evidence sometimes uses full segment for atomic paraphrase; no claim of minimal spans']))
print(json.dumps(dict(frozen=True,records=len(records),coverage=len(coverage),hash=sha((OUT/'READING.initial.json').read_bytes()))))
