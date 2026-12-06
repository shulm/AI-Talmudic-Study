import json,hashlib
from pathlib import Path
O=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20c_20261203')
D=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated478_intake')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=read(O/'FREEZE.json');assert sha(O/'FREEZE.json')=='e2372bd03082e09efa1a2034d825dcb923f67b04fdfe860fee8e67414a64e1de'
checks=[dict(file=k,expected=h,actual=sha(O/k),match=sha(O/k)==h) for k,h in f['files'].items()];assert len(checks)==11 and all(c['match'] for c in checks)
source=read(O/'SOURCE_READ.json');cells=read(O/'CELL_COMPARISON_160.json');cross=read(O/'CLAIM_CROSSWALK.json');findings=read(O/'FINDINGS.json');hist=read(O/'PRESERVED_HISTORY.json')
assert len(cells)==160
pc={i for row in cross for i in row['producer_claim_ids']};rc={i for row in cross for i in row['reader_claim_ids']};assert len(pc)==67 and len(rc)==89
assert [x['id'] for x in findings]==['F%02d'%i for i in range(1,9)]
assert [x['id'] for x in hist['reader_selfaudit_events']]==['SA'+str(i) for i in range(1,9)]
r=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20c_20261203')
assert hist['reader_selfaudit_events']==read(r/'selfaudit.ledger.json')['events']+[read(r/'selfaudit.second.ledger.json')]
terminal=read(r/'terminal.manifest.json');assert terminal['terminal_utc']<f['actual_start_utc']
coords=dict(status='NONBLIND_COMPARISON_COORDINATES_GLOBAL_DEDUP_RESERVED_TO_ROOT',baseline_mapped=1981,baseline_unmapped=6,baseline_total=1987,core_refs=source['core_refs'],context_refs=source['fully_read_context'],candidate_core_count=20,credits_awarded=0,new_unique_count=None,cohort='prospective_exact_next20_not_probability_sample')
(D/'COMPARISON_COORDINATES_ADDITIVE.json').write_text(json.dumps(coords,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report=dict(status='NONBLIND_TECHNICAL_INTAKE_PENDING_NATIVE_REPLAY',freeze_sha256=sha(O/'FREEZE.json'),member_count_including_freeze=12,members=checks,claim_map=dict(producer_unique_ids=len(pc),reader_unique_ids=len(rc),includes_context_claims=True),core_cells=160,findings_attributed_preserved=findings,preserved_history=hist,chronology=dict(reader_terminal_utc=terminal['terminal_utc'],comparator_start_utc=f['actual_start_utc'],comparison_freeze_utc=f['freeze_utc'],limitation='Recorded chronology and exposure self-reports; not telemetry or independent proof of blindness.'),source_intake_preserved='delegated473_source_intake receipt and original files unchanged; coordinate additive frozen before this NONBLIND intake',native_replay='See validation_attempt01.txt; completion status to be added without overwriting this report',semantic_scope='Technical verification only; F01-F08 are attributed comparator findings, not fresh semantic adjudication',pending043_access=False,credits_awarded=0,admission=False,canonical_writes=0,source_corpus_writes=0,ml_eligible=False,global_dedup='Reserved to parent; exact coordinates supplied; no newness asserted')
(D/'intake_attempt01.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'members':12,'cells':160,'producer_claims':len(pc),'reader_claims':len(rc),'findings':len(findings),'selfaudit_events':len(hist['reader_selfaudit_events']),'intake_sha256':sha(D/'intake_attempt01.json')}))
