import sys,json,hashlib,collections
from pathlib import Path
root=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner as r
p=Path('F:/Sefaria_QA/tamid_admission_20261202');out=p/'independent_inventory';job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');pins=r.read(p/'INPUT_PINS.json');iv=r.read(p/'CELL_EVIDENCE_INVENTORY.json');ap=r.read(p/'REVIEW_CURRENT_APPLICABILITY.json');sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
for f in pins['files']:assert sha(f['path'])==f['sha256']
j,ss=r.load(job);s=r.current(job);assert r.sha(r.encoded(s))==pins['current']==iv['snapshot_sha256']==ap['snapshot_sha256'];assert r.read(job/'OWNER.json')==pins['owner']
orig={}
for h in s['proposals']:
 raw=(job/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h;assert raw==(p/'evidence/native_proposals'/(h+'.json')).read_bytes();prop=json.loads(raw)
 for c in prop['coverage']:orig[c['segment_id'],c['layer']]=(h,prop,dict(c,proposal_execution=prop['execution']))
coverage={(c['segment_id'],c['layer']):c for c in s['coverage']};assert set(coverage)==set(orig)
for k,c in coverage.items():assert c==orig[k][2]
required={k for k,c in coverage.items() if c['extraction_state']=='completed' and (c['layer']=='reconciliation' or c['extraction_result'] in ['none_found_after_pass','not_applicable','abstained_ambiguous'] or not c.get('record_ids'))};assert len(required)==466 and required=={(x['segment_id'],x['layer']) for x in iv['cells']}
issues=[];pointerchecks=0;classes=collections.Counter();changed203=[]
for x in iv['cells']:
 k=x['segment_id'],x['layer'];c=coverage[k];h,prop,_=orig[k];assert x['proposal_sha256']==h and x['coverage_cell_sha256']==digest(c) and x['native_coverage_cell_sha256']==r.sha(r.encoded(c));assert x['proposal_execution']==c['proposal_execution'] and x['producer_owner']==prop['owner'] and x['producer_epoch']==prop['epoch'];assert x['record_ids']==c['record_ids'] and x['existing_native_source_feature_rationale']==c['rationale'] and x['source_text_sha256']==ss[k[0]]['text_sha256'];classes[x['inventory_class']]+=1
 if 'structured_comparison_evidence' in x:
  ref=x['structured_comparison_evidence'];doc=r.read(ref['path']);assert sha(ref['path'])==ref['sha256'];node=doc
  try:
   for part in ref['json_pointer'].strip('/').split('/'):node=node[int(part)] if isinstance(node,list) else node[part]
   pointerchecks+=1
  except (ValueError,KeyError,TypeError):issues.append(dict(requirement_id=x['requirement_id'],wrong_pointer=ref['json_pointer'],correct_pointer=ref['json_pointer'].replace('/cells/reconciliation','/reconciliation')))
  entry=next(z for z in doc['core_comparisons'] if z['segment_id']==k[0]);cell=entry['reconciliation'] if k[1]=='reconciliation' else next(z for z in entry['cells'] if z['layer']==k[1]);assert x['comparison_cell_unchanged']==(cell['coverage_cell']==c)
  if cell['coverage_cell']!=c:changed203.append(x['ref']+':'+x['layer'])
byref={v['ref']:sid for sid,v in ss.items()}
def project(state,ref):
 allr={x['id']:x for x in state['records']};active={k:v for k,v in allr.items() if v['release_state']=='valid'};adj={k:set() for k in active};histadj={k:set() for k in allr}
 for k,x in active.items():
  deps=set(x['links'])|{x['content'][f] for f in ['claim_id','question_id','source_id','target_id'] if x['content'].get(f)}
  for v in deps:assert v in active;adj[k].add(v);adj[v].add(k)
 for k,x in allr.items():
  if x.get('supersedes'):v=x['supersedes'];histadj[k].add(v);histadj[v].add(k)
 sid=byref[ref];cov=[c for c in state['coverage'] if c['segment_id']==sid];live={k for k,x in active.items() if any(e['segment_id']==sid for e in x['evidence'])}|{k for c in cov for k in c['record_ids']}
 def closure(seed,graph):
  found=set(seed);todo=list(seed)
  while todo:
   for k in graph[todo.pop()]:
    if k not in found:found.add(k);todo.append(k)
  return found
 live=closure(live,adj);hist=closure(live,histadj);coords={e['segment_id'] for k in live for e in active[k]['evidence']}|{sid}
 return dict(record_hashes={k:r.sha(r.encoded(active[k])) for k in sorted(live)},supersession_hashes={k:r.sha(r.encoded(allr[k])) for k in sorted(hist)},coverage_cells=sorted([dict(ref=ss[c['segment_id']]['ref'],layer=c['layer'],sha256=r.sha(r.encoded(c))) for c in state['coverage'] if c['segment_id'] in coords],key=lambda x:(x['ref'],x['layer'])))
mat=r.read(ap['historical177_input']['path']);old=r.read(job/'snapshots/13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3.json');assert len(mat['rows'])==177
for row in mat['rows']:
 before=project(old,row['ref']);after=project(s,row['ref']);assert before==after
 for k in ['record_hashes','supersession_hashes','coverage_cells']:
  if (sorted(row['current'][k],key=lambda x:(x['ref'],x['layer'])) if k=='coverage_cells' else row['current'][k])!=before[k]:
   print('MISMATCH',row['ref'],k,str(row['current'][k])[:600],str(before[k])[:600]);raise AssertionError(k)
 actualrow=next(x for x in ap['rows'] if x['ref']==row['ref']);assert actualrow['current_record_hashes']==after['record_hashes'] and actualrow['unchanged_full_closure']
oldr={x['id']:x for x in old['records']};newr={x['id']:x for x in s['records']};added=set(newr)-set(oldr);assert added=={'tamrepair203_two_gate_objection'} and all(newr[k]==v for k,v in oldr.items());oldc={(c['segment_id'],c['layer']):c for c in old['coverage']};delta=[k for k,c in coverage.items() if oldc[k]!=c];assert {(ss[k[0]]['ref'],k[1]) for k in delta}=={('Tamid 26b:6','edges'),('Tamid 26b:6','reconciliation')}
res=dict(status='VERIFIED_COUNTS_AND_APPLICABILITY_WITH_POINTER_CORRECTIONS_REQUIRED' if issues else 'PASS',input_hashes={n:sha(p/n) for n in ['INPUT_PINS.json','CELL_EVIDENCE_INVENTORY.json','REVIEW_CURRENT_APPLICABILITY.json']},input_pins_verified=len(pins['files']),required_cells=466,reconciliation_cells=207,classes=dict(classes),absent_observation_count=None,all_native_cells_match_including_execution=True,unchanged_full_dependency_and_supersession_closures=177,changed203_required_cells=changed203,actual_delta_records=sorted(added),actual_delta_cells=[dict(ref=ss[k[0]]['ref'],layer=k[1]) for k in delta],valid_structured_pointers=pointerchecks,pointer_findings=issues,scope='Nonblind technical applicability only. This verifier prepared Tamid203 correction earlier; its semantic approval is not independently reissued here. Actual bounded approval is delegated220.',canonical_mutations=0,new_source_credit=0,admissions=0)
r.immutable(out/'INVENTORY_VERIFICATION.json',r.encoded(res));print(json.dumps({k:v for k,v in res.items() if k!='pointer_findings'}));print('pointer errors',len(issues));print('receipt',sha(out/'INVENTORY_VERIFICATION.json'))


