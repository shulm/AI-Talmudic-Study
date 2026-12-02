import pathlib,sys,json,hashlib,copy
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent;R=O.parent
P=pathlib.Path('F:/Sefaria_QA/sanhedrin172_repair_preparation_20261130')
PUB=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L02/sanhedrin172_repair_20261130')
JOB=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sanhedrin')
ROOT=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
sys.path.insert(0,str(ROOT/'research/bavli_integration_release_v2'));import admission
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
checks=[]
def ck(n,v):
 checks.append(dict(check=n,passed=bool(v)))
 assert v,n
priorhash={p.name:sha(p) for p in (R/'delegated172').iterdir() if p.is_file()}
manifest=read(PUB/'MANIFEST.json');ck('published manifest pin',sha(PUB/'MANIFEST.json')=='758dca5971c9415aade7c68bad07d4fc5718d82a7c1e5a980b4fd24520ebfa66')
for f,h in manifest['files'].items():ck('published '+f,sha(PUB/f)==h)
a=read(P/'authorization.json');c=read(P/'promotion_compatibility.json')
ck('authorization exact',sha(P/'authorization.json')=='3970a6aab62369b854c24f4079b4aad99a70bf927ca923a8b80ec4a7ee731590')
ck('independent review exact',sha(PUB/'independent_review/VERDICT.json')=='4aed3c73d7597778a9dd362a57c96f4d2c60637f22cb42dade3bdcc9c0333244')
ck('runner pin',sha(runner.__file__)==c['runner_sha256']);ck('gateway pin',sha(admission.__file__)==c['gateway_sha256'])
ck('owner published and canonical',read(PUB/'OWNER.json')==read(JOB/'OWNER.json')=={'owner':'/root/sanhedrin','epoch':2})
j,segs=runner.load(JOB);ck('job published exact',read(PUB/'JOB.json')==j)
ck('source pin',j['source_sha256']==c['source_sha256'])
target=a['expected_snapshot_sha256'];baseh=a['base_snapshot_sha256'];ph=a['proposal_sha256']
ck('assigned target',target=='fdce751c391e8f9effb24929e895c62da53f02d2f5ae0539f173dc662bd25e1e')
ck('assigned proposal',ph=='302371bbbfd95925d888de37fe5cbd0946660ff72eead812a1a171f1f5965ad2')
ck('exact canonical successor',sha(JOB/'snapshots'/f'{target}.json')==target)
accepted=read(PUB/'snapshots'/f'{target}.json');base=read(PUB/'snapshots'/f'{baseh}.json');p=read(P/'proposal.json')
ck('proposal pin',sha(P/'proposal.json')==ph);ck('candidate exact',sha(P/'candidate_snapshot.json')==target)
s=runner.empty();chain=[]
for h in accepted['proposals']:
 raw=PUB/'proposals'/f'{h}.json';ck('proposal hash '+h,sha(raw)==h);pr=read(raw)
 ck('proposal owner '+h,pr['owner']=='/root/sanhedrin' and pr['epoch']==2)
 old=s['proposals'];s=runner.validate_apply(s,pr,segs,j);s['proposals']=old+[h];sh=runner.sha(runner.encoded(s));chain.append(dict(proposal_sha256=h,snapshot_sha256=sh))
 ck('canonical intermediate hash '+sh,sha(JOB/'snapshots'/f'{sh}.json')==sh)
ck('five proposal replay',len(chain)==5 and runner.encoded(s)==runner.encoded(accepted) and runner.sha(runner.encoded(s))==target)
ck('base exact',chain[-2]['snapshot_sha256']==baseh)
coord=lambda x:{(c['segment_id'],c['layer']) for c in x['coverage'] if c['extraction_state']=='completed'}
ck('coordinates unchanged',coord(base)==coord(s));ck('prerequisites',admission.check_prerequisites(s['coverage'],list(segs))['pass'])
ck('38 per layer',all(v==38 for v in runner.report(s,segs)['completed_by_layer'].values()))
ck('open tails unchanged',base['open_tails']==s['open_tails'])
oldmap={r['id']:r for r in base['records']};newmap={r['id']:r for r in s['records']};propmap={r['id']:r for r in p['records']};lineage=read(P/'record_lineage.json')
mapping={r['supersedes']:r['id'] for r in p['records'] if r.get('supersedes')}
def remap(x):
 if isinstance(x,str):return mapping.get(x,x)
 if isinstance(x,list):return [remap(v) for v in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
for line in lineage:
 old=oldmap[line['original_id']];new=propmap[line['successor_id']]
 ck('lineage original '+old['id'],runner.sha(runner.encoded(old))==line['original_record_sha256'])
 ck('lineage successor '+new['id'],runner.sha(runner.encoded(new))==line['successor_proposal_record_sha256'])
 if line['reason'].startswith('dependency-only'):
  for k in ['content','evidence','uncertainty','origin','links','layer']:ck('dependency unchanged '+new['id']+' '+k,remap(old[k])==new[k])
for rid,r in oldmap.items():
 expected=dict(r,release_state='superseded') if rid in mapping else r
 ck('original retained '+rid,newmap[rid]==expected)
ck('bounded record counts',len(p['records'])==23 and len(mapping)==16 and len(p['records'])-len(mapping)==7)
for r in p['records']:
 for e in r['evidence']:ck('source span '+r['id'],segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'])
# Independently reconstruct all deterministic export content in memory, without invoking locking export/submit/replay.
expected={l+'.jsonl':b''.join(runner.encoded(r) for r in s['records'] if r['layer']==l) for l in runner.LAYERS[:-1]}
expected['coverage.json']=runner.encoded(s['coverage']);expected['qualification.json']=runner.encoded(dict(snapshot_sha256=target,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'))
expected['unresolved.json']=runner.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']])
active=[r for r in s['records'] if r['release_state']=='valid']
for st in [r for r in active if r['layer']=='structure']:
 ids={e['segment_id'] for e in st['evidence']};rows=[r for r in active if any(e['segment_id'] in ids for e in r['evidence'])]
 expected['per_sugya/'+runner.sha(st['id'].encode())+'.json']=runner.encoded(dict(structure=st,records=rows,selection='segment-overlap context, not semantic containment'))
for folder in ['export_a','export_b']:
 actual={f.relative_to(P/folder).as_posix():sha(f) for f in (P/folder).rglob('*') if f.is_file() and f.name!='manifest.json'}
 ck(folder+' reconstructed',actual=={k:runner.sha(v) for k,v in expected.items()})
ck('idempotency read-only membership',ph in s['proposals'])
prior=read(R/'delegated172/evidence.json');assert len([f for f in prior['findings'] if f['id'] in ['P1','P2','P3']])==3
byref={v['ref']:v for v in segs.values()}
def ev(ref):
 r=byref[ref];return dict(ref=ref,segment_id=r['id'],start_char=0,end_char=len(r['text']),quote=r['text'])
findings=[dict(id='P1',verdict='SATISFIED_IN_EXACT_SUCCESSOR',records=['sanh.r172.c30u','sanh.r172.c31u','sanh.r172.c30p','sanh.r172.c31p'],assessment='Allocating utterances now have anonymous Gemara textual voice. Rava and Rav Aha remain correctly assigned as holders rejecting/accepting Shmuel. Quoted Shmuel qualification and patronymic distinctions remain intact.',source_evidence=[ev('Sanhedrin 3a:7')]),dict(id='P2',verdict='SATISFIED_IN_EXACT_SUCCESSOR',records=['sanh.r172.c34u','sanh.r172.c34','sanh.r172.c34a','sanh.r172.c34p','sanh.r172.penalty_doctrine_c','sanh.r172.penalty_doctrine_p','sanh.r172.penalty_condition_edge'],assessment='Narrator conditional compatibility assessment has anonymous voice/attribution and empty holder list. The underlying penalty doctrine is separately reported with unnamed holder, null question link, and qualification relation. No named attribution or final ruling is invented. Money alternative and replacement enumeration rationale remain unchanged.',source_evidence=[ev('Sanhedrin 3a:9'),ev('Sanhedrin 3a:10'),ev('Sanhedrin 3a:11'),ev('Sanhedrin 3b:1')]),dict(id='P3',verdict='SATISFIED_IN_EXACT_SUCCESSOR',records=['sanh.r172.e29','sanh.r172.count12_edge','sanh.r172.count23_edge'],assessment='Answer endpoint now uses third cumulative count c41; support links connect c39 to c40 to c41. All count propositions and Yoshiyah attribution are unchanged. This answers the local source-of-three question without asserting a universally final derivation. Yonatan and the rejected דורשין תחילות reconstruction remain continuation constraints.',source_evidence=[ev('Sanhedrin 3b:2'),ev('Sanhedrin 3b:3'),ev('Sanhedrin 3b:4')])]
ck('P1 voice',all(newmap[x]['content']['textual_voice']=='סתמא דגמרא' for x in ['sanh.r172.c30u','sanh.r172.c31u']))
ck('P2 separated holder',newmap['sanh.r172.c34p']['content']['holder_candidates']==[] and newmap['sanh.r172.penalty_doctrine_p']['content']['question_id'] is None)
ck('P3 answer endpoint',newmap['sanh.r172.e29']['content']['source_id']=='sanh.nov30.c41')
limits=['U1 rhetorical-question granularity remains unresolved.','U2 baraita transmission-chain semantics remains unresolved.','U3 non-exact-principal wording clarification remains recommended.','Limited Rava-to-q07 answer relation omission remains open.','Reader R1/R2/R3 limitations remain separately preserved; reader is not gold.','Only P1/P2/P3 and exact dependency lineage rechecked; no whole20core or tractate clean certification.']
ck('delegated172 unchanged',priorhash=={p.name:sha(p) for p in (R/'delegated172').iterdir() if p.is_file()})
write('validation.json',dict(status='PASS',checks=checks,chain=chain,report=runner.report(s,segs),method='Exact immutable target selection; five-proposal read-only validate_apply replay; no CURRENT substitution and no submit/replay/export mutation. Independent byte reconstruction of both export sets. Idempotency verified by membership predicate, not a mutating submit.',published_manifest_sha256=sha(PUB/'MANIFEST.json'),authorization_sha256=sha(P/'authorization.json'),independent_review_sha256=sha(PUB/'independent_review/VERDICT.json'),chronology_limit='Authorization and pre-submit review exact bindings verified. Publication commit supplied by coordinator and local receipt; remote chronology not independently queried.'))
write('evidence.json',dict(findings=findings,original_findings=[f for f in prior['findings'] if f['id'] in ['P1','P2','P3']],context_read='Original source Sanhedrin3a:5–3b:13; continuation constrains the three-count derivation and does not receive full-context credit.',context_qualification='3b:4 rejects a general initial-word-exposition dispute;3b:6–11 limit Yoshiyah/Judah comparison;3b:12–13 preserve monetary majority rule. No continuation extraction newly certified.',retained_limits=limits,source_sha256=j['source_sha256']))
write('verdict.json',dict(artifact_kind='bounded_exact_successor_recheck',status='PASS_P1_P2_P3_ONLY_WITH_RETAINED_RESTRICTIONS',reviewer='/root/compare_sanhedrin172',exposure='NONBLIND; producer repair, original172 findings and external review seen. This verdict independently checks actual successor, not inherited PASS.',snapshot_sha256=target,base_snapshot_sha256=baseh,proposal_sha256=ph,owner='/root/sanhedrin',epoch=2,findings=[{'id':f['id'],'verdict':f['verdict']} for f in findings],prior172_verdict_sha256=sha(R/'delegated172/verdict.json'),initial_verdict_preserved=True,validation_sha256=sha(O/'validation.json'),evidence_sha256=sha(O/'evidence.json'),retained_limits=limits,source_credit=0,comparison_credit=0,original_plan_credit=0,full_admission=False,eligibility_change=False,human_certification=False,production_mutation=False))
write('hashmanifest.json',dict(files={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='hashmanifest.json'},delegated172_unchanged=priorhash,source_credit=0,comparison_credit=0))
print(json.dumps(dict(checks=len(checks),verdict_sha256=sha(O/'verdict.json'),hashmanifest_sha256=sha(O/'hashmanifest.json'))))
