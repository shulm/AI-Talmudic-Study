import sys,pathlib,json,hashlib,copy
from datetime import datetime,timezone
sys.path.insert(0,str(pathlib.Path('research/bavli_production_v1').resolve()));import runner as r
root=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_next20_detached_20261202');out=root/'repair_v2';out.mkdir(exist_ok=True)
original_hashes={str(p.relative_to(root)):r.sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and out not in p.parents}
r.immutable(out/'original_file_hashes.json',r.encoded(original_hashes))
job=root.parent/'bavli_megillah';j,ss=r.load(job);base=r.current(job);old=r.read(root/'candidate_snapshot.json');first=r.read(root/'proposal.json');freeze=r.read(root/'FREEZE.json');r.need(r.sha(r.encoded(base))==freeze['base_snapshot_sha256'],'canonical moved');r.authorize(job,'/root/bava_kamma_owner',2)
byref={x['ref']:x for x in ss.values()};records={x['id']:x for x in old['records']};new=[]
def ev(ref,quote=None):
 row=byref['Megillah '+ref];text=row['text'];start=text.index(quote) if quote is not None else 0;end=start+len(quote) if quote is not None else len(text);return dict(segment_id=row['id'],start_char=start,end_char=end,quote=text[start:end])
def add(id,layer,evidence,content,links=[],supersedes=None,uncertainty=[]):
 x=dict(id='mg29r_'+id,layer=layer,evidence=evidence,content=content,links=links,origin='source_paraphrase',uncertainty=uncertainty)
 if supersedes:x['supersedes']=supersedes
 new.append(x);return x['id']
def edge(id,evidence,source,target,relation,supersedes=None,uncertainty=[]):return add(id,'edges',evidence,dict(source_id=source,target_id=target,relation=relation,explicitness='source_explicit'),[source,target],supersedes,uncertainty)
P1a=edge('e_tannaitic_mari',[ev('10a:6','תנאי היא')],'mg29d_c_tannaiticproposal','mg29d_c_mari','answer',uncertainty=['Proposed tannaitic answer only; Ravina challenge10a:8 and replacement evidence10a:9 remain active.'])
P1b=edge('e_tannaitic_other',[ev('10a:6','תנאי היא')],'mg29d_c_tannaiticproposal','mg29d_c_othermishnah','answer',uncertainty=['Provisional response to preceding Mishnah objection, not final resolution.'])
for tag,quote,prop,cond,oldc,oldp,olde in [('most','אוכלין קדשי קדשים אע"פ שאין קלעים','Rabbi Yehoshua reports eating most-sacred offerings even without curtains.','Curtains absent','mg29d_c_yehoshuafood','mg29d_p_yehoshuafood','mg29d_e_foodreason'),('lesser','קדשים קלים ומעשר שני אע"פ שאין חומה','Rabbi Yehoshua reports eating lesser-sacred offerings and second tithe even without a wall.','Wall absent',None,None,None)]:
 c=add('c_food_'+tag,'claims',[ev('10a:7',quote)],dict(proposition=prop,conditions=[cond],scope='Eating permission under enduring sanctity; object/boundary class kept distinct',assertion_mode='asserted'),supersedes=oldc)
 add('p_food_'+tag,'positions',[ev('10a:7',quote)],dict(holder_candidates=['רבי יהושע'],claim_id=c,question_id=None,conditions=[cond],local_status='asserted in Rabbi Yehoshua report'),[c],oldp)
 edge('e_food_'+tag,[ev('10a:7')],'mg29d_c_yehoshuareason',c,'support',olde)
P3=edge('e_initial_contradiction',[ev('10a:10','ורמינהו')],'mg29d_c_traditioncities','mg29d_c_firstcities','objection',uncertainty=['Initial objection occurrence points to full contrasting report completed/corrected through10b:2, not provisional וקידשום. Later mg29d_e_sameauthority remains a distinct occurrence.'])
superseded={x['supersedes'] for x in new if 'supersedes' in x};active=[x for x in old['records'] if x['release_state']=='valid' and x['id'] not in superseded]+new
changes={'10a:6':['edges','reconciliation'],'10a:7':['claims','positions','edges','reconciliation'],'10a:10':['edges','reconciliation']}
reason={'10a:6':'P1 source-checked תנאי היא is a provisional answer to both prior Mishnah objections; preserve challenged tannaitic inference and replacement evidence.','10a:7':'P2 source-checked separate most-sacred/no-curtains and lesser-sacred-plus-tithe/no-wall permissions, positions and enduring-sanctity support; original bundled trio explicitly superseded and retained.','10a:10':'P3 initial ורמינהו occurrence separately links full contrasting report completed through10b:2 to first report; later contradiction occurrence preserved unchanged.'}
coverage=[]
for ref,layers in changes.items():
 sid=ev(ref)['segment_id']
 for layer in layers:
  ids=[x['id'] for x in active if (x['layer']==layer or layer=='reconciliation') and any(e['segment_id']==sid for e in x['evidence'])]
  coverage.append(dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found',record_ids=ids,rationale=reason[ref]+' Post-review bounded correction; independent recheck pending.'))
p={k:copy.deepcopy(first[k]) for k in ['schema_version','tractate','owner','epoch','source_sha256','schema_sha256','protocol_sha256','execution']};p.update(records=new,coverage=coverage,open_tails=old['open_tails'])
r.immutable(out/'correction_proposal.json',r.encoded(p));ph=r.sha((out/'correction_proposal.json').read_bytes());candidate=r.validate_apply(old,p,ss,j);candidate['proposals']=old['proposals']+[ph];sh=r.sha(r.encoded(candidate));r.immutable(out/'candidate_snapshot.json',r.encoded(candidate))
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
allrecords={x['id']:x for x in candidate['records']};valid={k:v for k,v in allrecords.items() if v['release_state']=='valid'};hashes={k:digest(v) for k,v in valid.items()};now=datetime.now(timezone.utc).isoformat()
mapping=dict(kind='post_review_bounded_correction_mapping',phase='post_comparator_review',comparator_verdict_sha256='9c99cc0b1187185e83df179a98385356649d0b0a5d3e6a8ca027dac9e19d694b',comparator_mapping_sha256='6e6dcc31ac7134e72d291dfaf4aa05ba96d62af96410749a3c8cdc7e13f82739',original_proposal_sha256=freeze['proposal_sha256'],correction_proposal_sha256=ph,original_candidate_sha256=freeze['candidate_snapshot_sha256'],candidate_snapshot_sha256=sh,findings=[dict(id='P1',new_ids=[P1a,P1b],disposition='producer_repaired_pending_independent_recheck',preserved_ids=['mg29d_c_tannaiticproposal','mg29d_q_ravina','mg29d_c_replacementtannaim']),dict(id='P2',original_ids=sorted(superseded),new_ids=[x['id'] for x in new if '_food_' in x['id']],split_lineage={'mg29d_c_yehoshuafood':['mg29r_c_food_most','mg29r_c_food_lesser'],'mg29d_p_yehoshuafood':['mg29r_p_food_most','mg29r_p_food_lesser'],'mg29d_e_foodreason':['mg29r_e_food_most','mg29r_e_food_lesser']},disposition='producer_repaired_pending_independent_recheck'),dict(id='P3',new_ids=[P3],preserved_ids=['mg29d_e_sameauthority','mg29d_c_secondwording','mg29d_c_enumerated'],disposition='producer_repaired_pending_independent_recheck')],canonical_mutation=False)
r.immutable(out/'correction_mapping.json',r.encoded(mapping))
origobs=r.read(root/'production_observations.json');origleaves={(x['segment_id'],x['layer']):r.read(root/x['source_pass_evidence']['path']) for x in origobs['cells']}
cores={c['segment_id'] for c in first['coverage']};finalcells={(c['segment_id'],c['layer']):c for c in candidate['coverage'] if c['segment_id'] in cores};changed={(c['segment_id'],c['layer']) for c in p['coverage']};observations=[]
for key,cell in finalcells.items():
 if key[1]!='reconciliation' and cell['record_ids']:continue
 sid,layer=key;row=ss[sid];short=row['ref'].replace('Megillah ','');in_scope={k:v for k,v in valid.items() if any(e['segment_id']==sid for e in v['evidence'])};x=copy.deepcopy(origleaves[key]);x.update(snapshot_sha256=sh,proposal_sha256=ph if key in changed else freeze['proposal_sha256'],coverage_cell_sha256=digest(cell));x['limitations']='Post-comparator bounded producer repair; independent recheck and integrator evidence/restriction approval pending. Original source-only producer freeze preserved. Existing alternative attributions and10b:4 continuation limitation unchanged.'
 matched={k:hashes[k] for k,v in in_scope.items() if layer=='reconciliation' or v['layer']==layer}
 for o in x['observations']:
  o['record_hashes']=matched
  if short in reason and layer=='reconciliation':o['assessment']+=' '+reason[short];x['observed_features'].append(reason[short]);o['disposition']='corrected_in_snapshot'
 if layer=='reconciliation':x['checked_record_hashes']={k:hashes[k] for k in in_scope}
 leaf=out/'observations'/(short.replace(':','_')+'_'+layer+'.json');r.immutable(leaf,r.encoded(x));observations.append(dict(segment_id=sid,layer=layer,source_pass_evidence=dict(path=leaf.relative_to(out).as_posix(),sha256=r.sha(leaf.read_bytes()))))
ob=dict(kind='source_omission_pass',phase='post_comparator_review',source_sha256=j['source_sha256'],snapshot_sha256=sh,proposal_sha256=ph,original_proposal_sha256=freeze['proposal_sha256'],frozen_at=now,cells=observations,core_refs=origobs['core_refs'],status='bounded_repair_observations_pending_independent_recheck',reader_output_access='No direct reader artifact access; authorized comparator findings/mappings now consulted')
r.immutable(out/'production_observations.json',r.encoded(ob))
deps=copy.deepcopy(r.read(root/'dependencies.json'));deps.update(kind='post_review_detached_dependency_inventory',phase='post_comparator_review',proposal_sha256=ph,original_proposal_sha256=freeze['proposal_sha256'],original_candidate_snapshot_sha256=freeze['candidate_snapshot_sha256'],candidate_snapshot_sha256=sh,frozen_at=now,independent_reader_output_access='No direct reader artifact access; comparator mapping/findings consulted',new_records=[])
for rec in first['records']+new:
 v=allrecords[rec['id']];deps['new_records'].append(dict(record_id=v['id'],record_sha256=digest(v),release_state=v['release_state'],layer=v['layer'],source_ids=sorted({e['segment_id'] for e in v['evidence']}),dependencies=sorted(set(v['links']+([v['content']['claim_id']] if v['layer']=='positions' else [])+([v['content']['source_id'],v['content']['target_id']] if v['layer']=='edges' else []))),uncertainty=v['uncertainty'],supersedes=v.get('supersedes')))
deps['supersession_mapping']=mapping['findings'][1]['split_lineage'];deps['preserved_original_files_sha256']=r.sha((out/'original_file_hashes.json').read_bytes());r.immutable(out/'dependencies.json',r.encoded(deps))
f=dict(kind='post_review_detached_correction_freeze',phase='post_comparator_review',frozen_at=now,base_snapshot_sha256=freeze['base_snapshot_sha256'],original_proposal_sha256=freeze['proposal_sha256'],correction_proposal_sha256=ph,correction_mapping_sha256=r.sha((out/'correction_mapping.json').read_bytes()),production_observations_sha256=r.sha((out/'production_observations.json').read_bytes()),dependency_inventory_sha256=r.sha((out/'dependencies.json').read_bytes()),candidate_snapshot_sha256=sh,canonical_promotion=False,new_cores=0,original_core_count=20)
r.immutable(out/'FREEZE.json',r.encoded(f));print(f)
