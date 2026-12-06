import json,hashlib,importlib.util,sys,datetime,collections
from pathlib import Path
O=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
J=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261206_088/NEUTRAL_JOB.json');j=read(J)
assert sha(J.read_bytes())=='5d1b5dd8b17b3821bcf27cec264ad81c4c0e02fa28017766b1ede7bbd77c92e3'
for x in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]:assert sha(Path(x['path']).read_bytes())==x['sha256']
spec=importlib.util.spec_from_file_location('pinned_native',j['native_validator']['path']);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# Only the pinned schema is needed by validate_apply; never load a production job.
m.HERE=Path(j['common_documents'][1]['path']).parent
d=read(j['source']['path']);segments={}
for i,page in enumerate(d['text']):
 for n,t in enumerate(page):
  sid='seg_'+sha(f'Bava Batra|Wikisource Talmud Bavli|{i}|{n}'.encode())[:20]
  segments[sid]=dict(text=t,ref=f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{n+1}')
assert len(segments)==3804
initial=read(O/'initial_reading.json');delta=read(O/'additive_errata.json');final=read(O/'final_active_standalone.json')
assert sha((O/'initial_reading.json').read_bytes())==read(O/'initial_freeze.json')['sha256']
a=m.validate_apply(m.empty(),initial,segments,initial)
b=m.validate_apply(a,delta,segments,initial)
c=m.validate_apply(m.empty(),final,segments,initial)
def normalized(records):return sorted([{k:v for k,v in r.items() if k not in ['review_state','release_state','ml_eligible','supersedes']} for r in records],key=lambda r:r['id'])
assert normalized([r for r in b['records'] if r['release_state']=='valid'])==normalized(c['records'])
assert b['coverage']==c['coverage'];assert b['open_tails']==c['open_tails']
cores={x['id'] for x in j['source_coordinate_manifest']};expected={(s,l) for s in cores for l in j['required_layers']}
for p in [initial,final]:
 assert {(x['segment_id'],x['layer']) for x in p['coverage']}==expected
 assert all(x['extraction_state']=='completed' for x in p['coverage'])
 for r in p['records']:
  assert any(e['segment_id'] in cores for e in r['evidence'])
  for e in r['evidence']:assert segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
  c0=r['content']
  if r['layer']=='attributions' and c0['scope'].startswith('bb044r_'):assert c0['scope'] in {z['id'] for z in p['records']}
  relevant=[e['segment_id'] for e in r['evidence'] if e['segment_id'] in cores]
  assert all(r['id'] in next(x for x in p['coverage'] if x['segment_id']==s and x['layer']==r['layer'])['record_ids'] for s in relevant)
assert not any('supersedes' in r for r in final['records'])
cross=next(r for r in final['records'] if r['id']=='bb044r_foretaste')
assert [segments[e['segment_id']]['ref'] for e in cross['evidence']]==['Bava Batra 15b:17','Bava Batra 16a:1']
assert cross['evidence'][1]['quote']=='מעין העולם הבא'
def counts(p):return dict(records=len(p['records']),by_layer={l:sum(r['layer']==l for r in p['records']) for l in j['required_layers']},core_cells=len(p['coverage']),open_tails=len(p['open_tails']))
result=dict(all_pass=True,native_initial=True,native_additive=True,native_standalone=True,active_graph_equivalence=True,quote_offsets=True,typed_foreign_keys=True,scope_and_coverage_closure=True,structure_partitions=True,duplicate_ids=True,exact_tail_inventory=True,cross_page_completion=True,initial=counts(initial),final=counts(final),frozen_failures=[],limitations=['Mechanical validation does not establish scholarly accuracy.','One fresh source-only AI reading and later self-audit; no producer/comparator comparison, no human certification, no admission.','Exactly 20 prospective core occurrences / 160 layer cells; not a probability sample or unique-topic count.','Context 15a:11–15 and 16a:2 fully reviewed with zero core credit; displayed 16a:3–10 incidental only.','Extended Job narrative remains open beyond reviewed context; no whole-sugya closure claimed.','Inherited dialogue speaker identification and half-perutah mechanics retain explicit uncertainty.','No canonical source, production job, checkpoint or repository files written.'])
if '--write-receipt' in sys.argv:
 def write(name,data):
  p=O/name;b=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
  if p.exists():assert p.read_bytes()==b
  else:p.write_bytes(b)
 write('final_validation.json',result)
 manifest=dict(artifact_kind='BB044_SOURCE_ONLY_INDEPENDENT_FINAL_MANIFEST',status='ACCEPT_PARTIAL_WITH_EXCEPTIONS',status_scope='Source-only reconstruction only; no production acceptance verdict',job_id=j['job_id'],neutral_job_sha256=sha(J.read_bytes()),source_sha256=j['source']['sha256'],native_validator_sha256=j['native_validator']['sha256'],common_documents=j['common_documents'],core_refs=j['core_refs'],initial=result['initial'],final=result['final'],additive_records=len(delta['records']),revision_count=sum(bool(r.get('supersedes')) for r in delta['records']),exposure_chronology=['19:15:53 UTC clock-only availability; no files read.','19:27:36 UTC actual start reported before source work.','Neutral job and permitted common/source/schema/native files only.','19:30:51.475524 UTC initial frozen before second audit.','Second source-only reread and additive self-audit; no producer/comparator read at any point.'],limitations=result['limitations'],verification_command='python -X utf8 "'+str(O/'verify_only.py')+'"',files={p.name:sha(p.read_bytes()) for p in sorted(O.iterdir()) if p.is_file() and p.name!='FINAL_MANIFEST.json'})
 write('FINAL_MANIFEST.json',manifest)
else:
 manifest=read(O/'FINAL_MANIFEST.json')
 for name,h in manifest['files'].items():assert sha((O/name).read_bytes())==h,name
print(json.dumps(dict(**result,manifest_sha256=sha((O/'FINAL_MANIFEST.json').read_bytes())),ensure_ascii=False))
