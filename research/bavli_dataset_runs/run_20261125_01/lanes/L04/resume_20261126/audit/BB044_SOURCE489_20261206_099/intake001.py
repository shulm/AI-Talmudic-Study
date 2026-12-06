import json, hashlib, pathlib, subprocess, sys, datetime
O=pathlib.Path(r'C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated489_source_intake')
S=pathlib.Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20d_20261206')
J=pathlib.Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/BB_NEXT20_READINESS_20261206_088/NEUTRAL_JOB.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(n,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode();p=O/n
 with p.open('xb') as f:f.write(b)
 return sha(b)
pins=[]; failures=[]
def pin(p,h):
 a=sha(p.read_bytes());pins.append(dict(path=str(p),expected=h,actual=a,pass_check=a==h));assert a==h,str(p)
try:
 pin(S/'FINAL_MANIFEST.json','5fda6c1166375bb9b044ec061c2a6c8a68b14497dbe112b06e2818cfe6fa3e51')
 pin(J,'5d1b5dd8b17b3821bcf27cec264ad81c4c0e02fa28017766b1ede7bbd77c92e3')
 m=read(S/'FINAL_MANIFEST.json');j=read(J)
 for x in j['common_documents']+[j['source'],j['original_source_schema'],j['native_validator']]:pin(pathlib.Path(x['path']),x['sha256'])
 for n,h in m['files'].items():
  assert pathlib.Path(n).name==n
  pin(S/n,h)
 d=read(pathlib.Path(j['source']['path']));coords=j['source_coordinate_manifest']
 assert sha((json.dumps(coords,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode())==j['core_coordinate_manifest_sha256']
 for c in coords:
  i,n=c['source_index'];t=d['text'][i][n]
  assert sha(t.encode())==c['text_sha256']
  assert c['id']=='seg_'+sha(f'Bava Batra|Wikisource Talmud Bavli|{i}|{n}'.encode())[:20]
  assert c['ref']==f'Bava Batra {i//2+1}{"a" if i%2==0 else "b"}:{n+1}'
 assert [c['ref'] for c in coords]==j['core_refs']==m['core_refs']
 result=subprocess.run([sys.executable,'-B','-X','utf8',str(S/'verify_only.py')],capture_output=True,text=True,encoding='utf-8')
 write('native_rerun.json',dict(command=result.args,exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr))
 assert result.returncode==0
 v=json.loads(result.stdout);assert v['all_pass']
 a=read(S/'initial_reading.json');b=read(S/'final_active_standalone.json');delta=read(S/'additive_errata.json')
 for p in [a,b,delta]:
  assert p['source_sha256']==j['source']['sha256']
  assert p['schema_sha256']==j['common_documents'][1]['sha256']
  assert p['protocol_sha256']==j['common_documents'][0]['sha256']
 rationale=[];uncertain=[]
 for label,p in [('initial',a),('additive',delta),('final',b)]:
  for c in p['coverage']:
   if not c['record_ids']:
    assert c['rationale'].strip();rationale.append(dict(stage=label,**c))
  uncertain.extend(dict(stage=label,id=r['id'],uncertainty=r['uncertainty']) for r in p['records'] if r['uncertainty'])
 write('attributed_preservation.json',dict(attribution='Frozen independent reader; not intake semantic judgments or authenticated telemetry',initial_freeze=read(S/'initial_freeze.json'),self_audit_events=read(S/'self_audit_events.json'),source_scope=read(S/'source_scope.json'),reader_final_validation=read(S/'final_validation.json'),reader_initial_validation=read(S/'initial_native_validation.json'),reader_limitations=m['limitations'],reader_chronology=m['exposure_chronology'],uncertainties=uncertain,zero_record_rationales=rationale,initial_tails=a['open_tails'],final_tails=b['open_tails'],revision_lineage=[dict(id=r['id'],supersedes=r['supersedes']) for r in delta['records'] if r.get('supersedes')]))
 write('hash_ref_coordinates.json',dict(job_id=j['job_id'],source_sha256=j['source']['sha256'],frozen_manifest_sha256=sha((S/'FINAL_MANIFEST.json').read_bytes()),neutral_sha256=sha(J.read_bytes()),coordinate_manifest_sha256=j['core_coordinate_manifest_sha256'],core_occurrences=coords,core_cells=160,unique_topic_count=None,new_credit=0))
 report=dict(status='TECHNICAL_INTAKE_PASS',pins=pins,coordinates_verified=20,native_result=v,zero_rationale_presence_checks=len(rationale),preserved_uncertainty_entries=len(uncertain),semantic_review=False,credit=0,admission=False,eligibility_change=False,limitations=['No new semantic reading; rationale presence is not substantive scholarly verification.','Reader timing and isolation statements are declarations, not authenticated telemetry.','No producer/comparison/history/authority or sibling review files inspected; references in common instructions were not followed.','Initial and additive source-reader judgments are preserved as attributed judgments; mechanical pass does not certify omissions or scholarly correctness.','Source corpora and all original artifact bytes remain unmodified.'])
except Exception as e:
 failures.append(dict(type=type(e).__name__,message=str(e)));report=dict(status='TECHNICAL_INTAKE_FAILURE',pins=pins,failures=failures)
write('attempt001.json',dict(failures=failures,corrections=[],originals_modified=False))
write('report.json',report)
write('MANIFEST.json',dict(artifact_kind='DELEGATED489_SOURCE_ONLY_TECHNICAL_INTAKE',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p.read_bytes()) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},credit=0,semantic_reading=False))
print(json.dumps(dict(status=report['status'],failures=failures,output=str(O))))
