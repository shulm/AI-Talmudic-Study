import pathlib,json,datetime,hashlib,importlib.util,copy
BASE=pathlib.Path(__file__).parent;D=BASE/'post_comparison_repair_001'
rp=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1/runner.py')
sp=importlib.util.spec_from_file_location('runner_common',rp);r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,data):
 p=D/name
 with p.open('x',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
 return r.sha(p.read_bytes())
with r.lock(D):
 compare=BASE.parent/'wave_20261206_block02_compare'
 exposures=[dict(path=str(compare/n),sha256=r.sha((compare/n).read_bytes())) for n in ['FINDINGS_AND_REPAIR_REQUESTS.json','FINAL_BOUNDED_VERDICT.json']]
 save('START_EXPOSURE.json',dict(actual_utc=now(),timing='Saved after authorized findings/verdict were read, before source recheck and repair execution; not a pre-exposure timestamp.',exposures=exposures,historical_exposures='All START_ACK disclosures persist. Producer IDs, findings, record counts and verdict now exposed through authorized comparison; no fresh source-only credit.',session_id=None,token_usage=None,cost=None))
 original=json.loads((BASE/'FINAL_NATIVE_V2.json').read_text(encoding='utf-8'))
 sourcepath=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json')
 source=json.loads(sourcepath.read_text(encoding='utf-8-sig'));assert r.sha(sourcepath.read_bytes())==original['source_sha256']
 segments={}
 for i,page in enumerate(source['text']):
  for j,t in enumerate(page):
   sid='seg_'+r.sha('|'.join(['Megillah',source['versionTitle'],str(i),str(j)]).encode())[:20]
   segments[sid]=dict(id=sid,text=t,ref=f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}')
 byref={s['ref']:s for s in segments.values()}
 def ev(ref,quote):
  s=byref['Megillah '+ref];a=s['text'].index(quote)
  return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
 source_recheck={ref:byref['Megillah '+ref]['text'] for ref in ['11b:12','11b:13','12a:5','12a:6']}
 save('SOURCE_RECHECK.json',dict(actual_utc=now(),source_sha256=original['source_sha256'],segments=source_recheck,judgment='All three findings supported by rechecked wording. Juxtaposition supplies reconstructed tension; replacement calculation is narrated without arithmetic refutation; both omitted interrogative phrases explicitly occur.'))
 originals={x['id']:x for x in original['records']}; changed={}
 for id in ['r_q_persia','r_c_eightyears','r_u_eightyears','r_a_eightyears','r_p_eightyears']:changed[id]=copy.deepcopy(originals[id])
 changed['r_q_persia']['content']['question_origin']='editorial_reconstruction';changed['r_q_persia']['origin']='editorial_inference'
 changed['r_q_persia']['uncertainty'].append('Source juxtaposes verse orders with וכתיב; the why formulation is editorial reconstruction, not an explicit interrogative.')
 qualification='Narrated eight-year substitution and arithmetic are retained. Rejected prophetic application belongs to the choice of exile as starting point and the no-redemption inference; 11b:13 does not refute 1+5+2=8.'
 for id in ['r_c_eightyears','r_u_eightyears','r_a_eightyears','r_p_eightyears']:changed[id]['uncertainty'].append(qualification)
 changed['r_c_eightyears']['content']['assertion_mode']='asserted'
 changed['r_c_eightyears']['content']['scope']='Narrated replacement calculation within Ahasuerus’s erroneous prophetic chronology; not endorsement of its terminus or no-redemption conclusion.'
 changed['r_u_eightyears']['content']['discourse_role']='narration of replacement calculation within challenged royal argument'
 changed['r_p_eightyears']['content']['local_status']='asserted as narrated calculation; prophetic application rejected separately'
 newq='pc1_q_short'; changed['r_p_eightyears']['content']['question_id']=newq;changed['r_p_eightyears']['links'].append(newq)
 def values(x):
  if isinstance(x,dict):return [z for v in x.values() for z in values(v)]
  if isinstance(x,list):return [z for v in x for z in values(v)]
  return [x]
 while True:
  additions=[id for id,x in originals.items() if id not in changed and any(v in changed for v in values({k:v for k,v in x.items() if k!='id'}) if isinstance(v,str))]
  if not additions:break
  for id in additions:changed[id]=copy.deepcopy(originals[id])
 mapping={id:'pc1_'+id for id in changed}
 def remap(x):
  if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
  if isinstance(x,list):return [remap(v) for v in x]
  return mapping.get(x,x) if isinstance(x,str) else x
 revisions=[]
 for id,x in changed.items():
  n=remap(x);n['supersedes']=id;revisions.append(n)
 def question(id,ref,quote,form):return dict(id=id,layer='questions',evidence=[ev(ref,quote)],content=dict(formulation=form,question_origin='explicit',conditions=[],answer_set_status='partial'),origin='source_paraphrase',uncertainty=[],links=[])
 news=[question(newq,'11b:12','כמה בצירן','How many years were missing from that calculation?'),question('pc1_q_isaiah','12a:5',"מאי דכתיב (ישעיהו מה, א) כה אמר ה' למשיחו לכורש אשר החזקתי בימינו",'What does Isaiah’s wording about God’s anointed and Cyrus mean?')]
 def edge(id,ref,quote,a,b):return dict(id=id,layer='edges',evidence=[ev(ref,quote)],content=dict(source_id=a,target_id=b,relation='answer',explicitness='source_explicit'),origin='source_paraphrase',uncertainty=[],links=[a,b])
 news += [edge('pc1_e_short','11b:12','כמה בצירן תמני חשיב ועייל חילופייהו חדא דבלשצר וחמש דדריוש וכורש ותרתי דידיה הא שבעין',mapping['r_c_eightyears'],newq),edge('pc1_e_isaiah','12a:5','אלא א"ל הקב"ה למשיח קובל אני לך על כורש','r_c_complaint','pc1_q_isaiah')]
 coverage=remap(copy.deepcopy(original['coverage']))
 affected={byref['Megillah '+ref]['id']:ref for ref in ['11b:12','12a:5','12a:6']}
 notes={'11b:12':'Post-comparison source recheck: כמה בצירן now represented as explicit question with eight-year answer edge. Narrated replacement arithmetic retained; erroneous prophetic terminus and no-redemption conclusion remain rejected separately.', '12a:5':'Post-comparison source recheck: initial מאי דכתיב Isaiah question is separately retained with answer edge to divine-complaint interpretation, alongside the existing Cyrus/Messiah objection; transmission preserved.', '12a:6':'Post-comparison source recheck: Persia/Media why-question is editorial reconstruction from וכתיב juxtaposition; both reciprocal pact conditions remain unchanged.'}
 for cell in coverage:
  for n in news:
   if cell['layer']==n['layer'] and any(e['segment_id']==cell['segment_id'] for e in n['evidence']):cell['record_ids'].append(n['id']);cell['extraction_result']='records_found'
  if cell['segment_id'] in affected:cell['rationale']+=' '+notes[affected[cell['segment_id']]]
 delta={**copy.deepcopy(original),'records':revisions+news,'coverage':coverage}
 contract={k:original[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
 prior=r.validate_apply(r.empty(),original,segments,contract)
 applied=r.validate_apply(prior,delta,segments,contract)
 standalone={**copy.deepcopy(original),'records':[copy.deepcopy(x) for id,x in originals.items() if id not in changed]+[{k:v for k,v in x.items() if k!='supersedes'} for x in revisions]+news,'coverage':coverage}
 single=r.validate_apply(r.empty(),standalone,segments,contract)
 active=[{k:v for k,v in x.items() if k not in ['review_state','release_state','ml_eligible','supersedes']} for x in applied['records'] if x['release_state']=='valid']
 assert sorted(active,key=lambda x:x['id'])==sorted(standalone['records'],key=lambda x:x['id'])
 assert len(coverage)==160 and len(single['coverage'])==160
 files={}
 files['CORRECTION_DELTA.json']=save('CORRECTION_DELTA.json',delta)
 files['REVISED_STANDALONE_NATIVE.json']=save('REVISED_STANDALONE_NATIVE.json',standalone)
 ledger=dict(actual_utc=now(),findings=[dict(id='W2_R1',disposition='accepted after source recheck; explicitness corrected'),dict(id='W2_R2',disposition='accepted scope qualification; narration now asserted, prophetic application separately rejected'),dict(id='W2_R3',disposition='accepted; two questions and two source-supported answer edges added')],supersession_mapping=mapping,added_ids=[x['id'] for x in news],unchanged_original_records=len(originals)-len(changed),unresolved_disagreement=[],preserved_uncertainties=['Anonymous Rav/Shmuel allocations unchanged','Lexical uncertainties unchanged','Historical handoff exposure and native failure history retained'],source_specific_omission_inventory=notes,no_fresh_source_only_credit=True)
 files['CHANGES_AND_OMISSIONS.json']=save('CHANGES_AND_OMISSIONS.json',ledger)
 preserved={p.name:r.sha(p.read_bytes()) for p in BASE.glob('*.json')}
 files['VALIDATION.json']=save('VALIDATION.json',dict(actual_utc=now(),chain='PASS',standalone='PASS',active_graph_equivalence='PASS',coverage_cells=160,active_records=len(single['records']),revisions=len(revisions),additions=len(news),source_sha256=r.sha(sourcepath.read_bytes()),runner_sha256=r.sha(rp.read_bytes()),original_file_hashes=preserved,limits='Native validation checks structural invariants; source recheck judgments remain AI provisional, not human adjudication.'))
 for n in ['START_EXPOSURE.json','SOURCE_RECHECK.json']:files[n]=r.sha((D/n).read_bytes())
 mh=save('FREEZE_MANIFEST.json',dict(actual_utc=now(),files=files,prior_native_sha256=r.sha((BASE/'FINAL_NATIVE_V2.json').read_bytes()),prior_first_reading_sha256=r.sha((BASE/'FIRST_READING.json').read_bytes()),all160_cells=True,canonical_write=False,producer_full_artifacts_opened=False,exposures=exposures,qualification='Post-comparison correction; AI provisional/unreviewed/ineligible for ML. Prior artifacts retained.',session_id=None,token_usage=None,cost=None))
 print(json.dumps(dict(manifest_sha256=mh,files=files,revision_count=len(revisions),active_records=len(single['records']),utc=now())))
