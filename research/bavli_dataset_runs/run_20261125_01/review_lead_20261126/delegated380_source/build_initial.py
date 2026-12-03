import json, hashlib, re
from pathlib import Path
import jsonschema

OUT=Path(__file__).resolve().parent
JOB=OUT.parent/'jobs/bavli_horayot_next380.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
job=json.loads(JOB.read_text(encoding='utf-8-sig'))
assert sha(JOB.read_bytes())=='6289c2de19b68ec155c6aa6f1ecbe45acf630d295cc2fe698460e8bcbf2e8f81'
source=json.loads(Path(job['source']['path']).read_text(encoding='utf-8-sig'))
assert sha(Path(job['source']['path']).read_bytes())==job['source']['sha256']
for d in job['common_documents']: assert sha(Path(d['path']).read_bytes())==d['sha256']
def coord(ref):
    d,s,n=re.search(r'(\d+)([ab]):(\d+)',ref).groups()
    return (2*int(d)-2+(s=='b'),int(n)-1)
def sid(ref):
    i,j=coord(ref)
    return 'seg_'+sha('|'.join(['Horayot',source['versionTitle'],str(i),str(j)]).encode())[:20]
texts={r:source['text'][coord(r)[0]][coord(r)[1]] for r in job['minimum_context_refs']}
for c in job['source_coordinates']:
    assert list(coord(c['ref']))==c['source_index']
    assert sha(texts[c['ref']].encode())==c['text_sha256']
records=[]; units={}; notes={}; structures={}
def ev(ref,start=0,end=None):
    t=texts[ref]; end=len(t) if end is None else end
    return dict(segment_id=sid(ref),start_char=start,end_char=end,quote=t[start:end])
def rec(id,layer,evidence,content,origin='source_paraphrase',uncertainty=None,links=None):
    r=dict(id=id,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=uncertainty or [],links=links or [])
    records.append(r); return id
def block(ref,title,note,entries):
    # Entries: key, exact start marker, kind(c/q/n), voice, English proposition/formulation, optional metadata.
    ref='Horayot '+ref; notes[ref]=note
    structures[ref]=rec('h380.s.'+ref.split()[1].replace(':','.'),'structure',[ev(ref)],dict(title=title,primary=True,boundary='closed',legacy_ids=[]))
    t=texts[ref]; starts=[]; cursor=0
    for entry in entries:
        p=t.index(entry[1],cursor); starts.append(p); cursor=p+len(entry[1])
    for ix,entry in enumerate(entries):
        key,marker,kind,voice,meaning,*rest=entry; meta=rest[0] if rest else {}
        end=starts[ix+1] if ix+1<len(starts) else len(t)
        evidence=[ev(ref,starts[ix],end)]
        unc=meta.get('unc',[])
        u=rec('h380.u.'+key,'utterances',evidence,dict(textual_voice=voice,discourse_role=meta.get('role',{'q':'question/challenge','n':'narrative','c':'assertion/exposition'}[kind]),composition=meta.get('composition','atomic')),uncertainty=unc)
        units[key]={'u':u,'ev':evidence,'ref':ref}
        if voice!='anonymous':
            candidates=meta.get('candidates',[voice]); chain=meta.get('chain',[])
            a=rec('h380.a.'+key,'attributions',evidence,dict(surface=meta.get('surface',marker),role=meta.get('attr_role','speaker'),candidates=candidates,scope=meaning,transmission_chain=chain),origin='editorial_inference' if meta.get('inferred') else 'source_paraphrase',uncertainty=unc,links=[u])
            if chain:
                rec('h380.at.'+key,'attributions',evidence,dict(surface=marker,role='transmitter',candidates=chain[:-1],scope=meaning,transmission_chain=chain),links=[u,a])
        else:
            rec('h380.a.'+key,'attributions',evidence,dict(surface=marker,role='anonymous',candidates=[],scope=meaning,transmission_chain=[]),links=[u])
        conditions=meta.get('conditions',[])
        if kind=='q':
            q=rec('h380.q.'+key,'questions',evidence,dict(formulation=meaning,question_origin='explicit',conditions=conditions,answer_set_status=meta.get('answer_status','partial')),uncertainty=unc,links=[u]); units[key]['q']=q
        else:
            c=rec('h380.c.'+key,'claims',evidence,dict(proposition=meaning,conditions=conditions,scope=meta.get('scope','Local narrative/exegesis; no independent practical-halakhic ruling inferred.'),assertion_mode=meta.get('mode','asserted')),uncertainty=unc,links=[u]); units[key]['c']=c
            if kind=='c':
                p=rec('h380.p.'+key,'positions',evidence,dict(holder_candidates=meta.get('candidates',[] if voice=='anonymous' else [voice]),claim_id=c,question_id=None,conditions=conditions,local_status=meta.get('status','Locally asserted; no later practical ruling inferred.')),uncertainty=unc,links=[c]);units[key]['p']=p

block('10a:20','Learning, poverty, and appointment','Speakers inherited from 10a:19: Rabban Gamaliel questions Rabbi Yehoshua; Yehoshua names two students. Appointment intention belongs to narrative Gamaliel; names are not rival opinions.',[
 ('boatq','אמר ליה','q','Rabban Gamaliel','With so much knowledge, why are you traveling by ship?',{'inferred':True,'unc':['Speaker recovered from dialogue in 10a:19; no explicit name in this clause.']}),
 ('students','א"ל עד','n','Rabbi Yehoshua','The two students Rabbi Eleazar Hisma and Rabbi Yohanan ben Gudgada can calculate sea drops yet lack food and clothing.',{'inferred':True,'composition':'composite','unc':['Hyperbolic or literal capacity is not resolved; retain the narrative report.']}),
 ('appoint','נתן דעתו','n','anonymous','Rabban Gamaliel decided to appoint the two students to leadership.')])
block('10a:21','Summons and leadership','Narrative continuation from 10a:20; sentence continues in 10b:1. First summons refused, second accepted; no motive assigned.',[
 ('summon','כשעלה','n','anonymous','After returning he summoned them; they did not come; after another summons they came.',{'composition':'composite'}),
 ('power','אמר להם','q','Rabban Gamaliel','Do you suppose I am giving you authority?',{'inferred':True,'unc':['Rhetorical question completed by 10b:1; speaker inherited from narrative.']})])
block('10b:1','Leadership as service','Completes Gamaliel’s rhetorical question across page boundary. Scriptural citation is supporting quotation, not a separate contemporary speaker.',[
 ('service','עבדות','c','Rabban Gamaliel','I am giving you servitude.',{'inferred':True}),
 ('serviceverse','שנאמר','c','quoted biblical elders','The cited verse recommends becoming a servant to this people today.',{'attr_role':'quoted_authority','conditions':['Quoted biblical counsel; application to appointment is made by Gamaliel.']})])
block('10b:2','A fortunate generation','ריב"ז is retained as surface abbreviation; conventional expansion Rabbi Yohanan ben Zakkai is marked. Separate rhetorical inferences from the base blessing.',[
 ('fortunate','ת"ר','c','Rabbi Yohanan ben Zakkai','Fortunate is the generation whose leader brings an offering for his inadvertent sin.',{'surface':'אמר ריב"ז','chain':['anonymous baraita','Rabbi Yohanan ben Zakkai'],'unc':['ריב"ז expanded conventionally; source prints abbreviation.'],'conditions':['The leader brings a sacrifice for inadvertent wrongdoing.']}),
 ('ordinary','אם נשיא','q','Rabbi Yohanan ben Zakkai','If the leader brings an offering, what need is there to say of an ordinary person?',{'conditions':['Rhetorical a-fortiori implication, not an explicit ordinary-person ruling.']}),
 ('intentional','ואם על','q','Rabbi Yohanan ben Zakkai','If he brings an offering for inadvertence, what need is there to say regarding his intentional wrongdoing?',{'conditions':['Rhetorical response to intentional sin; no claim of a sin offering for intentional sin.']})])
block('10b:3','Objection to אשר inference','Rava son of Rabbah is neither Rav nor unqualified Rava. The response is anonymous and narrows the exegetical basis.',[
 ('asherq','מתקיף','q','Rava son of Rabbah','Would other verses using אשר, including Jeroboam’s sin, also imply a fortunate generation?',{'composition':'composite'}),
 ('asheranswer','שאני הכא','c','anonymous','Here the verse changes its wording; this distinguishes the fortunate-generation interpretation.',{'status':'Local answer to objection; not a general equivalence of אשר and אשרי.'})])
block('10b:4','First interpretation of Ecclesiastes','The two valuations are later replaced by Rava in 10b:5, not harmonized as equivalent readings.',[
 ('ecclintro','דרש','q','Rav Nahman bar Rav Hisda','How is Ecclesiastes 8:14 interpreted?',{'role':'exegetical prompt'}),
 ('righteous1','אשריהם','c','Rav Nahman bar Rav Hisda','Fortunate are righteous people who receive in this world what the wicked receive in the world to come.',{'status':'Proposed exposition challenged and replaced by Rava in 10b:5.'}),
 ('wicked1','אוי להם','c','Rav Nahman bar Rav Hisda','Woe to wicked people who receive in this world what the righteous receive in the world to come.',{'status':'Part of initial interpretation replaced in 10b:5.'})])
block('10b:5','Rava’s replacement interpretation','Rava objects to treating deprivation in this world as the righteous person’s desirable lot; he changes world-to-come references to this-world comparisons.',[
 ('two_worlds','אמר רבא אטו','q','Rava','Would righteous people dislike enjoying both worlds?'),
 ('righteous2','אלא אמר','c','Rava','Fortunate are righteous people who receive in this world what the wicked receive in this world.',{'status':'Replacement interpretation introduced by אלא.'}),
 ('wicked2','אוי להם','c','Rava','Woe to wicked people who receive in this world what the righteous receive in this world.',{'status':'Second half of Rava’s replacement interpretation.'})])
block('10b:6','Narrative illustration of Rava','Rav Pappa and Rav Huna son of Rav Yehoshua are visitors/respondents. Rava asks and applies the verse. No dispute among these names.',[
 ('visit','רב פפא','n','anonymous','Rav Pappa and Rav Huna son of Rav Yehoshua came before Rava.'),
 ('studyq','אמר להו','q','Rava','Have you established/studied the specified tractates?',{'unc':['אוקימתון nuance left open; tractates not named.']}),
 ('studya','אמרו ליה אין','c','Rav Pappa and Rav Huna son of Rav Yehoshua','Yes, they answered regarding the tractates.',{'candidates':['Rav Pappa','Rav Huna son of Rav Yehoshua'],'attr_role':'collective'}),
 ('wealthq','איעתריתו','q','Rava','Have you become somewhat wealthy?'),
 ('wealtha','אמרו ליה אין דזבנן','c','Rav Pappa and Rav Huna son of Rav Yehoshua','Yes; they bought a small plot of land.',{'candidates':['Rav Pappa','Rav Huna son of Rav Yehoshua'],'attr_role':'collective'}),
 ('apply','קרי עלייהו','c','Rava','He applied to them the blessing of righteous people receiving this-world prosperity.',{'inferred':True,'status':'Narrative application supporting 10b:5.'})])
block('10b:7','First Hosea analogy','Rabbah bar bar Hana transmits Rabbi Yohanan. The two Passover eaters’ classifications are challenged in 10b:8; this is not retained as a settled classification of a wicked person.',[
 ('hoseaq','אמר רבה','q','Rabbi Yohanan','What is meant by Hosea’s straight ways in which righteous walk and transgressors stumble?',{'chain':['Rabbah bar bar Hana','Rabbi Yohanan'],'role':'exegetical prompt'}),
 ('passoverframe','משל לשני','n','Rabbi Yohanan','Two people roast their Passover offerings; one eats for the commandment and one for gluttonous eating.',{'composition':'composite','inferred':True}),
 ('passovergood','זה שאכלו לשום מצוה','c','Rabbi Yohanan','The one eating for the commandment exemplifies righteous people walking in the ways.',{'conditions':['Passover offering eaten for the commandment.'],'status':'Part of initial analogy challenged in 10b:8.'}),
 ('passoverbad','זה שאכלו לשום אכילה','c','Rabbi Yohanan','The one eating gluttonously exemplifies transgressors stumbling.',{'conditions':['Passover offering eaten as אכילה גסה.'],'status':'Classification challenged by Resh Lakish and analogy replaced.'})])
block('10b:8','Resh Lakish challenges and replaces analogy','Resh Lakish distinguishes lack of optimal performance from wickedness; his replacement analogy is itself rejected as two ways in 10b:9.',[
 ('wickedq','א"ל ריש','q','Resh Lakish','Do you call the gluttonous eater wicked?'),
 ('notbest','נהי','c','Resh Lakish','Even if he does not perform the commandment optimally, he still eats the Passover offering.',{'conditions':['The previously described gluttonous eating.'],'status':'Objection to labeling the eater a transgressor.'}),
 ('wivesframe','אלא משל','n','Resh Lakish','Two people each have wife and sister at home; one encounters his wife, the other his sister.',{'composition':'composite'}),
 ('wifegood','זה שנזדמנה לו אשתו','c','Resh Lakish','Encountering his wife represents righteous walking.',{'conditions':['Wife encountered.'],'status':'Proposed replacement analogy rejected for noncomparability in 10b:9.'}),
 ('sisterbad','וזה שנזדמנה','c','Resh Lakish','Encountering his sister represents transgressors stumbling.',{'conditions':['Sister encountered.'],'status':'Proposed replacement analogy rejected for noncomparability in 10b:9.'})])
block('10b:9','Single-way comparability and Lot','Anonymous editorial voice rejects two different paths and substitutes one event with opposed intentions. No unmarked assignment to Yohanan or Resh Lakish.',[
 ('samewayq','מי דמי','q','anonymous','Are the cases comparable, when the verse requires one way but the wife/sister analogy has two ways?'),
 ('lotframe','אלא משל','n','anonymous','A replacement analogy concerns Lot and his two daughters.'),
 ('daughters','הן שנתכוונו','c','anonymous','The daughters intended a commandment and exemplify righteous walking.',{'conditions':['Intent assigned within the Lot narrative.'],'status':'Locally maintained analogy; subsequent challenges target Lot’s intent/responsibility.'}),
 ('lotbad','הוא שנתכוון','c','anonymous','Lot intended a transgression and exemplifies transgressors stumbling.',{'status':'Challenged in 10b:10 and 10b:12; defended by exegesis and responsibility for second-night drinking.'})])
block('10b:10','Challenge to Lot’s intention','Question challenges the asymmetric intention assignment. Rabbi Yohanan’s answer concerns the verse; its textual evidence follows in 10b:11.',[
 ('lotintentq','ודלמא','q','anonymous','Perhaps Lot too intended a commandment?'),
 ('lotverse','א"ר יוחנן','c','Rabbi Yohanan','The whole verse is expounded with reference to transgression.',{'status':'Answer supported by phrase associations in 10b:11.'})])
block('10b:11','Phrase associations supporting sexual intent','Five quoted associations continue Yohanan’s exposition. Preserve the source’s citation anomaly (Genesis 34:4 paired with Samson wording) exactly; do not silently correct it.',[
 ('lift','(בראשית יג','c','Rabbi Yohanan','Lot’s וישא is associated with the lifting of his master’s wife’s eyes.',{'inferred':True,'role':'quoted phrase association'}),
 ('eyes','את עיניו','c','Rabbi Yohanan','Lot’s eyes are associated with Samson’s request for the woman pleasing to his eyes.',{'inferred':True,'unc':['Source citation labels Genesis 34:4 but wording names Samson; retained verbatim without external correction.']}),
 ('saw','וירא (בראשית','c','Rabbi Yohanan','Lot’s seeing is associated with Shechem seeing her.',{'inferred':True}),
 ('loaf','את כל ככר','c','Rabbi Yohanan','The plain/ככר wording is associated with a prostitute and a loaf of bread.',{'inferred':True}),
 ('watered','כי כלה משקה','c','Rabbi Yohanan','The watered description is associated with pursuing lovers who supply food and drink.',{'inferred':True})])
block('10b:12','Knowledge and later drinking','The answer does not claim Lot knew during first intercourse. Knowledge on rising grounds an obligation not to drink on the later evening.',[
 ('coercedq','והא מינס','q','anonymous','Was Lot not compelled/unaware?'),
 ('dotq','תנא משום','q','Rabbi Yosi bar Rabbi Honi','Why is the vav of ובקומה concerning the elder daughter dotted?',{'chain':['anonymous tanna','Rabbi Yosi bar Rabbi Honi'],'role':'exegetical prompt'}),
 ('knowledge','לומר לך','c','Rabbi Yosi bar Rabbi Honi','At her lying down he did not know, but at her rising he knew.',{'conditions':['The elder daughter’s episode.'],'inferred':True,'composition':'composite'}),
 ('undoneq','ומאי ה"ל','q','anonymous','What could he have done, since what happened had happened?'),
 ('drink','נפקא מינה','c','anonymous','He should not have drunk on the subsequent evening.',{'conditions':['Knowledge after the elder daughter rose.'],'status':'Local answer assigns avoidable responsibility for later drinking, not retroactive awareness.'})])
block('10b:13','Rabbah’s Lot exposition','Rabbah (רבה) is distinguished from Rava (רבא). Separation and later exclusion are consecutive exegetical claims.',[
 ('brotherq','דרש רבה','q','Rabbah','How is the offended brother and palace bars verse interpreted?',{'role':'exegetical prompt'}),
 ('separate','אח נפשע מקרית עוז זה','c','Rabbah','The brother offended from a strong city is Lot separating from Abraham.'),
 ('strife','ומדינים כבריח ארמון שהטיל','c','Rabbah','Lot caused strife between Israel and Ammon.'),
 ('exclude','שנאמר','c','quoted Torah','The cited verse excludes Ammonite and Moabite from the congregation.',{'attr_role':'quoted_authority','scope':'Quoted verse as support for Rabbah’s exposition; qualifications of entry law not independently adjudicated.'})])
block('10b:14','Alternative attribution of Lot exposition','Explicit ואיתימא leaves Rava / Rabbi Yitzhak unresolved as alternatives for this derashah. Citation of permanent prohibition is quoted as support, not an exhaustive legal treatment.',[
 ('desireq','דרש רבא','q','Rava or Rabbi Yitzhak','How is the verse about desire, separation and wisdom interpreted?',{'candidates':['Rava','Rabbi Yitzhak'],'unc':['Explicit ואיתימא alternative attribution; no preference assigned.'],'role':'exegetical prompt'}),
 ('lotdesire','לתאוה יבקש נפרד זה','c','Rava or Rabbi Yitzhak','The person separating for desire is Lot separating from Abraham.',{'candidates':['Rava','Rabbi Yitzhak'],'unc':['Attribution alternatives inherited from opening.']}),
 ('shame','(ובכל) [בכל] תושיה יתגלע שנתגלה','c','Rava or Rabbi Yitzhak','His disgrace becomes revealed in synagogues and houses of study.',{'candidates':['Rava','Rabbi Yitzhak'],'unc':['Attribution alternatives inherited from opening.']}),
 ('permanent','דתנן','c','quoted mishnah','Ammonite and Moabite are permanently prohibited.',{'attr_role':'quoted_authority','scope':'Quoted mishnah supporting public exposure of disgrace; gender and other legal qualifications not stated in this excerpt.'})])
block('10b:15','Tamar, Zimri, and עבירה לשמה','Ulla contrasts narrative consequences; Rav Nahman bar Yitzhak’s superiority formulation is explicitly corrected in 10b:16 to equivalence with a commandment not for its own sake.',[
 ('tamar','ואמר עולא','c','Ulla','Tamar and Zimri both engaged in illicit intercourse; Tamar’s act yielded kings and prophets.',{'composition':'composite','unc':['Opening comparison retained; no general license to transgress inferred.']}),
 ('zimri','זימרי זינה נפלו','c','Ulla','Zimri’s act brought the fall of many myriads of Israel.'),
 ('greater','אמר רב נחמן','c','Rav Nahman bar Yitzhak','A transgression for its own sake is greater than a commandment not for its own sake.',{'conditions':['לשמה contrasted with שלא לשמה.'],'status':'Initial formulation explicitly corrected to כמצוה in 10b:16.'}),
 ('jaelverse','שנאמר','c','quoted Deborah song','Jael is blessed above women in tents.',{'attr_role':'quoted_authority'}),
 ('tentsq','מאן נינהו','q','anonymous','Who are the women in tents?'),
 ('mothers','שרה רבקה','c','anonymous','The women in tents are Sarah, Rebecca, Rachel and Leah.')])
block('10b:16','Correction to equivalence','Rav Yehuda transmits Rav’s teaching, not a Rav Yehuda/Rav dispute. Anonymous אימא modifies Rav Nahman bar Yitzhak’s earlier comparison.',[
 ('indeedq','איני','q','anonymous','Is the asserted superiority really so?'),
 ('ravprinciple','והאמר רב יהודה','c','Rav','A person should always engage in Torah and commandments even not for their own sake.',{'chain':['Rav Yehuda','Rav'],'conditions':['Even שלא לשמה.'],'status':'Quoted objection to the superiority formulation.'}),
 ('eventually','שמתוך','c','Rav','From practice not for its own sake one comes to practice for its own sake.',{'chain':['Rav Yehuda','Rav'],'status':'Rationale for quoted instruction.'}),
 ('equal','אימא','c','anonymous','Say: a transgression for its own sake is like a commandment not for its own sake.',{'conditions':['Same לשמה/שלא לשמה comparison as 10b:15.'],'status':'Explicit local correction of גדולה to כמצוה; not greater-than.'})])
block('10b:17','Jael and benefit from wicked people','First Rabbi Yohanan statement is direct. Later he transmits Rabbi Shimon ben Yohai. The anonymous pleasure objection is answered, not adopted as maintained position.',[
 ('seven','אמר רבי יוחנן','c','Rabbi Yohanan','That wicked man had intercourse seven times at that time.'),
 ('sevenverse','שנאמר','c','quoted Deborah song','The repeated kneeling/falling/lying wording is cited as support.',{'attr_role':'quoted_authority','unc':['Full sevenfold counting not spelled out in this source segment; quoted text ends וגו׳.']}),
 ('pleasureq','והא קא','q','anonymous','Did she not derive pleasure from the transgression?'),
 ('wickedgood','אמר רבי יוחנן משום','c','Rabbi Shimon ben Yohai','Even the favors of wicked people are bad for righteous people.',{'chain':['Rabbi Yohanan','Rabbi Shimon ben Yohai'],'status':'Local answer to the pleasure objection in Jael context.'})])
block('10b:18','Repeated Rav teaching and Balak reward','Keep the second Rav teaching as its own occurrence. Rav Yehuda is transmitter. Genealogy is a separate Rabbi Yosi bar Rabbi Hanina saying, not automatically Rav’s own attribution.',[
 ('ravrepeat','אמר רב יהודה','c','Rav','A person should always engage in Torah and commandments even not for their own sake.',{'chain':['Rav Yehuda','Rav'],'conditions':['Even שלא לשמה.']}),
 ('eventuallyrepeat','שמתוך','c','Rav','From practice not for its own sake one comes to practice for its own sake.',{'chain':['Rav Yehuda','Rav']}),
 ('balak','שבשכר','c','Rav','As reward for forty-two offerings by wicked Balak, Ruth descended from him.',{'chain':['Rav Yehuda','Rav'],'unc':['Syntactic continuation of Rav report; quoted supporting genealogy is separately attributed.']}),
 ('genealogy','דאמר רבי יוסי','c','Rabbi Yosi bar Rabbi Hanina','Ruth was the daughter of the son of Eglon, son of the son of Balak king of Moab.',{'unc':['Genealogical wording translated literally; no compression to daughter of Eglon.']})])

def edge(key,src,tgt,relation,explicit=True):
    # Exact evidence from the source relation-bearing unit; both endpoints are active typed records.
    s=units[src]; t=units[tgt]
    a=s.get('c',s.get('q',s['u'])); b=t.get('c',t.get('q',t['u']))
    return rec('h380.e.'+key,'edges',s['ev'],dict(source_id=a,target_id=b,relation=relation,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),origin='source_paraphrase' if explicit else 'editorial_inference',links=[a,b])
for args in [
 ('service_answer','service','power','answer'),('service_support','serviceverse','service','support'),
 ('asher_objection','asherq','fortunate','objection'),('asher_answer','asheranswer','asherq','answer'),
 ('rava_objection','two_worlds','righteous1','objection'),('rava_change_good','righteous2','righteous1','correction'),('rava_change_bad','wicked2','wicked1','correction'),
 ('study_answer','studya','studyq','answer'),('wealth_answer','wealtha','wealthq','answer'),('application','apply','righteous2','support'),
 ('passover_objection','wickedq','passoverbad','objection'),('passover_reason','notbest','passoverbad','objection'),
 ('two_paths','samewayq','wivesframe','objection'),('lot_replace','lotframe','wivesframe','correction'),
 ('lot_intent_objection','lotintentq','lotbad','objection'),('lot_intent_answer','lotverse','lotintentq','answer'),
 ('lift_support','lift','lotverse','support'),('eyes_support','eyes','lotverse','support'),('saw_support','saw','lotverse','support'),('loaf_support','loaf','lotverse','support'),('water_support','watered','lotverse','support'),
 ('coercion_objection','coercedq','lotbad','objection'),('knowledge_answer','knowledge','coercedq','answer'),('dot_answer','knowledge','dotq','answer'),('undo_objection','undoneq','knowledge','objection'),('drink_answer','drink','undoneq','answer'),
 ('exclude_support','exclude','strife','support'),('permanent_support','permanent','shame','support'),('jael_support','jaelverse','greater','support'),('mothers_answer','mothers','tentsq','answer'),
 ('indeed_objection','indeedq','greater','objection'),('rav_objection','ravprinciple','greater','objection'),('rationale','eventually','ravprinciple','support'),('equivalence_correction','equal','greater','correction'),
 ('seven_support','sevenverse','seven','support'),('pleasure_objection','pleasureq','greater','objection'),('benefit_answer','wickedgood','pleasureq','answer'),
 ('repeat_reason','eventuallyrepeat','ravrepeat','support'),('balak_support','balak','ravrepeat','support'),('genealogy_support','genealogy','balak','support')]: edge(*args)
# Links between explicit prompts and their interpretations, without implying a maintained dispute.
for prompt,answers in [('ecclintro',['righteous1','wicked1']),('hoseaq',['passovergood','passoverbad']),('brotherq',['separate','strife']),('desireq',['lotdesire','shame'])]:
    for answer in answers:
        edge(answer+'_interpretation',answer,prompt,'answer')
        p=next(r for r in records if r['id']==units[answer]['p']);p['content']['question_id']=units[prompt]['q'];p['links'].append(units[prompt]['q'])
# Structural ownership is whole raw segments, while continuations document cross-segment dependencies.
chains=[['10a:20','10a:21','10b:1'],['10b:2','10b:3'],['10b:4','10b:5','10b:6'],['10b:7','10b:8','10b:9','10b:10','10b:11','10b:12'],['10b:15','10b:16','10b:17']]
for chain in chains:
    for i,r in enumerate(chain):
        ref='Horayot '+r
        sr=next(x for x in records if x['id']==structures[ref])
        sr['content']['boundary']='open_right' if i==0 else ('open_left' if i==len(chain)-1 else 'open_both')
    for a,b in zip(chain,chain[1:]):
        ar='Horayot '+a;br='Horayot '+b
        rec('h380.e.struct.'+a.replace(':','.')+'_'+b.replace(':','.'),'edges',[ev(br)],dict(source_id=structures[ar],target_id=structures[br],relation='continuation',explicitness='editorial_reconstruction'),origin='editorial_inference',links=[structures[ar],structures[br]])
# 10a:20 begins mid-dialogue; context remains separate and earns zero core credit.
ctx='Horayot 10a:19'
cs=rec('h380.s.context.10a.19','structure',[ev(ctx)],dict(title='Original narrative context identifying Gamaliel and Yehoshua',primary=False,boundary='open_right',legacy_ids=[]))
next(r for r in records if r['id']==structures['Horayot 10a:20'])['content']['boundary']='open_both'
rec('h380.e.context.dialogue','edges',[ev('Horayot 10a:20')],dict(source_id=cs,target_id=structures['Horayot 10a:20'],relation='continuation',explicitness='editorial_reconstruction'),origin='editorial_inference',links=[cs,structures['Horayot 10a:20']])
for key in ['boatq','students']:
    a=next(r for r in records if r['id']=='h380.a.'+key);a['evidence'].append(ev(ctx));a['links'].append(cs)

layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
coverage=[]
zero={'questions':'No additional explicit question in this segment; no artificial scholar-comparison question reconstructed.', 'positions':'Narrative/dialogue occurrence contains no independent asserted doctrinal position beyond records in adjacent segments.', 'edges':'No additional explicit argumentative relation safely identified within this segment.', 'claims':'Only interrogative/narrative continuation without a distinct asserted proposition.', 'attributions':'No independently recoverable attribution.', 'utterances':'No separate utterance found.', 'structure':'No primary structure applicable.'}
for ref in job['core_refs']:
    for layer in layers:
        ids=[r['id'] for r in records if r['layer']==layer and any(e['segment_id']==sid(ref) for e in r['evidence'])]
        if layer=='reconciliation':
            rationale='Source-based omission pass: '+notes[ref]+' Checked primary ownership, every dialogue/exegetical turn, conditions, alternative names, transmitter versus authority, and adjacent continuation; records remain AI-provisional.'
        elif ids:rationale='Exact-source '+layer+' pass. '+notes[ref]
        else:rationale=zero[layer]+' '+notes[ref]
        coverage.append(dict(segment_id=sid(ref),layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=rationale))
proposal=dict(schema_version='2.0.0-production',tractate='Horayot',owner='source-only-review-delegated380',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_horayot_capacity380',model_id=None),records=records,coverage=coverage,open_tails=[r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'])
def save(name,obj):
    p=OUT/name
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
schema=json.loads(Path(job['common_documents'][1]['path']).read_text(encoding='utf-8-sig'))
jsonschema.Draft202012Validator(schema).validate(proposal)
ids={r['id']:r for r in records}; assert len(ids)==len(records)
by_sid={sid(ref):t for ref,t in texts.items()}
for r in records:
    for e in r['evidence']:assert by_sid[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
    for link in r['links']:assert link in ids
    c=r['content']
    if r['layer']=='positions':
        assert ids[c['claim_id']]['layer']=='claims'
        assert c['question_id'] is None or ids[c['question_id']]['layer']=='questions'
    if r['layer']=='edges':
        allowed=['structure'] if c['relation']=='continuation' else ['claims','utterances','questions','positions']
        assert ids[c['source_id']]['layer'] in allowed and ids[c['target_id']]['layer'] in allowed
for ref in job['core_refs']:
    spans=sorted((e['start_char'],e['end_char']) for r in records if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid(ref))
    cursor=0
    for a,b in spans:assert a==cursor;cursor=b
    assert cursor==len(texts[ref])
for c in coverage:
    assert c['rationale']
    for id in c['record_ids']:
        r=ids[id];assert r['layer']==c['layer'];assert any(e['segment_id']==c['segment_id'] for e in r['evidence'])
assert len(coverage)==160 and len(set((c['segment_id'],c['layer']) for c in coverage))==160
assert set(proposal['open_tails'])=={r['id'] for r in records if r['layer']=='structure' and r['content']['boundary']!='closed'}
save('initial_reading.json',proposal)
save('inventory.json',dict(job_id=job['job_id'],cohort=job['cohort'],core_count=20,minimum_context_reference_count=44,unique_original_segments_read=44,noncore_context_segments_read=24,context_core_credit=0,extra_context_refs=[],items=[dict(ref=r,segment_id=sid(r),source_index=list(coord(r)),text_sha256=sha(texts[r].encode()),codepoint_length=len(texts[r]),is_core=r in job['core_refs']) for r in texts],counts_are='Declared reading scope plus mechanically verified inventory, not tool telemetry or independent proof of reading.'))
save('exposure_declaration.json',dict(agent_id='/root/blind_horayot_capacity380',model_id=None,chronology=[ 'Capacity-only reservation received; acknowledged availability and did not open files during reservation phase.', 'Prospective activation received with authorization hash 3236bcd813d65c598869c9bf6252a7ad2d7e5fdfd0c3c6d7055fc042a6d90694; authorization contents not opened.', 'Opened only neutral job, four common documents, pinned original source; read the 44 listed original references.', 'Created new delegated380_source directory and authored source-only initial reading and local mechanical validator.', 'Freeze precedes any producer comparison; no producer comparison authorized or performed.' ],timestamps='No event times invented; chronological order recorded only.',producer_access=False,history_access=False,agent_handoff_access=False,authorization_content_access=False,comparison_performed=False,scope_limit='Declaration describes this delegated context and is not independent access telemetry. Parent dispatch supplied neutral coordinates and counts. No producer labels were supplied.',qualification='AI provisional; unreviewed; not human scholarly certification; no ML eligibility or semantic acceptance inferred.',source_attribution=dict(versionTitle=source.get('versionTitle'),versionSource=source.get('versionSource'),license=source.get('license'),source_path=job['source']['path']),owner_epoch_note='Owner/epoch are proposal-local placeholders, not an assertion of production lane ownership or accepted checkpoint; no producer owner files read.'))
save('reading_notes.json',dict(per_core=notes,question_comparability=['Rhetorical/exegetical questions are preserved as such and do not automatically establish disputes.', '10b:9 explicitly rejects the wife/sister analogy because it involves two paths; Lot/daughters replace it as one event with opposed intentions.', '10b:15–16 compares עבירה לשמה with מצוה שלא לשמה; retain correction from superiority to equivalence.', '10b:16 and 10b:18 are separate occurrences of Rav’s teaching transmitted by Rav Yehuda, not two independent topics or disputes.'],limits=['No external edition or biblical citation corrections consulted.', 'Context through 11a:11 was read; 10b:19–11a:2 extends reward theme, 11a:3 begins another legal discussion. No context core credit.', 'Some narrative or quoted-framing utterances are intentionally composite; semantic certainty is not implied by mechanical completeness.', 'Inherited speakers are identified from original context with uncertainty, not inferred from name order.', 'No producer IDs or semantics inspected; no runner execution or production acceptance claimed.']))
save('validation.json',dict(status='PASS_LOCAL_MECHANICAL_CHECKS',schema='Draft202012Validator common schema',job_sha256=sha(JOB.read_bytes()),source_sha256=job['source']['sha256'],common_document_pins=job['common_documents'],core_text_pins_verified=20,records=len(records),record_counts={layer:sum(r['layer']==layer for r in records) for layer in layers[:-1]},coverage_cells=160,checks=['Job/source/common-document hashes','20 original coordinate and text hashes','Common JSON schema','Unique record IDs','All exact Unicode code-point evidence slices','All links and typed position/edge foreign keys','Exact primary core partitions','Coverage same-layer and evidence ownership','160 unique explicit core-layer cells with rationales','Exact open-tail ID set'],not_checked=['Production runner not read/executed; owner/epoch and accepted-chain gates not exercised','No producer comparison','No semantic certification','No external exposure telemetry'],context_credit=0))
names=['build_initial.py','initial_reading.json','inventory.json','exposure_declaration.json','reading_notes.json','validation.json']
save('FREEZE.json',dict(phase='source_only_initial_precomparison',immutable_originals=True,job_sha256=sha(JOB.read_bytes()),authorization_hash_supplied='3236bcd813d65c598869c9bf6252a7ad2d7e5fdfd0c3c6d7055fc042a6d90694',artifacts=[dict(path=n,sha256=sha((OUT/n).read_bytes())) for n in names],corrections_policy='Any correction must be additive in separate files and preserve this original.',semantic_certification=False))
print(json.dumps(dict(records=len(records),coverage=160,freeze_sha256=sha((OUT/'FREEZE.json').read_bytes()),artifacts=[dict(path=n,sha256=sha((OUT/n).read_bytes())) for n in names]),indent=2))
