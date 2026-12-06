import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20_20261203/comparisons');S=D.parent;pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
pin(D/'FREEZE.json','d7d8ef2333fee861b2eeef71053fe7896aede265cef76ba893a8e00a015c82c5')
for n,h in rd(D/'FREEZE.json')['files'].items():pin(D/n,h)
inputs=rd(D/'input_hashes.json')
for x in inputs:pin(x['path'],x['sha256'])
P=Path(inputs[0]['path']).parent
for base,n in [(S,'FREEZE.json'),(S,'FINAL_FREEZE.json')]:
 for f,h in rd(base/n)['sha256'].items():pin(base/f,h)
pfreeze=rd(P/'FREEZE.json');j=rd(S/'NEUTRAL_JOB.json');src=rd(j['source']['path']);texts={};refs={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|{src["versionTitle"]}|{i}|{k}'.encode()).hexdigest()[:20];texts[sid]=t;refs[sid]=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
a=rd(D/'initial_comparison.json');cells=rd(D/'coverage_matrix.json');exp=rd(D/'exposure.json');receipt=rd(D/'validation_receipt.json');b=rd(S/'initial_reading.json');v=rd(S/'source_only_revision.json');p=rd(P/'proposal.json');snap=rd(P/'detached_snapshot.json');ri={x['id']:x for x in v['records']};pi={x['id']:x for x in p['records']};si={x['id']:x for x in snap['records']}
assert len(ri)==622 and len(pi)==356
for rid,r in pi.items():assert all(si[rid][k]==val for k,val in r.items())
assert a['scope']==j['core_refs'] and a['initial_reader_errata_preserved']==rd(S/'self_audit_errata.json')
rc={(c['segment_id'],c['layer']):c for c in v['coverage']};pc={(c['segment_id'],c['layer']):c for c in p['coverage']};layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'}
assert len(cells)==160 and {(c['ref'],c['layer']) for c in cells}=={(ref,l) for ref in j['core_refs'] for l in layers}
seen={'reader':set(),'producer':set()};zero=collections.Counter()
for c in cells:
 key=(c['segment_id'],c['layer']);assert refs[key[0]]==c['ref'];assert c['reader_coverage']==rc[key] and c['producer_coverage']==pc[key]
 for side,idx,cv in [('reader',ri,rc[key]),('producer',pi,pc[key])]:
  assert c[side+'_records']==[idx[rid] for rid in cv['record_ids']];seen[side].update(cv['record_ids']);assert c['zero_disposition'][side]==(not cv['record_ids'])
  if not cv['record_ids']:zero[side]+=1
 assert c['zero_disposition']['judgment'] and c['source_reread'] and c['layer_assessment']
 assert set(c['finding_ids'])<={f['id'] for f in a['findings']}
for f in a['findings']:assert set(f['producer_ids'])<=set(pi) and set(f['reader_ids'])<=set(ri)
assert {f['id'] for f in a['findings']}=={'P01','P02','S01','R01','R02','R03','G01','G02'}
quotes=collections.Counter()
def walk(x,n):
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():assert texts[x['segment_id']][x['start_char']:x['end_char']]==x['quote'];quotes[n]+=1
  if {'segment_id','text_sha256','ref'}<=x.keys():assert refs[x['segment_id']]==x['ref'] and hashlib.sha256(texts[x['segment_id']].encode()).hexdigest()==x['text_sha256']
  for y in x.values():walk(y,n)
 elif isinstance(x,list):
  for y in x:walk(y,n)
for n,x in [('initial_reader',b),('active_reader',v),('producer',p),('comparison',a),('matrix',cells)]:walk(x,n)
unmapped=sorted(set(ri)-seen['reader']);unmapped_core=[rid for rid in unmapped if any(refs[e['segment_id']] in j['core_refs'] for e in ri[rid]['evidence'])];print('MAPPING',len(unmapped),unmapped_core,sorted(set(pi)-seen['producer']));assert not unmapped_core
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[ref.split(' ')[0]],ref))
assert len(union)==1721
ov=[r for r in j['core_refs'] if (sh['Taanit'],r) in union];new=[r for r in j['core_refs'] if r not in ov]
chronology={'reader_final_freeze_mtime':(S/'FINAL_FREEZE.json').stat().st_mtime,'producer_freeze_mtime':(P/'FREEZE.json').stat().st_mtime,'comparison_builder_mtime':(D/'compare_initial.py').stat().st_mtime,'comparison_freeze_mtime':(D/'FREEZE.json').stat().st_mtime}
assert chronology['reader_final_freeze_mtime']<chronology['comparison_builder_mtime']<chronology['comparison_freeze_mtime'] and chronology['producer_freeze_mtime']<chronology['comparison_builder_mtime']
failures=[dict(path=str(P/n),content=rd(P/n)) for n in ['PREFREEZE_VALIDATION_FAILURE.json','PREFREEZE_VALIDATION_FAILURE_2.json']]
out=dict(kind='delegated392_original_comparison_technical_intake',status='PASS_BOUNDED_EFFORT_TARGETED_CORRECTIONS_STILL_REQUIRED',core_refs=j['core_refs'],producer_records=356,active_reader_records=622,matrix_cells=160,reader_records_present_in_core_matrix=len(seen['reader']),reader_records_outside_core_matrix=unmapped,reader_unmapped_core_records=unmapped_core,producer_records_present_in_matrix=len(seen['producer']),mapping_scope='Cell inventories contain exact records and cell-level assessments; no exhaustive per-reader-record crosswalk or semantic equivalence is inferred. Context-only reader records listed outside core matrix remain unreviewed by this bounded mapping.',zero_counts=dict(zero),all_zero_dispositions_present=True,exact_quote_instances=dict(quotes),original_comparison=a,original_native_receipt=receipt,original_exposure=exp,prefreeze_invalid_enum_failures=failures,inherited_producer_qualifications=rd(P/'INHERITED_QUALIFICATIONS.json'),chronology=chronology,baseline_mapped_comparison_union=1721,historical_unmapped=6,baseline_reported=1727,duplicate_comparison_coordinates=ov,new_comparison_coordinates=new,recommended_comparison_effort_credit=len(new),recommended_mapped_comparison_union=1721+len(new),recommended_reported_comparison_union=1727+len(new),source_total_unchanged=2886,source_credit=0,credit_awarded_here=0,context_credit=0,admission=False,promotion_authorized=False,canonical_writes=0,eligibility_change=False,limits=['Own frozen hash, exact quote, record binding, cell inventories, zero dispositions, chronology and exact comparison dedup checks only; no fresh semantic review.','Native base+candidate reproduction and owner721->741 remain attributed frozen comparator evidence, not a replay by392.','Original P01/P02/S01/R01/R02/R03/G01/G02 and inherited restrictions remain unchanged; no shared agreement validation.','File mtimes support freeze order but do not establish complete independent access telemetry; comparator chronology is its declaration plus attributed parent activation.','Pending producer repair and same-comparator recheck not inspected.'])
for pth,h in pins.items():assert sha(pth)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(dict(kind='immutable_delegated392_comparison_intake',files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}),f,indent=2);f.write('\n')
print(json.dumps(dict(manifest=sha(O/'MANIFEST.json'),audit=sha(O/'audit.json'),reader_mapped=len(seen['reader']),reader_context_unmapped=len(unmapped),zeroes=dict(zero),new=len(new),overlap=ov)))

