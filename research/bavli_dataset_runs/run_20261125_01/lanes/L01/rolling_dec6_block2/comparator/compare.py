from pathlib import Path
import json, hashlib, datetime, sys, copy
O=Path(__file__).resolve().parent; ROOT=O.parent
BASE=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
sys.path.insert(0,str(BASE)); import runner as r
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,d):
 p=O/name
 b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode()
 if p.exists(): assert p.read_bytes()==b
 else:p.write_bytes(b)
P=read(ROOT/'producer/PROPOSAL.json'); R=read(ROOT/'reader/INDEPENDENT_PROPOSAL.json')
N=read(Path('F:/Sefaria_QA/resume_20261206/wave_queues/Bekhorot/block_02/NEUTRAL_SOURCE_JOB.json'))
checks=[]
for side,mf in [('producer','FREEZE.json'),('reader','FROZEN_MANIFEST.json')]:
 m=read(ROOT/side/mf); files=m['files']; files=[dict(path=k,sha256=v) for k,v in files.items()] if isinstance(files,dict) else files
 for f in files:
  p=ROOT/side/f['path']; actual=sha(p); ok=actual==f['sha256']; assert ok
  if 'bytes' in f:assert p.stat().st_size==f['bytes']
  checks.append(dict(side=side,path=f['path'],sha256=actual,pass_hash=ok,mtime_utc=datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()))
 for c in checks:
  if c['side']==side:c['mtime_before_declared_freeze']=datetime.datetime.fromisoformat(c['mtime_utc'])<=datetime.datetime.fromisoformat(m.get('frozen_utc',m.get('freeze_utc')))
assert sha(ROOT/'producer/PROPOSAL.json')=='243ee0a8e3d286f6f8b0956981d4310a75e36781aa2878c65a84613c98513531'
assert sha(ROOT/'reader/INDEPENDENT_PROPOSAL.json')=='c7b8b95a98bc818dbb2b81ae4bc4df3671297830997934b2425dbc308475a9ed'
assert sha(ROOT/'reader/FROZEN_MANIFEST.json')=='097655a37ff50e8a8f3a00338523578ef3ea843903c3f6d7d33e26219154f8ea'
J=ROOT.parent/'bavli_bekhorot'; j,ss=r.load(J)
h='828260a47861d9bb84191d75f0a98f458fdd696c6b881dd7deed8711ccb9077b'; bp=J/'snapshots'/f'{h}.json';assert sha(bp)==h
before=sha(J/'CURRENT.json'); native={}
for name,proposal,state in [('producer',P,read(bp)),('reader',R,r.empty())]:
 out=r.validate_apply(copy.deepcopy(state),proposal,ss,j)
 native[name]=dict(status='PASS',records_added=len(proposal['records']),coverage_cells=len(proposal['coverage']),base=h if name=='producer' else 'empty',result_state_hash=r.sha(r.encoded(out)))
assert sha(J/'CURRENT.json')==before
for row in N['core']+N['read_only_context']:assert ss[row['id']]==row
save('INTEGRITY.json',dict(checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),members=checks,manifests={side:sha(ROOT/side/mf) for side,mf in [('producer','FREEZE.json'),('reader','FROZEN_MANIFEST.json')]},native=native,canonical_current_unchanged=True,neutral_matches_native=True,chronology='Both recorded freezes precede activation message. Producer TIMING and LINEAGE_EXPOSURE mtimes slightly exceed declared frozen_utc but precede manifest mtime; preserved as discrepancy. Both proposal mtimes precede freezes. Hash checks executed after initial semantic displays, not before; preserve procedural deviation. No claim of external timestamp attestation.'))
print(json.dumps(native))
