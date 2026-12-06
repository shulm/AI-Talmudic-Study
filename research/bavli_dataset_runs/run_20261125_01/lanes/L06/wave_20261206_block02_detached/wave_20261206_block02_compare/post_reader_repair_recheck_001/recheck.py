import pathlib,json,hashlib,ast,datetime,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');RD=B/'wave_20261206_block02_source';D=RD/'post_comparison_repair_001';C=B/'wave_20261206_block02_compare';OUT=pathlib.Path(__file__).parent;HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def need(x,s):
 if not x:raise AssertionError(s)
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
pins={'FREEZE_MANIFEST.json':'87617195c244b675a408a6fa94a5c0d9bfc21e52b17fa43c930dd065c8cfbdf0','CORRECTION_DELTA.json':'d1eb5936918f4333dd6bb1cc00363247e02f21e97f7f71b931bdb59db87262c4','REVISED_STANDALONE_NATIVE.json':'52e8d134a4a17e78a7ad1056cbffcedfd55e5462ef0f667e16ff6fa3391ca24f','CHANGES_AND_OMISSIONS.json':'061a08d23dd60dd9734e719b3575c7b1a7f95c5f3a341772eed11c2545b237cc'}
save('START_ACK.json',dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),role='same distinct NONBLIND comparator narrow repair recheck',pins=pins,canonical_writes=False,fresh_source_credit=0))
for n,h in pins.items():need(sha(D/n)==h,n)
for n,h in read(D/'FREEZE_MANIFEST.json')['files'].items():need(sha(D/n)==h,n)
for n,h in read(C/'FREEZE_MANIFEST.json')['files'].items():need(sha(C/n)==h,'original comparison')
for n,h in read(C/'START_ACK.json')['input_pins'].items():need(sha(B/n)==h,'original input')
old=read(RD/'FINAL_NATIVE_V2.json');new=read(D/'REVISED_STANDALONE_NATIVE.json');delta=read(D/'CORRECTION_DELTA.json');changes=read(D/'CHANGES_AND_OMISSIONS.json');rows={r['id']:r for r in read(B/'bavli_megillah/source_inventory.json')};source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');need(sha(source)==old['source_sha256'],'sourcepin');src=read(source)['text']
for r in rows.values():i,j=r['source_index'];need(src[i][j]==r['text'],'original source')
j={k:old[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']};need(sha(HERE/'schema.json')==j['schema_sha256'] and sha(HERE/'PROTOCOL.md')==j['protocol_sha256'],'contract')
tree=ast.parse((HERE/'runner.py').read_text('utf-8-sig'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply');env=dict(read=read,HERE=HERE,need=need,jsonschema=jsonschema);exec(compile(ast.Module(body=[fn],type_ignores=[]),'native','exec'),env);apply=env['validate_apply'];empty=dict(records=[],coverage=[],open_tails=[],proposals=[])
prior=apply(empty,old,rows,j);chain=apply(prior,delta,rows,j);stand=apply(empty,new,rows,j);active=[{k:v for k,v in r.items() if k!='supersedes'} for r in chain['records'] if r['release_state']=='valid'];need(active==stand['records'],'chain standalone');need(chain['coverage']==stand['coverage'] and chain['open_tails']==stand['open_tails'],'coverage tails')
orx={r['id']:r for r in old['records']};nr={r['id']:r for r in new['records']};revs={r['supersedes']:r for r in delta['records'] if 'supersedes' in r};adds=[r for r in delta['records'] if 'supersedes' not in r];need(len(revs)==7 and len(adds)==4 and len(nr)==263,'record counts');need({k:v['id'] for k,v in revs.items()}==changes['supersession_mapping'],'mapping')
for oid,r in orx.items():
 if oid not in revs:need(nr[oid]==r,'252unchanged')
 else:need(revs[oid]['evidence']==r['evidence'],'replacement evidence unchanged')
for r in nr.values():
 if r['layer']=='attributions' and r['content']['scope'].startswith(('r_','pc1_')):need(r['content']['scope'] in nr,'active attribution scope')
need(nr['pc1_r_q_persia']['content']['question_origin']=='editorial_reconstruction' and nr['pc1_r_q_persia']['origin']=='editorial_inference','R1')
need(nr['pc1_r_c_eightyears']['content']['assertion_mode']=='asserted' and nr['pc1_r_c_eightyears']['content']['proposition']==orx['r_c_eightyears']['content']['proposition'],'R2 narrative')
for typ in ['c','u','a','p']:need(any('does not refute 1+5+2=8' in u for u in nr['pc1_r_'+typ+'_eightyears']['uncertainty']),'R2 native scope')
need(nr['r_c_exilecount']==orx['r_c_exilecount'] and nr['r_c_noredemption']==orx['r_c_noredemption'],'rejected application preserved')
need(nr['pc1_q_short']['evidence'][0]['quote']=='כמה בצירן' and nr['pc1_q_isaiah']['evidence'][0]['quote'].startswith('מאי דכתיב'),'R3questions');need(nr['pc1_e_short']['content']==dict(source_id='pc1_r_c_eightyears',target_id='pc1_q_short',relation='answer',explicitness='source_explicit'),'short answer');need(nr['pc1_e_isaiah']['content']==dict(source_id='r_c_complaint',target_id='pc1_q_isaiah',relation='answer',explicitness='source_explicit'),'Isaiah answer')
oc={(c['segment_id'],c['layer']):c for c in old['coverage']};nc={(c['segment_id'],c['layer']):c for c in new['coverage']};need(set(oc)==set(nc) and len(nc)==160,'same160');notes=changes['source_specific_omission_inventory'];cellresults=[];inventory=[]
for k,c in nc.items():
 ref=rows[k[0]]['ref'];short=ref.split()[1];o=oc[k];need(c['extraction_result']==o['extraction_result'],'zero/result unchanged')
 if short in notes:need(notes[short] in c['rationale'],'allaffected rationales')
 else:need(c==o,'unaffected cell unchanged')
 expected={revs.get(i,{'id':i})['id'] for i in o['record_ids']}
 expected|={r['id'] for r in adds if r['layer']==c['layer'] and any(e['segment_id']==k[0] for e in r['evidence'])}
 need(set(c['record_ids'])==expected,'exact activecell inventory')
 if c['layer']!='reconciliation':need(set(c['record_ids'])=={r['id'] for r in nr.values() if r['layer']==c['layer'] and any(e['segment_id']==k[0] for e in r['evidence'])},'complete cell inventory')
 cellresults.append(dict(ref=ref,layer=c['layer'],record_ids=c['record_ids'],rationale=c['rationale'],status='PASS active IDs/source relevance/completeness; reconciliation empty convention retained'))
for sid in {k[0] for k in nc}:
 ids=sorted({i for k,c in nc.items() if k[0]==sid for i in c['record_ids']});expected=sorted(r['id'] for r in nr.values() if any(e['segment_id']==sid for e in r['evidence']));need(ids==expected,'all20 source inventory complete');inventory.append(dict(ref=rows[sid]['ref'],segment_id=sid,active_ids=ids))
save('EXACT_REPAIR_CHECKS.json',dict(native_chain_and_standalone='PASS; active graph endpoint layers/FK/partitions/exact tails plus attribution scopes',replacements=[dict(old_id=k,new_id=v['id'],content=v['content'],uncertainty=v['uncertainty'],evidence=v['evidence']) for k,v in revs.items()],additions=adds,all160cells=cellresults,all20_inventory=inventory,omission_narrative=notes,affected_rationales=24,original252records_unchanged=True,source_sha256=sha(source)))
need(sha(B/'wave_20261206_block02_producer/candidate_snapshot.json')=='4c7ed6014f2856546dda8e36a260dd225a16d16ee260694818c79fa3e68bd09c','producer unchanged')
save('FINAL_BOUNDED_VERDICT.json',dict(status='W2_R1_R2_R3_TYPED_DEPENDENT_RATIONALE_AND_OMISSION_REPAIRS_SUPPORTED',actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),repair_pins=pins,original_verdict_sha256=sha(C/'FINAL_BOUNDED_VERDICT.json'),producer_candidate_sha256='4c7ed6014f2856546dda8e36a260dd225a16d16ee260694818c79fa3e68bd09c',checks=dict(native_chain_standalone_pass=True,supersessions=7,additions=4,active_records=263,unchanged_records=252,cells=160,affected_rationales=24,omission_narratives=3,all20_active_inventory_complete=True,all_original_source_evidence_preserved=True,zero_results_unchanged=True,new_cores=0),resolution='Reconstructed question origin corrected; narrated eight-year arithmetic separated from rejected prophetic application; two explicit interrogatives and appropriate answer edges added. All active dependencies/scopes/cells and omission prose propagate repairs.',remaining_required_repairs=[],limitations=['Post-comparison findings exposure disclosed; no fresh source-only credit or retroactive clean first reading.','Original first/prior-final native tail failures, four precomparison selfcorrections and three comparator findings remain immutable history.','All inherited historical semantic/chronology/direction/granularity qualifications retained; no blanket agreement.','No canonical changes, global acceptance, promotion, admission, publication, next-block activation or human certification.'],fresh_source_credit=0,canonical_writes=False))
save('MANIFEST.json',dict(actual_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},canonical_writes=False))
print('VERDICT',sha(OUT/'FINAL_BOUNDED_VERDICT.json'),'MANIFEST',sha(OUT/'MANIFEST.json'))
