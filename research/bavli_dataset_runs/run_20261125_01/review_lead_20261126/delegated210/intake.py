import json, hashlib, re
from pathlib import Path
from collections import Counter
import jsonschema
R=Path(__file__).resolve().parent.parent
D=R/'delegated204'
load=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pins={}
def pin(p,h):
 assert sha(p)==h,str(p)
 pins[str(p)]=h
pin(D/'freeze_manifest.json','c86cc31ecf88e960124050eb6f915183c0aeed56b0848f96a7d204fc60a43f37')
for f,h in load(D/'freeze_manifest.json')['files'].items():pin(D/f,h)
pin(R/'jobs/bavli_horayot_next204.json','b54bee6e71eecb759c94c1b9225bc7d654575afcea91de664df4e2ddfb81da01')
j=load(R/'jobs/bavli_horayot_next204.json'); p=load(D/'reading.v2.json'); sm=load(D/'source_manifest.json')
for x in [j['source'],j['original_source_schema'],j['frozen_plan']]+j['common_documents']+sm['inputs']:pin(x['path'],x['sha256'])
assert sm['job_sha256']==sha(R/'jobs/bavli_horayot_next204.json')
raw=load(j['source']['path'])
def txt(ref):
 m=re.fullmatch(r'Horayot (\d+)([ab]):(\d+)',ref)
 return raw['text'][2*int(m[1])-2+(m[2]=='b')][int(m[3])-1]
assert p['source_sha256']==j['source']['sha256']
assert p['protocol_sha256']==j['common_documents'][0]['sha256']
assert p['schema_sha256']==j['common_documents'][1]['sha256']
jsonschema.Draft202012Validator(load(j['common_documents'][1]['path'])).validate(p)
assert len(j['core_refs'])==len(set(j['core_refs']))==20
assert [c['ref'] for c in sm['cores']]==j['core_refs']
for c in sm['cores']:
 assert hashlib.sha256(txt(c['ref']).encode()).hexdigest()==c['sha256_utf8']
 assert len(txt(c['ref']))==c['length_codepoints']
by={r['id']:r for r in p['records']};assert len(by)==len(p['records'])
inactive={r['supersedes'] for r in p['records'] if r.get('supersedes')}
active={k:v for k,v in by.items() if k not in inactive}
quotes=0
for r in by.values():
 for e in r['evidence']:
  assert 0<=e['start_char']<=e['end_char']<=len(txt(e['segment_id']))
  assert txt(e['segment_id'])[e['start_char']:e['end_char']]==e['quote'];quotes+=1
 assert all(x in by for x in r['links'])
 if r.get('supersedes'):
  assert r['supersedes'] in by and by[r['supersedes']]['layer']==r['layer']
  seen={r['id']};cur=r
  while cur.get('supersedes'):
   k=cur['supersedes'];assert k not in seen;seen.add(k);cur=by[k]
for r in active.values():
 assert all(k in active for k in r['links'])
 c=r['content']
 if r['layer']=='positions':
  assert c['claim_id'] in active and active[c['claim_id']]['layer']=='claims'
  if c['question_id']:assert c['question_id'] in active and active[c['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  s,t=c['source_id'],c['target_id'];assert s in active and t in active
  allowed=['structure'] if c['relation']=='continuation' else ['claims','questions','positions','utterances']
  assert active[s]['layer'] in allowed and active[t]['layer'] in allowed
a=load(D/'ACTIVE.json');assert set(a['active_record_ids'])==set(active) and set(a['superseded_record_ids'])==inactive
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
assert len(p['coverage'])==160
assert {(c['segment_id'],c['layer']) for c in p['coverage']}=={(ref,l) for ref in j['core_refs'] for l in layers}
for c in p['coverage']:
 assert c['extraction_state']=='completed' and c['rationale']
 expected={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 assert set(c['record_ids'])==expected
for ref in j['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in active.values() if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
 cursor=0
 for start,end in spans:assert start==cursor;cursor=end
 assert cursor==len(txt(ref))
v1=load(D/'reading.v1.json');assert all(by[r['id']]==r for r in v1['records'])
corr=load(D/'corrections.json')
for c in corr:assert by[c['new']]['supersedes']==c['old']
assert not any('R. Eliezer' in json.dumps(r['content'],ensure_ascii=False) for r in active.values())
audit=load(R/'delegated199/audit.json');h=next(x for x in audit['tractates'] if x['tractate']=='Horayot')
old=load(R/'HORAYOT179_READING_INTAKE_183.json')
prior=set(old['core_refs'])|{r for x in old['prior_credited_horayot_readings'] for r in x['core_refs']}
assert prior==set(h['source_refs']) and len(prior)==50
core=set(j['core_refs']);assert not core&prior
plan={x['ref'] for x in h['plan_coordinates']};scope=load(R/'HORAYOT204_SCOPE_207.json')
assert core&plan==set(scope['original_plan_intersection']) and core-plan==set(scope['outside_original_plan'])
for f in ['delegated199/audit.json','HORAYOT179_READING_INTAKE_183.json','HORAYOT204_SCOPE_207.json']:pins[str(R/f)]=sha(R/f)
out=dict(artifact_kind='root_delegated_technical_source_only_reading_intake',status='PASS_MECHANICAL_ONLY',technical_intake_agent='/root/intake_horayot210',reader='/root/reader_horayot204',effective_reading_sha256=sha(D/'reading.v2.json'),freeze_sha256=sha(D/'freeze_manifest.json'),checks=dict(frozen_files_and_pins='PASS',schema='PASS',exact_source_spans=quotes,unique_ids=True,typed_endpoints=True,continuation_structure_to_structure=True,acyclic_supersession_valid_targets=True,active_graph=True,coverage_cells=160,primary_partitions=20,core_hashes=20,original_records_preserved=True,explicit_abbreviation_correction_preserved=True),total_records=len(by),active_records=len(active),superseded_records=len(inactive),layer_counts=dict(Counter(r['layer'] for r in active.values())),core_refs=j['core_refs'],original_plan_intersection_refs=sorted(core&plan),outside_original_plan_refs=sorted(core-plan),original_plan_intersection_count=19,outside_original_plan_count=1,prior_credited_horayot_core_refs=sorted(prior),prior_core_overlap_refs=[],new_source_credit_refs=j['core_refs'],new_reading_credit=20,source_reading_union_before=2505,source_reading_union_after=2525,horayot_reading_union_before=50,horayot_reading_union_after=70,comparison_credit=0,reported_comparison_total_unchanged=1357,mapped_comparison_total_unchanged=1351,context_full_review_credit=0,full_admission=False,eligibility_change=False,ml_eligible=False,human_certification=False,open_tails=p['open_tails'],exposure_declaration=load(D/'exposure.json'),limitations=['Mechanical validation only, not a semantic repeat or omission review.','Source-only historical blindness is a reader declaration, not independently reconstructed.','Prior context is not prior core credit. No production acceptance, paired comparison, admission, eligibility or certification.'],files=[dict(path=k,sha256=v) for k,v in pins.items()])
target=R/'HORAYOT204_READING_INTAKE_210.json'
with target.open('x',encoding='utf-8') as f:json.dump(out,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(dict(path=str(target),sha256=sha(target),records=len(by),active=len(active),quotes=quotes,new_credit=20)))
