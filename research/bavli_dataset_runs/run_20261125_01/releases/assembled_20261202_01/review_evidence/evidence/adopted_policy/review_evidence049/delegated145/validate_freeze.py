import json,hashlib,collections
from pathlib import Path
from datetime import datetime,timezone
import jsonschema
B=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
j=read(B.parent/'jobs/bavli_tamid_continuation145.json')
p=B/'reading.json';r=read(p)
# Pre-freeze correction of discourse voice (numeric refs must not be compared lexically).
for rec in r['records']:
 ref=rec['evidence'][0]['segment_id']
 if rec['layer']=='utterances' and ref not in ['Tamid 32b:2','Tamid 32b:3','Tamid 32b:4','Tamid 32b:5','Tamid 32b:6'] and rec['content']['composition']=='composite':
  rec['content']['textual_voice']='anonymous Mishnah narrative with embedded speech'
assert not (B/'FREEZE.json').exists()
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
s=read(Path(j['common_documents'][1]['path']))
jsonschema.Draft202012Validator(s).validate(r)
for binding in [j['source'],j['original_source_schema'],*j['common_documents']]:assert sha(Path(binding['path']).read_bytes())==binding['sha256']
src=read(Path(j['source']['path']))
texts={f'Tamid {pi//2+1}{"ab"[pi%2]}:{si+1}':t for pi,a in enumerate(src['text']) for si,t in enumerate(a)}
ids={x['id']:x for x in r['records']};assert len(ids)==len(r['records'])
for rec in r['records']:
 for e in rec['evidence']:
  assert e['segment_id'] in j['core_refs']
  assert 0<=e['start_char']<e['end_char']<=len(texts[e['segment_id']])
  assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for link in rec['links']:assert link in ids
 c=rec['content']
 if rec['layer']=='positions':
  assert ids[c['claim_id']]['layer']=='claims'
  assert c['question_id'] is None or ids[c['question_id']]['layer']=='questions'
 if rec['layer']=='edges':
  assert c['source_id'] in ids and c['target_id'] in ids
  assert ids[c['source_id']]['layer']=='claims'
  assert ids[c['target_id']]['layer'] in ['claims','questions']
  if c['relation']=='answer':assert ids[c['target_id']]['layer']=='questions'
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
assert len(r['coverage'])==37*8
assert {(c['segment_id'],c['layer']) for c in r['coverage']}=={(ref,l) for ref in j['core_refs'] for l in layers}
for c in r['coverage']:
 assert c['extraction_state']=='completed' and c['rationale']
 expected=[x['id'] for x in r['records'] if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 assert c['record_ids']==expected
for ref in j['core_refs']:
 intervals=sorted((e['start_char'],e['end_char']) for x in r['records'] if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==ref)
 cursor=0
 for a,b in intervals:assert a==cursor;cursor=b
 assert cursor==len(texts[ref])
spans=[sp for block in j['selected_blocks'] for sp in block['spans']]
assert len(spans)==37 and len({sp['ref'] for sp in spans})==37
for sp in spans:
 t=src['text'][sp['page_index']][sp['segment_index']]
 a,b=sp['offsets_codepoints'];assert t==texts[sp['ref']]
 assert sha(t[a:b].encode())==sp['span_sha256_utf8']
assert len(src['text'])==66 and len(src['text'][65])==12
assert 'וסליקא לה מסכת תמיד' in texts['Tamid 33b:12']
ex=read(B/'exposure.json');assert not(set(ex['context_only_refs'])&set(j['core_refs']))
receipt=dict(artifact_kind='local_validation_receipt',checked_at_utc=datetime.now(timezone.utc).isoformat(),schema_valid=True,source_and_instruction_hashes_verified=True,core_span_hashes_verified=37,unicode_codepoint_evidence_slices_verified=sum(len(x['evidence']) for x in r['records']),unique_ids_verified=len(ids),typed_position_and_edge_endpoints_verified=True,complete_core_layer_matrix=296,exact_primary_structure_partitions=37,endpoint_check='33b:12 is last segment of final source array and explicitly closes tractate',probability_cores=37,closing_cores=7,overlap=7,unique_cores=37,context_coverage_count=0,layer_counts=dict(collections.Counter(x['layer'] for x in r['records'])),reading_sha256=sha(p.read_bytes()),exposure_sha256=sha((B/'exposure.json').read_bytes()),limits=['Mechanical checks only; not a semantic correctness guarantee','No producer comparison or production acceptance','Local reference-form segment IDs, not canonical production-ID certification','AI provisional; not human certification; no ML qualification'])
(B/'validation_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=['reading.json','exposure.json','validation_receipt.json','build_reading.py','validate_freeze.py']
freeze=dict(artifact_kind='frozen_source_only_reading',frozen_at_utc=datetime.now(timezone.utc).isoformat(),files={f:sha((B/f).read_bytes()) for f in files},job_sha256=sha((B.parent/'jobs/bavli_tamid_continuation145.json').read_bytes()),producer_exposure_before_freeze=False,immutable_after_freeze=True)
(B/'FREEZE.json').write_text(json.dumps(freeze,indent=2)+'\n',encoding='utf-8')
(B/'SHA256SUMS.txt').write_text(''.join(f'{sha((B/f).read_bytes())}  {f}\n' for f in files+['FREEZE.json']),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
print('FREEZE SHA256',sha((B/'FREEZE.json').read_bytes()))
