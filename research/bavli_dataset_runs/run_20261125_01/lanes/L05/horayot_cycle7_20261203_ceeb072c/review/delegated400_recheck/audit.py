import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;C=R/'delegated391_comparison';P=Path('F:/Sefaria_QA/horayot_cycle7_20261203');V=P/'repair391';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot');T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
rd=lambda p:json.loads(p.read_text('utf8'));h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
pins={C/'MANIFEST.json':'a7698c798c5f295ff98a95e101b8258ca6a8064bd00f2b46f732443e7bf100e8',V/'hash_manifest.json':'4a870ea8bf34a99e46be9e6c332436033a9b69d7a75da1b8836336b48a19f8e4',V/'correction_proposal.json':'1c99d4d1fe3852ab3dbe5e5a586c3abc75c11180bb7eef0ae651a45b766a1de7',V/'candidate_snapshot.json':'ceeb072cb2720d9245bc53fda74b830141533d576503c16eb65f7bb8c9acce43',T:'b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'}
for f,v in pins.items():assert h(f)==v,(f,h(f))
for root,manifest in [(C,'MANIFEST.json'),(P,'hash_manifest.json'),(V,'hash_manifest.json')]:
 for n,v in rd(root/manifest).items():assert h(root/n)==v
for f,v in rd(C/'INTEGRITY.json')['pins'].items():assert h(Path(f))==v
before={n:h(J/n) for n in ['CURRENT.json','OWNER.json']};bh=rd(J/'CURRENT.json')['snapshot_sha256'];assert bh=='865dcf793fef013072c5d21c0aa11ab2d5f9f3f06e797193a7163c29bdbd8316'
spec=importlib.util.spec_from_file_location('runner400',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J);base=rd(J/'snapshots'/f'{bh}.json');assert len(base['proposals'])==18;s=m.empty()
for ph in base['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==(J/'snapshots'/f'{bh}.json').read_bytes()
for root,name in [(P,'proposal.json'),(V,'correction_proposal.json')]:
 old=s['proposals'];s=m.validate_apply(s,rd(root/name),segs,j);s['proposals']=old+[h(root/name)];assert m.encoded(s)==(root/'candidate_snapshot.json').read_bytes()
first=rd(P/'candidate_snapshot.json');second=rd(V/'candidate_snapshot.json');p=rd(P/'proposal.json');q=rd(V/'correction_proposal.json');fm={r['id']:r for r in first['records']};sm={r['id']:r for r in second['records']};qm={r['id']:r for r in q['records']}
assert len(qm)==23 and all(sm[k]==r for k,r in fm.items()) and set(sm)-set(fm)==set(qm)
assert all(r.get('supersedes') is None for r in q['records']);assert len(p['records'])==355
quotechecks=[]
for r in q['records']:
 for e in r['evidence']:
  assert segs[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'];quotechecks.append(dict(id=r['id'],evidence=e))
 for k in r['links']:assert k in sm
 for k in ['source_id','target_id','claim_id','question_id']:
  if r['content'].get(k):assert r['content'][k] in sm
# Independently validate submitted dependency inventory against unchanged first candidate.
dep=rd(V/'dependency_closure.json');assert {x['id'] for x in dep}==set(qm)
for x in dep:
 assert x['links']==qm[x['id']]['links']
 for d in x['existing_dependencies']:
  assert d['id'] in fm
  assert hashlib.sha256(m.encoded(fm[d['id']])).hexdigest()==d['record_sha256']
fcell={(x['segment_id'],x['layer']):x for x in first['coverage']};scell={(x['segment_id'],x['layer']):x for x in second['coverage']};qcell={(x['segment_id'],x['layer']):x for x in q['coverage']};changed={k for k in fcell if fcell[k]!=scell[k]};assert len(changed)==20 and changed==set(qcell)
delta=rd(V/'COVERAGE_OBSERVATION_DELTA.json');assert len(delta['cells'])==20
for d in delta['cells']:
 k=(d['before']['segment_id'],d['before']['layer']);assert d['before']==fcell[k] and d['after']==qcell[k]
ob0=rd(P/'source_pass_observations.json');ob1=rd(V/'source_pass_observations.json');o0={x['ref']:x for x in ob0};o1={x['ref']:x for x in ob1};chobs={k for k in o0 if o0[k]!=o1[k]};assert chobs=={'Horayot 10b:6','Horayot 10b:7','Horayot 10b:8','Horayot 10b:12'}
assert len(delta['observations'])==4
for d in delta['observations']:assert d['before']==o0[d['before']['ref']] and d['after']==o1[d['after']['ref']]
refids={r['ref']:r['id'] for r in segs.values()}
for o in ob1:
 for z in o['passes']:
  sid=refids[o['ref']];assert z['record_ids']==scell[(sid,z['layer'])]['record_ids']
  assert z['evidence_quotes']==list(dict.fromkeys(e['quote'] for rid in z['record_ids'] for e in sm[rid]['evidence'] if e['segment_id']==sid))
req=rd(C/'REPAIR_REQUESTS.json');maps=[];pref='hor20261203c7r391_'
for n,ids,reason in [
 (1,['pesach_question','pesach_reason','pesach_objection','concession_question'],'Explicit rhetorical question added at54–69, linked to existing composite concession utterance and objection. This is a question supporting the challenge, not a new maintained dispute.'),
 (2,['dot_u','dot_question','dot_authority','dot_reporter','awareness_answers_dot'],'Explicit dotted-vav question added at14–77; reporter and quoted authority separated; answer links existing awareness claim. First lying-down unawareness versus rising awareness and next-evening responsibility unchanged.'),
 (3,['visit_u','visit','visit_a'],'Two visitors and Rava retained as a narrative arrival, anonymous narration. Composite label is conservative grouping, no claim of a dispute.'),
 (4,['roast_frame_u','roast_frame','roast_frame_a','roast_reporter','roast_to_good','roast_to_bad'],'Two-person roasting frame and both eating intentions added with composite utterance. Reported Yohanan authority and Rabbah bar bar Hana transmitter retained. Support edges concern the proposed analogy, whose transgressor outcome remains rejected.'),
 (5,['house_frame_u','house_frame','house_frame_a','house_to_wife','house_to_sister'],'Both people each have wife and sister in the house, with opposite encounters; composite utterance and contextual Resh Lakish attribution retain uncertainty. Support is within a later rejected analogy, no new legal culpability.')]:
 records=[qm[pref+x] for x in ids];request=req['requests'][n-1]
 assert all(r['evidence']==[request['source_evidence']] for r in records)
 maps.append(dict(request_id=request['id'],source_evidence=request['source_evidence'],corrected_records=records,verdict='PASS_TARGETED_REPAIR',reason=reason))
assert {r['id'] for x in maps for r in x['corrected_records']}==set(qm)
for root,manifest in [(C,'MANIFEST.json'),(P,'hash_manifest.json'),(V,'hash_manifest.json')]:
 for n,v in rd(root/manifest).items():assert h(root/n)==v
assert before=={n:h(J/n) for n in before}
save('REPAIR_MAPPINGS.json',maps)
save('CHECKS.json',dict(status='PASS',pins={str(f):v for f,v in pins.items()},source_and_original391_freezes_unchanged=True,original355records_unchanged=True,all_preexisting_snapshot_records_unchanged=True,new_records=23,supersessions=0,active_dependency_closure=dep,source_quote_checks=quotechecks,coverage_changed=20,cycle_coverage_unchanged=140,observations_changed=4,observations_unchanged=16,changed_refs=sorted(chobs),ordered_proposal_hashes=second['proposals'],native_replay='18 historical plus original cycle7 proposal plus additive correction; exact bytes at both detached checkpoints',report=m.report(s,segs),canonical_files_before_after=before))
save('DELTA_VERIFIED.json',delta)
save('QUALIFICATIONS.json',dict(original391=rd(C/'QUALIFICATIONS.json'),repair_scope='391-R1–R5 discharged only by this additive400 recheck, not by retroactively changing391. All391-U1–U6 and inherited restrictions remain. Newly grouped frames are not independent atomic claim inventories. Support edges relate premises to proposed/rejected analogies and do not restore rejected classifications. Source reader initial omission/self-correction and producer builder failure remain immutable.',representation='Accepted base18 plus original detached proposal then additive correction:20proposal candidate. Original355 records unchanged,23 new records; no insertion or promotion performed by reviewer.'))
save('VERDICT.json',dict(status='PASS_TARGETED_REPAIR_RECHECK',original391_status='REPAIR_REQUIRED remains historical',discharged=['391-R1','391-R2','391-R3','391-R4','391-R5'],proposal_sha256=h(V/'correction_proposal.json'),candidate_sha256=h(V/'candidate_snapshot.json'),conditions='All original391 and inherited qualifications mandatory; no broad semantic rereview or new source credit. Coordinator alone decides promotion.',actual_completed=301,prospective_completed=321,canonical_writes=0,new_source_credit=0))
(O/'REPORT.md').write_text('# 400 Horayot cycle7 targeted repair recheck\n\nPASS for all five391 repair requests. The23 added records preserve the two explicit questions and three narrative premises with exact original source evidence, active links, appropriate grouped metadata and unchanged outcomes/attribution qualifications.\n\nAll355 original proposal records and all previously detached snapshot records remain unchanged. Independently verified20 changed coverage cells and4 changed observations;140 cycle cells and16 observations unchanged. Full18 historical proposals plus original cycle7 proposal plus additive correction reproduce both detached snapshots exactly. Actual301 checkpoint/owner unchanged; candidate321 is not promoted.\n\nOriginal391 failure, source reader self-correction and producer builder error remain immutable. All391 and inherited qualifications remain mandatory, including composite-frame restrictions and proposed/rejected analogy status. No new source credit or canonical mutation. Promotion authority belongs to the coordinator.\n',encoding='utf8')
save('MANIFEST.json',{f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'})
print('PASS',h(O/'MANIFEST.json'),h(O/'VERDICT.json'))
