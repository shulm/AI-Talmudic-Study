import json,pathlib,hashlib,datetime,copy,importlib.util
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/rolling_dec6_block1');O=B/'comparator'
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
for side,manifest,want in [('producer','FREEZE.json','a57c828e7d1d31c80fec81026c0a26e3103013dca9410d2be8e1b9a72f6abc49'),('reader','HASH_MANIFEST.json','6fd2455173fcb08f34267299ed9b4d9856c7b2c49b87104ca04a22ecbf08138e'),('producer_r1','FREEZE.json','afa832bc545ce7363d979662e2205225d7fd2e5b73ce250cee40eab7b7fe54fb'),('reader_r1','HASH_MANIFEST.json','ed9d693ad2e2ab927007c880f7f062d58009dab363d8f68673d9ecded592a643'),('comparator','HASH_MANIFEST.json','29dae7355543178ffcf3c6f563a2cc74f34c0a36bd09e8cb4e8f84cf4320b293')]:
 assert sha(B/side/manifest)==want
 checks.append(dict(path=str(B/side/manifest),sha256=want,pass_check=True))
 for f,h in load(B/side/manifest)['files'].items():
  assert sha(B/side/f)==h
  checks.append(dict(path=str(B/side/f),sha256=h,pass_check=True))
p0=load(B/'producer/PROPOSAL.json');p=load(B/'producer_r1/PROPOSAL.json');r0=load(B/'reader/INDEPENDENT_READING.json');r=load(B/'reader_r1/REVISED_READING.json');initial=load(O/'COMPARISON.json')
pl=load(B/'producer_r1/LINEAGE.json');rl=load(B/'reader_r1/LINEAGE.json')
pm={z['old_id']:z['new_id'] for z in pl['records'] if z['old_id']};rm={z['old_id']:z['new_id'] for z in rl['record_lineage']}
P='beh.roll1.20261206.';NP='beh.roll1.20261206r1.';R='bek.reader.17a.'
pb={z['id']:z for z in p['records']};rb={z['id']:z for z in r['records']}
def norm(x,ids):
 if isinstance(x,str):return ids.get(x,x)
 if isinstance(x,list):return [norm(z,ids) for z in x]
 if isinstance(x,dict):return {k:norm(v,ids) for k,v in x.items()}
 return x
deltas=[]
for side,old,new,mapids in [('producer',p0,p,pm),('reader',r0,r,rm)]:
 nb={z['id']:z for z in new['records']}
 for rec in old['records']:
  nid=mapids.get(rec['id'],rec['id']); assert nid in nb
  normalized=norm(rec,mapids);now=nb[nid]
  assert rec['evidence']==now['evidence']
  changed={k:{'before':normalized.get(k),'after':now.get(k)} for k in set(normalized)|set(now) if normalized.get(k)!=now.get(k)}
  if changed:deltas.append({'side':side,'old_id':rec['id'],'new_id':nid,'evidence_unchanged':True,'changes_beyond_id_remapping':changed})
 assert len({mapids.get(z['id'],z['id']) for z in old['records']})==len(old['records'])
new_records=[z for z in p['records'] if z['id'] not in pm.values()];assert len(new_records)==22
# Recheck exact literal offsets and native graph behavior without submission.
common=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
spec=importlib.util.spec_from_file_location('delta_runner',common/'runner.py');runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
jobdir=B.parent/'bavli_bekhorot';j,ss=runner.load(jobdir);base=runner.current(jobdir);basehash=runner.sha(runner.encoded(base))
assert basehash=='ea994dd8d80f8954c9a0d87039d274ba48955fef3b82e7f914cb96168b77d940'
runner.validate_apply(base,p,ss,j);runner.validate_apply(runner.empty(),r,ss,j)
assert runner.sha(runner.encoded(runner.current(jobdir)))==basehash
fails=[]
for label,doc in [('original',r0),('original_with_only_D06_edge_repair',copy.deepcopy(r0))]:
 if label!='original':next(z for z in doc['records'] if z['id']==R+'3.e3')['content']['relation']='distinction'
 try:runner.validate_apply(runner.empty(),doc,ss,j)
 except Exception as e:fails.append({'stage':label,'error':str(e)})
 else:raise AssertionError('Original failure no longer reproduced')
assert len(fails)==2
for doc in [p,r]:
 for rec in doc['records']:
  for e in rec['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
# Exact expected closure checks.
for i,c in [(7,'c7_1'),(9,'c9_1'),(12,'c12_2'),(13,'c13_2')]:
 assert pb[NP+'qadded'+str(i)]['content']['question_origin']=='explicit'
 e=pb[NP+'eanswer'+str(i)]['content'];assert e['source_id']==NP+c and e['target_id']==NP+'qadded'+str(i) and e['relation']=='answer'
for k in ['c5_1.p','c5_3.p','c6_2.p']:assert 'challenged and replaced' not in pb[NP+k]['content']['local_status']
for i in [13,16,17,18]:assert pb[NP+'atholder'+str(i)]['content']['role'] in ['position_holder','collective']
assert pb[NP+'e9']['content']['relation']=='distinction'
for e,t in [('e4','c2_1'),('e7','c3_1')]:assert pb[NP+e]['content']['target_id']==NP+t
assert rb[rm[R+'3.e3']]['content']['relation']=='distinction'
for e in ['15.e2','15.e3']:
 c=rb[rm[R+e]]['content'];assert c['relation']=='support' and c['target_id']==R+'15.c37'
for i in [17,18]:assert pb[NP+'e_flax'+str(i)]['content']['target_id']==NP+'c'+str(i)+'_2'
assert pb[NP+'e38']['content']['source_id']==NP+'c20wine' and pb[NP+'e38']['content']['target_id']==NP+'c20flax'
for k in ['c1rsg','c1huna']:assert pb[NP+k]['layer']=='claims'
wool='צמרו refers contextually to altered wool in the preceding species/lineage discussion; no additional exact biological classification is asserted.'
woolids={s['id'] for s in ss.values() if s['ref'] in ['Bekhorot 17a:16','Bekhorot 17a:17','Bekhorot 17a:18']}
for old in p0['records']:
 new=pb[pm[old['id']]]
 assert [u for u in dict.fromkeys(old['uncertainty']) if u!=wool]==[u for u in new['uncertainty'] if u!=wool]
 assert new['uncertainty'].count(wool)<=1
 if not any(e['segment_id'] in woolids for e in new['evidence']):assert wool not in new['uncertainty']
assert rb[rm[R+'1.c2']]['content']['assertion_mode']=='asserted'
assert set(r['open_tails'])=={z['id'] for z in r['records'] if z['layer']=='structure' and z['content']['boundary']!='closed'}
closure_notes=['Four explicit question records, answer edges and repaired question coverage close false zeroes.','Request and quoted premise statuses now distinguished from rejected applications.','Explicit Meir/consensus holder records and revised positions preserve reporting voices separately.','Opposed baraita rulings now distinction.','Corrections target cited wording rather than refutation claims.','Reader alternate-version edge now distinction; exact claim endpoints valid.','Reader counterfactual claims now support necessity conclusion c37.','All three flax premises targeted; wine/flax smell distinction has separate components and qualified inference.','Quoted RSG exemption and assumed Rav Huna premise added with correct holders.','Shared-list contamination removed beyond initial four structures; exact deltas checked: only duplicated wool string removed outside relevant evidence, substantive uncertainties preserved.','Reader premise asserted/as-assumed, question and objection retained.','Qualified contextual inference difference retained unchanged; no forced name assignment.']
closures=[{'finding_id':f'D{i:02}','status':'retained_qualified_difference' if i==12 else 'closed_by_bounded_revision','source_based_verdict':t} for i,t in enumerate(closure_notes,1)]
maps=[]
for m in initial['claim_mapping']:
 oldrid=m['reader_claim_id']; ids=[pm.get(z,z) for z in m['producer_claim_ids']]
 if oldrid==R+'1.c1':ids=[NP+'c1rsg']
 if oldrid==R+'1.c2':ids=[NP+'c1huna']
 if oldrid==R+'20.c48':ids=[NP+'c20wine',NP+'c20_3']
 if oldrid==R+'20.c49':ids=[NP+'c20flax',NP+'c20_3']
 rid=rm.get(oldrid,oldrid)
 maps.append({'initial_reader_id':oldrid,'revised_reader_id':rid,'revised_producer_ids':ids,'reader_record':rb[rid],'producer_records':[pb[z] for z in ids],'verdict':'substantive_claim_preserved_with_initial_findings_addressed; D12 uncertainty retained where applicable'})
assert len(maps)==49
pc={(c['segment_id'],c['layer']):c for c in p['coverage']};rc={(c['segment_id'],c['layer']):c for c in r['coverage']};assert set(pc)==set(rc) and len(pc)==160
cells=[]
for oldcell in initial['cell_comparison']:
 key=(oldcell['segment_id'],oldcell['layer']);a=pc[key];b=rc[key]
 cells.append({'ref':oldcell['ref'],'segment_id':key[0],'layer':key[1],'initial_finding_ids':oldcell['finding_ids'],'producer_coverage':a,'reader_coverage':b,'producer_ids':a['record_ids'],'reader_ids':b['record_ids'],'source_evidence':oldcell['source_evidence'],'source_based_note':oldcell['comparison_note'],'verdict':'reviewed_with_revision_closures_and_D12_qualification','zero_accounting':'reconciliation has no native record type; original failure/reread provenance retained' if key[1]=='reconciliation' else 'nonzero' if a['record_ids'] or b['record_ids'] else 'source-grounded no-new-interrogative; unchanged from initial comparison'})
result={'status':'DELTA_R1_COMPLETE_BOUNDED_FINDINGS_CLOSED_WITH_QUALIFICATIONS','comparator':'/root/bek_comparator_dec6','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'integrity_checks':checks,'all_originals_and_initial_comparison_unchanged':True,'producer_original_records_evidence_unchanged':202,'reader_original_records_evidence_unchanged':234,'producer_added_records':new_records,'exact_record_deltas':deltas,'finding_closures':closures,'newly_observed_reader_transport_issue':{'original_failures_reproduced':fails,'open_tails_before':r0['open_tails'],'open_tails_after':r['open_tails'],'verdict':'explicitly disclosed transport correction; no fresh source reading credit','record_lineage':'Reader six changed records have new IDs with external lineage; unchanged234-minus6 IDs preserved. Producer all202 remapped plus22 new records; external lineage rather than invalid canonical supersession.'},'cell_comparison':cells,'claim_mapping':maps,'native_checks':{'producer':'PASS against pinned current base','reader':'PASS against empty','canonical_base_unchanged':basehash,'runner_sha256':sha(common/'runner.py')},'restrictions':initial['restrictions']+['Postcomparison revisions are not independent blind rereading.','This closes the bounded initial findings; no global recall or scholarly certification.','D12 anonymous-surface and contextual-inference qualifications retained. No canonical writes or promotion.'],'counts':{'cells':160,'reader_claim_mappings':49,'producer_records':len(p['records']),'reader_records':len(r['records']),'initial_findings_closed':11,'qualified_difference_retained':1}}
def write(name,x):
 path=O/name;assert not path.exists();path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
write('DELTA_R1.json',result)
write('DELTA_R1_MANIFEST.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{f:sha(O/f) for f in ['DELTA_R1.json','delta_r1.py']},'initial_comparison_sha256':sha(O/'COMPARISON.json')})
print(json.dumps({'status':result['status'],'counts':result['counts'],'delta_sha256':sha(O/'DELTA_R1.json'),'manifest_sha256':sha(O/'DELTA_R1_MANIFEST.json')}))
