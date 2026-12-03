"""Bounded manual semantic recheck and independent native replay; no canonical writes."""
import sys,runpy,json,hashlib,copy
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
verify='--verify-only' in sys.argv
before_args=sys.argv[:]
sys.argv=[str(O/'compare_initial.py'),'--verify-only']
g=runpy.run_path(str(O/'compare_initial.py'))
sys.argv=before_args
sha=g['sha'];read=g['read'];P=g['P'];native=g['native'];ss=g['ss'];JOB=g['JOB'];BASE=g['BASE']
initial_freeze_hash='d7d8ef2333fee861b2eeef71053fe7896aede265cef76ba893a8e00a015c82c5'
assert sha((O/'FREEZE.json').read_bytes())==initial_freeze_hash
expected={'repair059.py':'266c1496c5cfca39f1776ec92dbc46e66d9f5fce28b2561cb0765178f99be023','repair059.json':'ccf834653e326b230accbbb5af1e65ef842fc822da6aa4cc07e83ddbafb6168d','detached059_snapshot.json':'4c9cce30eaac35e3d9c1c0e185f7f43823b955b289934edb34efb2ca3984d678'}
for n,h in expected.items():assert sha((P/n).read_bytes())==h,n
fix=read(P/'repair059.json');freeze=read(P/'REPAIR059_FREEZE.json')
assert freeze['proposal_sha256']==expected['repair059.json'] and freeze['detached_snapshot_sha256']==expected['detached059_snapshot.json']
state=native.validate_apply(copy.deepcopy(g['state']),fix,ss,g['contract'])
state['proposals']=g['state']['proposals']+[expected['repair059.json']]
assert native.encoded(state)==(P/'detached059_snapshot.json').read_bytes()
assert len(fix['records'])==22 and len(fix['coverage'])==160
new={r['id']:r for r in fix['records']};old=g['pr']
mapping={r['supersedes']:r['id'] for r in new.values() if 'supersedes' in r}
assert len(mapping)==20 and mapping==freeze['mapping']
assert {r['id'] for r in new.values() if not r.get('supersedes')}=={'ta.det059.early.master.reporter','ta.det059.nesia.intends.narrator'}
active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
for oldid,newid in mapping.items():
 assert oldid not in active and newid in active
 assert old[oldid]['layer']==new[newid]['layer']
 assert old[oldid]['evidence']==new[newid]['evidence']
all_after={r['id']:r for r in state['records']}
for r in g['state']['records']:
 if r['id'] not in mapping:assert all_after[r['id']]==r,r['id']
assert not any(r['layer'] in ['claims','edges','questions','structure'] for r in new.values())
for r in active.values():
 c=r['content'];deps=list(r['links'])
 if r['layer']=='positions':deps += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if r['layer']=='edges':deps += [c['source_id'],c['target_id']]
 if r['layer']=='attributions' and r['id'] in new:deps += [c['scope']]
 assert all(d in active for d in deps),(r['id'],deps)
for c in fix['coverage']:
 if c['layer']=='reconciliation':continue
 assert set(c['record_ids'])=={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])},(c['segment_id'],c['layer'])
def row(k):return new['ta.det059.'+k]
for keys,holder in [(['voice.no.ranking','voice.forbearance'],'bat qol'),(['depth.dry','depth.ordinary','depth.worked'],'Sages'),(['people.early.praise','people.late.praise'],'public'),(['early.master'],'master')]:
 for key in keys:
  assert row(key+'.a')['content']['candidates']==[holder]
  assert row(key+'.p')['content']['holder_candidates']==[holder]
for k in ['ridya.upper','ridya.lower']:assert row(k+'.p')['content']['holder_candidates']==['Ridya']
assert row('nesia.intends.u')['content']['textual_voice']=='anonymous narrative'
assert row('nesia.intends.u')['content']['discourse_role']=='narrated intention'
assert row('nesia.intends.a')['content']['role']=='position_holder'
assert row('nesia.intends.narrator')['content']['role']=='anonymous'
assert row('early.master.reporter')['content']['candidates']==['Shmuel HaKatan']
assert row('early.master.reporter')['content']['role']=='transmitter'
assert row('early.master.a')['content']['candidates']==['master']
assert read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
assert read(JOB/'OWNER.json')==dict(owner='L04/taanit_resume_20261126',epoch=3)
core_refs=['Taanit 25b:'+str(n) for n in [5,6,9,12,13,14]]
evidence=[]
for ref in core_refs:
 s=g['byref'][ref];evidence.append(dict(ref=ref,segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text']))
judgments=[dict(finding='P01',status='RESOLVED_IN_EXACT_REPAIRED_PRODUCER',source_refs=core_refs[:3],assessment='The repaired bat qol and Sages attribution candidates match their explicit source roles; their positions now retain those holders. Ridya positions now match the preserved quoted-speaker records and Rabbah remains the transmitter, not the inner holder.',record_ids=[mapping[r] for r in g['findings'][0]['producer_ids']]),dict(finding='P02',status='RESOLVED_IN_EXACT_REPAIRED_PRODUCER',source_refs=core_refs[3:],assessment='The two public suppositions retain collective holders without asserting spoken speech. Early parable master is a fictional inner speaker/holder; the added Shmuel HaKatan transmitter record is supported by preceding named event and uninterrupted אמר להם continuation. No master-servant historical event is invented.',record_ids=[mapping[r] for r in g['findings'][1]['producer_ids']]+['ta.det059.early.master.reporter']),dict(finding='S01',status='PRODUCER_SIDE_RESOLVED_READER_SIDE_REMAINS',source_refs=['Taanit 25b:12'],assessment='סבר remains a narrated intention: utterance voice is now anonymous narrative, Nesia is position holder rather than speaker, and the new narrator attribution points to that utterance. Intended-action claim, Nesia position and Ami correction remain intact. Frozen reader still has the original defect.',record_ids=[mapping[r] for r in g['findings'][2]['producer_ids']]+['ta.det059.nesia.intends.narrator'])]
inputs=[dict(path=str(P/n),sha256=sha((P/n).read_bytes())) for n in list(expected)+['REPAIR059_FREEZE.json','repair059_prefreeze_invalid.py.txt','REPAIR059_PREFREEZE_FAILURE.json']]
inputs.append(dict(path=str(O/'FREEZE.json'),sha256=initial_freeze_hash))
receipt=dict(status='BOUNDED_CORRECTION_RECHECK_PASS',agent='/root/ta_capacity_comparator_20261203',nonblind=True,initial_comparison_immutable=True,initial_comparison_freeze_sha256=initial_freeze_hash,original_input_hashes_reverified=True,native_sequence='Exact canonical base + initial058 proposal + repair059 proposal',native_snapshot_byte_reproduction=True,supersessions=20,additions=2,core_coverage_cells_revalidated=160,source_semantic_reread_refs=core_refs,canonical_snapshot_sha256=BASE,canonical_coverage=721,projected_coverage=741,context_coverage=0,canonical_unchanged=True,canonical_writes=0,claims_edges_questions_structures_unchanged=True,unchanged_records_byte_equivalent_as_json=True,all_active_dependencies_valid=True,reverse_coverage_closed=True,producer_prefreeze_failure_preserved=True,reader_unchanged=True,ml_eligible=False,whole_tractate_admission=False,canonical_promotion_authorized=False)
report=dict(status='EXACT_P01_P02_S01_PRODUCER_REPAIR_PASS_WITH_RETAINED_RESTRICTIONS',inputs=inputs,judgments=judgments,evidence=evidence,repair_records=list(new.values()),mapping=mapping,dependency_scope='20 superseded attribution/position/utterance rows, two added attributions, and remapped160coverage. Native replay and reverse closure cover all resulting active records. Claims, questions, edges, structures and all unrelated records remain unchanged.',retained_findings=['S01 reader side','R01','R02','R03','G01','G02'],retained_restrictions=g['comparison']['inherited_restrictions'],qualification='Only producer-side P01/P02/S01 in exact repair059 hash are resolved. This bounded recheck is not a new all20 semantic pass, reader correction, full tractate admission, promotion permission, human certification or ML eligibility. Initial160cell comparison remains the wider review; its initial judgments are not overwritten.',exposure='Same nonblind comparator; new repair artifacts first read after parent exact repair authorization. Original six affected segments reread directly from neutral-job source before judgment. No central reviewlead files changed.')
def save(name,obj):
 b=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode();p=O/name
 if verify or p.exists():assert p.read_bytes()==b,name
 else:
  with p.open('xb') as f:f.write(b)
 return sha(b)
hashes={}
hashes['recheck059_receipt.json']=save('recheck059_receipt.json',receipt)
hashes['recheck059_report.json']=save('recheck059_report.json',report)
hashes['recheck059.py']=sha(Path(__file__).read_bytes())
failure=dict(status='PRESERVED_COMPARATOR_PREFREEZE_CHECK_FAILURE',error='AssertionError on legacy ta.gemara001.opening.attributions.50.r20261126 scope: ta.gemara001.opening.claims.49; scriptural source citation only; no person identified',cause='Supplemental comparator check incorrectly required all inherited attribution scope strings to be typed IDs; native schema permits descriptive scope. Not a repair059 native failure.',resolution='Native link/position/edge closure checked for all active records; additional typed attribution scope check restricted to all repair059 attribution records. Legacy records remain untouched.',failed_helper_sha256=sha((O/'recheck059_prefreeze_scope_check.py.txt').read_bytes()))
hashes['recheck059_prefreeze_failure.json']=save('recheck059_prefreeze_failure.json',failure)
hashes['recheck059_prefreeze_scope_check.py.txt']=failure['failed_helper_sha256']
save('recheck059_FREEZE.json',dict(status=report['status'],files=hashes,verify_only_command='python -X utf8 "'+str(O/'recheck059.py')+'" --verify-only',initial_comparison_freeze_sha256=initial_freeze_hash))
print(json.dumps(dict(status=report['status'],freeze_sha256=sha((O/'recheck059_FREEZE.json').read_bytes()),report_sha256=hashes['recheck059_report.json'],receipt_sha256=hashes['recheck059_receipt.json'])))
