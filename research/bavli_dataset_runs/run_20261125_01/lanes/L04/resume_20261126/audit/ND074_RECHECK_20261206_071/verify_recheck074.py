"""Independent bounded074 integrity check; no writes. --native runs full74+073+074 original native verifier too."""
from pathlib import Path
import sys,json,hashlib,importlib.util,subprocess,datetime
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;C=O.parent
W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/nedarim/detached_20261203_073')
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20b_20261203')
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim')
ROOT=next(x for x in W.parents if (x/'research/bavli_production_v1/runner.py').exists())
LAYERS=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pininputs():
 files=read(C/'INPUT_RECEIPTS.json')['paths_sha256'].copy()
 for folder,manifest,expected in [(C,'FINAL_MANIFEST.json','a4d33bcb1bf9b2d07f0732a06a612bff07df9f5875a5c95432af7d389b2827a9'),(W,'FREEZE_074.json','e59c4b23171b6503ecf8340cdc6a34890c3ec28670745ded403edd3dfcbb27ca')]:
  need(sha(folder/manifest)==expected,'freeze pin '+manifest);files[str(folder/manifest)]=expected
  for n,h in read(folder/manifest)['files'].items():files[str(folder/n)]=h
 for p,h in files.items():need(sha(Path(p))==h,'input byte hash '+p)
 return files
def deps(row):
 c=row['content'];ds=list(row['links'])
 if row['layer']=='attributions':ds.append(c['scope'])
 if row['layer']=='positions':ds.extend([c['claim_id']]+([c['question_id']] if c['question_id'] else []))
 if row['layer']=='edges':ds.extend([c['source_id'],c['target_id']])
 return ds
def statecheck():
 files=pininputs();spec=importlib.util.spec_from_file_location('native074independent',ROOT/'research/bavli_production_v1/runner.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
 j,ss=n.load(JOB);basehash='b6957f499debcf2b7cab2ed75f47e7881217a0b19fd5f89a9037ad885733a7a1';base=read(JOB/'snapshots'/(basehash+'.json'));need(len(base['proposals'])==74,'base74');need(read(JOB/'CURRENT.json')['snapshot_sha256']==basehash,'canonical unchanged')
 p73=read(W/'proposal_073.json');p74=read(W/'proposal_074.json');parent=n.validate_apply(base,p73,ss,j);parent['proposals']=base['proposals']+[sha(W/'proposal_073.json')];need(hashlib.sha256(n.encoded(parent)).hexdigest()=='c75b1c8f7af619b01081640fa85597404879c39342087c732688623185b4bfce','parent hash')
 cur=n.validate_apply(parent,p74,ss,j);cur['proposals']=parent['proposals']+[sha(W/'proposal_074.json')];need(hashlib.sha256(n.encoded(cur)).hexdigest()=='7dcdaf06ec41f73bd06b6fea9c9e742057b5573d9e28839bc6ddddf7e765154b','candidate hash')
 prior={x['id']:x for x in parent['records']};allrows={x['id']:x for x in cur['records']};active={k:v for k,v in allrows.items() if v['release_state']=='valid'}
 oldpositions=['nd.r073.'+k+'.p' for k in ['case','released','meir','ishrelease']]
 need(len(p74['records'])==9,'9 records');need(len(p74['coverage'])==24,'24 changed cells');need({x.get('supersedes') for x in p74['records'] if x.get('supersedes')}==set(oldpositions),'4 supersessions')
 for rid,row in prior.items():need(allrows[rid]==(dict(row,release_state='superseded') if rid in oldpositions else row),'unchanged old record '+rid)
 for row in active.values():
  need(all(d in active for d in deps(row)),'active typed dependency '+row['id']);c=row['content']
  for e in row['evidence']:need(ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'],'quote '+row['id'])
  if row['layer']=='attributions':need(active[c['scope']]['layer'] in ['utterances','claims'],'attribution FK type')
  if row['layer']=='positions':need(active[c['claim_id']]['layer']=='claims','claim FK');need(c['question_id'] is None or active[c['question_id']]['layer']=='questions','question FK')
 cells={(c['segment_id'],c['layer']):c for c in cur['coverage']};pcells={(c['segment_id'],c['layer']):c for c in parent['coverage']}
 coords=read(C/'SOURCE_AND_CONTEXT.json')['core_coordinates'];core={x['id'] for x in coords}
 actual=[]
 for sid in core:
  for layer in LAYERS:
   cell=cells[sid,layer];expected={x['id'] for x in active.values() if x['layer']==layer and any(e['segment_id']==sid for e in x['evidence'])}
   need(set(cell['record_ids'])==expected,'exact reverse coverage');need(cell['extraction_state']=='completed' and bool(cell['rationale']),'completed cell');need(all(x in active for x in cell['record_ids']),'no superseded dependency');actual.append(cell)
   if layer=='structure':
    ints=sorted((e['start_char'],e['end_char']) for rid in cell['record_ids'] if active[rid]['content']['primary'] for e in active[rid]['evidence'] if e['segment_id']==sid);pos=0
    for lo,hi in ints:need(lo==pos and hi>lo,'primary partition');pos=hi
    need(pos==len(ss[sid]['text']),'complete partition')
 changed={(x['segment_id'],x['layer']) for x in p74['coverage']}
 need(len(changed)==24 and {x['layer'] for x in p74['coverage']}==set(LAYERS),'all8 at3 refs')
 for key,value in pcells.items():
  if key not in changed:need(cells[key]==value,'other coverage unchanged')
 need(cur['open_tails']==parent['open_tails']==[],'tails')
 exact=[('case','רבי עקיבא','ר"ע','nd.r074.case.ruling.c','ובא לפני ר"ע וחייבו ליתן לה כתובתה'),('released','רבי עקיבא','רבי עקיבא','nd.r073.released.c','והתירה רבי עקיבא'),('meir','רבי מאיר','ר"מ','nd.r073.meir.c','מעשה היה והתירו ר"מ בכל הבצלים'),('ishrelease','רבי ישמעאל',"ר' ישמעאל",'nd.r073.ishrelease.c',"והתירה ר' ישמעאל")]
 for key,holder,surface,cid,quote in exact:
  a=active['nd.r074.'+key+'.holder.a'];p=active['nd.r074.'+key+'.p'];need(a['content']==dict(surface=surface,role='position_holder',candidates=[holder],scope=cid,transmission_chain=[]),'exact holder');need(p['content']['claim_id']==cid and p['content']['holder_candidates']==[holder],'position holder');need(a['evidence']==p['evidence'] and a['evidence'][0]['quote']==quote,'narrow evidence');need(a['links']==[cid] and p['links']==[cid],'narrow links')
  need(active['nd.r073.'+key+'.u']==prior['nd.r073.'+key+'.u'],'narrator utterance');need(active['nd.r073.'+key+'.a']==prior['nd.r073.'+key+'.a'],'narrator attribution');need(active['nd.r073.'+key+'.a']['content']['role']=='anonymous','anonymous narrator retained')
 narrow=active['nd.r074.case.ruling.c'];need(narrow['content']['proposition']=='Rabbi Akiva requires the man to give his wife her ketubah.','narrow claim');need(narrow['links']==['nd.r073.case.u','nd.r073.case.c'],'original composite linked');need(narrow['evidence'][0]['quote']==exact[0][-1],'not broad initial narration');need(active['nd.r073.case.c']==prior['nd.r073.case.c'],'composite intact')
 original={x['id']:x for x in read(C/'FINDINGS.json')['findings']};dis={x['id']:x for x in read(W/'DISPOSITIONS_074.json')['dispositions']}
 for key in original:
  for f in ['status','title','judgment','proposed_disposition']:need(original[key][f]==dis[key][f],'original finding retained '+key)
 need(all(not x['ml_eligible'] for x in cur['records']),'ML restriction');need(len([x for x in active.values() if x['layer']=='claims' and any(e['segment_id'] in core for e in x['evidence'])])==51,'current core claims')
 report=n.report(cur,ss);need(set(report['completed_by_layer'].values())=={1145},'unchanged core completion');need(set(report['next_unprocessed_by_layer'].values())=={'Nedarim 66b:2'},'next')
 need(pininputs()==files,'readonly input pins')
 return dict(status='PASS_BOUNDED074_MECHANICAL_CHECK',input_hashes=len(files),candidate_sha256='7dcdaf06ec41f73bd06b6fea9c9e742057b5573d9e28839bc6ddddf7e765154b',all160cells=True,changed_cells=24,new_records=9,superseded_positions=4,narrow_Akiva_claim=True,narrator_preserved=True,all_active_typed_dependencies=True,all_active_exact_quotes=True,partition_and_tails=True,original073_comparison_and_reader_unchanged=True,F02_F09_preserved=True),dict(files=files,active=active,cells=actual,coords=coords,source_segments=ss,changed=changed,parent=parent,current=cur)
def run(native=False):
 result,data=statecheck()
 if (O/'FINAL_MANIFEST.json').exists():
  for file,h in read(O/'FINAL_MANIFEST.json')['files'].items():need(sha(O/file)==h,'recheck frozen file '+file)
 if (O/'ALL160_CURRENT_CELLS.json').exists():
  artifact=read(O/'ALL160_CURRENT_CELLS.json')['cells'];need(len(artifact)==160,'artifact160')
  current={(x['segment_id'],x['layer']):x for x in data['cells']}
  for c in artifact:need(c['current_coverage']==current[c['segment_id'],c['layer']],'artifact cell');need(c['current_records']==[data['active'][z] for z in c['current_coverage']['record_ids']],'artifact records')
 if native:
  cp=subprocess.run([sys.executable,'-B','-X','utf8',str(W/'verify_074.py'),'--verify-only'],capture_output=True,text=True,encoding='utf-8');need(cp.returncode==0,cp.stdout+cp.stderr);result['native_full74_plus073plus074']=json.loads(cp.stdout)
 need(pininputs()==data['files'],'input bytes unchanged at end');result['native_rerun_this_invocation']=native;result['verified_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();result['no_admission_or_credit']=True
 return result
if __name__=='__main__':
 try:
  need(all(x in ['--verify-only','--native'] for x in sys.argv[1:]),'args');print(json.dumps(run('--native' in sys.argv),ensure_ascii=False,indent=2))
 except Exception as e:print(json.dumps(dict(status='FAIL',type=type(e).__name__,message=str(e)),ensure_ascii=False));sys.exit(1)
