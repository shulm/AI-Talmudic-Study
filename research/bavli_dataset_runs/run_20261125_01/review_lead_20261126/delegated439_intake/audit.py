import json,hashlib,types
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/taanit_next20b_20261203');S=D.parent.parent/'review_taanit_next20b_20261203';P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261203_060');pins={};sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(Path(p).read_bytes())
def rd(p):pins[str(p)]=h(p);return json.loads(Path(p).read_text('utf-8-sig'))
def pin(p,v):assert h(p)==v,str(p);pins[str(p)]=v
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pin(D/'FINAL_MANIFEST.json','395fb3ee0bef9611ecfa0d94c4cd622a1f100f14ba719ce46310cbc7dfae714a')
for n,v in rd(D/'FINAL_MANIFEST.json')['files'].items():pin(D/n,v)
pin(R/'delegated433_source_intake/MANIFEST.json','f2f532f3707a33e0022fdae678e6d3bd16e2b37aef1d29bb2a0a537da54c322e')
for n,v in rd(R/'delegated433_source_intake/MANIFEST.json')['files'].items():pin(R/'delegated433_source_intake'/n,v)
integ=rd(D/'INTEGRITY.json')
for p,v in integ['pins'].items():pin(p,v)
for root,name,key in [(P,'PACKAGE_MANIFEST.json','files'),(S,'RECEIPT.final.json','artifacts')]:
 for n,v in rd(root/name)[key].items():pin(root/n,v)
ip=rd(R/'delegated433_source_intake/INPUT_HASHES.json');jp=next(p for p in ip if p.endswith('NEUTRAL_JOB.json'));pin(jp,ip[jp]);j=rd(jp);src=rd(j['source']['path']);pin(j['source']['path'],j['source']['sha256']);segs={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+sha(f'Taanit|{src["versionTitle"]}|{i}|{k}'.encode())[:20];segs[sid]=dict(id=sid,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text=t,text_sha256=sha(t.encode()),source_index=[i,k])
refs=j['core_refs'];core={r['id'] for r in j['source_coordinate_manifest']};byref={x['ref']:x for x in segs.values()}
m=types.ModuleType('native439');m.__file__=j['native_validator']['path'];pin(m.__file__,j['native_validator']['sha256']);exec(compile(Path(m.__file__).read_bytes(),m.__file__,'exec'),m.__dict__);m.HERE=Path(j['common_documents'][1]['path']).parent
initial=rd(S/'READING.initial.json');ri=m.validate_apply(m.empty(),initial,segs,initial);rf=m.validate_apply(m.validate_apply(ri,rd(S/'ERRATA.001.json'),segs,initial),rd(S/'ERRATA.002.json'),segs,initial)
assert sha(m.encoded(rf))==rd(S/'RECEIPT.final.json')['validation_state_sha256'];pp=rd(P/'proposal.json');candidate=rd(P/'detached_snapshot.json')
states={'producer':candidate,'reader_initial':ri,'reader_effective':rf};idx={k:{r['id']:r for r in v['records'] if r['release_state']=='valid'} for k,v in states.items()};cov={k:{(c['segment_id'],c['layer']):c for c in (pp['coverage'] if k=='producer' else v['coverage'])} for k,v in states.items()}
quotes=0
def quote(e):
 global quotes
 t=segs[e['segment_id']]['text'] if 'segment_id' in e else byref[e['ref']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote']
 if 'source_text_sha256' in e:assert e['source_text_sha256']==sha(t.encode())
 quotes+=1
bindings=rd(D/'MATRIX.bindings.json');matrix=rd(D/'MATRIX.assessed.json');assert len(matrix)==len(bindings)==160;keys=set();seen={s:set() for s in idx};zeros=[]
for b,c in zip(bindings,matrix):
 assert all(c[k]==v for k,v in b.items());key=(c['segment_id'],c['layer']);assert key not in keys;keys.add(key);assert c['ref']==segs[key[0]]['ref'] and c['source_text_sha256']==segs[key[0]]['text_sha256'];assert c['source_assessment'] and c['comparison_status']
 for side in idx:
  part=c[side];cv=cov[side][key];assert part['record_ids']==cv['record_ids'] and part['rationale']==cv['rationale'] and part['extraction_result']==cv['extraction_result'];assert c['zero_disposition'][side]
  if not part['record_ids']:zeros.append(dict(ref=c['ref'],layer=key[1],side=side,rationale=part['rationale'],disposition=c['zero_disposition'][side]))
  assert part['record_hashes']=={rid:sha(m.encoded(idx[side][rid])) for rid in part['record_ids']}
  if key[1]!='reconciliation':assert set(part['record_ids'])=={rid for rid,r in idx[side].items() if r['layer']==key[1] and any(e['segment_id']==key[0] for e in r['evidence'])}
  for rid in part['record_ids']:
   seen[side].add(rid)
   for e in idx[side][rid]['evidence']:quote(e)
assert keys=={(sid,l) for sid in core for l in j['required_layers']}
cm=rd(D/'BIDIRECTIONAL_CLAIM_MAP.json');mapped={s:set() for s in idx}
for g in cm['groups']:
 assert g['assessment'] and g['ref'] in refs
 for e in g['source_evidence']:quote(e)
 for side in idx:
  for item in g[side]:
   r=item['record'];actual=idx[side][item['id']];assert all(actual.get(k)==v for k,v in r.items() if k!='supersedes');mapped[side].add(item['id'])
   for e in r['evidence']:quote(e)
for side in idx:
 expected={rid for rid,r in idx[side].items() if r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence'])};assert expected<=mapped[side] and all(idx[side][rid]['layer']!='claims' for rid in mapped[side]-expected)
 field='producer_unique_core_claim_record_ids' if side=='producer' else side+'_core_claim_record_ids';assert set(cm[field])==expected
findings=rd(D/'FINDINGS.json')
for f in findings:
 for e in f.get('evidence',[]):quote(e)
strict={r['id'] for r in pp['records']}|{rid for c in pp['coverage'] for rid in c['record_ids']};queue=list(strict)
while queue:
 for rid in idx['producer'][queue.pop()]['links']:
  if rid not in strict:strict.add(rid);queue.append(rid)
assert len(strict)==491 and strict==set(rd(D/'STRICT_SCOPE_IDS.json'));exceptions=rd(D/'SCOPE_EXCEPTIONS.json');actual=[]
for rid,r in idx['producer'].items():
 if r['layer']=='attributions' and not (r['content']['scope'] in idx['producer'] and r['content']['scope'] in r['links']):actual.append(rid)
assert set(actual)=={e['id'] for e in exceptions} and len(actual)==4 and not strict&set(actual)
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408,412,413,416,434]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(union)==1881;overlap=[r for r in refs if (sh['Taanit'],r) in union];new=[r for r in refs if r not in overlap]
order={k:p.stat().st_mtime for k,p in {'reader':S/'RECEIPT.final.json','producer':P/'FREEZE.json','comparison':D/'FINAL_MANIFEST.json'}.items()};assert max(order['reader'],order['producer'])<order['comparison']
save('ZERO_INVENTORY.json',zeros);save('PRESERVED_FINDINGS.json',findings)
save('audit.json',dict(kind='delegated439_original_TA060_NONBLIND_technical_intake',status='PASS_BOUNDED_COMPARISON_EFFORT_ORIGINAL_REWORK_TARGETED',core_refs=refs,cells=160,core_matrix_record_counts={s:len(v) for s,v in seen.items()},bidirectional_core_claim_record_counts={s:len(v) for s,v in mapped.items()},claim_counts_are_occurrences_not_unique_propositions=True,exact_quote_instances=quotes,zero_side_instances=len(zeros),zero_scope='Explicit comparator dispositions and reader/producer rationales mechanically checked and preserved, no new semantic adjudication.',strict_dependency_records=491,strict_scope='PASS exact060 plus core transitive dependency closure',inherited_outside_scope_exceptions=exceptions,original_failure=rd(D/'COMPARATOR_FAILURE.001.json'),preserved_failures=rd(D/'PRESERVED_FAILURES.json'),exposure=rd(D/'EXPOSURE_AND_SCOPE.json'),freeze_order_local_mtime=order,ordering_limits='Local metadata and frozen declarations support chronology; not platform-independent telemetry.',original_native_integrity=integ,own_native='Initial plus two reader errata in isolated memory reproduced. Frozen producer snapshot bindings checked; full61base+candidate replay remains attributed to original comparator, not rerun here.',semantic_limits=['No semantic rerun or fresh blindness claim. P01 Friday exception graph omission and P02 three blessing contrasts remain REWORK_TARGETED.','R01 ten voice labels, R02 status, U01 immersion uncertainty and all original findings remain unchanged.','Original failed strict scope check and helper preserved. Four inherited prose-scope exceptions are not part of exact491 PASS.','Reader continuation through27a2 only; comparator broader context is separately attributed with no context credit.','Pending061 repair not inspected; no canonical writes or promotion.'],baseline_mapped_comparison_union=1881,historical_unmapped=6,duplicate_comparison_coordinates=overlap,new_comparison_coordinates=new,recommended_comparison_effort_credit=len(new),recommended_mapped_comparison_union=1881+len(new),recommended_reported_comparison_union=1887+len(new),source_union_unchanged=3016,source_credit=0,comparison_credit_awarded=0,context_credit=0,canonical_writes=0,admission=False,promotion_authorized=False))
for f,v in pins.items():assert h(f)==v
save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(kind='immutable_delegated439_original_comparison_intake',files={p.name:h(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json'}));print('PASS',h(O/'MANIFEST.json'),h(O/'audit.json'),len(new),quotes,{s:len(v) for s,v in mapped.items()})

