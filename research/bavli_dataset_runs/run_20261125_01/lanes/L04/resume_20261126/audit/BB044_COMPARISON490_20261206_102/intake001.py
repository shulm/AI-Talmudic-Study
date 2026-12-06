import json,pathlib,hashlib,datetime,traceback
O=pathlib.Path(__file__).parent
C=pathlib.Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20d_20261206')
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(name,obj):
 with (O/name).open('xb') as f:f.write((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
pins=[]
def pin(p,h):
 a=sha(p.read_bytes());pins.append(dict(path=str(p),sha256=a));assert a==h,str(p)
fail=[]
try:
 pin(C/'FINAL_MANIFEST.json','43634321e36c95e75656da45b962fc5c12884d2b64007d79f4f1d3400730255c');m=read(C/'FINAL_MANIFEST.json');assert len(m['files'])==13
 for name,h in m['files'].items():assert pathlib.Path(name).name==name;pin(C/name,h)
 # Executed prefix contains only inspected imports/data reads, not source display.
 ns={'__file__':str(C/'own_verify.py')}
 prefix=(C/'source_inspection.py').read_text(encoding='utf-8-sig').split('for i,pg')[0]
 exec(compile(prefix,str(C/'source_inspection.py'),'exec'),ns)
 P,R,j=ns['P'],ns['R'],ns['j']
 pin(P/'DELIVERY_MANIFEST.json',m['producer_manifest_sha256']);pin(R/'FINAL_MANIFEST.json',m['reader_manifest_sha256'])
 pin(P/'PROPOSAL_044.json',m['producer_proposal_sha256']);pin(P/'DETACHED_SNAPSHOT_044.json',m['candidate_sha256'])
 for directory,manifest in [(P,'DELIVERY_MANIFEST.json'),(R,'FINAL_MANIFEST.json')]:
  for name,h in read(directory/manifest)['files'].items():assert pathlib.Path(name).name==name;pin(directory/name,h)
 for x in j['common_documents']+[j['source'],j['native_validator'],j['original_source_schema']]:pin(pathlib.Path(x['path']),x['sha256'])
 # Own execution of reviewed native replay section; discard comparator's conditional writer entirely.
 code=(C/'own_verify.py').read_text(encoding='utf-8-sig').split('def write(name,obj):')[0]
 exec(compile(code,str(C/'own_verify.py'),'exec'),ns)
 checks=ns['checks'];assert checks['own_producer_replay']['prior']==43
 write('own_readonly_native_checks.json',checks)
 n=ns['n'];pin(n.HERE/'schema.json',j['common_documents'][1]['sha256']);pin(n.HERE/'PROTOCOL.md',j['common_documents'][0]['sha256'])
 pin(ns['job']/'snapshots'/(ns['auth']['base_snapshot_sha256']+'.json'),ns['auth']['base_snapshot_sha256'])
 assert checks==read(C/'OWN_CHECKS.json')
 p,r=ns['p'],ns['r'];active=ns['active'];refs=ns['refs'];idsP={x['id']:x for x in active};idsR={x['id']:x for x in r['records']}
 maps=read(C/'BIDIRECTIONAL_CLAIM_MAPS.json');bindings=[]
 for direction,own,other in [('producer_to_other',idsP,idsR),('reader_to_other',idsR,idsP)]:
  rows=maps[direction];expected={x['id'] for x in own.values() if x['layer']=='claims' and any(e['segment_id'] in refs for e in x['evidence'])}
  assert len(rows)==len(expected) and {x['id'] for x in rows}==expected
  for x in rows:
   record=own[x['id']];assert x['proposition']==record['content']['proposition']
   assert set(x['refs'])=={refs[e['segment_id']] for e in record['evidence'] if e['segment_id'] in refs}
   for q in x['counterparts']:assert q['id'] in other and q['layer']==other[q['id']]['layer'] and q['content']==other[q['id']]['content']
   bindings.append(dict(direction=direction,id=x['id'],evidence=record['evidence'],counterpart_ids=[q['id'] for q in x['counterparts']]))
 cells=read(C/'CELL_DISPOSITIONS_160.json');assert len(cells)==160
 assert {(c['segment_id'],c['layer']) for c in cells}=={(s,l) for s in refs for l in j['required_layers']}
 for cell in cells:
  assert cell['ref']==refs[cell['segment_id']]
  for label,proposal in [('producer',p),('reader',r)]:
   cv=next(x for x in proposal['coverage'] if x['segment_id']==cell['segment_id'] and x['layer']==cell['layer'])
   assert cell[label+'_ids']==cv['record_ids'] and cell[label+'_rationale']==cv['rationale']
 sr=read(C/'SOURCE_REREAD.json');assert sr['context_core_credit']==0 and sr['core_refs']==j['core_refs']
 write('hash_ref_coordinates.json',dict(comparison_sha256=sha((C/'FINAL_MANIFEST.json').read_bytes()),candidate_sha256=m['candidate_sha256'],source_sha256=j['source']['sha256'],core_coordinates=j['source_coordinate_manifest'],claim_bindings=bindings,new_credit=0,unique_topics=None))
 write('attributed_preservation.json',dict(attribution='All judgments and historical events remain their original producer/reader/comparator declarations; not new semantic decisions.',comparator={name:read(C/name) for name in ['FINDINGS.json','PRIOR_FAILURES_AND_QUALIFICATIONS.json','SOURCE_REREAD.json','PREFREEZE_MANIFEST001.json','BIDIRECTIONAL_CLAIM_MAPS.json','CELL_DISPOSITIONS_160.json']},producer={name:read(P/name) for name in ['PREFREEZE_FAILURE001.json','INHERITED_QUALIFICATIONS.json','SOURCE_OMISSION_REREAD.json','FREEZE_044.json']},reader={name:read(R/name) for name in ['self_audit_events.json','initial_freeze.json','source_scope.json']},original_readings_hash_bound=True))
 for x in pins:assert sha(pathlib.Path(x['path']).read_bytes())==x['sha256']
 report=dict(status='NONBLIND_TECHNICAL_INTAKE_PASS',pins=pins,comparison_members=13,producer_prior_proposals=43,candidate=1,producer_claim_maps=67,reader_claim_maps=61,cells=160,quotes_ids_evidence_bindings=True,context_excluded=True,semantic_conclusions='comparator-attributed only',historical_chronology_authenticated=False,source489_unchanged=True,credit=0,admission=False,eligibility_change=False,canonical_writes=0,limitations=['Map correspondence semantics not independently adjudicated.','Inherited F01-F08/SA8 and P01/P02/P03 retained as attributed qualifications, not recertified.','Source489 is separately frozen before nonblind transition; no new independent source reading credit.'])
except Exception as e:
 fail.append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));report=dict(status='NONBLIND_TECHNICAL_INTAKE_FAILURE',pins=pins,failures=fail)
write('attempt001.json',dict(failures=fail,corrections=[]));write('report.json',report)
write('MANIFEST.json',dict(artifact_kind='DELEGATED490_NONBLIND_TECHNICAL_COMPARISON_INTAKE',files={p.name:sha(p.read_bytes()) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},credit=0,admission=False))
print(json.dumps(dict(status=report['status'],failures=fail,manifest_sha256=sha((O/'MANIFEST.json').read_bytes()))))
