from pathlib import Path
import json,hashlib,runpy,copy
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';P=L/'avodah_zarah/detached_20261203_023';Q=P.parent/'detached_20261203_024';C=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/avodah_zarah_next20_20261203');J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah');H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
reqpath=L/'audit/AZ_RECHECK024_20261203_024/PROMOTION_REQUEST.json';pin(reqpath,'fcc0cfad91d1f8ef76c3105f220f569635d6e6646f09e9839ead3b56962f69e9');req=rd(reqpath);pin(C/'RECHECK_024_FREEZE.json','277a00bf2fd38db4e17b1488c9e75e3cf6ddbf8859dc56c2d329802cb7d2a5b6')
for directory,name in [(C,'FREEZE.json'),(C,'RECHECK_024_FREEZE.json'),(P,'FREEZE.json'),(Q,'FREEZE.json')]:
 for f,h in rd(directory/name)['files'].items():pin(directory/f,h)
for f,h in req['producer_repair_files'].items():pin(Q/f,h)
for f,h in req['comparison_files'].items():pin(C/f,h)
report=rd(C/'RECHECK_024.json');dis=rd(Q/'DISPOSITIONS.json');notice=rd(C/'REPRODUCIBILITY_NOTICE_001.json');initialfindings=rd(C/'FINDINGS.json');original_validation=rd(C/'VALIDATION.json');runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(runner),run_name='independent418');job,ss=ns['load'](J);before={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};owner=rd(J/'OWNER.json');assert owner=={'owner':req['owner'],'epoch':req['epoch']};assert rd(J/'CURRENT.json')['snapshot_sha256']==req['base'];base=ns['current'](J);assert len(base['proposals'])==19;s=ns['empty']();chain=[]
for h in base['proposals']:
 f=J/'proposals'/f'{h}.json';pin(f,h);hist=s['proposals'];s=ns['validate_apply'](s,rd(f),ss,job);s['proposals']=hist+[h];chain.append({'proposal':h,'state':H(ns['encoded'](s))})
assert ns['encoded'](s)==ns['encoded'](base)
states=[];props=[]
for directory,h in zip([P,Q],req['ordered_proposals']):
 pin(directory/'proposal.json',h);p=rd(directory/'proposal.json');hist=s['proposals'];s=ns['validate_apply'](s,p,ss,job);s['proposals']=hist+[h];assert ns['encoded'](s)==(directory/'candidate.json').read_bytes();states.append(copy.deepcopy(s));props.append(p);chain.append({'proposal':h,'state':H(ns['encoded'](s))})
assert H(ns['encoded'](s))==req['candidate'];assert set(ns['report'](base,ss)['completed_by_layer'].values())=={195};assert set(ns['report'](s,ss)['completed_by_layer'].values())=={215}
old={r['id']:r for r in states[0]['records']};allr={r['id']:r for r in s['records']};active={k:r for k,r in allr.items() if r['release_state']=='valid'};new={r['id']:r for r in props[1]['records']};assert len(new)==12 and not any(r.get('supersedes') for r in new.values());assert set(allr)-set(old)==set(new);assert all(allr[k]==r for k,r in old.items())
cv0={(c['segment_id'],c['layer']):c for c in props[0]['coverage']};cv1={(c['segment_id'],c['layer']):c for c in props[1]['coverage']};assert len(cv1)==160 and set(cv1)==set(cv0);assert props[1]['open_tails']==props[0]['open_tails'];quotes=0
for r in new.values():
 ct=r['content'];deps=list(r['links'])
 if r['layer']=='attributions':assert ct['scope'] in deps;deps.append(ct['scope'])
 if r['layer']=='edges':assert ct['source_id'] in deps and ct['target_id'] in deps;deps.extend([ct['source_id'],ct['target_id']])
 if r['layer']=='positions':deps.extend([ct['claim_id']]+([ct['question_id']] if ct['question_id'] else []))
 assert all(k in active for k in deps)
 for e in r['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];quotes+=1;assert r['id'] in cv1[e['segment_id'],r['layer']]['record_ids']
for k,c in cv1.items():
 assert c['rationale'] and c['extraction_state']=='completed'
 if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
for item in dis['composition']:
 assert item['composite_id'] in old
 for rid in item['atomic_component_ids']:assert allr[rid]['layer']=='claims' and item['composite_id'] in allr[rid]['links']
assert before=={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()}
out={'status':'QUALIFIED_PASS_BOUNDED024_REPAIR_TECHNICAL','candidate_sha256':req['candidate'],'native_own_full19base_plus023_plus024_chain':chain,'canonical_owner':owner,'canonical_coverage_each_pass':195,'candidate_coverage_each_pass':215,'additions':12,'supersessions':0,'prior_records_unchanged':len(old),'historical_final_records':len(allr),'active_final_records':len(active),'cells':160,'zero_cells':sum(not c['record_ids'] for c in props[1]['coverage']),'changed_cells':sum(cv0[k]!=cv1[k] for k in cv1),'repair_quote_instances':quotes,'tails_unchanged':props[1]['open_tails'],'comparator_dispositions_attributed':report['dispositions'],'composition_declarative_only':dis['composition'],'full_producer_dispositions':dis,'deduplication_limit':report['deduplication_limit'],'operational_failure_preserved':notice,'original_validation_preserved':original_validation,'original_findings_preserved':initialfindings,'scope_limit':'Repair024 only; original416 comparison intake remains separate and controlling. No fresh semantic rerun.','canonical_files_byte_unchanged':len(before),'credit_awarded':0,'source_credit':0,'comparison_credit':0,'canonical_writes':0,'promotion_authorized':False,'admission':False,'limits':['F01/F04/F06 repair semantic dispositions attributed same nonblind comparator; native/schema/offset/FK/coverage checks independently performed.','F09/F12 atomic components retain composites with declarative exclusion map. Downstream enforcement and attribution/position inheritance are not newly executed or certified.','Reader F02/F03/F05/F10 and F07/F08/F11 limits remain. Original broken author verify-only helper and additive deterministic recovery preserved.','Full19base+023+024 read-only replay performed in memory. No submit, canonical export or author helper executed.']}
for name,x in [('audit.json',out),('INPUT_HASHES.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
print(out['status'],len(chain),quotes,len(before))
