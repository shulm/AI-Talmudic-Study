"""Add an omitted embedded rhetorical question; never overwrite the frozen initial reading."""
import json,hashlib
from pathlib import Path
import jsonschema
P=Path(__file__).resolve().parent
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
original=read(P/'initial_reading.json'); proposal=read(P/'initial_reading.json')
u=next(r for r in proposal['records'] if r['id']=='h380.u.notbest')
base=u['evidence'][0]; quote='פסח מי לא קאכיל'; offset=base['quote'].index(quote)
e=dict(segment_id=base['segment_id'],start_char=base['start_char']+offset,end_char=base['start_char']+offset+len(quote),quote=quote)
q=dict(id='h380.q.passover_still_eaten',layer='questions',evidence=[e],content=dict(formulation='Does he not still eat the Passover offering?',question_origin='explicit',conditions=['The gluttonous eater may fail to perform optimally, yet the offering is eaten.'],answer_set_status='partial'),origin='source_paraphrase',uncertainty=[],links=['h380.u.notbest','h380.c.notbest'])
proposal['records'].append(q)
for c in proposal['coverage']:
    if c['segment_id']==e['segment_id'] and c['layer']=='questions':
        c['record_ids'].append(q['id']);c['rationale']+=' Addendum 01 explicitly extracts the embedded rhetorical question פסח מי לא קאכיל; its content was already represented in the initial claim.'
    if c['segment_id']==e['segment_id'] and c['layer']=='reconciliation':c['rationale']+=' Addendum 01 records the previously implicit question as an explicit question-layer record.'
job=read(P.parent/'jobs/bavli_horayot_next380.json');schema=read(Path(job['common_documents'][1]['path']))
jsonschema.Draft202012Validator(schema).validate(proposal)
source=read(Path(job['source']['path']));assert source['text'][19][7][e['start_char']:e['end_char']]==quote
assert proposal['records'][:-1]==original['records']
assert len(proposal['coverage'])==160
ids={r['id'] for r in proposal['records']};assert len(ids)==len(proposal['records']);assert all(x in ids for x in q['links'])
def save(name,obj):
    with (P/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
save('reading_addendum_01.json',proposal)
save('addendum_01_validation.json',dict(reason='Source-only self-review caught one explicit rhetorical question represented by a claim but omitted as a question record.',comparison_performed=False,initial_preserved_sha256=h(P/'initial_reading.json'),freeze_original_sha256=h(P/'FREEZE.json'),added_record=q['id'],original_records_unchanged=True,coverage_cells=160,records=364,checks=['Common JSON schema','New exact original-source occurrence offsets','Unique ID and links','All 363 prior records byte-equivalent as parsed objects','Only two 10b:8 coverage entries changed; prior coverage preserved in initial artifact'],limits='Inherits initial local mechanical checks for unchanged records; no producer runner execution or semantic certification.'))
save('FREEZE_ADDENDUM_01.json',dict(phase='source_only_precomparison_addendum',original_freeze_sha256=h(P/'FREEZE.json'),artifacts=[dict(path=n,sha256=h(P/n)) for n in ['addendum_01.py','reading_addendum_01.json','addendum_01_validation.json']],corrections_are_additive=True))
print(json.dumps({n:h(P/n) for n in ['reading_addendum_01.json','addendum_01_validation.json','FREEZE_ADDENDUM_01.json']},indent=2))
