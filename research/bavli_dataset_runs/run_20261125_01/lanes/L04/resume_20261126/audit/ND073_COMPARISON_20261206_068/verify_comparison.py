"""Read-only comparison verifier. --native additionally reruns both original native checks.
No files are written; -B suppresses import caches. Output is JSON to stdout.
"""
from pathlib import Path
import json,hashlib,sys,subprocess,datetime,collections
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def run(native=False):
 receipts=read(O/'INPUT_RECEIPTS.json')['paths_sha256'];before={p:sha(Path(p)) for p in receipts};need(before==receipts,'input bytes changed')
 if (O/'FINAL_MANIFEST.json').exists():
  for n,h in read(O/'FINAL_MANIFEST.json')['files'].items():need(sha(O/n)==h,'comparison file changed: '+n)
 jp=next(Path(x) for x in receipts if x.endswith('NEUTRAL_JOB.json'));j=read(jp);src=read(Path(j['source']['path']));coords={x['id']:x for x in j['source_coordinate_manifest']};texts={sid:src['text'][x['source_index'][0]][x['source_index'][1]] for sid,x in coords.items()}
 W=next(Path(x).parent for x in receipts if x.endswith('FREEZE_073.json'));R=next(Path(x).parent for x in receipts if x.endswith('FINAL_MANIFEST.json'))
 p=read(W/'proposal_073.json');r=read(R/'FINAL_GRAPH.json');pr={x['id']:x for x in p['records']};rr={x['id']:x for x in r['records'] if x['release_state']=='valid'}
 cells=read(O/'ALL_160_CELLS.json')['cells'];layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation'];need(len(cells)==160,'160 cells');need({(x['segment_id'],x['layer']) for x in cells}=={(s,l) for s in coords for l in layers},'exact cells')
 need(len({x['source_based_adjudication'] for x in cells})==160,'duplicate templated judgments')
 for c in cells:
  sid=c['segment_id'];need(c['source_text']==texts[sid],'source text');need(hashlib.sha256(texts[sid].encode()).hexdigest()==c['source_text_sha256'],'source hash');need(c['ref']==coords[sid]['ref'],'ref')
  for label,g,ids in [('producer',p,pr),('reader',r,rr)]:
   cv=next(x for x in g['coverage'] if (x['segment_id'],x['layer'])==(sid,c['layer']));need(c[label+'_coverage']==cv,'coverage identity');need(c[label+'_records']==[ids[z] for z in cv['record_ids']],'record identity')
 for label,ids in [('producer',pr),('reader',rr)]:
  for row in ids.values():
   need(all(z in ids for z in row['links']),'core dependency '+row['id'])
   for ev in row['evidence']:need(texts[ev['segment_id']][ev['start_char']:ev['end_char']]==ev['quote'],'exact evidence '+row['id'])
   co=row['content']
   if row['layer']=='attributions':need(co['scope'] in ids and co['scope'] in row['links'],'attribution scope');need(ids[co['scope']]['layer'] in ['utterances','claims','questions','positions'],'scope type')
   if row['layer']=='positions':need(ids[co['claim_id']]['layer']=='claims' and co['claim_id'] in row['links'],'claim FK');need(co['question_id'] is None or ids[co['question_id']]['layer']=='questions','question FK')
   if row['layer']=='edges':need(all(co[k] in ids and co[k] in row['links'] for k in ['source_id','target_id']),'edge FK')
 m=read(O/'BIDIRECTIONAL_CORE_CLAIM_MAP.json');f=m['producer_to_reader'];b=m['reader_to_producer']
 need(len(f)==50 and {x['producer_id'] for x in f}=={k for k,v in pr.items() if v['layer']=='claims'},'all producer claims')
 need(len(b)==64 and {x['reader_id'] for x in b}=={k for k,v in rr.items() if v['layer']=='claims'},'all reader claims')
 for x in f:
  need(x['producer_record']==pr[x['producer_id']],'producer mapping identity');need(x['reader_records']==[rr[k] for k in x['reader_ids']],'reader mapping identity')
 for x in b:
  need(x['reader_record']==rr[x['reader_id']],'reverse identity');need(x['producer_records']==[pr[k] for k in x['producer_ids']],'reverse targets')
 findings=read(O/'FINDINGS.json')['findings'];need({x['id'] for x in findings}=={'F%02d'%i for i in range(1,10)},'findings')
 for x in findings:
  for row in x['records']:need(row==pr.get(row['id'],rr.get(row['id'])),'finding original record')
 s=read(O/'SUMMARY.json');need(not any(s[k] for k in ['admission','canonical_writes','ml_eligible','choice_QA_eligible','human_certification']),'limits');need(s['ND121_limits_preserved'],'ND121')
 native_results={}
 if native:
  for label,cmd in [('producer',[sys.executable,'-B','-X','utf8',str(W/'verify_073.py'),'--verify-only']),('reader',[sys.executable,'-B','-X','utf8',str(R/'verify_review.py')])]:
   proc=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8');need(proc.returncode==0,label+' native failed '+proc.stderr+proc.stdout);native_results[label]=json.loads(proc.stdout)
 after={p:sha(Path(p)) for p in receipts};need(after==before,'inputs changed during verification')
 return dict(status='PASS',verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),input_file_hashes=len(receipts),exact_source_evidence=True,current_typed_dependencies=True,all160_cells_and_unique_manual_notes=True,producer_claim_map=50,reader_claim_map=64,input_bytes_unchanged=True,full_native_rerun_in_this_invocation=native,native_results=native_results,prior_native_checks='See NATIVE_VALIDATION_RECEIPT.json: full74+candidate and readerinitial+additive passed in this comparison session.',limitations='Mechanical integrity only; no automated scholarly agreement, admission, credit or eligibility.')
if __name__=='__main__':
 try:
  need(all(x in ['--verify-only','--native'] for x in sys.argv[1:]),'arguments')
  print(json.dumps(run('--native' in sys.argv),ensure_ascii=False,indent=2))
 except Exception as e:
  print(json.dumps(dict(status='FAIL',exception_type=type(e).__name__,message=str(e)),ensure_ascii=False));sys.exit(1)
