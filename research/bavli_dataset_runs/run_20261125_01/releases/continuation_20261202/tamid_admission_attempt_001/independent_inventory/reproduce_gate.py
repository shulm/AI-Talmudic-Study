import json,hashlib,importlib.util,sys,collections
from pathlib import Path
sys.dont_write_bytecode=True
p=Path('F:/Sefaria_QA/tamid_admission_20261202');read=lambda x:json.loads(Path(x).read_text(encoding='utf-8-sig'));sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
a=read(p/'ACTUAL_GATE_RESULT_001.json');assert sha(p/'ACTUAL_GATE_RESULT_001.json')=='2ec0f9f2f65e03942cb4c53fae17a201dd239f7a13d1a03ae00183f6c77cd41a';g=Path(a['gate_file']);assert sha(g)==a['gate_sha256']=='11d075b6c1298ebc5891b89979ed6df8b95859c2d4003248f4eb65ed19a147c4'
for z in a['authority']:assert sha(p/z['path'])==z['sha256']
c=read(p/a['context_path']);r=read(p/a['receipt_path']);assert sha(p/a['context_path'])==a['context_sha256'];assert sha(p/a['receipt_path'])==a['receipt_sha256'];old=read(p/'CONTEXT_proposed_v3.json');diff={k for k in set(c)|set(old) if c.get(k)!=old.get(k)};print('authorized context delta',diff)
spec=importlib.util.spec_from_file_location('independent_gate',g);gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate);result=gate.validate_admission(r,c,p);assert result==a['result'];assert result['status']=='UNADMITTED' and result['errors']==['incorrect artifact kind: observed_exposure'];assert result['extraction_complete']
f=read(p/'FINITE_REQUIREMENTS.json');iv=read(p/'CELL_EVIDENCE_INVENTORY_v2.json');assert sha(p/'FINITE_REQUIREMENTS.json')==a['finite_requirements_sha256'];req=f['requirements'];print('classes',collections.Counter(x['classification'] for x in req));print('noncell',[(x['requirement_id'],x['responsible_owner']) for x in req if not x['requirement_id'].startswith('source-pass:')]);print('omission keys',read(p/r['omission_evidence']['path']).keys())
assert diff=={'admission_hold','approved_evidence_sha256'} and c['admission_hold'] is False and set(c['approved_evidence_sha256'])==set(old['verified_evidence_sha256'])
om=read(p/r['omission_evidence']['path']);adapted={(x['segment_id'],x['layer']) for x in om['cells']};assert len(adapted)==58
allcells={(x['segment_id'],x['layer']):x for x in iv['cells']};pending=[x for x in req if x['requirement_id'].startswith('source-pass:')];assert { (x['subject']['segment_id'],x['subject']['layer']) for x in pending}==set(allcells)-adapted
for x in pending:
 src=allcells[x['subject']['segment_id'],x['subject']['layer']];assert x['requirement_id']==src['requirement_id'] and x['responsible_owner']==src['responsible_owner'];assert all(src[k]==v for k,v in x['subject'].items())
expected=set()
for bundle,compref in zip(r['readings'],r['comparisons']):
 rd=read(p/bundle['reading']['path']);ex=read(p/bundle['exposure']['path']);expected.add('exposure:'+rd['reader_id']);assert ex['kind']=='unresolved_exposure_requirement'
 cp=read(p/compref['path'])
 for key in ['started_at','finished_at']:assert cp[key] is None;expected.add('chronology:'+compref['path']+':'+key)
 if rd['frozen_at'] is None:expected.add('chronology:'+bundle['reading']['path']+':frozen_at')
assert expected=={x['requirement_id'] for x in req if not x['requirement_id'].startswith('source-pass:')};assert len({x['requirement_id'] for x in req})==421
cov={(x['segment_id'],x['layer']):x for x in c['coverage']};orig={}
for pref in c['proposal_refs']:
 prop=read(p/pref['path'])
 for cell in prop['coverage']:orig[cell['segment_id'],cell['layer']]=pref['sha256']
for row in om['cells']:
 x=read(p/row['source_pass_evidence']['path']);assert sha(p/row['source_pass_evidence']['path'])==row['source_pass_evidence']['sha256'];key=row['segment_id'],row['layer'];assert x['snapshot_sha256']==c['snapshot_sha256'] and x['coverage_cell_sha256']==gate.digest(cov[key]) and x['proposal_sha256']==orig[key];assert c['source_segments'][key[0]][x['start']:x['end']]==x['quote']
 for ob in x['observations']:
  assert gate.source_spans(ob['source_spans'],c['source_segments'])=={key[0]};assert all(c['record_hashes'][k]==h and key[0] in c['record_source_ids'][k] for k,h in ob['record_hashes'].items())
 if key[1]=='reconciliation':assert set(x['checked_layers'])==set(gate.LAYERS[:-1]);assert x['checked_record_hashes']=={k:h for k,h in c['record_hashes'].items() if key[0] in c['record_source_ids'][k]}
receipt=dict(status='INDEPENDENTLY_REPRODUCED_UNADMITTED',actual_result_sha256=sha(p/'ACTUAL_GATE_RESULT_001.json'),context_sha256=a['context_sha256'],gate_sha256=a['gate_sha256'],receipt_sha256=a['receipt_sha256'],result_identical=True,first_error=result['errors'],extraction_complete=True,completed_each_layer=207,finite_requirements_sha256=sha(p/'FINITE_REQUIREMENTS.json'),finite_requirements=421,remaining_existing_evidence_adapters=408,provenance_groups=4,chronology_fields=9,adapted_cells_technical_check=58,limitations=['Gate short-circuits at unresolved observed_exposure kind; later gates did not pass.','58 adapter checks establish exact fields/source spans/record bindings, not independent source-semantic approval.','421 requirements are adapter/provenance/chronology work, not 421 missing source observations.','FINITE_REQUIREMENTS authority_status describes preauthorization assembly; actual root authorization is separately verified.'],canonical_mutations=0,gate_mutations=0,new_source_credit=0)
fout=p/'independent_inventory/ACTUAL_GATE_REPRODUCTION_001.json';assert not fout.exists();fout.write_text(json.dumps(receipt,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8');print('RECEIPT',sha(fout))
