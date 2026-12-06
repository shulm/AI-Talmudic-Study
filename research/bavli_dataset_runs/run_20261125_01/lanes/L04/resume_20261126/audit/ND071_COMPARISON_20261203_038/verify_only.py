"""No mutation in default/--verify-only. --freeze only creates comparison receipts once.
Replays all72 producer base proposals plus detached candidate and independent initial+errata.
Mechanical PASS reproduces bounded evidence; it never certifies semantic judgments.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,importlib.util,collections
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
def rd(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,x):
 b=enc(x);p=O/n
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
assert sys.argv[1:] in [[],['--verify-only'],['--freeze']]
pins=rd(O/'INPUT_PINS.json')
for n,h in pins.items():assert sha(Path(n))==h,n
pp=next(Path(n) for n in pins if n.endswith('proposal_071b.json'))
P=pp.parent;R=next(Path(n).parent for n in pins if n.endswith('FINAL_RECEIPT.json'))
J=next(Path(n) for n in pins if n.endswith('NEUTRAL_JOB.json'));j=rd(J)
# This inherited validator is pinned and its --verify-only path does no writes.
run=subprocess.run([sys.executable,'-B','-X','utf8',str(P/'verify_071.py'),'--verify-only'],capture_output=True,check=True,encoding='utf-8')
pv=json.loads(run.stdout)
assert pv['historical_native_replay_proposals']==72 and pv['candidate_snapshot_sha256']=='b6a3d6c8f992bbd7a4dbc1848af85132d028954f33046a5ff86cac964a9a98ad'
assert pv==rd(P/'VALIDATION_071.json')
spec=importlib.util.spec_from_file_location('comparison_native',j['native_validator']['path']);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
native.HERE=Path(j['common_documents'][1]['path']).parent
scope=rd(R/'SOURCE_SCOPE.initial.json');segments={x['id']:x for x in scope['core']}
source=rd(Path(j['source']['path']))
for s in segments.values():
 assert s['text']==source['text'][s['source_index'][0]][s['source_index'][1]]
 assert hashlib.sha256(s['text'].encode()).hexdigest()==s['text_sha256']
initial=rd(R/'READING.initial.json');errata=rd(R/'ERRATA.additive.json')
state=native.validate_apply(native.empty(),initial,segments,initial)
state=native.validate_apply(state,errata,segments,initial)
assert enc(state)==(R/'STATE.final.json').read_bytes()
p=rd(pp);ps={x['id']:x for x in p['records']};rs={x['id']:x for x in state['records'] if x['release_state']=='valid'}
assert len(rs)==380
for rows in [ps,rs]:
 for x in rows.values():
  for e in x['evidence']:assert segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
cells=rd(O/'CELL_MATRIX.json')
assert len(cells)==160 and {(x['segment_id'],x['layer']) for x in cells}=={(sid,layer) for sid in segments for layer in j['required_layers']}
for c in cells:
 for name,data,rows in [('producer',p,ps),('reader',state,rs)]:
  cc=next(x for x in data['coverage'] if x['segment_id']==c['segment_id'] and x['layer']==c['layer'])
  assert c[name+'_cell']==cc and c[name+'_records']==[rows[x] for x in cc['record_ids']]
 assert c['source_based_assessment'] and c['zero_rationale_checked'] and c['bidirectional_review']
mapping=rd(O/'CLAIM_MAPPING.json')
assert {x['id'] for x in ps.values() if x['layer']=='claims'} <= {x['producer_id'] for x in mapping['forward']}
assert {x['id'] for x in rs.values() if x['layer']=='claims'}=={x['reader_id'] for x in mapping['reverse']}
for m in mapping['forward']:
 assert m['producer_record']==ps[m['producer_id']]
 assert m['reader_records']==[rs[x] for x in m['reader_ids']]
for m in mapping['reverse']:assert m['producer_ids']==[x['producer_id'] for x in mapping['forward'] if m['reader_id'] in x['reader_ids']]
findings=rd(O/'FINDINGS.json')
for f in findings['findings']:
 assert f['producer_records']==[ps[x] for x in f['producer_ids']]
 assert f['reader_records']==[rs[x] for x in f['reader_ids']]
 for e in f['evidence']:assert segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
assert set(findings['counts'])=={'producer_only','reader_only','unresolved','granularity'} and findings['shared']==[]
assert not findings['admission'] and not findings['ml_eligible'] and not findings['canonical_changes']
boundary=rd(O/'SOURCE_BOUNDARIES.json');assert boundary['core']==scope['core'] and boundary['denominator']==20 and boundary['layer_cells']==160 and boundary['context_credit']==0
assert boundary['fully_reviewed_context'][0]['text']==source['text'][125][8]
assert boundary['fully_reviewed_context'][1]['text']==source['text'][129][3]
for n,h in pins.items():assert sha(Path(n))==h,n
result=dict(status='PASS_MECHANICAL_EXACT_VERSION_COMPARISON_NOT_ADMISSION',input_pins=len(pins),producer_native_full_base_proposals=72,candidate_snapshot_sha256=pv['candidate_snapshot_sha256'],reader_initial_plus_errata_native=True,reader_state_sha256=hashlib.sha256(enc(state)).hexdigest(),core_segments=20,layer_cells=160,producer_claims=59,reader_claims=73,bidirectional_claim_mapping=True,all_records_and_evidence_exact=True,initial_and_errata_preserved=True,category_counts=findings['counts'],shared_confirmed_findings=0,canonical_writes=False,source_writes=False,admission=False,ml_eligible=False,semantic_judgment_limit='Hash/FK/coverage replay does not certify scholarly accuracy or completeness.')
if '--freeze' in sys.argv:
 put('VALIDATION.json',result)
 names=['build_comparison.py','verify_only.py','INPUT_PINS.json','FINDINGS.json','CLAIM_MAPPING.json','CELL_MATRIX.json','SOURCE_BOUNDARIES.json','QUESTION_STATUS_AUDIT.json','SEMANTIC_REVIEW.json','REPORT.md','VALIDATION.json']
 put('MANIFEST.json',dict(files={n:sha(O/n) for n in names},excluded=['cache directories','transient views'],status='FROZEN_COMPARISON_REPAIRS_REQUIRED',admission=False,ml_eligible=False))
else:
 assert rd(O/'VALIDATION.json')==result
 for n,h in rd(O/'MANIFEST.json')['files'].items():assert sha(O/n)==h,n
print(json.dumps(result,ensure_ascii=False))
