import json,hashlib
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_next20_20261202');C=D.parent/'compare_megillah_next20_20261202/reader_native_v2_recheck';pins={};H=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(D/'SOURCE_ONLY_TYPED_REPAIR_V2_FREEZE_MANIFEST.json','2808757fc2814a63f70b3f84938078f7a52f922a625cb5955e56a951bdf32d88');m=rd(D/'SOURCE_ONLY_TYPED_REPAIR_V2_FREEZE_MANIFEST.json')
for x in m['inputs']+m['outputs']:pin(x['path'],x['sha256'])
pin(C/'NATIVE_RECHECK_FREEZE_MANIFEST.json','07ee4640e2a841aab83d465ffc9249eed43994b14abacea72895d3e627610f40');cm=rd(C/'NATIVE_RECHECK_FREEZE_MANIFEST.json')
for key in ['inputs','preserved_prior_artifacts','outputs']:
 for f,h in cm[key].items():pin(Path(f) if Path(f).is_absolute() else C/f,h)
for n in [330,332]:
 manifest=rd(R/f'delegated{n}_intake/MANIFEST.json')
 entries={x['path']:x['sha256'] for x in manifest['files']} if 'files' in manifest else manifest
 for f,h in entries.items():pin(R/f'delegated{n}_intake'/f,h)
b=rd(D/'SOURCE_ONLY_TYPED_ADDENDUM.json');delta=rd(D/'SOURCE_ONLY_TYPED_REPAIR_V2.json');state=rd(D/'SOURCE_ONLY_TYPED_REPAIR_V2_SYNTHETIC_STATE.json');audit=rd(D/'SOURCE_ONLY_TYPED_REPAIR_V2_AUDIT.json');old=rd(R/'delegated330_intake/audit.json');schema=rd(next(x['path'] for x in m['inputs'] if x['path'].endswith('schema.json')));Draft202012Validator(schema).validate(delta)
assert len(delta['records'])==1;replacement=delta['records'][0];assert replacement['supersedes']=='readerL06.9b.19.edges.1';assert {x['id']:{k:v for k,v in x.items() if k not in {'release_state','review_state','ml_eligible','proposal_execution'}} for x in state['records']}=={x['id']:x for x in b['records']+delta['records']};assert {(x['segment_id'],x['layer']):{k:v for k,v in x.items() if k!='proposal_execution'} for x in state['coverage']}=={(x['segment_id'],x['layer']):x for x in delta['coverage']};assert state['open_tails']==delta['open_tails'];assert not state['ml_eligible'] and state['review_state']=='unreviewed';assert audit['historical_prose_open_tails_preserved']==b['open_tails']
for x in state['records']:
 assert x.get('review_state')=='unreviewed' and x.get('ml_eligible') is False
active={x['id']:x for x in state['records'] if x['id']!=replacement['supersedes']};assert len(active)==220
texts={x['ref']:x for x in old['coordinate_map']};source=rd(next(x['path'] for x in m['inputs'] if 'Sefaria-Export' in x['path']));quotes=0;edges=[]
for k,r in active.items():
 for e in r['evidence']:
  pi,si=texts[e['segment_id']]['source_index'];assert source['text'][pi][si][e['start_char']:e['end_char']]==e['quote'];quotes+=1
 for target in r['links']:assert target in active
 c=r['content']
 if r['layer']=='positions':
  assert active[c['claim_id']]['layer']=='claims'
  if c.get('question_id'):assert active[c['question_id']]['layer']=='questions'
 if r['layer']=='edges':
  allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
  for key in ['source_id','target_id']:assert active[c[key]]['layer'] in allowed
  edges.append(k)
assert len(edges)==47;tails=sorted(k for k,r in active.items() if r['layer']=='structure' and r['content']['boundary']!='closed');assert sorted(state['open_tails'])==tails and len(tails)==5
changes=[]
for a,c in zip(b['coverage'],delta['coverage']):
 assert (a['segment_id'],a['layer'])==(c['segment_id'],c['layer'])
 if a!=c:changes.append({'before':a,'after':c})
 assert c['rationale'] and c['extraction_state']=='completed'
 for k in c['record_ids']:assert k in active and (c['layer']=='reconciliation' or active[k]['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in active[k]['evidence'])
assert len(changes)==1 and changes[0]['after']['segment_id']=='Megillah 9b:19' and changes[0]['after']['layer']=='edges';assert len(delta['coverage'])==160
receipt=rd(C/'ADDITIVE_NATIVE_RECHECK_RECEIPT.json');mapping=rd(C/'NATIVE_GRAPH_AND_TAIL_MAPPINGS.json')
result={'kind':'delegated336_additive_reader_repair_recheck','status':'PASS_BOUNDED_MECHANICAL_REPAIR','active_records':220,'historical_records':221,'active_edges':47,'coverage_cells':160,'open_tail_ids':tails,'quote_occurrences':quotes,'exact_delta':replacement,'coverage_changes':changes,'reader_audit_preserved':audit,'comparator_native_receipt_attributed':receipt,'source_credit':0,'comparison_credit':0,'limits':['Independent schema, reconstructed-state, exact quote, active FK/typed endpoint, coverage and tail checks performed here. Native validate_apply execution is attributed reader/comparator evidence; not rerun by intake.','330 original failures and332 initial-reader dependency remain frozen; no retrospective PASS.','R1 premise retraction, R2 response target, R3 omitted initial ורמינהו remain; this mechanical repair does not adjudicate them.','Exposure declarations are not independently authenticated platform telemetry.','No source/comparison duplicate credit, promotion, admission, ML eligibility or semantic certification.']}
(O/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print('PASS',quotes)
