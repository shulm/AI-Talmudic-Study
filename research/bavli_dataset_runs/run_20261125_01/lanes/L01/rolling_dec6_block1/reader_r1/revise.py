import json,pathlib,hashlib,copy,datetime,importlib.util
base=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/rolling_dec6_block1'); out=base/'reader_r1'; rd=base/'reader'; common=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1'); jobdir=base.parent/'bavli_bekhorot'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def write(n,d):
 p=out/n;assert not p.exists();p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
comp=base/'comparator/COMPARISON.json'; assert sha(comp)=='526923ffeb8a111997c343996e22fd07f48fdf1fd41f22b04cc23161b506c81e'
comparison=read(comp)
original=read(rd/'INDEPENDENT_READING.json');p=copy.deepcopy(original)
assert sha(rd/'INDEPENDENT_READING.json')=='9952358d6bcb502a9e4f516a07adc78d494d3cbd1bfb677c0588c64979ad9c11'
spec=importlib.util.spec_from_file_location('native_runner',common/'runner.py');runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
j=read(jobdir/'JOB.json'); inventory=read(jobdir/'source_inventory.json');ss={s['id']:s for s in inventory}
assert j['source_sha256']==original['source_sha256']
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Kodashim/Bekhorot/Hebrew/Wikisource Talmud Bavli.json');assert sha(source)==j['source_sha256'];native=read(source)
for s in inventory:
 a,b=s['source_index'];assert native['text'][a][b]==s['text']
failures=[]
try:runner.validate_apply(runner.empty(),original,ss,j)
except Exception as e:failures.append({'artifact':'original frozen reader','error':str(e),'preserved':True})
else:raise AssertionError('Expected original native graph failure did not reproduce')
by={r['id']:r for r in p['records']};prefix='bek.reader.17a.'
changes={
 prefix+'3.e3':('D06','איכא דאמרי explicitly marks a different citation/objection version; distinction between claims is appropriate, whereas native continuation requires structure endpoints.'),
 prefix+'15.e2':('D07','דאי מהתם הוה אמינא introduces an unwanted limitation that explains why both verses are necessary; c35 supports c37 and does not qualify the final exclusion.'),
 prefix+'15.e3':('D07','ואי מהכא הוה אמינא introduces the complementary unwanted limitation; c36 supports c37 rather than qualifying the final exclusion.'),
 prefix+'1.c2':('D11','אלא לרב הונא דאמר takes the reported Rav Huna premise as given; מאי asks about compatibility with the ten-generation formulation, not rejection of the premise.'),
 prefix+'1.p_c2':('D11','The holder position follows the asserted/as-assumed premise; compatibility question remains separate.'),
 prefix+'1.e2':('D11 dependency','Preserve the compatibility objection while remapping its target to the revised premise; it does not assert that premise was rejected.')}
by[prefix+'3.e3']['content']['relation']='distinction'
by[prefix+'3.e3']['content']['explicitness']='source_explicit'
by[prefix+'3.e3']['origin']='source_paraphrase'
for key in ['15.e2','15.e3']:
 r=by[prefix+key];r['content']['relation']='support';r['content']['target_id']=prefix+'15.c37';r['links']=[r['content']['source_id'],r['content']['target_id']]
by[prefix+'1.c2']['content']['assertion_mode']='asserted'
by[prefix+'1.c2']['uncertainty'].append('Asserted as the assumed Rav Huna premise of the compatibility question; the subsequent question does not independently reject it.')
by[prefix+'1.p_c2']['content']['local_status']='asserted as assumed premise of compatibility question; AI provisional source-only reading, corrected postcomparison'
by[prefix+'1.e2']['uncertainty'].append('Objection concerns explanatory compatibility under this premise, not a separate rejection of the premise.')
# Standalone candidate validated against empty: external lineage is authoritative for the evidence revision, not native canonical supersession.
idmap={old:old+'.r1' for old in changes}
lineage=[]
oldby={r['id']:r for r in original['records']}
for r in p['records']:
 old=r['id'];r['id']=idmap.get(old,old);r['links']=[idmap.get(x,x) for x in r['links']]
 if r['layer']=='positions':r['content']['claim_id']=idmap.get(r['content']['claim_id'],r['content']['claim_id'])
 if r['layer']=='edges':
  for k in ['source_id','target_id']:r['content'][k]=idmap.get(r['content'][k],r['content'][k])
 if old in changes:
  finding,why=changes[old];lineage.append({'old_id':old,'new_id':r['id'],'finding':finding,'source_justification':why,'old_record':oldby[old],'new_record':copy.deepcopy(r),'qualification':'new unreviewed revision; no qualification inherited'})
for c in p['coverage']:
 c['record_ids']=[idmap.get(x,x) for x in c['record_ids']]
 if any(x in c['record_ids'] for x in idmap.values()):c['rationale']+=' Postcomparison r1 correction: '+('Rav Huna premise remains asserted/as-assumed; compatibility objection preserved.' if c['segment_id']==ss[next(iter([s for s in ss if ss[s]['ref']=='Bekhorot 17a:1']))]['id'] else 'Relations corrected according to source-based D06/D07 lineage; original remains frozen.')
p['open_tails']=[r['id'] for r in p['records'] if r['layer']=='structure' and r['content']['boundary']!='closed']
# Independently expose second original transport failure after fixing only its known edge error.
probe=copy.deepcopy(original)
next(r for r in probe['records'] if r['id']==prefix+'3.e3')['content']['relation']='distinction'
try:runner.validate_apply(runner.empty(),probe,ss,j)
except Exception as e:failures.append({'artifact':'in-memory original with only D06 repaired, never saved as evidence','error':str(e),'preserved':True})
state=runner.validate_apply(runner.empty(),p,ss,j)
assert len(p['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in p['coverage']})==160
for r in p['records']:
 for e in r['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
write('REVISED_READING.json',p)
write('LINEAGE.json',{'status':'postcomparison revision; not a fresh independent reading','original_sha256':sha(rd/'INDEPENDENT_READING.json'),'comparison_sha256':sha(comp),'record_lineage':lineage,'unchanged_record_count':len(p['records'])-len(lineage),'transport_correction':{'field':'open_tails','old':original['open_tails'],'new':p['open_tails'],'reason':'native validate_apply requires exact open structure IDs; prose retained in exposure accounting'},'lineage_policy':'Changed records have new IDs. Supersession mapping is external because requested empty-state native validation cannot resolve old record IDs outside proposal; no canonical supersession or submission is attempted.'})
write('VALIDATION.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'native_call':'validate_apply(empty(), proposal, canonical source_inventory mapping, JOB)','native_validation':'PASS','schema_and_literal_evidence':'PASS via native validator and explicit source equality/offset checks','coverage_cells':160,'record_count':len(p['records']),'revision_records':len(lineage),'original_failures_reproduced':failures,'runner_sha256':sha(common/'runner.py'),'job_sha256':sha(jobdir/'JOB.json'),'inventory_sha256':sha(jobdir/'source_inventory.json'),'schema_sha256':sha(common/'schema.json'),'source_sha256':sha(source),'canonical_writes':False,'qualification':'AI provisional; unreviewed; ML ineligible; mechanical PASS is not scholarly certification'})
write('SOURCE_EXPOSURE_ACCOUNTING.json',{'phase':'POSTCOMPARISON bounded correction, explicitly not fresh blind reading','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prior_accounting_sha256':sha(rd/'SOURCE_EXPOSURE_ACCOUNTING.json'),'prior_accounting':read(rd/'SOURCE_EXPOSURE_ACCOUNTING.json'),'new_exposure':['Comparator COMPARISON.json (initial huge output truncated, including cross-side findings and source evidence); machine read complete file for hash verification','Common runner.py implementation, canonical JOB.json and source_inventory.json; no canonical CURRENT or accepted annotations read','Original reader JSON and native source for source mapping validation'],'authorized_findings':['D06','D07','D11'],'additional_transport_fix':'original open_tails prose invalid under native contract, now exact open structure IDs','preserved_original_open_tail_prose':original['open_tails'],'original_failure_preserved':failures,'no_other_semantic_changes':True,'canonical_writes':False,'original_files_unchanged':all(sha(rd/name)==h for name,h in read(rd/'HASH_MANIFEST.json')['files'].items())})
write('HASH_MANIFEST.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='HASH_MANIFEST.json'}})
print(json.dumps({'native':'PASS','records':len(p['records']),'coverage':160,'proposal_sha256':sha(out/'REVISED_READING.json'),'manifest_sha256':sha(out/'HASH_MANIFEST.json'),'failures':failures},indent=2))
