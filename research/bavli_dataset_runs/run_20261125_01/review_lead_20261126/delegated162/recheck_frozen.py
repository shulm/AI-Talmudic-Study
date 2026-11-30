import pathlib,json,hashlib,datetime
O=pathlib.Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f=json.loads((O/'freeze.json').read_text(encoding='utf-8'))
for name,digest in f['files'].items():assert sha(O/name)==digest
receipt=json.loads((O/'validation_receipt.json').read_text(encoding='utf-8'));assert receipt['status']=='PASS'
event=dict(event='post_freeze_console_print_failure',detail='validate_and_freeze.py completed all assertions and wrote validation_receipt.json and freeze.json, then failed printing non-ASCII failure metadata under cp1252. Frozen artifacts were not changed. Their hashes have now been independently rechecked.',correction='ASCII-only console summary; retained original validator unchanged.',freeze_sha256=sha(O/'freeze.json'),validation_receipt_sha256=sha(O/'validation_receipt.json'),reading_sha256=sha(O/'reading.json'),exposure_sha256=sha(O/'exposure.json'),recheck='PASS')
p=O/'post_freeze_console_event.json';assert not p.exists();p.write_text(json.dumps(event,indent=2),encoding='utf-8')
print(json.dumps(event));print('event_sha256',sha(p));print('records',receipt['record_count'],'core',receipt['core_ref_count'],'coverage',receipt['coverage_entries'])
