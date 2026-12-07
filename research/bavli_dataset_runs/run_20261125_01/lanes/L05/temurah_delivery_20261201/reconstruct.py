"""Reconstruct accepted partial checkpoint outside the repository; no canonical writes."""
import argparse, importlib.util, json, hashlib, shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--source-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
base=Path(__file__).resolve().parent
assert not a.output.exists(), 'Use a new isolated output directory'
spec=importlib.util.spec_from_file_location('runner',a.repo/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
assert r.sha((a.repo/'research/bavli_production_v1/runner.py').read_bytes())=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
c=r.read(base/'CHAIN.json');j=r.read(base/'JOB.json');o=r.read(base/'OWNER.json');manifest=a.repo/'research/bavli_sugya_corpus_v1/source_manifest.json'
r.init(a.output,a.source_root,manifest,'Temurah',o['owner'],o['epoch'])
s=r.empty();_,segments=r.load(a.output)
for h in c['proposals']:
 b=(base/'proposals'/f'{h}.json').read_bytes();assert r.sha(b)==h
 old=s['proposals'];s=r.validate_apply(s,json.loads(b),segments,j);s['proposals']=old+[h]
 r.immutable(a.output/'proposals'/f'{h}.json',b)
assert r.sha(r.encoded(s))==c['snapshot_sha256']
r.immutable(a.output/'snapshots'/f"{c['snapshot_sha256']}.json",r.encoded(s));r.atomic(a.output/'CURRENT.json',{'snapshot_sha256':c['snapshot_sha256']})
result=r.replay(a.output)
assert r.current(a.output)==s
result['checkpoint_recovery_pass']=True;result['ordered_proposals']=len(c['proposals']);result['scope']='Mechanical reconstruction only; known review qualifications retained; no admission'
print(json.dumps(result,ensure_ascii=False,indent=2))
