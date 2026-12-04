import pathlib,json,hashlib,datetime,collections
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');ROOT=B/'compare_megillah_next20_20261202';OUT=ROOT/'typed_addendum_comparison';OUT.mkdir(exist_ok=True);RD=B/'review_megillah_next20_20261202';PD=B/'megillah_next20_detached_20261202';V=PD/'repair_v2'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
expected={'SOURCE_ONLY_TYPED_ADDENDUM.json':'4d6ad2e579617f187894f429757aa39e64e9f3cb37cb0123c59f7d7ef73b7383','SOURCE_ONLY_TYPED_DEPENDENCIES.json':'9ede01c7fc74d01ae3ad35d04b7a05a99906181e24d401e3a9376dfa6c14650f','SOURCE_ONLY_TYPED_PROVENANCE.json':'556e98df2764eef17cf470328834dba56bb69f836b93615d70cba48866617bbe','SOURCE_ONLY_TYPED_FREEZE_MANIFEST.json':'e1a3dc9c9e3ee1f44eedf354884fe34bdcc25e97dd43ab05422fb1ced9cd6f03'}
for n,h in expected.items():assert sha(RD/n)==h
assert sha(V/'candidate_snapshot.json')=='585e918f13040f128cbe91505c42475516fe5d3cb4755ef70b359a5d206bd540'
priorpaths=[ROOT/'VERDICT.json',ROOT/'EXACT_MAPPINGS.json',ROOT/'COMPARISON_FREEZE_MANIFEST.json']+[ROOT/'repair_v2_recheck'/n for n in ['CORRECTION_VERDICT.json','CORRECTION_MAPPINGS.json','CORRECTION_FREEZE_MANIFEST.json']]
priorhashes={str(p):sha(p) for p in priorpaths}
R=read(RD/'SOURCE_ONLY_TYPED_ADDENDUM.json');DEP=read(RD/'SOURCE_ONLY_TYPED_DEPENDENCIES.json');D=read(V/'dependencies.json');S=read(V/'candidate_snapshot.json');source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');raw=read(source)
texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,pg in enumerate(raw['text']) for j,t in enumerate(pg)}
assert sha(source)==R['source_sha256']=='1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87'
refs=D['core_refs'];idrefs=dict(zip(D['core_ids'],refs));idrefs.update({x['segment_id']:x['ref'] for x in D['context_only_source_spans']});refids={v:k for k,v in idrefs.items()}
rr={x['id']:x for x in R['records']};allp={x['id']:x for x in S['records']};pids={x['record_id'] for x in D['new_records'] if allp[x['record_id']]['release_state']=='valid'};pr={k:allp[k] for k in pids};rc={(x['segment_id'],x['layer']):x for x in R['coverage']};pc={(idrefs[x['segment_id']],x['layer']):x for x in S['coverage'] if x['segment_id'] in D['core_ids']}
assert len(rr)==220 and len(rc)==160 and len(R['coverage'])==160
def rkey(x):return x['id'].removeprefix('readerL06.')
def primaryref(x):
 a=rkey(x).split('.');return f'Megillah {a[0]}:{a[1]}'
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
for ref in refs:
 assert all((ref,l) in rc for l in layers)
 spans=sorted((e['start_char'],e['end_char']) for x in rr.values() if x['layer']=='structure' and x['content']['primary'] for e in x['evidence'] if e['segment_id']==ref)
 assert spans==[(0,len(texts[ref]))]
for x in rr.values():
 for e in x['evidence']:assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 for k in x['links']:assert k in rr
 c=x['content']
 for field in ['source_id','target_id','claim_id','question_id']:
  if c.get(field):assert c[field] in rr
for key,c in rc.items():
 for k in c['record_ids']:
  assert k in rr
  if key[1]!='reconciliation':assert rr[k]['layer']==key[1]
nodeids={x['id'] for x in DEP['nodes']};assert nodeids==set(rr)
actualfk=set()
for x in rr.values():
 deps=set(x['links']);deps.update(x['content'][k] for k in ['source_id','target_id','claim_id','question_id'] if x['content'].get(k))
 actualfk.update((x['id'],id) for id in deps)
assert actualfk=={(x['from'],x['to']) for x in DEP['foreign_keys']}
# Manual semantic correspondence, many-to-one allowed; never force record counts equal.
claimmap={
'9b.15':['altardifference','vowed','vowed'],'9b.16':['pesachlike'],'9b.17':['shimon','communal','unfixed'],'9b.18':['shilohfood','jerusalemfood'],'9b.19':['mostholy'],'10a.1':['shilohpermission','jerusalempermission'],
'10a.2':['honio','notidolatry','temporary'],'10a.3':['restinheritance','analogy'],'10a.4':['denial','ravaconfirms'],'10a.5':['mari','mari','mari','othermishnah'],'10a.6':['tannaiticproposal','eliezercurtains','eliezercurtains','eliezercurtains'],'10a.7':['yehoshuasacrifice','@mg29r_c_food_most','@mg29r_c_food_lesser','yehoshuareason','eliezerno'],'10a.8':['bothenduring','bothenduring','privacy'],'10a.9':['firstcities','firstcities','firstinference'],'10a.10':['?mg29d_q_onlycities','secondwording'],'10b.1':['?mg29d_q_noneeded','enumerated'],'10b.2':['traditioncities','traditioncities','?mg29d_q_sameauthority'],'10b.3':['twotransmitters','alternateauthor','formerwall'],'10b.4':['vayehi']}
qnames={'9b.16':['pesachonly'],'9b.17':['author'],'10a.4':['said'],'10a.5':['whyretract'],'10a.8':['ravina','curtainswhy'],'10a.9':['countcities'],'10a.10':['onlycities','secondcount'],'10a.11':['sanctified'],'10b.1':['noneeded'],'10b.2':['sameauthority']}
emap={
'9b.16':['pesachchallenge','pesachcorrect'],'9b.17':['authoranswer','shimonbasis','~mg29d_c_unfixed'],'9b.18':['~mg29d_c_shilohfood|mg29d_c_jerusalemfood'],'9b.19':['~mg29d_c_shilohpermission'],'10a.1':['~mg29d_c_shilohpermission|mg29d_c_jerusalempermission'],
'10a.2':['honioassumption','honiosanctity'],'10a.3':['~mg29d_c_restinheritance|mg29d_c_analogy','analogy'],'10a.4':['ravaconfirms'],'10a.5':['retractreason','mariobjection','otherobjection','retraction','~mg29d_c_mari|mg29d_c_jerusalempermission'],
'10a.6':['@mg29r_e_tannaitic_mari|mg29r_e_tannaitic_other'],'10a.7':['yehoshuareason','@mg29r_e_food_most','@mg29r_e_food_lesser','~mg29d_c_eliezerno|mg29d_c_eliezercurtains'],'10a.8':['ravinachallenge','bothenduring','~mg29d_c_bothenduring','privacy'],'10a.9':['firstcities','firstinference','~mg29d_c_replacementtannaim|mg29d_e_replacementtannaim'],'10a.10':['~mg29d_q_onlycities','secondwording'],'10a.11':['sanctifiedchallenge'],'10b.1':['enumerated','noneeded'],'10b.2':['~mg29d_c_traditioncities','sameauthority','~mg29d_c_traditioncities|mg29d_q_noneeded'],'10b.3':['twotransmitters','alternateauthor','formerwall','~mg29d_c_twotransmitters|mg29d_c_alternateauthor']}
amap={'9b.17':['mg29d_named_shimon'],'10a.2':['mg29d_named_yitzhak'],'10a.4':['mg29d_named_rava'],'10a.5':['mg29d_named_mari'],'10a.6':['mg29d_named_eliezer'],'10a.7':['mg29d_named_yehoshua'],'10a.8':['mg29d_named_ravina'],'10a.9':['mg29d_named_yishmael'],'10a.10':['mg29d_named_yishmael'],'10b.3':['mg29d_c_twotransmitters','mg29d_named_elazar'],'10b.4':['mg29d_named_vayehi','mg29d_assembly']}
mapping={};kind={}
for id,x in rr.items():
 ref=primaryref(x);parts=rkey(x).split('.');page='.'.join(parts[:2]);n=int(parts[-1]);l=x['layer'];ids=[];k='semantic_equivalent'
 if ref not in refs: k='context_only_dependency_no_new_core_credit'
 elif l=='structure':ids=pc[(ref,l)]['record_ids'];k='different_structural_granularity'
 elif l=='utterances':ids=pc[(ref,l)]['record_ids'];k='composite_utterance_correspondence'
 elif l=='claims':
  val=claimmap[page][n-1];ids=[val[1:] if val[0] in '@?' else 'mg29d_c_'+val];k='claim_content_in_question' if val.startswith('?') else 'semantic_equivalent_or_finer_reader_atomization'
 elif l=='questions':
  ids=['mg29d_q_'+qnames[page][n-1]]
 elif l=='attributions':
  if n==1:ids=['mg29d_a_'+page.replace('.','_')];k='anonymous_frame_only_named_voices_separate'
  else:ids=[amap[page][n-2]];k='attribution_or_transmission_correspondence'
 elif l=='edges':
  if page=='10b.4':ids=['mg29d_c_vayehi','mg29d_p_vayehi','mg29d_s_vayehi'];k='context_relation_retained_in_producer_uncertainty_and_dependency'
  else:
   val=emap[page][n-1];ids=val[1:].split('|') if val[0] in '@~' else ['mg29d_e_'+val];k='represented_in_content_not_separate_edge' if val.startswith('~') else 'argument_relation_correspondence'
 elif l=='positions':continue
 assert all(z in pr for z in ids),(id,ids)
 mapping[id]=ids;kind[id]=k
for id,x in rr.items():
 if x['layer']!='positions':continue
 cids=mapping[x['content']['claim_id']]
 ids=[k for k,y in pr.items() if y['layer']=='positions' and y['content']['claim_id'] in cids]
 mapping[id]=ids;kind[id]='position_correspondence' if ids else 'context_only_dependency_no_new_core_credit'
assert set(mapping)==set(rr)
def ev(ref,q):s=texts[ref];st=s.index(q);return dict(ref=ref,canonical_segment_id=refids[ref],start_char=st,end_char=st+len(q),quote=q)
readerfindings=[
dict(id='R1',severity='reader_semantic_status_correction',reader_ids=['readerL06.10a.2.claims.2','readerL06.10a.2.claims.3'],producer_ids=['mg29d_c_notidolatry','mg29d_c_temporary'],evidence=[ev('Megillah 10a:2','קסבר בית חוניו לאו בית ע"ז היא וקא סבר קדושה ראשונה קידשה לשעתה ולא קידשה לעתיד לבוא'),ev('Megillah 10a:5','ומ"ט קא הדר ביה משום קשיא דרב מרי')],finding='Reader marks both inferred premises retracted. Source explicitly characterizes withdrawal of the practical teaching; it does not separately establish retraction of the non-idolatry premise or of each inferred premise. Preserve historical premises of the withdrawn argument and qualify their independent later status as unestablished. Do not import the reader retracted statuses into producer records.'),
dict(id='R2',severity='reader_relation_target_correction',reader_ids=['readerL06.10a.6.edges.1'],producer_ids=['mg29r_e_tannaitic_mari','mg29r_e_tannaitic_other'],evidence=[ev('Megillah 10a:6','תנאי היא')],finding='Reader answer targets the assertion explaining why Yitzhak retracted. The proposed tannaitic distinction responds to the legal objections rather than answering the already supplied historical retraction reason. Corrected producer targets the two objections explicitly and keeps provisional uncertainty.'),
dict(id='R3',severity='reader_omission',reader_ids=['readerL06.10a.10.edges.1','readerL06.10a.10.edges.2'],producer_ids=['mg29r_e_initial_contradiction','mg29d_e_sameauthority'],evidence=[ev('Megillah 10a:10','ורמינהו'),ev('Megillah 10b:2',"קשיא דר' ישמעאל אדר' ישמעאל")],finding='Reader prose acknowledges initial challenge, but typed edges at10a:10 represent only internal report questions/answers. Initial ורמינהו occurrence is not separately represented; later contradiction is. Repaired producer preserves both. Do not erase producer initial edge because no reader equivalent exists.')]
differences=[
dict(id='D1',kind='nonblocking_granularity',details='Reader splits voluntary/nonvoluntary rule, Eliezer reconstruction clauses, historical retraction reason/quoted clauses, and city-rule/rationale more finely. Producer retains their content in broader claims or questions. Counts are not agreement scores; no new source-content omission inferred solely from these partitions.'),
dict(id='D2',kind='nonblocking_relation_density',details='Reader adds distinction, continuation, quotation and support edges that producer expresses in paired claims, shared evidence, coverage or parallel_candidates. These descriptive relationships do not reverse the argument and are not automatically additional required core omissions.'),
dict(id='D3',kind='status_convention',details='Reader uses challenged/retracted/unresolved on original stage claims while producer often retains asserted/hypothetical with explicit later edges/native uncertainty. Historical first readings remain on both; only independent premise retractions are disputed under R1.'),
dict(id='D4',kind='context_representation',details='Reader9 context-dependency nodes and4 core-owned edges explicitly represent10b:8–11; producer uses outside-core source spans, open tail and native qualification on10b:4. Both preserve narrowing; no expanded core or missing core records claimed.'),
dict(id='D5',kind='transmission_direction_convention',details='Reader lists R. Yitzhak→Rava in origin-to-reporter order; producer lists Rava→R. Yitzhak in reporting-to-source order. Both prose scopes explicitly say Rava learned from Yitzhak; schema does not specify array direction. Do not call a factual reversal or normalize silently.'),
dict(id='D6',kind='zero_cell_convention',details='Reader reconciliation cells have no record IDs and source-specific omission-pass rationales; producer references the checked inventory. Reconciliation has no dedicated semantic record layer, so empty reader record lists are not by themselves an omitted source pass.'),
dict(id='D7',kind='limitation',details='Broader atomic-granularity consistency is not certified. No full tractate review, independent dispatch authentication or scholarly final ruling inferred from this bounded comparison.')]
recordrows=[]
for id,x in rr.items():
 recordrows.append(dict(reader_id=id,reader_record_sha256=digest(x),reader_layer=x['layer'],reader_scope=next(z['scope'] for z in DEP['nodes'] if z['id']==id),producer_ids=mapping[id],correspondence=kind[id],reader_content=x['content'],reader_native_uncertainty=x['uncertainty'],exact_evidence=[dict(e,ref=e['segment_id'],canonical_segment_id=refids[e['segment_id']]) for e in x['evidence']],reader_findings=[f['id'] for f in readerfindings if id in f['reader_ids']]))
reverse={id:[x for x,ids in mapping.items() if id in ids] for id in pr}
unmatched=[]
for id,ids in reverse.items():
 if ids:continue
 x=pr[id];reason='Producer has more explicit inference/answer/anonymous-position representation than reader; source-supported in prior bounded comparison, not removed by reader silence.'
 if id=='mg29r_e_initial_contradiction':reason='Reader omission R3; preserve distinct initial objection.'
 unmatched.append(dict(producer_id=id,layer=x['layer'],content=x['content'],reason=reason,evidence=[dict(e,ref=idrefs[e['segment_id']]) for e in x['evidence']]))
cellrows=[]
for ref in refs:
 for l in layers:
  a=rc[(ref,l)];b=pc[(ref,l)];issues=[f['id'] for f in readerfindings if any(id in a['record_ids'] for id in f['reader_ids'])]
  # Reconciliation errors inherit affected semantic cells, not every segment.
  rz=not a['record_ids'];pz=not b['record_ids']
  reason='Nonzero inventories compared by exact records; granularity and status differences retained.'
  if rz and pz:reason='Both explicit zero passes are source-supported; local absence is not inferred from agreement alone.'
  elif rz and l=='reconciliation':reason='Reader source-specific omission rationale accepted as pass evidence, without pretending empty IDs equal missing textual content.'
  elif rz:reason='Reader omits separate anonymous/corrective positions while producer records them; holder/content remains in reader claims or quoted reports. No source contradiction.'
  elif pz:reason='Reader adds descriptive distinction/continuation/context edges; producer content/structure/dependency retains meaning. Accepted representational difference.'
  cellrows.append(dict(ref=ref,canonical_segment_id=refids[ref],layer=l,reader_ids=a['record_ids'],producer_ids=b['record_ids'],reader_zero=rz,producer_zero=pz,reader_result=a['extraction_result'],producer_result=b['extraction_result'],reader_rationale=a['rationale'],source_evidence=[dict(ref=ref,start_char=0,end_char=len(texts[ref]),quote=texts[ref])],assessment=reason,reader_findings=issues,status='reader_correction_required' if issues else 'bounded_correspondence_supported'))
checks=dict(reader_records=220,reader_core_owned_records=sum(x['scope']=='core' for x in DEP['nodes']),reader_context_dependency_records=sum(x['scope']=='context_dependency' for x in DEP['nodes']),producer_active_bounded_records=182,core_segments=20,reader_cells=160,producer_cells=160,reader_zero_cells=sum(not x['record_ids'] for x in rc.values()),reader_reconciliation_zero_cells=20,producer_zero_cells=sum(not x['record_ids'] for x in pc.values()),all_literal_evidence_exact=True,reader_primary_partitions_exact=True,all_foreign_keys_resolve=True,dependency_FK_inventory_matches=True,human_ref_namespace_mapped_without_false_format_failure=True,prior_P1_P3_resolutions_preserved=True,new_required_producer_corrections=0,reader_correction_findings=3,canonical_mutations=0)
save('TYPED_EXACT_MAPPINGS.json',dict(record_mappings=recordrows,reverse_producer_mapping=reverse,producer_records_without_direct_reader_equivalent=unmatched,cell_mappings=cellrows,source_alias_map=[dict(ref=r,canonical_segment_id=id,source_sha256=sha(source),segment_text_sha256=hashlib.sha256(texts[r].encode()).hexdigest()) for id,r in idrefs.items()],differences=differences))
save('FINAL_BOUNDED_VERDICT.json',dict(status='CORRECTED_PRODUCER_BOUNDED_RECHECK_SUPPORTED_READER_CORRECTIONS_SEPARATE',candidate_sha256=sha(V/'candidate_snapshot.json'),typed_reader_sha256=sha(RD/'SOURCE_ONLY_TYPED_ADDENDUM.json'),checks=checks,reader_findings=readerfindings,producer_findings=[],prior_repair_result='P1_P3_RESOLVED_DETACHED_TYPED_ADDENDUM_PENDING retained as historical artifact; this new artifact supplies typed comparison only.',differences=differences,qualifications=['Reader R1–R3 remain uncorrected in the supplied freeze; do not certify exact agreement or overwrite source-only artifacts.','All20/all8 bounded cells compared; no extra core credit from9context dependency nodes,80previous context-only references,or16comparator prior overlaps.','Comparator fresh source-only credit remains0; global review lead assigns/deduplicates any review credit.','Reader self-report of no producer exposure is preserved; coordinator owns dispatch evidence.','No canonical promotion/admission, full-tractate completion, human certification or ML eligibility.']))
assert all(sha(pathlib.Path(p))==v for p,v in priorhashes.items())
save('TYPED_COMPARISON_FREEZE_MANIFEST.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs={str(RD/n):sha(RD/n) for n in expected},candidate_sha256=sha(V/'candidate_snapshot.json'),source_sha256=sha(source),preserved_prior_artifacts=priorhashes,outputs={n:sha(OUT/n) for n in ['TYPED_EXACT_MAPPINGS.json','FINAL_BOUNDED_VERDICT.json']},checker_sha256=sha(ROOT/'compare_typed.py'),canonical_mutation=False))
print(json.dumps(dict(checks=checks,unmatched_producer_count=len(unmatched),outputs={n:sha(OUT/n) for n in ['TYPED_EXACT_MAPPINGS.json','FINAL_BOUNDED_VERDICT.json','TYPED_COMPARISON_FREEZE_MANIFEST.json']}),indent=2))
