import pathlib,json,hashlib,ast,copy,datetime,collections,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');OUT=pathlib.Path(__file__).parent;PD=B/'megillah_cycle3_detached_20261203';RD=B/'review_megillah_cycle3_20261203'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pins={PD/'proposal.json':'2127335c5e30cc8ec43902bcb6ce916275e64d7b7baec26bb90689c3f1633082',PD/'candidate_snapshot.json':'d6d2038fea03bec176d6c26cacc0b836e7f81d22b83e1cd235f9170d9e44dd74',PD/'FREEZE.json':'f0ad6aa094758a5feba37c9b09d3bc522ce9e7e318e070207010c1d0b2b39f85',RD/'MANIFEST.json':'99092b857fd88dc8441f8b8f1dd2088e19680c3d9461da99c242c45686336aea',RD/'TYPED_RECORDS.json':'fc11aa91ad1e5a05af1413fb782a4ca5c3520428060a5b13f6cfcd675f758e0a',B/'megillah_cycle3_readiness_20261203/COMPARATOR_AVAILABILITY.json':'4eb552a69edd1ef45f043894849f1027339e70f6635cda428cf447687254094a'}
A=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/MEGILLAH_CYCLE3_DETACHED_AUTHORIZATION_019.json');pins[A]='483feb7e523beaaac2325d468aa8d50751e8a27f545d166efeec4755df3c7827'
for p,v in pins.items():assert sha(p)==v,str(p)
for n,v in read(PD/'ARTIFACT_MANIFEST.json')['files'].items():assert sha(PD/n)==v
for e in read(RD/'MANIFEST.json')['files']:assert sha(RD/e['path'])==e['sha256']
P=read(PD/'proposal.json');R=read(RD/'TYPED_RECORDS.json');S=read(PD/'candidate_snapshot.json');D=read(PD/'dependencies.json');O=read(PD/'production_observations.json');RI=read(RD/'SOURCE_INVENTORY.json');RO=read(RD/'OBSERVATIONS.json')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');assert sha(source)==P['source_sha256']==R['source_sha256'];raw=read(source)['text'];texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,pg in enumerate(raw) for j,t in enumerate(pg)}
coords=read(A)['core_coordinates'];refs=[x['ref'] for x in coords];idrefs={x['id']:x['ref'] for x in coords}
idrefs.update({x['segment_id']:x['ref'] for x in D['context_only_source_spans']})
for x in RI['segments']:
 idrefs[x['id']]=x['ref'];assert x['text']==texts[x['ref']];assert hashlib.sha256(x['text'].encode()).hexdigest()==x['text_sha256']
refids={v:k for k,v in idrefs.items()};segments={sid:{'text':texts[ref]} for sid,ref in idrefs.items()}
for x in coords:assert hashlib.sha256(texts[x['ref']].encode()).hexdigest()==x['text_sha256']
pr={x['id']:x for x in P['records']};rr={x['id']:x for x in R['records']};sr={x['id']:x for x in S['records']}
pc={(idrefs[x['segment_id']],x['layer']):x for x in P['coverage']};rc={(idrefs[x['segment_id']],x['layer']):x for x in R['coverage']};assert len(pr)==216 and len(rr)==225 and len(pc)==len(rc)==160
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');runner=HERE/'runner.py';assert sha(runner)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
fn=next(n for n in ast.parse(runner.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
env=dict(read=read,HERE=HERE,need=need,jsonschema=jsonschema);exec(compile(ast.Module(body=[fn],type_ignores=[]),str(runner),'exec'),env)
basepath=B/'megillah_cycle2_detached_20261202/candidate_snapshot.json';assert sha(basepath)==D['base_snapshot_sha256'];base=read(basepath)
for x in base['records']:
 for e in x['evidence']:
  if x['layer']=='structure' and x['content']['primary'] and e['start_char']==0:segments.setdefault(e['segment_id'],{'text':e['quote']})
ps=env['validate_apply'](copy.deepcopy(base),P,segments,{k:P[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
assert all(ps[k]==S[k] for k in ['records','coverage','open_tails'])
rs=env['validate_apply'](dict(records=[],coverage=[],open_tails=[],proposals=[],review_state='unreviewed',ml_eligible=False),R,segments,{k:R[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
for x in list(pr.values())+list(rr.values()):
 for e in x['evidence']:assert texts[idrefs[e['segment_id']]][e['start_char']:e['end_char']]==e['quote']
for x in D['new_records']:assert h(sr[x['record_id']])==x['record_sha256']
for id,digest in D['external_record_dependencies'].items():assert h(sr[id])==digest
obs=[]
for c in O['cells']:
 f=PD/c['source_pass_evidence']['path'];assert sha(f)==c['source_pass_evidence']['sha256'];o=read(f);key=(idrefs[c['segment_id']],c['layer']);assert h(dict(pc[key],proposal_execution=P['execution']))==o['coverage_cell_sha256']
 for z in o['observations']:
  for id,digest in z['record_hashes'].items():assert h(sr[id])==digest
  for e in z['source_spans']:assert texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote']
 obs.append(dict(ref=key[0],layer=key[1],path=str(f),sha256=sha(f),observations=o['observations']))
assert len(obs)==46
assert {(x['ref'],x['layer']) for x in obs}=={k for k,c in pc.items() if k[1]=='reconciliation' or not c['record_ids']}
# Manually source-adjudicated semantic claim pairing. Position and graph mapping follows typed IDs, never string similarity alone.
names=['@mg31d_c_rejoicing','praise','nojoy','angels','drowning','self','others','causative','goodperson','sinner','transfer','house','vashti','princes','hamantime','fire','water','relief','mordecaiesther','lion','bear','lionproof','bearproof','persians','persian_eat','persian_flesh','persian_hair','persian_rest','ruler','poor','poor','torah','makh','roof','makhproof','roofproof','notking','righteous','wicked','joycity','confusion','matna','ashi','woe','sale','shmuel_reject','shmuel_loathe','shmuel_destroy','shmuel_covenant','shmuel_god','baraita_reject','baraita_reject','baraita_loathe','baraita_loathe','baraita_destroy','baraita_destroy','baraita_covenant','baraita_covenant','baraita_god','baraita_god','levi','hiyya']
assert len(names)==62
mapping={};kinds={};details={}
for i,n in enumerate(names,1):mapping[f'fresh3.claims.{i:03}']=[n[1:] if n.startswith('@') else 'mg32d_c_'+n];kinds[f'fresh3.claims.{i:03}']='source_semantic_claim_pair_or_finer_atomization'
for i,n in enumerate(['joy','good','night','sing','when','whenall'],1):mapping[f'fresh3.questions.{i:03}']=['mg32d_q_'+n];kinds[f'fresh3.questions.{i:03}']='same_explicit_question_occurrence'
for id,x in rr.items():
 if x['layer'] in ['claims','questions','edges','attributions','positions']:continue
 core={idrefs[e['segment_id']] for e in x['evidence']} & set(refs)
 ids=sorted({n for ref in core for n in pc[(ref,x['layer'])]['record_ids']})
 if id=='fresh3.structure.001':ids+=['mg31d_s_yehoshua']
 if id=='fresh3.utterances.001':ids=['mg31d_u_24'] if 'mg31d_u_24' in sr else [k for k,y in sr.items() if y['layer']=='utterances' and any(e['segment_id']==refids['Megillah 10b:24'] for e in y['evidence'])]
 mapping[id]=ids;kinds[id]='spanning_structure_or_composite_utterance_correspondence'
anames=['@context','y25','y26','god',None,'elazar27','anon_10b_27','abba','ofran','dimi','hanina','y3','elazar6','nahman','rava','rav','shmuel','baraita','levi','hiyya','dimi','resh','josef','resh','matna','ashi']
for i,n in enumerate(anames,1):
 id=f'fresh3.attributions.{i:03}'
 if n=='@context':ids=[k for k,y in sr.items() if y['layer']=='attributions' and any(e['segment_id']==refids['Megillah 10b:24'] for e in y['evidence'])]
 elif n is None:ids=['mg32d_p_angels']
 else:ids=['mg32d_a_'+n]
 mapping[id]=ids;kinds[id]='attribution_scope_pair_not_identical_voice_certification'
for id,x in rr.items():
 if x['layer']!='positions':continue
 mapping[id]=[k for k,y in sr.items() if y['layer']=='positions' and y['content']['claim_id'] in mapping[x['content']['claim_id']]];kinds[id]='position_pair_with_holder_status_condition_differences_retained'
for id,x in rr.items():
 if x['layer']!='edges':continue
 c=x['content'];a=mapping[c['source_id']];b=mapping[c['target_id']]
 ids=[k for k,y in pr.items() if y['layer']=='edges' and y['content']['source_id'] in a and y['content']['target_id'] in b]
 if ids:kind='same_mapped_endpoints_relation_and_explicitness_may_differ'
 else:ids=sorted(set(a+b));kind='relation_in_composite_content_or_different_argument_path_not_edge_equivalence'
 mapping[id]=ids;kinds[id]=kind
 details[id]=dict(reader=c,producer_edges=[pr[k]['content'] for k in ids if k in pr and pr[k]['layer']=='edges'])
assert set(mapping)==set(rr)
for id,ids in mapping.items():assert ids and all(k in sr for k in ids),(id,ids)
def evidence(x):return [dict(e,ref=idrefs[e['segment_id']]) for e in x['evidence']]
def ep(id):return evidence(pr[id])
proofids=['mg32d_p_'+n for n in ['house','lionproof','bearproof','makhproof','roofproof','joycity','confusion']]
findings=[dict(id='C3_P1',kind='required_attribution_qualification',producer_ids=proofids+['mg32d_p_causative','mg32d_a_anon_10b_27','mg32d_u_10b_27'],finding='Embedded דכתיב/שנאמר prooftexts are assigned exclusively to anonymous Gemara without a source-marked speaker switch. Their named prologue scope is established, but the exact historical speaking voice is not. The10b27 ודיקא inference likewise has no new named speaker. Do not present exclusive anonymous authorship as established fact.',requested_repair='Qualify holder/voice and uncertainty as unattributed prooftext within the named prologue, or explicitly retain named-prologue/anonymous editorial alternatives; propagate to dependent positions/utterances/observations. For10b27 preserve Elazar distinction and qualify the ensuing inference voice. Do not blindly replace every holder with the reader named holder. Preserve source spans and argument content.',source_evidence={id:ep(id) for id in proofids+['mg32d_p_causative']},reader_difference='Reader scopes seven prooftexts to named prologues; this is not proof of their historical authorship. Reader explicitly qualifies10b27 alternatives. Its content should not be copied as certainty.')]
notes={
'Megillah 10b:25':'Two distinct questions: outer divine-rejoicing challenge and Yohanan why-no-ki-tov question. Anonymous citation and named explanation kept distinct; context24 is target, no extra core.',
'Megillah 10b:26':'Yohanan verse question, angelic request and quoted divine rhetorical rebuke are separate discourse acts. Both include answer; reader uses request as partial answer and producer uses rebuke as explanatory answer.',
'Megillah 10b:27':'Elazar self/others distinction and ישיש/ישוש inference resolve prior challenge. No retraction of cited verse. C3_P1 requires unmarked inference voice qualification.',
'Megillah 10b:28':'Three recipient/sinner/transfer mappings and Esther-house support. Mordecai first recipient differs from paired Mordecai/Esther recipient. C3_P1 proof voice qualification.',
'Megillah 10b:29':'Elam introduction; king=Vashti and princes=Haman+ten sons. Reader embeds verse within utterance; producer separate verse claim and mapping edges. No missing named sons or invented question.',
'Megillah 10b:30':'Introduction only. No standalone claim/position/question. Producer no edge, reader editorial cross-page quotation edge; shared spanning structure and Dimi continuation suffice.',
'Megillah 11a:1':'Ezra verse, temporal question, Haman-time answer; Dimi attribution inherited from prior segment, not new anonymous speaker.',
'Megillah 11a:2':'Three fire/Nebuchadnezzar, water/Pharaoh, abundance/Haman mappings; order preserved, no competing opinions.',
'Megillah 11a:3':'Yohanan deliverance prologue, temporal question and Mordecai/Esther answer distinct from earlier Yohanan teachings.',
'Megillah 11a:4':'Resh Lakish lion/bear mappings and two prooftexts; embedded Yosef teaching identifies Persians and four bear features. C3_P1 proof voice qualification. Not an endorsed present-day generalization.',
'Megillah 11a:5':'Return to remaining wicked-ruler/poor-people clauses of Resh Lakish prologue after Yosef insertion. Reader propagates inherited-speaker uncertainty; producer attribution is prologue scope, not evidence of a fresh named speech.',
'Megillah 11a:6':'Torah-neglect condition; euphemism שונאו retained; poverty and divine-roofer interpretations each with prooftext. C3_P1 proof voice qualification; no literal unqualified theology.',
'Megillah 11a:7':'Man-not-king interpretation; Haman is not explicitly named. Verse retained broader in producer and utterance in reader; no invented question.',
'Megillah 11a:8':'Rava not Rav. Two mappings and two Shushan proofs separately retained. C3_P1 proof voice qualification.',
'Megillah 11a:9':'Separate Matna and Ashi openings. Printed וגו not expanded. No named disagreement inferred.',
'Megillah 11a:10':'Rav woe wordplay plus sale-into-slavery verse. Juxtaposition with Shmuel is not explicit mutual refutation.',
'Megillah 11a:11':'Shmuel five clauses: Greeks, Nebuchadnezzar, Haman, Persians, Gog/Magog. Distinct from subsequent baraita, no silent harmonization.',
'Megillah 11a:12':'Baraita five clauses with all named deliverers: Chaldeans, Greeks, Haman, Persians, future. Reader splits period and deliverer; producer combines. Original negated covenant-preservation framing retained, no new destruction claim.',
'Megillah 11a:13':'Conditional dispossession verse opening. Reader empty conditions array does not erase explicit אם לא in proposition/evidence; producer explicit condition. No uncited completion.',
'Megillah 11a:14':'Hiyya reversal verse; separate source occurrence from Levi. New lemma15 establishes safe core closure; no enlargement.'}
cells=[]
for ref in refs:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  p=pc[ref,layer];r=rc[ref,layer]
  z='nonzero_both'
  if not p['record_ids'] and not r['record_ids']:z='both_zero_source_supported'
  elif not r['record_ids']:z='reader_rationale_only_reconciliation' if layer=='reconciliation' else 'producer_more_explicit_argument_graph_or_attribution; content_in_reader_utterances_claims'
  elif not p['record_ids']:z='reader_additional_editorial_relation_or_intra_composite_support; producer_content_retained'
  cells.append(dict(ref=ref,layer=layer,producer=p,reader=r,zero_disposition=z,source_assessment=notes[ref],source_evidence=dict(segment_id=refids[ref],start_char=0,end_char=len(texts[ref]),quote=texts[ref])))
recordmaps=[dict(reader_id=id,reader_record=x,reader_record_sha256=h(x),producer_ids=mapping[id],producer_records=[sr[k] for k in mapping[id]],mapping_kind=kinds[id],relation_details=details.get(id),source_evidence=evidence(x)) for id,x in rr.items()]
reverse={id:[rid for rid,ids in mapping.items() if id in ids] for id in pr}
unpaired=[]
for id,x in pr.items():
 if reverse[id]:continue
 unpaired.append(dict(producer_id=id,record=x,source_evidence=evidence(x),disposition='PENDING_MANUAL_DISPOSITION'))
graph=[]
for side,records,allrecords in [('producer',pr,sr),('reader',rr,rr)]:
 for id,x in records.items():
  if x['layer']!='edges':continue
  c=x['content'];sl=allrecords[c['source_id']]['layer'];tl=allrecords[c['target_id']]['layer'];ok=sl==tl=='structure' if c['relation']=='continuation' else sl in ['claims','questions','utterances','positions'] and tl in ['claims','questions','utterances','positions'];assert ok
  graph.append(dict(side=side,id=id,source_layer=sl,target_layer=tl,content=c))
checks=dict(core_count=20,producer_records=len(pr),reader_records=len(rr),producer_cells=160,reader_cells=160,producer_zero_cells=sum(not x['record_ids'] for x in pc.values()),reader_zero_cells=sum(not x['record_ids'] for x in rc.values()),producer_observation_files=len(obs),original_inventory_verified_segments=len(RI['segments']),native_both_pass=True,candidate_records_coverage_tails_reproduced=True,all_evidence_exact=True,all_endpoint_layers_FKs_and_exact_tail_sets_valid=True,primary_partitions_valid=True,producer_dependency_and_observation_bindings_valid=True,canonical_writes=0)
save('WORKING_MAPPINGS.json',dict(checks=checks,reader_to_producer=recordmaps,producer_to_reader=reverse,unpaired_producer=unpaired,cells=cells,graph=graph,producer_observations=obs,reader_observations=RO,producer_tails=P['open_tails'],reader_tails=R['open_tails'],findings=findings))
print(json.dumps(dict(checks=checks,unpaired_producer=[(x['producer_id'],x['record']['layer']) for x in unpaired],relation_differences=[(id,d) for id,d in details.items() if not d['producer_edges'] or any(e['relation']!=d['reader']['relation'] or e['explicitness']!=d['reader']['explicitness'] for e in d['producer_edges'])]),ensure_ascii=False,indent=2))
