import pathlib,json,hashlib,ast,copy,datetime,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');RD=B/'review_megillah_next20_20261202';ROOT=B/'compare_megillah_next20_20261202';OUT=ROOT/'reader_native_v2_recheck';OUT.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
expected={'SOURCE_ONLY_TYPED_REPAIR_V2.json':'f9a8dc2439df08ff47b22d5372ba5405d055c67e33de3a36ba9c3976ff9674b8','SOURCE_ONLY_TYPED_REPAIR_V2_AUDIT.json':'ba73a6745d0be2c7227684ff8636024ee5fa2b50c20a3a4387172c8a7df80a07','SOURCE_ONLY_TYPED_REPAIR_V2_SYNTHETIC_STATE.json':'dc9925ab0973577f2a352baa4fe0fbf6c5ada6938a263b21b67a66d8935465fc','SOURCE_ONLY_TYPED_REPAIR_V2_FREEZE_MANIFEST.json':'2808757fc2814a63f70b3f84938078f7a52f922a625cb5955e56a951bdf32d88'}
for n,v in expected.items():assert sha(RD/n)==v
prior=ROOT/'typed_addendum_comparison'; priorhash={str(p):sha(p) for p in prior.glob('*.json')}
R=read(RD/'SOURCE_ONLY_TYPED_ADDENDUM.json');P=read(RD/'SOURCE_ONLY_TYPED_REPAIR_V2.json');S=read(RD/'SOURCE_ONLY_TYPED_REPAIR_V2_SYNTHETIC_STATE.json')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');raw=read(source);segments={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':{'text':s} for i,pg in enumerate(raw['text']) for j,s in enumerate(pg)}
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');runner=HERE/'runner.py';assert sha(runner)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
fn=next(x for x in ast.parse(runner.read_text(encoding='utf-8')).body if isinstance(x,ast.FunctionDef) and x.name=='validate_apply')
def need(c,m):
 if not c:raise AssertionError(m)
env=dict(jsonschema=jsonschema,read=read,HERE=HERE,need=need)
exec(compile(ast.Module(body=[fn],type_ignores=[]),str(runner),'exec'),env)
base=dict(records=[dict(x,review_state='unreviewed',release_state='valid',ml_eligible=False) for x in R['records']],coverage=[dict(x,proposal_execution=R['execution']) for x in R['coverage']],open_tails=R['open_tails'],proposals=S['proposals'],review_state='unreviewed',ml_eligible=False)
result=env['validate_apply'](copy.deepcopy(base),P,segments,{k:R[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
assert result==S
old={x['id']:x for x in R['records']};active={x['id']:x for x in S['records'] if x['release_state']=='valid'};allrec={x['id']:x for x in S['records']}
oldid='readerL06.9b.19.edges.1';newid='readerL06.9b.19.edges.v2.1'
assert len(active)==220 and set(active)==(set(old)-{oldid})|{newid}
assert len(P['records'])==1 and P['records'][0]['supersedes']==oldid
for id,x in old.items():assert {k:v for k,v in allrec[id].items() if k not in ['review_state','release_state','ml_eligible']}==x
c0={(x['segment_id'],x['layer']):x for x in R['coverage']};c1={(x['segment_id'],x['layer']):x for x in P['coverage']};changed=[list(k) for k in c0 if c0[k]!=c1[k]]
tails=sorted(x['id'] for x in active.values() if x['layer']=='structure' and x['content']['boundary']!='closed');assert sorted(P['open_tails'])==tails and len(tails)==5
def graph_checks(records):
 rows=[]
 for x in records.values():
  if x['layer']!='edges':continue
  c=x['content'];a=records[c['source_id']]['layer'];b=records[c['target_id']]['layer'];ok=(a==b=='structure') if c['relation']=='continuation' else (a in ['claims','utterances','questions','positions'] and b in ['claims','utterances','questions','positions'])
  assert ok
  rows.append(dict(id=x['id'],relation=c['relation'],source_id=c['source_id'],source_layer=a,target_id=c['target_id'],target_layer=b,valid=True))
 return rows
reader_graph=graph_checks(active);assert len(reader_graph)==47
producer_path=B/'megillah_next20_detached_20261202/repair_v2/candidate_snapshot.json';assert sha(producer_path)=='585e918f13040f128cbe91505c42475516fe5d3cb4755ef70b359a5d206bd540'
PS=read(producer_path);deps=read(producer_path.parent/'dependencies.json');ps={x['id']:x for x in PS['records'] if x['release_state']=='valid'};pids={x['record_id'] for x in deps['new_records'] if x['record_id'] in ps};producer_graph=graph_checks({k:ps[k] for k in pids})
for x in active.values():
 for e in x['evidence']:assert segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
semantic_changes=dict(replaced_edge=dict(old=old[oldid],new=P['records'][0]),coverage_changed_cells=changed,open_tail_ids=tails,all_prior_claims_positions_questions_attributions_and_other_edges_unchanged=True)
receipt=dict(status='READER_NATIVE_REPAIR_VERIFIED_PRODUCER_BOUNDED_SUPPORT_RETAINED_WITH_R1_R3_QUALIFIERS',missed_prior_checks=dict(prior_verdict_sha256=sha(prior/'FINAL_BOUNDED_VERDICT.json'),disclosure='My prior comparison checked FK existence but omitted native endpoint-layer restrictions and exact active open-tail-ID validation. Its all_foreign_keys_resolve flag remains true but must not be read as native graph PASS. Historical reader had invalid claim→utterance continuation and prose open_tails. Original final verdict and mappings are preserved; this receipt adds the missing checks.'),checks=dict(native_validate_apply_isolated_definition_reexecuted=True,reproduced_reader_frozen_synthetic_state_exactly=True,reader_active_records=220,reader_active_edges=47,reader_coverage_cells=160,exact_active_nonclosed_tail_count=5,explicit_supersession=True,source_spans_exact=True,all_active_edge_endpoint_types_valid=True,producer_candidate_unchanged=True,producer_bounded_edges_rechecked=len(producer_graph),canonical_changes=0),semantic_delta=semantic_changes,reader_semantic_findings_remaining=['R1: inferred premises separately labelled retracted without sufficient source support.','R2: tannaitic response targets retraction-reason assertion instead of preceding legal objections.','R3: initial ורמינהו objection absent from typed reader graph; repaired producer preserves it.'],bounded_producer_assessment='Support for exact corrected producer candidate585e918f remains; P1–P3 resolved. Reader technical correction changes no source doctrine and does not repair or waive R1–R3.',limitations=['Synthetic reader validation only; no canonical job submission or promotion.','No producer/comparator semantic findings were sent to fresh reader by this comparator; exposure provenance remains coordinator-owned.','Sixteen prior comparator context overlaps persist; fresh source-only comparator credit0.','No human certification, full-tractate qualification or ML eligibility.'])
save('ADDITIVE_NATIVE_RECHECK_RECEIPT.json',receipt);save('NATIVE_GRAPH_AND_TAIL_MAPPINGS.json',dict(reader_edges=reader_graph,producer_edges=producer_graph,reader_tails=[dict(id=id,content=active[id]['content'],evidence=active[id]['evidence']) for id in tails]))
assert all(sha(pathlib.Path(p))==h for p,h in priorhash.items())
save('NATIVE_RECHECK_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs={str(RD/n):sha(RD/n) for n in expected},native_runner_sha256=sha(runner),original_source_sha256=sha(source),producer_candidate_sha256=sha(producer_path),preserved_prior_artifacts=priorhash,outputs={n:sha(OUT/n) for n in ['ADDITIVE_NATIVE_RECHECK_RECEIPT.json','NATIVE_GRAPH_AND_TAIL_MAPPINGS.json']},checker_sha256=sha(ROOT/'recheck_reader_native_v2.py'),canonical_mutation=False))
print(json.dumps(dict(checks=receipt['checks'],changed_cells=changed,outputs={n:sha(OUT/n) for n in ['ADDITIVE_NATIVE_RECHECK_RECEIPT.json','NATIVE_GRAPH_AND_TAIL_MAPPINGS.json','NATIVE_RECHECK_FREEZE_MANIFEST.json']}),indent=2))
