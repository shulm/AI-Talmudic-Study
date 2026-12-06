"""Additive source-only self-audit. Never overwrites initial frozen artifacts."""
import json,hashlib,copy,importlib.util,sys
from pathlib import Path
O=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def read(n):return json.loads((O/n).read_text(encoding='utf-8-sig'))
def save(n,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
 p=O/n
 if p.exists():assert p.read_bytes()==b,n
 else:
  with p.open('xb') as f:f.write(b)
 return sha(b)
for n,h in read('FREEZE.json')['sha256'].items():assert sha((O/n).read_bytes())==h,n
j=read('NEUTRAL_JOB.json'); s=json.loads(Path(j['source']['path']).read_text(encoding='utf-8-sig'))
assert sha(Path(j['source']['path']).read_bytes())==j['source']['sha256']
segments={}
for i,page in enumerate(s['text']):
 for k,t in enumerate(page):
  sid='seg_'+sha(f'Taanit|Wikisource Talmud Bavli|{i}|{k}'.encode())[:20]
  segments[sid]=dict(id=sid,text=t)
spec=importlib.util.spec_from_file_location('native',O/'native_runner.py'); native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
p=read('initial_reading.json'); contract={k:p[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
base=native.validate_apply(native.empty(),p,segments,contract)
revised=copy.deepcopy(p); mapping={r['id']:r['id']+'.r2' for r in p['records']}
changes=[]
for r in revised['records']:
 old=r['id']; r['id']=mapping[old];r['supersedes']=old;r['links']=[mapping[x] for x in r['links']]
 c=r['content']
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  if c.get(k) in mapping:c[k]=mapping[c[k]]
 if old=='ind.ta.25b.5.claims.6':
  assert c['assertion_mode']=='rejected' and 'denies' in c['proposition']
  c['assertion_mode']='asserted';changes.append(dict(id=old,reason='The negative proposition is asserted by the heavenly voice; only the denied positive greatness inference is rejected.'))
 if r['layer']=='positions' and c['claim_id']==mapping['ind.ta.25b.5.claims.6']:
  c['local_status']='asserted denial of the greatness explanation'
 if old=='ind.ta.25b.11.attributions.3':
  assert c['role']=='quoted_authority';c['role']='speaker';changes.append(dict(id=old,reason='Rabbi Yose is the speaker citing I Kings, not the authorial identity of the cited biblical voice.'))
 if r['layer']=='attributions' and c['surface'] in ['העם','חכמים']:c['role']='collective'
 if old in ['ind.ta.25b.10.claims.1','ind.ta.25b.10.claims.2','ind.ta.25b.11.claims.1']:
  threshold={'ind.ta.25b.10.claims.1':('Rabbi Meir','sunrise'),'ind.ta.25b.10.claims.2':('Rabbi Yehuda','noon'),'ind.ta.25b.11.claims.1':('Rabbi Yose','nine hours')}[old]
  c['proposition']=threshold[0]+' uses '+threshold[1]+' as the dividing time for fast completion after rain.'
  c['conditions']=['rain arrives during a communal fast']
  changes.append(dict(id=old,reason='Make paired overview an atomic threshold claim; separate conditioned before/after claims remain preserved.'))
 if old=='ind.ta.26a.3.claims.1':
  e=r['evidence'][0];e['start_char']=0;e['end_char']=len(segments[e['segment_id']]['text']);e['quote']=segments[e['segment_id']]['text']
  changes.append(dict(id=old,reason='Expand evidence to include the markup-bearing בשלשה so all three-occasion wording is directly supported.'))
 if r['layer']=='positions' and old.startswith('ind.ta.25b.6.'):
  q=mapping['ind.ta.25b.6.questions.1'];c['question_id']=q
  if q not in r['links']:r['links'].append(q)
for c in revised['coverage']:c['record_ids']=[mapping[x] for x in c['record_ids']]
revised['open_tails']=[mapping[x] for x in revised['open_tails']]
result=native.validate_apply(base,revised,segments,contract)
active=[r for r in result['records'] if r['release_state']=='valid']
assert len(active)==622 and len(result['coverage'])==160
rs={r['id']:r for r in active}
for r in active:
 c=r['content']; required=[]
 if r['layer']=='claims':required=[c['scope']];assert rs[c['scope']]['layer']=='structure'
 if r['layer']=='attributions':required=[c['scope']];assert rs[c['scope']]['layer'] in ['claims','questions','utterances','positions']
 if r['layer']=='positions':required=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if r['layer']=='edges':required=[c['source_id'],c['target_id']]
 assert all(x in r['links'] for x in required),r['id']
for c in result['coverage']:
 if c['layer']=='reconciliation':continue
 assert set(c['record_ids'])=={r['id'] for r in active if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
receipt=dict(status='PASS',native_runner_sha256=sha((O/'native_runner.py').read_bytes()),initial_sha256=sha((O/'initial_reading.json').read_bytes()),active_records=622,superseded_initial_records=622,core_cells=160,source_only=True,producer_comparison=False,canonical_submission=False,checks=['native validate_apply initial then additive revision with supersedes','schema and all native constraints','supplemental typed scopes and link closure','reverse coverage closure'],qualification='Mechanical PASS only; AI provisional source reading, no human scholarly certification or ML eligibility.')
if '--verify-only' in sys.argv:
 assert read('source_only_revision.json')==revised
 for n,h in read('FINAL_FREEZE.json')['sha256'].items():assert sha((O/n).read_bytes())==h,n
 print(json.dumps(receipt));sys.exit(0)
save('source_only_revision.json',revised)
save('self_audit_errata.json',dict(initial_preserved=True,producer_exposure=False,changes=changes,additional_scope_fixes=['Collective attribution roles for people and sages','Link four quantity positions to the explicit quantity question'],revision_mapping=mapping,method='Native additive revision supersedes all initial record IDs, preserving unchanged semantics and explicit dependency remapping. No qualification inherited; all unreviewed and ML-ineligible.'))
receipt['revision_sha256']=sha((O/'source_only_revision.json').read_bytes())
save('revision_validation_receipt.json',receipt)
save('final_active_claim_inventory.json',[dict(id=r['id'],content=r['content'],evidence=r['evidence'],uncertainty=r['uncertainty']) for r in active if r['layer']=='claims'])
names=['FREEZE.json','freeze_errata.py','source_only_revision.json','self_audit_errata.json','revision_validation_receipt.json','final_active_claim_inventory.json']
save('FINAL_FREEZE.json',dict(status='SOURCE_ONLY_INITIAL_AND_ADDITIVE_SELF_AUDIT_FROZEN',sha256={n:sha((O/n).read_bytes()) for n in names},verify_only_command='python "'+str(O/'freeze_errata.py')+'" --verify-only',core_segments=20,core_cells=160,comparison=False))
print(json.dumps(receipt))
