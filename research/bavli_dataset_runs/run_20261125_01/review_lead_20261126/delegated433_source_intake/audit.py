import json,hashlib,types
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20b_20261203');JP=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261203_018/NEUTRAL_JOB.json');pins={};sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(Path(p).read_bytes())
def rd(p):pins[str(p)]=h(p);return json.loads(Path(p).read_text('utf-8-sig'))
def pin(p,v):assert h(p)==v,str(p);pins[str(p)]=v
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pin(D/'RECEIPT.final.json','65b132d47fb3b8f60fcc0d9968f845a49a04ef4ce57b78264284605d62855024');receipt=rd(D/'RECEIPT.final.json')
for n,v in receipt['artifacts'].items():pin(D/n,v)
for n in ['FREEZE.initial.json','FREEZE.final.json','FREEZE.final002.json']:
 for f,v in rd(D/n)['files'].items():pin(D/f,v)
pin(JP,'9a6ef09be2896df3c5e8d41f2cd2e527c92869be47327faccc73e253408f7001');j=rd(JP)
for x in j['common_documents']+[j['source'],j['native_validator'],j['original_source_schema']]:pin(x['path'],x['sha256'])
m=types.ModuleType('native433');m.__file__=j['native_validator']['path'];exec(compile(Path(m.__file__).read_bytes(),m.__file__,'exec'),m.__dict__);m.HERE=Path(j['common_documents'][1]['path']).parent;src=rd(j['source']['path']);segs={}
for i,page in enumerate(src['text']):
 for k,t in enumerate(page):
  sid='seg_'+sha(f'Taanit|{src["versionTitle"]}|{i}|{k}'.encode())[:20];segs[sid]=dict(id=sid,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text=t,text_sha256=sha(t.encode()),source_index=[i,k])
for r in j['source_coordinate_manifest']:assert all(segs[r['id']][k]==v for k,v in r.items())
core={r['id'] for r in j['source_coordinate_manifest']};p=rd(D/'READING.initial.json');s=m.empty();stages=[];quotes=0
for n in ['READING.initial.json','ERRATA.001.json','ERRATA.002.json']:
 q=rd(D/n)
 for r in q['records']:
  for e in r['evidence']:
   t=segs[e['segment_id']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t) and t[e['start_char']:e['end_char']]==e['quote'];quotes+=1
 s=m.validate_apply(s,q,segs,p);active={r['id']:r for r in s['records'] if r['release_state']=='valid'};cells={(c['segment_id'],c['layer']):c for c in s['coverage']};assert len(cells)==160 and set(cells)=={(sid,l) for sid in core for l in j['required_layers']}
 for key,c in cells.items():
  assert c['rationale'] and c['extraction_state']=='completed'
  if key[1]!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in active.values() if r['layer']==key[1] and any(e['segment_id']==key[0] for e in r['evidence'])}
 for r in active.values():
  assert set(r['links'])<=set(active);ct=r['content']
  if r['layer']=='attributions':assert ct['scope'] in active and ct['scope'] in r['links']
  if r['layer']=='positions':assert ct['claim_id'] in r['links'] and (not ct['question_id'] or ct['question_id'] in r['links'])
  if r['layer']=='edges':assert {ct['source_id'],ct['target_id']}<=set(r['links'])
 stages.append(dict(file=n,sha256=h(D/n),submitted_records=len(q['records']),supersessions=[dict(new=r['id'],old=r['supersedes']) for r in q['records'] if r.get('supersedes')],active_records=len(active),state_sha256=sha(m.encoded(s))))
assert stages[0]['active_records']==496 and len(active)==553;v=rd(D/'VALIDATION.final003.txt');assert sha(m.encoded(s))==v['state_sha256']==receipt['validation_state_sha256'];assert sum(r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence']) for r in active.values())==94
exp=rd(D/'EXPOSURE.final.json');assert exp['core_refs']==j['core_refs'];ctx=exp['context']['fully_reviewed_context'];assert len(ctx)==11 and not set(ctx)&set(j['core_refs']);assert ctx[-1]=='Taanit 27a:2'
# Reconstruct source-only2956 baseline using only source-ledger fields.
raw=rd(R/'delegated267_progress/progress.json');tracts=[{k:t[k] for k in ['tractate','source_pin','source_refs','probability_refs','endpoint_refs','frozen_plan_pin']} for t in raw['tractates']];del raw
ledger={(t['source_pin']['sha256'],ref) for t in tracts for ref in t['source_refs']};sh={t['tractate']:t['source_pin']['sha256'] for t in tracts}
for n in [278,284,291,304,317,318,324,326,335,356,359,384,388,389,395,412,413,414]:
 path=R/(f'delegated{n}_source_intake' if n==414 else f'delegated{n}_intake')/'audit.json';raw=rd(path);rows=raw.get('readings',[raw]);refsnew=[ref for row in rows for ref in row['new_source_refs']];del raw
 for ref in refsnew:ledger.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
plans={(t['source_pin']['sha256'],ref) for t in tracts for ref in set(t['probability_refs'])|set(t['endpoint_refs'])};assert len(ledger)==2956
plan=next(t for t in tracts if t['tractate']=='Taanit');pin(plan['frozen_plan_pin']['path'],plan['frozen_plan_pin']['sha256']);assert plan['source_pin']['sha256']==j['source']['sha256'];overlap=[r for r in j['core_refs'] if (j['source']['sha256'],r) in ledger];new=[r for r in j['core_refs'] if r not in overlap];prob=[r for r in new if r in plan['probability_refs']];end=[r for r in new if r in plan['endpoint_refs']];outside=sorted(set(new)-set(prob)-set(end))
zeros=[dict(ref=segs[c['segment_id']]['ref'],cell=c,technical_disposition='EXPLICIT_SOURCE_READER_ZERO_RATIONALE_PRESERVED_NO_NEW_SEMANTIC_ADJUDICATION') for c in s['coverage'] if not c['record_ids']]
save('ZERO_INVENTORY.json',zeros);save('ADDITIVE_HISTORY.json',dict(stages=stages,self_audits=[rd(D/'SELF_AUDIT.001.json'),rd(D/'SELF_AUDIT.002.json')],mapping=rd(D/'ID_MAPPING.001.json'),failures=[rd(D/'FAILURE.001.json'),rd(D/'FAILURE.002.json')],authoritative_validation=v,prior_validation_files_preserved=True,original496_records_immutable=True))
save('audit.json',dict(kind='delegated433_source_only_technical_intake',status='PASS_TECHNICAL_ONLY',core_refs=j['core_refs'],source_sha256=j['source']['sha256'],initial_records=496,active_records=553,core_claim_occurrences=94,unique_proposition_count_claim=False,cells=160,exact_quote_instances=quotes,own_native_stages=stages,native_scope='Own pinned validate_apply initial plus two additive errata in empty isolated state; common schema path only, no production job or submit.',zero_cell_count=len(zeros),exposure=exp,fully_reviewed_context=ctx,actual_declared_read_count=31,incidental_display=exp['context']['incidentally_displayed'],continuation_limit='Immediate continuation through27a2 only. Later Mishnah elaboration is not fully reviewed; incidental27a3–4 is not reviewed context. Context gives no extra core credit.',provenance='Existing technical reviewer, not a fresh blind semantic reader. Reader start20:02:12UTC/final20:15:07UTC are attributed reader/lane declarations, not platform telemetry. Authority notice hash only is declared; contents not inspected, no retroactive authorization inference.',baseline_source_union=2956,baseline_source_plan=len(ledger&plans),baseline_source_outside_plan=len(ledger-plans),prior_source_overlap_refs=overlap,new_source_refs=new,new_probability_refs=prob,new_endpoint_refs=end,new_outside_plan_refs=outside,recommended_unique_source_credit=len(new),recommended_source_union=2956+len(new),recommended_source_plan=len(ledger&plans)+len(set(prob)|set(end)),recommended_source_outside_plan=len(ledger-plans)+len(outside),credit_awarded_here=0,comparison_credit=0,context_credit=0,canonical_writes=0,admission=False,eligibility_change=False,missing_pins=[],limits=['All freezes/pins, source coordinates, exact evidence, native graph/active dependency closure, reverse160coverage, primary partitions and tails checked. No semantic rereview or scholarly certification.','Two authoring transport/decoding failures preserved; misleading initial-only VALIDATION.final.txt is historical, final003 alone supplies final acceptance hash.','Errata supersessions/additions remain explicit, no count-to-unique-proposition inference.','Current producer/comparison and parent mixed freeze packet not accessed; no authority contents opened.','Recommendation only; root acceptance required.']))
for f,v in pins.items():assert h(f)==v
save('INPUT_HASHES.json',pins);save('MANIFEST.json',dict(kind='immutable_delegated433_source_intake',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}));print('PASS',h(O/'MANIFEST.json'),h(O/'audit.json'),len(new),len(prob),len(end),len(outside),len(ledger&plans),len(ledger-plans))
