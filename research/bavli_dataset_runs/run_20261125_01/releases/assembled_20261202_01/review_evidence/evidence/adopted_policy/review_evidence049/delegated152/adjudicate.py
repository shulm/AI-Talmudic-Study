import json,hashlib
from pathlib import Path
B=Path(__file__).parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
original={p.name:sha(p) for p in B.iterdir() if p.is_file() and p.name!='adjudicate.py'}
comparison=read(B/'comparison.json');r=read(B.parent/'delegated145/reading_r2.json')
job=read(B.parent/'jobs/bavli_tamid_continuation145.json');src=read(Path(job['source']['path']))
texts={f'Tamid {i//2+1}{"ab"[i%2]}:{j+1}':t for i,a in enumerate(src['text']) for j,t in enumerate(a)}
# Full individual source segments are exact evidence and avoid presenting the initial composite strings as continuous quotations.
evidence=[]
for f in comparison['findings']:
 evidence.append(dict(finding_id=f['id'],initial_source_quote_status='Composite excerpt/paraphrase separator field, NOT a single exact continuous quotation. Superseded for evidentiary quotation by these per-ref exact spans.',spans=[dict(ref=ref,start_char=0,end_char=len(texts[ref]),quote=texts[ref],quote_sha256_utf8=hashlib.sha256(texts[ref].encode()).hexdigest()) for ref in f['refs']]))
protocol=B.parent/'source_only_common/PROTOCOL.md';schema=B.parent/'source_only_common/schema.json';s=read(schema)
layers=s['properties']['records']['items']['allOf']
rules=[]
for rule in layers:
 layer=rule['if']['properties']['layer']['const']
 if layer in ['positions','claims']:rules.append(dict(layer=layer,content_schema=rule['then']['properties']['content']))
out=dict(status='IMMUTABLE_ADJUDICATION_ADDENDUM',original_comparison_sha256=original['comparison.json'],original_verdict_sha256=original['verdict.json'],protocol_sha256=sha(protocol),schema_sha256=sha(schema),rule_citations=[dict(path=str(protocol),line=5,quote='Read complete relevant continuations. Preserve anonymous alternatives, uncertainty, conditions, local status, transmitter/holder distinctions, and repeat occurrences.'),dict(path=str(schema),json_pointer='/properties/records/items/allOf',extracted_applicable_schemas=rules)],adjudications=[dict(finding='152-P2',effective_status='OPTIONAL_REPRESENTATIONAL_ENHANCEMENT_NOT_MANDATORY_DEFECT',reason='question_id is a required key whose value expressly permits null. The protocol does not require a non-null position link for every answer. Existing explicit answer edges already connect eye, dust and circuit_start claims to their respective questions. Comparability is established by that graph; no missing-answer or mandatory-link defect is supported.',recommendation='A non-null position link may improve direct position-table queries, but is not required for bounded acceptance.'),dict(finding='152-P3',effective_status='STRUCTURED_CONDITION_RECOMMENDATION_NOT_ESTABLISHED_LOSS',reason='The protocol requires preservation of conditions but specifies no mandatory duplication into a nonempty conditions array when proposition wording already restricts the event. Schema requires an array, permits it empty, and supplies no extraction-completeness constraint. The proposition explicitly says Incense spilled into the spoon, preserving the relevant case. Initial mandatory status exceeded demonstrated evidence.',recommendation='Populate conditions for consistent downstream querying if desired; until then consumers must read proposition plus evidence, not treat an empty array as unconditional applicability.')],effective_verdict=dict(status='BOUNDED_REQUIRES_TARGETED_CORRECTIONS',mandatory_producer_findings=['152-P1'],optional_recommendations=['152-P2','152-P3'],shared_scope_followup=['152-S1'],note='P1 concerns dedicated attribution/edges coverage, not loss of the preserved narrative claims. All original findings and verdict remain byte-preserved. No new full review or admission.'),exact_evidence=evidence,full_admission=False,ml_eligible=False,human_certification=False)
target=B/'adjudication_addendum.json';assert not target.exists();target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert all(sha(B/n)==h for n,h in original.items())
manifest=B/'ADJUDICATION_SHA256SUMS.json';assert not manifest.exists();manifest.write_text(json.dumps(dict(original_files_preserved=original,new_files={p.name:sha(p) for p in [B/'adjudicate.py',target]},source_sha256=sha(Path(job['source']['path']))),indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(addendum_sha256=sha(target),hash_receipt_sha256=sha(manifest),original_files_preserved=len(original))))
