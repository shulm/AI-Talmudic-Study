import json,pathlib,hashlib,sys
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent;R=O.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
q=read(R/'EFFECTIVE_READING_V2.json');inv=read(R/'SOURCE_CLAIM_INVENTORY.json');om=read(R/'OMISSION_INVENTORY.json');ids={r['id']:r for r in q['records']};matrix=read(O/'MATRIX_160_001.json')
for r in inv:
 t=ids[r['claim_id']];assert t['content']['proposition']==r['proposition'];assert t['evidence']==r['source_evidence'];assert t['content']['conditions']==r['conditions'];assert t['content']['assertion_mode']==r['mode']
for row in om:
 ids0=set(row['record_ids'])-{'bb_ind_alternative_report'}
 m=next(x for x in matrix if x['ref']==row['ref'] and x['layer']==row['layer']);assert ids0==set(m['reader_record_ids'])
manifest=read(O/'FROZEN_COMPARISON_MANIFEST_001.json')
for n,h in manifest['files'].items():assert sha(O/n)==h
summary=dict(status='SUPPLEMENTAL_INVENTORY_CHECK_PASS',original_comparison_manifest_sha256=sha(O/'FROZEN_COMPARISON_MANIFEST_001.json'),source_claim_inventory_rows=67,core_claim_rows=61,context_claim_rows=6,omission_cells=160,effective_delta='Only original bb_ind_alternative_report removed; all original inventories retained.',prefreeze_error_sha256=sha(O/'PREFREEZE_ERROR_001.txt'),verifier_sha256=sha(pathlib.Path(__file__)),finding_groups=dict(producer_rework=['P01','P02','P03','P04','P05'],reader_rework=['R01','R03','R04'],shared_surface_rework=['S02'],open_interpretation_or_modeling=['R02','S01'],reasonable_granularity=['G01','G02']),semantic_verdict='REWORK_TARGETED',admission=False,ml_eligible=False)
p=O/'SUPPLEMENTAL_VALIDATION_001.json';b=enc(summary)
if '--verify-only' in sys.argv or p.exists():assert p.read_bytes()==b
else:
 with p.open('xb') as f:f.write(b)
print(json.dumps(dict(status=summary['status'],sha256=sha(p)),indent=2))
