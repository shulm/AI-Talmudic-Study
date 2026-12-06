"""Read-only replay of L06 rolling block01; no canonical or artifact writes."""
from pathlib import Path
import json,sys,hashlib
W=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study')
ROOT=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
for name,h in {'runner.py':'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0','schema.json':'43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa','PROTOCOL.md':'ee727cd4cb9f19f893a2d4f2232c7df0e9e323647d7336c6eae3edbc86b1ceb2'}.items():assert sha(W/'research/bavli_production_v1'/name)==h
sys.path.insert(0,str(W/'research/bavli_production_v1'));import runner as r
job=ROOT/'bavli_megillah';j,ss=r.load(job);base=r.current(job)
assert r.sha(r.encoded(base))=='83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484','Canonical changed: stop and verify new authority; do not overwrite'
assert read(job/'OWNER.json')=={'owner':'/root/bava_kamma_owner','epoch':2}
p=ROOT/'wave_20261206_block01_producer';q=ROOT/'wave_20261206_block01_source';c=ROOT/'wave_20261206_block01_compare'
for folder,name in [(p,'ARTIFACT_MANIFEST.json'),(q,'FIRST_FREEZE_MANIFEST.json'),(q,'FINAL_MANIFEST.json'),(q/'post_comparison_repair_001','MANIFEST.json'),(c,'FREEZE_MANIFEST.json')]:
 for rel,h in read(folder/name)['files'].items():assert sha(folder/rel)==h,rel
s=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert sha(path)==h;s=r.validate_apply(s,read(path),ss,j);s['proposals'].append(h)
assert r.encoded(s)==r.encoded(base)
proposal=read(p/'proposal.json');assert sha(p/'proposal.json')=='b9bbb0841dfc0cece7717812b3c6a87809a590a6e1874ab8f74cc24706b71693'
s=r.validate_apply(s,proposal,ss,j);s['proposals'].append(sha(p/'proposal.json'))
assert r.sha(r.encoded(s))=='479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd'
reader=r.empty()
for path in [q/'FIRST_READING.json',q/'CORRECTION_001.json',q/'post_comparison_repair_001/TYPED_CORRECTION.json']:reader=r.validate_apply(reader,read(path),ss,j)
resolved=r.validate_apply(r.empty(),read(q/'post_comparison_repair_001/CORRECTED_STANDALONE.json'),ss,j)
def active(state):return {x['id']:{k:v for k,v in x.items() if k!='supersedes'} for x in state['records'] if x['release_state']=='valid'}
assert active(reader)==active(resolved);assert reader['coverage']==resolved['coverage'];assert reader['open_tails']==resolved['open_tails']
auth=read(ROOT/'wave_20261206_block01_lead/authority.json');cells={(x['id'],l) for x in auth['core_coordinates'] for l in r.LAYERS}
assert {(x['segment_id'],x['layer']) for x in proposal['coverage']}==cells
assert {(x['segment_id'],x['layer']) for x in resolved['coverage']}==cells
cmp=read(c/'ALL_160_CELL_DISPOSITIONS.json')['cells'];assert len(cmp)==160 and {(x['segment_id'],x['layer']) for x in cmp}==cells
print(json.dumps({'status':'PASS_READ_ONLY','historical_proposals':len(base['proposals']),'candidate_sha256':r.sha(r.encoded(s)),'core_delta':20,'cells':160,'producer_records':len(proposal['records']),'reader_corrected_records':len(active(resolved)),'canonical_writes':0,'semantic_certification':False}))
# Final additive omission inventory and recheck verification.
for folder in [q/'post_comparison_repair_002',c/'post_reader_repair_recheck_001',c/'post_reader_repair_recheck_002']:
 for rel,h in read(folder/'MANIFEST.json')['files'].items():assert sha(folder/rel)==h
inventory=read(q/'post_comparison_repair_002/CORRECTED_OMISSION_INVENTORY.json')
records=active(resolved)
assert len(inventory['core'])==20
for row in inventory['core']:
 for rid in row['retained_record_ids']:
  assert rid in records
  assert any(e['segment_id']==row['segment_id'] for e in records[rid]['evidence'])
print(json.dumps({'final_inventory_and_recheck_hashes':'PASS','inventory_core_rows':20,'all_retained_ids_active_and_source_relevant':True,'canonical_writes':0}))
