"""Read-only verifier: no production JOB, submit, pointer, or filesystem mutations."""
import pathlib,json,hashlib,sys,importlib.util,collections
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
load=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
J=load(O/'neutral_job.json')
for v in J['common_documents']+[J['source'],J['original_source_schema'],J['native_validator']]:assert H(pathlib.Path(v['path']).read_bytes())==v['sha256']
for v in J['common_documents']+[J['native_validator']]:assert H((O/'native'/pathlib.Path(v['path']).name).read_bytes())==v['sha256']
F=load(O/'initial/freeze.json')
for n,h in F['files'].items():assert H((O/'initial'/n).read_bytes())==h
sp=importlib.util.spec_from_file_location('native_reader_validator',O/'native/runner.py');r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
D=load(J['source']['path']);segments={}
for row in load(O/'source_excerpt.json'):
 a,b=row['source_index'];assert row['text']==D['text'][a][b];assert H(row['text'].encode())==row['text_sha256'];segments[row['id']]=row
p=load(O/'initial/proposal.json');contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
state=r.validate_apply(r.empty(),p,segments,contract)
if (O/'self_audit/errata.json').exists():state=r.validate_apply(state,load(O/'self_audit/errata.json'),segments,contract)
active={x['id']:x for x in state['records'] if x['release_state']=='valid'}
for x in active.values():
 c=x['content'];l=x['layer']
 if l=='claims':assert c['scope'] in active and active[c['scope']]['layer'] in ['utterances','structure']
 if l=='attributions':assert c['scope'] in active and active[c['scope']]['layer'] in ['utterances','claims','positions','questions']
 if l in ['claims','attributions']:assert c['scope'] in x['links']
 if l=='positions':assert c['claim_id'] in x['links'];assert c['question_id'] is None or c['question_id'] in x['links']
 if l=='edges':assert c['source_id'] in x['links'] and c['target_id'] in x['links']
 for d in x['links']:assert d in active
core={x['id'] for x in J['source_coordinate_manifest']}
assert len(core)==20;assert len(state['coverage'])==160
assert {(c['segment_id'],c['layer']) for c in state['coverage']}=={(s,l) for s in core for l in J['required_layers']}
for c in state['coverage']:
 assert c['extraction_state']=='completed'
 if c['layer']!='reconciliation':
  expected={x['id'] for x in active.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])};assert set(c['record_ids'])==expected,(c['layer'],c['segment_id'])
assert not set(J['core_refs']) & set(load(O/'initial/context_exposure.json')['fully_reviewed_context'])
if (O/'FINAL_MANIFEST.json').exists():
 for n,h in load(O/'FINAL_MANIFEST.json')['files'].items():assert H((O/n).read_bytes())==h,n
print(json.dumps(dict(status='PASS',native_validate_apply=True,typed_scope_dependency_closure=True,original_quote_offsets=True,exact_core_cells=160,core_segments=20,active_records=len(active),layers=dict(collections.Counter(x['layer'] for x in active.values())),initial_sha=H((O/'initial/proposal.json').read_bytes()),errata_sha=H((O/'self_audit/errata.json').read_bytes()) if (O/'self_audit/errata.json').exists() else None,production_access=False),indent=2))
