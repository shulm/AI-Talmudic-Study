import json, hashlib, pathlib, datetime
R=pathlib.Path(__file__).parent.parent
def read(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
checks=[]
def ck(name,ok):
 checks.append({'check':name,'pass':bool(ok)})
def pin(p,h): ck('sha256 '+str(p),sha(p)==h)
for d,h in [('172','4850874e57e94f25b1b6de08c1cc7a376917a9b9cd522eb10284f4a5dfc1ce03'),('174','ecff7638adaf6703ef1865359751376da4f5f197775b778a8ba1266b0ccea82d'),('180','00042a5f45e00a2c5078ac16bd9490ca3fa3173c0330f5880e8ac3354c283fbb')]:
 p=R/('delegated'+d); pin(p/'hashes.json',h); fs=read(p/'hashes.json')['files']; fs=[{'path':k,'sha256':v} for k,v in fs.items()] if isinstance(fs,dict) else fs
 for f in fs:
  pin(p/f['path'],f['sha256'])
  if 'bytes' in f: ck('size '+d+'/'+f['path'],(p/f['path']).stat().st_size==f['bytes'])
for f in read(R/'delegated174/validation.json')['checks']: pin(f['path'],f['sha256'])
A=read(R/'delegated180/adjudication.json')
for p,h in A['original_artifact_hashes'].items(): pin(p,h)
texts={}; ids={}
for tract,job in [('Sanhedrin','bavli_sanhedrin_targeted167.json'),('Tamid','bavli_tamid_census162.json')]:
 j=read(R/'jobs'/job)
 for p in [j['source'],j['original_source_schema'],j['frozen_plan']]+j['common_documents']: pin(p['path'],p['sha256'])
 s=read(j['source']['path'])
 for i,page in enumerate(s['text']):
  for k,t in enumerate(page):
   ref=f'{tract} {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'; texts[ref]=t
   ids['seg_'+hashlib.sha256('|'.join([tract,s['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]]=ref
def walk(o,label):
 if isinstance(o,dict):
  if {'quote','start_char','end_char'}<=o.keys():
   ref=o.get('ref',o.get('segment_id')); ref=ids.get(ref,ref)
   ck('source span '+label+' '+str(ref),ref in texts and texts[ref][o['start_char']:o['end_char']]==o['quote'])
   if 'quote_sha256' in o: ck('quote digest '+label,hashlib.sha256(o['quote'].encode()).hexdigest()==o['quote_sha256'])
  for k,v in o.items(): walk(v,label+'/'+k)
 elif isinstance(o,list):
  for n,v in enumerate(o): walk(v,label+'/'+str(n))
for d,files in [('172',['comparison.json','evidence.json']),('174',['comparison.json','evidence.json']),('180',['adjudication.json'])]:
 for f in files: walk(read(R/('delegated'+d)/f),d+'/'+f)
P=pathlib.Path('F:/Sefaria_QA/sanhedrin_20261130_20'); target='a36e77f13437f5c466f508bf0c46bcbfff36ad06345d94a2c1e90c493e6f97a8'
pin(P/'full_chain_packet/snapshots'/f'{target}.json',target)
for p,h in read(P/'packet_manifest.json').items(): pin(P/'full_chain_packet'/p,h)
comp=read(R/'delegated172/comparison.json'); ck('172 designated snapshot',comp['producer_snapshot_sha256']==target)
pin(R/'delegated167/reading.json',comp['reader_sha256'])
for f,k in [('authorization.json','authorization_sha256'),('compatibility_receipt.json','compatibility_sha256'),('proposal.json','proposal_sha256')]: pin(P/'frozen'/f,comp[k])
for f,h in read(P/'frozen/preparation_receipt.json')['artifact_sha256'].items(): pin(P/'frozen'/f,h)
code_root=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research')
pin(code_root/'bavli_production_v1/runner.py',read(P/'frozen/compatibility_receipt.json')['runner_sha256'])
pin(code_root/'bavli_integration_release_v2/admission.py',read(P/'frozen/authorization.json')['gateway_code_sha256'])
tam=read('F:/Sefaria_QA/tamid152_correction_20261129/FINAL_SNAPSHOT.json'); reader=read(R/'delegated162/reading.json')
for key,records in [('producer_active_records',tam['records']),('reader_records_relevant_to_initial_error',reader['records'])]:
 lookup={r['id']:r for r in records}
 for n,x in enumerate(A[key]):
  rec=x['record']; ck('180 exact record '+rec['id'],lookup.get(rec['id'])==rec)
  digest=hashlib.sha256((json.dumps(rec,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
  ck('180 canonical record '+rec['id'],digest==x['canonical_record_sha256'])
old={x['supersedes'] for x in reader['records'] if 'supersedes' in x}; stale=[]
for x in reader['records']:
 if x['id'] in old: continue
 c=x['content']; deps=set(x['links'])|{c[k] for k in ['claim_id','question_id','source_id','target_id'] if c.get(k)}
 if deps&old: stale.append({'id':x['id'],'stale_dependencies':sorted(deps&old)})
ck('reader envelope only 21 stale dependency rows',len(stale)==21)
ck('174 R4 exact stale rows',stale==read(R/'delegated174/validation.json')['reader_active_dependency_check']['details'])
ck('180 original verdict retained',A['original_verdict_preserved']==read(R/'delegated174/verdict.json'))
ck('180 narrow withdrawal',A['target']=='174-P1' and A['final_disposition']=='WITHDRAW_REQUIRED_FIX')
ck('172 160 completed layer cells',len(comp['layer_cells'])==160 and all(x['comparison_performed'] for x in comp['layer_cells']))
C=read(R/'delegated174/comparison.json'); ck('174 70 probability refs',len(C['per_ref_ledger'])==70 and C['scope']['cohort']=='original_probability')
ok=all(x['pass'] for x in checks)
out={'artifact_kind':'root_delegated_technical_comparison_intake','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'agent':'/root/intake_completed182','status':'ACCEPTED_BOUNDED_COMPARISONS_WITH_EXCEPTIONS' if ok else 'CHECK_FAILED_CREDIT_PENDING','technical_checks':checks,'technical_check_count':len(checks),'all_technical_checks_pass':ok,'delegated_semantic_and_replay_assertions':'Semantic full-sugya comparisons and producer replay assertions remain attributed to frozen delegated172/174/180; this intake independently checks bytes, source spans and specified record bindings, not a fresh semantic review or replay.','governing_adjudication':{'artifact':'delegated180/adjudication.json','event':'180-A1','withdrawn_required_fix_only':'174-P1','original174_verdict':'REWORK_TARGETED preserved unchanged','whole_tractate_pass':False,'retained_reader_limitations':['174-R1','174-R2','174-R3','174-R4'],'reader_stale_dependencies':stale,'scope_of_stale_dependencies':'READER ENVELOPE ONLY; not producer corruption','uncertainty':'174-U1 and all172/174 unresolved findings retained; reader/comparator Rav-Pappa-target overinterpretation retained'},'accounting':{'prior_comparisons':1247,'sanhedrin_risk_addition':20 if ok else 0,'tamid_original_probability_addition':70 if ok else 0,'new_total':1337 if ok else 1247,'source_total_unchanged':2485,'new_source_credit':0,'sanhedrin_original_plan_credit':0,'adjudication_new_credit':0},'full_admission':False,'eligibility_change':False,'human_certification':False,'originals_mutated':False,'limitations':['No whole-tractate PASS or completeness claim.','No new independent semantic adjudication, producer replay, Git chronology verification or certification by this intake.','Source and producer snapshot pins checked against available local files.']}
(R/'COMPARISON_INTAKE_182.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'pass':ok,'checks':len(checks),'failures':[c for c in checks if not c['pass']],'sha256':sha(R/'COMPARISON_INTAKE_182.json')}))
