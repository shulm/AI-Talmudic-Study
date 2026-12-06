"""Human-authored source-only reading. No semantic extraction heuristic.
Only quote lookup, formatting, and inventory bookkeeping are automated.
"""
from pathlib import Path
import json, hashlib, datetime, shutil
OUT=Path(__file__).parent
JOB=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261203_030/NEUTRAL_JOB.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def freeze(name,x):
 p=OUT/name; b=enc(x)
 if p.exists(): assert p.read_bytes()==b,name
 else: p.write_bytes(b)
 return sha(b)
j=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB.read_bytes())=='5ecee537ab6d82b0435886a0a323af64a5b93e155e15a0dc8bb6cf74e926939c'
for f in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]: assert sha(Path(f['path']).read_bytes())==f['sha256']
raw=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig'))
S={}
for i,page in enumerate(raw['text']):
 for k,t in enumerate(page):
  ref=f'{i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
  sid='seg_'+sha('|'.join(['Bava Batra',raw['versionTitle'],str(i),str(k)]).encode())[:20]
  S[ref]=dict(id=sid,ref='Bava Batra '+ref,source_index=[i,k],text=t,text_sha256=sha(t.encode()))
for row in j['source_coordinate_manifest']:
 assert all(S[row['ref'].replace('Bava Batra ','')][k]==v for k,v in row.items())
CORE=[r.replace('Bava Batra ','') for r in j['core_refs']]
CONTEXT=['13b:12','14a:1','14a:2']
R=[]; IDX={}; NOTES={}; UNIT={}
def ev(ref,quote=None):
 t=S[ref]['text']; quote=t if quote is None else quote
 assert quote in t,(ref,quote)
 a=t.index(quote)
 return dict(segment_id=S[ref]['id'],start_char=a,end_char=a+len(quote),quote=quote)
def rec(key,layer,evidence,content,origin='source_paraphrase',links=(),unc=()):
 rid='bb040.read.'+key
 assert rid not in IDX
 r=dict(id=rid,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=list(unc),links=list(links))
 R.append(r); IDX[rid]=r; return rid
def structure(key,refs,title):
 return rec(key,'structure',[ev(r) for r in refs],dict(title=title,primary=True,boundary='closed',legacy_ids=[]),origin='editorial_inference')
ST={}
for key,refs,title in [
 ('scroll',['13b:12','14a:1','14a:2','14a:3','14a:4'],'Combined scroll margins; contradictory rolling instructions; two resolutions'),
 ('dimensions',['14a:5','14a:6'],'Torah scroll height/circumference and reports of achieving the proportion'),
 ('numbers',['14a:7'],'Reported four hundred scrolls and vineyards; two possible narrower readings'),
 ('ark',[r for r in CORE if r not in ['14a:3','14a:4','14a:5','14a:6','14a:7']],'Ark dimensions, Torah scroll placement, and sources for whole and broken tablets')]:
 rid=structure('s.'+key,refs,title)
 for ref in refs: ST[ref]=rid
def unit(key,ref,quote,voice,role,prop=None,mode='asserted',cond=(),holder=None,question=None,qcond=(),qstatus='none',status=None,unc=(),attrs=True):
 evidence=[ev(ref,quote)]
 u=rec(key+'.u','utterances',evidence,dict(textual_voice=voice,discourse_role=role,composition='atomic'),links=[ST[ref]],unc=unc)
 result={'u':u,'ref':ref}
 if question is not None:
  result['q']=rec(key+'.q','questions',evidence,dict(formulation=question,question_origin='explicit',conditions=list(qcond),answer_set_status=qstatus),links=[u],unc=unc)
 if prop is not None:
  result['c']=rec(key+'.c','claims',evidence,dict(proposition=prop,conditions=list(cond),scope=ST[ref],assertion_mode=mode),links=[u],unc=unc)
 if attrs:
  result['a']=rec(key+'.a','attributions',evidence,dict(surface=voice,role='anonymous' if voice.startswith('Anonymous') else 'speaker',candidates=[voice],scope=u,transmission_chain=[]),links=[u],unc=unc)
 if holder is not None and prop is not None:
  q=question if isinstance(question,str) and question.startswith('bb040.') else None
  result['p']=rec(key+'.p','positions',evidence,dict(holder_candidates=[holder],claim_id=result['c'],question_id=q,conditions=list(cond),local_status=status or mode),links=[result['c']]+([q] if q else []),unc=unc)
 UNIT[key]=result
 return result
def attr(key,ref,quote,surface,role,candidates,target,chain=(),unc=()):
 return rec(key,'attributions',[ev(ref,quote)],dict(surface=surface,role=role,candidates=list(candidates),scope=target,transmission_chain=list(chain)),links=[target],unc=unc)
def edge(key,source,target,relation,refs,explicit=True):
 return rec(key,'edges',[ev(r,q) for r,q in refs],dict(source_id=source,target_id=target,relation=relation,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),origin='source_paraphrase' if explicit else 'editorial_inference',links=[source,target])
def E(key,a,b,relation,refs,atype='c',btype='c',explicit=True): return edge(key,UNIT[a][atype],UNIT[b][btype],relation,refs,explicit)
anon='Anonymous dialectical voice'
bar='Anonymous baraita voice'
nar='Anonymous narrator'
# Fully reviewed contextual units; no context coverage credit.
unit('ctx.join','13b:12','תנו רבנן הרוצה לדבק תורה נביאים וכתובים כאחד מדבק',bar,'permission','One may combine Torah, Prophets and Writings.',holder=bar)
unit('ctx.margins','13b:12','ועושה בראשו כדי לגול עמוד ובסופו כדי לגול היקף',bar,'scroll-margin instruction','At the beginning leave enough to wrap the rod; at the end enough to wrap the circumference.',holder=bar)
unit('ctx.ends','13b:12','ומסיים מלמטה ומתחיל מלמעלה',bar,'layout instruction','End below and begin above.',holder=bar,unc=['The referents are successive books in a combined scroll; wording retained rather than importing a technical layout expansion.'])
unit('ctx.cut','14a:1','ואם בא לחתוך חותך',bar,'stated consequence','If one wants to cut apart the scroll, one may cut.',cond=['If one wants to cut'],holder=bar)
unit('ctx.what','14a:1','מאי קאמר',anon,'clarification request',question='What does the cutting clause mean?',qstatus='partial')
unit('ctx.rephrase','14a:1','הכי קאמר שאם בא לחתוך חותך',anon,'explanatory reformulation','The layout is such that if one wants to cut, one may cut.',holder=anon)
unit('ctx.contra','14a:2','ורמינהי תחלת ספר וסופו כדי לגול',anon,'contradictory baraita quotation','Another teaching prescribes enough to roll at both beginning and end.',mode='challenged')
unit('ctx.rollq','14a:2','כדי לגול מאי',anon,'ambiguity question',question='Enough to roll what?',qstatus='partial')
unit('ctx.rod','14a:2','אי כדי לגול עמוד קשיא הקף',anon,'conditional objection','If enough to wrap a rod is meant, the circumference requirement conflicts.',mode='conditional',cond=['If the baraita means wrapping a rod'],question='If a rod is meant, how can the circumference requirement stand?',qstatus='partial')
unit('ctx.circ','14a:2','אי כדי לגול הקף קשיא עמוד',anon,'conditional objection','If enough to wrap the circumference is meant, the rod requirement conflicts.',mode='conditional',cond=['If the baraita means wrapping circumference'],question='If circumference is meant, how can the rod requirement stand?',qstatus='partial')
E('e.ctxrephrase','ctx.rephrase','ctx.what','answer',[('14a:1','הכי קאמר שאם בא לחתוך חותך')],btype='q')
E('e.ctxcontra','ctx.contra','ctx.margins','objection',[('14a:2','ורמינהי תחלת ספר וסופו כדי לגול')])
# 14a:3-4: alternative resolutions, never collapsed into one named ruling.
unit('a3.resolve','14a:3',None,'Rav Nahman bar Yitzhak','resolution','The teaching speaks distributively of the two ends, each with its applicable wrapping measure.',holder='Rav Nahman bar Yitzhak',status='First local resolution; Rav Ashi supplies another resolution.')
E('e.a3answer','a3.resolve','ctx.rollq','answer',[('14a:3',None)],btype='q')
unit('a4.resolve','14a:4','רב אשי אמר כי תניא ההיא בספר תורה','Rav Ashi','alternative resolution','The other teaching concerns a Torah scroll.',holder='Rav Ashi',status='Alternative local resolution; distinguishes Torah scroll from other scrolls.')
unit('a4.books','14a:4','כדתניא כל הספרים נגללים מתחלתן לסופן',bar,'cited rolling rule','Other scrolls are rolled from beginning toward end.',holder=bar)
unit('a4.torah','14a:4','וס"ת נגלל לאמצעיתו',bar,'cited rolling rule','A Torah scroll is rolled toward its middle.',holder=bar)
unit('a4.rods','14a:4','ועושה לו עמוד אילך ואילך',bar,'cited construction rule','A Torah scroll is given a rod at each end.',holder=bar)
unit('a4.practice','14a:4','א"ר אליעזר בר\' צדוק כך היו כותבי ספרים שבירושלים עושין ספריהם','Rabbi Eliezer son of Rabbi Tzadok','report of scribal practice','Jerusalem scribes made their scrolls in this manner.',holder='Rabbi Eliezer son of Rabbi Tzadok',unc=['Thus refers to the preceding scroll construction practice; do not generalize the historical report to an independent new prohibition.'])
E('e.a4answer','a4.resolve','ctx.rollq','answer',[('14a:4','רב אשי אמר כי תניא ההיא בספר תורה')],btype='q')
E('e.a4support','a4.torah','a4.resolve','support',[('14a:4','כדתניא כל הספרים נגללים מתחלתן לסופן וס"ת נגלל לאמצעיתו')])
E('e.a4rods','a4.rods','a4.resolve','support',[('14a:4','ועושה לו עמוד אילך ואילך')])
# 14a:5: prohibition, measurement question, answer, question, avowed ignorance.
unit('a5.long','14a:5','תנו רבנן אין עושין ספר תורה לא ארכו יותר על הקיפו',bar,'scroll proportion prohibition','Do not make a Torah scroll whose height exceeds its circumference.',holder=bar)
unit('a5.wide','14a:5','ולא הקיפו יותר על ארכו',bar,'scroll proportion prohibition','Do not make a Torah scroll whose circumference exceeds its height.',holder=bar)
unit('a5.sizeq','14a:5','שאלו את רבי שיעור ס"ת בכמה','Anonymous questioners addressing Rabbi','measurement question',question='What is the size of a Torah scroll?',qstatus='partial')
unit('a5.gevil','14a:5','אמר להן בגויל ששה','Rabbi','measurement answer','For gevil, the measure is six.',cond=['Gevil material'],holder='Rabbi',unc=['The word handbreadths is explicit later in 14b:1; six here has no explicit unit.'])
unit('a5.klafq','14a:5','בקלף בכמה','Anonymous questioners addressing Rabbi','material-specific follow-up',question='What measure applies on klaf?',qcond=['Klaf material'],qstatus='none')
unit('a5.unknown','14a:5','איני יודע','Rabbi','avowed lack of knowledge','Rabbi says he does not know the klaf measure.',cond=['Klaf material'],holder='Rabbi',status='Unanswered measurement; ignorance is not a prohibition or an alternative numeric measure.')
E('e.a5answer','a5.gevil','a5.sizeq','answer',[('14a:5','אמר להן בגויל ששה')],btype='q')
E('e.a5unknown','a5.unknown','a5.klafq','unresolved_outcome',[('14a:5','בקלף בכמה איני יודע')],btype='q')
# Narratives are separate from attributed scholarly opinions.
unit('a6.huna','14a:6','רב הונא כתב שבעין ספרי דאורייתא',nar,'narrative report','Rav Huna wrote seventy Torah scrolls.')
unit('a6.one','14a:6','ולא איתרמי ליה אלא חד',nar,'narrative result','Only one of Rav Huna’s scrolls achieved the relevant proportion.',unc=['The proportion is supplied by the preceding teaching; no new material specification is stated.'])
unit('a6.aha','14a:6','רב אחא בר יעקב כתב חד אמשכיה דעיגלי',nar,'narrative report','Rav Aha bar Yaakov wrote one scroll on calf skin.')
unit('a6.success','14a:6','ואיתרמי ליה',nar,'narrative result','Rav Aha bar Yaakov achieved the relevant proportion.')
unit('a6.gaze','14a:6','יהבו ביה רבנן עינייהו',nar,'narrative report','The rabbis directed their eyes at Rav Aha bar Yaakov.')
unit('a6.death','14a:6','ונח נפשיה',nar,'narrative report','Rav Aha bar Yaakov died.',unc=['Narrative sequence preserved; do not add a causal mechanism absent from these words.'])
E('e.a6example','a6.one','a5.long','support',[('14a:6','ולא איתרמי ליה אלא חד')],explicit=False)
E('e.a6success','a6.success','a5.wide','support',[('14a:6','ואיתרמי ליה')],explicit=False)
unit('a7.ami','14a:7','אמרו ליה רבנן לרב המנונא כתב רבי אמי ד\' מאה ספרי תורה','Rabbis addressing Rav Hamnuna','reported achievement','The rabbis report that Rabbi Ami wrote four hundred Torah scrolls.',mode='challenged',holder='Rabbis addressing Rav Hamnuna',status='Report receives possible narrower interpretation; not conclusively disproved.')
unit('a7.moshe','14a:7','אמר להו דילמא (דברים לג, ד) תורה צוה לנו משה כתב','Rav Hamnuna','possible reinterpretation','Perhaps Rabbi Ami wrote the verse Torah tzivah lanu Moshe.',mode='hypothetical',cond=['Possible narrower sense of four hundred Torah scrolls'],holder='Rav Hamnuna',status='Tentative דילמא, not asserted fact.')
unit('a7.yanai','14a:7','א"ל רבא לר\' זירא נטע ר\' ינאי ארבע מאה כרמי','Rava addressing Rabbi Zeira','reported achievement','Rava reports that Rabbi Yannai planted four hundred vineyards.',mode='challenged',holder='Rava',status='Report receives a possible minimal-vineyard interpretation.')
unit('a7.vines','14a:7','אמר ליה דילמא שתים כנגד שתים ואחת יוצא זנב','Rabbi Zeira','possible reinterpretation','Perhaps each vineyard was two opposite two with one projecting as a tail.',mode='hypothetical',cond=['Possible minimal arrangement behind the reported vineyards'],holder='Rabbi Zeira',status='Tentative דילמא, not established historical count of vines.')
E('e.a7ami','a7.moshe','a7.ami','qualification',[('14a:7','אמר להו דילמא (דברים לג, ד) תורה צוה לנו משה כתב')])
E('e.a7yanai','a7.vines','a7.yanai','qualification',[('14a:7','אמר ליה דילמא שתים כנגד שתים ואחת יוצא זנב')])
# Ark baraita: R. Meir attribution is retrospective from explicit דברי ר"מ.
rm='Rabbi Meir'; ry='Rabbi Yehuda'; bv='Baraita voice (Rabbi Meir, identified at 14a:11)'
unit('a8.objection','14a:8','מיתיבי',anon,'objection marker',question='How does the ark account fit a Torah scroll with the stated dimensions?',qstatus='partial',unc=['Question formulation reconstructed from explicit objection marker and its formulation at 14b:1; no new binary answer set.'])
# Mark reconstruction despite explicit objection marker.
IDX[UNIT['a8.objection']['q']]['content']['question_origin']='editorial_reconstruction'
unit('a8.length','14a:8','ארון שעשה משה אמתים וחצי ארכו',bv,'ark dimension','The ark made by Moses was two and one-half cubits long.',holder=rm)
unit('a8.width','14a:8','ואמה וחצי רחבו',bv,'ark dimension','The ark was one and one-half cubits wide.',holder=rm)
unit('a8.height','14a:8','ואמה וחצי קומתו',bv,'ark dimension','The ark was one and one-half cubits high.',holder=rm)
unit('a8.cubit','14a:8','באמה בת ששה טפחים',bv,'cubit standard','The stated ark cubit has six handbreadths.',holder=rm)
unit('a9.tlength','14a:9','והלוחות ארכן ששה',bv,'tablet dimension','The tablets were six handbreadths long.',holder=rm)
unit('a9.twidth','14a:9','ורחבן ששה',bv,'tablet dimension','The tablets were six handbreadths wide.',holder=rm)
unit('a9.thick','14a:9','ועביין שלשה',bv,'tablet dimension','The tablets were three handbreadths thick.',holder=rm)
unit('a9.placed','14a:9','מונחות כנגד ארכו של ארון',bv,'tablet placement','The tablets lay along the length of the ark.',holder=rm)
unit('a9.howmuch','14a:9','כמה לוחות אוכלות בארון',bv,'calculation question',question='How much of the ark length do the tablets occupy?',qstatus='partial')
unit('a9.twelve','14a:9','שנים עשר טפחים',bv,'calculation answer','The tablets occupy twelve handbreadths of ark length.',holder=rm)
unit('a9.three','14a:9','נשתיירו שם שלשה טפחים',bv,'remaining space','Three handbreadths remain in the ark length.',holder=rm)
unit('a9.walls','14a:9','צא מהן טפח חציו לכותל זה וחציו לכותל זה',bv,'wall allowance','Deduct one handbreadth, half for each end wall.',holder=rm)
unit('a9.two','14a:9','נשתיירו שם שני טפחים שבהן ספר תורה מונח',bv,'Torah placement','Two handbreadths remain for the Torah scroll inside the ark.',holder=rm)
E('e.a9calc','a9.twelve','a9.howmuch','answer',[('14a:9','כמה לוחות אוכלות בארון שנים עשר טפחים')],btype='q')
unit('a10.verse','14a:10','שנאמר (מלכים א ח, ט) אין בארון רק שני לוחות האבנים אשר הניח שם משה [וגו\']','Scripture quoted by baraita (I Kings 8:9)','scriptural quotation','The cited verse says there was nothing in the ark except the two stone tablets placed by Moses.')
unit('a10.what','14a:10','מאי אין בארון רק',bv,'interpretive question',question='What does the doubled restriction אין בארון רק teach?',qstatus='partial')
unit('a10.double','14a:10','מיעוט אחר מיעוט',bv,'textual classification','The verse contains a restriction after a restriction.',holder=rm)
unit('a10.rule','14a:10','ואין מיעוט אחר מיעוט אלא לרבות',bv,'hermeneutic principle','A restriction after a restriction serves to include.',holder=rm)
unit('a10.include','14a:10','ס"ת שמונח בארון',bv,'exegetical inclusion','The included object is the Torah scroll placed in the ark.',holder=rm)
E('e.a10verse','a10.verse','a9.two','support',[('14a:10',None)])
E('e.a10answer','a10.include','a10.what','answer',[('14a:10','מיעוט אחר מיעוט ואין מיעוט אחר מיעוט אלא לרבות ס"ת שמונח בארון')],btype='q')
E('e.a10rule','a10.rule','a10.include','support',[('14a:10','ואין מיעוט אחר מיעוט אלא לרבות ס"ת שמונח בארון')])
unit('a11.transition','14a:11','פירנסת ארון לארכו צא ופרנס ארון לרחבו',bv,'calculation transition','Having accounted for the ark length, account for its width.')
unit('a11.howmuch','14a:11','כמה לוחות אוכלות בארון',bv,'calculation question',question='How much of the ark width do the tablets occupy?',qstatus='partial')
unit('a11.six','14a:11','ששה טפחים',bv,'calculation answer','The tablets occupy six handbreadths across the ark.',holder=rm)
unit('a11.three','14a:11','נשתיירו שם שלשה טפחים',bv,'remaining width','Three handbreadths remain across the ark.',holder=rm)
unit('a11.walls','14a:11','צא מהן טפח חציו לכותל זה וחציו לכותל זה',bv,'wall allowance','Deduct one handbreadth, half for each side wall.',holder=rm)
unit('a11.space','14a:11','נשתיירו שם שני טפחים שלא יהא ספר תורה נכנס ויוצא כשהוא דחוק',bv,'clearance rationale','Two handbreadths remain so that the Torah scroll can enter and leave without being squeezed.',holder=rm)
unit('a11.ascribe','14a:11','דברי ר"מ',nar,'closing attribution marker')
for k in ['a8.length','a8.width','a8.height','a8.cubit','a9.tlength','a9.twidth','a9.thick','a9.placed','a9.twelve','a9.three','a9.walls','a9.two','a10.double','a10.rule','a10.include','a11.six','a11.three','a11.walls','a11.space']:
 attr(k+'.holder','14a:11','דברי ר"מ','ר"מ','position_holder',[rm],UNIT[k]['c'],unc=['Retrospective attribution closes the preceding baraita account; not inferred from name order.'])
E('e.a11calc','a11.six','a11.howmuch','answer',[('14a:11','כמה לוחות אוכלות בארון ששה טפחים')],btype='q')
# Rabbi Yehuda alternative account.
yv='Baraita voice (Rabbi Yehuda)'
unit('a12.cubit','14a:12','ר\' יהודה אומר באמה בת חמשה טפחים',yv,'alternative cubit standard','The stated ark cubit has five handbreadths.',holder=ry)
unit('a12.tlength','14a:12','והלוחות ארכן ששה',yv,'tablet dimension','The tablets were six handbreadths long.',holder=ry)
unit('a12.twidth','14a:12','ורחבן ששה',yv,'tablet dimension','The tablets were six handbreadths wide.',holder=ry)
unit('a12.thick','14a:12','ועביין שלשה',yv,'tablet dimension','The tablets were three handbreadths thick.',holder=ry)
unit('a12.place','14a:12','מונחות באורכו של ארון',yv,'tablet placement','The tablets lay along the length of the ark.',holder=ry)
unit('a12.howmuch','14a:12','כמה לוחות אוכלות בארון',yv,'calculation question',question='How much of the ark length do the tablets occupy?',qstatus='partial')
unit('a12.twelve','14a:12','שנים עשר טפחים',yv,'calculation answer','The tablets occupy twelve handbreadths of length.',holder=ry)
unit('a12.half','14a:12','נשתייר שם חצי טפח',yv,'remaining length','Half a handbreadth remains along the ark length.',holder=ry)
unit('a12.walls','14a:12','אצבע לכותל זה ואצבע לכותל זה',yv,'wall allowance','Each end wall is one fingerbreadth thick.',holder=ry)
E('e.a12calc','a12.twelve','a12.howmuch','answer',[('14a:12','כמה לוחות אוכלות בארון שנים עשר טפחים')],btype='q')
E('e.a12standard','a12.cubit','a8.cubit','distinction',[('14a:12','ר\' יהודה אומר באמה בת חמשה טפחים')])
unit('a13.transition','14a:13','פירנסת ארון לארכו צא ופרנס ארון לרחבו',yv,'calculation transition','Having accounted for the ark length, account for its width.')
unit('a13.howmuch','14a:13','כמה לוחות אוגדות בארון',yv,'calculation question',question='How much of the ark width do the tablets occupy?',qstatus='partial')
unit('a13.six','14a:13','ששה טפחים',yv,'calculation answer','The tablets occupy six handbreadths across the ark.',holder=ry)
unit('a13.remain','14a:13','נשתייר שם טפח ומחצה',yv,'remaining width','One and one-half handbreadths remain across the ark.',holder=ry)
unit('a13.walls','14a:13','צא מהן חצי טפח אצבע ומחצה לכותל זה ואצבע ומחצה לכותל זה',yv,'wall allowance','Deduct half a handbreadth, described as one and one-half fingerbreadths for each side wall.',holder=ry,unc=['Preserve the source’s measurements as stated; do not silently normalize the fingerbreadth convention to the preceding wall calculation.'])
unit('a13.pillars','14a:13','נשתייר שם טפח שבו עמודין עומדין',yv,'pillar placement','One handbreadth remains in which pillars stand.',holder=ry)
unit('a13.verse','14a:13','שנאמר (שיר השירים ג, ט) אפריון עשה לו המלך שלמה מעצי הלבנון עמודיו עשה כסף רפידתו זהב מרכבו ארגמן וגו\'','Scripture quoted by baraita (Song of Songs 3:9 and continuation)','scriptural support','The cited passage describes Solomon’s palanquin and its silver pillars, gold base and purple seat.')
E('e.a13calc','a13.six','a13.howmuch','answer',[('14a:13','כמה לוחות אוגדות בארון ששה טפחים')],btype='q')
E('e.a13support','a13.verse','a13.pillars','support',[('14a:13','שנאמר (שיר השירים ג, ט) אפריון עשה לו המלך שלמה מעצי הלבנון עמודיו עשה כסף רפידתו זהב מרכבו ארגמן וגו\'')])
unit('a14.box','14a:14','וארגז ששיגרו בו פלשתים דורון לאלהי ישראל מונח מצדו',yv,'external box placement','The box in which the Philistines sent a gift to the God of Israel lay beside the ark.',holder=ry)
unit('a14.boxverse','14a:14','שנאמר (שמואל א ו, ח) ואת כלי הזהב אשר השבותם לו אשם תשימו בארגז מצדו ושלחתם אותו והלך','Scripture quoted by baraita (I Samuel 6:8)','scriptural support','The cited instruction places the returned gold objects in a box beside it and sends it away.')
unit('a14.scroll','14a:14','ועליו ס"ת מונח',yv,'scroll placement','The Torah scroll rested upon that box.',holder=ry)
unit('a14.scrollverse','14a:14','שנאמר (דברים לא, כו) לקוח את ספר התורה הזה ושמתם אותו מצד ארון ברית ה\'','Scripture quoted by baraita (Deuteronomy 31:26)','scriptural support','The cited command places the Torah scroll beside the ark of the covenant.')
unit('a14.outside','14a:14','מצד הוא מונח ולא בתוכו',yv,'placement interpretation','The scroll is beside the ark rather than inside it.',holder=ry)
E('e.a14box','a14.boxverse','a14.box','support',[('14a:14','שנאמר (שמואל א ו, ח) ואת כלי הזהב אשר השבותם לו אשם תשימו בארגז מצדו ושלחתם אותו והלך')])
E('e.a14scroll','a14.scrollverse','a14.outside','support',[('14a:14','שנאמר (דברים לא, כו) לקוח את ספר התורה הזה ושמתם אותו מצד ארון ברית ה\' מצד הוא מונח ולא בתוכו')])
E('e.a14contrast','a14.outside','a9.two','distinction',[('14a:14','מצד הוא מונח ולא בתוכו')])
unit('a15.what','14a:15','ומה אני מקיים אין בארון רק',yv,'interpretive question',question='How does Rabbi Yehuda interpret אין בארון רק?',qstatus='partial')
unit('a15.include','14a:15','לרבות',yv,'incomplete inclusion clause','The doubled restriction includes an additional item; the item is supplied in 14b:1.',holder=ry,unc=['Syntactic continuation into 14b:1; this clause alone does not identify what is included.'])
unit('b1.shards','14b:1','שברי לוחות שמונחים בארון',yv,'completion of inclusion','The broken tablets are placed inside the ark.',holder=ry)
# One cross-segment atomic completion supplements, rather than erases, syntactic units.
whole=rec('a15b1.fullclaim','claims',[ev('14a:15','לרבות'),ev('14b:1','שברי לוחות שמונחים בארון')],dict(proposition='For Rabbi Yehuda, אין בארון רק includes the broken tablets placed in the ark.',conditions=[],scope=ST['14a:15'],assertion_mode='asserted'),links=[UNIT['a15.include']['u'],UNIT['b1.shards']['u']])
E('e.b1answer','b1.shards','a15.what','answer',[('14a:15','ומה אני מקיים אין בארון רק לרבות'),('14b:1','שברי לוחות שמונחים בארון')],btype='q')
unit('b1.six','14b:1','ואי ס"ד ס"ת הקיפו ו\' טפחים',anon,'assumption under challenge','Suppose the Torah scroll circumference is six handbreadths.',mode='hypothetical',cond=['Testing the six-handbreadth circumference against the ark account'])
unit('b1.ratio','14b:1','מכדי כל שיש בהקיפו שלשה טפחים יש בו רוחב טפח',anon,'geometric premise','An object with circumference three handbreadths has diameter one handbreadth.')
unit('b1.middle','14b:1','וכיון דלאמצעיתו נגלל נפיש ליה מתרי טפחא רווחא דביני ביני',anon,'dimensional objection','Rolling to the middle, including the space between the rolls, makes the required width exceed two handbreadths.',mode='conditional',cond=['Six-handbreadth circumference and rolling toward the middle'])
unit('b1.fit','14b:1','בתרי פושכי היכי יתיב',anon,'space objection',question='How can it fit in two handbreadths?',qcond=['Six-handbreadth circumference and two rolls with intervening space'],qstatus='partial')
E('e.b1challenge','b1.middle','a5.gevil','objection',[('14b:1','ואי ס"ד ס"ת הקיפו ו\' טפחים מכדי כל שיש בהקיפו שלשה טפחים יש בו רוחב טפח וכיון דלאמצעיתו נגלל נפיש ליה מתרי טפחא רווחא דביני ביני')])
E('e.b1ratio','b1.ratio','b1.middle','support',[('14b:1','מכדי כל שיש בהקיפו שלשה טפחים יש בו רוחב טפח')])
unit('b2.aha','14b:2','אמר רב אחא בר יעקב ספר עזרה לתחלתו הוא נגלל','Rav Aha bar Yaakov','first answer','The Temple-court scroll was rolled toward its beginning.',holder='Rav Aha bar Yaakov',status='Answers two-roll objection; followed by tight-fit challenge.')
unit('b2.tight','14b:2','ואכתי תרי בתרי היכי יתיב',anon,'residual objection',question='Even so, how can two handbreadths fit in precisely two handbreadths?',qstatus='partial')
unit('b2.ashi','14b:2','אמר רב אשי דכריך ביה פורתא וכרכיה לעיל','Rav Ashi','clearance answer','A small part was rolled and placed above.',holder='Rav Ashi',status='Local answer to tight fit; does not reject the general six-handbreadth measure.',unc=['Preserve the compact mechanics without inventing an unstated rod diameter or quantity of parchment.'])
E('e.b2first','b2.aha','b1.fit','answer',[('14b:2','אמר רב אחא בר יעקב ספר עזרה לתחלתו הוא נגלל')],btype='q')
E('e.b2tight','b2.tight','b2.aha','objection',[('14b:2','ואכתי תרי בתרי היכי יתיב')],atype='q')
E('e.b2answer','b2.ashi','b2.tight','answer',[('14b:2','אמר רב אשי דכריך ביה פורתא וכרכיה לעיל')],btype='q')
unit('b3.before','14b:3','ור\' יהודה מקמי דליתי ארגז ספר תורה היכי הוה יתיב',anon,'chronological objection',question='For Rabbi Yehuda, where did the Torah scroll rest before the box arrived?',qcond=['Rabbi Yehuda’s external placement; before the Philistine box'],qstatus='partial')
unit('b3.board','14b:3','דפא הוה נפיק מיניה ויתיב עילוה ספר תורה',anon,'answer on behalf of Rabbi Yehuda','A board protruded from the ark and the Torah scroll rested on it.',cond=['Before the Philistine box arrived'],holder=ry,status='Anonymous reconstruction of Rabbi Yehuda’s account, not direct speech by Rabbi Yehuda.')
unit('b3.sideq','14b:3','ור"מ האי מצד ארון מאי עביד ליה',anon,'exegetical objection',question='How does Rabbi Meir use the phrase מצד ארון?',qstatus='partial')
unit('b3.side','14b:3','ההוא מיבעי ליה דמתנח ליה מצד ולא מתנח ביני לוחי',anon,'answer on behalf of Rabbi Meir','The scroll lay at the side and not between the tablets.',holder=rm,status='Anonymous reconstruction of Rabbi Meir’s interpretation.')
unit('b3.inside','14b:3','ולעולם בגויה מן הצד',anon,'placement clarification','The scroll remained inside the ark, at the side.',holder=rm,status='Anonymous clarification of Rabbi Meir’s account.')
E('e.b3board','b3.board','b3.before','answer',[('14b:3','דפא הוה נפיק מיניה ויתיב עילוה ספר תורה')],btype='q')
E('e.b3side','b3.side','b3.sideq','answer',[('14b:3','ההוא מיבעי ליה דמתנח ליה מצד ולא מתנח ביני לוחי')],btype='q')
E('e.b3clarify','b3.inside','b3.side','qualification',[('14b:3','ולעולם בגויה מן הצד')])
unit('b4.pillarq','14b:4','ור"מ עמודין היכא הוו קיימי',anon,'placement question',question='For Rabbi Meir, where did the pillars stand?',qstatus='partial')
unit('b4.out','14b:4','מבראי',anon,'answer on behalf of Rabbi Meir','The pillars stood outside the ark.',holder=rm,status='Anonymous answer on behalf of Rabbi Meir.')
unit('b4.shardq','14b:4','ור"מ שברי לוחות דמונחין בארון מנא ליה',anon,'source question',question='What is Rabbi Meir’s source for the broken tablets being inside the ark?',qstatus='partial')
unit('b4.hunaintro','14b:4','נפקא ליה מדרב הונא דאמר רב הונא',anon,'citation of Rav Huna','The proposed source for Rabbi Meir is Rav Huna’s exposition.',mode='challenged',holder=rm,status='Proposed source is displaced in 14b:6 after the competing use is acknowledged.')
unit('b4.verseq','14b:4','מאי דכתיב (שמואל ב ו, ב) אשר נקרא שם שם ה\' צבאות יושב הכרובים עליו','Rav Huna','scriptural interpretation question',question='What does the verse with שם שם teach?',qstatus='partial')
unit('b4.hunaclaim','14b:4','מלמד שלוחות ושברי לוחות מונחים בארון','Rav Huna','scriptural exposition','The verse teaches that whole tablets and broken tablets were placed in the ark.',holder='Rav Huna',status='Quoted exposition; applicability as Rabbi Meir’s proof is challenged in the continuation.')
E('e.b4out','b4.out','b4.pillarq','answer',[('14b:4','מבראי')],btype='q')
E('e.b4source','b4.hunaintro','b4.shardq','answer',[('14b:4','נפקא ליה מדרב הונא דאמר רב הונא')],btype='q')
E('e.b4huna','b4.hunaclaim','b4.verseq','answer',[('14b:4','מלמד שלוחות ושברי לוחות מונחים בארון')],btype='q')
unit('b5.other','14b:5','ואידך ההוא מבעי ליה לכדרבי יוחנן',anon,'allocation for other opinion','Rabbi Yehuda needs that verse for Rabbi Yohanan’s teaching.',holder=ry,status='Other is Rabbi Yehuda by the preceding Rabbi Meir question; not assigned by name order.')
unit('b5.names','14b:5','ד"ר יוחנן א"ר שמעון בן יוחאי מלמד שהשם וכל כינויו מונחין בארון','Rabbi Yohanan reporting Rabbi Shimon ben Yohai','transmitted exposition','The divine Name and all its appellations were placed in the ark.',holder='Rabbi Shimon ben Yohai')
attr('b5.transmitter','14b:5','ד"ר יוחנן א"ר שמעון בן יוחאי','רבי יוחנן','transmitter',['Rabbi Yohanan'],UNIT['b5.names']['c'],chain=['Rabbi Yohanan','Rabbi Shimon ben Yohai'])
attr('b5.authority','14b:5','א"ר שמעון בן יוחאי','רבי שמעון בן יוחאי','quoted_authority',['Rabbi Shimon ben Yohai'],UNIT['b5.names']['c'],chain=['Rabbi Yohanan','Rabbi Shimon ben Yohai'])
E('e.b5alloc','b5.names','b5.other','support',[('14b:5',None)])
unit('b6.need','14b:6','ואידך נמי מיבעי ליה להכי',anon,'reciprocal objection',question='Does Rabbi Meir not also need that verse for the Name and its appellations?',qstatus='partial')
unit('b6.yes','14b:6','אין הכי נמי',anon,'concession','Indeed Rabbi Meir also needs that verse for the Name and its appellations.',holder=rm,status='Concession displaces the previous proposed source for broken tablets.')
unit('b6.sourceq','14b:6','אלא שברי לוחות דמונחין בארון מנא ליה',anon,'renewed source question',question='Then what is Rabbi Meir’s source for the broken tablets inside the ark?',qstatus='partial')
unit('b6.yosefintro','14b:6','נפקא ליה מדתני רב יוסף דתני רב יוסף',anon,'replacement source','Rabbi Meir’s source is the teaching recited by Rav Yosef.',holder=rm,status='Replacement proof after concession.')
unit('b6.verse','14b:6','(דברים י, ב) אשר שברת ושמתם','Scripture quoted in Rav Yosef’s teaching (Deuteronomy 10:2)','scriptural quotation','The cited wording joins אשר שברת and ושמתם.')
unit('b6.shards','14b:6','מלמד שהלוחות ושברי לוחות מונחין בארון','Teaching recited by Rav Yosef','transmitted exposition','The whole tablets and the broken tablets were placed in the ark.',holder='Teaching recited by Rav Yosef',status='Quoted teaching used as Rabbi Meir’s replacement proof; תני marks recital, not invented authorship.')
attr('b6.reciter','14b:6','דתני רב יוסף','רב יוסף','transmitter',['Rav Yosef'],UNIT['b6.shards']['c'],chain=['Rav Yosef'],unc=['The recited teaching’s earlier author is not named.'])
E('e.b6yes','b6.yes','b6.need','answer',[('14b:6','אין הכי נמי')],btype='q')
E('e.b6displace','b6.yes','b4.hunaintro','correction',[('14b:6','אין הכי נמי אלא שברי לוחות דמונחין בארון מנא ליה')])
E('e.b6source','b6.yosefintro','b6.sourceq','answer',[('14b:6','נפקא ליה מדתני רב יוסף דתני רב יוסף')],btype='q')
E('e.b6proof','b6.verse','b6.shards','support',[('14b:6','(דברים י, ב) אשר שברת ושמתם מלמד שהלוחות ושברי לוחות מונחין בארון')])
E('e.b6replace','b6.yosefintro','b4.hunaintro','correction',[('14b:6','נפקא ליה מדתני רב יוסף דתני רב יוסף')])
unit('b7.other','14b:7','ואידך ההוא מיבעי ליה לכדריש לקיש',anon,'allocation for other opinion','Rabbi Yehuda needs אשר שברת for Resh Lakish’s exposition.',holder=ry,status='Other is Rabbi Yehuda after the Rabbi Meir repair; the local ark discussion ends here.')
unit('b7.exposition','14b:7','דאמר ר"ל אשר שברת','Resh Lakish','introduced exposition','Resh Lakish interprets אשר שברת as approval of the breaking.',holder='Resh Lakish')
unit('b7.divine','14b:7','אמר לו הקב"ה למשה יישר כחך ששברת','God addressing Moses, quoted within Resh Lakish’s exposition','quoted divine speech','God commends Moses for breaking the tablets.',holder='God (within Resh Lakish’s exposition)',status='Nested quoted speech, not a new human speaker attribution.')
attr('b7.quoter','14b:7','דאמר ר"ל','ר"ל','quoted_authority',['Resh Lakish'],UNIT['b7.divine']['u'],chain=['Resh Lakish','God addressing Moses'])
E('e.b7quote','b7.divine','b7.exposition','quotation',[('14b:7','אמר לו הקב"ה למשה יישר כחך ששברת')])
E('e.b7allocation','b7.exposition','b7.other','support',[('14b:7','דאמר ר"ל אשר שברת אמר לו הקב"ה למשה יישר כחך ששברת')])
# Cell-specific source reread observations, also serving as omission inventories.
NOTES={
'14a:3':'לצדדין קתני resolves the preceding ambiguous margin teaching; Rav Nahman bar Yitzhak is explicit. The objection and two conditional readings are in fully reviewed 14a:2. No new explicit interrogative appears in this cell.',
'14a:4':'Rav Ashi restricts the other teaching to Torah scrolls; the cited baraita distinguishes general rolling, middle rolling and two rods, followed by Rabbi Eliezer son of Rabbi Tzadok’s Jerusalem scribal report. No explicit question occurs here; this is an alternative resolution, not a retraction of the first.',
'14a:5':'The two asymmetric proportion prohibitions, generic size question, Rabbi’s gevil six answer, klaf follow-up and ignorance answer are distinct. Klaf remains unanswered; no numerical alternative is inferred.',
'14a:6':'Narrator reports Rav Huna’s seventy scrolls and one success; Rav Aha bar Yaakov’s single calf-skin scroll and success; rabbis’ gaze and his death. Named people are narrative subjects, not speakers or position holders. No explicit question or maintained scholarly position is asserted in this narrative.',
'14a:7':'Two reported four-hundred achievements are addressed to different interlocutors. Rav Hamnuna and Rabbi Zeira each use דילמא, preserving hypothetical narrowing. The Deuteronomy phrase is nested scriptural wording; Rabbi Ami and Rabbi Yannai are reported actors, not speakers. No explicit interrogative is treated as a binary question.',
'14a:8':'מיתיבי opens the ark challenge completed at 14b:1. Length, width, height and six-handbreadth cubit are distinct. Rabbi Meir is identified retrospectively by דברי ר"מ at 14a:11; no attribution by proximity alone.',
'14a:9':'Tablet length, width, thickness and orientation precede explicit כמה, twelve-handbreadth answer, three remainder, one wall deduction and two for Torah scroll. Distinct quantitative premises are preserved rather than one coarse summary.',
'14a:10':'Quoted I Kings verse, מאי question, doubled restriction classification, inclusion principle and included Torah scroll are distinct; all remain inside the Rabbi Meir account. Scripture’s literal exclusive wording is separated from the hermeneutic inference.',
'14a:11':'Transition to width, כמה question, six occupied, three remaining, one for walls, two for clearance, and final דברי ר"מ marker are represented. The marker closes and attributes the preceding baraita account.',
'14a:12':'Rabbi Yehuda explicitly substitutes a five-handbreadth cubit; tablet dimensions, orientation, כמה calculation, twelve occupied, half remaining and one finger each wall are retained separately.',
'14a:13':'Width transition, כמה, six occupied, one-and-half remainder, half-handbreadth wall allowance with source-stated finger measures, one for pillars and Song of Songs quotation are separate. Numerical convention is not silently repaired.',
'14a:14':'Philistine box, I Samuel proof, Torah on box, Deuteronomy proof and outside-not-inside interpretation are distinct. These are Rabbi Yehuda’s continued account; no new interrogative occurs.',
'14a:15':'ומה אני מקיים is an explicit interpretive question. לרבות has its object only in 14b:1; a cross-segment claim and answer edge prevent an orphaned fragment or invented object.',
'14b:1':'Opening broken-tablet phrase completes Rabbi Yehuda’s baraita. The voice then changes to anonymous objection: six circumference assumption, three-to-one premise, middle-roll width problem and how-fit question. The opening is not misattributed to the anonymous challenge.',
'14b:2':'Rav Aha bar Yaakov gives one-direction rolling answer; anonymous tight-fit objection remains; Rav Ashi adds small upper roll. Neither answer is assigned to Rav himself, and the general size measure is not rejected.',
'14b:3':'Anonymous questions address Rabbi Yehuda’s pre-box placement and Rabbi Meir’s מצד interpretation. Board answer and side-within-not-between answer are reconstructions on their behalf, not direct quotations from either tanna.',
'14b:4':'Pillars question/outside answer, broken-tablet source question, proposed Rav Huna source, scriptural interpretive question and Rav Huna exposition are distinct. Proposed applicability is challenged by 14b:5–6, not silently retained as final proof.',
'14b:5':'ואידך means Rabbi Yehuda in this sequence. Anonymous allocation is distinct from Rabbi Yohanan transmitting Rabbi Shimon ben Yohai’s exposition. Name and all appellations are the object; the two rabbis are not interchangeable originators.',
'14b:6':'The reciprocal need question, affirmative concession, renewed source question, replacement Rav Yosef source, Deuteronomy quotation and recited teaching are distinct. Rav Yosef is a reciter; an unnamed earlier author is not invented. The earlier proposed proof is explicitly displaced.',
'14b:7':'ואידך returns to Rabbi Yehuda; anonymous source allocation, Resh Lakish exposition and nested God-to-Moses commendation are distinct. No question is voiced in this cell. The next baraita at 14b:8 begins a new ordering-of-books discussion, closing this local unit.'}
coverage=[]; inventory=[]
layers=j['required_layers']
for ref in CORE:
 sid=S[ref]['id']; found={l:[r['id'] for r in R if r['layer']==l and any(e['segment_id']==sid for e in r['evidence'])] for l in layers[:-1]}
 for layer in layers:
  ids=found.get(layer,[])
  if layer=='reconciliation':
   ids=[r['id'] for r in R if any(e['segment_id']==sid for e in r['evidence'])]
   rationale='Independent source omission reread: '+NOTES[ref]+' Rechecked voices, arithmetic clauses, conditions, quoted authorities and continuation joins against this exact source string.'
  elif ids:
   rationale=f'{layer} pass: '+NOTES[ref]
  else:
   rationale=f'Zero {layer} after source reread: '+NOTES[ref]
   if layer=='questions': rationale+=' No additional question is reconstructed merely to supply a question/answer pair.'
   if layer=='positions': rationale+=' Narrative observations do not establish a maintained normative or exegetical position.'
   if layer=='edges': rationale+=' No extra relation is inferred from adjacency alone.'
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
 inventory.append(dict(ref=S[ref]['ref'],segment_id=sid,observation=NOTES[ref],cell_record_counts={l:len(found.get(l,[])) for l in layers[:-1]},zero_cells=[l for l in layers[:-1] if not found[l]],uncertainties=[dict(record_id=r['id'],uncertainty=r['uncertainty']) for r in R if r['uncertainty'] and any(e['segment_id']==sid for e in r['evidence'])]))
p=dict(schema_version='2.0.0-production',tractate='Bava Batra',owner='L04-independent-source-only-bb040',epoch=1,source_sha256=j['source']['sha256'],protocol_sha256=j['common_documents'][0]['sha256'],schema_sha256=j['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/bb040_source_reader',model_id=None),records=R,coverage=coverage,open_tails=[])
freeze('independent_initial.json',p)
freeze('omission_inventory_initial.json',inventory)
freeze('bounded_source_packet.json',dict(core=[S[r] for r in CORE],fully_reviewed_context=[S[r] for r in CONTEXT],boundary_only_context=[S['14b:8']],source_metadata={k:raw.get(k) for k in ['title','versionTitle','versionSource','language','license']},attribution='Wikisource Talmud Bavli via Sefaria Export; CC-BY-SA, numeric version not asserted.'))
freeze('exposure_initial.json',dict(actual_start_utc='2026-12-03 20:38:36 UTC',capacity_probe_utc='2026-12-03 20:23:58 UTC',agent_id='/root/bb040_source_reader',model_id=None,neutral_job_sha256=sha(JOB.read_bytes()),authorized_dispatch='Exact-scope source-only authorization received from root after capacity probe; neutral job readiness flags superseded only by dispatch, not edited.',permitted_files=[dict(path=str(JOB),sha256=sha(JOB.read_bytes()))]+j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']],producer_or_prior_review_exposure=False,handoff_exposure=False,authority_contents_exposure=False,core_refs=j['core_refs'],core_segments=20,core_layer_cells=160,fully_reviewed_context_refs=['Bava Batra '+r for r in CONTEXT],boundary_only_context_refs=['Bava Batra 14b:8'],incidental_display_refs=['Bava Batra 13b:'+str(k) for k in range(1,12)]+['Bava Batra 14b:'+str(k) for k in range(9,13)]+['Bava Batra 15a:'+str(k) for k in range(1,18)],context_extra_credit=0,read_incident='A broad original-source display included 13b through 15a; only listed context was used for full local continuation review. Original source schema display was truncated; its hash was fully verified. One failed path read used resume_61126 typo and opened no file.',initial_method='Manually authored clause inventory; code locates exact quotes and constructs schema records. No producer labels, no semantic extraction heuristics.',scholarly_status='AI provisional, unreviewed, ml_eligible=false; no admission or human certification.'))
receipt=dict(phase='independent_initial_frozen_before_self_audit',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={n:sha((OUT/n).read_bytes()) for n in ['author_initial.py','independent_initial.json','omission_inventory_initial.json','bounded_source_packet.json','exposure_initial.json']},core_segments=20,core_cells=160,record_count=len(R),zero_credit_context=True)
freeze('INITIAL_FREEZE_RECEIPT.json',receipt)
print(json.dumps(dict(initial_frozen=True,records=len(R),cells=len(coverage),receipt_sha256=sha((OUT/'INITIAL_FREEZE_RECEIPT.json').read_bytes())),indent=2))
