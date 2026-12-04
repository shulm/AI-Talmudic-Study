import json,pathlib,hashlib,re,datetime
B=pathlib.Path(__file__).resolve().parent.parent; O=B/'comparator'; F=B/'producer_r1'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=read(F/'PROPOSAL.json'); A=read(B/'producer/PROPOSAL.json'); L=read(F/'LINEAGE.json'); N=read(B/'NEUTRAL_JOB.json'); D=read(F/'DEPENDENCIES.json'); Obs=read(F/'PRODUCTION_OBSERVATIONS.json'); initial=read(O/'COMPARISON.json')
rs={r['id']:r for r in P['records']}; old={r['id']:r for r in A['records']}; pre='beh.next20.20261202r1.'
checks=[]
def check(n,v):checks.append({'check':n,'pass':bool(v)})
check('pinned proposal',sha(F/'PROPOSAL.json')=='5033715aca54943e7c57f88624532082e2d603602406a8201f26a79cf03a8731')
check('pinned freeze',sha(F/'FREEZE.json')=='b4e71f41f8f642112d897ab6df88f8cd9a1569889fc2affcb0afd1669f2f13ec')
for f,h in read(F/'FREEZE.json')['files'].items():check('frozen '+f,sha(F/f)==h)
check('initial comparison unchanged',sha(O/'COMPARISON.json')=='3d6dcf118c71444fc05366cf59148889c2bcb7afdd03953d6c1f3abdd6368371')
check('initial proposal unchanged',sha(B/'producer/PROPOSAL.json')==L['initial_proposal_sha256'])
S=read(pathlib.Path(N['source']['path']))['text'];refs={x['segment_id']:x['ref'] for x in N['core_segments']}
def source(ref):
 m=re.fullmatch(r'Bekhorot (\d+)([ab]):(\d+)',ref);return S[(int(m[1])-1)*2+(m[2]=='b')][int(m[3])-1]
check('source unchanged',sha(pathlib.Path(N['source']['path']))==N['source']['sha256'])
for r in P['records']:
 for e in r['evidence']:check('quote '+r['id'],e['segment_id'] in refs and source(refs[e['segment_id']])[e['start_char']:e['end_char']]==e['quote'])
 check('links '+r['id'],all(x in rs for x in r['links']))
 for k in ['claim_id','question_id','source_id','target_id']:
  if r['content'].get(k):check('content reference '+r['id']+' '+k,r['content'][k] in rs)
check('dependencies exact',D['same_proposal_links']=={r['id']:r['links'] for r in P['records'] if r['links']})
check('exact160',len(P['coverage'])==len({(x['segment_id'],x['layer']) for x in P['coverage']})==160)
for c in P['coverage']:
 check('coverage '+c['segment_id']+' '+c['layer'],all(i in rs and rs[i]['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in rs[i]['evidence']) for i in c['record_ids']))
 ob=[x for x in Obs['observations'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer']]
 check('observation '+c['segment_id']+' '+c['layer'],len(ob)==1 and ob[0]['record_ids']==c['record_ids'] and ob[0]['observation']==c['rationale'])
for sid,ref in refs.items():
 spans=sorted((e['start_char'],e['end_char']) for r in P['records'] if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==sid)
 check('partition '+ref,spans and spans[0][0]==0 and spans[-1][1]==len(source(ref)) and all(a[1]==b[0] for a,b in zip(spans,spans[1:])))
M=L['record_id_mapping']; extras=sorted(set(M)-set(old)); additions=sorted(set(rs)-{M[x] for x in old})
check('all210 prior IDs mapped',set(old)<=set(M) and all(M[x] in rs for x in old))
check('lineage has no fictitious initial IDs',not extras)
changes=[]
for i,r in old.items():
 new=rs[M[i]]
 if json.dumps(new,sort_keys=True).replace('20261202r1','20261202')!=json.dumps(r,sort_keys=True):changes.append(M[i])
resolution_ids={'D01':['c6sub','c6sub.p'],'D02':['c2milk','c2milk.p'],'D03':['e11first','e11gifts','e11shear','e11work','e11sub'],'D04':['e3holiness'],'D05':['e7fate'],'D06':['e8qualification'],'D07':['c6offer','c6offer.p','c6redeem','c6redeem.p','u15b_6'],'D08':['c6notraise','c6notraise.p','c6notred','c6notred.p','u16a_6'],'D09':['q7why','c7decree','c7decree.p']}
resolutions=[{'initial_defect':d,'revision_ids':[pre+i for i in ids],'status':'corrected_in_r1' if d not in ['D07','D08','D09'] else 'addressed_by_preserving_uncertainty','checked_records':[rs[pre+i] for i in ids]} for d,ids in resolution_ids.items()]
report={'kind':'exact_r1_post_comparison_recheck','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'proposal_sha256':sha(F/'PROPOSAL.json'),'initial_comparison_sha256':sha(O/'COMPARISON.json'),'verdict':'REWORK_TARGETED_PROVENANCE_ONLY','semantic_result':'All nine original findings addressed; no new semantic defect found in changed/new records and affected cells. D07/D08/D09 ambiguities remain explicit, not resolved by forced attribution.','checks':checks,'resolutions':resolutions,'changed_existing_ids':changes,'new_ids':additions,'lineage_defect':{'id':'R1P01','severity':'moderate','description':'record_id_mapping incorrectly includes16 nonexistent initial IDs for new revision records. Correct with append-only receipt separating210 actual prior mappings from16 additions; frozen proposal need not change.','fictitious_initial_ids':extras,'state':'awaiting_separate_correction_receipt'},'zero_cells':[{'ref':refs[x['segment_id']],'layer':x['layer'],'rationale':x['rationale']} for x in P['coverage'] if not x['record_ids']],'optional_granularity':'Two explicit unblemished initial premises and qualification edges checked as source-supported optional granularity; not retroactively counted as confirmed original omissions.','coverage':{'cores':20,'cells':160,'records':226,'zero_cells':sum(not x['record_ids'] for x in P['coverage']),'source_only_credit':False},'restrictions':{'canonical_promotion_authorized':False,'ml_eligible':False,'human_certification':False,'original_judgments_preserved':True}}
with (O/'R1_COMPARISON.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
receipt={'files':{'R1_COMPARISON.json':sha(O/'R1_COMPARISON.json'),'recheck_r1.py':sha(O/'recheck_r1.py')},'checks':len(checks),'failed_checks':[x for x in checks if not x['pass']],'semantic_findings_addressed':9,'zero_cells':report['coverage']['zero_cells'],'verdict':report['verdict']}
with (O/'R1_FREEZE.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt,indent=2));print('receipt_sha256',sha(O/'R1_FREEZE.json'))
