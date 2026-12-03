import pathlib,json,hashlib,datetime,ast,copy,collections,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');PD=B/'megillah_cycle2_detached_20261202';RD=B/'review_megillah_cycle2_20261202';OUT=B/'compare_megillah_cycle2_20261202'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
expected={'proposal_v2.json':'b8dffa210b45db200b98035fa027b7307a4b71ca9c1ad1f8b7246bd8c61488b4','candidate_snapshot.json':'1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5','production_observations.json':'dd1283d6012edc7262b33892eea7fa7d3405905d9f4d3bfd29b81b3afe350e20','dependencies.json':'7f750d5b9db3863cb5e8d5a4b0acec88ba92a02af1bcd1f7e5f4b938c4baf426','FREEZE.json':'730e3031151418e80f42fd61a04d026290b79dfa203bb59da00775e71a2a01f8'}
for n,v in expected.items():assert sha(PD/n)==v
assert sha(RD/'typed_records.json')=='37981c2d9661bdb5f4674f3da01a894744e1e38daa5976f38436da6b127fa920';assert sha(RD/'manifest.json')=='9630e5e9170814746d32a5257b0902cdb808244d2c1a1687702acf366386422a'
for n,v in read(RD/'manifest.json')['files'].items():assert sha(RD/n)==v
P=read(PD/'proposal_v2.json');R=read(RD/'typed_records.json');S=read(PD/'candidate_snapshot.json');D=read(PD/'dependencies.json');O=read(PD/'production_observations.json');RDDEP=read(RD/'dependencies.json')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');raw=read(source);texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,pg in enumerate(raw['text']) for j,t in enumerate(pg)}
assert sha(source)==P['source_sha256']==R['source_sha256']=='1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87'
refs=[f'Megillah 10b:{n}' for n in range(5,25)];assert D['core_refs']==refs
idrefs=dict(zip(D['core_ids'],refs));idrefs.update({e['segment_id']:e['ref'] for e in D['context_only_source_spans']});refids={r:id for id,r in idrefs.items()}
def readerref(sid):
 a=sid.split('.');return f'{a[1]} {a[2]}:{a[3]}'
pr={x['id']:x for x in P['records']};rr={x['id']:x for x in R['records']};sr={x['id']:x for x in S['records']};pc={(idrefs[x['segment_id']],x['layer']):x for x in P['coverage']};rc={(readerref(x['segment_id']),x['layer']):x for x in R['coverage']}
assert len(pr)==len(P['records']) and len(rr)==len(R['records']) and len(pc)==len(rc)==160
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');runner=HERE/'runner.py';assert sha(runner)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
fn=next(x for x in ast.parse(runner.read_text(encoding='utf-8')).body if isinstance(x,ast.FunctionDef) and x.name=='validate_apply')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
env=dict(jsonschema=jsonschema,read=read,HERE=HERE,need=need);exec(compile(ast.Module(body=[fn],type_ignores=[]),str(runner),'exec'),env)
basepath=B/'megillah_next20_detached_20261202/repair_v2/candidate_snapshot.json';assert sha(basepath)==D['base_snapshot_sha256'];base=read(basepath)
psegments={id:{'text':texts[ref]} for id,ref in idrefs.items()}
# Native validation rechecks older structure partitions: derive their source text from exact previously frozen structure evidence.
for x in base['records']:
 for e in x['evidence']:
  if e['start_char']==0 and x['layer']=='structure' and x['content']['primary']:psegments.setdefault(e['segment_id'],{'text':e['quote']})
ps=env['validate_apply'](copy.deepcopy(base),P,psegments,{k:P[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
assert ps['records']==S['records'] and ps['coverage']==S['coverage'] and ps['open_tails']==S['open_tails']
rsegments={e['segment_id']:{'text':texts[readerref(e['segment_id'])]} for x in rr.values() for e in x['evidence']};empty=dict(records=[],coverage=[],open_tails=[],proposals=[],review_state='unreviewed',ml_eligible=False)
rs=env['validate_apply'](empty,R,rsegments,{k:R[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
for records,decoder in [(pr,idrefs.get),(rr,readerref)]:
 for x in records.values():
  for e in x['evidence']:assert texts[decoder(e['segment_id'])][e['start_char']:e['end_char']]==e['quote']
for a in D['new_records']:assert h(sr[a['record_id']])==a['record_sha256']
obs=[]
for cell in O['cells']:
 f=PD/cell['source_pass_evidence']['path'];o=read(f);key=(idrefs[cell['segment_id']],cell['layer'])
 assert sha(f)==cell['source_pass_evidence']['sha256'];assert h(dict(pc[key],proposal_execution=P['execution']))==o['coverage_cell_sha256']
 for z in o['observations']:
  for id,v in z['record_hashes'].items():assert h(sr[id])==v
  for e in z['source_spans']:assert texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote']
 obs.append(dict(ref=key[0],layer=key[1],path=str(f),sha256=sha(f),assessments=[z['assessment'] for z in o['observations']]))
assert {(x['ref'],x['layer']) for x in obs}=={k for k,c in pc.items() if k[1]=='reconciliation' or not c['record_ids']}
for x in RDDEP['dependencies']:
 rec=rr[x['record_id']];assert x['links']==rec['links']
 for field,value in x['typed_foreign_keys'].items():assert rec['content'][field]==value and (value is None or value in rr)
# Manually adjudicated claim mapping. Reader finer atomization maps to containing producer proposition, never by name proximity alone.
C={'c4':'@mg29d_c_vayehi','c8joy':'joy','c8analogy':'joycomparison','c9':'deaths','c11a':'either','c11b':'days','c12total':'five','c13':'brothers','c14k':'modesty','c14p':'modesty','c14tamar':'tamar','c14verse':'tamar','c14initial':'tamar','c15cover':'recognize','c15unknown':'recognize','c15k':'reward','c15p':'reward','c15david':'david_descendant','c15repeat':'brothers_repeat','c15isaiah':'isaiah','c16':'ark','c17space':'ten','c17room':'twenty','c17wing1':'wings','c17wing2':'wings','c17miracle':'miracle','c18opening':'babylon','c18name':'script','c18remnant':'language','c18offspring':'kingdom','c18progeny':'vashti','c19':'replacementverse','c20haman':'haman','c20idol':'haman','c20proof':'thornverse','c21mord':'mordecai','c21spice':'mordecai','c21verse':'myrrh','c21targum':'myrrh','c22vashti':'vashtinettle','c22descent':'vashtinettle','c22burn':'burn','c22gold':'burn','c23esther':'esther','c23name':'esther','c23verse':'hadassah','c23reading':'reading','c23purim':'purim','c24':'rejoicing'}
for n,vals in [(5,['ahas','judges','humans']),(6,['migration','amraphel','sword','trespass','hannah']),(7,['samuel','david','house']),(12,['enumerated_ahas','enumerated_judges','enumerated_amraphel','enumerated_ahaz','enumerated_jehoiakim'])]:
 for i,v in enumerate(vals,1):C[f'c{n}_{i}']=v
Q={'q8':'eighth','q13':'significance','q14proof':'source','q14challenge':'cover','q17where':'where'}
for i,v in enumerate(['temple','rachel','dayone','daytwo','daythree','many'],1):Q[f'q10_{i}']=v
mapping={};kinds={};extras={}
for id,x in rr.items():
 short=id.removeprefix('reader2.');l=x['layer'];rfs={readerref(e['segment_id']) for e in x['evidence']};core=rfs & set(refs);ids=[];kind='semantic_correspondence'
 if l=='claims' and short in C:
  v=C[short];ids=[v[1:] if v.startswith('@') else 'mg31d_c_'+v];kind='claim_equivalence_or_finer_reader_atomization'
 elif l=='questions' and short in Q:ids=['mg31d_q_'+Q[short]]
 elif l=='structure':
  ids=sorted({k for ref in core for k in pc[(ref,'structure')]['record_ids']});kind='structure_correspondence'
  if short=='s4':ids=['mg29d_s_vayehi'];kind='inherited_context_structure'
 elif l=='utterances':
  ids=sorted({k for ref in core for k in pc[(ref,'utterances')]['record_ids']});kind='atomic_reader_to_composite_producer_utterance'
 elif l in ['positions','attributions','edges']:continue
 if not core and not ids:kind='context_dependency_not_new_core';ids=['mg31d_c_rejoicing'] if any(r in rfs for r in ['Megillah 10b:25','Megillah 10b:26','Megillah 10b:27']) else ['mg29d_c_vayehi']
 assert all(k in sr for k in ids),(id,ids)
 mapping[id]=ids;kinds[id]=kind
for id,x in rr.items():
 if x['layer']!='positions':continue
 cs=mapping[x['content']['claim_id']];ids=[k for k,y in sr.items() if y['layer']=='positions' and y['content']['claim_id'] in cs]
 mapping[id]=ids;kinds[id]='position_equivalence_or_finer_reader_atomization' if any(k in pr for k in ids) else 'inherited_or_context_dependency'
for id,x in rr.items():
 if x['layer']!='attributions':continue
 rfs={readerref(e['segment_id']) for e in x['evidence']};cand=set(x['content']['candidates']);ids=[]
 for k,y in pr.items():
  if y['layer']!='attributions' or not rfs.intersection(idrefs[e['segment_id']] for e in y['evidence']):continue
  if cand.intersection(y['content']['candidates']) or x['content']['role']=='anonymous' and y['content']['role']=='anonymous':ids.append(k)
 # Attribution semantics may be scoped in producer positions rather than separate authority nodes.
 if not ids:
  cs=set(k for link in x['links'] for k in mapping.get(link,[]))
  ids=[k for k,y in pr.items() if y['layer']=='positions' and y['content']['claim_id'] in cs]
 mapping[id]=ids;kinds[id]='attribution_correspondence_or_holder_in_position' if ids else 'context_or_quoted_voice_not_separate_producer_node'
for id,x in rr.items():
 if x['layer']!='edges':continue
 c=x['content'];a=mapping[c['source_id']];b=mapping[c['target_id']];ids=[];rel=c['relation']
 for k,y in pr.items():
  if y['layer']=='edges' and y['content']['source_id'] in a and y['content']['target_id'] in b:ids.append(k)
 if ids:kind='argument_endpoints_correspond';extras[id]=dict(reader_relation=rel,producer_relations=[pr[k]['content']['relation'] for k in ids])
 elif rel=='continuation' and id=='reader2.econt4':ids=['mg31d_e_join_vayehi'];kind='continuation_link_direction_convention_differs'
 else:ids=sorted(set(a+b));kind='relationship_in_producer_content_or_context_not_standalone_edge'
 mapping[id]=ids;kinds[id]=kind
assert len(mapping)==len(rr)
def ev(n,q):
 ref=f'Megillah 10b:{n}';s=texts[ref];st=s.index(q);return dict(ref=ref,segment_id=refids[ref],start_char=st,end_char=st+len(q),quote=q)
reader_findings=[dict(id='C2_R1',status='reader_correction_requested',reader_ids=['reader2.c13','reader2.q13','reader2.c15repeat','reader2.c15isaiah'],source_evidence=[ev(13,'אמוץ ואמציה אחים הוו'),ev(15,'חזון ישעיהו בן אמוץ')],finding='English Amos should be Amoz/Amotz for אמוץ. Preserve the distinction from עמוס; do not imply Isaiah father was the prophet Amos. Hebrew evidence is exact and producer uses Amotz correctly.',effect='Naming correction to reader prose/claim content, not a producer defect or changed Hebrew source reading.')]
occurrences=[
dict(topic='David',producer_ids=['mg31d_c_david','mg31d_c_david_descendant'],reader_ids=['reader2.c7_2','reader2.c15david'],result='Distinct success/hostility example at10b7 and royal-descendant proof at10b15; final IDs/evidence/edge endpoints preserve both. Original duplicate-ID attempt remains rejected.'),
dict(topic='Brothers tradition',producer_ids=['mg31d_c_brothers','mg31d_c_brothers_repeat'],reader_ids=['reader2.c13','reader2.c15repeat'],result='First transmission/utility question and repeated prophetic-descent proof remain separate occurrences; naming finding C2_R1 does not collapse occurrences.'),
dict(topic='Two wings',producer_ids=['mg31d_c_wings'],reader_ids=['reader2.c17wing1','reader2.c17wing2'],source_evidence=[ev(17,'כנף הכרוב האחד עשר אמות'),ev(17,'וכנף הכרוב האחד עשר אמות')],result='Producer full span includes both repeated measurements; reader first104:127 and second128:152 distinguish occurrences. One comparative producer claim versus two reader claims, not evidence loss.'),
dict(topic='Repeated ויהי בימי examples',producer_ids=['mg31d_c_ahas','mg31d_c_judges','mg31d_c_amraphel','mg31d_c_enumerated_ahas','mg31d_c_enumerated_judges','mg31d_c_enumerated_amraphel'],reader_ids=['reader2.c5_1','reader2.c5_2','reader2.c6_2','reader2.c12_1','reader2.c12_2','reader2.c12_3'],result='Illustrative first occurrences and later five-item enumeration remain separately grounded, not unique-topic counts.'),
dict(topic='Joshua pairings',producer_ids=['mg31d_c_sword','mg31d_c_trespass'],reader_ids=['reader2.c6_3','reader2.c6_4'],result='Drawn sword and Israel trespass examples are distinct exact source intervals.'),
dict(topic='Tamar first reading and correction',producer_ids=['mg31d_c_tamar','mg31d_q_cover','mg31d_c_recognize'],reader_ids=['reader2.c14tamar','reader2.c14verse','reader2.c14initial','reader2.q14challenge','reader2.c15cover','reader2.c15unknown'],result='Reader separates proof example, cited verse, challenged literal causal reading; producer packs proof/verse into c_tamar with explicit objection and correction. Corrected meaning is prior household modesty causing nonrecognition, not a revised biblical quotation.'),
dict(topic='Speakers',result='Biblical Samuel at10b7 is not amora Shmuel; Rabbi Shmuel bar Nahmani transmits Yonatan at14 and speaks prologue at19; Yonatan prologue18 is separate. No Rav–Shmuel dispute inferred.'),
dict(topic='Terminal rejoicing unit',producer_ids=['mg31d_c_rejoicing'],reader_ids=['reader2.c24','reader2.q25','reader2.c25john','reader2.c26god','reader2.c27not','reader2.c27others','reader2.c27word'],result='Core ends mid-argument24. Context25–27 independently read; Yohanan denial and Elazar causative distinction preserved in producer uncertainty/dependencies and reader typed context nodes. Safe semantic end27; next new prologue28. No enlarged core.')]
differences=[
'D1–D7 inherited: granularity and relation density are not agreement scores; local assertion status with qualifications is not final ruling; context records confer no new core; chain array conventions are read with prose; rationale-only reconciliation can be valid; no exhaustive atomization certification.',
'Reader has granular utterances and quoted-authority nodes; producer uses schema-permitted composite utterances and broader attribution scopes. This is not automatic omission.',
'Reader claims wings/rewards/genealogy/prooftexts separately; producer comparative clauses include their content. Two wing occurrences explicitly retained despite one claim.',
'The continuation edge producer mg31d_e_join_vayehi points later→earlier (continuation-of); reader econt4 points earlier→later (continues-to). Native contract fixes endpoint layers but not direction. Semantic adjacency is correct; downstream traversal must choose/document direction before treating arrows as identical. No silent normalization.',
'Reader adds final Megillah-reading/Purim application edges to19 and richer context links; producer retains explicit claims and common prologue scope. These are nonblocking representation differences, not missing textual interpretations.',
'Prior reader R1–R3 remain historical semantic qualifications in cycle1; no claim here that they were repaired or overwritten.'
]
notes={5:'Three separately grounded distress examples.',6:'Five separate pairings; two Joshua occurrences distinct.',7:'Three pairings; biblical Samuel distinct from amora; David-success distinct from15.',8:'Question, joy baraita and repeated-word analogy; answer follows9.',9:'Nadab/Abihu answer is declarative, no new question.',10:'Six separate counterexamples; no independent asserted ruling or held position.',11:'Rav Ashi restricts the universal formula; general/בימי conditions retained.',12:'Count and five occurrences separately inventoried; repeated earlier examples not merged.',13:'Amotz/Amaziah ancestral tradition and utility question; reader English name requires correction.',14:'Transmitter/authority separate; modesty condition, Tamar proof and rejected initial causal construal preserved.',15:'Earlier face covering explains nonrecognition; royal/prophetic descendants, David, repeated tradition and Isaiah proof retained.',16:'New ancestral Ark tradition; proof follows17.',17:'Two identical-wing measurements have distinct occurrences; room/space proof, question and miracle preserved.',18:'Four Babylon mappings; separate prologue, not disagreement with next speaker.',19:'Shmuel bar Nahmani new prologue; explanations continue20–23.',20:'Haman thorn and self-idolatry with prooftext.',21:'Mordecai cypress/spice leadership and Aramaic wordplay; not person transmission chain.',22:'Vashti genealogy via Nebuchadnezzar son; burning agent distinct from Vashti.',23:'Esther/Hadassah, Megillah reading and Purim interpretations retained.',24:'Qualified prologue with25–27 context; open right not final endorsement of God delighting in destruction.'}
recordmap=[]
for id,x in rr.items():
 rfs={readerref(e['segment_id']) for e in x['evidence']};recordmap.append(dict(reader_id=id,layer=x['layer'],reader_record_hash=h(x),scope='core_or_core_link' if rfs & set(refs) else 'context_only',producer_ids=mapping[id],mapping_type=kinds[id],relation_details=extras.get(id),reader_content=x['content'],reader_uncertainty=x['uncertainty'],evidence=[dict(e,source_ref=readerref(e['segment_id']),canonical_segment_id=refids.get(readerref(e['segment_id']))) for e in x['evidence']],findings=['C2_R1'] if id in reader_findings[0]['reader_ids'] else []))
cellmap=[]
for ref in refs:
 n=int(ref.split(':')[1])
 for l in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  a=rc[(ref,l)];b=pc[(ref,l)];zero='not_zero'
  if not a['record_ids'] and not b['record_ids']:zero='both_zero_supported_by_source_pass'
  elif not a['record_ids']:zero='reader_reconciliation_rationale_without_records' if l=='reconciliation' else 'reader_no_separate_attribution_node_for_anonymous_questions; producer frame is compatible'
  elif not b['record_ids']:zero='producer_zero_despite_reader_cross_boundary_context_links; context dependency separately retained'
  cellmap.append(dict(ref=ref,canonical_segment_id=refids[ref],layer=l,reader_ids=a['record_ids'],producer_ids=b['record_ids'],reader_result=a['extraction_result'],producer_result=b['extraction_result'],zero_adjudication=zero,source_assessment=notes[n],source_evidence=dict(start_char=0,end_char=len(texts[ref]),quote=texts[ref]),reader_rationale=a['rationale'],producer_rationale=b['rationale']))
graph=[]
for label,records in [('reader',rr),('producer_new',pr)]:
 allrecords=records if label=='reader' else sr
 for id,x in records.items():
  if x['layer']!='edges':continue
  c=x['content'];a=allrecords[c['source_id']]['layer'];b=allrecords[c['target_id']]['layer'];ok=a==b=='structure' if c['relation']=='continuation' else a in ['claims','utterances','questions','positions'] and b in ['claims','utterances','questions','positions'];assert ok
  graph.append(dict(side=label,id=id,relation=c['relation'],source_id=c['source_id'],target_id=c['target_id'],source_layer=a,target_layer=b))
invalid=read(PD/'proposal.json');counts=collections.Counter(x['id'] for x in invalid['records']);dupes={k:v for k,v in counts.items() if v>1};assert dupes=={'mg31d_c_david':2,'mg31d_p_david':2}
checks=dict(producer_records=len(pr),reader_records=len(rr),producer_cells=len(pc),reader_cells=len(rc),core_count=20,core_codepoints=sum(len(texts[r]) for r in refs),producer_zero_cells=sum(not c['record_ids'] for c in pc.values()),reader_zero_cells=sum(not c['record_ids'] for c in rc.values()),observation_files=len(obs),native_validate_apply_both_pass=True,producer_candidate_reproduced_except_chain_metadata=True,FK_and_endpoint_types_valid=True,exact_active_tail_ids_valid=True,primary_structure_partitions_exact=True,all_original_source_quotes_exact=True,producer_observation_hashes_spans_and_record_cell_bindings_valid=True,reader_dependency_FK_inventory_valid=True,source_occurrence_reconciliation_performed=True,pre_freeze_duplicateIDs_preserved=dupes,canonical_writes=0)
save('EXACT_MAPPINGS.json',dict(reader_to_producer=recordmap,producer_to_reader={id:[rid for rid,ids in mapping.items() if id in ids] for id in pr},cell_mappings=cellmap,graph_endpoint_inventory=graph,observations=obs,occurrence_audit=occurrences,source_aliases=[dict(canonical=id,ref=ref,source_file_sha256=sha(source),text_sha256=hashlib.sha256(texts[ref].encode()).hexdigest()) for id,ref in idrefs.items()]))
save('BOUNDED_VERDICT.json',dict(status='BOUNDED_PRODUCER_SUPPORTED_WITH_READER_NAMING_CORRECTION_AND_REPRESENTATION_QUALIFICATIONS',checks=checks,producer_required_findings=[],reader_findings=reader_findings,occurrence_audit=occurrences,differences=differences,exposure=dict(role='authorized_nonblind_independent_comparator',prior_context_overlap_refs=refs[:9],prior_context_overlap_count=9,fresh_source_only_credit=0,source_independently_read_this_comparison=[f'Megillah 10b:{i}' for i in range(4,29)]),boundary=dict(core_end='Megillah 10b:24',context_end_for_argument='Megillah 10b:27',new_topic_marker='Megillah 10b:28',no_core_enlargement=True),historical_failure=dict(original_invalid_proposal_sha256=sha(PD/'proposal.json'),failure_report_sha256=sha(PD/'PRE_FREEZE_VALIDATION_FAILURE.json'),authoritative_v2_sha256=sha(PD/'proposal_v2.json'),description='Duplicate David claim/position IDs fixed before freeze by renaming descendant occurrence; invalid originals retained.'),limitations=['All20/all8 bounded comparison is not full-tractate scholarly certification.','Reader402 versus producer235 records includes different atomization and typed context; counts do not measure agreement or recall.','Reader naming correction unmade in supplied freeze; no automatic agreement.','Continuation direction convention explicitly differs and requires interpretation; native endpoint validity is not semantic identity.','No canonical promotion, public update, human certification or ML eligibility; global review lead deduplicates credit.']))
inputs={str(PD/n):sha(PD/n) for n in expected};inputs.update({str(RD/n):sha(RD/n) for n in ['typed_records.json','manifest.json','dependencies.json','observations.json','source_inventory.json','exposure.json','validation.json']});inputs[str(source)]=sha(source);inputs[str(runner)]=sha(runner);inputs[str(basepath)]=sha(basepath);inputs[str(PD/'proposal.json')]=sha(PD/'proposal.json');inputs[str(PD/'PRE_FREEZE_VALIDATION_FAILURE.json')]=sha(PD/'PRE_FREEZE_VALIDATION_FAILURE.json')
save('COMPARISON_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=inputs,outputs={n:sha(OUT/n) for n in ['EXACT_MAPPINGS.json','BOUNDED_VERDICT.json','compare.py']},canonical_mutation=False))
print(json.dumps(dict(checks=checks,outputs={n:sha(OUT/n) for n in ['EXACT_MAPPINGS.json','BOUNDED_VERDICT.json','COMPARISON_FREEZE_MANIFEST.json']}),indent=2))

