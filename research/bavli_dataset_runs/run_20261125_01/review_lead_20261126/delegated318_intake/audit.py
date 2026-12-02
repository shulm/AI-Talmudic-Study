import json,hashlib,re
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/review_megillah_next20_20261202');N=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L06/readiness_20261202');pins={};hh=lambda b:hashlib.sha256(b).hexdigest()
def rd(p):
 p=Path(p);pins[str(p)]=hh(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):
 p=Path(p);assert hh(p.read_bytes())==h,str(p);pins[str(p)]=h
for filename,h in [('SOURCE_ONLY_FREEZE_MANIFEST.json','6fd27f38be24c182af812aceb10f11375ec7c919743dbaccf22b19e58411efd6'),('SOURCE_ONLY_FREEZE_MANIFEST_CORRECTED.json','34173a4b763f916c29f74c8e0e44048ee47df1bf62301e97502785280335bbd8')]:
 pin(D/filename,h)
 for z in rd(D/filename)['files']:pin(z['path'],z['sha256']);assert Path(z['path']).stat().st_size==z['bytes']
pin(N/'NEUTRAL_MEGILLAH_NEXT20_JOB.json','7cdf62831af7ba6b5345ed780b38e55f0c671c710802f0c9b298ab3bbed84da2');j=rd(N/'NEUTRAL_MEGILLAH_NEXT20_JOB.json');a=rd(D/'SOURCE_ONLY_INVENTORY.json');b=rd(D/'SOURCE_ONLY_INVENTORY_CORRECTED.json');pin(j['source']['path'],j['source']['sha256']);assert j['source']['sha256']=='1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87';raw=rd(j['source']['path'])['text'];assert b['neutral_job_sha256']==pins[str(N/'NEUTRAL_MEGILLAH_NEXT20_JOB.json')] and b['source']==j['source']
changed=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)];assert set(changed)=={'passes','correction_record','explicit_zeroes','dispatch_and_exposure_provenance'};assert a['records']==b['records'];assert len(b['records'])==20 and [x['ref'] for x in b['records']]==j['core_refs'];assert set(j['minimum_context_refs'])<=set(b['context_read_refs']);assert len(b['passes'])==8 and {x['pass'] for x in b['passes']}==set(range(1,9));assert all(x['name'] and x['result'] for x in b['passes'])
def text(ref):
 ma=re.fullmatch(r'Megillah (\d+)([ab]):(\d+)',ref);assert ma;return raw[2*(int(ma[1])-1)+(ma[2]=='b')][int(ma[3])-1]
for x in j['core_coordinates']:assert raw[x['source_index'][0]][x['source_index'][1]]==text(x['ref']) and hh(text(x['ref']).encode())==x['text_sha256']
evidence=[]
def walk(x,path=''):
 if isinstance(x,dict):
  if {'quote','source_index','start','end','ref'}<=set(x):
   t=text(x['ref']);assert raw[x['source_index'][0]][x['source_index'][1]]==t and t[x['start']:x['end']]==x['quote'];assert hh(t.encode())==x['text_sha256'];evidence.append({'path':path,'ref':x['ref'],'start':x['start'],'end':x['end'],'quote_sha256':hh(x['quote'].encode())})
  for k,v in x.items():walk(v,path+'/'+k)
 elif isinstance(x,list):
  for n,v in enumerate(x):walk(v,path+'/'+str(n))
walk(b)
for r in b['records']:
 assert r['scope']=='core' and r['core_evidence']['ref']==r['ref'];e=r['core_evidence'];assert e['start']==0 and e['end']==len(text(r['ref']))
 for k in ['structure','claim_and_conditions','attribution_and_transmission','first_reading','continuation_correction_or_qualification','supported_relations','omission_guard']:assert k in r and r[k]
provenance={n:rd(N/n) for n in ['ACKNOWLEDGED_ROLES.json','ACTUAL_STARTS.json','SOURCE_FREEZE_INTEGRITY.json']}
old=rd(R/'delegated267_progress/progress.json');ledger={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['source_refs']};assert len(ledger)==2616
for name in ['delegated278_intake','delegated284_intake','delegated291_intake','delegated304_intake']:
 z=rd(R/name/'audit.json');rows=z['readings'] if 'readings' in z else [z]
 for row in rows:
  for ref in row['new_source_refs']:ledger.add((next(t['source_pin']['sha256'] for t in old['tractates'] if ref.startswith(t['tractate']+' ')),ref))
assert len(ledger)==2695;overlap=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in overlap];plan=next(t for t in old['tractates'] if t['tractate']=='Megillah');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);prob=[r for r in j['core_refs'] if r in plan['probability_refs']];end=[r for r in j['core_refs'] if r in plan['endpoint_refs']]
out={'kind':'delegated318_source_only_inventory_intake','status':'PASS_BOUNDED_NARRATIVE_SOURCE_INVENTORY_WITH_SCHEMA_LIMITS','core_refs':j['core_refs'],'source_hash':j['source']['sha256'],'core_records':20,'evidence_span_occurrences_verified':len(evidence),'evidence_coordinates':evidence,'eight_declared_passes':b['passes'],'correction_changed_top_fields':changed,'original_semantic_records_unchanged':True,'explicit_zeroes_preserved':b['explicit_zeroes'],'provenance_artifacts':provenance,'source_exposure_declaration':b['dispatch_and_exposure_provenance'],'schema_applicability':'Neutral job requests a source-only inventory, not production-schema JSON. Artifact supplies20narrative per-ref records and eight global pass declarations. It is not160typed coverage cells, atomic records, a typed graph or primary-structure partition ledger. Those properties are not claimed or mechanically certified.','gaps_and_limits':['No per-ref eight-layer coverage matrix or per-layer zero dispositions; global zeroes mix textual claims with self-reported access/actions.','Questions/positions/utterances and relation endpoints are prose rather than separately typed records/FKs; no typed graph, active-tail or record-supersession validation applicable.','Full-segment source evidence covers every core exactly; this does not establish semantic segmentation or scholarly completeness.','Scope requires no automatic rejection merely for differing schema; recommend only bounded source-reading coordinate credit, not standard all8typed-production completeness.','Parent fork:none/start report is attributed parent evidence, not independent platform telemetry; reader nonexposure remains self-declaration.','Prior comparator context16of20 is not accepted core-credit evidence and was not used for deduplication.','No producer/comparator output or PARENT_DETACHED_VERIFICATION read; no semantic reread or production replay.'],'prior_source_union':2695,'prior_source_overlap_refs':overlap,'new_source_refs':new,'recommended_unique_source_credit':len(new),'recommended_source_union':2695+len(new),'probability_membership_refs':prob,'endpoint_membership_refs':end,'outside_original_plan_refs':sorted(set(j['core_refs'])-set(plan['probability_refs'])-set(plan['endpoint_refs'])),'context_only_refs':sorted(set(b['context_read_refs'])-set(j['core_refs'])),'context_credit':0,'comparison_credit':0,'credit_awarded_here':0,'admission':False,'semantic_certification':False,'eligibility_change':False}
(O/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(json.dumps({'spans':len(evidence),'new':len(new),'overlap':overlap,'prob':len(prob),'end':len(end),'context':len(out['context_only_refs'])}))
