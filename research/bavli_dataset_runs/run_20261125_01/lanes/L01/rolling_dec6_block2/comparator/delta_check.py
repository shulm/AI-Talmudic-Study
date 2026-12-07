import json,hashlib,datetime,sys,copy
from pathlib import Path
B=Path(__file__).resolve().parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
checks=[]
for side,mf in [('producer','FREEZE.json'),('reader','FROZEN_MANIFEST.json'),('producer_r1','FREEZE.json'),('reader_r1','FROZEN_MANIFEST.json'),('comparator','FROZEN_MANIFEST.json')]:
 m=read(B/side/mf);fs=m['files'];fs=[dict(path=k,sha256=v) for k,v in fs.items()] if isinstance(fs,dict) else fs
 for f in fs:assert sha(B/side/f['path'])==f['sha256']
 checks.append(dict(side=side,manifest_sha256=sha(B/side/mf),members=len(fs),status='PASS'))
assert sha(B/'producer_r1/PROPOSAL.json')=='a4ea43bfc0ce3fc981d09c66e107c020f85ccb7d93698b0a8c2f296544f0ae82'
assert sha(B/'reader_r1/PROPOSAL.json')=='dbefc8e8a2ff59bce4bac2c193eb8916b43ed39b52cca3ee07f444d5adad962c'
assert sha(B/'producer_r1/FREEZE.json')=='957748e4d745c2b2f95b1151a22fd65ede0987afb800c44f4d1a2172ee366bf3'
assert sha(B/'reader_r1/FROZEN_MANIFEST.json')=='6e5b2801072c1f97f1c9b867a34312180d422a627a24070ed09816483a436bcc'
print('ALL ORIGINAL/REVISION/COMPARATOR HASHES PASS',json.dumps(checks))
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
J=B.parent/'bavli_bekhorot';j,ss=r.load(J);base='828260a47861d9bb84191d75f0a98f458fdd696c6b881dd7deed8711ccb9077b';bp=J/'snapshots'/f'{base}.json';assert sha(bp)==base
native={};deltas={}
for side,oldfile,newprefix,oldprefix in [('producer','PROPOSAL.json','beh.roll2.20261206r1.','beh.roll2.20261206.'),('reader','INDEPENDENT_PROPOSAL.json','br2r1.','br2.')]:
 old=read(B/side/oldfile);new=read(B/(side+'_r1')/'PROPOSAL.json')
 state=r.validate_apply(copy.deepcopy(read(bp) if side=='producer' else r.empty()),new,ss,j);native[side]=dict(status='PASS',result_hash=r.sha(r.encoded(state)),cells=len(new['coverage']),records=len(new['records']))
 oldmap={v['id']:v for v in old['records']};changes=[]
 for v in new['records']:
  norm=json.loads(json.dumps(v,ensure_ascii=False).replace(newprefix,oldprefix));prior=oldmap.get(norm['id'])
  if prior!=norm:changes.append(dict(old_id=norm['id'] if prior else None,new=v,before=prior))
 deltas[side]=changes
 print('\nSIDE',side,'NATIVE',native[side])
 for d in changes:print(d['new']['id'],json.dumps(d['new']['content'],ensure_ascii=False),'EVIDENCE_CHANGED',d['before'] is None or d['before']['evidence']!=d['new']['evidence'],'UNCERTAINTY',d['new']['uncertainty'])
out=B/'comparator/DELTA_R1';out.mkdir(exist_ok=True)
(out/'MECHANICAL.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_checks=checks,native=native,deltas=deltas),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
