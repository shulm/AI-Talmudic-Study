import json,pathlib,hashlib,re,datetime
B=pathlib.Path(__file__).resolve().parent.parent;O=B/'comparator';F=B/'producer_r2'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=read(F/'PROPOSAL.json');A=read(B/'producer_r1/PROPOSAL.json');L=read(F/'LINEAGE.json');D=read(F/'DEPENDENCIES.json');N=read(B/'NEUTRAL_JOB.json');obs=read(F/'PRODUCTION_OBSERVATIONS.json');S=read(pathlib.Path(N['source']['path']))['text'];refs={x['segment_id']:x['ref'] for x in N['core_segments']};rs={x['id']:x for x in P['records']};old={x['id']:x for x in A['records']};checks=[]
def check(n,v):checks.append({'check':n,'pass':bool(v)})
def src(ref):
 m=re.fullmatch(r'Bekhorot (\d+)([ab]):(\d+)',ref);return S[(int(m[1])-1)*2+(m[2]=='b')][int(m[3])-1]
check('proposal pin',sha(F/'PROPOSAL.json')=='cd5ea9eadb0bca213edf424c5a1230b065c199c61e51da99746f513b0f64867a')
check('freeze pin',sha(F/'FREEZE.json')=='ac9068965f957e37b075bfb2e8dcb55e6594529ca37fdb5eb5db07b93db0261c')
for f,h in read(F/'FREEZE.json')['files'].items():check('file '+f,sha(F/f)==h)
check('source unchanged',sha(pathlib.Path(N['source']['path']))==N['source']['sha256'])
check('r1 preserved',sha(B/'producer_r1/PROPOSAL.json')==L['previous_proposal_sha256'])
M=L['record_id_mapping'];check('exact prior mapping',set(M)==set(old) and len(M)==226)
for k,v in M.items():check('prior record unchanged '+k,v in rs and json.dumps(rs[v],sort_keys=True).replace('20261202r2','20261202r1')==json.dumps(old[k],sort_keys=True))
add=set(rs)-set(M.values());check('exact2 additions',add==set(L['new_record_ids'])=={'beh.next20.20261202r2.e10temporal','beh.next20.20261202r2.e12temporal'})
for r in P['records']:
 check('links '+r['id'],all(x in rs for x in r['links']))
 for e in r['evidence']:check('source quote '+r['id'],e['segment_id'] in refs and src(refs[e['segment_id']])[e['start_char']:e['end_char']]==e['quote'])
check('dependency exactness',D['same_proposal_links']=={r['id']:r['links'] for r in P['records'] if r['links']})
check('160 unique cells',len(P['coverage'])==len({(c['segment_id'],c['layer']) for c in P['coverage']})==160)
for c in P['coverage']:
 check('coverage links '+c['segment_id']+' '+c['layer'],all(i in rs and rs[i]['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in rs[i]['evidence']) for i in c['record_ids']))
 o=[x for x in obs['observations'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer']]
 check('observation '+c['segment_id']+' '+c['layer'],len(o)==1 and o[0]['record_ids']==c['record_ids'] and o[0]['observation']==c['rationale'])
for num in ['10','12']:
 e=rs['beh.next20.20261202r2.e'+num+'temporal'];check('edge endpoints '+num,e['content']=={'explicitness':'source_explicit','relation':'distinction','source_id':'beh.next20.20261202r2.c'+num+'ma','target_id':'beh.next20.20261202r2.c'+num+'mb'})
print('CHANGED OBSERVATIONS')
changed_obs=[x for x in obs['observations'] if x['ref'] in ['Bekhorot 15b:10','Bekhorot 15b:12'] and x['layer'] in ['edges','reconciliation']]
for x in changed_obs:print(x['ref'],x['layer'],x['observation'])
assert all(x['pass'] for x in checks)
report={'kind':'exact_r2_final_delta_adjudication','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verdict':'ACCEPT_PARTIAL_WITH_EXCEPTIONS','scope':'Exact20/all8passes detached proposal only; no whole-tractate acceptance','proposal_sha256':sha(F/'PROPOSAL.json'),'producer_freeze_sha256':sha(F/'FREEZE.json'),'lineage_sha256':sha(F/'LINEAGE.json'),'prior_delta_review_sha256':sha(O/'ADDENDUM_DELTA_REVIEW.json'),'checks':checks,'resolutions':[{'id':'AD01','status':'corrected','record_id':'beh.next20.20261202r2.e10temporal'},{'id':'AD02','status':'corrected','record_id':'beh.next20.20261202r2.e12temporal'}],'new_records':[rs[k] for k in sorted(add)],'changed_observations':changed_obs,'counts':{'cores':20,'cells':160,'records':228,'zero_cells':sum(not c['record_ids'] for c in P['coverage']),'unchanged_remapped_prior_records':226},'qualification_preservation':'All226 prior record bodies, evidence, statuses and uncertainty arrays exactly preserved under identifier substitution. Prior source ambiguity, optional question granularity exceptions, open extraction tails, context-only limitations and no full-tractate review remain. No additional semantic defect found in two new edges.','historical_verdicts':'Original REWORK_TARGETED, r1 acceptance, and addendum REWORK_TARGETED preserved in their immutable files; this event resolves only the latest exact revision.','canonical_promotion_authorized':False,'ml_eligible':False,'human_certification':False,'new_independent_sample':False,'duplicate_credit':False,'source_only_comparator_credit':False}
with (O/'R2_FINAL_ADJUDICATION.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
receipt={'report_sha256':sha(O/'R2_FINAL_ADJUDICATION.json'),'script_sha256':sha(O/'recheck_r2.py'),'checks':len(checks),'failed_checks':[],'verdict':report['verdict'],'counts':report['counts']}
with (O/'R2_FINAL_FREEZE.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt,indent=2));print('freeze_sha256',sha(O/'R2_FINAL_FREEZE.json'))
