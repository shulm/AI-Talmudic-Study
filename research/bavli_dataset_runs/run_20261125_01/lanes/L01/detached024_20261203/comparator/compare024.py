import json, pathlib, hashlib, datetime, collections
import jsonschema
P=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/readiness_next20_20261203_01')
O=P/'comparator'; J=P.parent/'bavli_bekhorot'
C=pathlib.Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/source_only_common')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
 p=O/n
 with p.open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
job=read(P/'NEUTRAL_JOB.json');prod=read(P/'producer/PROPOSAL.json');reader=read(P/'source_reader/SOURCE_ONLY_READING.json')
source=read(pathlib.Path(job['source']['path'])); inv=read(J/'source_inventory.json'); byref={r['ref']:r for r in inv}
texts={r['id']:source['text'][r['source_index'][0]][r['source_index'][1]] for r in inv}
account=read(P/'source_reader/SOURCE_ACCOUNTING.json')
for c in account['context_annotated']:texts[c['segment_id']]=texts[byref[c['ref']]['id']]
core={c['segment_id']:c['ref'] for c in job['core_segments']}; refs={v:k for k,v in core.items()}
basefile=J/'snapshots/7c1177a70785e137fc37f6d0ebaf407ec725642247ba1c8369202858ebffeb64.json';base=read(basefile)
base_records={r['id']:r for r in base['records']}; pr={r['id']:r for r in prod['records']};rr={r['id']:r for r in reader['records']}
expected={'producer/PROPOSAL.json':'a9196408f52136a6399464b071371b469a3f55035224f7c5ad06e54eaa847f9b','producer/FREEZE.json':'bff7a6435faa504d19e0e909cbf57c5504d36ada9574c2844d62d26105d127ef','source_reader/SOURCE_ONLY_READING.json':'f1149072fc578d78a6a920167d8104084b3e9fbcbdd92509c007dd318dd71cff'}
hashcheck={k:sha(P/k)==v for k,v in expected.items()}
rf=next((P/'source_reader').glob('FREEZE_MANIFEST_*.json'));hashcheck['reader_freeze_filename']=sha(rf)==rf.stem.removeprefix('FREEZE_MANIFEST_')
hashcheck['source']=sha(pathlib.Path(job['source']['path']))==job['source']['sha256'];hashcheck['base_snapshot']=sha(basefile)==basefile.stem
for c in job['core_segments']:assert hashlib.sha256(texts[c['segment_id']].encode()).hexdigest()==c['text_sha256']
def audit(x,existing):
 errors=[];allr=existing|{r['id']:r for r in x['records']}
 jsonschema.validate(x,read(C/'schema.json'))
 for r in x['records']:
  for e in r['evidence']:
   if texts[e['segment_id']][e['start_char']:e['end_char']]!=e['quote']:errors.append(['quote',r['id']])
  for link in r['links']:
   if link not in allr:errors.append(['link',r['id'],link])
  c=r['content']
  if r['layer']=='edges':
   typ={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
   for k in ['source_id','target_id']:
    if c[k] not in allr or allr[c[k]]['layer'] not in typ:errors.append(['edge',r['id'],k])
  if r['layer']=='positions':
   for k,layer in [('claim_id','claims'),('question_id','questions')]:
    if c[k] is not None and (c[k] not in allr or allr[c[k]]['layer']!=layer):errors.append(['position',r['id'],k])
 for sid in core:
  intervals=sorted((e['start_char'],e['end_char']) for r in x['records'] if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid)
  cursor=0
  for a,b in intervals:
   if a!=cursor:errors.append(['partition',sid,a,cursor])
   cursor=b
  if cursor!=len(texts[sid]):errors.append(['partition_end',sid])
 expectedcells={(s,l) for s in core for l in job['required_layers']}
 actual=[(c['segment_id'],c['layer']) for c in x['coverage']]
 if set(actual)!=expectedcells or len(actual)!=160:errors.append(['coverage_grid'])
 for c in x['coverage']:
  if c['extraction_state']!='completed' or not c['rationale']:errors.append(['coverage_state',c])
  for rid in c['record_ids']:
   r=allr[rid]
   if (c['layer']!='reconciliation' and r['layer']!=c['layer']) or not any(e['segment_id']==c['segment_id'] for e in r['evidence']):errors.append(['coverage_ref',rid])
 tails={i for i,r in allr.items() if r['layer']=='structure' and r['content']['boundary']!='closed'}
 if set(x['open_tails'])!=tails or len(x['open_tails'])!=len(tails):errors.append(['open_tails'])
 return {'errors':errors,'schema_pass':True,'records':len(x['records']),'cells':len(actual),'zero_cells':sum(not c['record_ids'] for c in x['coverage']),'open_tail_count':len(tails),'checks':'Exact raw Unicode quotes; 20 primary partitions; full160 grid; same-layer/same-segment coverage; graph endpoint types; positions FKs; links and open tails. Producer dependencies resolved against pinned accepted snapshot; reader context namespace mapped only for source text lookup, not native submission.'}
checks={'hashes':hashcheck,'producer':audit(prod,base_records),'reader_custom':audit(reader,{}),'reader_native_original':'Not compatible: six context segment IDs are detached placeholders. Parent original native failure and mapped-only native success retained in BOTH_FREEZES_VERIFIED.json. Comparator independently validates source/ref mapping and graph here, does not claim original native replay.','base_snapshot_sha256':sha(basefile),'parent_mapped_validation_sha256':sha(P/'BOTH_FREEZES_VERIFIED.json')}
assert all(hashcheck.values()) and not checks['producer']['errors'] and not checks['reader_custom']['errors']
findings=[]
def finding(id,who,short,layer,pids,rids,evidence,category,severity,analysis,action):
 ev=[]
 for ref,quote in evidence:
  sid=refs.get('Bekhorot '+ref,byref.get('Bekhorot '+ref,{}).get('id'));t=texts[sid];start=t.index(quote);ev.append({'ref':'Bekhorot '+ref,'segment_id':sid,'start_char':start,'end_char':start+len(quote),'quote':quote})
 findings.append(dict(id=id,affected=who,title=short,layer=layer,producer_record_ids=['beh.n024.20261203.'+i for i in pids],reader_record_ids=['sr024.'+i for i in rids],evidence=ev,category=category,severity=severity,analysis=analysis,required_action=action,resolution_state='OPEN_FROZEN_COMPARISON'))
finding('D01','producer','Actual citation linked as quotation of a counterfactual','edges',['eb7quote','b7gentile','b7counter'],['cB7a','cB7b','qB7'],[('16b:7','אדתני סיפא אבל מקבלין צאן ברזל מן העובד כוכבים ליפלוג וליתני בדידה')],'wrong_relation','major','The gentile-permission clause is actually cited; the same-Israelite risk distinction is Rava’s counterfactual alternative. The former does not quote the latter. The reader keeps these separate and links the question to Abaye.','Replace quotation edge with a source-grounded contrast/support-to-objection relation using appropriate endpoints; retain actual quotation versus hypothetical condition distinction.')
finding('D02','producer','Ownership inference is not a quotation','edges',['eb3','b3infer','b1child'],['eB3','cB3','cB1a'],[('16b:3','למימרא דכיון דלא נקט מרא זוזי ברשותא דמרא קיימא')],'wrong_relation','major','The Mishnah exemption grounds a queried inference about jurisdiction; b3infer does not quote b1child. Reader eB3 represents support from exemption to inference.','Replace quotation with support directed from exemption to queried ownership inference; retain queried/nonfinal status.')
finding('D03','producer','Category-to-rule support direction reversed','edges',['e9analogy','a9redeem','a9name'],['c09a','c09b'],[('16a:9','תמורת קדשים מיקריא מה קדשים לא מיתכלי אלא בפדיון אף תמורתן נמי לא מיתכלי אלא בפדיון')],'wrong_direction','moderate','The category identification supports applying the redemption rule by analogy. e9analogy instead makes the redemption rule support the category name and calls that source-explicit. Reader does not assert that reverse edge.','Reverse the support direction or encode an explicitly qualified analogy with suitable endpoints. Preserve the independent inability-to-redeem obstacle.')
finding('D04','producer','Required attribution pass omits cited and inherited voices','attributions',[],['a11','a11anon','a12','a13','a14','a15','aB2','aB3','aB4','aB4t','aB10','aB10quote','aB12'],[('16a:11','תניא נמי הכי'),('16a:15','מתני׳'),('16b:4','ורמינהו אין מקבלין צאן ברזל מישראל'),('16b:10','תנן'),('16b:12','דאורחיה דעובד כוכבים למיתפס בנה')],'omission','major','Ten producer attribution cells are zero despite quoted/anonymous voices or inherited named scope:16a11–15,16b2–4,16b10,16b12. Named-only extraction cannot justify completed none-found here because schema includes anonymous,collective,quoted_authority. Producer utterances/positions often preserve the semantics elsewhere; this is layer omission rather than a false named identity. Additional incomplete nonzero attribution cells16a10,16b1,16b7,16b9 omit cited authorities alongside retained named voices.','Create evidence-anchored attribution records for these voices, including Rav Yehuda reconstructed continuation at16b12; distinguish cited teaching from quoting/objection voice; update coverage and omission observations. Do not invent a name for anonymous material.')
finding('D05','producer','Asserted received tradition mislabeled as challenged','claims',['a11trad','a11trad.p','a12trad','a12trad.p','b6name','b6name.p','b6split','b6split.p'],['c11b','c12a','c12b','qB6a','qB6b'],[('16a:11','חמש חטאות מתות הילכתא גמירי לה'),('16a:12','תמורת אשם נמי הילכתא היא כל שבחטאת מתה באשם רועה'),('16b:6','צאן ברזל קרית ליה ועוד מאי פסקא')],'status_conflation','moderate','Being used to challenge another claim is not itself being challenged. The tradition premises are retained in16a13, but producer labels their content and positions challenged. Rava’s two objections likewise receive generic challenged-locally positions, obscuring that they challenge Abaye and are not answered away. Reader asserts the tradition and uses questions for Rava.','Use asserted for accepted tradition premises; preserve objection edges. For Rava use question records alone or explicit objection-role/status positions, without suggesting his objections were refuted. Preserve Abaye as challenged/replaced.')
finding('D06','reader','Fallback seizure loses inherited nonpayment condition','claims', ['b8young','b8young.p'],['cB8c','pB8c'],[('16b:8','דאילו אתי עובד כוכבים בעי זוזי ולא יהיב ליה תפיס לה לבהמה ואי לא משכח לה לבהמה תפיס ולדות דידה')],'condition_omission','moderate','Reader cB8c/pB8c retains only animal unavailable. The fallback remains inside the unpaid demand scenario, explicitly retained by producer b8young. A detached claim could otherwise imply unconditional seizure merely because the animal is absent.','Add inherited demand-and-nonpayment condition to reader claim and position, or explicit dependency making inherited conditions machine-resolvable; preserve original reader artifact.')
finding('D07','producer','Post-redemption condition absent from local death/redemption claims','claims',['a9weak','a9weak.p','a10death','a10death.p'],['c09c','p09c','c10a'],[('16a:6','ותמורתו לאחר פדיונו מתה'),('16a:9','והא לא אלימא למיתפס פדיונה'),('16a:10','מנין לתמורת פסולי המוקדשין שמתה')],'condition_omission','moderate','Producer ties a10death by support edge to accepted context c6die, so the context is recoverable, but local claim/position conditions are empty and generic scope says only local argument. Reader expressly conditions c09c and qualifies c10a uncertainty. The death/ineffective redemption statement concerns post-redemption substitution rather than every substitute of disqualified offerings.','Carry post-redemption substitution into conditions or an explicit scoped dependency for these claims/positions; do not remove contextual source wording or broaden the ruling.')
save('DISCREPANCIES.json',findings)
# Reader-derived claim denominator: manually compared propositions, allowing splits/merges.
mapping={
'c09a':['a9name'],'c09b':['a9redeem'],'c09c':['a9weak'],'c10a':['a10death'],'c10b':['a10need'],'c10c':['a10other'],'c11a':['a11verse'],'c11b':['a11trad'],'c11c':['a11guilt'],'c12a':['a12trad'],'c12b':['a12trad'],'c13a':['a13return'],'c13b':['a13verseonly'],'c13c':['a13death'],'c13d':['a13tradonly'],'c13e':['a13lav'],'c14':['a14analogy'],'cB1a':['b1child'],'cB1b':['b1grand'],'cB1c':['b1replace'],'cB1d':['b1great'],'cB1e':['b1rsg'],'cB1f':['b1rsg'],'cB2a':['b2ewe','b2goat'],'cB2b':['b2sign'],'cB3':['b3infer'],'cB4a':['b4rule'],'cB4b':['b4infer'],'cB5':['b5dist'],'cB7a':['b7gentile'],'cB7b':['b7counter'],'cB8a':['b8both'],'cB8b':['b8seize'],'cB8c':['b8young'],'cB8d':['b8interest'],'cB8e':['b8rule'],'cB9h1':['b9h1'],'cB9h2':['b9h2'],'cB9j1':['b9y2'],'cB9j2':['b9y3'],'cB10a':['b10infer'],'cB11a':['b11general'],'cB11b':['b11even'],'cB12a':['b12custom'],'cB12b':['b12custom'],'cB12c':['b12exempt'],'cB12d':['b12liable'],'cB13a':['b13rsg'],'cB13b':['b13y'],'cB9lemma':['b9lemma'],'cB10quote':['b10quote']}
rc={r['id'] for r in reader['records'] if r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence'])}
assert rc=={'sr024.'+k for k in mapping}
claimrows=[{'reader_claim_id':'sr024.'+k,'producer_claim_ids':['beh.n024.20261203.'+v for v in vs],'judgment':'Substantive proposition represented; consult discrepancy ledger for condition/status/atomicity distinctions'} for k,vs in mapping.items()]
save('CLAIM_OMISSION_CROSSWALK.json',{'reader_core_claim_denominator':len(rc),'wholly_missing_propositions_observed':0,'not_a_recall_estimate':True,'reason':'Exact20 convenience scope; two AI readings share source and may share omissions. Merged propositions are not missing propositions; conditions and layer omissions remain defects.','rows':claimrows})
notes={
'16a:9':'Abaye inherited from16a8; sacred-category/redemption/impossibility represented. No new question. Condition and support-direction repairs D03/D07.',
'16a:10':'Baraita derivation, allocation objection, alternate verse all represented. Rav Nahman is supported report, not newly speaking. Missing quoted/anonymous attribution D04; post-redemption D07.',
'16a:11':'Baraita, tradition objection and rejected guilt-substitute reassignment retained. Reader rejected versus producer hypothetical with explicit later rejection is legitimate temporal granularity. D04/D05 apply.',
'16a:12':'Tradition and correspondence both represented; producer merges two reader claims. No new explicit question. D04/D05 apply.',
'16a:13':'Restored derivation, both counterfactuals and their corrections present. No new question; anonymous attribution D04.',
'16a:14':'Alternative analogy preserved. Antecedent uncertainty legitimate, no named alternative invented. Anonymous attribution D04.',
'16a:15':'Heading continues into16b1; producer case claim versus reader cross-page legal claims is boundary granularity, not missing rulings. Edge/question zero justified; attribution D04.',
'16b:1':'Four baseline/replacement rulings plus RSG extension/reason preserved. Producer merges extension/reason. Reader lacks explicit dissent edge: relation is visible in claims and should be made explicit if required graph completeness is claimed. Attribution D04.',
'16b:2':'Both species directions and exception preserved; producer splits reader disjunction. Maternal/relevant signs wording not exact taxonomic threshold. Attribution D04.',
'16b:3':'Queried ownership inference retained; D02 relation and D04 attribution.',
'16b:4':'Actual interest rule distinguished from inferred jurisdiction and contradiction. D04 attribution. challenged versus asserted inference concerns dialectical stage, not alone a new finding.',
'16b:5':'Abaye risk allocation remains challenged/replaced. Actor grammatically implicit; neither reading forced definitive assignment. No new question.',
'16b:6':'Two explicit Rava rhetorical questions present. Reader zero claims/positions is reasonable; producer meta-objection claims are not substantive extra law. Clarify generic status D05.',
'16b:7':'Actual gentile clause, hypothetical Israelite-risk division and third objection retained. D01 quotation and D04 cited authority.',
'16b:8':'Rava replaces Abaye; animal then offspring seizure, creditor interest and exemption rule preserved. Reader fallback condition D06.',
'16b:9':'Lemma and four generation outcomes preserved. Rav Huna and Rav Yehuda kept distinct, neither Rav. Reader distinction versus producer objection encodes opposition with different granularity; no fabricated historical exchange. Lemma attribution D04.',
'16b:10':'Repeated Mishnah and restrictive inference retained; no final defeat. Reader explicit question versus producer assertive refutation is reasonable representational difference; if normalized as question, editorial-reconstruction is safer. D04 cited/anonymous voices.',
'16b:11':'Both no-replacement and even-replacement limbs preserved; אמר לך identified as reconstructed reply. No new interrogative.',
'16b:12':'Seizure custom, equivalence to nonreplacement and two generation outcomes retained; producer merges first two reader claims. Pronoun uncertainty preserved. Inherited attribution D04.',
'16b:13':'Repeated RSG teaching and initial fit to Rav Yehuda retained. Reader question crosses17a1; producer zero questions inside fragment is legitimate boundary choice. Both preserve continuation/defenses and alternative versions through17a3; no terminal winner.'}
pc={(c['segment_id'],c['layer']):c for c in prod['coverage']};rcov={(c['segment_id'],c['layer']):c for c in reader['coverage']}
cells=[]
for sid,ref in core.items():
 for layer in job['required_layers']:
  a=pc[sid,layer];b=rcov[sid,layer]
  issues=[f['id'] for f in findings if any(e['segment_id']==sid for e in f['evidence']) and (f['layer']==layer or layer=='reconciliation' or (f['layer']=='claims' and layer=='positions'))]
  # D04 spans entire affected cells, not merely example evidence locations.
  if layer in ['attributions','reconciliation'] and ref.split()[1] in ['16a:10','16a:11','16a:12','16a:13','16a:14','16a:15','16b:1','16b:2','16b:3','16b:4','16b:7','16b:9','16b:10','16b:12'] and 'D04' not in issues:issues.append('D04')
  cells.append({'ref':ref,'segment_id':sid,'layer':layer,'producer_record_ids':a['record_ids'],'reader_record_ids':b['record_ids'],'producer_result':a['extraction_result'],'reader_result':b['extraction_result'],'producer_zero_rationale':a['rationale'] if not a['record_ids'] else None,'reader_zero_rationale':b['rationale'] if not b['record_ids'] else None,'review_status':'TARGETED_REWORK' if issues else 'REVIEWED_WITH_GRANULARITY_NOTES','discrepancy_ids':issues,'source_observation':notes[ref.split()[1]]})
save('ALL_160_CELLS.json',cells);save('MECHANICAL_CHECKS.json',checks)
report={'verdict':'REWORK_TARGETED','scope':'Bekhorot16a9–16b13 exact20,160cells','producer_sha256':expected['producer/PROPOSAL.json'],'reader_sha256':expected['source_reader/SOURCE_ONLY_READING.json'],'comparator':'/root/bek_next20_comparator_capacity','independence':'Distinct comparator. No producer/reader semantic exposure before both freezes; comparison is necessarily label-exposed and is not a third blind source reading. Reader blindness is declared in its receipt, not independently telemetered.','summary':'All160 cells and51 reader-derived core claims compared. No wholly missing reader-derived claim proposition observed after allowing merges/splits. Six producer findings and one reader condition finding require targeted repair. Layer omissions and wrong graph relations prevent clean acceptance despite passing mechanical checks.','structure':'Producer5 multi-segment structures and reader26 segment structures (20core+6context) partition every core character. Differences in fragments/open tails are legitimate; producer existing context tails retained and references resolve active accepted records.','omission_observations':'Both packets include per-segment actual source-specific omission observations rather than empty completion labels. These are process evidence, not successful omission guarantees: D04 remains despite producer reconciliation completion.','source_accounting':{'core_reviewed':20,'cells_reviewed':160,'tractate_denominator':1957,'comparator_new_source_credit':0,'reader_declared_core_credit':20,'context_credit':0,'context_actually_read_by_comparator':['Bekhorot16a6–8','Bekhorot17a1–3'],'duplicate_production_or_review_credit':False},'reasonable_differences':['Structure grouping and continuation fragments','Composite utterances versus split utterances','16b6 question-only versus meta-objection claims/positions, subject to D05 status repair','16b10 assertive refutation versus question representation','16b13 question completed in17a1 versus no new core-local question','Merged source claim/reason at16b1 and16b12; split species directions at16b2'],'uncertainties_preserved':['Implicit risk-bearing actor16b5/8','Generational pronouns and bנה referent','אמר לך as reconstructed defense','Two variants17a2–3; no final victory from truncated16b13'],'reader_conformance':checks['reader_native_original'],'boundaries':'No canonical submit, corrected producer output, human scholarly certification, tractate acceptance, promotion, or ML admission. Any changed record and dependent views require new finite recheck.','ml_eligible':False,'task_eligible_counts':{'scholar_choice':0,'demanding_QA':0,'argument_extraction_admitted':0},'artifacts':['ALL_160_CELLS.json','CLAIM_OMISSION_CROSSWALK.json','DISCREPANCIES.json','MECHANICAL_CHECKS.json'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
save('COMPARISON.json',report)
files={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='FREEZE.json'}
save('FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'immutable_original_comparison':True,'producer_and_reader_originals_unchanged':all(sha(P/k)==v for k,v in expected.items()),'canonical_writes':False})
print(json.dumps({'verdict':report['verdict'],'comparison_sha256':sha(O/'COMPARISON.json'),'freeze_sha256':sha(O/'FREEZE.json'),'findings':len(findings),'cells':len(cells),'reader_claim_denominator':len(mapping),'mechanical_errors':checks['producer']['errors']+checks['reader_custom']['errors']}))
