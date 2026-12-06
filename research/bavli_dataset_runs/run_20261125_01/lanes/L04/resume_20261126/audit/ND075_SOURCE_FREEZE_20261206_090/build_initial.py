import json,hashlib,datetime,sys,importlib.util
from pathlib import Path
OUT=Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20c_20261206')
JP=Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(name,x):
 b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();(OUT/name).open('xb').write(b);return sha(b)
j=read(JP)
assert sha(JP.read_bytes())=='24af75b6ce71ff0c5fa24507040899b0eff14b89427b195f0a81598735fc1735'
for item in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]:assert sha(Path(item['path']).read_bytes())==item['sha256']
src=read(j['source']['path']);rows={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  ref=f'{i//2+1}{"a" if i%2==0 else "b"}:{k+1}';sid='seg_'+sha('|'.join(['Nedarim',src['versionTitle'],str(i),str(k)]).encode())[:20]
  rows[ref]=dict(id=sid,ref='Nedarim '+ref,source_index=[i,k],text=t,text_sha256=sha(t.encode()))
for m in j['source_coordinate_manifest']:
 r=rows[m['ref'].split()[1]]
 for k in ['id','ref','source_index','text_sha256']:assert r[k]==m[k]
R=[];aliases={}
def ev(ref,quote=None):
 r=rows[ref];t=r['text'];quote=t if quote is None else quote;a=t.index(quote)
 return dict(segment_id=r['id'],start_char=a,end_char=a+len(quote),quote=quote)
def rec(a,layer,e,c,links=[],unc=[],origin='source_paraphrase'):
 rid='ind77.'+a;assert rid not in aliases.values();aliases[a]=rid
 R.append(dict(id=rid,layer=layer,evidence=e,content=c,origin=origin,uncertainty=unc,links=links));return rid
def unit(a,ref,q,speaker,prop=None,question=None,mode='asserted',conds=[],status=None,role='statement',unc=[],position=True,attr_role=None):
 e=[ev(ref,q)];u=rec(a+'.u','utterances',e,dict(textual_voice=speaker,discourse_role=role,composition='atomic'),unc=unc,origin='literal')
 rec(a+'.a','attributions',e,dict(surface=speaker,role=attr_role or ('anonymous' if speaker.startswith('Anonymous') else 'speaker'),candidates=[] if speaker.startswith('Anonymous') else [speaker],scope=u,transmission_chain=[]),links=[u],unc=unc)
 qi=None
 if question:qi=rec(a+'.q','questions',e,dict(formulation=question,question_origin='explicit',conditions=conds,answer_set_status='partial'),links=[u],unc=unc)
 if prop:
  c=rec(a+'.c','claims',e,dict(proposition=prop,conditions=conds,scope=ref,assertion_mode=mode),links=[u],unc=unc)
  if position:rec(a+'.p','positions',e,dict(holder_candidates=[] if speaker.startswith('Anonymous') else [speaker],claim_id=c,question_id=qi,conditions=conds,local_status=status or mode),links=[c]+([qi] if qi else []),unc=unc)
def edge(a,ref,q,s,t,relation,explicit='source_explicit',unc=[]):
 rec(a,'edges',[ev(ref,q)],dict(source_id=aliases[s],target_id=aliases[t],relation=relation,explicitness=explicit),links=[aliases[s],aliases[t]],unc=unc)
groups=[('meal',['66b:2','66b:3'],'Responses to tasting condition'),('spit',['66b:4'],'Spitting on Rabban Shimon ben Gamliel clothing'),('blemish',['66b:5','66b:6'],'Fitting name and fine feature'),('dialect',['66b:7','66b:8'],'Dialect misunderstandings and Bava ben Buta blessing'),('colophon',['66b:9'],'Chapter closing formula'),('mishnah',['66b:10','67a:1'],'Joint annulment by father and betrothed husband'),('either',['67a:2'],'Exclusion of either-alone reading'),('confirmation',['67a:3','67a:4'],'Confirmation later released'),('derivation',['67a:5','67a:6','67b:1','67b:2','67b:3','67b:4','67b:5','67b:6','67b:7','67b:8','68a:1','68a:2'],'Joint annulment derivation and verse allocation')]
for a,refs,title in groups:rec('s.'+a,'structure',[ev(r) for r in refs],dict(title=title,primary=True,boundary='closed',legacy_ids=[]))
unit('taste.vow','66b:2','ההוא דאמר לה לדביתהו קונם שאי את נהנית לי עד שתטעימי תבשילך לרבי יהודה ולר"ש','Anonymous husband','He forbids her benefit until she has Rabbi Yehuda and R. Shimon taste her cooking.',conds=['Until the stated tasting condition.'],role='reported conditional vow',position=False)
unit('taste.act','66b:2','ר\' יהודה טעים','Anonymous narrator','Rabbi Yehuda tasted.',role='narrative',position=False)
unit('taste.reason','66b:2','ק"ו ומה לעשות שלום בין איש לאשתו אמרה תורה  שמי שנכתב בקדושה ימחה על המים המאררים בספק ואני על אחת כמה וכמה','ר\' יהודה','If Torah permits erasure of the sacred Name for marital peace in the uncertain sotah case, all the more should I act here.',conds=['Marital peace.','Comparison to erasure of Name in uncertain sotah case.'],role='a fortiori justification')
unit('refuse.act','66b:3','ר"ש לא טעים','Anonymous narrator','R. Shimon did not taste.',role='narrative',position=False)
unit('refuse.stance','66b:3','ימותו כל בני אלמנה ואל יזוז שמעון ממקומו','ר"ש','Shimon declares that even all the widow’s sons dying will not move him from his place.',role='emphatic refusal',unc=['Rhetorical severity is not a general legal ruling.'])
unit('refuse.reason','66b:3','ועוד  כי היכי דלא לתרגלי למינדר','ר"ש','A further reason is to prevent habituation to vows.',role='additional justification')
edge('e.taste','66b:2','ואני על אחת כמה וכמה','taste.reason.c','taste.act.c','support')
edge('e.refuse','66b:3','כי היכי דלא לתרגלי למינדר','refuse.reason.c','refuse.act.c','support')
edge('e.differentresponses','66b:3','ר"ש לא טעים','refuse.act.c','taste.act.c','distinction','editorial_reconstruction',unc=['Contrast in conduct; no universal formal dispute inferred.'])
unit('spit.vow','66b:4','ההוא דאמר לדביתהו קונם שאי את נהנית לי עד שתרוקי בו ברשב"ג','Anonymous husband','He conditions her benefit on spitting at Rabban Shimon ben Gamliel.',conds=['Until she spits at him.'],role='reported vow',position=False)
unit('spit.act','66b:4','אתת ורקק אלבושיה','Anonymous narrator','She spat on his clothing.',role='narrative',position=False)
unit('spit.challenge','66b:4','א"ל רב אחא מדפתי לרבינא  והא האי לזילותא קא מיכוין','רב אחא מדפתי',prop='The husband intended humiliation.',question='Does spitting on clothing meet his intention to humiliate?',mode='challenged',role='objection addressed to Ravina')
unit('spit.answer','66b:4','א"ל  מירק על מני דרשב"ג זילותא רבתא היא','רבינא','Spitting on his clothing is great humiliation.',role='answer',unc=['Speaker determined by preceding address to Ravina.'])
edge('e.spit.answer','66b:4','מירק על מני דרשב"ג זילותא רבתא היא','spit.answer.c','spit.challenge.q','answer')
unit('blemish.vow','66b:5','ההוא דאמר לה לדביתהו קונם שאי את נהנית לי עד שתראי מום יפה שביך לר\' ישמעאל בר\' יוסי','Anonymous husband','He forbids her benefit until she shows Rabbi Yishmael son of Rabbi Yose a fine feature.',conds=['Until showing מום יפה to the named sage.'],role='reported vow',position=False,unc=['Fine feature translates the source expression מום יפה interpretively.'])
pairs=[('head','שמא ראשה נאה','סגלגל','Is her head beautiful?','Her head is round.'),('hair','שמא שערה נאה','דומה לאניצי פשתן','Is her hair beautiful?','Her hair resembles flax bundles.'),('eyes','שמא עיניה נאות','טרוטות הן','Are her eyes beautiful?','Her eyes are טרוטות.'),('ears','שמא אזניה נאות','כפולות הן','Are her ears beautiful?','Her ears are doubled.'),('nose','שמא חוטמה נאה','בלום הוא','Is her nose beautiful?','Her nose is בלום.'),('lips','שמא שפתותיה נאות','עבות הן','Are her lips beautiful?','Her lips are thick.'),('neck','שמא צוארה נאה','שקוט הוא','Is her neck beautiful?','Her neck is שקוט.'),('belly','שמא כריסה נאה','צבה הוא','Is her belly beautiful?','Her belly is swollen.'),('feet','שמא רגליה נאות','רחבות כשל אווזא','Are her feet beautiful?','Her feet are broad like a goose’s.'),('name','שמא שמה נאה','לכלוכית שמה','Is her name beautiful?','Her name is Likhlukhit.')]
for a,q,ans,form,prop in pairs:
 unit('beauty.'+a,'66b:6',q,'ר\' ישמעאל בר\' יוסי',question=form,role='question',position=False,unc=['Speaker inherited from 66b:5 and אמר להם; respondents unnamed.'])
 unit('reply.'+a,'66b:6',ans,'Anonymous respondents',prop,role='answer',position=False)
 edge('e.beauty.'+a,'66b:6',ans,'reply.'+a+'.c','beauty.'+a+'.q','answer')
unit('beauty.fit','66b:6','יפה קורין אותה לכלוכית שהיא מלוכלכת במומין','ר\' ישמעאל בר\' יוסי','She is fittingly named Likhlukhit because she is sullied with blemishes.',role='resolution')
unit('beauty.release','66b:6','ושרייה','Anonymous narrator','He permitted her.',role='narrative resolution',position=False,unc=['The terse permission does not specify a general vow-release mechanism.'])
edge('e.beauty.release','66b:6','יפה קורין אותה לכלוכית שהיא מלוכלכת במומין ושרייה','beauty.fit.c','beauty.release.c','support')
unit('dialect.setup','66b:7','ההוא בר בבל דסליק לארעא דישראל נסיב איתתא','Anonymous narrator','A Babylonian man went to the Land of Israel and married.',role='narrative',position=False)
unit('dialect.two','66b:7','אמר לה  בשילי לי תרי טלפי','Anonymous husband','He asks her to cook two טלפי.',role='instruction',position=False,unc=['Dialect term retained without importing an ingredient gloss.'])
unit('dialect.cooktwo','66b:7','בשילה ליה תרי טלפי','Anonymous narrator','She cooked two טלפי.',role='narrative',position=False)
unit('dialect.anger','66b:7','רתח עלה','Anonymous narrator','He became angry with her.',role='narrative',position=False)
unit('dialect.measure','66b:7','למחר אמר לה  בשילי לי גריוא','Anonymous husband','Next day he asks for a גריוא measure to be cooked.',role='instruction',position=False)
unit('dialect.cookmeasure','66b:7','בשילה ליה גריוא','Anonymous narrator','She cooked a גריוא measure.',role='narrative',position=False)
unit('dialect.request','66b:7','אמר לה  זילי אייתי לי תרי בוציני','Anonymous husband','He asks for two בוציני.',role='instruction',position=False,unc=['Husband’s intended object is not spelled out in this source.'])
unit('dialect.lamps','66b:7','אזלת ואייתי ליה תרי שרגי','Anonymous narrator','She brought two lamps.',role='narrative',position=False)
unit('dialect.break','66b:8','אמר לה  זילי תברי יתהון על רישא דבבא','Anonymous husband','He tells her to break them on רישא דבבא.',role='instruction',position=False,unc=['His intended referent is not assumed to be Bava ben Buta.'])
unit('dialect.judge','66b:8','הוה יתיב בבא בן בוטא אבבא וקא דאין דינא','Anonymous narrator','Bava ben Buta sat at the entrance judging.',role='narrative',position=False)
unit('dialect.strike','66b:8','אזלת ותברת יתהון על רישיה','Anonymous narrator','She broke them on his head.',role='narrative',position=False)
unit('dialect.why','66b:8','אמר לה  מה הדין דעבדת','בבא בן בוטא',question='What is this that you have done?',role='question',position=False)
unit('dialect.explain','66b:8','אמרה ליה  כך ציוני בעלי','Anonymous wife','This is what my husband commanded me.',role='answer',position=False)
unit('dialect.obey','66b:8','אמר  את עשית רצון בעליך','בבא בן בוטא','You have done your husband’s will.',role='response',position=False)
unit('dialect.bless','66b:8','המקום יוציא ממך שני בנים כבבא בן בוטא','בבא בן בוטא','May God bring forth two sons like Bava ben Buta from you.',role='blessing',position=False)
edge('e.dialect.answer','66b:8','כך ציוני בעלי','dialect.explain.c','dialect.why.q','answer')
edge('e.dialect.bless','66b:8','את עשית רצון בעליך המקום יוציא ממך שני בנים כבבא בן בוטא','dialect.bless.u','dialect.obey.c','local_resolution','editorial_reconstruction')
unit('colophon','66b:9','הדרן עלך רבי אליעזר','Anonymous chapter formula',role='chapter colophon',position=False)
unit('joint','66b:10','נערה</strong></big> המאורסה אביה ובעלה מפירין נדריה','Anonymous Mishnah','A betrothed maiden’s father and husband annul her vows jointly.',conds=['נערה המאורסה'],role='Mishnah rule')
unit('fatheronly','67a:1','הפר האב ולא הפר הבעל','Anonymous Mishnah','Father’s annulment alone does not annul.',conds=['Father annulled; husband did not.'],role='Mishnah case',unc=['Shared predicate אינו מופר follows both cases.'])
unit('husbandonly','67a:1','הפר הבעל ולא הפר האב אינו מופר','Anonymous Mishnah','Husband’s annulment alone does not annul.',conds=['Husband annulled; father did not.'],role='Mishnah case')
unit('confirmed','67a:1','ואין צריך לומר שקיים אחד מהן','Anonymous Mishnah','Certainly not annulled if one confirmed.',conds=['One of the two confirmed.'],role='Mishnah case')
unit('redundant','67a:2','היינו רישא אביה ובעלה מפירין נדריה','Anonymous Gemara',question='Is this not already taught by father and husband annul?',role='redundancy question')
unit('either','67a:2','מהו דתימא  או אביה או בעלה קתני','Anonymous Gemara','One might read either father or husband as sufficient.',mode='rejected',status='Rejected מהו דתימא reading; not a maintained opinion.',role='rejected hypothesis')
unit('either.exclude','67a:2','קמ"ל','Anonymous Gemara','The additional clause excludes either-alone annulment.',role='answer',unc=['Meaning supplied by preceding sentence.'])
edge('e.either.answer','67a:2','קמ"ל','either.exclude.c','redundant.q','answer')
edge('e.either.reject','67a:2','קמ"ל','either.exclude.c','either.c','objection')
unit('confirmation.why','67a:3','ואין צריך לומר שקיים אחד מהן למה לי למיתנא','Anonymous Gemara',question='Why teach the case where one confirmed?',role='redundancy question')
unit('confirmation.reason','67a:3','השתא יש לומר הפר זה בלא זה ולא כלום קיים אחד מהן למה לי','Anonymous Gemara','If one-sided annulment does nothing, confirmation case appears unnecessary.',mode='challenged',question='Given ineffective one-sided annulment, why state confirmation?',role='objection')
unit('confirmation.needed','67a:3','צריכא למיתני','Anonymous Gemara','The clause needs teaching.',role='answer opening')
unit('confirmation.case','67a:4','כי איצטריך ליה כגון דהפר אחד מהן וקיים אחד וחזר המקיים ונשאל על הקמתו','Anonymous Gemara','The case is one annulled, the other confirmed, and the confirmer subsequently sought release.',conds=['One annulled.','Other confirmed.','Confirmer subsequently obtained release of confirmation.'],role='case distinction',unc=['נשאל read in its explanatory context; procedural details not provided.'])
unit('confirmation.hyp','67a:4','מהו דתימא  מאי דאוקי הא עקריה','Anonymous Gemara','One might think the uprooted confirmation allows the previous annulment to combine with the other.',mode='rejected',status='Rejected hypothetical inference.',conds=['Release of intervening confirmation.'],role='rejected hypothesis')
unit('confirmation.joint','67a:4','קמ"ל דמפירין שניהם בבת אחת','Anonymous Gemara','Both must annul בבת אחת in this setting.',conds=['Prior annulment, other’s confirmation, release of confirmation.'],role='resolution',unc=['No universal literal clock-simultaneity rule inferred.'])
edge('e.confirm.need','67a:4','כי איצטריך ליה כגון דהפר אחד מהן וקיים אחד וחזר המקיים ונשאל על הקמתו','confirmation.case.c','confirmation.why.q','answer')
edge('e.confirm.reject','67a:4','קמ"ל דמפירין שניהם בבת אחת','confirmation.joint.c','confirmation.hyp.c','objection')
unit('derive.q','67a:5','ונערה המאורסה אביה ובעלה מפירין נדריה מנלן','Anonymous Gemara',question='From where is joint annulment for a betrothed maiden derived?',conds=['נערה המאורסה'],role='source question')
unit('derive.rabbah','67a:5','אמר רבה  אמר קרא (במדבר ל, ז) ואם היו תהיה לאיש ונדריה עליה מכאן לנערה המאורסה שאביה ובעלה מפירין נדריה','רבה','Numbers 30:7 ואם היו תהיה לאיש ונדריה עליה establishes joint annulment.',conds=['נערה המאורסה'],role='scriptural derivation',unc=['Source reads רבה here and רבא at 68a:2; no harmonization imposed.'])
unit('derive.married','67a:5','אימא האי קרא בנשואה כתיב','Anonymous Gemara','Perhaps the verse concerns a married woman.',question='Could this verse concern a married woman?',mode='challenged',status='Alternative challenged in continuation.',role='objection')
unit('derive.other','67a:6','אי משום נשואה קרא אחרינא כתיב (במדבר ל, יא) ואם בית אישה נדרה','Anonymous Gemara','Numbers 30:11 ואם בית אישה נדרה already concerns the married woman.',role='answer')
unit('derive.both','67a:6','אימא תרוייהו בנשואה','Anonymous Gemara','Perhaps both verses concern marriage.',question='Could both verses concern marriage?',mode='challenged',role='renewed objection')
unit('derive.two','67a:6','וכי תימא  תרי קראי בנשואה למה לי','Anonymous Gemara',question='Why would two marriage verses be needed?',role='anticipated objection')
unit('derive.prior','67a:6','למימר שאין הבעל מיפר בקודמין','Anonymous Gemara','The second verse could exclude husband’s annulment of preceding vows.',mode='hypothetical',conds=['Vows predating marriage.'],status='Proposed answer within challenged both-marriage reading.',role='hypothetical answer')
unit('derive.implicit','67b:1','ולאו ממילא שמעת מינה','Anonymous Gemara',question='Is this not already inferred automatically?',prop='The proposed teaching follows already and does not require both verses for marriage.',role='rhetorical rebuttal',unc=['Elliptical referent read with 67a:6 prior-vow proposal; exact derivational steps not supplied.'])
unit('derive.havaya','67b:2','איבעית אימא  דהויה קדושין משמע','Anonymous Gemara','Alternatively הויה signifies betrothal.',role='alternative answer')
edge('e.derive.answer','67a:5','מכאן לנערה המאורסה שאביה ובעלה מפירין נדריה','derive.rabbah.c','derive.q.q','answer')
edge('e.derive.married','67a:5','אימא האי קרא בנשואה כתיב','derive.married.c','derive.rabbah.c','objection')
edge('e.derive.other','67a:6','אי משום נשואה קרא אחרינא כתיב','derive.other.c','derive.married.q','answer')
edge('e.derive.both','67a:6','אימא תרוייהו בנשואה','derive.both.c','derive.other.c','objection')
edge('e.derive.prior','67a:6','למימר שאין הבעל מיפר בקודמין','derive.prior.c','derive.two.q','answer')
edge('e.derive.implicit','67b:1','ולאו ממילא שמעת מינה','derive.implicit.c','derive.prior.c','objection')
edge('e.derive.havaya','67b:2','איבעית אימא  דהויה קדושין משמע','derive.havaya.c','derive.married.q','answer')
unit('alone.father','67b:3','אימא אב לחודיה מיפר','Anonymous Gemara','Perhaps father alone annuls with an arus present.',question='Why not father alone?',mode='rejected',status='Rejected alternative; no named maintained position.',conds=['Betrothed maiden.'],role='objection')
unit('alone.fatherverse','67b:3','א"כ (במדבר ל, ד) ואסרה איסר בית אביה יניא אותה למה לי','Anonymous Gemara',question='Why then state the father’s power in her father’s house?',role='redundancy rebuttal')
unit('alone.fatherlogic','67b:3','השתא י"ל במקום ארוס מיפר אב לחודיה שלא במקום ארוס מיבעיא','Anonymous Gemara','If father alone annulled with an arus present, his power without arus would be obvious.',mode='conditional',conds=['Assume father alone annuls with arus present.'],role='a fortiori rebuttal')
edge('e.fatherreject','67b:3','השתא י"ל במקום ארוס מיפר אב לחודיה שלא במקום ארוס מיבעיא','alone.fatherlogic.c','alone.father.c','objection')
unit('alone.arus','67b:4','אימא  אב ליבעי ארוס וארוס לחודיה מיפר','Anonymous Gemara','Perhaps father needs arus but arus annuls alone.',question='Could dependency be only father needing arus?',mode='rejected',status='Rejected through 67b:5–8.',conds=['Betrothed maiden.'],role='objection')
unit('alone.whyfather','67b:4','וכי תימא  אב דכתב רחמנא למה לי','Anonymous Gemara',question='Why then mention the father?',role='anticipated objection')
unit('alone.confirm','67b:4','מיבעי ליה דאי הקים הקים','Anonymous Gemara','On this hypothesis father is mentioned for effective confirmation.',mode='hypothetical',conds=['Assume arus annuls alone but father’s confirmation is effective.'],status='Answer inside rejected alternative.',role='hypothetical answer')
edge('e.alone.confirm','67b:4','מיבעי ליה דאי הקים הקים','alone.confirm.c','alone.whyfather.q','answer')
unit('alone.marriageverse','67b:5','א"כ בית אישה נדרה למאי כתב','Anonymous Gemara',question='Why then write בית אישה נדרה?',role='redundancy rebuttal')
unit('alone.aruslogic','67b:5','ק"ו  ומה במקום אב ארוס מיפר לחודיה שלא במקום אב מיבעיא','Anonymous Gemara','If arus annuls alone with father present, sole power without father is obvious a fortiori.',mode='conditional',conds=['Assume arus annuls alone where father has authority.'],role='a fortiori rebuttal')
edge('e.arusreject','67b:5','ק"ו  ומה במקום אב ארוס מיפר לחודיה שלא במקום אב מיבעיא','alone.aruslogic.c','alone.arus.c','objection')
unit('context.prior','67b:6','אימא (במדבר ל, יא) אם בית אישה נדרה לומר שאין הבעל מיפר בקודמין','Anonymous Gemara','Perhaps marriage verse teaches inability to annul prior vows.',question='Could בית אישה נדרה teach exclusion of prior vows?',mode='challenged',conds=['Vows predating marriage.'],role='renewed objection')
unit('context.arusprior','67b:7','ומיניה ארוס מיפר בקודמין','Anonymous Gemara','The arus, by contrast, annuls prior vows.',role='inference',unc=['Argument concludes with father’s partnership.'])
unit('context.partnership','67b:8','אלא לאו משום שותפותיה דאב','Anonymous Gemara','The explanation is the father’s partnership.',role='local resolution')
edge('e.context.challenge','67b:6','לומר שאין הבעל מיפר בקודמין','context.prior.c','alone.marriageverse.q','answer')
edge('e.context.infer','67b:7','ומיניה ארוס מיפר בקודמין','context.arusprior.c','context.prior.c','support','editorial_reconstruction')
edge('e.context.resolve','67b:8','אלא לאו משום שותפותיה דאב','context.partnership.c','alone.arus.c','objection')
edge('e.context.joint','67b:8','אלא לאו משום שותפותיה דאב','context.partnership.c','derive.rabbah.c','support')
unit('context.school','68a:1','דבי רבי ישמעאל תנא  (במדבר ל, יז) בין איש לאשתו בין אב לבתו מכאן לנערה המאורסה שאביה ובעלה מפירין נדריה','דבי רבי ישמעאל','Numbers 30:17 בין איש לאשתו בין אב לבתו establishes joint annulment.',conds=['נערה המאורסה'],role='school-taught derivation',attr_role='collective')
unit('context.schoolq','68a:1','ולתנא דבי ר\' ישמעאל אם היו תהיה לאיש מאי עביד ליה','Anonymous Gemara',question='How does Rabbi Yishmael’s school use אם היו תהיה לאיש?',role='verse allocation question')
unit('context.schooluse','68a:2','מוקים לאידך דרבא','Anonymous Gemara','He applies it to the other teaching of Rava.',role='answer',unc=['Content of לאידך דרבא not retrieved; no external teaching imported.'])
unit('context.ravaq','68a:2','ורבא האי דתני דבי רבי ישמעאל מאי עביד ליה','Anonymous Gemara',question='How does Rava use the school’s verse?',role='verse allocation question',unc=['רבא here versus רבה at 67a:5.'])
unit('context.ravause','68a:2','מיבעי ליה  לומר שהבעל מיפר נדרים שבינו לבינה','Anonymous Gemara','He uses it for husband’s annulment of vows between himself and her.',conds=['Vows שבינו לבינה'],role='answer',unc=['Anonymous discussion assigns to רבא; spelling not harmonized.'])
edge('e.context.schoolanswer','68a:1','מכאן לנערה המאורסה שאביה ובעלה מפירין נדריה','context.school.c','derive.q.q','answer')
edge('e.context.schooluse','68a:2','מוקים לאידך דרבא','context.schooluse.c','context.schoolq.q','answer')
edge('e.context.ravause','68a:2','מיבעי ליה  לומר שהבעל מיפר נדרים שבינו לבינה','context.ravause.c','context.ravaq.q','answer')
rec('context.rava.holder','attributions',[ev('68a:2')],dict(surface='רבא',role='position_holder',candidates=['רבא'],scope=aliases['context.ravause.c'],transmission_chain=[]),links=[aliases['context.ravause.c']],unc=['Spelling differs from רבה at 67a:5.'])
next(r for r in R if r['id']==aliases['fatheronly.c'])['evidence'].append(ev('67a:1','אינו מופר'))
notes={
'66b:2':'Read conditional benefit vow, both requested sages, Yehuda tasting, marital-peace analogy and uncertainty of sotah comparison. No interrogative; קל וחומר is reasoning. Husband, narrator and Yehuda are distinct voices.',
'66b:3':'Read non-tasting, emphatic refusal and separate deterrence reason ועוד. No question. Widow’s-sons expression remains rhetorical, not a general rule.',
'66b:4':'Read conditional vow, clothing-spitting, Rav Aha of Difti objection addressed to Ravina, and Ravina reply. Rabban Shimon ben Gamliel is target, not speaker; neither amora is Rav.',
'66b:5':'Read מום יפה condition and Rabbi Yishmael son of Rabbi Yose recipient. Questions and fulfillment occur in 66b:6. Here only a personal conditional vow, no doctrinal position or question.',
'66b:6':'Reread ten questions and ten replies individually, fitting-name rationale and permission. Speaker inherits 66b:5; respondents unnamed. ושרייה not expanded into a general release mechanism.',
'66b:7':'Reread immigration/marriage, three commands, three performances and anger. No question or halachic position. Dialect terms retained; intentions not imported.',
'66b:8':'Reread break instruction, judge context, breaking, question, wife answer, obedience response and blessing. Two sons is a blessing, not sanction. No doctrinal position.',
'66b:9':'Reread markup and הדרן עלך רבי אליעזר: chapter formula, not Rabbi Eliezer speaking, factual claim, halachic position, question or argument.',
'66b:10':'Reread Mishnah header, maiden-betrothal restriction and joint annulment. Failure cases continue in 67a:1; no question.',
'67a:1':'Reread both unilateral cases and shared אינו מופר predicate, then confirmation by one. No explicit question; later redundancy questions not projected back.',
'67a:2':'Reread redundancy question, either-alone hypothesis and קמ״ל rejection. Not a maintained alternate position; answer inherits preceding content.',
'67a:3':'Reread confirmation-clause question, ineffective one-sided annulment premise and need-to-teach opening. Distinguishing conditions follow 67a:4.',
'67a:4':'Reread annulment, other confirmation, release of confirmation. Separate rejected uprooting inference from בבת אחת conclusion; no universal simultaneity rule.',
'67a:5':'Reread source question, רבה Numbers 30:7 derivation and marriage objection. Preserve רבה; later רבא does not authorize correction. Torah quote is not a transmitting sage.',
'67a:6':'Reread marriage verse, both-marriage proposal, two-verse question and prior-vow purpose. Argument stages, not named accepted holdings.',
'67b:1':'Reread elliptical rhetorical question with 67a:6: rebuts need for another verse. Exact derivational steps not supplied; uncertainty retained.',
'67b:2':'Reread איבעית אימא alternative answer and הויה betrothal meaning. No question or named dispute; answers marriage reading.',
'67b:3':'Reread father-alone suggestion, father-house verse redundancy, a fortiori with/without arus. Father-alone rejected. Biblical quote does not create a human speaker.',
'67b:4':'Reread asymmetric dependency, why-father question, confirmation-power answer. Hypothetical construction challenged subsequently; not an independent final ruling.',
'67b:5':'Reread marriage-verse question and with/without father a fortiori. 67b:6–8 prior-vow reply and father-partnership resolution were read before assigning status. Core end is not argument end.'}
zeros={
'questions':{'66b:2':'A fortiori justification is not interrogative.','66b:3':'Refusal and deterrence statements.','66b:5':'Vow condition only; questions start next segment.','66b:7':'Commands and acts without interrogative.','66b:9':'Colophon without question.','66b:10':'Mishnah assertion.','67a:1':'Mishnah negative cases.','67a:4':'כגון and מהו דתימא introduce case and expectation, not an explicit question.','67b:2':'איבעית אימא introduces an answer.'},
'claims':{'66b:9':'Chapter formula preserved as utterance, not truth-conditional legal/narrative assertion.'},
'positions':{'66b:5':'Personal conditional vow, not doctrinal holding.','66b:7':'Domestic narrative, not doctrine.','66b:8':'Commands, explanation and blessing not generalized as doctrine.','66b:9':'Title supplies no position holder.'},
'edges':{'66b:5':'Setup vow; fulfillment in next segment. No argument in this cell.','66b:7':'Temporal sequence not manufactured as argumentative edges.','66b:9':'Colophon has no argument endpoints.','66b:10':'Standalone Mishnah; later argument represented at later source.','67a:1':'Mishnah cases without manufactured relation.','67a:3':'צריכא למיתני opens answer, substantive case edge follows in 67a:4.'}}
coverage=[];dispositions=[]
for fullref in j['core_refs']:
 ref=fullref.split()[1];sid=rows[ref]['id']
 for layer in j['required_layers']:
  ids=[r['id'] for r in R if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  if layer=='reconciliation':
   ids=[r['id'] for r in R if any(e['segment_id']==sid for e in r['evidence'])]
   rationale='Source-based omission reread: '+notes[ref]+' Checked voices, conditions, hypotheses, status and continuation.'
  elif ids:rationale=notes[ref]+' Exact '+layer+' graph members enumerated in this cell.'
  else:
   reason=zeros.get(layer,{}).get(ref);assert reason,(ref,layer)
   rationale='Zero after source reread: '+reason+' '+notes[ref]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
  dispositions.append(dict(ref=fullref,layer=layer,record_ids=ids,disposition='records' if ids else 'substantive_zero',observation=rationale,uncertainty=[u for r in R if r['id'] in ids for u in r['uncertainty']]))
p=dict(schema_version='2.0.0-production',tractate='Nedarim',owner='independent_source_only_reader',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/nd075_source_reader',model_id=None),records=R,coverage=coverage,open_tails=[])
assert len(coverage)==160
scope=dict(actual_start_utc='2026-12-06 19:05:11 UTC',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),core_refs=j['core_refs'],core_segments=20,core_layer_cells=160,context_fully_reviewed=['Nedarim 66b:1','Nedarim 67b:6','Nedarim 67b:7','Nedarim 67b:8','Nedarim 68a:1','Nedarim 68a:2'],context_incidental_display_only=['Nedarim 68a:3','Nedarim 68a:4','Nedarim 68a:5'],left_boundary='66b:2 starts new incident; 66b:1 supplies preceding independent narrative boundary.',right_boundary='Core ends inside argument. Reviewed 67b:6–8 resolution and 68a:1–2 alternative derivation/verse allocation. 68a:3 begins new problem and is excluded.',unresolved=['לאידך דרבא at 68a:2 remains an unresolved cross-reference.','רבה at 67a:5 and רבא at 68a:2 preserved without harmonization.','בבת אחת at 67a:4 limited to local confirmation-release explanation.'],blindness='No producer artifacts, reviews, findings, authority files or handoffs opened. Parent fulfilled handoff prerequisite. Only neutral job and its allowed pinned files opened.',cohort=j['cohort'],qualification='AI provisional, not human certification, admission or tractate-wide completion.',source_metadata={k:v for k,v in src.items() if k!='text'},source_only_accesses=[str(JP)]+[x['path'] for x in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]],failures=[dict(stage='artifact authoring',description='Oversized exec_command rejected by CreateProcess, filename or extension too long. No process ran. Split writes used subsequently.')])
manifest={}
for name,obj in [('initial.native.json',p),('initial.cell_dispositions.json',dispositions),('initial.scope.json',scope)]:manifest[name]=save(name,obj)
save('INITIAL_FREEZE.json',dict(frozen_utc=scope['frozen_utc'],sha256=manifest,notes='Immutable initial reading before additive self-audit.'))
print(json.dumps(dict(records=len(R),coverage=len(coverage),hashes=manifest),indent=2))
