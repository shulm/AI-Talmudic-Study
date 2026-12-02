import json,hashlib,re
from pathlib import Path
from jsonschema import Draft202012Validator
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/readiness_20261202_01');pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
for path,h in [('producer_r1/PROPOSAL.json','5033715aca54943e7c57f88624532082e2d603602406a8201f26a79cf03a8731'),('source_reader/SOURCE_ONLY_READING.json','5447541cede393f948fd5c012564ddf3c0d1673f508131dbe34a3993a9c28e62'),('producer_r1/PRODUCTION_OBSERVATIONS.json','5811de26e83f54dedc95401c6ffa5cb2ec02add18afec4576efed5ad1c22d604'),('comparator/R1_FINAL_ADJUDICATION.json','02f6abaaab0464267cc086241689f8510b6613931bae35e44c7b7ccd66d638f4')]:pin(D/path,h)
freezes={}
for folder,name in [('producer','FREEZE.json'),('producer_r1','FREEZE.json'),('comparator','FREEZE.json'),('comparator','R1_FREEZE.json')]:
 mf=rd(D/folder/name);freezes[folder+'/'+name]=mf
 for p,h in mf['files'].items():pin(D/folder/p,h)
source=rd(D/'source_reader/SOURCE_ONLY_READING.json');sf=rd(D/'source_reader/FREEZE_RECEIPT.json');pin(sf['reading_path'],sf['reading_sha256']);j=rd(D/'NEUTRAL_JOB.json');assert pins[str(D/'NEUTRAL_JOB.json')]==source['neutral_job_sha256'];pin(j['source']['path'],j['source']['sha256']);rawsource=rd(j['source']['path']);raw=rawsource['text'];sid={}
for pi,page in enumerate(raw):
 for si,t in enumerate(page):sid['seg_'+hh('|'.join(['Bekhorot',rawsource['versionTitle'],str(pi),str(si)]).encode())[:20]]=(f'Bekhorot {pi//2+1}{"a" if pi%2==0 else "b"}:{si+1}',t)
def txt(ref):
 ma=re.fullmatch(r'Bekhorot (\d+)([ab]):(\d+)',ref);assert ma;return raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1]
for z in source['common_documents']:pin(z['path'],z['sha256'])
for z in j['core_segments']:assert sid[z['segment_id']][0]==z['ref'] and hh(txt(z['ref']).encode())==z['text_sha256']
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'quote','start_char','end_char'}<=set(x):
   t=txt(x['ref']) if x.get('ref') else sid[x['segment_id']][1];assert t[x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(source);assert len(source['readings'])>=20;core_readings=[x for x in source['readings'] if x['core']];assert len(core_readings)==20 and {x['ref'] for x in core_readings}==set(j['core_refs']);source_quotes=quotes
readids={x['id'] for x in source['readings']};assert len(readids)==len(source['readings'])
for rel in source['relations']:assert rel['source'] in readids and rel['target'] in readids
claims={c['id']:c for r in source['readings'] for c in r['claims']};coreclaims={c['id'] for r in core_readings for c in r['claims']};assert len(coreclaims)==71
proposal=rd(D/'producer_r1/PROPOSAL.json');initial=rd(D/'producer/PROPOSAL.json');pr={x['id']:x for x in proposal['records']};ir={x['id']:x for x in initial['records']};schema=rd(next(x['path'] for x in source['common_documents'] if x['path'].endswith('schema.json')));Draft202012Validator(schema).validate(proposal);assert len(pr)==226 and len(ir)==210;walk(proposal)
for r in pr.values():
 assert all(k in pr for k in r['links']);c=r['content']
 if r['layer']=='positions':assert pr[c['claim_id']]['layer']=='claims' and (c.get('question_id') is None or pr[c['question_id']]['layer']=='questions')
 if r['layer']=='edges':
  allowed={'structure'} if c['relation']=='continuation' else {'claims','utterances','questions','positions'};assert pr[c['source_id']]['layer'] in allowed and pr[c['target_id']]['layer'] in allowed
layers={'structure','utterances','claims','attributions','questions','positions','edges','reconciliation'};assert len(proposal['coverage'])==160 and {(sid[c['segment_id']][0],c['layer']) for c in proposal['coverage']}=={(ref,l) for ref in j['core_refs'] for l in layers};zero=[]
for c in proposal['coverage']:
 assert c['rationale'] and c['extraction_state']=='completed';assert bool(c['record_ids'])==(c['extraction_result']=='records_found')
 for k in c['record_ids']:assert k in pr and (c['layer']=='reconciliation' or pr[k]['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in pr[k]['evidence'])
 if not c['record_ids']:zero.append([sid[c['segment_id']][0],c['layer'],c['rationale']])
for ref in j['core_refs']:
 spans=sorted((e['start_char'],e['end_char']) for r in pr.values() if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if sid[e['segment_id']][0]==ref);end=0
 for start,stop in spans:assert start==end;end=stop
 assert end==len(txt(ref))
assert set(proposal['open_tails'])=={r['id'] for r in pr.values() if r['layer']=='structure' and r['content']['boundary']!='closed'}
comp=rd(D/'comparator/COMPARISON.json');r1=rd(D/'comparator/R1_COMPARISON.json');final=rd(D/'comparator/R1_FINAL_ADJUDICATION.json')
for p,h in comp['input_hashes'].items():pin(D/p,h)
assert {x['reader_claim_id'] for x in comp['claim_mapping']}==set(claims)
for x in comp['claim_mapping']:assert x['original_reader_proposition']==claims[x['reader_claim_id']]['proposition'] and all(k in ir for k in x['producer_ids']) and x['assessment']
assert len(comp['relation_mapping'])==len(source['relations'])==19
for rm in comp['relation_mapping']:
 assert any(all(rel.get(k)==v for k,v in rm['reader_relation'].items()) for rel in source['relations']);assert all(k in ir for k in rm['producer_ids']) and rm['assessment']
observations=rd(D/'producer_r1/PRODUCTION_OBSERVATIONS.json')['observations'];assert len(observations)==160 and all(x['observation'] for x in observations)
assert len(comp['cell_matrix'])==160 and {(x['ref'],x['layer']) for x in comp['cell_matrix']}=={(ref,l) for ref in j['core_refs'] for l in layers}
for x in comp['cell_matrix']:assert x['assessment'] and x['original_observation'] and all(k in ir for k in x['producer_ids'])
assert len(comp['discrepancies'])==len(r1['resolutions'])==9
for x in r1['resolutions']:
 assert x['initial_defect'] in {z['id'] for z in comp['discrepancies']}
 for r in x['checked_records']:assert r==pr[r['id']]
assert len(r1['zero_cells'])==len(zero)==41
lineage=rd(D/'producer_r1/LINEAGE_CORRECTION_RECEIPT.json');mapping=lineage['correct_initial_to_r1_mapping'];assert set(mapping)==set(ir) and len(mapping)==210 and all(k in pr for k in mapping.values());assert set(pr)-set(mapping.values())==set(lineage['new_r1_record_ids']) and len(lineage['new_r1_record_ids'])==16
for key in ['original_lineage','semantic_proposal_unchanged']:pin(lineage[key]['path'],lineage[key]['sha256'])
assert final['verdict']=='ACCEPT_PARTIAL_WITH_EXCEPTIONS';assert final['proposal_sha256']==pins[str(D/'producer_r1/PROPOSAL.json')];assert sf['frozen_utc']<freezes['producer/FREEZE.json']['utc']<comp['created_utc']<freezes['producer_r1/FREEZE.json']['utc']<final['utc']
meta={n:rd(D/n) for n in ['ACTUAL_START.json','SOURCE_INTAKE.json','DETACHED_FREEZES_VERIFIED.json','EXACT_PROMOTION_REQUEST.json']};tech=Path('F:/Sefaria_QA/readiness_capacity_refresh_20261202/BEKHOROT_PROMOTION_TECHNICAL_001.json');pin(tech,'2fe4bd7fb5cd0b2261431c6bb2258d8ab0428645dc65f060dc8b94267cc26623');rd(tech)
old=rd(R/'delegated267_progress/progress.json');sl={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};cl={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake','delegated317_intake','delegated318_intake']:
 a=rd(R/name/'audit.json')
 for row in a.get('readings',[a]):
  for ref in row['new_source_refs']:sl.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
for name in ['delegated268_intake','delegated272_intake','delegated290_intake','delegated293_intake','delegated306_intake','delegated314_intake']:
 a=rd(R/name/'audit.json')
 for ref in a['new_comparison_coordinates']:cl.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
assert len(sl)==2735 and len(cl)==1581
sdup=[r for r in j['core_refs'] if (j['source']['sha256'],r) in sl];cdup=[r for r in j['core_refs'] if (j['source']['sha256'],r) in cl];sn=[r for r in j['core_refs'] if r not in sdup];cn=[r for r in j['core_refs'] if r not in cdup];plan=next(t for t in old['tractates'] if t['tractate']=='Bekhorot');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256'])
out={'kind':'delegated324_global_bekhorot_source_comparison_intake','status':'PASS_BOUNDED_SOURCE_INVENTORY_AND_COMPARISON_WITH_LIMITS','core_refs':j['core_refs'],'source_core_readings':20,'source_relations':len(source['relations']),'source_core_claims':71,'source_total_claims':len(claims),'source_quote_occurrences':source_quotes,'total_source_plus_proposal_quote_occurrences':quotes,'producer_records':226,'producer_cells':160,'producer_zeroes':zero,'repairs_checked':9,'lineage_keys':210,'lineage_additions':16,'source_duplicate_refs':sdup,'comparison_duplicate_refs':cdup,'new_source_refs':sn,'new_comparison_coordinates':cn,'recommended_source_credit':len(sn),'recommended_comparison_credit':len(cn),'baseline_source_union':2735,'recommended_source_union':2735+len(sn),'baseline_mapped_comparison_union':1581,'recommended_mapped_comparison_union':1581+len(cn),'recommended_reported_comparison_total':1587+len(cn),'probability_membership_refs':[r for r in j['core_refs'] if r in plan['probability_refs']],'endpoint_membership_refs':[r for r in j['core_refs'] if r in plan['endpoint_refs']],'outside_plan_refs':[r for r in j['core_refs'] if r not in set(plan['probability_refs'])|set(plan['endpoint_refs'])],'chronology':'Declared timestamps ordered sourcefreeze<producerfreeze<comparison<r1freeze<finaladjudication; hash binding verified, chronology not externally attested','final_adjudication_preserved':final,'initial_disagreements_preserved':comp['discrepancies'],'source_limits':source['reconciliation'],'limits':['Initial source artifact is narrative grouped reading, not160typed coverage cells; empty questions use global rationale and sparse relations lack per-core zero-edge ledger. Source typed addendum pending and not presumed.','Source reading credit is bounded source-coordinate evidence, not typed all8 completeness. Producer r1 typed schema/graph/FKs/partitions/tails and160cells checked separately.','Nine repair resolutions checked mechanically against exact records; semantics and native37+r1 replay attributed comparator/coordinator, not replayed here.','Original lineage16fictitious prior-ID defect preserved; append-only receipt210real mappings+16additions checked.','Reader nonexposure and fork provenance are declarations/parent reports, not independent telemetry.','No promotion, admission, eligibility or scholarly certification; context0credit.'],'promotion':False,'admission':False,'eligibility_change':False,'credit_awarded_here':0}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({'source_new':len(sn),'comparison_new':len(cn),'source_dup':sdup,'comparison_dup':cdup,'quotes':quotes,'pins':len(pins)}))
