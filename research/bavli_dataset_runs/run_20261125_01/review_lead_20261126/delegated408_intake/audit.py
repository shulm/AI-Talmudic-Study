import json,hashlib,collections
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20_20261203/comparisons');S=D.parent;pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
fn='FROZEN_COMPARISON_MANIFEST_001.json';pin(D/fn,'2751482793ad674482b51059264fe840fd49cf81b3cfdfca4c87676b4faa9c78');manifest=rd(D/fn)
for n,h in manifest['files'].items():pin(D/n,h)
for p,h in manifest['input_hashes'].items():pin(p,h)
P=next(Path(p).parent for p in manifest['input_hashes'] if p.endswith('PROPOSAL_037.json'));jp=next(p for p in manifest['input_hashes'] if p.endswith('NEUTRAL_JOB_V2.json'));j=rd(jp)
for n in ['FROZEN_MANIFEST.json','SELF_AUDIT_MANIFEST.json']:
 for f,h in rd(S/n)['artifacts'].items():pin(S/f,h)
a=rd(D/'INITIAL_COMPARISON_001.json');cells=rd(D/'MATRIX_160_001.json');receipt=rd(D/'RECEIPT_001.json');exp=rd(D/'EXPOSURE_001.json');b=rd(S/'INITIAL_READING.json');v=rd(S/'EFFECTIVE_READING_V2.json');p=rd(P/'PROPOSAL_037.json');snap=rd(P/'DETACHED_SNAPSHOT_037.json');pi={r['id']:r for r in p['records']};ri={r['id']:r for r in v['records']};si={r['id']:r for r in snap['records']};assert len(pi)==349 and len(ri)==371
for rid,r in pi.items():assert all(si[rid][k]==val for k,val in r.items())
assert a['preserved_reader_initial_error']==rd(S/'ERRATA_001.json') and a['inherited_qualifications']==rd(P/'INHERITED_QUALIFICATIONS.json')
for f in a['inherited_qualifications']['bindings']:pin(f['path'],f['sha256'])
src=rd(j['source']['path']);texts={};refs={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Bava Batra|{src["versionTitle"]}|{i}|{k}'.encode()).hexdigest()[:20];texts[sid]=t;refs[sid]=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
rc={(c['segment_id'],c['layer']):c for c in v['coverage']};pc={(c['segment_id'],c['layer']):c for c in p['coverage']};layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};core={c['segment_id'] for c in v['coverage']};seen={'reader':set(),'producer':set()};zero=collections.Counter()
assert len(cells)==160 and {(c['ref'],c['layer']) for c in cells}=={(ref,l) for ref in j['core_refs'] for l in layers}
for c in cells:
 key=(c['segment_id'],c['layer']);assert refs[key[0]]==c['ref'] and c['reader_cell']==rc[key] and c['producer_cell']==pc[key]
 for side,cv,idx in [('reader',rc[key],ri),('producer',pc[key],pi)]:
  assert c[side+'_record_ids']==cv['record_ids'] and set(cv['record_ids'])<=set(idx);seen[side].update(cv['record_ids'])
  if not cv['record_ids']:zero[side]+=1;assert c['zero_cell_assessment']
 assert c['source_reread_note'] and c['assessment']
missing={side:sorted(set(idx)-seen[side]) for side,idx in [('reader',ri),('producer',pi)]}
for side,idx in [('reader',ri),('producer',pi)]:assert not any(e['segment_id'] in core for rid in missing[side] for e in idx[rid]['evidence'])
claimmap=a['source_claim_correspondence'];coreclaims={r['id'] for r in ri.values() if r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence'])};assert len(claimmap)==61 and {x['reader_claim_id'] for x in claimmap}==coreclaims
for x in claimmap:assert x['evidence']==ri[x['reader_claim_id']]['evidence'] and all(pi[rid]['layer']=='claims' for rid in x['producer_claim_ids'])
for f in a['findings']:
 for side,idx in [('reader',ri),('producer',pi)]:
  assert set(f[side+'_ids'])<=set(idx)
  for r in f['original_records'][side]:assert r==idx[r['id']]
  for key in ['forward_ids','reverse_ids']:assert set(f['dependency_scope'][side][key])<=set(idx)
assert {f['id'] for f in a['findings']}=={'P01','P02','P03','P04','P05','R01','R02','R03','R04','S01','S02','G01','G02'}
quotes=collections.Counter()
def walk(x,n):
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():assert texts[x['segment_id']][x['start_char']:x['end_char']]==x['quote'];quotes[n]+=1
  for y in x.values():walk(y,n)
 elif isinstance(x,list):
  for y in x:walk(y,n)
for n,x in [('initial',b),('effective',v),('producer',p),('comparison',a),('exposure',exp)]:walk(x,n)
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(union)==1781
overlap=[r for r in j['core_refs'] if (sh['Bava Batra'],r) in union];new=[r for r in j['core_refs'] if r not in overlap]
times={'source_effective_freeze':(S/'SELF_AUDIT_MANIFEST.json').stat().st_mtime,'producer_freeze':(P/'FREEZE_037.json').stat().st_mtime,'comparison_builder':(D/'compare_001.py').stat().st_mtime,'comparison_freeze':(D/fn).stat().st_mtime};assert max(times['source_effective_freeze'],times['producer_freeze'])<times['comparison_builder']<times['comparison_freeze']
failures={n:(P/n).read_text('utf-8-sig') for n in ['ATTEMPT_001_ERROR.txt','ATTEMPT_002_ERROR.txt']}
out=dict(kind='delegated408_original_comparison_technical_intake',status='PASS_BOUNDED_EFFORT_ORIGINAL_REWORK_TARGETED',core_refs=j['core_refs'],initial_reader_records=372,effective_reader_records=371,producer_records=349,cells=160,zero_counts=dict(zero),all_zero_dispositions_present=True,reader_core_matrix_records=len(seen['reader']),producer_core_matrix_records=len(seen['producer']),context_only_records_outside_matrix=missing,missing_core_evidence_records=0,core_claim_correspondences=61,mapping_scope='All61core reader claims have explicit claim correspondences. Matrix has exact all-core record inventories and cell-level assessments; no exhaustive pairwise all-layer crosswalk or producer inverse semantic adjudication inferred. Context-only exclusions are explicitly listed.',exact_quote_instances=dict(quotes),original_comparison=a,original_native_receipt=receipt,original_exposure=exp,producer_prefreeze_failures=failures,chronology=times,baseline_mapped_comparison_union=1781,historical_unmapped=6,baseline_reported=1787,duplicate_comparison_coordinates=overlap,new_comparison_coordinates=new,recommended_comparison_effort_credit=len(new),recommended_mapped_comparison_union=1781+len(new),recommended_reported_comparison_union=1787+len(new),source_total_unchanged=2906,source_credit=0,context_credit=0,credit_awarded_here=0,admission=False,eligibility_change=False,promotion_authorized=False,canonical_writes=0,limits=['Own exactpins/quotes/matrixrecordbindings/zeros/claimmappingextent/chronology/comparison dedup; no semantic rerun.','Native actual317base+proposal337 reproduction remains attributed comparator evidence; native not repeated by408.','Original372reader overstrongedge and371effective removal preserved; original producer failures and all13finding qualifications retained.','Parent activation and comparator exposure are attributed reports; mtimes support ordering, not complete telemetry.','Pending038producerrepair and laterrecheck not inspected.'])
for p,h in pins.items():assert sha(p)==h
for n,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(dict(files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}),f,indent=2);f.write('\n')
print(json.dumps(dict(manifest=sha(O/'MANIFEST.json'),audit=sha(O/'audit.json'),new=len(new),overlap=overlap,zeroes=dict(zero),matrix={side:len(x) for side,x in seen.items()},outside={side:len(x) for side,x in missing.items()})))
