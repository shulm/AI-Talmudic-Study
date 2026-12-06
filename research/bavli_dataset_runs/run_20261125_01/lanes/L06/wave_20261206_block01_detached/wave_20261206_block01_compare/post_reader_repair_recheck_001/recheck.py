import pathlib,json,hashlib,ast,datetime,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');RD=B/'wave_20261206_block01_source';D=RD/'post_comparison_repair_001';C=B/'wave_20261206_block01_compare';OUT=pathlib.Path(__file__).parent
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def need(x,s):
 if not x:raise AssertionError(s)
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
pins={'MANIFEST.json':'6ab282f9fb743ca355fb04038ce3c1d7dc587b1b0ca7be70d1650e13caaede34','CORRECTED_STANDALONE.json':'896d2c05b0102995674a67e8f0f393917ecc7c20e9b2a2bea1836af8085f0f83','TYPED_CORRECTION.json':'eaee89b082ef8bb176daa1e7f4645104a31b2064f7ae61ed4dd5fbc8a92bdc13'}
for f,h in pins.items():need(sha(D/f)==h,f)
manifest=read(D/'MANIFEST.json')
for f,h in manifest['files'].items():need(sha(D/f)==h,f)
for f,h in manifest['original_files'].items():need(sha(RD/f)==h,'original '+f)
cf=read(C/'FREEZE_MANIFEST.json')
for f,h in cf['files'].items():need(sha(C/f)==h,'comparison original '+f)
save('START_ACK.json',dict(actual_utc=start,role='same distinct nonblind comparator; narrow post-comparison reader repair recheck',pins=pins,source_fresh_credit=0,canonical_writes=False))
job=read('F:/Sefaria_QA/resume_20261206/wave_queues/Megillah/block_01/NEUTRAL_SOURCE_JOB.json');rows={r['id']:r for r in job['core']+job['read_only_context']};source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');need(sha(source)==job['source_sha256'],'sourcepin');src=read(source)['text']
for r in rows.values():i,j=r['source_index'];need(src[i][j]==r['text'],'source '+r['ref'])
segments={s:{'text':r['text']} for s,r in rows.items()};j={k:job[k] for k in ['tractate','source_sha256','protocol_sha256']};j['schema_sha256']=sha(HERE/'schema.json')
tree=ast.parse((HERE/'runner.py').read_text('utf-8-sig'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply');env=dict(jsonschema=jsonschema,read=read,HERE=HERE,need=need);exec(compile(ast.Module(body=[fn],type_ignores=[]),'native','exec'),env);apply=env['validate_apply']
empty=dict(records=[],coverage=[],open_tails=[],proposals=[]);s=apply(empty,read(RD/'FIRST_READING.json'),segments,j);s=apply(s,read(RD/'CORRECTION_001.json'),segments,j);s=apply(s,read(D/'TYPED_CORRECTION.json'),segments,j);p=read(D/'CORRECTED_STANDALONE.json');stand=apply(empty,p,segments,j)
active=[{k:v for k,v in r.items() if k!='supersedes'} for r in s['records'] if r['release_state']=='valid'];need(active==stand['records'],'chain standalone records');need(s['coverage']==stand['coverage'],'coverage');need(s['open_tails']==stand['open_tails'],'tails')
old=read(RD/'FINAL_NATIVE_READING.json');oldr={r['id']:r for r in old['records']};newr={r['id']:r for r in p['records']};delta=read(D/'TYPED_CORRECTION.json');revised={r['supersedes']:r for r in delta['records'] if 'supersedes' in r};new=[r for r in delta['records'] if 'supersedes' not in r];need(len(revised)==54 and len(new)==1,'delta counts')
changes=[]
for oid,n in revised.items():
 o=oldr[oid];need(n['evidence'][:len(o['evidence'])]==o['evidence'],'original evidence preserved '+oid)
 if n['evidence']!=o['evidence']:need(oid in ['ind.m01.settled.u','ind.m01.settled.q'] and len(n['evidence'])==2 and n['evidence'][1]['start_char']==59 and n['evidence'][1]['end_char']==94,'only scoped Rava evidence additions')
 # Claims are qualified, not rewritten into different source propositions or conditions.
 if o['layer']=='claims':need(o['content']==n['content'],'claim content unchanged '+oid)
 if o['layer']=='edges':
  need(o['content']['relation']==n['content']['relation'] and o['content']['explicitness']==n['content']['explicitness'],'edge semantics unchanged')
  for k in ['source_id','target_id']:need(n['content'][k]==revised.get(o['content'][k],{'id':o['content'][k]})['id'],'edge rebinding')
 changes.append(dict(old_id=oid,new_id=n['id'],layer=n['layer'],evidence=n['evidence'],content=n['content'],uncertainty=n['uncertainty'],disposition='voice/scope qualification or required active-dependency rebinding; original evidence retained'))
for oid,o in oldr.items():
 if oid not in revised:need(newr[oid]==o,'unaffected record changed '+oid)
for r in p['records']:
 if r['layer']=='attributions' and r['content']['scope'].startswith('ind.m01.'):need(r['content']['scope'] in newr,'active attribution scope')
for stem in ['head','kill','destroy']:
 for typ in ['u','c','a','p']:
  r=newr['ind.m01.'+stem+'.'+typ+'.postcmp001'];need(bool(r['uncertainty']) and 'alternatives' in r['uncertainty'][0],'R1 uncertainty')
 for typ,field in [('a','candidates'),('p','holder_candidates')]:need(len(newr['ind.m01.'+stem+'.'+typ+'.postcmp001']['content'][field])==2,'R1 alternatives')
need(newr['ind.m01.settled.u.postcmp001']['content']['textual_voice'].startswith('Rava'),'R2 voice');need(new[0]['content']['scope']=='ind.m01.settled.u.postcmp001','R2 attr');need(newr['ind.m01.verse_tension.u']==oldr['ind.m01.verse_tension.u'],'intro unchanged')
for stem in ['hanina_name','three','ahab_witness','ahab_inference','nebuchadnezzar_world','ahas_world']:
 for typ in ['u','c','a','p']:
  u=newr['ind.m01.'+stem+'.'+typ+'.postcmp001']['uncertainty'];need(any('anonymous editorial' in q and 'historical' in q for q in u),'bounded scope '+stem+typ)
oc={(x['segment_id'],x['layer']):x for x in old['coverage']};nc={(x['segment_id'],x['layer']):x for x in p['coverage']};need(set(oc)==set(nc) and len(nc)==160,'no new cells');need(all(oc[k]['extraction_result']==nc[k]['extraction_result'] for k in oc),'zeroes results retained')
om=read(D/'CORRECTED_OMISSION_INVENTORY.json');omold=read(RD/'OMISSION_INVENTORY.json');narr=read(D/'OMISSION_NARRATIVE_DELTA.json');patches={x['ref']:x['new_narrative'] for x in narr['changes']};need(len(patches)==5,'five scopes');cells=[]
for k,c in nc.items():
 ref=rows[k[0]]['ref'];o=oc[k]
 if ref in patches:need(patches[ref] in c['rationale'],'all eight rationales '+ref)
 else:need(c['rationale']==o['rationale'],'unexpected rationale delta')
 expected={revised.get(i,{'id':i})['id'] for i in o['record_ids']}
 if ref=='Megillah 11b:6' and c['layer'] in ['attributions','reconciliation']:expected.add(new[0]['id'])
 need(set(c['record_ids'])==expected,'cell active IDs')
 cells.append(dict(ref=ref,layer=k[1],rationale=c['rationale'],record_ids=c['record_ids'],result=c['extraction_result'],disposition='qualified active rationale checked' if ref in patches else 'rationale unchanged; only necessary reference rebinding allowed'))
stale=[]; selfmap={r['supersedes']:r['id'] for r in read(RD/'CORRECTION_001.json')['records']}
for item in om['core']:
 ref=item['ref'];orig=next(x for x in omold['core'] if x['ref']==ref)
 need(item['omission_review']==patches.get(ref,orig['omission_review']),'omission narrative')
 for rid in item['retained_record_ids']:
  if rid not in newr:
   mid=selfmap.get(rid,rid); final=revised.get(mid,{'id':mid})['id'];need(final in newr,'residual successor exists');stale.append(dict(ref=ref,stale_id=rid,self_review_successor=mid,active_successor=final))
sid=next(s for s,r in rows.items() if r['ref']=='Megillah 11b:6');t=rows[sid]['text'];need(t[59:94]=='אמר רבא מאי כשבת לאחר שנתיישבה דעתו','new exact quote');need(t[59:95]==t[59:94]+' ','original trailing space');f=read(C/'READER_FINDINGS_AND_REPAIR_REQUESTS.json');e=f['findings'][1]['evidence'][0];need(t[e['start_char']:e['end_char']]==e['quote'],'original comparator quote still exact')
save('EXACT_DELTA_AND_CELL_RECHECK.json',dict(typed_replacements=changes,new_attribution=new,all160_cells=cells,affected_rationale_cells=40,omission_changes=narr['changes'],source_evidence=[dict(ref=rows[sid]['ref'],segment_id=sid,start_char=59,end_char=94,quote=t[59:94],source_sha256=sha(source))],native_checks='PASS chain first+selfreview+postcomparison and standalone; endpoint-layer/FK/active links/attribution scopes/partitions/tails',source_quotes='All reader records validated against original corpus; All54 retain original evidence; settled.u/q append exact59:94 named-introduction evidence',original_comparator_offset='59:95 includes trailing space and remains exact; repair59:94 omits that space. Reader build assertion failure is not comparator evidence failure.'))
need(sha(B/'wave_20261206_block01_producer/candidate_snapshot.json')=='479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd','producer unchanged')
save('RESIDUAL_OMISSION_ID_REPAIRS.json',dict(status='REPAIR_REQUIRED',findings=stale,repair='Compose original→selfreview→postcomparison mappings for all retained_record_ids; preserve frozen repair001 and use additive successor. Revalidate all20 inventories against active standalone IDs.',typed_repairs_supported=True,prose_and_40_rationales_supported=True))
save('VERDICT.json',dict(status='TYPED_AND_RATIONALE_REPAIRS_SUPPORTED_OMISSION_ID_PROPAGATION_REPAIR_REQUIRED',actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),input_manifest_sha256=pins['MANIFEST.json'],correction_sha256=pins['TYPED_CORRECTION.json'],standalone_sha256=pins['CORRECTED_STANDALONE.json'],original_comparison_verdict_sha256=sha(C/'FINAL_BOUNDED_VERDICT.json'),checks=dict(native_chain_and_standalone=True,replacements=54,new_question_attribution=1,active_records=326,all160_cell_scopes_preserved=True,affected_rationales=40,omission_narratives=5,new_cores=0,new_context_core_credit=0,original12_reader_files_preserved=True,original_comparison_freeze_preserved=True,all_claim_propositions_conditions_and_original_evidence_preserved=True,all_active_dependencies_valid=True,zero_results_unchanged=True,producer_candidate_unchanged=True),resolution='Rav continuation/editorial alternatives are explicit without forced historical attribution. Rava atomic question is named separately from unchanged unmarked introductory juxtaposition. Hanina/baraita proof scope is qualified in typed uncertainties, all40 affected rationales and five omission narratives.',residual_qualifications=['Post-comparison reader is nonblind to relayed findings; not fresh source-only credit or retroactive original reader PASS.','Bounded Hanina/baraita candidate labels retain prior scope conventions and must be read with new explicit native uncertainty; no historical speaker authentication.','Original W1_R1/W1_R2 failures and original producer-support verdict remain historical.','All inherited C3_P1/R1-R3/C2_R1/D1-D7 and chronology/direction/granularity limitations retained.','Producer candidate support remains bounded; this narrow recheck does not redo unrelated semantic review.','No canonical changes, promotion, publication, eligibility, human certification or new core credit.'],remaining_required_repairs=[dict(id='W1_POST_R1',artifact='CORRECTED_OMISSION_INVENTORY.json',stale_inventory_ids=len(stale),details='11 original IDs were superseded by reader selfreview; corrected inventory skipped that mapping stage. Includes affected11b6 settled_answer.p. Exact active successors in RESIDUAL_OMISSION_ID_REPAIRS.json. No native graph failure or new source-semantic defect.')] ))
save('MANIFEST.json',dict(actual_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},input_pins=pins,canonical_writes=False,fresh_source_credit=0))
print('verdict',sha(OUT/'VERDICT.json'),'manifest',sha(OUT/'MANIFEST.json'))
