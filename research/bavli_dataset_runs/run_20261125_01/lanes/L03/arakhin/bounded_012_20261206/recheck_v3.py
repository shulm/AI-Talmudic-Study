import pathlib,json,hashlib,shutil,sys,datetime,collections
B=pathlib.Path('F:/Sefaria_QA/resume_20261206/wave_queues/Arakhin/block_01/returned_artifacts');O=B/'v3_recheck';O.mkdir(exist_ok=True);P=B/'producer_v3'
h=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def save(n,x):
 p=O/n;assert not p.exists();p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8');return h(p)
anchors={'FREEZE_MANIFEST.json':'c503c7624cbabb23b1a8bf49d99e960e95e4b42d04c51c79ac190ed82176b4a3','MANIFEST.json':'ceae84c4812505594657319a856e65d515c721c01d166e66177fb7b40ad26e6d','INITIAL_PROPOSAL.json':'24d78c365f30ebfc1a36e9b46ac31f9cde4963a173254677bb442cb2a8df3b24','CANDIDATE.json':'b66aa680712145df3870bb29c66484562e59eb75030950fb4bf12711f3feadeb','OBSERVATIONS.json':'cad2d5c715ddc28931b073b54dfccd3e6170fe9fc3420798cad12c0e9ee8367e'}
checks=[]
for n,v in anchors.items():assert h(P/n)==v;checks.append(dict(path=str(P/n),sha256=v))
for f in rd(P/'MANIFEST.json')['files']:assert h(P/f['path'])==f['sha256'];checks.append(dict(path=str(P/f['path']),sha256=f['sha256']))
for d,n,expected in [('independent_comparison','MANIFEST.json','bf5998cdfcdc686aaa92424561c5031dccc07c20d18b99328115114590b57e13'),('independent_source_reader','freeze_manifest.json','10bacddee1b858ab257873d90400083c3c558be85d77ceff33375a95f04bb5e7')]:
 assert h(B/d/n)==expected
 for f in rd(B/d/n)['files']:
  p=pathlib.Path(f['path']);p=p if p.is_absolute() else B/d/p;assert h(p)==f['sha256']
protected={str(p):h(p) for d in ['producer_v1','producer_v2','producer_v3','independent_comparison','independent_source_reader'] for p in (B/d).rglob('*') if p.is_file()}
canonical=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');canonical_before={str(canonical/n):h(canonical/n) for n in ['CURRENT.json','OWNER.json']}
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
shutil.copytree(P/'detached_job',O/'detached_job',dirs_exist_ok=True);replay=r.replay(O/'detached_job');r.export(O/'detached_job',O/'exports_a');r.export(O/'detached_job',O/'exports_b')
files=lambda root:{p.relative_to(root).as_posix():h(p) for p in root.rglob('*') if p.is_file()}
assert files(O/'exports_a')==files(O/'exports_b')==files(P/'exports')
p1=rd(B/'producer_v1/INITIAL_PROPOSAL.json');p3=rd(P/'INITIAL_PROPOSAL.json');c3=rd(P/'CANDIDATE.json');records={x['id']:x for x in c3['records']};c1=rd(B/'producer_v1/CANDIDATE.json');oldrecs={x['id']:x for x in c1['records']};reader=rd(B/'independent_source_reader/observations.json');ords={x['segment_id']:x['original_ordinal'] for x in reader['rows']};coverage={(x['segment_id'],x['layer']):x for x in c3['coverage']};c_old={(x['segment_id'],x['layer']):x for x in c1['coverage']}
oldproposal={x['id']:x for x in p1['records']};recorddelta=[dict(id=x['id'],kind='new' if x['id'] not in oldproposal else 'changed_unsubmitted_v1_record',before=oldproposal.get(x['id']),after=x) for x in p3['records'] if oldproposal.get(x['id'])!=x]
celldelta=[]
for key,old in c_old.items():
 new=coverage[key]
 if old!=new:
  substantive=any(old.get(k)!=new.get(k) for k in ['extraction_state','extraction_result','record_ids'])
  celldelta.append(dict(ordinal=ords.get(key[0]),segment_id=key[0],layer=key[1],substantive_cell_change=substantive,rationale_before=old['rationale'],rationale_after=new['rationale'],record_ids=new['record_ids']))
obs=[]
for x in rd(P/'OBSERVATIONS.json')['cells']:
 f=x['source_pass_evidence'];assert h(P/f['path'])==f['sha256'];z=rd(P/f['path']);assert z['coverage_cell_sha256']==hashlib.sha256(json.dumps(coverage[(x['segment_id'],x['layer'])],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert z['snapshot_sha256']==anchors['CANDIDATE.json'];assert z['proposal_sha256']==anchors['INITIAL_PROPOSAL.json'];obs.append(z)
assert len(obs)==160
for n in [217,219,227]:
 z=[x for x in obs if ords[x['segment_id']]==n]
 if n==227:assert all('No explicit question in this Mishnah segment' not in json.dumps(x) for x in z)
# Same semantics as v2; v3 fixes observation prose only.
assert h(B/'producer_v2/INITIAL_PROPOSAL.json')==h(P/'INITIAL_PROPOSAL.json');assert h(B/'producer_v2/CANDIDATE.json')==h(P/'CANDIDATE.json')
pins=rd(P/'PINS.json');base=rd(canonical/'snapshots'/(pins['base_snapshot_sha256']+'.json'));repairs=[x for x in base['records'] if 'repair20261130' in x['id']];assert len(repairs)==15 and all(x==records[x['id']] for x in repairs)
assert protected=={p:h(p) for p in protected};assert canonical_before=={p:h(p) for p in canonical_before}
checks_result=[dict(finding='C01',semantic_record_repair='PASS',observation_prose='PASS',coverage_rationale='FAIL',assessment='Explicit כיצד question and two answer edges are present, but227/questions retains an explicit denial of a question. This stale v2 proposal/candidate prose also persists in v3 exports.'),dict(finding='C02',semantic_record_repair='PASS',observation_prose='PASS',coverage_rationale='QUALIFIED',assessment='Rav named wig clause and anonymous inference are correctly separated. Coverage still starts Rav himself but immediately narrows it explicitly; clean that redundant broad phrase alongside the required227 fix.'),dict(finding='C03',semantic_record_repair='PASS',observation_prose='PASS',coverage_rationale='PASS_WITH_SOURCE_CAUTION',assessment='Inherited claim, position, Rava attribution and dependent distinction superseded correctly. Anonymous peg clarification and named Rava opening separated; literal (לא) uncertainty remains.'),dict(finding='C04',semantic_record_repair='PASS',observation_prose='PASS',coverage_rationale='PASS',assessment='Source-explicit supporting-baraita-to-alternative support edge present at222/225;223 support announcement stays represented in existing utterance/attributions. No need duplicate same edge at223. Nahman naming uncertainty preserved.')]
credit=[dict(ordinal=ords[x['segment_id']],layer=x['layer'],candidate_cell_sha256=hashlib.sha256(json.dumps(coverage[(x['segment_id'],x['layer'])],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),status='repair_required' if ords[x['segment_id']]==227 and x['layer']=='questions' else 'prior_comparison_plus_bounded_recheck',limit='No new source-reader credit; original160-cell reading remains source evidence.') for x in rd(P/'OBSERVATIONS.json')['cells']]
save('RECHECK.json',dict(actor='/root/arakhin_cycle5_comparator',role='NONBLIND targeted recheck',status='REPAIR_REQUIRED_STALE_COVERAGE_RATIONALE',promotion_ready=False,canonical_authority=False,admission=False,ml_eligible=False,anchors=anchors,binding_checks=checks,findings=checks_result,record_deltas=recorddelta,cell_deltas=celldelta,cell_credit=credit,new_core_credit=0,inherited_changes=16,inherited_semantic_content='Unchanged except original accepted structure closure; no new credit',source_cautions=['7b7 parenthesized (לא) polarity unresolved','7b10 short Nahman versus later full Nahman bar Yitzhak identity tension unresolved'],prior_comparison_manifest_sha256=h(B/'independent_comparison/MANIFEST.json'),reader_freeze_sha256=h(B/'independent_source_reader/freeze_manifest.json'),v2_failure_preserved=dict(proposal_candidate_same_as_v3=True,issue='v2 stale observation prose; v3 cleans observations but fails to clean proposal/candidate coverage rationale227/questions',v2_manifest_sha256=h(B/'producer_v2/MANIFEST.json'),v3_prose_repair_log_sha256=h(P/'OBSERVATION_PROSE_REPAIR.json'),resource_cost='Extra v2/v3 packaging/replay/export and comparator recheck occurred; no reliable CPU/token accounting available, not reported as zero.')))
save('ENGINEERING.json',dict(pass_result=True,replay=replay,exports=files(O/'exports_a'),bound_observation_cells=160,unchanged_protected_files=len(protected),canonical_unchanged=canonical_before,preserved_historical_repairs=[x['id'] for x in repairs],engineer_pass_does_not_resolve_semantic_prose_failure=True))
save('REMAINING_REPAIR.json',dict(ordinal=227,layer='questions',field='coverage.rationale',required='Replace No explicit question in this Mishnah segment with a consistent account of explicit כיצד and its two examples; regenerate proposal/candidate and all bound observations/exports in a new immutable version.',additional_cleanup='Remove redundant broad Rav himself phrase from217 utterances/attributions coverage rationale; retain explicit named-clause limitation.',no_expansion='No additional semantic audit requested; four record repairs already verified.'))
manifest=dict(kind='immutable_v3_bounded_recheck',completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='REPAIR_REQUIRED_STALE_COVERAGE_RATIONALE',files=[dict(path=p.relative_to(O).as_posix(),sha256=h(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='MANIFEST.json'])
save('MANIFEST.json',manifest)
for n in ['MANIFEST.json','RECHECK.json','ENGINEERING.json','REMAINING_REPAIR.json']:print(n,h(O/n))
print('substantive changed cells',sum(x['substantive_cell_change'] for x in celldelta),'record changes',len(recorddelta))

