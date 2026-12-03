import json,hashlib,runpy
from pathlib import Path
O=Path(__file__).resolve().parent;B=Path('F:/Sefaria_QA/readiness_20261203/L03_arakhin_cycle4');S=B/'independent_source_reader';H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
m=rd(S/'FREEZE_MANIFEST.json')
for x in m['files']:pin(x['path'],x['sha256'])
j=rd(B/'capacity_reservation/NEUTRAL_READER_JOB.json');pin(B/'capacity_reservation/NEUTRAL_READER_JOB.json',m['neutral_job_sha256']);pin(j['source_path'],j['source_sha256']);pin(j['source_schema_path'],j['source_schema_sha256']);src=rd(j['source_path']);ss={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+H(f'Arakhin|{src["versionTitle"]}|{i}|{k}'.encode())[:20];ss[sid]={'id':sid,'ref':f'Arakhin {i//2+1}'+('a' if i%2==0 else 'b')+f':{k+1}','text':t,'source_index':[i,k]}
for c in j['core_coordinates']:assert ss[c['id']]['source_index']==c['source_index'] and ss[c['id']]['ref']==c['ref'] and H(ss[c['id']]['text'].encode())==c['text_sha256']
p=rd(S/'independent_proposal.json');notes=rd(S/'source_reading_notes.json');r=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1/runner.py');pin(r,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(r),run_name='source413');contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']};state=ns['validate_apply'](ns['empty'](),p,ss,contract);assert len(p['coverage'])==160;expected={(c['id'],l) for c in j['core_coordinates'] for l in j['required_layers']};assert {(c['segment_id'],c['layer']) for c in p['coverage']}==expected
for c in p['coverage']:
 assert c['rationale'].strip()
 if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in p['records'] if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():assert ss[x['segment_id']]['text'][x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(p);walk(notes);walk(rd(S/'continuation_evidence.json'))
for c in notes['context']:assert H(src['text'][c['source_index'][0]][c['source_index'][1]].encode())==c['text_sha256']
result={'status':'PASS_SOURCE_TECHNICAL_BEFORE_COMPARISON_INSPECTION','core_refs':[c['ref'] for c in j['core_coordinates']],'records':len(p['records']),'cells':len(p['coverage']),'zero_cells':sum(not c['record_ids'] for c in p['coverage']),'quote_instances':quotes,'context_refs':notes['context'],'tails':p['open_tails'],'native_own_isolated_state_validation':True,'access_declaration_attributed':notes['access_declaration'],'neutral_job_pre_authorization_flags_preserved':{'reading_authorized':j['reading_authorized'],'kind':j['kind']},'limits':['Intaker is existing NONBLIND technical auditor, not fresh reader.','Reader nonexposure is declaration, not platform telemetry; neutral job remained preauthorization, actual later authority must be bound separately.','No semantic gold certification or source credit awarded.']}
for name,obj in [('SOURCE_CHECKS.json',result),('SOURCE_INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
print(result['status'],result['records'],result['zero_cells'],quotes)
