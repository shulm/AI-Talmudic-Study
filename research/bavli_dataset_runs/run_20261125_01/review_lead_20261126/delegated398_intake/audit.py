from pathlib import Path
import json,hashlib,runpy,copy
O=Path(__file__).resolve().parent
C=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20_20261203/comparisons');R=C.parent
W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';P=L/'taanit/detached_20261203_058';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(C/'recheck059_FREEZE.json','07f57b555ce9a9f8ca72f98e925f8a364c2c650461399a34eaf833caac1828a0')
for name in ['FREEZE.json','recheck059_FREEZE.json']:
 f=read(C/name)
 for n,h in f.get('files',f.get('sha256',{})).items():pin(C/n,h)
report=read(C/'recheck059_report.json');receipt=read(C/'recheck059_receipt.json')
for x in read(C/'input_hashes.json')+report['inputs']:pin(x['path'],x['sha256'])
for name in ['FREEZE.json','FINAL_FREEZE.json']:
 for n,h in read(R/name)['sha256'].items():pin(R/n,h)
for p in (L/'audit/TA_RECHECK059_20261203_011').iterdir():
 if p.is_file():pins[str(p)]=sha(p)
for n in ['recheck059_FREEZE.json','recheck059_report.json','recheck059_receipt.json','recheck059_prefreeze_failure.json','recheck059_prefreeze_scope_check.py.txt']:
 assert (C/n).read_bytes()==(L/'audit/TA_RECHECK059_20261203_011'/n).read_bytes()
prior=O.parent/'delegated392_intake'
for p in prior.iterdir():
 if p.is_file():pins[str(p)]=sha(p)
a=read(prior/'audit.json');supp=read(prior/'MAPPING_EXTENT_SUPPLEMENT.json')
j=read(R/'NEUTRAL_JOB.json');pin(j['source']['path'],j['source']['sha256']);raw=read(j['source']['path'])['text'];ss={}
for i,page in enumerate(raw):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode()).hexdigest()[:20];ss[sid]={'id':sid,'text':t,'ref':f'Taanit {i//2+1}'+('a' if i%2==0 else 'b')+f':{k+1}','source_index':[i,k]}
runner=W/'research/bavli_production_v1/runner.py';pin(runner,j['native_validator']['sha256']);ns=runpy.run_path(str(runner),run_name='intake398_native')
before={str(p):sha(p) for p in J.rglob('*') if p.is_file()}
cur=read(J/'CURRENT.json');owner=read(J/'OWNER.json');assert cur['snapshot_sha256']==receipt['canonical_snapshot_sha256'];assert owner=={'owner':'L04/taanit_resume_20261126','epoch':3}
base=read(J/'snapshots'/(cur['snapshot_sha256']+'.json'));p0=read(P/'proposal.json');fix=read(P/'repair059.json');rf=read(P/'REPAIR059_FREEZE.json');contract={k:p0[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
s0=ns['validate_apply'](copy.deepcopy(base),p0,ss,contract);s0['proposals']=base['proposals']+[sha(P/'proposal.json')];assert ns['encoded'](s0)==(P/'detached_snapshot.json').read_bytes()
s1=ns['validate_apply'](copy.deepcopy(s0),fix,ss,contract);s1['proposals']=s0['proposals']+[sha(P/'repair059.json')];assert ns['encoded'](s1)==(P/'detached059_snapshot.json').read_bytes()
pins[str(P/'detached059_snapshot.json')]=sha(P/'detached059_snapshot.json')
old={r['id']:r for r in s0['records']};allnew={r['id']:r for r in s1['records']};active={k:r for k,r in allnew.items() if r['release_state']=='valid'};new={r['id']:r for r in fix['records']};mapping={r['supersedes']:r['id'] for r in new.values() if r.get('supersedes')}
assert len(mapping)==20 and len(new)==22 and mapping==report['mapping']==rf['mapping'];assert report['repair_records']==fix['records']
for k,v in mapping.items():assert k not in active and v in active and old[k]['evidence']==new[v]['evidence'] and old[k]['layer']==new[v]['layer']
for k,r in old.items():
 if k not in mapping:assert allnew[k]==r
assert not any(r['layer'] in ['structure','claims','edges','questions'] for r in new.values())
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():assert ss[x['segment_id']]['text'][x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(fix);walk(report)
for r in active.values():
 c=r['content'];deps=list(r['links'])
 if r['layer']=='positions':deps += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if r['layer']=='edges':deps += [c['source_id'],c['target_id']]
 if r['layer']=='attributions' and r['id'] in new:deps += [c['scope']]
 assert all(x in active for x in deps),r['id']
assert len(fix['coverage'])==160
expected={(s['id'],l) for s in ss.values() if s['ref'] in j['core_refs'] for l in j['required_layers']}
assert {(c['segment_id'],c['layer']) for c in fix['coverage']}==expected
for c in fix['coverage']:
 assert c['rationale'].strip() and c['extraction_state']=='completed'
 if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
assert fix['open_tails']==p0['open_tails']
assert set().union(*(set(x['record_ids']) for x in report['judgments']))==set(new)
assert report['retained_findings']==['S01 reader side','R01','R02','R03','G01','G02']
assert before=={str(p):sha(p) for p in J.rglob('*') if p.is_file()}
out={'status':'QUALIFIED_PASS_EXACT_PRODUCER_REPAIR_ONLY','candidate_sha256':sha(P/'detached059_snapshot.json'),'proposal_sha256':sha(P/'repair059.json'),'native_check':'Own read-only validate_apply canonical frozen base +058 +059, with proposal-history append; exact bytes reproduced. Historical base chain not replayed. No comparator helper executed.','supersessions':20,'additions':2,'cells':160,'zero_cells':sum(not c['record_ids'] for c in fix['coverage']),'exact_quote_instances':quotes,'base_records':len(base['records']),'initial_candidate_records':len(s0['records']),'repaired_historical_records':len(s1['records']),'repaired_active_records':len(active),'new_window_active_records':len(p0['records'])+2,'all_unrelated_records_unchanged':True,'canonical_all_file_count_unchanged':len(before),'canonical_coverage':721,'projected_coverage':741,'source_credit':0,'comparison_credit':0,'mapping':mapping,'judgments_attributed_same_comparator':report['judgments'],'retained_findings':report['retained_findings'],'retained_restrictions':report['retained_restrictions'],'original_findings':a['original_comparison']['findings'],'original_mapping_limit':a['mapping_scope'],'supplement_limitation':supp['limitation'],'failure_history':[read(C/'recheck059_prefreeze_failure.json'),read(P/'REPAIR059_PREFREEZE_FAILURE.json')],'limitations':['No fresh semantic reading or certification. Six-source reread is comparator declaration, not intaker telemetry.','Producer P01/P02/S01 pass does not resolve reader S01/R01/R02/R03 or G01/G02.','Original392 exact cell inventories are not exhaustive pairwise correspondences; context records remain separately scoped.','No new observation artifact supplied by repair059: native coverage/rationales and frozen comparator evidence are checked; no invented separate observation ledger.','Native mechanical validation does not adjudicate scholarly correctness. No promotion/admission authority.'],'technical_blockers':[]}
for n,obj in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:out[k] for k in ['status','candidate_sha256','repaired_active_records','exact_quote_instances','zero_cells']}))
