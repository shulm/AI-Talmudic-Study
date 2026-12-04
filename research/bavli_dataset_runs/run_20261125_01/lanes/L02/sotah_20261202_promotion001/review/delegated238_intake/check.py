from pathlib import Path
import json,hashlib,jsonschema
O=Path(__file__).parent; R=O.parent; hashes={}; global_checks=[]
def sha(p):
 p=Path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); hashes[str(p)]={'sha256':h,'bytes':len(b)}; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def check(out,name,value,detail=None): out.append(dict(check=name,passed=bool(value),detail=detail))
def manifest(out,d,name,expected=None):
 if expected: check(out,'manifest supplied pin',sha(d/name)==expected)
 m=read(d/name)
 for n,h in m.get('files',m.get('artifacts',{})).items(): check(out,'frozen '+n,sha(d/n)==h)
 return m
manifest(global_checks,R/'delegated199','hash_manifest.json')
audit=read(R/'delegated199/audit.json'); previous={t['tractate']:set(t['source_refs']) for t in audit['tractates']}
check(global_checks,'accepted199 exact source union2505',sum(map(len,previous.values()))==2505)
intake204=read(R/'HORAYOT204_READING_INTAKE_210.json'); manifest(global_checks,R/'delegated204','freeze_manifest.json',intake204['freeze_sha256'])
j204=read(R/'jobs/bavli_horayot_next204.json'); check(global_checks,'204 prior disjoint',not(previous['Horayot']&set(j204['core_refs'])))
previous['Horayot'].update(j204['core_refs']); check(global_checks,'positive accepted prior2525 union',sum(map(len,previous.values()))==2525)
schema=read(R/'source_only_common/schema.json'); results=[]
runner=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1/runner.py'); runner_hash=sha(runner)
for tract,n,pin in [('Sotah',228,'7d7d949e0ae4dd7a3d904dbf9a1e7da7d134258784df854bafcad170d2f701e6'),('Horayot',229,'5b3f3bf5e6efe880f876375542a9ff8a6d5555396bd592fff643e54b8379d989'),('Arakhin',230,'b9146bdf554b7adce58d8ada8f50c7550c7764ce58acd1db28e174c8f6e40127')]:
 checks=[]; d=R/f'delegated{n}_source'; m=manifest(checks,d,'immutable_manifest.json',pin); jp=R/f'jobs/bavli_{tract.lower()}_next{n}.json'; j=read(jp); p=read(d/'reading.json'); exposure=read(d/'exposure.json')
 check(checks,'job exact pin',sha(jp)==m.get('job_sha256',exposure.get('job_sha256')))
 correction_pins={228:('immutable_manifest.v2.json','a5f870445b0583c9c277e4696ec8d2db3643fd83b5d36f832f9e4ad3d84b6b73','379e5b14066e0bb6c9ccc38cbebd65fbf77729863d456d2de32f6cc09999d91b'),229:('immutable_manifest.json','cc04711c1995b8564d7d32fb95fe5b052ae8833da2655b4200c2fd37674d7f52','7ee3d4ff12848ac7839b19c53c59d0476f75a540611770cdb61af1f2a25dc073'),230:('immutable_manifest.json','c6d9d7756039b8ed4aea8418759f03950fa020196630ec2959827ca68b3b77a1','1e80a3b8212caca06507566df1498f16b2a1a295c1c97706e9289797578be7c6')}
 cd=R/f'delegated{n}_source_correction'; mn,mh,rh=correction_pins[n]; manifest(checks,cd,mn,mh)
 original=p; corrected_path=cd/('reading.json' if n==230 else 'reading.v2.json'); p=read(corrected_path); check(checks,'corrected reading exact pin',sha(corrected_path)==rh)
 removed={228:{'s228.edges.91'},229:set(),230:{'blind230.e2b','blind230.e5c'}}[n]
 expected_records=[x for x in original['records'] if x['id'] not in removed]
 check(checks,'exact authorized record deletion only',p['records']==expected_records)
 expected_coverage=[]
 for c in original['coverage']:
  c=dict(c); c['record_ids']=[i for i in c['record_ids'] if i not in removed]
  if not c['record_ids'] and c['extraction_result']=='records_found': c['extraction_result']='none_found_after_pass'
  if n==228 and c['segment_id']=='Sotah 4b:1' and c['layer']=='edges': c['rationale']+=' Version 2 removes invalid question-to-question continuation edge; other source-backed records remain.'
  expected_coverage.append(c)
 check(checks,'coverage only removed IDs/result delta',p['coverage']==expected_coverage)
 check(checks,'all other reading metadata identical',{k:v for k,v in p.items() if k not in ('records','coverage','open_tails')}=={k:v for k,v in original.items() if k not in ('records','coverage','open_tails')})
 if n==229:
  u=read(cd/'uncertainty_metadata.json'); check(checks,'original prose uncertainties preserved verbatim',u['preserved_verbatim_original_open_tails']==original['open_tails'])

 check(checks,'source exact pin',sha(j['source']['path'])==j['source']['sha256']==p['source_sha256'])
 prior_tract=next(t for t in audit['tractates'] if t['tractate']==tract)
 check(checks,'prior source union same source version',prior_tract['source_pin']['sha256']==p['source_sha256'])
 for common in j['common_documents']: check(checks,'common '+Path(common['path']).name,sha(common['path'])==common['sha256'])
 check(checks,'schema and protocol pins',p['schema_sha256']==sha(R/'source_only_common/schema.json') and p['protocol_sha256']==sha(R/'source_only_common/PROTOCOL.md'))
 errors=[e.message for e in jsonschema.Draft202012Validator(schema).iter_errors(p)]; check(checks,'JSON schema',not errors,errors)
 src=read(j['source']['path']); texts={f'{tract} {i//2+1}{"a" if i%2==0 else "b"}:{k+1}':t for i,page in enumerate(src['text']) for k,t in enumerate(page)}
 cores=set(j['core_refs']); context=set(exposure['context_only_refs']); cells=[(c['segment_id'],c['layer']) for c in p['coverage']]; layers={'structure','utterances','claims','attributions','positions','questions','edges','reconciliation'}
 check(checks,'20 exact cores and160 unique complete cells',len(cores)==20 and len(cells)==len(set(cells))==160 and set(cells)=={(r,l) for r in cores for l in layers} and all(c['extraction_state']=='completed' for c in p['coverage']))
 check(checks,'context-only disjoint and exposure cores',not(cores&context) and cores==set(exposure['core_refs']))
 check(checks,'job source coordinates',all(texts[c['ref']]==src['text'][c['source_index'][0]][c['source_index'][1]] and hashlib.sha256(texts[c['ref']].encode()).hexdigest()==c['text_sha256'] for c in j['source_coordinates']))
 recs={r['id']:r for r in p['records']}; check(checks,'unique record IDs',len(recs)==len(p['records']))
 badspans=[]
 for r in recs.values():
  for e in r['evidence']:
   if e['segment_id'] not in texts or not 0<=e['start_char']<e['end_char']<=len(texts[e['segment_id']]) or texts[e['segment_id']][e['start_char']:e['end_char']]!=e['quote']: badspans.append([r['id'],e])
 check(checks,'exact Unicode codepoint spans',not badspans,badspans)
 bad=[]; superseded=set(); succ={}
 for r in recs.values():
  old=r.get('supersedes')
  if old:
   if old not in recs or old==r['id'] or recs[old]['layer']!=r['layer'] or old in succ: bad.append(['supersession',r['id'],old])
   superseded.add(old); succ[old]=r['id']
 for i in succ:
  seen=set(); cur=i
  while cur in succ:
   if cur in seen: bad.append(['cycle',i]); break
   seen.add(cur); cur=succ[cur]
 active=set(recs)-superseded
 for r in recs.values():
  c=r['content']; deps=list(r['links'])
  if r['layer']=='positions':
   for k,l in [('claim_id','claims'),('question_id','questions')]:
    if c[k]:
     deps.append(c[k])
     if c[k] not in recs or recs[c[k]]['layer']!=l: bad.append(['position',r['id'],k])
  if r['layer']=='edges':
   endpoints=[c['source_id'],c['target_id']]; deps+=endpoints
   allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'}
   if any(i not in recs or recs[i]['layer'] not in allowed for i in endpoints): bad.append(dict(kind='typed_edge',record_id=r['id'],relation=c['relation'],endpoints=[{'id':i,'layer':recs[i]['layer'] if i in recs else None} for i in endpoints],allowed_layers=sorted(allowed)))
  if any(i not in recs or (r['id'] in active and i not in active) for i in deps): bad.append(['dependency',r['id']])
 check(checks,'typed endpoints links supersession active graph',not bad,bad)
 cbad=[]
 for c in p['coverage']:
  for i in c['record_ids']:
   if i not in active or (c['layer']!='reconciliation' and recs[i]['layer']!=c['layer']) or not any(e['segment_id']==c['segment_id'] for e in recs[i]['evidence']): cbad.append([c['segment_id'],c['layer'],i])
  if (c['extraction_result']=='records_found')!=bool(c['record_ids']): cbad.append(['result',c['segment_id'],c['layer']])
 check(checks,'coverage IDs types evidence and result',not cbad,cbad)
 parts=[]
 for ref in cores:
  spans=sorted((e['start_char'],e['end_char']) for i,r in recs.items() if i in active and r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref)
  if not spans or spans[0][0]!=0 or spans[-1][1]!=len(texts[ref]) or any(a[1]!=b[0] for a,b in zip(spans,spans[1:])): parts.append([ref,spans])
 check(checks,'20 exact primary partitions',not parts,parts)
 expected_tails={i for i,r in recs.items() if i in active and r['layer']=='structure' and r['content']['boundary']!='closed'}
 check(checks,'exact active open tails',set(p['open_tails'])==expected_tails and len(p['open_tails'])==len(set(p['open_tails'])),dict(actual=p['open_tails'],expected=sorted(expected_tails),missing=sorted(expected_tails-set(p['open_tails'])),unexpected=sorted(set(p['open_tails'])-expected_tails)))
 evidence_refs={e['segment_id'] for r in recs.values() for e in r['evidence']}; check(checks,'all noncore record evidence declared context',evidence_refs-cores<=context,sorted(evidence_refs-cores-context))
 planpath=R/f'frozen_plans/bavli_{tract.lower()}.json'; plan=read(planpath); probability=set(); endpoint=set()
 check(checks,'original plan exact accepted pin',sha(planpath)==prior_tract['frozen_plan_pin']['sha256'])
 for b in plan['review_blocks']:
  refs={s['ref'] for s in b['spans']}
  if any('probability' in role for role in b['roles']): probability|=refs
  if any(role in ['opening_check','closing_check'] for role in b['roles']): endpoint|=refs
 planned=probability|endpoint; overlap=cores&previous[tract]; new=cores-previous[tract]
 ok=all(x['passed'] for x in checks+global_checks)
 results.append(dict(tractate=tract,status='PASS_MECHANICAL_SOURCE_ONLY' if ok else 'PENDING_EXCEPTIONS',checks=checks,core_refs=sorted(cores),prior_accepted_source_refs=sorted(previous[tract]),overlap_refs=sorted(overlap),new_refs=sorted(new),source_credit_recommended=len(new) if ok else 0,source_credit_awarded=0,probability_membership_refs=sorted(cores&probability),endpoint_membership_refs=sorted(cores&endpoint),original_plan_refs=sorted(cores&planned),outside_original_plan_refs=sorted(cores-planned),new_original_plan_refs=sorted(new&planned),new_outside_original_plan_refs=sorted(new-planned),context_only_refs=sorted(context),context_only_record_evidence_refs=sorted(evidence_refs-cores),record_count=len(recs),superseded_ids=sorted(superseded),exposure_claim={'blind':exposure.get('blind'),'producer_access':exposure.get('producer_access'),'verification_limit':'Reader declaration; technical intake does not independently certify exposure history or scholarly completeness.'}))
total=sum(x['source_credit_recommended'] for x in results)
out=dict(status='TECHNICAL_SOURCE_ONLY_INTAKE',global_checks=global_checks,readings=results,starting_source_union=2525,recommended_source_increment=total,proposed_source_union=2525+total,new_comparison_credit=0,full_admission=False,ml_eligible=False,mutating_reader_builders_run=0,originals_preserved=True,limitations=['No semantic completeness certification or producer comparison.','Targeted continuation membership intersections are not a new probability draw.','No ledger credit is awarded by this intake; root must adopt recommendation.'])
out['validator_contract']={'runner_path':str(runner),'runner_sha256':runner_hash,'method':'Inspected runner lines118-136; independently implemented checks only. Runner not executed. Schema-valid is distinct from typed graph and exact open-tail invariants.'}
out['conditional_unique_source_candidates']=sum(len(x['new_refs']) for x in results)
out['conditional_union_after_additive_repairs']=2525+out['conditional_unique_source_candidates']
out['historical_initial_repair_recommendation']='Preserve all initial files and046. Add source-only correction records with new IDs and explicit supersedes for invalid continuation edges, update dependent coverage/links as needed, and correct open_tails to active open structure IDs. Do not silently relabel relations without source judgment. Freeze additive successors and re-intake; original quote evidence is not invalidated by these typed metadata defects.'
out['recommended_new_plan_counts']={'original_plan':sum(len(x['new_original_plan_refs']) for x in results),'outside_original_plan':sum(len(x['new_outside_original_plan_refs']) for x in results)}
out['provenance236_sha256']=sha(R/'SESSION_PROVENANCE_OBSERVATION_236.json')
out['correction_itself_new_credit']=0
out['exposure_telemetry_limit']='Review-valid source-only artifact does not establish approved gate exposure telemetry; retain236 limitations. No producer semantic comparison, admission or eligibility; corrections themselves earn zero additional credit.'
check(global_checks,'initial234 receipt unchanged',sha(R/'delegated234_intake/RECEIPT.json')=='755c5d550d8947b6e375ba467e368125607c8feb9b15d8ce4f36f1679998e28e')
(O/'RECEIPT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8'); sha(O/'RECEIPT.json'); sha(O/'check.py')
(O/'HASH_MANIFEST.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf8')
print(json.dumps({'global_failures':[x for x in global_checks if not x['passed']],'readings':[{'tractate':x['tractate'],'status':x['status'],'credit':x['source_credit_recommended'],'overlap':x['overlap_refs'],'plan':len(x['original_plan_refs']),'outside':len(x['outside_original_plan_refs']),'failed':[c for c in x['checks'] if not c['passed']]} for x in results],'receipt':sha(O/'RECEIPT.json'),'manifest':sha(O/'HASH_MANIFEST.json')}))
