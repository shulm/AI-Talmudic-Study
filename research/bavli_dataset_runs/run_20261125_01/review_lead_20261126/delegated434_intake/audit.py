from pathlib import Path
import json,hashlib,runpy,copy,subprocess
O=Path(__file__).resolve().parent;R=O.parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/readiness_next20_20261203_01');C=B/'comparator';T=B.parent/'intake024_20261203';J=B.parent/'bavli_bekhorot';W=Path('C:/Users/David/.codex/worktrees/l01-production-20261125/AI Talmudic Study');H=lambda b:hashlib.sha256(b).hexdigest();pins=json.loads((O/'SOURCE_INPUT_HASHES.json').read_text())
def rd(p):
 p=Path(p);pins[str(p)]=H(p.read_bytes());return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,h):assert H(Path(p).read_bytes())==h,str(p);pins[str(p)]=h
source_manifest=rd(O/'SOURCE_STAGE_MANIFEST.json')
for f,h in source_manifest.items():pin(O/f,h)
expected={'EXACT_RESUME_PACKET_024.json':'fb6f8266ff3321b75fbdea956cee984cf34858978eefc3c42eb21cd60c6b0d02','producer_r1/PROPOSAL.json':'aaaaabf0ab273ca3040433667f10601b23c7af582540f0bb1d31838aef723365','producer_r1/FREEZE.json':'ced587b50ad9f2b13a5bc327dd47e5568f0b326f9d40ba47a47f9894fbbacdd2','comparator/COMPARISON.json':'4a4f3d646430100d00b5e40be19c379ad4d59dabebd0135718f140993155754d','comparator/DELTA_R1_ADJUDICATION.json':'ccfe066e13581802d86b2d26b9c046fee319b91bf7aba1d4e975b4994d5341c5','comparator/DELTA_R1_FREEZE.json':'55d1f1107692476ee2721bcd85492629171d601b6f2e870681c2ddcdae12e326','READER_CONTEXT_ID_MAPPING.json':'96af1277791d7c5133605429f07be3bc867756459f9cb2c5df3f06bcf8a199a5','READER_D06_ADJUDICATION_OVERLAY.json':'a96887482a1dcf8f88e6cc68081c289239bda0dcdd218b5121a089fa7c9cd420'}
for f,h in expected.items():pin(B/f,h)
for directory,name in [(B/'producer','FREEZE.json'),(B/'producer_r1','FREEZE.json'),(C,'FREEZE.json'),(C,'DELTA_R1_FREEZE.json')]:
 for f,h in rd(directory/name)['files'].items():pin(directory/f,h)
resume=rd(B/'EXACT_RESUME_PACKET_024.json');original=rd(B/'producer/PROPOSAL.json');revision=rd(B/'producer_r1/PROPOSAL.json');reader=rd(B/'source_reader/SOURCE_ONLY_READING.json');lineage=rd(B/'producer_r1/LINEAGE.json');overlay=rd(B/'READER_D06_ADJUDICATION_OVERLAY.json');context=rd(B/'READER_CONTEXT_ID_MAPPING.json');comparison=rd(C/'COMPARISON.json');adjudication=rd(C/'DELTA_R1_ADJUDICATION.json');details=rd(C/'DELTA_R1_DETAILS.json');discrepancies=rd(C/'DISCREPANCIES.json');cells=rd(C/'ALL_160_CELLS.json');delta=rd(C/'DELTA_R1_ALL_160_CELLS.json');claims=rd(C/'CLAIM_OMISSION_CROSSWALK.json');j=rd(B/'NEUTRAL_JOB.json');source_stage=rd(O/'SOURCE_CHECKS.json');assert context['mapping']=={x['local_id']:x['canonical_id'] for x in source_stage['local_context_exact_coordinate_mapping']}
runner=W/'research/bavli_production_v1/runner.py';pin(runner,'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');ns=runpy.run_path(str(runner),run_name='technical434');job,ss=ns['load'](J);before={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()};base=ns['current'](J);assert H(ns['encoded'](base))==resume['base_sha256'];assert rd(J/'OWNER.json')=={'owner':resume['owner'],'epoch':resume['epoch']}
# This intake applies both candidates independently to exact accepted base; full history replay is NOT claimed.
initial_state=ns['validate_apply'](copy.deepcopy(base),original,ss,job);state=ns['validate_apply'](copy.deepcopy(base),revision,ss,job);assert H(ns['encoded'](state))==resume['pre_append_sha256'];state['proposals']=base['proposals']+[expected['producer_r1/PROPOSAL.json']];assert ns['encoded'](state)==(T/'EXPECTED_POST_SUBMIT_STATE.json').read_bytes();pin(T/'EXPECTED_POST_SUBMIT_STATE.json',resume['expected_post_submit_sha256']);assert len(state['proposals'])==39 and set(ns['report'](state,ss)['completed_by_layer'].values())=={581}
ri={r['id']:r for r in reader['records']};pi={r['id']:r for r in original['records']};vi={r['id']:r for r in revision['records']};all0={r['id']:r for r in initial_state['records']};all1={r['id']:r for r in state['records']};mapping=lineage['mapping'];reverse={v:k for k,v in mapping.items()};assert len(mapping)==204 and set(mapping)==set(pi) and len(reverse)==204
for old,new in mapping.items():assert pi[old]['evidence']==vi[new]['evidence'] and pi[old]['uncertainty']==vi[new]['uncertainty']
def normalize(x):
 if isinstance(x,str):return reverse.get(x,x)
 if isinstance(x,list):return [normalize(v) for v in x]
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
 return x
changes=[k for k,v in mapping.items() if pi[k]!=normalize(vi[v])];assert len(changes)==15 and set(changes)=={x['old_id'] for x in details['record_changes']};added=set(vi)-set(reverse);assert len(added)==19 and all(vi[x]['layer']=='attributions' for x in added);assert not any(r.get('supersedes') for r in vi.values())
for x in overlay['changes']:
 assert x['original_record']==ri[x['original_id']];r=copy.deepcopy(ri[x['original_id']]);r['content']['conditions']=['Gentile demands payment and recipient does not pay','Animal unavailable'];assert r==x['adjudicated_record']
assert len(overlay['changes'])==2 and overlay['source_only_new_reading'] is False
adapted=copy.deepcopy(reader)
for r in adapted['records']:
 for e in r['evidence']:e['segment_id']=context['mapping'].get(e['segment_id'],e['segment_id'])
assert H(ns['encoded'](adapted))==context['adapted_in_memory_sha256'];ns['validate_apply'](ns['empty'](),adapted,ss,adapted)
for x in overlay['changes']:
 for r in adapted['records']:
  if r['id']==x['original_id']:r['content']['conditions']=x['adjudicated_record']['content']['conditions']
ns['validate_apply'](ns['empty'](),adapted,ss,adapted)
rc={(c['segment_id'],c['layer']):c for c in reader['coverage']};pc={(c['segment_id'],c['layer']):c for c in original['coverage']};vc={(c['segment_id'],c['layer']):c for c in revision['coverage']};assert len(cells)==len(delta)==160;seen={'reader':set(),'producer':set()};zeros={'reader':0,'producer':0}
for c in cells:
 k=c['segment_id'],c['layer'];assert c['reader_record_ids']==rc[k]['record_ids'] and c['producer_record_ids']==pc[k]['record_ids'];assert c['source_observation']
 for side in seen:
  seen[side].update(c[side+'_record_ids'])
  if not c[side+'_record_ids']:assert c[side+'_zero_rationale'];zeros[side]+=1
for c in delta:assert c['producer_r1_record_ids']==vc[c['segment_id'],c['layer']]['record_ids'] and c['initial_source_observation']
core={c['segment_id'] for c in j['core_segments']};coreclaims={r['id'] for r in ri.values() if r['layer']=='claims' and any(e['segment_id'] in core for e in r['evidence'])};assert len(coreclaims)==51 and {x['reader_claim_id'] for x in claims['rows']}==coreclaims
for x in claims['rows']:assert all(pi[k]['layer']=='claims' for k in x['producer_claim_ids'])
for side,idx in [('reader',ri),('producer',pi)]:assert all(not any(e['segment_id'] in core for e in r['evidence']) for k,r in idx.items() if k not in seen[side])
quotes=0
def walk(x):
 global quotes
 if isinstance(x,dict):
  if {'segment_id','start_char','end_char','quote'}<=x.keys():sid=context['mapping'].get(x['segment_id'],x['segment_id']);assert ss[sid]['text'][x['start_char']:x['end_char']]==x['quote'];quotes+=1
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
for x in [original,revision,overlay,discrepancies,details]:walk(x)
for directory,cv in [('producer',pc),('producer_r1',vc)]:
 obs=rd(B/directory/'PRODUCTION_OBSERVATIONS.json')['observations'];assert len(obs)==160
 for x in obs:assert x['record_ids']==cv[x['segment_id'],x['layer']]['record_ids'] and x['observation'];walk(x)
assert before=={str(p):H(p.read_bytes()) for p in J.rglob('*') if p.is_file()}
# Exact historical source and comparison unions, preserving original baseline2956 despite later disjointTA acceptance.
ledger=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};su={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['source_refs']};cu={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']}
for n in [278,284,291,304,317,318,324,326,335,356,359,384,388,389,395,412,413,414]:
 a=rd(R/('delegated414_source_intake/audit.json' if n==414 else f'delegated{n}_intake/audit.json'))
 for row in a.get('readings',[a]):
  for ref in row['new_source_refs']:su.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408,412,413,416]:
 a=rd(R/('delegated414_source_intake/audit.json' if n==414 else f'delegated{n}_intake/audit.json'))
 for ref in a['new_comparison_coordinates']:cu.add((sh[next(t for t in sh if ref.startswith(t+' '))],ref))
assert len(su)==2956 and len(cu)==1861,(len(su),len(cu))
# Latest root1861 includes comparison420 acceptance of original416 plus another disjoint packet; resolve before finalizing.
cores=[c['ref'] for c in j['core_segments']];so=[r for r in cores if (sh['Bekhorot'],r) in su];co=[r for r in cores if (sh['Bekhorot'],r) in cu]
result={'status':'QUALIFIED_PASS_RECOVERED_SOURCE_AND_COMPARISON','new_source_refs':[r for r in cores if r not in so],'prior_source_overlap_refs':so,'new_comparison_coordinates':[r for r in cores if r not in co],'duplicate_comparison_coordinates':co,'core_refs':cores,'baseline_source_union':len(su),'baseline_mapped_comparison_union':len(cu),'source_stage_manifest_sha256':H((O/'SOURCE_STAGE_MANIFEST.json').read_bytes()),'source_stage_unchanged':True,'source_stage_chronology':'Source stage tool completed/froze before coordinator postcomparison-qualification message arrived; initial dispatch already contained mixed filenames/pins and reviewer has NONBLIND history. No broader clean-exposure claim.','candidate_sha256':resume['expected_post_submit_sha256'],'native_scope':'Own exact accepted base + original separately and base+R1; appended R1 proposal history reproduces39-history candidate. Historical38chain not replayed by434.','original_comparison':comparison,'final_adjudication':adjudication,'reader_overlay':overlay,'context_mapping':context,'lineage':lineage,'original_discrepancies':discrepancies,'delta_details':details,'record_counts':{'reader':len(ri),'original_producer':len(pi),'revised_producer':len(vi)},'cells':160,'zeros':zeros,'core_claim_crosswalk':51,'quote_instances':quotes,'observations_each':160,'canonical_files_unchanged':len(before),'original_prefreeze_failure':rd(B/'PRODUCER_PREFREEZE_VALIDATION_NOTE.json'),'resume_qualifications':resume['qualifications'],'source_credit_awarded':0,'comparison_credit_awarded':0,'canonical_writes':0,'admission':False,'limits':['No fresh semantic reread; original+delta comparator judgments attributed.','All51core reader claims crosswalk and exact all-layer cell inventories; no exhaustive pairwise all-layer bijection or independent recall certification.','D06 overlay lead-authored postcomparison, original source reader remains deficient and unchanged.','Context mapping evidence-only; exact original local namespace preserved.','Prior producer16a9-14 context exposure and open continuation preserved.']}
for name,x in [('audit_working.json',result),('INPUT_HASHES_WORKING.json',pins)]:
 with (O/name).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
print(result['status'],len(su),len(cu),quotes)
