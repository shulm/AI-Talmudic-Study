import pathlib,json,hashlib,ast,datetime,collections,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');Pdir=B/'wave_20261206_block02_producer';Rdir=B/'wave_20261206_block02_source';OUT=pathlib.Path(__file__).parent
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def need(x,s):
 if not x:raise AssertionError(s)
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
ack=read(OUT/'START_ACK.json')
for f,h in ack['input_pins'].items():need(sha(B/f)==h,f)
mf=read(Pdir/'ARTIFACT_MANIFEST.json')
for f,h in mf['files'].items():need(sha(Pdir/f)==h,'P manifest '+f)
rmf=read(Rdir/'FINAL_MANIFEST.json')
for f,h in rmf['files'].items():need(sha(Rdir/f)==h,'R manifest '+f)
need(sha(Rdir/'NATIVE_REPAIR_RECEIPT.json')=='02cd4cb5d6c68f24e1cdb35021b60e1c19bd1ca00858ea759e2fe6fd5d07c791','native receipt')
P=read(Pdir/'proposal.json');R=read(Rdir/'FINAL_NATIVE_V2.json');first=read(Rdir/'FIRST_READING.json');oldfinal=read(Rdir/'FINAL_NATIVE.json');selfcor=read(Rdir/'SELF_CORRECTIONS.json')
need({k:v for k,v in R.items() if k!='open_tails'}=={k:v for k,v in oldfinal.items() if k!='open_tails'},'V2 onlytails');need(R['records']==first['records']+selfcor['added_records'],'selfcor additive4');need(len(selfcor['added_records'])==4,'four')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');need(sha(source)==P['source_sha256'],'sourcepin');src=read(source)['text'];rows={r['id']:r for r in read(B/'bavli_megillah/source_inventory.json')}
for r in rows.values():i,j=r['source_index'];need(src[i][j]==r['text'],'original source coordinates')
basepath=B/'wave_20261206_block01_producer/candidate_snapshot.json';need(sha(basepath)=='479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd','base');base=read(basepath);cand=read(Pdir/'candidate_snapshot.json');j={k:P[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
need(sha(HERE/'schema.json')==j['schema_sha256'] and sha(HERE/'PROTOCOL.md')==j['protocol_sha256'],'contract');tree=ast.parse((HERE/'runner.py').read_text('utf-8-sig'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply');env=dict(read=read,HERE=HERE,need=need,jsonschema=jsonschema);exec(compile(ast.Module(body=[fn],type_ignores=[]),'native','exec'),env);apply=env['validate_apply'];empty=dict(records=[],coverage=[],open_tails=[],proposals=[])
s=apply(base,P,rows,j);rs=apply(empty,R,rows,j)
for k in ['records','coverage','open_tails']:need(s[k]==cand[k],'candidate '+k)
failures={}
for name,p in [('FIRST_READING.json',first),('FINAL_NATIVE.json',oldfinal)]:
 try:apply(empty,p,rows,j)
 except (AssertionError,ValueError) as exc:failures[name]=str(exc)
need(len(failures)==2 and all('open tails' in v for v in failures.values()),'preserve real native failure')
pr={r['id']:r for r in P['records']};rr={r['id']:r for r in R['records']};allp={r['id']:r for r in cand['records'] if r['release_state']=='valid'};pc={(c['segment_id'],c['layer']):c for c in P['coverage']};rc={(c['segment_id'],c['layer']):c for c in R['coverage']};layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation'];refs=['Megillah 11b:'+str(i) for i in range(11,15)]+['Megillah 12a:'+str(i) for i in range(1,17)];core=[next(s for s,r in rows.items() if r['ref']==ref) for ref in refs];need(set(pc)==set(rc)=={(s,l) for s in core for l in layers},'exact160')
obs=read(Pdir/'production_observations.json');needed={k for k,c in pc.items() if k[1]=='reconciliation' or not c['record_ids'] or c['extraction_result']=='abstained_ambiguous'};need(needed=={(x['segment_id'],x['layer']) for x in obs['cells']},'observation cells');observations=[]
for entry in obs['cells']:
 f=Pdir/entry['source_pass_evidence']['path'];need(sha(f)==entry['source_pass_evidence']['sha256'],'obs hash');o=read(f);k=o['segment_id'],o['layer'];need(rows[k[0]]['text'][o['start']:o['end']]==o['quote'],'obs evidence');need(digest(dict(pc[k],proposal_execution=P['execution']))==o['coverage_cell_sha256'],'cellhash');need(o['snapshot_sha256']==sha(Pdir/'candidate_snapshot.json') and o['proposal_sha256']==sha(Pdir/'proposal.json'),'obs pins')
 for it in o['observations']:
  for rid,h in it['record_hashes'].items():need(digest(allp[rid])==h,'obs record')
 if k[1]=='reconciliation':need(o['checked_record_hashes']=={rid:digest(r) for rid,r in allp.items() if any(e['segment_id']==k[0] for e in r['evidence'])},'full reconciliation')
 observations.append(dict(ref=rows[k[0]]['ref'],layer=k[1],path=str(f),sha256=sha(f),assessments=[x['assessment'] for x in o['observations']],bindings='PASS'))
deps=read(Pdir/'dependencies.json')
for x in deps['new_records']:
 r=allp[x['record_id']];need(digest(r)==x['record_sha256'],'dep hash');c=r['content'];expected=set(r['links'])
 if r['layer']=='positions':expected|={c['claim_id']};expected|=({c['question_id']} if c['question_id'] else set())
 if r['layer']=='edges':expected|={c['source_id'],c['target_id']}
 need(expected==set(x['dependencies']),'dep exact')
for rid,h in deps['external_record_dependencies'].items():need(digest(allp[rid])==h,'externaldep')
for e in deps['context_only_source_spans']:need(rows[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'],'context quote')
# Source-semantic correspondence maps. These are containment/cross-layer/argument correspondences, not forced identity.
cm={'danrebuke':'rebuke','beldeath':'death','darius':'darius','achcount':'confidence','exilecount':'exile','eightyears':'eight replacement','noredemption':'noredemption','vessels':'use','vashti':'vashti','ruins':'ruins','partialyears':'partial','baraitayear':'additional','danielerror':'danielerror','binoti':'understood','visitation':'visitation','cyrusedict':'commission','complaint':'complaint','cyrusfailure':'expect delegate','persian':'persiaking','median':'mediaking','garments':'garments','tiferet':'glory','wise':'wise','fool':'fool','wiserationale':'farfirst','foolrationale':'localfirst','banquet':'feast','localonly':'','image':'image','outwardworship':'outwardact','outwardthreat':'outwardthreat','lament':'heart','rankvenue':'statusrooms','expandvenue':'moving','openvenue':'doors','ravhur':'holes','shmuelhur':'white','karpas':'cushions','rankcouch':'bedstatus','jealousy':'','silverlegs':'feet','stones':'stones','stoneverse':'crownstones','ravdar':'rows','shmueldar':'gem','freedom':'commerce','voice':'voice','wine':'wine'}
qm={'babel':'reign babylon','correctcount':'right','fourteenth':'remaining reignyears building','verses':'verses','messiah':'messiah','persia':'order','destruction':'destruction','favor':'favor','hur':'hur','vesselword':'different'}
am={'danrebuke':'daniel','beldeath':'unmarked_11b_11','darius':'unmarked_11b_11','achcount':'ahas','exilecount':'ahas','eightyears':'ahas','noredemption':'ahas','vessels':'unmarked_11b_12','vashti':'unmarked_11b_12','ruins':'unmarked_11b_13','partialyears':'rava14','baraitayear':'baraita1','danielerror':'rava2','binoti':'rava2','visitation':'rava4','cyrusedict':'rava4','complaint':'nahman','cyrusfailure':'nahman','persian':'rava6','median':'rava6','garments':'yosei7','tiferet':'yosei7','wise':'pair8','fool':'pair8','wiserationale':'pair8','foolrationale':'pair8','banquet':'students','localonly':'shimon','image':'shimon','outwardworship':'shimon','outwardthreat':'shimon','lament':'shimon','rankvenue':'pair11','expandvenue':'pair11','openvenue':'baraita11','ravhur':'rav12','shmuelhur':'shmuel12','karpas':'yosei12','rankcouch':'judah','jealousy':'nehemiah','silverlegs':'nehemiah','stones':'assi','stoneverse':'assi','ravdar':'rav15','shmueldar':'shmuel15','freedom':'ishmael','voice':'heaven','wine':'rav16','control_invite':'shimon','control_request':'students'}
em={'babelanswer':'exileanswer','countanswer':'ruinsanswer','countcorrection':'ruinscorrect','fourteenthanswer':'partial','baraitasupport':'additional','danielsupport':'understood','verseanswer':'visitation','edicts':'commission','messiahanswer':'complaint','persiaanswer':'pact1','reciprocal':'pact2','garmentsupport':'glory','wisesupport':'wisebasis','foolsupport':'foolbasis','banquetanswer':'feastanswer','banquetobjection':'shushan','imageanswer':'imageanswer','favorobjection':'','outwardqual':'actqualify','favoranswer':'favoranswer','outwardanalogy':'measure','lamentsupport':'heart','ravhuranswer':'hur_rav','shmuelhuranswer':'hur_shmuel','jealousobjection':'envy','couchalternative':'feetdistinction feetanswer','stonesupport':'crownstones','voiceanswer':'voiceanswer'}
mapping={};notes={}
def assign(r,ids,n):need(all(i in pr for i in ids),'missing map '+r['id']);mapping[r['id']]=ids;notes[r['id']]=n
for r in R['records']:
 l=r['layer'];stem=r['id'][4:]
 if l=='structure':assign(r,[x['id'] for x in P['records'] if x['layer']=='structure' and any(a['segment_id']==b['segment_id'] for a in x['evidence'] for b in r['evidence'])],'Reader single-segment partitions versus producer grouped units; chronology open-left status and cross-segment graph assessed separately.');continue
 if l in ['claims','positions']:
  ids=['mg36d_'+('c_' if l=='claims' else 'p_')+x for x in cm[stem].split()];note='Same source content with split/composite granularity; mode, holder, conditions and uncertainty compared without normalization.'
  if stem=='localonly':ids=['mg36d_q_shushan'];note='Conditional challenge rendered as reader claim/position versus producer objection question; content retained.'
  if stem=='jealousy':ids=['mg36d_q_envy'];note='Nehemiah objection rendered as conditional claim/position versus producer rhetorical question; same local challenge.'
  assign(r,ids,note)
 elif l=='questions':assign(r,['mg36d_q_'+x for x in qm[stem].split()],'Explicit or reconstructed question compared with evidence; composite grouping preserves subquestions except omissions identified separately.')
 elif l=='utterances':
  ids=[x['id'] for x in P['records'] if x['layer']=='utterances' and any(a['segment_id']==b['segment_id'] for a in x['evidence'] for b in r['evidence'])]
  if stem in ['control_invite','control_request']:ids+=['mg36d_c_'+('invitation' if stem=='control_invite' else 'request'),'mg36d_p_'+('invitation' if stem=='control_invite' else 'request')]
  assign(r,ids,'Reader atomic discourse within producer composite; control utterances also correspond to producer narrated claims/positions, not new independent occurrences.')
 elif l=='attributions':
  ids=['mg36d_a_'+am[stem]]
  if r['id']=='r_t_voice':ids=['mg36d_a_rava16']
  if stem=='cyrusedict':ids+=['mg36d_c_commission'];note='Reader quoted Cyrus speaker versus producer Rava exposition/proof scope: distinct attribution levels, not competing historical speakers.'
  elif stem in ['complaint','cyrusfailure']:ids+=['mg36d_p_complaint'] if stem=='complaint' else ['mg36d_p_expect','mg36d_p_delegate'];note='Reader quoted God and homilist transmission split; producer named homilist plus explicit God/Cyrus positions. Containment, not identical holder.'
  elif r['id']=='r_t_rankcouch':note='Reader explicitly types baraita transmission; producer composite12a13 and Judah attribution retain תניא evidence, no named transmitter invented.'
  else:note='Named, collective or unmarked scope correspondence; quoted-authority and transmitter distinctions retained.'
  assign(r,ids,note)
 elif l=='edges':
  assign(r,['mg36d_e_'+x for x in em[stem].split()],'Argument correspondence; compare literal endpoints/relation below rather than assuming graph identity.')
  if stem=='reciprocal':notes[r['id']]='Reader reciprocal branch qualifies first branch; producer second branch answers reconstructed order question. Both conditional branches retained, different target granularity.'
  if stem=='outwardanalogy':notes[r['id']]='Reader analogy threat→act reverses producer act→threat. Source they acted outwardly, likewise God did; preserve comparison direction difference, no inferred causal reversal or forced normalization.'
  if stem=='couchalternative':notes[r['id']]='Reader correction relation is Nehemiah local alternative, explicitly not globally adjudicated; producer distinction+answer preserves earlier Judah claim.'
  if stem=='favorobjection':notes[r['id']]='Reader explicit objection edge from favoritism question to image claim; producer question, composite dialogue and answer/qualification edges retain challenge without separate objection link.'
need(len(mapping)==259,'allreader')
def evidence(r):return [dict(e,ref=rows[e['segment_id']]['ref'],source_sha256=sha(source)) for e in r['evidence']]
rm=[dict(reader_id=r['id'],layer=r['layer'],producer_ids=mapping[r['id']],disposition=notes[r['id']],reader_content=r['content'],reader_uncertainty=r['uncertainty'],reader_evidence=evidence(r),producer_content={i:pr[i]['content'] for i in mapping[r['id']]},producer_evidence={i:evidence(pr[i]) for i in mapping[r['id']]}) for r in R['records']]
pm=[]
for r in P['records']:
 ids=[i for i,v in mapping.items() if r['id'] in v];pm.append(dict(producer_id=r['id'],layer=r['layer'],reader_ids=ids,disposition='Mapped with explicit granularity/scope qualifications.' if ids else 'PENDING_MANUAL_UNPAIRED',content=r['content'],uncertainty=r['uncertainty'],evidence=evidence(r)))
save('EXACT_RECORD_MAPPINGS_WORKING.json',dict(producer_to_reader=pm,reader_to_producer=rm))
save('TECHNICAL_CHECKS.json',dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),producer_native_delta_on_pinned35base='PASS exact candidate records/coverage/tails',full35history='Previously independently replayed in block01 actual review; no fresh historical replay claimed here',reader_first_and_prior_final_native_failures=failures,reader_V2_native='PASS graph endpoint layers/FK/active dependencies/partitions/exact tails',V2_semantic_delta=0,reader_selfcorrection_added_records=[r['id'] for r in selfcor['added_records']],source_sha256=sha(source),runner_sha256=sha(HERE/'runner.py'),producer_counts=dict(collections.Counter(r['layer'] for r in P['records'])),reader_counts=dict(collections.Counter(r['layer'] for r in R['records'])),producer_tails=P['open_tails'],reader_tails=R['open_tails'],producer_zero_cells=sum(not c['record_ids'] for c in pc.values()),reader_zero_cells=sum(not c['record_ids'] for c in rc.values()),all160_native_cells_valid=True,observations=observations,producer_observation_count=len(observations),dependencies='PASS exact new records, external hashes and source context spans',producer_manifest_members=len(mf['files'])))
print('UNPAIRED',[(x['producer_id'],x['layer']) for x in pm if not x['reader_ids']]);print('TECH',len(observations),'observations')
