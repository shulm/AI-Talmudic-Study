from pathlib import Path
import json,hashlib,runpy,copy,re
O=Path(__file__).resolve().parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/readiness_next20_20261203_01');S=B/'source_reader';H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
mp=S/'FREEZE_MANIFEST_7ee903640454a8be36bfc8e5681872998d40cdcc5b93212e726c6e42ec9c8dfd.json';pin(mp,'7ee903640454a8be36bfc8e5681872998d40cdcc5b93212e726c6e42ec9c8dfd');m=rd(mp)
for x in m['files']:pin(x['path'],x['sha256'])
reading=rd(S/'SOURCE_ONLY_READING.json');ex=rd(S/'EXPOSURE_AND_INPUTS.json');account=rd(S/'SOURCE_ACCOUNTING.json');deps=rd(S/'DEPENDENCY_INDEX.json');start=rd(S/'ACTUAL_START.json')
for p,h in ex['inputs'].items():pin(p,h)
j=rd(B/'NEUTRAL_JOB.json');src=rd(account['source']['path']);ss={};byref={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+H(f'Bekhorot|{src["versionTitle"]}|{i}|{k}'.encode())[:20];ref=f'Bekhorot {i//2+1}'+('a' if i%2==0 else 'b')+f':{k+1}';ss[sid]={'id':sid,'ref':ref,'text':t,'source_index':[i,k]};byref[ref]=ss[sid]
mapping=[]
for c in account['core']+account['context_annotated']:
 s=byref[c['ref']];assert H(s['text'].encode())==c['text_sha256']
 if c['segment_id'].startswith('ctx_'):mapping.append({'local_id':c['segment_id'],'canonical_id':s['id'],'ref':c['ref'],'text_sha256':c['text_sha256']});ss[c['segment_id']]={**s,'id':c['segment_id']}
 else:assert c['segment_id']==s['id']
r=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1/runner.py');pin(r,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(r),run_name='source434');state=ns['validate_apply'](ns['empty'](),reading,ss,reading);assert len(reading['coverage'])==160;core={c['segment_id'] for c in j['core_segments']};assert {(c['segment_id'],c['layer']) for c in reading['coverage']}=={(s,l) for s in core for l in j['required_layers']};idx={r['id']:r for r in reading['records']};quotes=0
for r in reading['records']:
 for e in r['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];quotes+=1
for c in reading['coverage']:
 assert c['rationale'] and c['extraction_state']=='completed'
 if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in reading['records'] if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
result={'status':'PASS_FROZEN_SOURCE_STAGE_ONLY','source_reading_sha256':pins[str(S/'SOURCE_ONLY_READING.json')],'records':len(idx),'core_records':sum(any(e['segment_id'] in core for e in r['evidence']) for r in idx.values()),'cells':160,'zero_cells':sum(not c['record_ids'] for c in reading['coverage']),'quotes':quotes,'local_context_exact_coordinate_mapping':mapping,'core_refs':[c['ref'] for c in j['core_segments']],'exposure_attributed':ex,'actual_start_attributed':start,'accounting':account,'dependency_index':deps,'native_scope':'Own isolated validate_apply with independently source-bound local context aliases; no canonical job inspected.','limits':['Existing NONBLIND technical auditor; no fresh reader or blind agreement claim.','No producer/comparator/mixed resume packet inspected before this source-stage freeze.','Reader authorization and nonexposure are reported declarations, not full telemetry; neutraljob authorization false preserved.','Local context aliases are source-bound identifiers, not canonical ownership authority. Source-credit20 field is producer-independent reader accounting claim, not award.'],'source_credit_awarded':0,'comparison_credit':0}
for n,x in [('SOURCE_CHECKS.json',result),('SOURCE_INPUT_HASHES.json',pins)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
files={p.name:H(p.read_bytes()) for p in O.iterdir() if p.is_file()}
with (O/'SOURCE_STAGE_MANIFEST.json').open('x') as f:json.dump(files,f,indent=2);f.write('\n')
print(result['status'],len(idx),quotes,H((O/'SOURCE_STAGE_MANIFEST.json').read_bytes()))
