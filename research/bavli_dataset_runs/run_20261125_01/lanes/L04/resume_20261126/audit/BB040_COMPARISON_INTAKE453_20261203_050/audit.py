import json,hashlib,collections,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20b_20261203');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
pin(D/'COMPARISON_FREEZE.json','ef032ba5b25656c1ffed0e054d5196ca581933be3ad8399ebe5f950b11111d3d')
freeze=rd(D/'COMPARISON_FREEZE.json');assert len(freeze['files'])==19
for n,h in freeze['files'].items():pin(D/n,h)
for x in rd(D/'PINS.json'):pin(x['path'],x['sha256'])
source_manifest=rd(R/'delegated451_source_intake/MANIFEST.json')
for n,h in source_manifest['files'].items():pin(R/'delegated451_source_intake'/n,h)
# Execute only the inspected verifier's mechanical prefix; intentionally exclude native subprocess commands.
code=(D/'verify_only.py').read_text('utf8').split('# Re-run only native pure-validation commands.')[0]
exec(compile(code,str(D/'verify_only.py')+'[mechanical-prefix]','exec'),{'__file__':str(D/'verify_only.py')})
report=rd(D/'FINAL_REPORT.json');matrix=rd(D/'FINAL_CELL_MATRIX.json');inv=rd(D/'RECORD_INVENTORIES.json');findings=rd(D/'FINAL_FINDINGS.json');cm=rd(D/'CLAIM_MAP.json');edges=rd(D/'RELATION_AUDIT.json')
sourceaudit=rd(R/'delegated451_source_intake/AUDIT.json');core=sourceaudit['scope']['core_refs']
assert {c['segment_id'] for c in matrix}=={x['id'] for x in sourceaudit['scope']['core_coordinates']}
pp=next(Path(p) for p in pins if p.endswith('PROPOSAL_040.json'));P=pp.parent;producer=rd(pp);pf=rd(P/'FREEZE_040.json')
for n,h in pf['files'].items():pin(P/n,h)
pi={x['id']:x for x in inv['producer_records']};ri={x['id']:x for x in inv['reader_active_records']}
assert list(pi.values())==producer['records'] or pi=={x['id']:x for x in producer['records']}
src=rd(next(p for p in pins if p.endswith('Wikisource Talmud Bavli.json')));ss={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):ss['seg_'+hashlib.sha256('|'.join(['Bava Batra',src['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]]=t
quotes=collections.Counter()
def walk(x,n):
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():
   t=ss[x['segment_id']];assert 0<=x['start_char']<x['end_char']<=len(t) and t[x['start_char']:x['end_char']]==x['quote'];quotes[n]+=1
  for v in x.values():walk(v,n)
 elif isinstance(x,list):
  for v in x:walk(v,n)
for n,x in [('inventories',inv),('matrix',matrix),('map',cm),('relations',edges),('findings',findings)]:walk(x,n)
for f in findings['findings']:
 assert set(f['producer_ids'])<=set(pi) and set(f['reader_ids'])<=set(ri)
assert {f['id'] for f in findings['findings']}=={'P01','P02','P03','G01','G02','G03','U01'}
zero=[]
for c in matrix:
 for side in ['producer','reader']:
  z=c[side+'_cell']
  if not z['record_ids']:zero.append(dict(segment_id=c['segment_id'],layer=c['layer'],side=side,rationale=z['rationale'],disposition=c['zero_assessment']))
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408,412,413,416,434,442,439]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(union)==1921
overlap=[ref for ref in core if (sh['Bava Batra'],ref) in union];new=[ref for ref in core if ref not in overlap]
times={k:p.stat().st_mtime for k,p in {'source_freeze':Path(next(p for p in pins if p.endswith('FINAL_SOURCE_ONLY_RECEIPT.json'))),'producer_freeze':P/'FREEZE_040.json','comparison_builder':D/'build_comparison.py','comparison_freeze':D/'COMPARISON_FREEZE.json'}.items()}
assert max(times['source_freeze'],times['producer_freeze'])<times['comparison_builder']<times['comparison_freeze']
out=dict(kind='delegated453_NONBLIND_original_BB040_technical_intake',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),role_transition='451 immutable source-only intake completed before parent explicitly authorized nonblind453. Self-report, not telemetry.',status='PASS_TECHNICAL_REWORK_TARGETED_REMAINS',comparison_members_including_freeze=20,authoritative_pins={n:freeze['files'][n] for n in ['FINAL_REPORT.json','FINAL_FINDINGS.json','FINAL_CELL_MATRIX.json']},core_refs=core,core_cells=160,producer_claims=63,reader_core_claims=86,relations=115,quote_checks=dict(quotes),zero_dispositions=zero,findings_preserved=findings,preliminary_report_preserved=rd(D/'REPORT.json'),original_failures=rd(D/'ORIGINAL_FAILURES.json'),comparator_self_audit=rd(D/'COMPARATOR_SELF_AUDIT.json'),limitations=report['limitations'],native_evidence_attributed_not_rerun=rd(D/'NATIVE_REEXECUTION.json'),own_validation='Pinned verifier mechanical prefix executed: exact matrix inventories, bidirectional claim-map coverage,115 edge inventory,zero dispositions,findings counts. Also original-source quote offsets and producer proposal binding checked. Reader native replay previously performed in451. Full producer39+040 native history remains attributed comparator evidence.',chronology_mtimes=times,chronology_limit='Reported timestamps/filesystem times support ordering; not access telemetry.',baseline_mapped_comparison_union=1921,historical_unmapped=6,baseline_reported=1927,duplicate_comparison_coordinates=overlap,new_comparison_coordinates=new,recommended_comparison_effort_credit=len(new),recommended_mapped_comparison_union=1921+len(new),recommended_reported_comparison_union=1927+len(new),source_total_unchanged=3036,source_credit=0,context_credit=0,credit_awarded_here=0,canonical_writes=0,admission=False,pending041_inspected=False,semantic_rerun=False)
for p,h in pins.items():assert sha(p)==h
save('audit.json',out);save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(files={n:sha(O/n) for n in ['audit.py','audit.json','INPUT_HASHES.json']}))
print(json.dumps(dict(result='PASS',new=len(new),overlap=overlap,zeros=collections.Counter(x['side'] for x in zero),quotes=dict(quotes),manifest=sha(O/'MANIFEST.json'))))
