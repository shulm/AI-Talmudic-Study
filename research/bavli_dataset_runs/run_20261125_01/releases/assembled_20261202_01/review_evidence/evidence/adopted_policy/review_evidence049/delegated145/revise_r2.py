import json,hashlib,copy
from pathlib import Path
from datetime import datetime,timezone
import jsonschema
B=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
freeze=read(B/'FREEZE.json')
for name,digest in freeze['files'].items():assert sha(B/name)==digest
initial_hashes={p.name:sha(p) for p in B.iterdir() if p.is_file() and p.name!='revise_r2.py'}
r=read(B/'reading.json');ex=read(B/'exposure.json')
j=read(Path(ex['job_path']))
for x in [j['source'],j['original_source_schema'],*j['common_documents']]:assert sha(Path(x['path']))==x['sha256']
src=read(Path(j['source']['path']))
texts={f'Tamid {p//2+1}{"ab"[p%2]}:{s+1}':t for p,a in enumerate(src['text']) for s,t in enumerate(a)}
old=next(x for x in r['records'] if x['id']=='t145.edges.0340')
assert old['content']['relation']=='continuation'
earlier=next(x for x in r['records'] if x['id']=='t145.structure.0024')
later=next(x for x in r['records'] if x['id']=='t145.structure.0027')
assert earlier['evidence'][0]['segment_id']=='Tamid 32b:12'
assert later['evidence'][0]['segment_id']=='Tamid 33a:1'
assert texts['Tamid 32b:12'].endswith('והבזך היה בתוכו')
assert texts['Tamid 33a:1'].startswith('מלא וגדוש קטרת')
new=copy.deepcopy(old)
new.update(id='t145.r2.edges.continuation.0001',supersedes=old['id'])
new['content'].update(source_id=earlier['id'],target_id=later['id'])
new['links']=[earlier['id'],later['id']]
q='והבזך היה בתוכו';t=texts['Tamid 32b:12'];a=t.index(q)
new['evidence']=[dict(segment_id='Tamid 32b:12',start_char=a,end_char=a+len(q),quote=q),*old['evidence']]
r['records']=[new if x['id']==old['id'] else x for x in r['records']]
for c in r['coverage']:
 ids=[x['id'] for x in r['records'] if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 c['record_ids']=ids
 if ids:c['extraction_result']='records_found'
 if c['layer']=='edges' and c['segment_id'] in ['Tamid 32b:12','Tamid 33a:1']:c['rationale']='Source continuity between vessel description and its continued predicates; r2 uses earlier-to-later structure endpoints.'
ex.update(artifact_kind='source_only_exposure_record_revision',revision=2,prior_reading_sha256=sha(B/'reading.json'),prior_exposure_sha256=sha(B/'exposure.json'),revision_exposure=['Own frozen reading and exposure','Original bound source and common schema','Root supplementary mechanical finding: continuation endpoints must be structure'],producer_exposure=False,prior_reader_exposure=False,root_comparison_started=False,revision_note='Only continuation endpoint typing/direction and corresponding coverage references corrected; no producer labels received.')
jsonschema.Draft202012Validator(read(Path(j['common_documents'][1]['path']))).validate(r)
ids={x['id']:x for x in r['records']};assert len(ids)==343
arg={'claims','utterances','questions','positions'}
for x in r['records']:
 for e in x['evidence']:assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for link in x['links']:assert link in ids
 c=x['content']
 if x['layer']=='positions':
  assert ids[c['claim_id']]['layer']=='claims'
  assert c['question_id'] is None or ids[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':
  sl=ids[c['source_id']]['layer'];tl=ids[c['target_id']]['layer']
  if c['relation']=='continuation':assert sl==tl=='structure'
  else:assert sl in arg and tl in arg
  if c['relation']=='answer':assert tl=='questions'
assert len(r['coverage'])==296
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
assert {(c['segment_id'],c['layer']) for c in r['coverage']}=={(ref,l) for ref in j['core_refs'] for l in layers}
for c in r['coverage']:
 assert c['record_ids']==[x['id'] for x in r['records'] if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
for ref in j['core_refs']:
 ints=sorted((e['start_char'],e['end_char']) for x in r['records'] if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==ref)
 cursor=0
 for a,b in ints:assert a==cursor;cursor=b
 assert cursor==len(texts[ref])
def write(name,data):
 p=B/name;assert not p.exists()
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
write('reading_r2.json',r);write('exposure_r2.json',ex)
write('erratum_r2.json',dict(artifact_kind='additive_erratum',superseded_edge_id=old['id'],replacement_edge_id=new['id'],initial_reading_sha256=sha(B/'reading.json'),initial_receipt_preserved=True,initial_receipt_scope_gap='Initial validator required all edge sources to be claims and targets claims/questions; it failed to apply the continuation-specific structure-to-structure contract. Its PASS was narrower than full contract validation.',source_basis='32b:12 ends with the bowl inside the spoon; 33a:1 continues that same bowl description with full/heaped incense and cover. This is source continuation, not an invented argument relation.',correction='Replace claims-to-claims continuation with earlier structure t145.structure.0024 to later structure t145.structure.0027; retain exact existing evidence and add preceding bowl clause.',unchanged_initial_files=initial_hashes,semantic_limit='No additional claim or argument conclusion inferred; no producer exposure or production acceptance.'))
write('validation_r2.json',dict(artifact_kind='local_validation_receipt_revision',revision=2,checked_at_utc=datetime.now(timezone.utc).isoformat(),schema_valid=True,source_instruction_hashes_verified=True,unicode_evidence_slices_verified=344,records=343,coverage_rows=296,exact_primary_partitions=37,relation_specific_graph_types_verified=True,continuation_endpoint_rule='structure -> structure',argument_endpoint_rule='claims/utterances/questions/positions -> claims/utterances/questions/positions',initial_files_preserved=True,reading_sha256=sha(B/'reading_r2.json'),exposure_sha256=sha(B/'exposure_r2.json'),limits=['Mechanical check, not scholarly certification','No producer comparison, canonical ID compatibility, production acceptance or ML qualification']))
for name,digest in initial_hashes.items():assert sha(B/name)==digest
files=['reading_r2.json','exposure_r2.json','validation_r2.json','erratum_r2.json','revise_r2.py']
write('FREEZE_r2.json',dict(artifact_kind='frozen_source_only_revision',revision=2,frozen_at_utc=datetime.now(timezone.utc).isoformat(),files={f:sha(B/f) for f in files},initial_freeze_sha256=sha(B/'FREEZE.json'),producer_exposure_before_freeze=False))
p=B/'SHA256SUMS_r2.txt';assert not p.exists();p.write_text(''.join(f'{sha(B/f)}  {f}\n' for f in files+['FREEZE_r2.json']),encoding='utf-8')
print(json.dumps({'reading_r2_sha256':sha(B/'reading_r2.json'),'freeze_r2_sha256':sha(B/'FREEZE_r2.json'),'initial_files_preserved':True}))
