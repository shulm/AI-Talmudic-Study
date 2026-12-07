import json, pathlib, hashlib, datetime, importlib.util
D=pathlib.Path(__file__).parent
rp=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1/runner.py')
spec=importlib.util.spec_from_file_location('common_runner',rp); r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
sourcepath=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json')
source=json.loads(sourcepath.read_text(encoding='utf-8-sig'))
segments={}
for i,page in enumerate(source['text']):
 for j,t in enumerate(page):
  sid='seg_'+r.sha('|'.join(['Megillah',source['versionTitle'],str(i),str(j)]).encode())[:20]
  segments[sid]=dict(id=sid,text=t)
def save(name,obj):
 p=D/name
 with p.open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
 return r.sha(p.read_bytes())
with r.lock(D):
 p=json.loads((D/'FINAL_NATIVE.json').read_text(encoding='utf-8'))
 contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
 failures={}
 for name in ['FIRST_READING.json','FINAL_NATIVE.json']:
  try: r.validate_apply(r.empty(),json.loads((D/name).read_text(encoding='utf-8')),segments,contract)
  except ValueError as ex: failures[name]=str(ex)
  else: raise AssertionError('Expected old native failure not reproduced')
 uncertainties=p['open_tails']
 p['open_tails']=[x['id'] for x in p['records'] if x['layer']=='structure' and x['content']['boundary']!='closed']
 result=r.validate_apply(r.empty(),p,segments,contract)
 h=save('FINAL_NATIVE_V2.json',p)
 receipt=dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),native_validation='PASS',validation_method='runner.validate_apply(runner.empty(), FINAL_NATIVE_V2, segments derived directly from original source, contract from pinned proposal fields)',runner_path=str(rp),runner_sha256=r.sha(rp.read_bytes()),original_failure=failures,correction='open_tails is an index of active open structure IDs, not prose uncertainty. Set it to r_s_11b_11; preserved prose uncertainties here and in unchanged record uncertainty arrays. No semantic record changed.',preserved_semantic_uncertainties=uncertainties,first_reading_sha256=r.sha((D/'FIRST_READING.json').read_bytes()),prior_final_sha256=r.sha((D/'FINAL_NATIVE.json').read_bytes()),corrected_final_sha256=h,records=len(result['records']),coverage_cells=len(result['coverage']),producer_exposure=False,additional_exposure='Parent reported native validation failure only; common runner.py implementation read explicitly authorized by parent.',qualification='AI provisional/unreviewed/ineligible for ML; no canonical write',session_id=None,token_usage=None,cost=None)
 rh=save('NATIVE_REPAIR_RECEIPT.json',receipt)
 print(json.dumps(dict(final_native_v2_sha256=h,receipt_sha256=rh,utc=receipt['actual_utc'],records=len(result['records']),coverage_cells=len(result['coverage']))))
