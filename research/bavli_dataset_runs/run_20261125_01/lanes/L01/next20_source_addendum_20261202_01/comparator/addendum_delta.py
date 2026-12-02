import json,pathlib,hashlib,re,datetime
B=pathlib.Path(__file__).resolve().parent.parent;O=B/'comparator'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
A=read(B/'source_reader/SOURCE_ONLY_ADDENDUM.json'); P=read(B/'producer_r1/PROPOSAL.json'); N=read(B/'NEUTRAL_JOB.json');S=read(pathlib.Path(N['source']['path']))['text'];pre='beh.next20.20261202r1.'
def src(ref):
 m=re.fullmatch(r'Bekhorot (\d+)([ab]):(\d+)',ref);return S[(int(m[1])-1)*2+(m[2]=='b')][int(m[3])-1]
checks=[]
def check(n,x):checks.append({'check':n,'pass':bool(x)})
check('addendum hash',sha(B/'source_reader/SOURCE_ONLY_ADDENDUM.json')=='fcb55cce7157cff9bc13d9bedf8a6a205210ff1e7a228adfba902256f1a182e6')
check('freeze hash',sha(B/'source_reader/ADDENDUM_FREEZE.json')=='bf9f28ee548bcd0d4be5bf4e6a6bbd12e32d520b8e2f814cdccbf7af98eafe7d')
check('r1 hash',sha(B/'producer_r1/PROPOSAL.json')=='5033715aca54943e7c57f88624532082e2d603602406a8201f26a79cf03a8731')
check('source hash',sha(pathlib.Path(N['source']['path']))==N['source']['sha256'])
fs={x['id']:x for x in A['findings']}; pc={(x['segment_id'],x['layer']):x for x in P['coverage']}; context=[]
for f in A['findings']:
 check('dependency '+f['id'],all(x in fs for x in f['dependency_ids']))
 for e in f['evidence']:
  check('source '+f['id'],src(e['ref'])[e['start_char']:e['end_char']]==e['quote'])
  if e['segment_id'] is None:context.append(e['ref'])
check('160 cells',len(A['coverage'])==len({(x['segment_id'],x['layer']) for x in A['coverage']})==160)
for d in A['dependency_integrity_mapping']:
 check('dependency mirror '+d['finding_id'],d['depends_on']==fs[d['finding_id']]['dependency_ids'] and d['exact_evidence']==fs[d['finding_id']]['evidence'])
qm=['q2','q2 c2h e2h','q3','q4','q5','q6','q6 c6offer c6redeem e6o e6r','q7red','q7why','q8','q8why','q16_3','q16_3','q16_6','q16_6','q7eat','q7eat']
questions=[]
for f,ids in zip([x for x in A['findings'] if x['layer']=='questions'],qm):
 status='matched_or_combined_question'
 note='Question meaning and applicable condition preserved in matched R1 formulation.'
 if f['id']=='SR_15b_2_ADD_question_2':status='granularity_exception_question_role_not_separate';note='אמאי challenge is fully paraphrased as rejected chronology c2h and correction e2h; q2 asks chronology. No lost substantive claim, but explicit challenge question is not separately typed. Recommend optional question or broaden q2; not counted as new confirmed substantive omission.'
 if f['id']=='SR_15b_6_ADD_question_2':status='granularity_exception_preserved_prior_judgment';note='Rhetorical disposal alternatives are represented by q6, blocked-option claims and support edges. Preserve prior acceptable-grouping judgment; optional separate rationale question would improve consistency with16a6.'
 questions.append({'finding_id':f['id'],'content':f['content'],'producer_ids':[pre+i for i in ids.split()],'assessment':status,'note':note})
em=['e3holiness','s1 e4extend_o e4extend_t','e6','e7fate','e8qualification','e12support','e11first e11gifts e11shear e11work e11sub','e13','s2 e1','e16_2r e16_2d','e16_3','e16_4','e16_7','e16_8','s4','','','','','e2h','e5','','','c5liable','e16_5k','e16_6o','e16_6r']
edges=[]
for f,ids in zip([x for x in A['findings'] if x['layer']=='edges'],em):
 n=f['id'];status='matched_or_equivalent_structure'
 if n in ['ADD_EDGE_LOCAL_3','ADD_EDGE_LOCAL_4']:status='confirmed_missing_distinction_edge'
 elif n.startswith('ADD_EDGE_ORIGINAL_') and int(n.rsplit('_',1)[1])>=15:status='context_only_no_extra_core_credit'
 elif n=='ADD_EDGE_LOCAL_5':status='condition_embedded_in_same_claim_acceptable'
 edges.append({'finding_id':n,'original_relation':f['content'],'producer_ids':[pre+i for i in ids.split()],'assessment':status})
defects=[]
for num,ref,stem,fid in [('AD01','Bekhorot 15b:10','c10','ADD_EDGE_LOCAL_3'),('AD02','Bekhorot 15b:12','c12','ADD_EDGE_LOCAL_4')]:
 defects.append({'id':num,'ref':ref,'source_evidence':src(ref),'reader_finding_id':fid,'producer_endpoint_ids':[pre+stem+'ma',pre+stem+'mb'],'category':'edge_omission','severity':'moderate','description':'Before-redemption misuse liability and after-redemption absence are separately captured claims but their explicit temporal distinction has no edge.','zero_cell':ref.endswith('10'),'action':'Add distinction edge between corresponding misuse claims; update edge coverage, reconciliation, observations and dependencies in a new frozen revision.','status':'open_targeted_rework'})
cells=[]
for c in A['coverage']:
 p=pc[(c['segment_id'],c['layer'])];status='compared_no_new_defect'
 if c['layer']=='attributions' and not p['record_ids']:status='anonymous_or_inherited_attribution_in_utterance_positions_acceptable'
 if c['layer']=='reconciliation':status='source_omission_observations_compared'
 if c['ref']=='Bekhorot 16a:3' and c['layer'] in ['claims','positions']:status='question_encoding_acceptable_no_affirmative_position'
 if c['ref'] in ['Bekhorot 15b:10','Bekhorot 15b:12'] and c['layer'] in ['edges','reconciliation']:status='targeted_rework_AD01' if c['ref'].endswith('10') else 'targeted_rework_AD02'
 cells.append({'ref':c['ref'],'layer':c['layer'],'reader_ids':c['finding_ids'],'producer_ids':p['record_ids'],'reader_zero':not c['finding_ids'],'producer_zero':not p['record_ids'],'assessment':status})
report={'kind':'finite_source_addendum_delta_comparison','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verdict':'REWORK_TARGETED','prior_adjudication_preserved':{'path':str(O/'R1_FINAL_ADJUDICATION.json'),'sha256':sha(O/'R1_FINAL_ADJUDICATION.json'),'new_information_effect':'Prior narrow acceptance is preserved historically; current combined-evidence verdict requires two targeted edge additions. No automatic carry-forward acceptance.'},'input_hashes':{str(p.relative_to(B)):sha(p) for p in [B/'source_reader/SOURCE_ONLY_ADDENDUM.json',B/'source_reader/ADDENDUM_FREEZE.json',B/'producer_r1/PROPOSAL.json']},'checks':checks,'coverage_cells':cells,'question_mappings':questions,'edge_mappings':edges,'defects':defects,'zero_adjudication':'All10 reader zero-question cells agree with R1. Reader has no zero edge cells. R1 15b10 zero edge is defective under newly explicit temporal relation;15b12 has edges but omits same temporal distinction. Anonymous attribution and reconciliation finding counts differ by representation, not automatic omissions.','explicitness_adjudication':'Reader editorial_reconstruction tags on15b8 qualification/15b11 contrast/15b13 inclusion do not force R1 source_explicit to be error: restrictions, אבל contrast and לאתויי inclusions are textually explicit; graph endpoint selection remains an annotation act. Retain differing original judgments.','claims_delta':'88 addendum claims repeat frozen original propositions; previous mappings remain applicable with R1 milk addition, corrected efficacy, optional initial unblemished premises and qualified reasoning attribution. No new claim content identified.','context_null_ids':{'resolved_by_original_ref':sorted(set(context)),'policy':'Exact-ref original source slices checked. Null IDs only in context evidence are not extra core ownership or unresolved canonical links.'},'scope':{'core_count':20,'cells':160,'reader_zero_question_cells':10,'producer_zero_cells':41,'new_questions_checked':17,'edges_checked':27,'new_sample':False,'duplicate_credit':False,'source_only_comparator_credit':False},'canonical_promotion_authorized':False,'ml_eligible':False,'human_certification':False}
with (O/'ADDENDUM_DELTA_REVIEW.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
receipt={'report_sha256':sha(O/'ADDENDUM_DELTA_REVIEW.json'),'script_sha256':sha(O/'addendum_delta.py'),'checks':len(checks),'failures':[x for x in checks if not x['pass']],'verdict':report['verdict'],'confirmed_new_edge_omissions':2,'question_granularity_exceptions':2}
with (O/'ADDENDUM_DELTA_FREEZE.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt,indent=2));print('freeze_sha256',sha(O/'ADDENDUM_DELTA_FREEZE.json'))
