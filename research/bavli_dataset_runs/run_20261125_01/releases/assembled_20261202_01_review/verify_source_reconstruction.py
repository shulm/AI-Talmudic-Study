"""Verify an external exact source edition against this release; never modify corpus."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--source-root',required=True);p.add_argument('--release',required=True);a=p.parse_args()
here=Path(__file__).resolve().parent;root=Path(a.source_root);release=Path(a.release)
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=(here/'source_manifest.json').read_bytes()
assert sha(manifest)=='11997b5ed2c4e2faf84f625164e93f85084fc36c54ce8ba874644835ce071e9c'
texts={};segments=0
for item in json.loads(manifest)['tractates']:
 for path,expected in [(item['source_path'],item['source_sha256']),(item['schema_path'],item['schema_sha256'])]:
  assert sha((root/path).read_bytes())==expected,path
 d=json.loads((root/item['source_path']).read_bytes());assert d['title']==item['title'] and d['versionTitle']=='Wikisource Talmud Bavli' and d['language']=='he'
 texts[item['source_sha256']]=d['text'];segments+=sum(map(len,d['text']))
licenses=json.loads((release/'SOURCE_LICENSES.json').read_bytes());jobs={x['job_id']:texts[x['source_sha256']] for x in licenses}
count=0
for line in (release/'source_coordinates.jsonl').read_text(encoding='utf8').splitlines():
 r=json.loads(line);i,j=r['source_index'];text=jobs[r['job_id']][i][j];assert sha(text.encode())==r['text_sha256'];count+=1
assert segments==count==81793
print('PASS: 37 exact source/schema filesets; 81793 released coordinates reconstruct exact source strings. No source files written.')
