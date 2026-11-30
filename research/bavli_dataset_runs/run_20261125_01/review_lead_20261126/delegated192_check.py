import pathlib,json,hashlib,datetime
R=pathlib.Path(__file__).parent
read=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
checks=[]
def ck(n,v):
 checks.append({'check':n,'pass':bool(v)})
def manifest(p):
 for f,h in read(p)['files'].items(): ck(str(p.parent/f),sha(p.parent/f)==h)
pins={'delegated184/hash_manifest.json':'dc6f32e4f66b961c6be2c3ef5f6021408a5c8844c0ad400dbd0f2b1ba7b687c9','delegated184/verdict.json':'36de420707977b1cef6b554df505ff2008c9529c332e9e7d7bb849ed222b2177','delegated184/addendum_manifest.json':'0987df927e446e3b15ab14e51fbbaaabaf32c18d9056873a943781493b49ac15','delegated189/hashmanifest.json':'3e515115beccb078a9a0bd523c00a610dc2e4c992dc2db43fb29cb32637ce03b','delegated189/verdict.json':'6832ff146690445d00d257ffe9da13f7c98e20f033e576edfc6876f796ea331a'}
for f,h in pins.items():ck(f+' pin',sha(R/f)==h)
for f in ['delegated184/hash_manifest.json','delegated184/addendum_manifest.json','delegated189/hashmanifest.json']:manifest(R/f)
for f,h in read(R/'delegated189/hashmanifest.json')['delegated172_unchanged'].items():ck('172 preserved '+f,sha(R/'delegated172'/f)==h)
for c in read(R/'delegated184/presemantic_validation.json')['checks']:
 if 'path' in c and 'sha256' in c:ck('184 input '+c['path'],sha(c['path'])==c['sha256'])
texts={}
for tract in ['Horayot','Sanhedrin']:
 p=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nezikin')/tract/'Hebrew/Wikisource Talmud Bavli.json'
 v=read(R/('delegated184/verdict.json' if tract=='Horayot' else 'delegated189/evidence.json'))
 ck(tract+' source hash',sha(p)==v['source_sha256'])
 source=read(p)
 texts.update({f'{tract} {i//2+1}{"a" if i%2==0 else "b"}:{n+1}':t for i,page in enumerate(source['text']) for n,t in enumerate(page)})
 texts.update({'seg_'+hashlib.sha256('|'.join([tract,source['versionTitle'],str(i),str(n)]).encode()).hexdigest()[:20]:t for i,page in enumerate(source['text']) for n,t in enumerate(page)})
def quotes(x,label):
 if isinstance(x,list):
  for y in x:quotes(y,label)
 if isinstance(x,dict):
  if all(k in x for k in ['start_char','end_char','quote']):
   ref=x.get('ref',x.get('segment_id'));ck(label+' exact span '+str(ref),ref in texts and texts[ref][x['start_char']:x['end_char']]==x['quote'])
  for y in x.values():
   if isinstance(y,(dict,list)):quotes(y,label)
for f in ['delegated184/comparison_inputs.json','delegated184/per_ref_comparison.json','delegated184/discrepancies.json','delegated184/context_evidence.json','delegated179/reading.json','delegated189/evidence.json']:quotes(read(R/f),f)
reader=read(R/'delegated179/reading.json');ri={r['id']:r for r in reader['records']}
v=read(R/'delegated184/verdict.json');ck('179 frozen reading',sha(R/'delegated179/reading.json')==v['source_reading_sha256'])
B=read(R/'delegated184/comparison_inputs.json');ready=read(R/'delegated184/readiness.json');reviews=read(R/'delegated184/per_ref_comparison.json')['reviews']
ck('20 distinct same comparison cores',len(B)==20 and len({x['ref'] for x in B})==20 and {x['ref'] for x in B}==set(ready['core_refs'])=={x['ref'] for x in reviews})
ck('10 plan plus 10 targeted disjoint',len(ready['original_plan_refs'])==len(ready['targeted_only_refs'])==10 and not(set(ready['original_plan_refs'])&set(ready['targeted_only_refs'])) and set(ready['core_refs'])==set(ready['original_plan_refs']+ready['targeted_only_refs']))
ck('160 compared layer cells',sum(len(x['layers']) for x in reviews)==160)
hp=pathlib.Path('F:/Sefaria_QA/horayot_preparation_20261130');snap=read(hp/'candidate_epoch3.json');ck('Horayot exact snapshot',sha(hp/'candidate_epoch3.json')==v['snapshot_sha256']);pi={r['id']:r for r in snap['records']}
for x in B:
 ck(x['ref']+' source full text',x['text']==texts[x['ref']])
 for r in x['reader']:ck('179 binding '+r['id'],ri.get(r['id'])==r)
 for r in x['producer']:ck('184 producer binding '+r['id'],pi.get(r['id'])==r)
findings=read(R/'delegated184/discrepancies.json')['findings'];ck('14 retained producer rows',len([f for f in findings if f['kind']=='producer_error'])==14)
add=read(R/'delegated184/reader_contract_addendum.json');ck('pinned runner',sha(add['runner_path'])==add['runner_sha256']);ck('runner predicate',add['exact_runner_rule'] in pathlib.Path(add['runner_path']).read_text(encoding='utf-8'));edge=ri['h179.18.e'];ck('continuation defect verified',edge['content']['relation']=='continuation' and all(ri[edge['content'][k]]['layer']=='claims' for k in ['source_id','target_id']))
sv=read(R/'delegated189/verdict.json');pub=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L02/sanhedrin172_repair_20261130');manifest(pub/'MANIFEST.json');ck('189 published manifest',sha(pub/'MANIFEST.json')==read(R/'delegated189/validation.json')['published_manifest_sha256'])
sp=pub/'snapshots'/(sv['snapshot_sha256']+'.json');ck('exact189 successor',sha(sp)==sv['snapshot_sha256']);smap={r['id']:r for r in read(sp)['records']}
for f in read(R/'delegated189/evidence.json')['findings']:
 for rid in f['records']:ck('189 record binding '+rid,rid in smap);quotes(smap[rid],rid)
ck('189 only P1-P3',set(f['id'] for f in sv['findings'])=={'P1','P2','P3'})
result={'artifact_kind':'completed_review_technical_intake','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':checks,'pins':pins,'method':'Own read-only hashes, exact source slices, record bindings, scope and reader predicate checks. Existing 184 nine-proposal replay and 189 five-proposal replay/export/semantic judgments are delegated evidence, not repeated by this intake. No mutation-capable submitted scripts executed. No remote publication chronology verification.','horayot':{'verdict':v,'producer_findings':findings,'reader_contract_correction':add,'scope':ready['core_refs'],'original_plan_refs':ready['original_plan_refs'],'targeted_only_refs':ready['targeted_only_refs']},'sanhedrin':sv,'correction_to_183':'Withdraw blanket runner-compatible typed-graph PASS for h179.18.e only: claim-to-claim continuation violates pinned structure-to-structure predicate. Preserve original179/183 and their exact source quotes and source-reading credit.','credits':{'source_before':2505,'source_delta':0,'source_after':2505,'comparison_before':1337,'horayot_delta':20 if all(c['pass'] for c in checks) else 0,'sanhedrin_delta':0,'comparison_after':1357 if all(c['pass'] for c in checks) else 1337},'full_admission':False,'eligibility_change':False,'human_certification':False,'initial_inspection_failures':['Two console-only inspection commands failed with UnicodeEncodeError/cp1252; no artifact or source was changed; subsequent inspections used explicit UTF-8 and escaped console output.']}
result['initial_failure_preserved']={'path':'delegated192_INITIAL_FAILURE.json','sha256':sha(R/'delegated192_INITIAL_FAILURE.json'),'cause':'Initial helper omitted deterministic native segment-ID aliases; corrected helper reproduces pinned runner ID formula from source versionTitle and coordinates. No source discrepancy was established by that failed ID lookup.','original_helper_sha256':sha(R/'delegated192_initial_check.py')}
out=R/('COMPLETED_REVIEW_INTAKE_192.json' if result['status']=='PASS' else 'delegated192_SECOND_FAILURE.json')
with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':result['status'],'checks':len(checks),'failed':[c for c in checks if not c['pass']],'output':str(out),'sha256':sha(out)}))
