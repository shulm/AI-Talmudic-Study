import pathlib,json,hashlib,sys,shutil,datetime
B=pathlib.Path('F:/Sefaria_QA/resume_20261206/wave_queues/Arakhin/block_01/returned_artifacts');P=B/'producer_v4';O=B/'v4_recheck';O.mkdir(exist_ok=True)
h=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'));dg=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,x):
 p=O/n;assert not p.exists();p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8');return h(p)
a={'INITIAL_PROPOSAL.json':'21fa38b30f2a5d435369274c46d2df5d3a5abb891be5ef7c496e54613161581f','CANDIDATE.json':'0ad54ac316e3b6118658b9a97f6f7f3a767000a11a6af710ca3f3d0dec00106b','MANIFEST.json':'e180107ae03e2da75b41eb7846b3d069f1be00a40e4c94f3761bebe7662f5da3','FREEZE_MANIFEST.json':'1ebf50e613932de517ee496b8ee888dc528f7f533b958a9aedc1eaabecbac0a3','OBSERVATIONS.json':'412e810326a56861b5ba1dbe985851934acb587c2226abe8d3dd70679cd6ac17'}
checks=[]
for n,v in a.items():assert h(P/n)==v;checks.append(dict(path=str(P/n),sha256=v))
for f in rd(P/'MANIFEST.json')['files']:assert h(P/f['path'])==f['sha256'];checks.append(dict(path=str(P/f['path']),sha256=f['sha256']))
for d,n,expected in [('independent_comparison','MANIFEST.json','bf5998cdfcdc686aaa92424561c5031dccc07c20d18b99328115114590b57e13'),('v3_recheck','MANIFEST.json','a74af6d59e56a113d4b703e7397f5e926e1eb93c10e267ac8a9128f165047ff4'),('independent_source_reader','freeze_manifest.json','10bacddee1b858ab257873d90400083c3c558be85d77ceff33375a95f04bb5e7')]:
 assert h(B/d/n)==expected
 for f in rd(B/d/n)['files']:
  q=pathlib.Path(f['path']);q=q if q.is_absolute() else B/d/q;assert h(q)==f['sha256']
protected={str(p):h(p) for d in ['producer_v1','producer_v2','producer_v3','producer_v4','independent_comparison','v3_recheck','independent_source_reader'] for p in (B/d).rglob('*') if p.is_file()};job=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');canonical={str(job/n):h(job/n) for n in ['CURRENT.json','OWNER.json']}
p3=rd(B/'producer_v3/INITIAL_PROPOSAL.json');p4=rd(P/'INITIAL_PROPOSAL.json');c4=rd(P/'CANDIDATE.json');assert p3['records']==p4['records'];assert rd(B/'producer_v3/CANDIDATE.json')['records']==c4['records']
old={(x['segment_id'],x['layer']):x for x in p3['coverage']};cv={(x['segment_id'],x['layer']):x for x in c4['coverage']};reader=rd(B/'independent_source_reader/observations.json');ords={x['segment_id']:x['original_ordinal'] for x in reader['rows']};delta=[]
for x in p4['coverage']:
 k=(x['segment_id'],x['layer']);before=old[k]
 assert {k:v for k,v in before.items() if k!='rationale'}=={k:v for k,v in x.items() if k!='rationale'}
 if before!=x:
  assert ords.get(x['segment_id']) in [217,219,227];delta.append(dict(ordinal=ords[x['segment_id']],layer=x['layer'],before=before['rationale'],after=x['rationale'],assessment='PASS: removes stale broad attribution/question wording without changing records or outcomes.'))
assert len(delta)==11
for x in p4['coverage']:
 n=ords.get(x['segment_id'])
 if n==227:assert 'No explicit question in this Mishnah segment' not in x['rationale']
 if n==217:assert 'Rav himself' not in x['rationale']
observations=[]
for x in rd(P/'OBSERVATIONS.json')['cells']:
 f=x['source_pass_evidence'];assert h(P/f['path'])==f['sha256'];z=rd(P/f['path']);cell=cv[(x['segment_id'],x['layer'])];assert z['coverage_cell_sha256']==dg(cell);assert z['snapshot_sha256']==a['CANDIDATE.json'] and z['proposal_sha256']==a['INITIAL_PROPOSAL.json']
 n=ords[x['segment_id']]
 if n==227:assert 'No explicit question in this Mishnah segment' not in json.dumps(z)
 if n==217:assert 'Rav himself' not in json.dumps(z)
 observations.append(dict(ordinal=n,layer=x['layer'],cell_sha256=dg(cell),observation_sha256=f['sha256'],assessment='PASS: rebound to v4 exact cell and candidate; prior semantic comparison plus targeted repairs retained.',new_reader_credit=0))
assert len(observations)==160
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
shutil.copytree(P/'detached_job',O/'detached_job');replay=r.replay(O/'detached_job');r.export(O/'detached_job',O/'exports_a');r.export(O/'detached_job',O/'exports_b')
files=lambda p:{q.relative_to(p).as_posix():h(q) for q in p.rglob('*') if q.is_file()};assert files(O/'exports_a')==files(O/'exports_b')==files(P/'exports')
pins=rd(P/'PINS.json');base=rd(job/'snapshots'/(pins['base_snapshot_sha256']+'.json'));recs={x['id']:x for x in c4['records']};repairs=[x for x in base['records'] if 'repair20261130' in x['id']];assert len(repairs)==15 and all(x==recs[x['id']] for x in repairs)
assert protected=={q:h(q) for q in protected};assert canonical=={q:h(q) for q in canonical}
res=dict(actor='/root/arakhin_cycle5_comparator',role='distinct NONBLIND bounded final recheck',status='PASS_WITH_RETAINED_SOURCE_UNCERTAINTIES',comparison_complete=True,promotion_ready=True,promotion_ready_scope='Ready from independent comparator perspective for coordinator-controlled gates and authorized promotion; comparator grants no canonical authority or admission.',canonical_authority=False,canonical_mutation=False,admission=False,ml_eligible=False,anchors=a,bindings=checks,semantic_records_unchanged_from_v3=True,coverage_prose_changes=delta,original_findings=[dict(id='C01',status='resolved',basis='Explicit כיצד question, two answer edges, utterance and all coverage/observation prose now consistent.'),dict(id='C02',status='resolved',basis='Named Rav wig clause separated from anonymous inference in records, coverage and observations.'),dict(id='C03',status='resolved',basis='Named Rava opening separated from anonymous peg clarification; inherited dependencies superseded; literal (לא) and uncertainty retained.'),dict(id='C04',status='resolved',basis='Explicit alternative baraita support edge retained; both traditions and Nahman naming variation retained.')],cell_credit=observations,total_compared_core_cells=160,inherited_changes_reviewed=16,new_core_credit_from_recheck=0,new_source_reader_credit=0,untouched_semantic_pass='Carried from frozen original comparison; not re-performed or counted again.',remaining_source_uncertainties=['7b7 literal parenthetical (לא) polarity unresolved','7b10 short Nahman versus full surrounding Nahman bar Yitzhak attribution tension unresolved'],prior_manifest_sha256=h(B/'independent_comparison/MANIFEST.json'),v3_failed_recheck_manifest_sha256=h(B/'v3_recheck/MANIFEST.json'),reader_freeze_sha256=h(B/'independent_source_reader/freeze_manifest.json'),historical_failures_preserved=['v1 four comparator findings','v2 stale observation prose despite semantic repair; v3 same proposal/candidate','v3 stale candidate227 question rationale detected by comparator; v4 fixes eleven bounded rationale cells'],cost_disclosure='Additional v2/v3/v4 packaging and replay/export work preserved. Comparator v3 binding harness initially used runner newline digest instead of admission digest; corrected locally and replay repeated without frozen/canonical mutation. Exact compute/token cost unavailable, not represented as zero.',limits=['No scholarly expert certification, halachic ruling, global tractate delivery, ML qualification or release admission.','No block2/3 activation; only cores210–229 and16 inherited cells.'])
save('RECHECK.json',res);save('ENGINEERING.json',dict(pass_result=True,replay=replay,exports=files(O/'exports_a'),bound_observation_cells=160,protected_files_unchanged=len(protected),canonical_unchanged=canonical,preserved_historical_repairs=[x['id'] for x in repairs]))
shutil.copyfile(B/'recheck_v4.py',O/'recheck_v4.py')
save('MANIFEST.json',dict(kind='immutable_final_v4_comparator_recheck',completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=res['status'],promotion_ready=True,canonical_authority=False,files=[dict(path=q.relative_to(O).as_posix(),sha256=h(q)) for q in sorted(O.rglob('*')) if q.is_file() and q.name!='MANIFEST.json']))
for n in ['MANIFEST.json','RECHECK.json','ENGINEERING.json']:print(n,h(O/n))
