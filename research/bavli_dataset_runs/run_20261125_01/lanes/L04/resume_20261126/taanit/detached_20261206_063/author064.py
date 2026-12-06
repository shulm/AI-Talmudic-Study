"""Detached exact-scope authoring; never submits, locks or writes canonical job."""







from pathlib import Path







import sys,json,copy







ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')







sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))







import runner as r







OUT=Path(__file__).resolve().parent







JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')







AUTH=r.read(OUT/'AUTHORIZATION_063.json')







BASE=AUTH['base_snapshot_sha256']







j,ss=r.load(JOB)







assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE







assert r.read(JOB/'OWNER.json')==AUTH['owner']







base=r.read(JOB/"snapshots"/(BASE+".json"))







assert r.sha(r.encoded(base))==BASE







ix={s['ref'].removeprefix('Taanit '):s for s in ss.values()}







contract=r.read(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json')







assert r.sha((ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json').read_bytes())=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'







for path,h in contract['production_files'].items():assert r.sha((ROOT/path).read_bytes())==h,path







for key in ['capacity','neutral_job','verification']:







 d=AUTH[key];assert r.sha(Path(d['path']).read_bytes())==d['sha256'],key







neutral=r.read(AUTH['neutral_job']['path'])







for d in neutral['common_documents']+[neutral['source'],neutral['original_source_schema'],neutral['native_validator']]:assert r.sha(Path(d['path']).read_bytes())==d['sha256']







for d in AUTH['core_coordinates']:







 s=ss[d['id']];assert all(s[k]==v for k,v in d.items())







assert len(AUTH['core_coordinates'])==20



assert len(base['proposals'])==64



assert r.sha((OUT/'AUTHORIZATION_063.json').read_bytes())=='587b7e1aa39595c43f27391a152098e65769a2284a6476a9f6c127f2fc5be5c1'







assert set(r.report(base,ss)['completed_by_layer'].values())=={781}







# Replay raw accepted bytes, not recanonicalized inputs; no canonical lock or write.







history=r.empty()







for h in base['proposals']:







 raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h







 previous=history['proposals'];history=r.validate_apply(history,json.loads(raw),ss,j);history['proposals']=previous+[h]







assert r.encoded(history)==r.encoded(base)







# The parent explicitly authorized bounded P01 repair at2026-12-06 19:05 UTC.
COMP=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/taanit_next20d_20261206')
assert r.sha((COMP/'FREEZE.json').read_bytes())=='3e42c7beaa2d6aea7d4d9de1452a37866eb71d0e43df893e14bd5c7613817304'
assert r.sha((COMP/'FINDINGS.json').read_bytes())=='5f3a87cca4a32f64cfdc6c821a860b1b6b9cf8afed3ac9fb3c1dcb18d7de0107'
findings=r.read(COMP/'FINDINGS.json')
for n,h in r.read(OUT/'PACKAGE_MANIFEST.json')['artifacts'].items():assert r.sha((OUT/n).read_bytes())==h
raw063=(OUT/'proposal.json').read_bytes();h063=r.sha(raw063)
assert h063=='e1c851791fbe5173975d63cd3078e69976ade652a5d301890a633212a0aeb7cc'
previous=history['proposals'];history=r.validate_apply(history,json.loads(raw063),ss,j);history['proposals']=previous+[h063]
assert r.encoded(history)==(OUT/'detached_snapshot.json').read_bytes()
base063=history
P={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}
P.update(owner=AUTH['owner']['owner'],epoch=3,execution=dict(route='interactive_agent',agent_id='/root/ta063_writer',model_id=None),records=[],coverage=[],open_tails=list(base063['open_tails']))
def ev(ref,quote):
 s=ix[ref];assert s['text'].count(quote)==1;a=s['text'].index(quote)
 return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
core_ev=ev('28a:4',"כל יום שיש בו הלל אין בו מעמד כו'")
morning_ev=ev('26a:9','כל יום שיש בו הלל אין מעמד בשחרית')
claim='ta.det064.hallel.no.morning.maamad'
lemma='ta.det063.hallel.lemma'
unc=['The abbreviated28a4 citation is bounded by the explicit Shacharit wording at26a9. It does not suppress every maamad all day.','The הללו/הללו demonstratives in the following answer remain unresolved; this repair does not assign their referents.','26a10 changes Musaf/wood Mincha-Neila allocation; it does not explicitly retract the Hallel/Shacharit clause.']
def add(ident,layer,content,links,evidence=None):
 P['records'].append(dict(id=ident,layer=layer,evidence=evidence or [core_ev,morning_ev],content=content,origin='source_paraphrase',uncertainty=unc,links=links))
add(claim,'claims',dict(proposition='On a day with Hallel there is no morning maamad; the abbreviated quoted lemma at28a4 is limited by its full Mishnah wording at26a9.',conditions=['day with Hallel','Shacharit maamad'],scope='Cited Mishnah rule atTaanit28a4, with explicit morning scope supplied byTaanit26a9; not a whole-day cancellation',assertion_mode='asserted'),[lemma])
add(claim+'.a','attributions',dict(surface='quoted Mishnah: כל יום שיש בו הלל',role='anonymous',candidates=[],scope=claim,transmission_chain=[]),[claim])
add(claim+'.p','positions',dict(holder_candidates=[],claim_id=claim,question_id=None,conditions=['day with Hallel','Shacharit maamad'],local_status='Cited Mishnah rule, morning-limited. No newly named speaker assigned to the abbreviated lemma and no resolution of following demonstratives.'),[claim])
add(claim+'.quotation','edges',dict(source_id=lemma,target_id=claim,relation='quotation',explicitness='source_explicit'),[lemma,claim],evidence=[core_ev])
active063={x['id']:x for x in base063['records'] if x['release_state']=='valid'}
assert active063[lemma]['layer']=='utterances'
assert active063[lemma]['content']['textual_voice']=='quoted Mishnah'
allrows=list(active063.values())+P['records']
for old in json.loads(raw063)['coverage']:
 cv=copy.deepcopy(old)
 if cv['layer']!='reconciliation':
  cv['record_ids']=[x['id'] for x in allrows if x['layer']==cv['layer'] and any(e['segment_id']==cv['segment_id'] for e in x['evidence'])]
  cv['extraction_result']='records_found' if cv['record_ids'] else 'none_found_after_pass'
 if cv['segment_id']==ix['28a:4']['id']:
  cv['rationale']+=' Bounded064 P01 repair reread: explicit Hallel/no-maamad cited proposition now present with26a9 morning limitation; original quoted utterance reused, new anonymous attribution/position and quotation edge.26a10 reversal checked for scope; it addresses Musaf/wood allocation, not an explicit Hallel-clause reversal. Demonstratives remain unresolved.'
 else:cv['rationale']+='064 carries forward the exact063 source-pass result; no new semantic pass or additional core credit claimed for this unchanged cell.'
 P['coverage'].append(cv)
assert len(P['coverage'])==160
state=r.validate_apply(base063,P,ss,j);hp=r.sha(r.encoded(P));state['proposals']=base063['proposals']+[hp]
report=r.report(state,ss)
assert set(report['completed_by_layer'].values())=={801}
assert set(report['next_unprocessed_by_layer'].values())=={'Taanit 28a:10'}
A={x['id']:x for x in state['records'] if x['release_state']=='valid'}
assert all(r.encoded(A[k])==r.encoded(v) for k,v in active063.items())
assert P['open_tails']==base063['open_tails']
seed={x['id'] for x in P['records']}|{i for cv in P['coverage'] for i in cv['record_ids']}
closure=set(seed);todo=list(seed)
while todo:
 x=A[todo.pop()];c=x['content'];ds=set(x['links'])
 if x['layer']=='attributions':
  ds.add(c['scope']);assert A[c['scope']]['layer'] in ['utterances','claims','questions','positions']
 if x['layer']=='positions':
  ds.add(c['claim_id']);assert A[c['claim_id']]['layer']=='claims'
  if c['question_id']:ds.add(c['question_id']);assert A[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':ds.update([c['source_id'],c['target_id']])
 for d in ds:
  assert d in A and d in x['links'],(x['id'],d)
  if d not in closure:closure.add(d);todo.append(d)
for cv in P['coverage']:
 if cv['layer']!='reconciliation':assert set(cv['record_ids'])=={x['id'] for x in A.values() if x['layer']==cv['layer'] and any(e['segment_id']==cv['segment_id'] for e in x['evidence'])}
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
assert r.read(JOB/'OWNER.json')==AUTH['owner']
for x in r.read(OUT/'INHERITED_QUALIFICATIONS.json')['records']:assert r.sha(Path(x['path']).read_bytes())==x['sha256']
receipt=dict(status='PASS_NATIVE_FULL64_PLUS063_PLUS064_AND_SCOPED_160CELL_CLOSURE',actual_start_utc='2026-12-06T19:05:36+00:00',base_snapshot_sha256=BASE,base063_sha256=r.sha(r.encoded(base063)),proposal063_sha256=h063,proposal064_sha256=hp,candidate064_sha256=r.sha(r.encoded(state)),accepted_raw_proposals_replayed=64,detached_proposals_replayed=2,new_records=4,new_core_credit=0,core_cells=160,completed_each_pass=801,next_unprocessed='Taanit 28a:10',scope_dependency_count=len(closure),scope_dependency_ids=sorted(closure),full_history_scope='NOT_CLEAN; four inherited malformed attribution scopes remain outside this scoped closure',checks=['native schema/source quotes and codepoint offsets','64 raw accepted proposals plus063 then064 native replay','unchanged active063 rows','all160 core cells reverse-coverage closure','native primary character partitions and unchanged open tails','claim-scoped attribution allowed and validated','192historical bindings unchanged','canonical owner/current unchanged'],canonical_writes=0,admission=False,ml_eligible=False)
disposition=dict(status='P01_REPAIRED_PENDING_SAME_COMPARATOR_RECHECK',actual_start_utc='2026-12-06T19:05:36+00:00',producer_finding=findings['producer_findings'],repair='Added core-evidenced morning-bounded Hallel/no-maamad proposition, attribution, position and quotation edge; reused original lemma utterance. Source26a9 supplies morning;26a10 reversal checked and not generalized. No original063 record modified.',reader_findings_preserved=findings['reader_findings'],granularity_preserved=findings['granularity'],uncertainties_preserved=findings['unresolved'],historical_qualifications_sha256=r.sha((OUT/'INHERITED_QUALIFICATIONS.json').read_bytes()),comparator_freeze_sha256=r.sha((COMP/'FREEZE.json').read_bytes()),comparator_findings_sha256=r.sha((COMP/'FINDINGS.json').read_bytes()),new_source_credit=0,admission=False,ml_eligible=False)
outputs={'proposal064.json':r.encoded(P),'detached_snapshot064.json':r.encoded(state),'VALIDATION064.json':r.encoded(receipt),'DISPOSITION064.json':r.encoded(disposition)}
if '--verify-only' in sys.argv:
 for n,data in outputs.items():assert (OUT/n).read_bytes()==data,n
 f=r.read(OUT/'FREEZE064.json');assert f['author_sha256']==r.sha(Path(__file__).read_bytes())
 for n,data in outputs.items():assert f['artifacts'][n]==r.sha(data)
 print(json.dumps(dict(status='PASS_READ_ONLY_FULL64_PLUS063_PLUS064',proposal064_sha256=hp,candidate064_sha256=receipt['candidate064_sha256'],core_cells=160,canonical_writes=0)))
else:
 from datetime import datetime,timezone
 for n,data in outputs.items():r.immutable(OUT/n,data)
 f=dict(status='FROZEN_ADDITIVE064_BOUNDED_P01_REPAIR',actual_start_utc='2026-12-06T19:05:36+00:00',frozen_at_utc=datetime.now(timezone.utc).isoformat(),author_sha256=r.sha(Path(__file__).read_bytes()),artifacts={n:r.sha(data) for n,data in outputs.items()},original063_manifest_sha256=r.sha((OUT/'PACKAGE_MANIFEST.json').read_bytes()),historical_qualifications_sha256=r.sha((OUT/'INHERITED_QUALIFICATIONS.json').read_bytes()),comparator_freeze_sha256=r.sha((COMP/'FREEZE.json').read_bytes()),new_records=4,core_cells=160,projected_completed_each_pass=801,new_core_credit=0,canonical_writes=0,independent_recheck='pending',admission=False,ml_eligible=False)
 r.immutable(OUT/'FREEZE064.json',r.encoded(f));print(json.dumps(dict(status='FROZEN064',proposal064_sha256=hp,candidate064_sha256=receipt['candidate064_sha256'],freeze064_sha256=r.sha((OUT/'FREEZE064.json').read_bytes()))))
