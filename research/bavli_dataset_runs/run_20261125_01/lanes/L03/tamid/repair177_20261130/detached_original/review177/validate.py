import sys,json,hashlib,importlib.util
sys.dont_write_bytecode=True
from pathlib import Path
import jsonschema
O=Path(__file__).parent;R=O.parent;P=Path('F:/Sefaria_QA/tamid152_correction_20261129')
rd=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=[]
def pin(p,h):
 assert sha(p)==h,str(p)
 checks.append(dict(path=str(p),sha256=h))
pin(R/'delegated161/freeze_manifest.json','eaef6a9ed7d59852d94c5a018834caec28c2e341a8668ca999bf96ff9c467b2b')
for n,h in rd(R/'delegated161/freeze_manifest.json')['artifacts'].items():pin(R/'delegated161'/n,h)
intake=rd(R/'TAMID161_READING_INTAKE_175.json')
for q in intake['files']:pin(Path(q['path']),q['sha256'])
j=rd(R/'jobs/bavli_tamid_census161.json');r=rd(R/'delegated161/reading.json');s=rd(Path(j['source']['path']))
jsonschema.Draft202012Validator(rd(R/'source_only_common/schema.json')).validate(r)
texts={};mp={}
for i,page in enumerate(s['text']):
 for k,t in enumerate(page):
  ref=f'Tamid {i//2+1}{"a" if i%2==0 else "b"}:{k+1}';texts[ref]=t;mp['seg_'+hashlib.sha256('|'.join(['Tamid',s['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]]=ref
for x in r['records']:
 for e in x['evidence']:assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
for block in j['selected_blocks']:
 for e in block['spans']:
  a,b=e['offsets_codepoints'];assert hashlib.sha256(texts[e['ref']][a:b].encode()).hexdigest()==e['span_sha256_utf8']
pin(P/'MANIFEST.json','bb8bc8f150ef08695c04b85792a08b5bd7ba9599e7bd01eeeed19cae9a6df944')
for q in rd(P/'MANIFEST.json')['files']:pin(P/q['path'],q['sha256'])
runnerpath=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
pin(runnerpath,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0')
pin(runnerpath.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json','6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174')
spec=importlib.util.spec_from_file_location('runner',runnerpath);runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');pj,segments=runner.load(job)
state=runner.empty()
for q in rd(P/'CHAIN.json'):
 state=runner.validate_apply(state,rd(P/q['path']),segments,pj);state['proposals'].append(q['sha256'])
assert len(state['proposals'])==17
assert runner.sha(runner.encoded(state))=='66c1f86a3685febbdbebe2cfea6c2803376c31ab65a2f0c5f1f202e00055d53d'
p=rd(P/'FINAL_SNAPSHOT.json');assert state==p
old={x['supersedes'] for x in r['records'] if 'supersedes' in x};rr=[x for x in r['records'] if x['id'] not in old];pp=[x for x in p['records'] if x['release_state']=='valid'];ids={x['id']:x for x in r['records']}
bad=[]
for x in rr:
 c=x['content'];deps=set(x['links'])|{c[k] for k in ['claim_id','question_id','source_id','target_id'] if c.get(k)}
 assert deps<=ids.keys()
 if deps&old:bad.append(dict(id=x['id'],stale_dependencies=sorted(deps&old),refs=sorted({e['segment_id'] for e in x['evidence']})))
for ref in j['core_refs']:
 intervals=sorted((e['start_char'],e['end_char']) for x in rr if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==ref);end=0
 for a,b in intervals:assert a==end;end=b
 assert end==len(texts[ref])
v=dict(status='PRODUCER_REPLAY_PASS',checks=checks,reader_schema='PASS',reader_exact_spans='PASS',core_span_hashes=70,producer_replayed_proposals=17,producer_snapshot_sha256=sha(P/'FINAL_SNAPSHOT.json'),reader_sha256=sha(R/'delegated161/reading.json'),reader_active_dependency_exceptions=bad,chronology='All frozen hashes, source spans, schema, core partitions and exact17-proposal replay checked in memory before source/annotation semantic display. No producer mutation.',exposure='NONBLIND comparator. delegated174 validation_view.py and validation_finalize.py were opened as allowed mechanics; latter contained prior comparison findings, incidentally exposed. These are not inherited judgments; this scope is independently checked. No active reader drafts opened.')
if __name__=='__main__':
 (O/'validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8');print('PASS replay17 / cores70 / spans',sum(len(x['evidence']) for x in r['records']),'stale',len(bad))
