from pathlib import Path
import json,hashlib
O=Path(__file__).parent; R=O.parent; D=R/'delegated233_comparison'; hashes={}; checks=[]
def sha(p):
 p=Path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); hashes[str(p)]={'sha256':h,'bytes':len(b)}; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,v): checks.append({'check':n,'passed':bool(v)})
def manifest(d,name):
 m=read(d/name)
 for f,h in m.get('files',m.get('artifacts',{})).items(): ck('manifest '+str(d/f),sha(d/f)==h)
manifest(D,'hash_manifest.json'); manifest(R/'delegated228_source','immutable_manifest.json'); manifest(R/'delegated228_source_correction','immutable_manifest.v2.json')
pre=read(D/'presemantic_validation.json')
for p in pre['pins']: ck('original pin '+p['path'],sha(p['path'])==p['sha256'])
v=read(D/'verdict.json'); bind=read(D/'reader_correction_binding.json'); a=read(R/'delegated228_source/reading.json'); b=read(R/'delegated228_source_correction/reading.v2.json')
ck('v1 and v2 binding',sha(R/'delegated228_source/reading.json')==bind['original_reading_sha256'] and sha(R/'delegated228_source_correction/reading.v2.json')==bind['corrected_reading_sha256'] and sha(R/'delegated228_source_correction/immutable_manifest.v2.json')==bind['correction_manifest_sha256'])
ck('correction history exact',bind['correction_receipt']==read(R/'delegated228_source_correction/correction.v2.json') and b['records']==[x for x in a['records'] if x['id']!='s228.edges.91'])
prior238=read(R/'delegated238_intake/RECEIPT.json'); ck('accepted corrected technical intake binding',sha(R/'delegated238_intake/RECEIPT.json')=='7541963e218eb108ab4aa5737bb6d8017672f5cf0a73844c9308444b5d7ff2a9')
snapshot=read(next(x['path'] for x in pre['pins'] if x['sha256']==v['predicted_snapshot_sha256'])); pr={x['id']:x for x in snapshot['records']}; rr={x['id']:x for x in a['records']}
inputs=read(D/'comparison_inputs.json'); per=read(D/'per_ref_comparison.json'); maps=read(D/'all_reader_record_mappings.json'); job=read(R/'jobs/bavli_sotah_next228.json'); refs=set(job['core_refs'])
ck('exact20 core sets',len(refs)==20 and refs==set(pre['core_refs'])=={x['ref'] for x in inputs}=={x['ref'] for x in per})
cells=[(x['ref'],c['layer']) for x in per for c in x['cells']]; ck('160 unique layer cells',len(cells)==len(set(cells))==160)
ck('204 exact unique original record mappings',len(maps)==len({x['reader_record_id'] for x in maps})==len(rr)==204 and {x['reader_record_id'] for x in maps}==set(rr))
ck('36 claim mappings',len([x for x in maps if x['layer']=='claims'])==len([x for x in a['records'] if x['layer']=='claims'])==36)
ck('all mapped record IDs and layers',all(rr[x['reader_record_id']]['layer']==x['layer'] and all(i in pr for i in x['producer_record_ids']) for x in maps))
ck('comparison input record fields',all(all(r==rr[r['id']] for r in x['reader_records']) and all(all(pr[r['id']].get(k)==z for k,z in r.items()) and set(pr[r['id']])-set(r)<={'ml_eligible','release_state','review_state'} for r in x['producer_records']) for x in inputs))
ck('per-cell IDs and coverage',all(all(i in rr and rr[i]['layer']==c['layer'] for i in c['reader_record_ids']) and all(i in pr and pr[i]['layer']==c['layer'] for i in c['producer_record_ids']) and c['reader_coverage'] in a['coverage'] and any(all(z.get(k)==value for k,value in c['producer_coverage'].items()) and set(z)-set(c['producer_coverage'])<={'proposal_execution'} for z in snapshot['coverage']) for x in per for c in x['cells']))
src=read(job['source']['path']); texts={f'Sotah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,page in enumerate(src['text']) for j,t in enumerate(page)}; sid={x['source']['id']:x['ref'] for x in inputs}
inventory=read('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah/source_inventory.json'); sid.update({x['id']:x['ref'] for x in inventory})
ck('inventory text matches pinned source',all(x['text']==texts[x['ref']] for x in inventory))
def ev(e):
 ref=e.get('ref',sid.get(e.get('segment_id'),e.get('segment_id')))
 return ref in texts and texts[ref][e['start_char']:e['end_char']]==e['quote']
ck('input exact original source coordinates',all(texts[x['ref']]==x['source']['text']==src['text'][x['source']['source_index'][0]][x['source']['source_index'][1]] for x in inputs))
ck('all input record quotations offsets',all(ev(e) for x in inputs for r in x['reader_records']+x['producer_records'] for e in r['evidence']))
ck('per-ref source quotations',all(ev(x['exact_source_evidence']) for x in per))
findings=read(D/'findings.json'); ck('finding quotations',all(ev(e) for f in findings['findings'] for e in f['evidence']))
manifest(R/'delegated199','hash_manifest.json'); audit=read(R/'delegated199/audit.json'); prior=set().union(*(set(t['comparison_refs']) for t in audit['tractates'])); ck('199 mapped comparison1351',len(prior)==1351)
tamid=set(read(R/'delegated203/scope.json')['core_refs']); read(R/'TAMID203_COMPARISON_INTAKE_215.json'); horayot=set(read(R/'delegated223_intake/RECEIPT.json')['new20_refs']); read(R/'SCOPED_INTAKE_224.json'); checkpoint=read(R/'REVIEW_CHECKPOINT_226.json')
ck('subsequent accepted increments30Tamid20Horayot disjoint',len(tamid)==30 and len(horayot)==20 and not(prior&tamid) and not(prior&horayot) and not(tamid&horayot)); prior|=tamid|horayot
ck('226 mapped1401 plus six unenumerated',len(prior)==checkpoint['comparison_coordinates_mapped']==1401 and checkpoint['comparisons_reported_accepted']==1407 and checkpoint['comparison_coordinates_unmapped']==6)
overlap=refs&prior; new=refs-prior; ok=all(x['passed'] for x in checks)
out={'status':'PASS_TECHNICAL_COMPARISON_INTAKE' if ok else 'PENDING','checks':checks,'prior_accepted_Sotah_comparison_refs':sorted(r for r in prior if r.startswith('Sotah ')),'overlap_comparison_refs':sorted(overlap),'new_comparison_refs':sorted(new),'new_unique_comparison_recommended':len(new) if ok else 0,'credit_awarded_here':0,'reported_baseline':1407,'mapped_baseline':1401,'proposed_reported':1407+(len(new) if ok else 0),'proposed_mapped':1401+(len(new) if ok else 0),'historical_unmapped_unchanged':6,'source_union_pending_root238':2576,'new_source_credit':0,'delegated_semantic_verdict':v,'retained_reader_limitations':[f for f in findings['findings'] if f['id'] in ('S233-R02','S233-R03')],'correction_history':bind,'independent_scope':'Hashes, exact ref/cell/mapping inventories, record fields, source quotes/offsets and duplicate-credit accounting. No semantic reread or new replay.','limitations':['204 mappings preserve original record including removed edge;203 surviving corrected records unchanged.','R02 name expansion and R03 rationale status remain semantic limitations after mechanical correction.','Review completion credit is not producer approval. REWORK_TARGETED candidate only.','Review-valid reading does not establish approved exposure telemetry;236 limits retained.'],'admission':False,'eligibility':False,'originals_modified':False}
(O/'RECEIPT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8'); sha(O/'RECEIPT.json'); sha(O/'check.py'); (O/'HASH_MANIFEST.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf8')
print(json.dumps({'status':out['status'],'failed':[x for x in checks if not x['passed']],'overlap':sorted(overlap),'recommended':out['new_unique_comparison_recommended'],'receipt':sha(O/'RECEIPT.json'),'manifest':sha(O/'HASH_MANIFEST.json')}))
