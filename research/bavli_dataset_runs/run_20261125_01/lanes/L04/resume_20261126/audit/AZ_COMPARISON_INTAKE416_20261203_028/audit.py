import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/avodah_zarah_next20_20261203');S=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_avodah_zarah_next20_20261203');P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/avodah_zarah/detached_20261203_023');pins={};sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(Path(p).read_bytes())
def rd(p):pins[str(p)]=h(p);return json.loads(Path(p).read_text('utf-8-sig'))
def pin(p,v):assert h(p)==v,str(p);pins[str(p)]=v
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pin(D/'FREEZE.json','42c805af42edf2c298706ff032ebc0190e30c53946a5e37a84dd20b9ec8cd74f');pin(D/'REPRODUCIBILITY_NOTICE_001.json','5945185a406fcf5886824c669bf3d7567ab4b9576a584e497cf791d0c3f0c701');pin(R/'delegated414_source_intake/MANIFEST.json','403e21b102695fad336de7d1c038d15355447363c0985441a19cdaeaea289937')
for n,v in rd(R/'delegated414_source_intake/MANIFEST.json')['files'].items():pin(R/'delegated414_source_intake'/n,v)
for root,fn in [(D,'FREEZE.json'),(S,'FREEZE.json'),(S,'SELF_AUDIT_FREEZE.json'),(P,'FREEZE.json')]:
 for n,v in rd(root/fn)['files'].items():pin(root/n,v)
validation=rd(D/'VALIDATION.json')
for f,v in validation['pins'].items():pin(f,v)
notice=rd(D/'REPRODUCIBILITY_NOTICE_001.json')
for n,v in notice['producer_additive_files_verified'].items():pin(P/n,v)
repro=rd(P/'REPRODUCIBILITY_ADDENDUM_001.json');pin(P/repro['parent_rerun_failure']['path'],repro['parent_rerun_failure']['sha256'])
for n,v in repro['frozen_original_files'].items():pin(P/n,v)
receipt=rd(P/'RECEIPT.json');exp=rd(D/'EXPOSURE.json');matrix=rd(D/'INITIAL_EVIDENCE_MATRIX.json');findings=rd(D/'FINDINGS.json');assert findings['verdict']=='REWORK_TARGETED' and len(findings['findings'])==12
sourceintake=rd(R/'delegated414_source_intake/audit.json');refs=sourceintake['core_refs'];assert len(refs)==20
# Source-only neutral pointer recovered from already-frozen414 pins; no pending repair files.
ipt=rd(R/'delegated414_source_intake/INPUT_HASHES.json');jp=next(f for f in ipt if f.endswith('NEUTRAL_JOB.json'));j=rd(jp);pin(jp,ipt[jp]);src=rd(j['source']['path']);pin(j['source']['path'],j['source']['sha256']);segs={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+sha('|'.join(['Avodah Zarah',src['versionTitle'],str(i),str(k)]).encode())[:20];segs[sid]=dict(ref=f'Avodah Zarah {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text=t)
versions={'producer':rd(P/'proposal.json'),'reader_initial':rd(S/'initial_reading.json'),'reader_additive':rd(S/'self_audit_reading.json')};idx={k:{r['id']:r for r in v['records']} for k,v in versions.items()};cov={k:{(c['segment_id'],c['layer']):c for c in v['coverage']} for k,v in versions.items()};seen={k:set() for k in versions};quotes=collections.Counter();zeros=[];keys=set()
for c in matrix['cells']:
 key=(c['segment_id'],c['layer']);assert key not in keys;keys.add(key);s=segs[key[0]];assert c['ref']==s['ref'] and c['ref'] in refs and c['source_text_sha256']==sha(s['text'].encode());assert c['source_based_comparison_note']
 zero_sides=[]
 for side in versions:
  part=c[side];assert part['coverage']==cov[side][key];assert part['records']==[idx[side][r] for r in part['coverage']['record_ids']];assert part['coverage']['rationale']
  if not part['records']:zero_sides.append(side)
  for r in part['records']:
   seen[side].add(r['id'])
   for e in r['evidence']:
    t=segs[e['segment_id']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote'];quotes[side]+=1
 if zero_sides:zeros.append(dict(ref=c['ref'],layer=c['layer'],zero_sides=zero_sides,side_rationales={k:c[k]['coverage']['rationale'] for k in zero_sides},comparison_note=c['source_based_comparison_note'],technical_disposition='ALL_SIDES_ZERO_WITH_PRESERVED_SOURCE_RATIONALES' if len(zero_sides)==3 else 'VERSION_ZERO_NONZERO_DIFFERENCE_PRESERVED_NOT_SEMANTIC_AGREEMENT',limits='Comparator cell note and side rationales preserved; technical intake does not newly adjudicate a zero.'))
assert len(keys)==160 and all(keys==set(v) for v in cov.values())
missing={};coreids={c['segment_id'] for c in matrix['cells']}
for side,rs in idx.items():
 missing[side]=[r for rid,r in rs.items() if rid not in seen[side]];assert all(not any(e['segment_id'] in coreids for e in r['evidence']) for r in missing[side])
for f in findings['findings']:
 assert f['ref'] in refs;e=f['evidence'];assert segs[e['segment_id']]['ref']==f['ref'] and segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
 for field,side in [('producer_record_ids','producer'),('reader_additive_record_ids','reader_additive')]:assert set(f[field])<=set(idx[side])
# Freeze order supported by artifacts and declared chronology, not independent platform telemetry.
times={k:p.stat().st_mtime for k,p in {'source_initial':S/'FREEZE.json','source_additive':S/'SELF_AUDIT_FREEZE.json','producer':P/'FREEZE.json','comparison_builder':D/'verify_comparison.py','comparison_freeze':D/'FREEZE.json','repro_notice':D/'REPRODUCIBILITY_NOTICE_001.json'}.items()};assert max(times['source_initial'],times['source_additive'],times['producer'])<times['comparison_builder']<=times['comparison_freeze']<times['repro_notice']
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(union)==1801;overlap=[r for r in refs if (sh['Avodah Zarah'],r) in union];new=[r for r in refs if r not in overlap]
save('ZERO_INVENTORY.json',zeros)
save('audit.json',dict(kind='delegated416_original_AZ_nonblind_comparison_technical_intake',status='PASS_BOUNDED_EFFORT_ORIGINAL_REWORK_TARGETED',core_refs=refs,cells=160,version_record_counts={k:len(v) for k,v in idx.items()},core_matrix_records={k:len(v) for k,v in seen.items()},context_only_exclusions=missing,missing_core_records=0,exact_quote_instances=dict(quotes),zero_cell_count=len(zeros),zero_scope='All side zero rationales and comparator per-reference notes preserved in explicit inventory. No new semantic zero adjudication or pairwise agreement inferred.',mapping_scope='Three-version all160cell inventories cover every core record in both directions. Findings provide specific record correspondences. No exhaustive pairwise all-layer semantic crosswalk or inverse adjudication claimed.',findings=findings,original_native_validation=validation,native_scope='Original comparator full19-base plus candidate native PASS attributed, not rerun by416. No semantic rerun.',exposure=exp,freeze_order=times,reproducibility_notice=notice,reproducibility_recovery=repro,recovery_limits='Failed original author --verify-only mutation attempt and immutable refusal remain historical; separate helper PASS is reported and hash-bound, not executed by416.',baseline_mapped_comparison_union=1801,historical_unmapped=6,baseline_reported=1807,duplicate_comparison_coordinates=overlap,new_comparison_coordinates=new,recommended_comparison_effort_credit=len(new),recommended_mapped_comparison_union=1801+len(new),recommended_reported_comparison_union=1807+len(new),pending_parallel='412 Sotah6b2–7a3 and413 Arakhin6b17–7a18 are parent-reported disjoint by tractate; not added to this baseline or increment.',source_credit=0,context_credit=0,credit_awarded_here=0,canonical_writes=0,admission=False,eligibility_change=False,promotion_authorized=False,limits=['Own pin/matrix/quote/finding-reference/zero-inventory/freeze-order/dedup checks only; no scholarly certification or semantic rereview.','414 source-only freeze immutable and before this nonblind intake.','Pending024 repair/recheck contents not opened. Original verdict remains REWORK_TARGETED.','Comparison effort recommendation only, independent of repair success; no global accuracy estimate.']))
for f,v in pins.items():assert h(f)==v
save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(kind='immutable_delegated416_original_comparison_intake',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}));print('PASS',h(O/'MANIFEST.json'),h(O/'audit.json'),len(new),len(zeros),{k:len(v) for k,v in idx.items()})
