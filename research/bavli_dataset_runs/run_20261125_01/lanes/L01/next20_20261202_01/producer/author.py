from pathlib import Path
import sys,datetime,collections
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
import runner as r
OUT=Path(__file__).resolve().parent
JOB=OUT.parents[1]/'bavli_bekhorot'
j,ss=r.load(JOB);state=r.current(JOB)
BASE='e485048c56fd9c25e5c843aaa61f93f304785b0b6120f0822c721fdb1774f360'
assert r.sha(r.encoded(state))==BASE
assert r.read(JOB/'OWNER.json')=={'owner':'/root/l01_bekhorot','epoch':2}
by={s['ref'].split(' ')[1]:s for s in ss.values()}
refs=['15b:'+str(n) for n in range(2,14)]+['16a:'+str(n) for n in range(1,9)]
pre='beh.next20.20261202.';rows=[]
def ev(ref,quote=None):
 t=by[ref]['text'];q=t if quote is None else quote;a=t.index(q)
 return dict(segment_id=by[ref]['id'],start_char=a,end_char=a+len(q),quote=q)
def add(k,layer,ref,content,links=(),unc=(),origin='source_paraphrase'):
 rs=[ref] if isinstance(ref,str) else ref
 x=dict(id=pre+k,layer=layer,evidence=[ev(v) for v in rs],content=content,links=[pre+v for v in links],uncertainty=list(unc),origin=origin);rows.append(x);return x
def claim(k,ref,text,holder,mode='asserted',conditions=(),status=None,unc=()):
 add(k,'claims',ref,dict(proposition=text,conditions=list(conditions),scope='Bekhorot '+ref+'; local offspring/redemption or substitution discussion, not later halakhic adjudication',assertion_mode=mode),unc=unc)
 add(k+'.p','positions',ref,dict(holder_candidates=[holder],claim_id=pre+k,question_id=None,conditions=list(conditions),local_status=status or mode+' locally; no later practical ruling inferred'),[k],unc)
def question(k,ref,text,conditions=()):
 add(k,'questions',ref,dict(formulation=text,question_origin='explicit',conditions=list(conditions),answer_set_status='partial'))
def edge(k,ref,a,b,rel):
 add(k,'edges',ref,dict(source_id=pre+a,target_id=pre+b,relation=rel,explicitness='source_explicit'),[a,b])
def attrib(k,ref,surface,role,candidates,scope,chain=(),unc=()):
 x=add(k,'attributions',ref,dict(surface=surface,role=role,candidates=candidates,scope=scope,transmission_chain=list(chain)),unc=unc);x['evidence']=[ev(ref,surface)]

for k,rr,title,boundary in [
 ('s1',refs[:7],'Offspring conceived before maternal redemption: holiness, fate and dedication','open_left'),
 ('s2',refs[7:16],'Contrasting sanctity regimes and Rav Huna’s response to inferred redemption','closed'),
 ('s3',['16a:5'],'Rav Huna’s alternate outside-slaughter reading','closed'),
 ('s4',refs[17:],'Post-redemption substitute: death ruling, objection and category distinction','open_right')]:
 add(k,'structure',rr,dict(title=title,primary=True,boundary=boundary,legacy_ids=[]))

question('q2','15b:2','In what conception/birth timing does the cited offspring prohibition after redemption apply?')
claim('c2h','15b:2','Applying the prohibition to offspring both conceived and born after redemption is rejected: those are offspring of animals compared to gazelle/deer.','Anonymous Gemara','rejected',['Conception and birth after maternal redemption'])
claim('c2a','15b:2','The cited prohibited offspring were conceived before maternal redemption and born afterward.','Anonymous Gemara',conditions=['Conception before maternal redemption','Birth after maternal redemption'])
claim('c2b','15b:2','Offspring born before maternal redemption are themselves sacred, beyond merely prohibited.','Anonymous Gemara',conditions=['Birth before maternal redemption'])
question('q3','15b:3','What is the source for holiness of the offspring in the preceding distinction?')
claim('c3o','15b:3','The baraita derives inclusion of offspring from זכר.','Anonymous baraita')
claim('c3t','15b:3','The baraita derives inclusion of substitution from נקבה.','Anonymous baraita')
question('q4','15b:4','How are offspring and substitutes of blemished animals included, beyond unblemished ones?')
claim('c4o','15b:4','אם זכר includes offspring of blemished animals.','Anonymous baraita')
claim('c4t','15b:4','אם נקבה includes substitutes of blemished animals.','Anonymous baraita')
question('q5','15b:5','What is to be done with the offspring born after maternal redemption?')
claim('c5a','15b:5','One unnamed view sanctifies the pre-redemption offspring for offering.','Unnamed view A',conditions=['Offspring before maternal redemption'],status='First reported alternative; unnamed and not assigned by order')
claim('c5b','15b:5','Another unnamed view sanctifies those offspring for grazing.','Unnamed view B',conditions=['Offspring before maternal redemption'],status='Other reported alternative; unnamed and not assigned by order')
question('q6','15b:6','What is to be done with offspring born after maternal redemption?')
claim('c6death','15b:6','Rav Huna directs enclosing the offspring in a chamber where they die.','רב הונא',conditions=['Conceived before maternal redemption; born after it'],status='Rav Huna ruling; challenged at16a3 and defended at16a4')
claim('c6offer','15b:6','They cannot be offered because they derive from rejected sanctity.','רב הונא',conditions=['The offspring governed by Rav Huna’s ruling'])
claim('c6redeem','15b:6','They cannot be redeemed because their sanctity lacks strength to attach to redemption proceeds.','רב הונא',conditions=['The offspring governed by Rav Huna’s ruling'])
claim('c7old','15b:7','The western report initially says to dedicate them near their redemption to the same sacrifice.','Western reporters in Rabbi Hanina’s name','retracted',status='Initial wording corrected to redemption of their mother')
question('q7red','15b:7','Does the initial wording imply that the offspring themselves are redeemable?')
claim('c7new','15b:7','The corrected western report in Rabbi Hanina’s name says to dedicate them to the same sacrifice near redemption of their mother.','רבי חנינא',conditions=['Near maternal redemption','Same sacrifice'],status='Corrected report wording; alternative procedure to Rav Huna')
question('q7why','15b:7','Why impose the reported procedure?')
claim('c7decree','15b:7','Rabbi Levi explains the decree by concern that one might raise successive herds from them.','רבי לוי',status='Reason supplied for the local decree; not a new ruling assigning the report to Levi')
question('q8','15b:8','Ravina asks Rav Sheshet whether one may dedicate them to whichever sacrifice one wishes.')
claim('c8no','15b:8','Rav Sheshet answers that they may not be dedicated to any sacrifice at will.','רב ששת',conditions=['Offspring under discussion','Changing to whichever sacrifice one wishes'])
question('q8why','15b:8','What is the reason for the restriction on changing sacrifice?')
claim('c8first','15b:8','The cited firstborn verse prevents dedicating a firstborn to whichever sacrifice one wishes.','Rav Sheshet’s reply citing verse')
claim('c8analogy','15b:8','The בשעריך–בשעריך comparison transfers that restriction from firstborn to these animals.','רב ששת')

A=['Permanent blemish preceded dedication'];B=['Dedication preceded permanent blemish, or initial temporary blemish later became permanent']
for k,ref,text,conditions in [
 ('c9first','15b:9','After redemption the animals are subject to firstborn obligations.',A+['After redemption']),
 ('c9gifts','15b:9','After redemption the animals are subject to priestly gifts.',A+['After redemption']),
 ('c9shear','15b:9','Shearing incurs no forty lashes, before or after redemption.',A+['Before or after redemption','Shearing']),
 ('c9work','15b:9','Working the animals incurs no forty lashes, before or after redemption.',A+['Before or after redemption','Working']),
 ('c9sub','15b:9','They do not effect substitution, before or after redemption.',A+['Before or after redemption']),
 ('c10mb','15b:10','Before redemption, sacrilegious misuse applies.',A+['Before redemption']),
 ('c10ma','15b:10','After redemption, sacrilegious misuse does not apply.',A+['After redemption']),
 ('c10off','15b:10','Their offspring are ordinary.',A),
 ('c10red','15b:10','The offspring may be redeemed while unblemished.',A+['Offspring unblemished']),
 ('c10ded','15b:10','They may be dedicated to whichever sacrifice one wishes.',A),
 ('c10gen','15b:10','They are generally like ordinary animals, with the stated obligation of valuation remaining.',A),
 ('c11first','15b:11','After redemption the animals are exempt from firstborn obligations.',B+['After redemption']),
 ('c11gifts','15b:11','After redemption the animals are exempt from priestly gifts.',B+['After redemption']),
 ('c11shear','15b:11','Shearing incurs forty lashes, before or after redemption.',B+['Before or after redemption','Shearing']),
 ('c11work','15b:11','Working the animals incurs forty lashes, before or after redemption.',B+['Before or after redemption','Working']),
 ('c11sub','15b:11','They effect substitution, before or after redemption.',B+['Before or after redemption']),
 ('c12mb','15b:12','Before redemption, sacrilegious misuse applies.',B+['Before redemption']),
 ('c12ma','15b:12','After redemption, sacrilegious misuse does not apply.',B+['After redemption']),
 ('c12off','15b:12','Their offspring are sacred.',B),
 ('c12red','15b:12','The offspring are not redeemed while unblemished.',B+['Offspring unblemished']),
 ('c12ded','15b:12','They may not be dedicated to whichever sacrifice one wishes.',B),
 ('c12gen','15b:12','They are generally like sacred animals, with only the stated permission of eating.',B),
 ]:
 claim(k,ref,text,'Anonymous supporting baraita',conditions=conditions,status='Baraita rule; offspring wording and inferred exceptions examined at16a2–4',unc=['The offspring subclauses are read with the surrounding maternal-redemption discussion; no additional birth-time category is silently supplied.'] if k in ['c10off','c10red','c10ded','c12off','c12red','c12ded'] else ())
claim('c13out','15b:13','The opening generalization includes exemption for slaughtering these animals outside.','Anonymous Gemara',conditions=A)
claim('c1milk','16a:1','The concluding generalization includes the restriction on חלבו, read here as milk in the retained-sanctity regime.','Anonymous Gemara',conditions=B,unc=['The unpointed noun חלבו is preserved; milk is a contextual reading, not supplied vocalization or a new manuscript claim.'])
rows[-2]['evidence']=[ev('15b:13'),ev('16a:1')];rows[-1]['evidence']=[ev('15b:13'),ev('16a:1')]
claim('c2red','16a:2','The restriction to unblemished offspring suggests that blemished offspring are redeemable.','Anonymous Gemara','challenged',['Inference from baraita wording'],status='Inference challenged against Rav Huna and denied in his answer at16a4')
claim('c2same','16a:2','The restriction on arbitrary sacrifice suggests dedication to the same sacrifice is possible.','Anonymous Gemara','challenged',['Inference from baraita wording'],status='Inference challenged against Rav Huna; wording explained by parallel construction at16a4')
question('q16_3','16a:3','How can offspring be dedicated to the same sacrifice and redeemed upon blemish; does this refute Rav Huna?')
claim('c4no','16a:4','The reply on Rav Huna’s behalf denies redemption even for blemished offspring.','Rav Huna as reconstructed by Gemara',conditions=['Offspring governed by Rav Huna’s ruling','Even blemished'],status='אמר לך reply; attributed reconstruction, not separately attested direct speech')
claim('c4redword','16a:4','The unblemished wording of the final clause follows the opening clause’s wording and does not establish the proposed exception.','Rav Huna as reconstructed by Gemara',status='Answer rejecting inference; no retraction of Rav Huna')
claim('c4dedword','16a:4','The phrase whichever sacrifice in the final clause follows the matching opening clause’s wording.','Rav Huna as reconstructed by Gemara',status='Answer blocking inference from parallel phrasing')
claim('c5exempt','16a:5','The cited Mishnah reading exempts outside slaughter.','Quoted Mishnah',conditions=['Disqualified consecrated animals under discussion'],status='Printed lemma retained beside alternate reading')
claim('c5liable','16a:5','Rav Huna recites liable instead, applying it to eye-film blemishes under Rabbi Akiva.','רב הונא',conditions=['Eye-film blemish','Rabbi Akiva’s position'],status='Alternate transmitted reading with restricted setting; not replacement of printed exemption')
claim('c5altar','16a:5','Rabbi Akiva holds that if the animals ascended the altar, they do not descend.','רבי עקיבא',conditions=['The animals with the specified blemish ascended the altar'],status='Quoted supporting principle for Rav Huna’s setting')
claim('c6sub','16a:6','The cited lemma permits effecting substitution both before and after redemption.','Quoted Mishnah',conditions=B+['Before or after redemption'])
claim('c6die','16a:6','Rav Nahman reports Rabbah bar Avuha that its substitute made after redemption dies.','רבה בר אבוה',conditions=['Substitute made after redemption'],status='Transmitted ruling challenged by Rav Amram and defended by Abaye')
claim('c6notraise','16a:6','The substitute cannot be offered because it derives from rejected sanctity.','Rav Nahman reporting Rabbah bar Avuha',conditions=['Post-redemption substitute'])
claim('c6notred','16a:6','The substitute cannot be redeemed because its sanctity cannot attach to redemption proceeds.','Rav Nahman reporting Rabbah bar Avuha',conditions=['Post-redemption substitute'])
question('q7eat','16a:7','Rav Amram objects: why not let the owners eat it with a blemish, as with substitutes of firstborn and tithe?')
claim('c7sub','16a:7','The cited Mishnah treats substitutes of firstborn and tithe like firstborn and tithe.','Mishnah cited by Rav Amram',conditions=['Substitutes of firstborn or tithe'])
claim('c7desc','16a:7','The cited rule extends to their offspring and descendants indefinitely.','Mishnah cited by Rav Amram',conditions=['Offspring and subsequent descendants of those substitutes'])
claim('c7eat','16a:7','Those animals may be eaten by their owners when blemished.','Mishnah cited by Rav Amram',conditions=['Firstborn/tithe substitutes and descendants','Blemish'])
claim('c8class','16a:8','Abaye distinguishes the substitutes by the name of their respective source category.','אביי',status='Answer begins here and continues at16a9; no scope expansion')
claim('c8orig','16a:8','Firstborn and tithe may be eaten by their owners with blemishes.','אביי',conditions=['Firstborn or tithe','Blemish'])
claim('c8subs','16a:8','Their substitutes retain that category and may likewise be eaten with blemishes.','אביי',conditions=['Substitutes of firstborn or tithe','Blemish'],status='First limb of distinction; contrary sacred-substitute limb continues16a9')

voices={
 '15b:2':('Quoted Mishnah and anonymous Gemara','Timing question, rejected scenario and accepted distinction'),
 '15b:3':('Anonymous Gemara citing baraita','Source question and offspring/substitution derivations'),
 '15b:4':('Baraita','Extension to blemished offspring and substitutes'),
 '15b:5':('Anonymous Gemara reporting two unnamed views','Question and pre-redemption disagreement'),
 '15b:6':('Anonymous question; Rav Huna','Death ruling and two blocked alternatives'),
 '15b:7':('Western reporters in Rabbi Hanina’s name; anonymous correction; Rabbi Levi','Corrected maternal-redemption wording and decree rationale'),
 '15b:8':('Ravina asks Rav Sheshet; Rav Sheshet replies','Changing sacrifice question, denial and firstborn analogy'),
 '15b:9':('Anonymous introduction and supporting baraita','Earlier permanent blemish regime'),
 '15b:10':('Supporting baraita','Misuse timing and offspring consequences in earlier-blemish regime'),
 '15b:11':('Supporting baraita','Earlier sanctity regime and temporary-then-permanent blemish'),
 '15b:12':('Supporting baraita','Misuse timing, sacred offspring and retained restrictions'),
 '15b:13':('Anonymous Gemara','Opening generalization interpreted; final one continues next amud'),
 '16a:1':('Anonymous Gemara continuation','Final generalization includes חלבו'),
 '16a:2':('Anonymous Gemara citing baraita','Two implications drawn from restrictive wording'),
 '16a:3':('Anonymous Gemara','Challenge to Rav Huna'),
 '16a:4':('Anonymous Gemara reconstructing Rav Huna’s answer','No redemption even blemished; parallel phrasing blocks implications'),
 '16a:5':('Quoted Mishnah; Rav Huna; Rabbi Akiva cited','Exemption versus conditional alternate liability reading'),
 '16a:6':('Quoted Mishnah; Rav Nahman reporting Rabbah bar Avuha','Post-redemption substitute dies, with rejected alternatives'),
 '16a:7':('Rav Amram citing Mishnah','Objection via firstborn/tithe substitutes and descendants'),
 '16a:8':('Abaye','Category distinction, first limb; second limb in16a9')}
for ref,(voice,role) in voices.items():add('u'+ref.replace(':','_'),'utterances',ref,dict(textual_voice=voice,discourse_role=role,composition='composite'))
for k,ref,surface,role,cand,scope,chain,unc in [
 ('a3','15b:3','דתנו רבנן','collective',['Anonymous baraita'],'Offspring/substitution verse exposition',[],[]),
 ('a5a','15b:5','איכא למאן דאמר קדשי ליקרב','anonymous',[],'Offering alternative',[],['No named holder assigned']),
 ('a5b','15b:5','ואיכא למאן דאמר קדשי לרעייה','anonymous',[],'Grazing alternative',[],['No named holder assigned']),
 ('a6','15b:6','רב הונא','speaker',['רב הונא'],'Offspring death ruling',[],[]),
 ('a7w','15b:7','אמרי במערבא','collective',['Unnamed western reporters'],'Report in Rabbi Hanina’s name',['Unnamed western reporters','רבי חנינא'],[]),
 ('a7h','15b:7','רבי חנינא','quoted_authority',['רבי חנינא'],'Corrected maternal-redemption procedure',['Unnamed western reporters','רבי חנינא'],[]),
 ('a7l','15b:7','רבי לוי','speaker',['רבי לוי'],'Herd-raising decree rationale',[],[]),
 ('a8r','15b:8','רבינא','speaker',['רבינא'],'Question to Rav Sheshet',[],[]),
 ('a8s','15b:8','רב ששת','speaker',['רב ששת'],'Named recipient and inferred speaker of replies',[],['Reply attribution follows explicit question to Rav Sheshet; no identity normalization beyond printed name']),
 ('a9s','15b:9','רב ששת','quoted_authority',['רב ששת'],'The baraita is introduced as supporting him, not authored by him',[],[]),
 ('a16_3','16a:3','רב הונא','quoted_authority',['רב הונא'],'Target of proposed refutation',[],[]),
 ('a16_4','16a:4','אמר לך רב הונא','quoted_authority',['רב הונא'],'Reconstructed reply on his behalf',[],['אמר לך is dialectical reconstruction']),
 ('a16_5h','16a:5','רב הונא','speaker',['רב הונא'],'Alternate liability reading',[],[]),
 ('a16_5k','16a:5','דר"ע','quoted_authority',['רבי עקיבא'],'If ascended, do not descend principle',[],['Abbreviation expanded conventionally in this local tannaitic citation']),
 ('a16_6n','16a:6','ר"נ','transmitter',['רב נחמן'],'Reports Rabbah bar Avuha',['רב נחמן','רבה בר אבוה'],['Abbreviation corroborated by explicit רב נחמן at16a10 context']),
 ('a16_6r','16a:6','רבה בר אבוה','quoted_authority',['רבה בר אבוה'],'Post-redemption substitute dies',['רב נחמן','רבה בר אבוה'],[]),
 ('a16_7','16a:7','רב עמרם','speaker',['רב עמרם'],'Objection using cited Mishnah',[],[]),
 ('a16_8','16a:8','אביי','speaker',['אביי'],'Category-based answer continuing16a9',[],[])]:attrib(k,ref,surface,role,cand,scope,chain,unc)

for k,ref,a,b,rel in [
 ('e2a','15b:2','c2a','q2','answer'),('e2h','15b:2','c2a','c2h','correction'),('e2b','15b:2','c2b','c2a','distinction'),
 ('e3','15b:3','c3o','q3','answer'),('e4o','15b:4','c4o','q4','answer'),('e4t','15b:4','c4t','q4','answer'),
 ('e5','15b:5','c5a','c5b','distinction'),('e6','15b:6','c6death','q6','answer'),('e6o','15b:6','c6offer','c6death','support'),('e6r','15b:6','c6redeem','c6death','support'),
 ('e7q','15b:7','q7red','c7old','objection'),('e7c','15b:7','c7new','c7old','correction'),('e7why','15b:7','c7decree','q7why','answer'),
 ('e8a','15b:8','c8no','q8','answer'),('e8why','15b:8','c8analogy','q8why','answer'),('e8first','15b:8','c8first','c8analogy','support'),('e8support','15b:8','c8analogy','c8no','support'),
 ('e12support',['15b:9','15b:12'],'c12ded','c8no','support'),('e13','15b:13','c13out','c10gen','qualification'),('e1',['15b:13','16a:1'],'c1milk','c12gen','qualification'),
 ('e16_2r','16a:2','c2red','c12red','qualification'),('e16_2d','16a:2','c2same','c12ded','qualification'),('e16_3','16a:3','q16_3','c6death','objection'),
 ('e16_4','16a:4','c4no','q16_3','answer'),('e16_4r','16a:4','c4redword','c2red','objection'),('e16_4d','16a:4','c4dedword','c2same','objection'),
 ('e16_5','16a:5','c5liable','c5exempt','distinction'),('e16_5k','16a:5','c5altar','c5liable','support'),
 ('e16_6o','16a:6','c6notraise','c6die','support'),('e16_6r','16a:6','c6notred','c6die','support'),('e16_7','16a:7','q7eat','c6die','objection'),('e16_7s','16a:7','c7eat','q7eat','support'),
 ('e16_8','16a:8','c8class','q7eat','answer'),('e16_8s','16a:8','c8orig','c8subs','analogy')]:edge(k,ref,a,b,rel)

# Observations are manually supplied per source core; record lists are serialization, not extraction.
notes={
 '15b:2':'Checked timing separately: both events after redemption rejected, conception before/birth after accepted, birth before sacred. Opening milk phrase retained as lemma; no new milk argument supplied. No named authority in this anonymous analysis.',
 '15b:3':'Checked both independent verse inclusions, offspring and substitution; source question retained. Anonymous baraita, no named sage or inferred identification.',
 '15b:4':'Checked two additional אם inclusions for blemished offspring/substitutes. Explicit extension question retained. Anonymous baraita continuation, no separate named attribution.',
 '15b:5':'Checked repeated after-redemption question and distinct prior-redemption offering/grazing alternatives. Both holders stay unnamed; no assignment by order or false single outcome.',
 '15b:6':'Checked Rav Huna’s death disposition plus separate impossibility of offering and redemption. Neither blocked option becomes a maintained position. Later challenge16a3–4 read and linked.',
 '15b:7':'Checked initial wording and explicit correction to maternal redemption, western→Hanina transmission, Levi’s decree reason, and both questions. Do not merge initial offspring redemption with corrected procedure.',
 '15b:8':'Checked Ravina question, Rav Sheshet reply, reason question, firstborn verse and בשעריך analogy. Recipient/reply inference disclosed. No unsupported change to named Ravina despite chronology.',
 '15b:9':'Checked firstborn and gifts independently; shearing and working separately; no lashes is not permission. Before/after redemption applies to these acts and substitution; firstborn/gifts follows redeemed introduction. No explicit question occurs.',
 '15b:10':'Checked misuse before/after separately, ordinary offspring, unblemished redemption, arbitrary-sacrifice dedication and valuation exception. No explicit question or named authority in this baraita continuation; offspring temporal scope qualified.',
 '15b:11':'Checked two ways to prior bodily sanctity, firstborn/gifts exemptions, lashes for shearing/work, substitution before/after. Contrasts15b9; no explicit question or named authority in this clause.',
 '15b:12':'Checked misuse timing independently, sacred offspring, unblemished nonredemption, dedication restriction and eating-only exception. Supporting relation to Sheshet explicit in15b9. No new question/named speaker in clause; inferred exceptions later challenged.',
 '15b:13':'Checked opening generalization outside-slaughter exemption and unfinished final generalization joined16a1. Neither lemma is a new named attribution or explicit interrogative question.',
 '16a:1':'Checked exact one-word completion חלבו with15b13. Contextual milk reading marked uncertainty; no invented pointing. No separate named authority or question. Joined structure and evidence preserve amud continuation.',
 '16a:2':'Checked two inferred exceptions, blemished redemption and same-sacrifice dedication. Claims marked challenged because16a4 blocks wording inferences. No explicit named speaker or independent question here.',
 '16a:3':'Checked explicit practical challenge and suggested refutation of Rav Huna; question does not create an endorsed refutation. No separate affirmative claim or position extracted from interrogative alone.',
 '16a:4':'Checked even-blemished nonredemption and both parallel-wording answers. אמר לך is reconstructed reply, not direct historical utterance or retraction. No separate new question occurs.',
 '16a:5':'Checked printed exemption, alternate Rav Huna liability, eye-film condition and Rabbi Akiva altar rule separately. No universal liability or supersession of printed lemma. No explicit question in segment.',
 '16a:6':'Checked pre/post-redemption substitution lemma, Nahman→Rabbah bar Avuha transmission, death, and separate offering/redemption obstacles. מאי טעמא/היכי ליעביד supply explicit reason inquiry, not a silent omitted question.',
 '16a:7':'Checked Amram objection, cited firstborn/tithe substitutes, offspring/descendants and blemished owner consumption separately. Hypothetical extension to other sacred substitutes remains question; no positive ruling invented.',
 '16a:8':'Checked Abaye’s category distinction and firstborn/tithe limb. Read16a9–14: other sacred substitutes require redemption but cannot transfer it, followed by proof alternatives. Core ends mid-answer, open tail retained; no credit for context. No new explicit question here.'}
question('q16_6','16a:6','Why must the post-redemption substitute die; what other disposition is available?')
edge('e16_6reason','16a:6','c6notraise','q16_6','answer');edge('e16_6reason2','16a:6','c6notred','q16_6','answer')
cov=[];obs=[]
for ref in refs:
 for layer in r.LAYERS:
  ids=[x['id'] for x in rows if x['layer']==layer and any(e['segment_id']==by[ref]['id'] for e in x['evidence'])]
  rationale=notes[ref]+' Pass='+layer+'. '+('Source-specific omission reread found no additional missing record for this core after the listed distinctions; reconciliation observation is separate from independent review.' if layer=='reconciliation' else ('Source-anchored records listed.' if ids else 'No additional '+layer+' record warranted after this specific pass; source observations above delimit what is and is not asserted.'))
  cov.append(dict(segment_id=by[ref]['id'],layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
  obs.append(dict(segment_id=by[ref]['id'],ref=by[ref]['ref'],layer=layer,source_evidence=ev(ref),observation=rationale,record_ids=ids,uncertainties=[u for x in rows if x['id'] in ids for u in x['uncertainty']]))
tail='Bekhorot 16a:8 Abaye answer continues16a:9; context16a:9–14 read, not extracted in exact20 proposal.'
p=dict(schema_version=r.VERSION,tractate=j['tractate'],owner='/root/l01_bekhorot',epoch=2,execution=dict(route='interactive_agent',agent_id='/root',model_id=None),records=rows,coverage=cov,open_tails=state['open_tails']+[pre+'s1',pre+'s4'],**{k:j[k] for k in ['source_sha256','schema_sha256','protocol_sha256']})
result=r.validate_apply(state,p,ss,j)
assert r.sha(r.encoded(r.current(JOB)))==BASE
r.immutable(OUT/'PROPOSAL.json',r.encoded(p))
r.immutable(OUT/'PRODUCTION_OBSERVATIONS.json',r.encoded(dict(kind='producer_source_specific_all8pass_observations_not_independent_review',core_refs=[by[v]['ref'] for v in refs],context_read=['Bekhorot 15b:1']+['Bekhorot 16a:'+str(n) for n in range(9,16)],observations=obs,independent_reader_findings_seen=False)))
r.immutable(OUT/'DEPENDENCIES.json',r.encoded(dict(base_snapshot_sha256=BASE,existing_record_dependencies=[],same_proposal_links={x['id']:x['links'] for x in rows if x['links']},open_tail=tail,supersedes=[],canonical_mutation=False)))
r.immutable(OUT/'VALIDATION.json',r.encoded(dict(status='DETACHED_VALIDATE_APPLY_PASS',proposal_sha256=r.sha(r.encoded(p)),records=len(rows),records_by_layer=dict(collections.Counter(x['layer'] for x in rows)),core_count=20,coverage_cells=len(cov),base_unchanged=True,canonical_promotion=False,ml_eligible=False)))
r.immutable(OUT/'FREEZE.json',r.encoded(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),producer='/root',owner='/root/l01_bekhorot',epoch=2,independent_reader_findings_seen=False,files={v.name:r.sha(v.read_bytes()) for v in OUT.glob('*') if v.is_file() and v.name!='FREEZE.json'})))
print(r.encoded(r.read(OUT/'VALIDATION.json')).decode());print('FREEZE',r.sha((OUT/'FREEZE.json').read_bytes()))
