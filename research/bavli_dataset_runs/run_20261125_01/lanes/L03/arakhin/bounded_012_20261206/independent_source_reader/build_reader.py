import json, pathlib, hashlib, datetime, os
BASE=pathlib.Path(__file__).parent
PACKET=BASE.parent.parent/'NEUTRAL_SOURCE_JOB.json'
NATIVE=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Kodashim/Arakhin/Hebrew/Wikisource Talmud Bavli.json')
j=json.loads(PACKET.read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(PACKET.read_bytes())=='41c288774260a0baec232b9614dc6890621357feeb64ebeb26959a3bdca38a30'
assert sha(NATIVE.read_bytes())=='1a25d9524ec1d35eee64749794e158a24bfa10177bc9c6db56b4fca6adbc9ed4'
# Human/interactive-reader authored observations. This script only packages exact offsets and validates them.
# Each row has eight independently authored pass notes followed by uncertainty and literal atom boundaries.
notes=[
[
'Continuation of fetal-death objection from 7a:16–18; two branches distinguish ordinary death and execution.',
'Anonymous answer: הני מילי לגבי מיתה through לסימנין; contrasting answer: אבל נהרגה through ברישא.',
'The fetus dies first in ordinary maternal death, explained by its slight vitality and the death-agent drop cutting its vital channels. In execution the woman dies first. Both are asserted local explanations, not modern medical assertions.',
'Anonymous dialectical voice owns the distinction; preceding Shmuel teaching is transmitted by Rav Yehuda, who is not Rav.',
'No new interrogative here; answers the earlier challenge that a fetus ordinarily dies first.',
'Anonymous distinction supports the execution instruction attributed to Shmuel without assigning the anonymous explanation to him.',
'Distinction/answer to 7a:16–18; qualifies death sequence by mode of death.',
'Checked preceding inheritance inference and following movement objection: neither reverses the ordinary-death/execution distinction. Keep both conditions.',
[], ['הני מילי לגבי מיתה','אבל נהרגה']
],
[
'Movement objection and immediate analogy-answer close the death-sequence discussion.',
'Anonymous objection והא הוה עובדא ופרכיס עד תלת פרכוסי; anonymous answer מידי דהוי אזנב הלטאה דמפרכסת.',
'A reported case showed up to three movements, advanced as counterevidence. The answer compares the movements to a lizard tail moving and thus denies that movement establishes continued life.',
'No named speaker for either objection or analogy.',
'Does reported post-death movement undermine the fetal-death ordering? Explicit objection, answered locally by the tail analogy.',
'The counterexample is challenged evidence, not a separately established named doctrine; anonymous reply rejects its probative force.',
'Objection to preceding fetal-death account; analogy answers objection.',
'Read 7a:16–21: do not convert residual movement into a retraction of Shmuel or name an unnamed speaker.',
['Subject of ופרכיס is implicit; fetal referent is contextual rather than literally named in this row.'], ['והא הוה עובדא','מידי דהוי']
],
[
'New Shmuel teaching about rescue on Shabbat, followed by a question whose wording continues onto 7b:1.',
'Rav Nahman transmits Shmuel through הוולד; anonymous פשיטא מאי עביד continues with מחתך בבשר הוא in next segment.',
'If a woman in labor dies on Shabbat, bring a knife, cut her abdomen and extract the fetus. The ensuing obviousness challenge addresses what forbidden action is involved.',
'Rav Nahman is transmitter; Shmuel is quoted ruling authority. Anonymous voice raises the challenge.',
'What prohibited action is performed, making the permission novel? Explicit פשיטא מאי עביד; completed by 7b:1 and answered by Rabbah.',
'Shmuel holds the rescue ruling under labor, maternal death and Shabbat conditions. Do not identify transmitter Rav Nahman as independent disputant.',
'Question challenges novelty of the ruling; continuation in 7b:1 is integral to it.',
'Read through 7b:3: public-domain transport and absence of prior established fetal vitality are essential qualifications to the novelty.',
[], ['א"ר נחמן אמר שמואל','פשיטא מאי עביד']
],
[
'Cross-page completion of objection, then named clarification.',
'Anonymous מחתך בבשר הוא completes previous question; Rabbah says לא נצרכה להביא סכין דרך רשות הרבים.',
'Cutting dead flesh itself supplies no obvious Shabbat problem in this objection. Rabbah explains that permission concerns bringing the knife through the public domain.',
'רבה is Rabbah, not Rav or Rava. Anonymous clause precedes his named answer.',
'No new independent question; opening clause completes preceding novelty challenge.',
'Rabbah interprets the rescue ruling to permit public-domain knife transport under the preceding conditions.',
'Continuation of 7a:21 objection; answer clarifies its operative Shabbat issue.',
'Checked subsequent doubt question and final answer; transport is not unrestricted permission unrelated to fetal rescue.',
[], ['מחתך בבשר הוא','אמר רבה']
],
[
'Second novelty objection invokes an already-taught rescue precedent.',
'Anonymous ומאי קמשמע לן question; דמספיקא מחללינן שבתא proposed novelty; תנינא introduces a cited teaching.',
'Possible novelty: Shabbat may be violated in doubt. Cited rubble case permits clearing despite doubt whether the person is there, alive, or a gentile/Israelite. These are distinct uncertainty dimensions within one precedent.',
'Questioner is anonymous; rubble ruling is quoted anonymous tannaitic material, not Shmuel own quotation by explicit name.',
'What is newly taught if rescue under doubt is already known from rubble? Explicit challenge, answered 7b:3.',
'Quoted rubble ruling allows clearing amid listed doubts. The proposed novelty is insufficient until the distinction in the next row.',
'Quotation and analogy supply objection to novelty of Shmuel/Rabbah rescue interpretation; answered by distinction at 7b:3.',
'All three doubt pairs retained. The source says כנעני; no silent replacement. Following answer distinguishes established prior vitality.',
[], ['ומאי קמשמע לן','דמספיקא מחללינן שבתא','תנינא']
],
[
'Final hypothetical limitation and rejection resolve rescue novelty.',
'Anonymous מהו דתימא hypothesis contrasts התם/הכא; אימא לא is rejected by קמ"ל.',
'One might permit doubtful rescue only where prior life was established, excluding the fetus without an initial presumption of life. The teaching rejects that proposed exclusion and permits the present rescue.',
'Anonymous explanatory voice articulates the rejected limitation; its final result explicates the Shmuel teaching, not a newly named speaker.',
'No independent question; hypothetical limitation responds to prior novelty question.',
'Rejected position: deny present rescue absent prior presumption of life. Accepted local outcome: rescue remains permitted despite that absence.',
'Distinction answers 7b:2; קמ"ל rejects אימא לא and locally resolves the novelty challenge.',
'Explicitly preserve hypothetical versus accepted outcome. Discussion closes before hair sugya; no unresolved rescue answer remains locally.',
[], ['מהו דתימא','אבל הכא','קמ"ל']
],
[
'Mishnah lemma begins hair-benefit sugya, followed by objection, Rav explanation, and counterexample.',
'Lemma האשה שנהרגה וכו׳; anonymous ואמאי איסורי הנאה נינהו; Rav באומרת תנו שערי לבתי; anonymous אילו אמרה תנו ידי לבתי מי יהבינן לה.',
'Objection assumes bodily material of the dead is benefit-prohibited. Rav initially conditions the permission on her instruction to give hair to her daughter. Hand counterexample challenges whether such an instruction can permit prohibited body material.',
'אמר רב is Rav himself. Neither the anonymous challenge nor hand question is attributed to him merely by adjacency.',
'Why may one benefit from the executed woman hair? Would instruction to give a hand to the daughter permit it? Both explicit; latter receives wig clarification next row.',
'Rav initial explanation is qualified in 7b:5 to a wig; do not retain it as an unqualified natural-hair permission.',
'Objection to Mishnah; Rav answer; hand analogy objects to answer and prompts qualification.',
'Read through 7b:13: Rav wig account and alternative body-hair account remain distinguishable, with separate supporting baraitot.',
[], ['האשה שנהרגה','ואמאי','אמר רב','אילו אמרה']
],
[
'Rav specifies a wig; anonymous inference sets up the subsequent question.',
'אמר רב בפאה נכרית is named clarification; טעמא דאמרה תנו הא לא אמרה תנו גופה הוא ומיתסר is anonymous conditional inference.',
'Rav account concerns a wig. Express instruction is decisive; without it the attached wig is treated as her body and prohibited, as the inference is subsequently narrowed to attachment.',
'Rav owns wig clarification; inference has no explicit named speaker.',
'No syntactic new question here, but the implicit dependency on her words is tested next.',
'Rav position requires wig and express instruction; no-instruction consequence receives attachment qualification at 7b:8.',
'Qualification answers hand objection; conditional inference becomes target of 7b:6–8 discussion.',
'Preserved both instruction/no-instruction branches and later attachment condition; no equation of wig with natural hair.',
[], ['אמר רב בפאה נכרית','טעמא דאמרה תנו']
],
[
'Challenge invokes an unresolved named inquiry concerning women hair.',
'Anonymous והא מיבעיא ליה introduces R. Yose b. R. Hanina inquiry שער נשים צדקניות מהו.',
'R. Yose b. R. Hanina asks about hair of righteous women. This is queried, not asserted permission or prohibition. Following rows place his inquiry at a hanging wig and distinguish attached wig.',
'R. Yose b. R. Hanina is question owner; anonymous narrator invokes it as an objection.',
'What is the status of hair of righteous women? Explicit מהו; object clarified in 7b:7, but the queried ruling itself is not resolved here.',
'No binary ruling assigned to R. Yose b. R. Hanina. His uncertainty must remain distinct from Rav attached-wig conditional account.',
'Objection to the apparently settled wig prohibition inferred in 7b:5; answered by scope distinction in 7b:7–8.',
'Read full continuation. No locality/context such as an idolatrous city appears explicitly in supplied local text; do not silently add it as a quote.',
['Precise legal setting of נשים צדקניות is not supplied in this local passage; substantive resolution of that external inquiry remains open.'], ['והא מיבעיא ליה','דבעי ר\' יוסי בר\' חנינא']
],
[
'Rava comment on inquiry and anonymous scope clarification; parenthesized לא creates a textual polarity caution.',
'ואמר רבא בפאה נכרית (לא) קמיבעיא ליה; כי קמיבעיא ליה לר׳ יוסי בר׳ חנינא דתלי בסיכתא.',
'The source connects Rava comment to a wig with literal parenthesized (לא). Next clause locates R. Yose b. R. Hanina inquiry in an object hanging on a peg. Do not silently delete or affirm the parenthesized negation.',
'רבא is Rava, not Rav/Rabbah. R. Yose b. R. Hanina remains inquiry owner. Attribution of כי קמיבעיא clarification to Rava is not explicitly renewed; preserve anonymous explanatory status.',
'No new interrogative; clarification of prior inquiry object and setting.',
'No definitive polarity-dependent ruling for Rava while (לא) is unresolved. Peg-hanging inquiry distinguished from attached object next row.',
'Scope qualification/distinction answers invocation of the named inquiry together with 7b:8.',
'Literal parenthesis retained; no consultation of variant editions or harmonized producer output. Cross-row distinction survives but precise first-clause polarity remains uncertain.',
['Parenthesized (לא) leaves first-clause polarity editorially unstable; no definitive normalization adopted.'], ['ואמר רבא','כי קמיבעיא ליה']
],
[
'Attached-wig branch completes the preceding distinction.',
'Anonymous הכא דמחבר בה; instruction/no-instruction contrast repeats conditional conclusion.',
'Here the wig is attached to her: express instruction enables giving; absent instruction it is treated as body and prohibited. Contrasts with hanging-on-peg inquiry.',
'Anonymous explanatory voice; contextual support for Rav account, not a new named ruling.',
'No new question; answers preceding objection by distinguishing attachment.',
'Attachment plus lack of instruction yields prohibition in this account; express instruction matters for attached wig.',
'Distinction from 7b:7 hanging case; qualification of 7b:5 inference; local answer to 7b:6 objection.',
'Repeated conditional retained as an occurrence, not collapsed away. Next objection addresses Mishnah comparison with animal, a distinct issue.',
[], ['הכא דמחבר בה','טעמא דאמרה תנו','הא לא אמרה תנו']
],
[
'Named objection to wig construal from woman/animal parallel.',
'Rav Nahman bar Yitzhak challenges: והא דומיא דבהמה קתני מה התם גופיה אף ה"נ גופיה.',
'The Mishnah juxtaposes animal and woman; as animal item is bodily material, so woman item should concern bodily material. This challenges a wig-only interpretation.',
'רב נחמן בר יצחק is explicit objector; not Rav and not automatically the unqualified Rav Nahman elsewhere.',
'Why construe the woman clause as a wig when parallel animal clause concerns the body? Explicit analogical objection; alternative follows.',
'Rav Nahman bar Yitzhak supports body-hair reading through the analogy. This is an interpretive objection, not a Rav–Shmuel dispute.',
'Analogy supplies objection to Rav wig account; leads to אלא alternative at 7b:10.',
'Following support at 7b:11/13 explicitly names Rav Nahman bar Yitzhak, relevant to the abbreviated/inconsistent next attribution.',
[], ['קשיא ליה לרב נחמן בר יצחק','מה התם']
],
[
'אלא introduces alternative explanation of woman/animal contrast.',
'אלא א"ר נחמן זו מיתתה אוסרתה וזו גמר דינה אוסרתה.',
'One is prohibited by death, the other by final sentence; locally woman is the first and animal the second. Natural hair does not share ordinary bodily death in the explanation implied by the contrast, but that causal bridge is inference rather than literal wording.',
'Literal surface is ר נחמן. Prior objector and following supporting baraitot name Rav Nahman bar Yitzhak. Record this tension; contextual identification favors him but do not erase literal abbreviation.',
'No new question; alternative answers prior analogy objection and original Mishnah difficulty.',
'Alternative body-hair account contrasts death-triggered versus judgment-triggered prohibition; not a simple unqualified claim all human hair is always permitted.',
'Correction/alternative to wig construal; answers 7b:9; receives baraita support at 7b:13.',
'Checked both surrounding attributions and support; no forced identity merge. Distinguish textual rule from inferred reason hair is excluded from death prohibition.',
['Literal ר נחמן here versus explicit רב נחמן בר יצחק in surrounding clauses; identity is contextually suggested, not normalized as certain.'], ['אלא א"ר נחמן','זו מיתתה אוסרתה','וזו גמר דינה אוסרתה']
],
[
'Support announcements for both accounts, followed by first supporting baraita.',
'תני לוי כוותיה דרב; תני לוי כוותיה דר"נ בר יצחק; repeated first support introduces woman-instruction/death baraita.',
'Levi taught supporting material for Rav and for Rav Nahman bar Yitzhak, separately. First baraita: a woman going to execution who instructs giving hair to her daughter is obeyed; if she died, it is not given because the dead are benefit-prohibited. Next row refines the final reason to adornments.',
'Levi is transmitter of supporting baraitot. Rav and Rav Nahman bar Yitzhak are supported interpreters, not joint holders of one identical ruling. Baraita itself unnamed.',
'No new explicit question in this row; following פשיטא targets its reason.',
'Baraita supports Rav conditional instruction account, interpreted as wig/adornment in context. Keep death branch separate.',
'Two support announcements; quotation of first supporting text; next-row correction specifies its novelty.',
'Read 7b:12–13 before interpreting support. Do not take two כוותיה labels as proof the rival accounts are harmonized or the same.',
[], ['תני לוי כוותיה דרב','תני לוי כוותיה דר"נ בר יצחק','האשה שיוצאה ליהרג','מתה אין נותנין']
],
[
'Obviousness objection and correction to first baraita explanation.',
'Anonymous פשיטא; anonymous אלא שנויי המת אסור בהנאה.',
'The bodily prohibition would be obvious; correction teaches that adornments of the dead are benefit-prohibited. Source spelling שנויי preserved; interpretation as adornments is paraphrase.',
'No named speaker; do not attach correction automatically to Levi or Rav.',
'Why state an obvious prohibition of the dead? Explicit פשיטא; immediately resolved by adornments correction.',
'Corrected baraita point concerns adornments, supporting contextual wig account.',
'Objection and correction to 7b:11 reason; locally resolves novelty issue.',
'Preserve original string and distinguish reading of שנויי from literal quote. Does not resolve rival baraita into same scope.',
[], ['פשיטא','אלא שנויי המת אסור בהנאה']
],
[
'Second supporting baraita closes hair discussion.',
'Anonymous תניא כוותיה דרב נחמן בר יצחק introduces woman-hair/animal-prohibition and causal distinction.',
'Benefit is permitted from hair of a woman who died; executed animal is benefit-prohibited. Their difference: death prohibits the first, final sentence the second. This is the supporting account distinct from wig/instruction text.',
'Support explicitly names Rav Nahman bar Yitzhak; baraita is unnamed, with Levi transmission announced at 7b:11 but not repeated here.',
'ומה הפרש בין זה לזה is explicit question within baraita, immediately answered by trigger distinction.',
'Baraita gives permitted woman-hair and prohibited animal outcomes, supporting body-hair explanation.',
'Quotation/support for 7b:9–10 account; internal question answered by contrast; closes local sugya.',
'Checked chapter ending follows. Both support texts remain in corpus as distinct occurrences; no local statement settles by rejecting either baraita.',
[], ['תניא כוותיה דרב נחמן בר יצחק','האשה שמתה נהנין בשערה','בהמה שנהרגה אסורה בהנאה','ומה הפרש','זו מיתתה אוסרתה','וזו גמר דינה אוסרתה']
],
[
'Editorial chapter-ending formula with HTML markup; primary ownership covers entire string.',
'Editorial formula הדרן עלך הכל מעריכין, not a halachic utterance by a sage.',
'No propositional halachic claim after reading complete formula and markup.',
'No named sage or doctrinal holder; anonymous editorial formula only.',
'No question in chapter-ending formula.',
'No legal/exegetical position in chapter-ending formula.',
'Editorial structural closure of preceding chapter, not an argumentative support or answer.',
'Verified markup and formula exactly; classify nonargumentative rather than fabricate semantic claims. Next row begins Mishnah.',
[], ['<br><br><big><strong>הדרן עלך הכל מעריכין:</strong></big><br><br>']
],
[
'New Mishnah with range rule and two poverty/payment/change-of-means cases.',
'Anonymous Mishnah: no less than sela/no more than fifty; כיצד introduces paid-sela/enriched and paid-less/enriched branches.',
'Valuations are no less than a sela and no more than fifty. If he gave a sela then became rich, no further payment. If less than a sela then became rich, he gives fifty. The range is legal valuation framework, not every individual person universal tariff.',
'Unnamed Mishnah collective voice; no named amora or specific tanna assigned to initial range or enrichment cases.',
'כיצד asks how the range rule operates; the two enrichment cases furnish explicit examples.',
'Anonymous Mishnah distinguishes completed minimum payment from below-minimum payment before enrichment.',
'Examples explain range rule; continuation 7b:16 adds dispute concerning five available selaim; 7b:17–18 scriptural support for endpoints.',
'Read through 8a:4: later anonymous repetition aligned with Sages; do not retroactively assign every initial Mishnah clause to named Sages without qualification.',
[], ['מתני׳','אין','כיצד נתן סלע','פחות מסלע והעשיר']
],
[
'Mishnah five-sela dispute followed by repeated minimum/maximum statement.',
'R. Meir says only one; Sages say all; anonymous closing range repetition.',
'If he possesses five selaim, R. Meir requires only one while Sages require all five. Closing range repeats minimum sela and maximum fifty; later Gemara derives intermediate amounts and aligns that repetition with Sages.',
'R"M is R. Meir, named position holder; חכמים collective opposing holder. Range repetition initially anonymous; later alignment is explicitly explained in context.',
'No explicit new interrogative; shared issue reconstructed as payment owed when five selaim available.',
'R. Meir: one in five-available case. Sages: all five in identical case. Do not infer a different financial condition to erase disagreement.',
'Opposed positions on same condition; following 7b:19–21 provides respective readings; 8a:3–4 explains repeated rule as Sages.',
'Read context beyond adjacent page until 8a:4. Preserve dispute and repetition separately; Rav Ada bar Ahava intervening two-vow cases do not replace this question.',
[], ['היו בידיו חמש סלעים','ר"מ אומר','וחכמים אומרים','אין נערכין פחות']
],
[
'Gemara asks source of lower limit and cites Leviticus with interpretive generalization.',
'Anonymous מנלן; דכתיב verse citation; כל ערכין שאתה מעריך לא יהו פחותין משקל interpretation.',
'Scriptural כל ערכך יהיה בשקל הקדש grounds the requirement that valuations not fall below a shekel. Following 7b:18 independently derives upper fifty limit; neither derivation should be truncated into an unexplained universal payment amount.',
'Anonymous Gemara asks and interprets; Scripture is quoted authority, not an amora named by proximity.',
'From where is minimum sela derived? Explicit מנלן; answered in row by verse and interpretation.',
'Anonymous minimum interpretation asserted. Later Sages reuse it against R. Meir alternative use of שקל, so preserve context without assigning current anonymous explanation exclusively by name.',
'Question answered by scriptural quotation/support and interpretation; continuation 7b:18 supplies upper endpoint and 7b:19–21 debates application.',
'Checked through 8a:4 for continuation of five-sela dispute and range repetition. Core ends here but no semantic boundary imposed at this row.',
[], ['<big><strong>גמ׳</strong></big>','אין נערכין פחות מסלע מנלן','דכתיב','כל ערכין שאתה מעריך']
]
]

assert len(notes)==len(j['core'])==20
layers=j['required_passes']
rows=[]
for ordinal,(source,note) in enumerate(zip(j['core'],notes),210):
    text=source['text']; atoms=[]
    # Exact manually selected anchors partition the entire original string, including tags.
    starts=[]; cursor=0
    for anchor in note[9]:
        p=text.index(anchor,cursor); starts.append(p); cursor=p+len(anchor)
    bounds=sorted(set([0,*starts,len(text)]))
    for a,b in zip(bounds,bounds[1:]):
        if b>a: atoms.append({'segment_id':source['id'],'start_char':a,'end_char':b,'quote':text[a:b]})
    rows.append({'original_ordinal':ordinal,'segment_id':source['id'],'ref':source['ref'],'source_index':source['source_index'],'text_sha256':source['text_sha256'],'literal_evidence_atoms':atoms,'passes':{layer:{'state':'completed','observation':note[k],'rationale':note[k],'origin':'source_paraphrase' if layer not in ['structure','edges','reconciliation'] else 'editorial_inference','uncertainty':note[8],'evidence_atom_indices':list(range(len(atoms)))} for k,layer in enumerate(layers)},'uncertainty':note[8]})
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
observations={'artifact_type':'independent_source_reader_observations_not_production_proposal','agent_id':'/root/arakhin_cycle5_fresh_reader','model_id':None,'block':1,'core_count':20,'coverage_cells':160,'source_sha256':sha(NATIVE.read_bytes()),'packet_sha256':sha(PACKET.read_bytes()),'status':'AI provisional; source-only independent observations; no comparison or canonical acceptance','offset_convention':'Python Unicode code points, half-open, original unmodified strings including markup','rows':rows,'context_read_for_core':['Arakhin 7a:11–18','Arakhin 7b:18–24','Arakhin 8a:1–4'],'context_credit':0,'open_uncertainties':['Arakhin 7b:7 parenthesized (לא) polarity unresolved','Arakhin 7b:10 literal Rav Nahman versus surrounding Rav Nahman bar Yitzhak identification','Arakhin 7b:6 external righteous-women inquiry setting and ruling not resolved locally'],'completed_utc':now}
exposure={'agent_id':'/root/arakhin_cycle5_fresh_reader','fresh_fork':True,'prior_semantic_access_before_assignment':False,'hash_ack_utc':'2026-12-06T18:27:13.1103565Z','neutral_packet_first_display':'After hash ACK, before mediated handoff; packet text displayed together with protocol/schema; no findings from other agents displayed.','semantic_start_recorded_utc':'2026-12-06T18:27:39.4489898Z','completion_utc':now,'accessed_inputs':[str(PACKET),str(NATIVE),'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1/PROTOCOL.md','C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1/schema.json'],'mediated_handoff':'Lead reported reading AGENT_HANDOFF and supplied exact-quote, attribution, continuation, uncertainty, source-preservation rules; lead instructed isolated reader not to read project handoff directly. No producer findings supplied.','producer_candidate_policy_review_exposure':False,'sibling_outputs_accessed':False,'authority_or_writer_ticket_accessed':False,'native_access':'Full bytes hashed and JSON parsed to verify all packet core/context strings; only packet rows semantically displayed.','packet_context_exposure':'Packet display and subsequent context display included context beyond immediately relevant core (through 9b:16); none credited as core.','all_eight_passes':'Interactive semantic review authored each segment/layer note; script packages notes and computes literal offsets only. Reconciliation notes are actual source-continuation/omission review.','no_canonical_write':True,'next_blocks':'Not activated; stop after block 1.'}
for name,obj in [('observations.json',observations),('exposure_timing.json',exposure)]:
    p=BASE/name
    with p.open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
for row in rows:
    src=next(x for x in j['core'] if x['id']==row['segment_id'])
    assert ''.join(a['quote'] for a in row['literal_evidence_atoms'])==src['text']
    for a in row['literal_evidence_atoms']: assert src['text'][a['start_char']:a['end_char']]==a['quote']
assert sum(len(r['passes']) for r in rows)==160
manifest={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'agent_id':exposure['agent_id'],'core_count':20,'coverage_cells':160,'verification':'20 source rows, 160 pass cells, evidence partition/substring checks passed','files':[{'path':str(BASE/name),'sha256':sha((BASE/name).read_bytes())} for name in ['observations.json','exposure_timing.json','build_reader.py']],'findings_disclosed_to_producer':False}
with (BASE/'freeze_manifest.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(manifest,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps({'completion':'frozen','files':manifest['files']+[{'path':str(BASE/'freeze_manifest.json'),'sha256':sha((BASE/'freeze_manifest.json').read_bytes())}]},indent=2))
