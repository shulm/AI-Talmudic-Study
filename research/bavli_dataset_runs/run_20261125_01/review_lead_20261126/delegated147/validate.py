import pathlib,json,hashlib,sys,importlib.util,collections
sys.dont_write_bytecode=True
R=pathlib.Path('research/bavli_dataset_runs/run_20261125_01/review_lead_20261126').resolve();O=R/'delegated147';P=pathlib.Path('F:/Sefaria_QA/makkot_correction_20261129');W=pathlib.Path('F:/Sefaria_QA/worktrees/bavli-l04-production');J=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_makkot')
def rd(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert sha(P/'MANIFEST.json')=='3b6adb959ab3f0f64d39e0836a03a3186414720693878f669c1686416a8e106b';man=rd(P/'MANIFEST.json');assert len(man['files'])==186
for f in man['files']:
 p=P/f['path'];assert p.is_relative_to(P) and sha(p)==f['sha256'] and p.stat().st_size==f['bytes']
for name,h in rd(R/'delegated139/FINAL_SHA256SUMS.json').items():assert sha(R/'delegated139'/name)==h
contract=rd(W/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')
for rel,h in contract['production_files'].items():assert sha(W/rel)==h
runner=W/'research/bavli_production_v1/runner.py';sys.path.insert(0,str(runner.parent));spec=importlib.util.spec_from_file_location('runner147',runner);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);job,segs=m.load(J)
s=rd(P/'corrected_snapshot.json');base=rd(P/'base_snapshot.json');prop=rd(P/'proposal.json');assert prop['epoch']==4
assert sha(P/'proposal.json')=='92460deeeec53d24b7f0e10ef25f2572a2d15bbcb0b0b437e942b796af7d2e96';assert sha(P/'corrected_snapshot.json')=='90a507d4df2957cc379bc87c2c1902af9d7ae902c31d1e2abbc1ab063e3faf13';assert sha(P/'validation_receipt.json')=='75a92939b924d92ed4a43ae854aadff5d0313c533271b35b4c87b82534dd885e'
state=m.empty()
for i,h in enumerate(s['proposals']):
 pp=P/'ordered_proposals'/f'{h}.json';assert sha(pp)==h;prev=state['proposals'];state=m.validate_apply(state,rd(pp),segs,job);state['proposals']=prev+[h]
 if i==len(base['proposals'])-1:assert m.encoded(state)==m.encoded(base)
assert m.encoded(state)==m.encoded(s)
br={v['id']:v for v in base['records']};sr={v['id']:v for v in s['records']};new=set(sr)-set(br);changed=[i for i in br if sr[i]!=br[i]]
assert len(prop['records'])==8 and set(v['id'] for v in prop['records'])==new
counts=collections.Counter(c['layer'] for c in s['coverage'] if c['extraction_state']=='completed');assert set(counts.values())=={253}
assert {(c['segment_id'],c['layer']) for c in base['coverage'] if c['extraction_state']=='completed'}=={(c['segment_id'],c['layer']) for c in s['coverage'] if c['extraction_state']=='completed'}
inv=rd(J/'source_inventory.json');bi={v['id']:v for v in inv};source=rd('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nezikin/Makkot/Hebrew/Wikisource Talmud Bavli.json');assert sha('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nezikin/Makkot/Hebrew/Wikisource Talmud Bavli.json')==job['source_sha256']
for v in inv:assert source['text'][v['source_index'][0]][v['source_index'][1]]==v['text']
n=0
for v in prop['records']:
 for e in v['evidence']:assert bi[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];n+=1
save('presemantic_validation.json',dict(status='PASS',manifest_sha256=sha(P/'MANIFEST.json'),package_files_verified=186,initial139_manifest_preserved=True,contract_files_verified=contract['production_files'],source_hash=job['source_sha256'],inventory_segments=709,proposal_epoch=prop['epoch'],proposal_sha256=sha(P/'proposal.json'),snapshot_sha256=sha(P/'corrected_snapshot.json'),replay_proposals=len(s['proposals']),exact_base_prefix_and_corrected_replay=True,used_CURRENT=False,completed_by_layer=dict(counts),completed_coordinates_unchanged=True,new_record_ids=sorted(new),changed_prior_record_ids=changed,correction_exact_spans=n,producer_reported_validation=rd(P/'validation_receipt.json'),own_checks_separate_from_reported=True))
print(json.dumps({'new':sorted(new),'changed_prior':changed,'records':prop['records']},ensure_ascii=False))
