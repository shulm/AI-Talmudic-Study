import json,hashlib,importlib.util,copy
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;A=R/'delegated331_comparison';P=Path('F:/Sefaria_QA/horayot_cycle5_20261202');V=P/'v2';J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot')
def rd(p):return json.loads(p.read_text('utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert h(A/'MANIFEST.json')=='a95178505df96f57c6249c5a69201d84100dbb36f4fa982f5ce9a52bec74e11c'
for n,v in rd(A/'MANIFEST.json')['files'].items():assert h(A/n)==v
for f,v in rd(A/'INTEGRITY.json')['pins'].items():assert h(Path(f))==v
pins={'proposal.json':'ce6b235a9686faec2a959d363efcf5a2bc3ad82f11025985d3b139a82da212f2','candidate_snapshot.json':'56ff06916a963ebe9675d4e96df2e888b939a632bf4f87881115933deaded4f6','EXACT_DIFF.json':'ebf2af474473050f3e28f67fa6c3b6f90712a03ed27a4c747b0ee8dac7b0dd6e','dependency_closure.json':'2e858e156d4de05f50e806786876a3d2879cadab46c6220500a27e18402857e6','source_pass_observations.json':'b51adb6ca7f5f23f352e16682778b375668fc31c5c5f51a172910e7b4fd52488','COVERAGE_OBSERVATION_DELTA.json':'06ec7d2f164640db090f5afbde0d7026dea4325c5e00a35570e061e5bfac5b6e'}
for n,v in pins.items():assert h(V/n)==v
for n,v in rd(V/'PREPARATION_RECEIPT.json')['files'].items():assert h(V/n)==v
T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py');assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
spec=importlib.util.spec_from_file_location('runner338',T);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);j,segs=m.load(J)
job=rd(R/'jobs/bavli_horayot_next319.json');assert h(Path(job['source']['path']))==job['source']['sha256']
for doc in job['common_documents']:assert h(Path(doc['path']))==doc['sha256']
baseh=rd(V/'PREPARATION_RECEIPT.json')['base'];canonical_before=(J/'CURRENT.json').read_bytes();assert rd(J/'CURRENT.json')['snapshot_sha256']==baseh;base=rd(J/'snapshots'/f'{baseh}.json');assert h(J/'snapshots'/f'{baseh}.json')==baseh
s=m.empty();assert len(base['proposals'])==16
for ph in base['proposals']:
 f=J/'proposals'/f'{ph}.json';assert h(f)==ph;old=s['proposals'];s=m.validate_apply(s,rd(f),segs,j);s['proposals']=old+[ph]
assert m.encoded(s)==m.encoded(base)
p1=rd(P/'proposal.json');p2=rd(V/'proposal.json');assert rd(J/'OWNER.json')==dict(owner=p2['owner'],epoch=p2['epoch']);old=s['proposals'];s=m.validate_apply(s,p2,segs,j);s['proposals']=old+[h(V/'proposal.json')];assert m.encoded(s)==(V/'candidate_snapshot.json').read_bytes()
bm={r['id']:r for r in base['records']};sm={r['id']:r for r in s['records']};assert all(sm[k]==v for k,v in bm.items())
sc={(c['segment_id'],c['layer']):c for c in s['coverage']};assert all(sc[(c['segment_id'],c['layer'])]==c for c in base['coverage'])
r1={r['id']:r for r in p1['records']};r2={r['id']:r for r in p2['records']};dep=rd(V/'dependency_closure.json');mapping=dep['dependency_id_mapping'];assert len(mapping)==4;assert set(r1)-set(r2)==set(mapping);assert set(r2)-set(r1)==set(mapping.values());assert len(set(r1)&set(r2))==312;assert all(r1[k]==r2[k] for k in set(r1)&set(r2))
assert {x['supersedes']:x['successor'] for x in dep['draft_supersessions']}==mapping
assert set(dep['direct_semantic_changes'])==set(mapping);assert dep['canonical_supersedes']==[]
assert not (set(mapping)|set(mapping.values()))&set(bm)
diffs=rd(V/'EXACT_DIFF.json');assert len(diffs)==4
sid='seg_eaf4b7c23130247fab88';text=segs[sid]['text'];assert segs[sid]['ref']=='Horayot 9a:10';assert text[47:94].startswith('אשם ודאי') and text[83:94]=='וב"ד פטורין'
checks=[]
for d in diffs:
 oldid=d['v1_id'];newid=d['v2_id'];assert mapping[oldid]==newid;assert d['before']==r1[oldid] and d['after']==r2[newid]
 expected=json.loads(json.dumps(r1[oldid],ensure_ascii=False).replace('hor20261202c5_9a_10_certain_court','hor20261202c5v2_9a_10_certain_court'));expected['evidence']=[dict(segment_id=sid,start_char=47,end_char=94,quote=text[47:94])];assert expected==r2[newid];assert r2[newid]['supersedes'] is None
 checks.append(dict(old_id=oldid,new_id=newid,old_evidence=r1[oldid]['evidence'],new_evidence=r2[newid]['evidence'],semantic_occurrence='PASS: final clause explicitly begins asham vadai and terminates in court exemption; earlier asham talui phrase excluded.'))
# Foreign keys and all references were natively validated; additionally reject any residual failed-draft ID anywhere in active proposal or observations.
assert all(oldid not in json.dumps(p2,ensure_ascii=False) for oldid in mapping)
c1={(x['segment_id'],x['layer']):x for x in p1['coverage']};c2={(x['segment_id'],x['layer']):x for x in p2['coverage']};assert set(c1)==set(c2) and len(c2)==160
changed=[k for k in c1 if c1[k]!=c2[k]];assert len(changed)==5 and {k[0] for k in changed}=={sid};assert {k[1] for k in changed}=={'utterances','claims','attributions','positions','reconciliation'}
for k in changed:
 expected=[mapping.get(x,x) for x in c1[k]['record_ids']];assert expected==c2[k]['record_ids'];assert c2[k]['extraction_state']==c1[k]['extraction_state'];assert c2[k]['extraction_result']==c1[k]['extraction_result'];assert '[47,94)' in c2[k]['rationale'] and '[35,46)' in c2[k]['rationale']
o1={x['segment_id']:x for x in rd(P/'source_pass_observations.json')};o2={x['segment_id']:x for x in rd(V/'source_pass_observations.json')};assert set(o1)==set(o2);assert [k for k in o1 if o1[k]!=o2[k]]==[sid]
assert all(oldid not in json.dumps(list(o2.values()),ensure_ascii=False) for oldid in mapping)
for ob in o2.values():
 seg=segs[ob['segment_id']];assert ob['text_sha256']==hashlib.sha256(seg['text'].encode()).hexdigest()
 for e in ob['source_evidence']:assert seg['text'][e['start_char']:e['end_char']]==e['quote']
 for z in ob['passes']:
  assert z['record_ids']==c2[(ob['segment_id'],z['layer'])]['record_ids'];assert all(q in seg['text'] for q in z['evidence_quotes'])
  if ob['segment_id']==sid and z['layer'] in ['utterances','claims','attributions','positions','reconciliation']:assert text[47:94] in z['evidence_quotes']
delta=rd(V/'COVERAGE_OBSERVATION_DELTA.json');assert delta['unchanged_coverage_cells']==155 and delta['unchanged_core_observations']==19
assert len(delta['coverage'])==5
for d in delta['coverage']:
 k=(d['before']['segment_id'],d['before']['layer']);assert k in changed;assert d['before']==c1[k] and d['after']==c2[k]
print('DELTA KEYS',list(delta))
for key,val in delta.items():
 if isinstance(val,list) and key!='coverage':
  assert len(val)==1 and val[0]['before']==o1[sid] and val[0]['after']==o2[sid]
for n in [287,305]:assert (V/f'INHERITED_REVIEW{n}_QUALIFICATIONS.json').read_bytes()==(P/f'INHERITED_REVIEW{n}_QUALIFICATIONS.json').read_bytes()
report=m.report(s,segs);save('NATIVE_REPORT.json',report)
assert (J/'CURRENT.json').read_bytes()==canonical_before
for n,v in rd(A/'MANIFEST.json')['files'].items():assert h(A/n)==v
for n,v in pins.items():assert h(V/n)==v
save('CHECKS.json',dict(status='PASS_NARROW_REPAIR_RECHECK',pins=pins,original331_manifest=h(A/'MANIFEST.json'),old_error_preserved=True,original_native_validation_pass_did_not_detect_semantic_error=True,new_semantic_occurrence_checks=checks,draft_lineage=dep,native_supersedes=None,native_supersession_reason='Authorized alternative detached proposal against unchanged canonical base; failed draft IDs never canonical. Explicit draft lineage is preserved separately, not falsely declared as accepted-record supersession.',unchanged_producer_records=312,changed_coverage_cells=[dict(segment_id=k[0],layer=k[1]) for k in changed],unchanged_coverage_cells=155,changed_core_observations=1,unchanged_core_observations=19,full_native_replay='16 historical proposals plus corrected candidate, exact candidate bytes',candidate_proposal_count=len(s['proposals']),inherited_records_unchanged=len(bm),inherited_coverage_unchanged=True,inherited_qualifications_preserved=6,canonical_mutations=0))
save('VERDICT.json',dict(verdict='ACCEPT_WITH_QUALIFICATIONS_CANDIDATE_ONLY',repair='331-R1 resolved in corrected candidate only; failed v1 and331 remain immutable',proposal_sha256=h(V/'proposal.json'),candidate_sha256=h(V/'candidate_snapshot.json'),original_comparison_manifest=h(A/'MANIFEST.json'),scope='Narrow affected-family and dependency/coverage/observation recheck; full native replay. No redundant full scholarly re-review.',mandatory_qualifications=rd(A/'VERDICT.json')['qualifications'],inherited_qualifications={str(n):rd(V/f'INHERITED_REVIEW{n}_QUALIFICATIONS.json') for n in [287,305]},blocking_repairs=[],source_context_credit=0,new_source_credit=0,canonical_mutations=0,promotion_authorized=False,ml_eligible=False,admission=False,comparison_effort_recommendation='Affected repair is verified. No further repair effort indicated on this bounded candidate; later authority/publication checks remain separate.'))
(O/'REPORT.md').write_text('# Delegated338 additive narrow repair recheck\n\nACCEPT WITH QUALIFICATIONS, corrected candidate only. All four wrong-occurrence records now cite the full definite-offering clause [47,94), with312other producer records unchanged. Exact draft lineage, active dependencies,5changed coverage cells and1changed core observation verified;155cells and19observations unchanged.\n\nFull pinned native replay of16historical proposals plus corrected candidate reproduces frozen bytes. The failed v1 was never canonical; new IDs appropriately use native supersedes:null with explicit four-record draft lineage. No insertion of the failed candidate is needed.\n\nOriginal331 and v1 remain unchanged, including literal/native validation PASS and semantic anchoring FAIL. Preserve all six inherited qualifications and331 additional qualifications. No new source credit, canonical mutation, promotion, admission or eligibility.\n',encoding='utf8')
save('MANIFEST.json',dict(kind='immutable_delegated338_additive_recheck',files={f.name:h(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}))
print('VERDICT',h(O/'VERDICT.json'));print('MANIFEST',h(O/'MANIFEST.json'));print('REPORT',report)
