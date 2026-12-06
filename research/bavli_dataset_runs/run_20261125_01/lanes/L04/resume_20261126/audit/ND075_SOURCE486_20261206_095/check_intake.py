import json, hashlib, importlib.util, sys, datetime
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20c_20261206')
JP=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json')
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def enc(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def save(n,x): (OUT/n).open('xb').write((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
checks=[]
def check(name,ok):
 checks.append(dict(check=name,passed=bool(ok)))
 assert ok,name
check('entry manifest hash',sha(D/'FINAL_MANIFEST.json')=='cbd3f78463b0977d8b8fd2a8c14df5585b12492c1c91ff64a78c95225b0feae8')
check('neutral job hash',sha(JP)=='24af75b6ce71ff0c5fa24507040899b0eff14b89427b195f0a81598735fc1735')
j=read(JP); manifest=read(D/'FINAL_MANIFEST.json')
pins=[dict(path=str(D/n),sha256=h) for n,h in manifest['files'].items()]+j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]
for x in pins: check('hash '+x['path'],sha(x['path'])==x['sha256'])
for n,h in read(D/'INITIAL_FREEZE.json')['sha256'].items(): check('initial freeze '+n,sha(D/n)==h)
src=read(j['source']['path']); rows={}
for i,pg in enumerate(src['text']):
 for k,t in enumerate(pg):
  sid='seg_'+hashlib.sha256('|'.join(['Nedarim',src['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]
  rows[sid]=dict(id=sid,ref=f'Nedarim {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',source_index=[i,k],text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest())
check('original segment count',len(rows)==j['source']['source_segments'])
check('core coordinate manifest hash (compact sorted JSON without trailing newline)',hashlib.sha256(enc(j['source_coordinate_manifest']).rstrip(b'\n')).hexdigest()==j['core_coordinate_manifest_sha256'])
for r in j['source_coordinate_manifest']: check('exact core '+r['ref'],all(rows[r['id']][k]==v for k,v in r.items()))
scope=read(D/'initial.scope.json'); summary=read(D/'QA_SUMMARY.json'); audit=read(D/'self_audit.json'); p=read(D/'initial.native.json'); a=read(D/'additive.native.json')
check('exact declared core',scope['core_refs']==j['core_refs'])
byref={r['ref']:r for r in rows.values()}
coords=[]
for role,refs in [('core',j['core_refs']),('context_full_reader_declared',scope['context_fully_reviewed']),('context_incidental_reader_declared',scope['context_incidental_display_only'])]:
 for ref in refs:
  r=byref[ref];coords.append(dict(source_sha256=j['source']['sha256'],role=role,**{k:v for k,v in r.items() if k!='text'},new_reading_credit=0))
check('context roles disjoint',len({x['ref'] for x in coords})==len(coords))
check('summary full context agreement',summary['context_full']==scope['context_fully_reviewed'])
check('summary incidental agreement',summary['context_incidental']==scope['context_incidental_display_only'])
sp=importlib.util.spec_from_file_location('intake_pinned',j['native_validator']['path']); m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);m.HERE=Path(j['common_documents'][1]['path']).parent
contract=dict(tractate=j['tractate'],source_sha256=j['source']['sha256'],schema_sha256=j['common_documents'][1]['sha256'],protocol_sha256=j['common_documents'][0]['sha256'])
s0=m.validate_apply(m.empty(),p,rows,contract);s=m.validate_apply(s0,a,rows,contract)
active={r['id']:r for r in s['records'] if r['release_state']=='valid'}
check('native replay counts',(len(s0['records']),len(a['records']),len(s['records']),len(active))==(351,17,368,363))
check('open tails empty',s['open_tails']==[])
check('receipt equivalence',all(read(D/'VALIDATION_RECEIPT.json')['result'][k]==v for k,v in dict(initial_records=len(s0['records']),total_records=len(s['records']),active_records=len(active),completed_core_cells=len(s['coverage']),open_tails=s['open_tails']).items()))
check('original record payloads retained',all(all(next(x for x in s['records'] if x['id']==r['id'])[k]==v for k,v in r.items()) for r in p['records']))
expected={(x['id'],l) for x in j['source_coordinate_manifest'] for l in j['required_layers']}
for label,state in [('initial',s0),('additive',s)]:
 check(label+' exact cells',{(x['segment_id'],x['layer']) for x in state['coverage']}==expected and len(state['coverage'])==160)
 check(label+' all cells completed',all(x['extraction_state']=='completed' for x in state['coverage']))
 for c in state['coverage']:
  expected_ids={r['id'] for r in state['records'] if r['release_state']=='valid' and (r['layer']==c['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
  assert set(c['record_ids'])==expected_ids
 check(label+' coverage closure and rationale presence',all(c['rationale'].strip() for c in state['coverage']))
for r in active.values():
 c=r['content']
 if r['layer']=='attributions': assert c['scope'] in active and c['scope'] in r['links']
 if r['layer']=='positions': assert c['claim_id'] in r['links'] and (not c['question_id'] or c['question_id'] in r['links'])
 if r['layer']=='edges': assert c['source_id'] in r['links'] and c['target_id'] in r['links']
check('active scope and endpoint links',True)
check('evidence confined to core/full-context declarations',{rows[e['segment_id']]['ref'] for r in s['records'] for e in r['evidence']}<=set(j['core_refs']+scope['context_fully_reviewed']))
cells=read(D/'initial.cell_dispositions.json')
check('disposition exact cells',len(cells)==160 and {(x['ref'],x['layer']) for x in cells}=={(r,l) for r in j['core_refs'] for l in j['required_layers']})
check('disposition observations and uncertainty fields present',all(x['observation'].strip() and 'uncertainty' in x for x in cells))
zero=[x for x in cells if not x['record_ids']]
check('zero cell observations present',all(x['observation'].strip() for x in zero))
times=[scope['actual_start_utc'].replace(' UTC','+00:00'),read(D/'INITIAL_FREEZE.json')['frozen_utc'],audit['utc'],read(D/'VALIDATION_RECEIPT.json')['utc'],summary['completed_utc'],manifest['frozen_utc']]
check('declared chronology ordered',times==sorted(times,key=lambda x:datetime.datetime.fromisoformat(x)))
save('source_coordinates_additive.json',dict(purpose='Parent global dedup input; occurrence coordinates, not unique topics or new reading',new_semantic_reading_credit=0,coordinates=coords))
save('reader_assertions_preserved.json',dict(attribution='Frozen independent reader assertions; not newly adopted semantic findings or authenticated runtime telemetry',initial_scope=scope,self_audit=audit,summary=summary,initial_freeze=read(D/'INITIAL_FREEZE.json'),initial_artifact_hashes=read(D/'INITIAL_FREEZE.json')['sha256']))
save('TECHNICAL_INTAKE.json',dict(status='TECHNICAL_CHECKS_PASS_NO_SEMANTIC_CREDIT',new_semantic_reading_credit=0,checks=checks,initial_records=351,additive_records=17,total_records=368,active_records=363,superseded_records=5,core_segments=20,core_cells=160,full_context_declared=6,incidental_context_declared=3,initial_zero_cells=len(zero),open_tails=[],initial_state_sha256=hashlib.sha256(enc(s0)).hexdigest(),additive_state_sha256=hashlib.sha256(enc(s)).hexdigest(),qualifications=['Mechanical validation only; no new source reading or semantic adequacy judgment.','Initial payloads and self-audit/failures/uncertainties preserved by hash and attributed sidecar.','Declared chronology is internally ordered; it is not authenticated full runtime telemetry.','No producer/comparison artifacts followed; no canonical writes, admission, eligibility or publication.','Zero-cell rationale presence checked, not scholarly adequacy.'],blocked_validation=['Protocol production run-contract/commit and producer comparison not inspected under source-only isolation; no production equivalence asserted.'],execution_safety='Inspected verify_only.py and runner.py before read-only execution; only validate_apply invoked; bytecode disabled. Authoring builders not executed.',entry_manifest_sha256=sha(D/'FINAL_MANIFEST.json'),neutral_job_sha256=sha(JP),pins=pins))
save('MANIFEST.json',dict(artifact_kind='SOURCE_ONLY_TECHNICAL_INTAKE486',new_semantic_reading_credit=0,files={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'}))
print(json.dumps(dict(status='PASS',checks=len(checks),zero_cells=len(zero),output=str(OUT))))
