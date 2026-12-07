import pathlib,json,hashlib,datetime
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
PD=B/'megillah_next20_detached_20261202';V=PD/'repair_v2';ROOT=B/'compare_megillah_next20_20261202';OUT=ROOT/'repair_v2_recheck';OUT.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,o):(OUT/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
expected={'correction_proposal.json':'ccbc67b29d8d2a91de0665c1b183c7fc839c3f0e7fc5385f938019a08ed9b47d','correction_mapping.json':'6a853d6bf9747be67dc0e5525c5d2a5b726f7d61f5647a05c1269b7147ba3e8c','production_observations.json':'fc475bf28a16f5f83104cd0e093f7c299e0211b7d546eec970471b2123ae355a','dependencies.json':'8b6749da02c8061d29eef973e1f95819d81dbcfe04f073494624edc75181e648','candidate_snapshot.json':'585e918f13040f128cbe91505c42475516fe5d3cb4755ef70b359a5d206bd540','validation.json':'ff154dd41125cb7cea57d7a8de6542cbaef9418a38fc3549247a73101b2a9490'}
for n,v in expected.items():assert sha(V/n)==v
oldmanifest=read(ROOT/'COMPARISON_FREEZE_MANIFEST.json')
for n,v in oldmanifest['outputs'].items():assert sha(ROOT/n)==v
for path,v in oldmanifest['inputs'].items():assert sha(pathlib.Path(path))==v
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');raw=read(source)
texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,pg in enumerate(raw['text']) for j,t in enumerate(pg)}
P=read(V/'correction_proposal.json');M=read(V/'correction_mapping.json');D=read(V/'dependencies.json');O=read(V/'production_observations.json');S=read(V/'candidate_snapshot.json');S0=read(PD/'candidate_snapshot.json');P0=read(PD/'proposal.json')
rec={x['id']:x for x in S['records']};old={x['id']:x for x in S0['records']};new={x['id']:x for x in P['records']};oldids={x['id'] for x in P0['records']};sup={x['supersedes'] for x in new.values() if x.get('supersedes')};activeids=(oldids-sup)|set(new)
assert len(new)==9 and len(sup)==3 and len(activeids)==182
assert set(rec)-set(old)==set(new) and not set(old)-set(rec)
for id,x in old.items():assert rec[id]==(dict(x,release_state='superseded') if id in sup else x)
for id,x in new.items():assert {k:v for k,v in rec[id].items() if k not in ['release_state','ml_eligible','review_state']}==x
idrefs=dict(zip(D['core_ids'],D['core_refs']));idrefs.update({e['segment_id']:e['ref'] for e in D['context_only_source_spans']});coreids=set(D['core_ids'])
c0={(x['segment_id'],x['layer']):x for x in S0['coverage']};c={(x['segment_id'],x['layer']):x for x in S['coverage']};changed={(x['segment_id'],x['layer']) for x in P['coverage']}
assert len(changed)==8 and set(c)==set(c0)
for key in c:
 if key not in changed:assert c[key]==c0[key]
 else:assert c[key]==dict(next(x for x in P['coverage'] if (x['segment_id'],x['layer'])==key),proposal_execution=P['execution'])
corecov={key:x for key,x in c.items() if key[0] in coreids};assert len(corecov)==160
for key,x in corecov.items():
 for id in x['record_ids']:
  assert id in activeids
  if key[1]!='reconciliation':assert rec[id]['layer']==key[1]
for id in activeids:
 x=rec[id]
 for e in x['evidence']:assert texts[idrefs[e['segment_id']]][e['start_char']:e['end_char']]==e['quote']
 deps=set(x['links'])
 if x['layer']=='positions':deps.add(x['content']['claim_id'])
 if x['layer']=='edges':deps.update([x['content']['source_id'],x['content']['target_id']])
 assert deps<=activeids
for sid in coreids:
 spans=sorted((e['start_char'],e['end_char']) for id in activeids if rec[id]['layer']=='structure' and rec[id]['content']['primary'] for e in rec[id]['evidence'] if e['segment_id']==sid)
 assert spans[0][0]==0 and spans[-1][1]==len(texts[idrefs[sid]]) and all(a[1]==b[0] for a,b in zip(spans,spans[1:]))
depids=set()
for x in D['new_records']:
 id=x['record_id'];depids.add(id);assert h(rec[id])==x['record_sha256'] and x['uncertainty']==rec[id]['uncertainty']
 deps=set(rec[id]['links'])
 if rec[id]['layer']=='positions':deps.add(rec[id]['content']['claim_id'])
 if rec[id]['layer']=='edges':deps.update([rec[id]['content']['source_id'],rec[id]['content']['target_id']])
 assert x['dependencies']==sorted(deps)
assert depids==activeids|sup  # Dependency inventory deliberately retains superseded lineage.
obs=[]; obskeys=set()
for cc in O['cells']:
 f=V/cc['source_pass_evidence']['path'];o=read(f);key=(cc['segment_id'],cc['layer']);obskeys.add(key)
 assert sha(f)==cc['source_pass_evidence']['sha256'] and h(c[key])==o['coverage_cell_sha256']
 for feature in o['observations']:
  for id,v in feature['record_hashes'].items():assert id in activeids and h(rec[id])==v
  for e in feature['source_spans']:assert texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote']
 obs.append(dict(ref=idrefs[key[0]],layer=key[1],path=str(f),sha256=sha(f),assessments=[x['assessment'] for x in o['observations']]))
assert obskeys=={k for k,x in corecov.items() if k[1]=='reconciliation' or not x['record_ids']}
assert len(obskeys)==37
for n,v in read(V/'original_file_hashes.json').items():assert sha(PD/n)==v
assert S['open_tails']==S0['open_tails'] and all(not rec[x]['ml_eligible'] for x in activeids)
checks=dict(supplied_freeze_hashes_match=True,original_comparator_and_producer_files_unchanged=True,new_records=9,superseded_records=3,old_record_deltas_only_supersession_state=True,new_cores=0,core_count=20,core_active_records=182,core_coverage_cells=160,changed_coverage_cells=8,unchanged_coverage_cells=152,source_codepoint_evidence_matches=True,structure_partition_unchanged=True,dependencies_valid_and_no_active_references_to_superseded_records=True,active_zero_cells=17,all_17_zeroes_still_supported=True,required_observation_files=37,observation_hashes_spans_record_hashes_and_cell_hashes_match=True,open_tails_unchanged=True,canonical_mutations_by_comparator=0,typed_source_addendum_accessed=False)
assessments=[dict(id='P1',status='RESOLVED_IN_EXACT_V2',new_ids=M['findings'][0]['new_ids'],reason='Two answer edges at exact תנאי היא[0:8] point to Rav Mari and additional Mishnah objections. Both native uncertainties preserve provisional status and later challenge/replacement.'),dict(id='P2',status='RESOLVED_IN_EXACT_V2',new_ids=M['findings'][1]['new_ids'],reason='Distinct source spans[40:73] and[74:109], conditions Curtains absent/Wall absent, Rabbi Yehoshua positions and separate enduring-sanctity support. Original claim/position/edge retained as superseded. First branch explicitly supersedes old; correction_mapping split_lineage binds both branches.'),dict(id='P3',status='RESOLVED_IN_EXACT_V2',new_ids=M['findings'][2]['new_ids'],reason='Initial ורמינהו[0:7] is its own objection edge from the completed contrasting report to first report. Native uncertainty prevents treating provisional וקידשום as contrary doctrine. Later mg29d_e_sameauthority retained byte-for-byte.')]
cells=[]
for key,x in corecov.items():cells.append(dict(ref=idrefs[key[0]],segment_id=key[0],layer=key[1],changed=key in changed,record_ids=x['record_ids'],result=x['extraction_result'],coverage_hash=h(x),status='rechecked_supported_for_P1_P3_bounded_scope'))
newmap=[dict(record_id=id,record_sha256=h(rec[id]),evidence=[dict(e,ref=idrefs[e['segment_id']]) for e in rec[id]['evidence']],content=rec[id]['content'],supersedes=rec[id].get('supersedes'),uncertainty=rec[id]['uncertainty']) for id in new]
qualifications=['This resolves only the three findings in the preserved v1 bounded comparison; fresh typed source-only addendum remains pending and was not accessed.','No retroactive eight-layer typed completeness is inferred from original reader narrative.','Alternative attributions, temporary inferences, retraction and open 10b:4 tail retain original qualifications; safe semantic continuation ends10b:12 without enlarged core.','Sixteen prior context overlaps remain disclosed; comparator fresh source-only credit remains zero.','No canonical admission/promotion, full-tractate review, human certification or ML eligibility is granted.','Producer canonical-unchanged/replay claims in validation.json are not independently re-executed against canonical storage; comparator checked detached candidate deltas and original artifact hashes only.']
save('CORRECTION_VERDICT.json',dict(status='P1_P3_RESOLVED_DETACHED_TYPED_ADDENDUM_PENDING',findings=assessments,checks=checks,residual_qualifications=qualifications,previous_verdict_sha256=sha(ROOT/'VERDICT.json'),candidate_sha256=sha(V/'candidate_snapshot.json')))
save('CORRECTION_MAPPINGS.json',dict(cells=cells,new_records=newmap,observations=obs,superseded_originals={id:dict(original_hash=h(old[id]),retained_candidate_hash=h(rec[id]),new_release_state=rec[id]['release_state']) for id in sorted(sup)},producer_split_lineage=M['findings'][1]['split_lineage']))
save('CORRECTION_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs={str(V/n):sha(V/n) for n in expected},source_sha256=sha(source),prior_comparison_manifest_sha256=sha(ROOT/'COMPARISON_FREEZE_MANIFEST.json'),outputs={n:sha(OUT/n) for n in ['CORRECTION_VERDICT.json','CORRECTION_MAPPINGS.json']},checker_sha256=sha(ROOT/'recheck_v2.py'),canonical_mutation=False))
print(json.dumps(dict(checks=checks,outputs={n:sha(OUT/n) for n in ['CORRECTION_VERDICT.json','CORRECTION_MAPPINGS.json','CORRECTION_FREEZE_MANIFEST.json']}),indent=2))
