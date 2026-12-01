"""Read-only applicability audit; all writes confined to this new packet."""
import sys,json,hashlib,collections,itertools
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent; R=O.parent
sys.path.insert(0,str(R/'delegated177'))
from validate import runner,job,texts,mp,checks
pins={}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
 p=Path(p); pins[str(p)] = sha(p); return json.loads(p.read_text('utf-8-sig'))
def ch(x): return hashlib.sha256(runner.encoded(x)).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
expected='13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3'
assert read(job/'CURRENT.json')['snapshot_sha256']==expected
hs=['338f6684498137f192af50a15992e98860a3c3f3bdc854055e73cf9d9a9663f8','66c1f86a3685febbdbebe2cfea6c2803376c31ab65a2f0c5f1f202e00055d53d',expected]
states={h:read(job/'snapshots'/f'{h}.json') for h in hs}
for h,s in states.items(): assert ch(s)==h
pj,segs=runner.load(job); state=runner.empty(); chain=[]
for h in states[expected]['proposals']:
 p=job/'proposals'/f'{h}.json'; assert sha(p)==h
 state=runner.validate_apply(state,read(p),segs,pj);state['proposals'].append(h)
 chain.append(dict(proposal_sha256=h,snapshot_sha256=ch(state)))
assert state==states[expected] and len(chain)==18
audit=read(R/'delegated199/audit.json')
events=[e for e in audit['events'] if e['kind']=='comparison' and any(x.startswith('Tamid ') for x in e['refs'])]
assert sorted(len(e['refs']) for e in events)==[37,70,70]
sets=[set(e['refs']) for e in events]
assert all(not(a&b) for a,b in itertools.combinations(sets,2))
old=set.union(*sets); assert len(old)==177
census=set(mp.values()); assert len(census)==207
remaining=census-old
initial=read(R/'readings/tamid_batch001.json')
sourceevent=next(e for e in audit['events'] if e['kind']=='source' and e['artifact'].endswith('tamid_batch001.json'))
assert remaining==set(sourceevent['refs']) and len(remaining)==30
sortref=lambda r:(int(r.split()[1].split(':')[0][:-1]),r.split(':')[0][-1],int(r.split(':')[1]))
save('remaining30.json',dict(refs=sorted(remaining,key=sortref),reading_path=sourceevent['artifact'],reading_sha256=sha(sourceevent['artifact']),acceptance_receipt=sourceevent['acceptance_receipt'],status='NEW_COMPARISON_REQUIRED',current_snapshot_sha256=expected))
for n in ['TAMID145_READING_INTAKE_151.json','TAMID152_COMPARISON_INTAKE_154.json','TAMID156_CORRECTION_INTAKE_158.json','TAMID162_READING_INTAKE_173.json','TAMID161_READING_INTAKE_175.json','TAMID177_COMPARISON_INTAKE_181.json','COMPARISON_INTAKE_182.json','TAMID187_RECHECK_INTAKE_190.json']:
 read(R/n)
for d in [152,156,174,177,180,187]:
 for n in ['comparison.json','verdict.json','adjudication.json','evidence.json','validation.json']:
  p=R/f'delegated{d}'/n
  if p.exists(): read(p)
catalog={}; graphs={}
for h,s in states.items():
 allids={x['id']:x for x in s['records']}; active={k:v for k,v in allids.items() if v['release_state']=='valid'}
 dep={k:set(v.get('links',[]))|{v['content'][f] for f in ['claim_id','question_id','source_id','target_id'] if v['content'].get(f)} for k,v in active.items()}
 assert all(ds<=active.keys() for ds in dep.values())
 inbound={k:set() for k in active}
 for k,ds in dep.items():
  for d in ds: inbound[d].add(k)
 supers={k:set() for k in allids}
 for k,v in allids.items():
  if v.get('supersedes'): supers[k].add(v['supersedes']);supers[v['supersedes']].add(k)
 cov={}
 for c in s['coverage']: cov.setdefault(mp[c['segment_id']],[]).append(c)
 catalog[h]=dict(records={k:dict(record=v,canonical_sha256=ch(v),outbound=sorted(dep.get(k,set())),inbound=sorted(inbound.get(k,set())),supersession_neighbors=sorted(supers[k])) for k,v in allids.items()},coverage={r:[dict(cell=c,canonical_sha256=ch(c)) for c in sorted(cs,key=lambda x:x['layer'])] for r,cs in cov.items()})
 graphs[h]=(allids,active,dep,inbound,supers,cov)
def projection(h,ref):
 allids,active,dep,ins,sup,cov=graphs[h]
 seed={k for k,v in active.items() if any(mp[e['segment_id']]==ref for e in v['evidence'])}|{k for c in cov[ref] for k in c['record_ids']}
 live=set(seed);todo=list(seed)
 while todo:
  k=todo.pop()
  for d in dep[k]|ins[k]:
   if d not in live:live.add(d);todo.append(d)
 hist=set(live);todo=list(live)
 while todo:
  k=todo.pop()
  for d in sup[k]:
   if d not in hist:hist.add(d);todo.append(d)
 context={mp[e['segment_id']] for k in live for e in active[k]['evidence']}
 # All cells for every dependency-evidence coordinate, including negative/zero-record cells.
 cells=[c for r in sorted(context|{ref},key=sortref) for c in sorted(cov[r],key=lambda x:x['layer'])]
 return dict(seed_ids=sorted(seed),active_closure_ids=sorted(live),supersession_closure_ids=sorted(hist),context_refs=sorted(context,key=sortref),record_hashes={k:ch(active[k]) for k in sorted(live)},supersession_hashes={k:ch(allids[k]) for k in sorted(hist)},coverage_cells=[dict(ref=mp[c['segment_id']],layer=c['layer'],sha256=ch(c)) for c in cells],active_subgraph_sha256=ch([active[k] for k in sorted(live)]),coverage_sha256=ch(cells))
matrix=[]
for e in events:
 cohort='152' if len(e['refs'])==37 else ('177' if '181' in e['acceptance_receipt'] else '174')
 for ref in sorted(e['refs'],key=sortref):
  original=hs[0] if cohort=='152' else hs[1]
  p=projection(original,ref); q=projection(hs[1],ref); t=projection(expected,ref)
  def diff(a,b):return dict(added_ids=sorted(b['record_hashes'].keys()-a['record_hashes'].keys()),removed_ids=sorted(a['record_hashes'].keys()-b['record_hashes'].keys()),changed_ids=sorted(k for k in a['record_hashes'].keys()&b['record_hashes'].keys() if a['record_hashes'][k]!=b['record_hashes'][k]),coverage_equal=a['coverage_sha256']==b['coverage_sha256'],subgraph_equal=a['active_subgraph_sha256']==b['active_subgraph_sha256'])
  matrix.append(dict(ref=ref,cohort=cohort,comparison_receipt=e['acceptance_receipt'],original_snapshot_sha256=original,original=p,after152=q,current=t,original_to_current=diff(p,t),after152_to_current=diff(q,t),source_text_sha256=hashlib.sha256(texts[ref].encode()).hexdigest()))
save('record_catalog.json',catalog)
save('applicability_matrix.json',dict(current_snapshot_sha256=expected,canonical_hash_convention='runner.encoded: UTF8 sorted keys compact JSON plus newline',closure_method='Seed all evidence-local and coverage-referenced active records; transitive outbound AND inbound active dependency closure; separate transitive supersession history; all eight coverage layers at every closure evidence coordinate. No full-context semantic credit is inferred.',rows=matrix))
save('core_refs.json',dict(census=sorted(census,key=sortref),historical_sets=[dict(receipt=e['acceptance_receipt'],refs=sorted(e['refs'],key=sortref)) for e in events],pairwise_intersections=[sorted(a&b) for a,b in itertools.combinations(sets,2)],old177=sorted(old,key=sortref),remaining30=sorted(remaining,key=sortref)))
save('chain_pins.json',dict(current=expected,chain=chain,inputs=[dict(path=p,sha256=h) for p,h in pins.items()],imported_readonly_validation_pins=checks))
print(json.dumps(dict(rows=len(matrix),original_changed=[x['ref'] for x in matrix if not x['original_to_current']['subgraph_equal'] or not x['original_to_current']['coverage_equal']],after152_changed=[x['ref'] for x in matrix if not x['after152_to_current']['subgraph_equal'] or not x['after152_to_current']['coverage_equal']]),indent=2))
