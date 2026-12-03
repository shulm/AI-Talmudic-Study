import json,hashlib,re,subprocess
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/readiness_20261202_01');W=Path('C:/Users/David/.codex/worktrees/l01-production-20261125/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L01/next20_source_addendum_20261202_01';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
prior=rd(R/'delegated324_intake/audit.json')
for f,h in rd(R/'delegated324_intake/INPUT_HASHES.json').items():pin(f,h)
add=rd(B/'source_reader/SOURCE_ONLY_ADDENDUM.json');freeze=rd(B/'source_reader/ADDENDUM_FREEZE.json');pin(freeze['addendum_path'],freeze['addendum_sha256']);pin(add['original_reading_path'],add['original_reading_sha256'])
for x in add['allowed_inputs']:pin(x['path'],x['sha256'])
original=rd(add['original_reading_path']);source=rd(next(x['path'] for x in add['allowed_inputs'] if 'Sefaria-Export' in x['path']));schema=rd(R/'source_only_common/schema.json');core=prior['core_refs'];quotes=0;sidref={}
def evidence(e):
 global quotes
 ref=e.get('ref') or sidref[e['segment_id']];m=re.fullmatch(r'Bekhorot (\d+)([ab]):(\d+)',ref);pi=2*(int(m[1])-1)+(m[2]=='b');si=int(m[3])-1;t=source['text'][pi][si];cid='seg_'+H(f"Bekhorot|{source['versionTitle']}|{pi}|{si}".encode())[:20];sidref[cid]=ref
 if e.get('segment_id'):assert e['segment_id']==cid
 assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote'];quotes+=1;return ref,len(t)
def walk(x):
 if isinstance(x,dict):
  if {'quote','start_char','end_char'}<=x.keys():evidence(x)
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(original);walk(add);findings={x['id']:x for x in add['findings']};assert len(findings)==258;deps={x['finding_id']:x for x in add['dependency_integrity_mapping']};assert set(deps)==set(findings);parts={r:[] for r in core};source_graph_nonproduction=[]
for k,x in findings.items():
 assert deps[k]['depends_on']==x['dependency_ids'] and deps[k]['exact_evidence']==x['evidence'] and deps[k]['layer']==x['layer']
 for t in x['dependency_ids']:assert t in findings
 c=x['content']
 if x['layer']=='positions':
  for t in c['claim_ids']:assert findings[t]['layer']=='claims'
 if x['layer']=='edges':
  for key in ['source_id','target_id']:assert c[key] in findings
  if any(findings[c[key]]['layer']=='original_reading_anchor' for key in ['source_id','target_id']):source_graph_nonproduction.append(k)
 if x['layer']=='structure' and c['primary']:
  for e in x['evidence']:
   if e['ref'] in parts:parts[e['ref']].append((e['start_char'],e['end_char']))
for ref,spans in parts.items():
 end=0
 for start,stop in sorted(spans):assert start==end;end=stop
 assert end==evidence(next(e for x in findings.values() for e in x['evidence'] if e['ref']==ref))[1]
assert len(add['coverage'])==160 and len({(x['ref'],x['layer']) for x in add['coverage']})==160;zeros=[]
for c in add['coverage']:
 assert c['ref'] in core and c['rationale'] and c['extraction_state']=='completed';assert bool(c['finding_ids'])==(c['extraction_result']=='records_found')
 for k in c['finding_ids']:assert findings[k]['layer']==c['layer'] and any(e['ref']==c['ref'] for e in findings[k]['evidence'])
 if not c['finding_ids']:zeros.append(c)
assert zeros==add['zero_ledgers']['all_zero_cells'] and len(zeros)==10
for r in original['readings']:
 for c in r['claims']:assert findings[c['id']]['content']['proposition']==c['proposition']
for name,report,script in [('ADDENDUM_DELTA_FREEZE.json','ADDENDUM_DELTA_REVIEW.json','addendum_delta.py'),('R2_FINAL_FREEZE.json','R2_FINAL_ADJUDICATION.json','recheck_r2.py')]:
 f=rd(B/'comparator'/name);pin(B/'comparator'/report,f['report_sha256']);pin(B/'comparator'/script,f['script_sha256'])
for f,h in rd(B/'producer_r2/FREEZE.json')['files'].items():pin(B/'producer_r2'/f,h)
delta=rd(B/'comparator/ADDENDUM_DELTA_REVIEW.json');verdict=rd(B/'comparator/R2_FINAL_ADJUDICATION.json');r1=rd(B/'producer_r1/PROPOSAL.json');r2=rd(B/'producer_r2/PROPOSAL.json');lineage=rd(B/'producer_r2/LINEAGE.json');mapping=lineage['record_id_mapping'];records={x['id']:x for x in r2['records']};assert len(records)==228 and len(mapping)==226
Draft202012Validator(schema).validate(r2)
def remap(x):
 if isinstance(x,str):return mapping.get(x,x)
 if isinstance(x,list):return [remap(v) for v in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
for x in r1['records']:assert remap(x)==records[mapping[x['id']]]
assert set(records)-set(mapping.values())==set(lineage['new_record_ids']);walk(r2)
for k,x in records.items():
 for t in x['links']:assert t in records
 c=x['content']
 if x['layer']=='positions':
  assert records[c['claim_id']]['layer']=='claims'
  if c.get('question_id'):assert records[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  for key in ['source_id','target_id']:assert records[c[key]]['layer'] in allowed
assert set(r2['open_tails'])=={k for k,x in records.items() if x['layer']=='structure' and x['content']['boundary']!='closed'}
assert len(r2['coverage'])==160
for c in r2['coverage']:
 assert c['rationale'] and c['extraction_state']=='completed'
 for k in c['record_ids']:assert k in records and (c['layer']=='reconciliation' or records[k]['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in records[k]['evidence'])
assert sum(not c['record_ids'] for c in r2['coverage'])==40
assert {x['finding_id'] for x in delta['question_mappings']}=={k for k,x in findings.items() if x['layer']=='questions'}
assert {x['finding_id'] for x in delta['edge_mappings']}=={k for k,x in findings.items() if x['layer']=='edges'}
parts2={ref:[] for ref in core}
for x in records.values():
 if x['layer']=='structure' and x['content']['primary']:
  for e in x['evidence']:
   ref=sidref[e['segment_id']]
   if ref in parts2:parts2[ref].append((e['start_char'],e['end_char']))
for ref,spans in parts2.items():
 end=0
 for start,stop in sorted(spans):assert start==end;end=stop
 assert end==evidence(next(e for x in findings.values() for e in x['evidence'] if e['ref']==ref))[1]
dependencies=rd(B/'producer_r2/DEPENDENCIES.json');assert dependencies['open_tails']==r2['open_tails'];assert dependencies['same_proposal_links']=={k:x['links'] for k,x in records.items() if x['links']}
observations=rd(B/'producer_r2/PRODUCTION_OBSERVATIONS.json')['observations'];coverage={(x['segment_id'],x['layer']):x for x in r2['coverage']};assert len(observations)==160 and {(x['segment_id'],x['layer']) for x in observations}==set(coverage)
for x in observations:
 assert x['record_ids']==coverage[x['segment_id'],x['layer']]['record_ids'] and x['observation'];evidence(x['source_evidence'])
head=subprocess.check_output(['git','-C',str(W),'rev-parse','c24ac17f']).decode().strip();git_files=subprocess.check_output(['git','-C',str(W),'ls-tree','-r','--name-only',head,'--',P.relative_to(W).as_posix()]).decode().splitlines();gitpins={}
for f in git_files:
 b=subprocess.check_output(['git','-C',str(W),'show',head+':'+f]);assert b==(W/f).read_bytes();gitpins[f]=H(b)
for f,h in rd(P/'PACKAGE_HASHES.json').items():pin(P/f,h)
for sub in ['source_reader','producer_r2','comparator']:
 for f in (P/sub).iterdir():
  if f.is_file():assert f.read_bytes()==(B/sub/f.name).read_bytes()
pr=json.loads(subprocess.check_output(['gh','pr','view','23','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,isDraft,state,mergedAt,url']));assert pr['headRefOid']==head and pr['isDraft'] and pr['mergedAt'] is None and pr['state']=='OPEN'
a={'status':'PASS_BOUNDED_CUSTOM_SOURCE_TYPED_ADDENDUM_AND_R2_WITH_FORMAT_LIMITS','actual_worktree':str(W),'publication_commit':head,'publication_git_files':gitpins,'pull_request':pr,'source_addendum_sha256':freeze['addendum_sha256'],'source_findings':258,'source_cells':160,'source_zero_cells':zeros,'source_dependency_mapping':258,'source_nonproduction_anchor_edges':source_graph_nonproduction,'source_original_open_tails':original['open_tails'],'source_format_limits':['Custom source_review_addendum_1 explicitly disclaims production-schema conformance.','Grouped positions, original-reading-anchor edge endpoints and narrative original open tails are source-review representations, not production-schema typed graph/tail certification.','Original narrative did not contain160typed cells; this later addendum is not retroactive completion.'],'producer_records':228,'producer_cells':160,'producer_zeroes':40,'prior_r1_records_exactly_preserved_under_id_remap':226,'new_producer_ids':lineage['new_record_ids'],'quote_occurrences_checked':quotes,'original324_limits':prior['limits'],'original324_source_limits':prior['source_limits'],'source_exposure_declarations':add['exposure'],'source_format_scope':add['scope'],'addendum_delta_verdict':delta,'r2_verdict':verdict,'source_credit':0,'comparison_credit':0,'source_total_unchanged':2826,'comparison_mapped_unchanged':1681,'comparison_reported_unchanged':1687,'admission':False,'canonical_writes':False,'limits':['Nonblind technical intake, not fresh source reading or semantic certification.','Same reader continuing unexposed is self/parent declared; not independently authenticated platform telemetry.','No native replay performed here. Initial9repairs/disagreements and incorrect lineage original remain frozen through324 hash verification.','No promotion authority, admission, eligibility or duplicate credit.']}
(O/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(a['status'],quotes,len(gitpins))
