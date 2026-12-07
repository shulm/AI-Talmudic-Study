import json, pathlib, hashlib, re, collections, datetime
B=pathlib.Path(__file__).resolve().parent.parent
O=B/'comparator'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
P=read(B/'producer/PROPOSAL.json'); R=read(B/'source_reader/SOURCE_ONLY_READING.json'); N=read(B/'NEUTRAL_JOB.json'); OBS=read(B/'producer/PRODUCTION_OBSERVATIONS.json'); D=read(B/'producer/DEPENDENCIES.json')
prefix='beh.next20.20261202.'
records={x['id']:x for x in P['records']}
S=read(pathlib.Path(N['source']['path']))['text']
def source(ref):
 m=re.fullmatch(r'Bekhorot (\d+)([ab]):(\d+)',ref);return S[(int(m[1])-1)*2+(m[2]=='b')][int(m[3])-1]
refs={x['segment_id']:x['ref'] for x in N['core_segments']}
checks=[]
def check(name,ok): checks.append({'check':name,'pass':bool(ok)})
expected={'producer/FREEZE.json':'17d9b84a9d64e19e7adb5373b7ebd692be7933da6ae0ba33fabb9e2357162b9e','producer/PROPOSAL.json':'0a997bb9392482b965dc3d544b99319e10b48b448abdd77d272c24409108b','source_reader/SOURCE_ONLY_READING.json':'5447541cede393f948fd5c012564ddf3c0d1673f508131dbe34a3993a9c28e62','source_reader/FREEZE_RECEIPT.json':'1175daefeadfe84a9c62a18d2675ee207daee7717118b6cb92ad9c32053a87a1'}
for f,h in read(B/'producer/FREEZE.json')['files'].items(): expected['producer/'+f]=h
for f,h in expected.items():check('hash '+f,sha(B/f)==h)
check('source hash',sha(pathlib.Path(N['source']['path']))==N['source']['sha256'])
for d in N['common_documents']:check('common '+pathlib.Path(d['path']).name,sha(pathlib.Path(d['path']))==d['sha256'])
for r in P['records']:
 for e in r['evidence']:check('quote '+r['id'],e['segment_id'] in refs and source(refs[e['segment_id']])[e['start_char']:e['end_char']]==e['quote'])
 check('links '+r['id'],all(x in records for x in r['links']))
for r in R['readings']:
 e=r['evidence'];check('reader quote '+r['id'],source(e['ref'])[e['start_char']:e['end_char']]==e['quote'])
for x in N['core_segments']:
 check('core text '+x['ref'],hashlib.sha256(source(x['ref']).encode()).hexdigest()==x['text_sha256'])
 spans=sorted((e['start_char'],e['end_char']) for r in P['records'] if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==x['segment_id'])
 check('partition '+x['ref'],spans and spans[0][0]==0 and spans[-1][1]==len(source(x['ref'])) and all(a[1]==b[0] for a,b in zip(spans,spans[1:])))
check('160 unique cells',len(P['coverage'])==len({(x['segment_id'],x['layer']) for x in P['coverage']})==160)
for c in P['coverage']:check('coverage membership '+refs[c['segment_id']]+' '+c['layer'],all(i in records and records[i]['layer']==c['layer'] for i in c['record_ids']))
check('dependency exact link inventory',D['same_proposal_links']=={r['id']:r['links'] for r in P['records'] if r['links']})
check('open tails resolve',all(i in records for i in P['open_tails']))
maps={
'15b_2':['u15b_2 c2a c1milk','c2h','c2a','c2b'],
'15b_3':['c3o','c3t'],'15b_4':['q4 c3o c3t','c4o','c4t'],
'15b_5':['q5','c5a','c5b'],'15b_6':['c6death','c6offer','c6redeem'],
'15b_7':['c7old c7new','q7red','c7new','c7new','c7decree'],
'15b_8':['q8','c8no','c8analogy','c8first','c8no c8analogy'],
'15b_9':['a9s e12support','c9first c9gifts','c9shear c9work','c9sub'],
'15b_10':['c10mb','c10ma','c10off','c10red','c10ded','c10gen'],
'15b_11':['c11first c11gifts c11shear c11work c11sub','c11first c11gifts','c11shear c11work','c11sub'],
'15b_12':['c12mb','c12ma','c12off','c12red','c12ded','c12gen'],
'15b_13':['c13out','s2 u15b_13 c1milk'],'16a_1':['c1milk'],
'16a_2':['c2red','c2same'],'16a_3':['q16_3','q16_3 e16_3'],
'16a_4':['c4no','c4redword','c4dedword'],'16a_5':['c5exempt','c5liable','c5liable','c5altar'],
'16a_6':['c6sub','c6die','c6notraise','c6notred','c6die'],
'16a_7':['q7eat','q7eat e16_7','c7sub c7desc','c7eat'],'16a_8':['c8class','c8subs','c8orig c8subs']}
mapping=[]
for r in R['readings']:
 for j,c in enumerate(r['claims']):
  ids=[prefix+i for i in maps[r['id'][3:]][j].split()] if r['core'] else []
  mapping.append({'reader_claim_id':c['id'],'ref':r['ref'],'original_reader_proposition':c['proposition'],'producer_ids':ids,'assessment':('context_only_no_core_credit' if not r['core'] else 'wording_error_D01' if c['id']=='SR_16a_6_c1' else 'partial_lemma_capture_D02' if c['id']=='SR_15b_2_c1' else 'represented_in_question_or_conditions_acceptable_granularity' if c['id'] in ['SR_15b_4_c1','SR_15b_5_c1','SR_15b_8_c1','SR_15b_11_c1','SR_16a_3_c1','SR_16a_3_c2','SR_16a_7_c1','SR_16a_7_c2'] else 'substantive_match')})
def defect(id,ref,ids,category,severity,reader,worker,action,state='open_targeted_rework'):
 return dict(id=id,ref=ref,evidence={'start_char':0,'end_char':len(source(ref)),'quote':source(ref)},producer_ids=[prefix+i for i in ids.split()],category=category,severity=severity,original_reader=reader,producer_judgment=worker,proposed_action=action,resolution_state=state)
defects=[
defect('D01','Bekhorot 16a:6','c6sub c6sub.p','efficacy_vs_permission','major','SR_16a_6_c1: substitution operates before and after redemption.','The cited lemma permits effecting substitution.','Replace permits with effects/operates; preserve conditions and distinguish legal efficacy from permission. Recheck dependent position and reconciliation.'),
defect('D02','Bekhorot 15b:2','u15b_2 c2a','partial_claim_omission','minor','SR_15b_2_c1 includes both offspring and milk prohibition after redemption.','Milk retained only as full-segment lemma evidence/observation; c2a captures offspring. Milk claim at16a1 is a separate occurrence.','Add explicit quoted milk prohibition at15b2 with governing category; retain distinct occurrence16a1. Do not extend offspring conception reasoning to milk.'),
defect('D03','Bekhorot 15b:11','c11first c11gifts c11shear c11work c11sub','edge_omission_zero_cell','moderate','Reader relation SR_15b_11 -> SR_15b_9 distinction.','Edge cell empty despite observation Contrasts15b9.','Add supported distinction linkage between corresponding regimes; revise zero-edge and reconciliation observations.'),
defect('D04','Bekhorot 15b:3','c3o c2b e3','edge_omission','moderate','Reader relation SR_15b_3 -> SR_15b_2 support.','e3 answers q3 but q3 has no link to preceding consecration proposition.','Add support or equivalent explicit graph path from offspring derivation to c2b.'),
defect('D05','Bekhorot 15b:7','c7new q5 q6','edge_omission','moderate','Reader relation SR_15b_7 -> SR_15b_5 answer.','Corrected procedure has correction edge only, no answer link to fate question.','Add answer relation connecting corrected treatment to fate question; no invented named dispute.'),
defect('D06','Bekhorot 15b:8','c8no c7new','edge_omission','moderate','Reader relation SR_15b_8 -> SR_15b_7 qualification.','Any-sacrifice refusal answers local question but is not linked to same-sacrifice procedure.','Add qualification link or explicit equivalent path.'),
defect('D07','Bekhorot 15b:6','c6offer.p c6redeem.p u15b_6','unqualified_named_attribution','moderate','Reader separates Rav Huna death ruling from anonymous explanatory reasoning.','Positions assign rationales directly to Rav Huna, without uncertainty.','Qualify as anonymous explanation supporting Rav Huna; preserve possible attribution as uncertainty rather than definite named speech. Update utterance voice.','unresolved_attribution_requires_qualification'),
defect('D08','Bekhorot 16a:6','c6notraise.p c6notred.p u16a_6','unqualified_named_attribution','moderate','Reader separates transmitted death ruling from anonymous rationale.','Positions assign rationale to Rav Nahman reporting Rabbah bar Avuha.','Retain chain for death ruling; label rationale anonymous or attribution uncertain, and update utterance voice.','unresolved_attribution_requires_qualification'),
defect('D09','Bekhorot 15b:7','q7why c7decree','uncertainty_loss','minor','Reader preserves uncertainty about exact reach of decree rationale.','q7why asks why impose the reported procedure without preserving compressed referent uncertainty.','Retain uncertainty about rationale target; avoid treating procedure referent as certain.','unresolved_source_ambiguity')]
relids=['','s1','e6','','','e12support','','e13','s2 e1','e16_2r e16_2d','e16_3','e16_4','e16_7','e16_8','s4','','','','']
relass=['missing_D04','structure_continuation_acceptable','matched','missing_D05','missing_D06','matched','missing_D03','matched','structure_and_qualification_equivalent','matched','matched','matched','matched','matched','context_open_tail_preserved','context_support_recorded_in_reader_not_core_extraction','context_only','context_only','context_only']
relations=[dict(reader_relation={k:v for k,v in r.items() if k!='evidence'},producer_ids=[prefix+i for i in ids.split()],assessment=a) for r,ids,a in zip(R['relations'],relids,relass)]
cells=[]
for x in OBS['observations']:
 relevant=[d['id'] for d in defects if d['ref']==x['ref'] and (x['layer']=='reconciliation' or (x['layer']=='edges' and d['category'].startswith('edge')) or (x['layer'] in ['positions','utterances','attributions'] and 'attribution' in d['category']) or (x['layer'] in ['claims','positions'] and d['id'] in ['D01','D02']) or (x['layer']=='questions' and d['id']=='D09'))]
 cells.append({'ref':x['ref'],'layer':x['layer'],'producer_ids':x['record_ids'],'zero':not x['record_ids'],'original_observation':x['observation'],'assessment':'targeted_rework' if relevant else 'checked_no_additional_defect','defect_ids':relevant})
report={'artifact_kind':'exact_version_independent_comparison','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'comparator':'/root/comparator_capacity_20261202','verdict':'REWORK_TARGETED','scope':{'core_count':20,'cells':160,'context_read_by_comparator':'Bekhorot14a:1–16a:15; original pinned edition, including all exact20 and continuation16a9–14','reader_context91':'self-declaration retained; not independently counted/replayed as91','cohort':'coordinator_scoped_exact20_not_probability_sample','source_only_credit_for_comparator':False},'input_hashes':{f:sha(B/f) for f in expected},'checks':checks,'claim_mapping':mapping,'relation_mapping':relations,'cell_matrix':cells,'discrepancies':defects,'boundary_adjudication':'Reader three topic groupings versus producer four structures is reasonable granularity; exact character ownership passes. Reader empty open_tails reflects completed contextual reading; producer s4 remains extraction-open at16a8, appropriately. Producer s1 open_left reflects inherited context.','question_adjudication':'15b6 rhetorical how-to question is represented by q6 and two blocked options; acceptable grouping.16a3 zero claims/positions is acceptable interrogative encoding, not an omission.15b4 unblemished premise survives in q4 plus c3o/c3t; acceptable grouping, no extra missing-claim verdict.','attribution_adjudication':'Western→Hanina, Nahman→Rabbah bar Avuha, Ravina questioner, Rav Sheshet respondent, unnamed alternatives, hypothetical Rav Huna answer, Rav Amram objection and Rabbi Akiva principle are preserved, subject to D07/D08 rationale attribution caution.','dependency_adjudication':'All proposal links resolve and inventory matches; no existing-record dependencies. Semantic missing edges listed separately. Neither context-only records nor frozen reader findings are canonical dependencies.','prefreeze_engineering_note':'Producer reported initial open_tail descriptor validation failure, corrected to IDs before frozen proposal; not a semantic retry and not a mutation of frozen artifact.','restrictions':{'canonical_promotion_authorized':False,'ml_eligible':False,'human_certification':False,'task_eligible_count':0,'original_judgments_preserved':True,'metered_api_calls':0}}
(O/'COMPARISON.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
summary={'verdict':report['verdict'],'checks':len(checks),'failed_checks':[x for x in checks if not x['pass']],'core_claims':sum(1 for x in mapping if x['assessment']!='context_only_no_core_credit'),'context_claims':sum(1 for x in mapping if x['assessment']=='context_only_no_core_credit'),'cells':len(cells),'zero_cells':sum(x['zero'] for x in cells),'discrepancies':len(defects),'files':{f:sha(O/f) for f in ['COMPARISON.json','compare.py']}}
(O/'FREEZE.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
