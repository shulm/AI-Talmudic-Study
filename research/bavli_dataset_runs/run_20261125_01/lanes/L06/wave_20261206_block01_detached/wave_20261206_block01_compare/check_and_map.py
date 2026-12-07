import json, pathlib, hashlib, ast, collections, datetime, re
import jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06')
OUT=B/'wave_20261206_block01_compare'; PD=B/'wave_20261206_block01_producer'; RD=B/'wave_20261206_block01_source'
HERE=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(n,d): (OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf-8')
def need(x,s):
 if not x:raise AssertionError(s)
pins={PD/'ARTIFACT_MANIFEST.json':'b43d2e9a1630c4c285c280c8b3fc95a34129ea0fdfb66afe405e38ae8be25e4c',PD/'proposal.json':'b9bbb0841dfc0cece7717812b3c6a87809a590a6e1874ab8f74cc24706b71693',PD/'candidate_snapshot.json':'479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd',RD/'FINAL_MANIFEST.json':'efe9b934d7ab9a9726cec0966b1b2bdeaec9e0c88c34c17cc1f2e9b2a6b6e1df',RD/'FINAL_NATIVE_READING.json':'6671c9de7d69a99e650e24a84811c35dae1789aca9ecab9db70bcfaa614b373c'}
for f,h in pins.items():need(sha(f)==h,str(f))
manifest_checks=[]
for root,n in [(PD,'ARTIFACT_MANIFEST.json'),(RD,'FIRST_FREEZE_MANIFEST.json'),(RD,'FINAL_MANIFEST.json')]:
 d=read(root/n)
 for f,h in d['files'].items():need(sha(root/f)==h,f)
 manifest_checks.append(dict(path=str(root/n),sha256=sha(root/n),members=len(d['files'])))
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json')
need(sha(source)=='1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87','source hash')
src=read(source)['text']; job=read('F:/Sefaria_QA/resume_20261206/wave_queues/Megillah/block_01/NEUTRAL_SOURCE_JOB.json')
rows=job['core']+job['read_only_context']; rows={r['id']:r for r in rows}; core=[r['id'] for r in job['core']]
for r in rows.values():
 i,j=r['source_index'];need(src[i][j]==r['text'],'original '+r['ref'])
P=read(PD/'proposal.json');R=read(RD/'FINAL_NATIVE_READING.json');base=read(B/'megillah_cycle3_detached_20261203/repair_v2/candidate_snapshot.json');cand=read(PD/'candidate_snapshot.json')
# Historical partition text is checked against the original array, never against generated labels.
original_texts={t for page in src for t in page}
segments={sid:{'text':r['text']} for sid,r in rows.items()}
for r in base['records']:
 if r['layer']=='structure' and r['content']['primary']:
  for e in r['evidence']:
   if e['start_char']==0 and e['end_char']==len(e['quote']):
    need(e['quote'] in original_texts,'historical full source');segments.setdefault(e['segment_id'],{'text':e['quote']})
tree=ast.parse((HERE/'runner.py').read_text('utf-8-sig'));f=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply')
env=dict(jsonschema=jsonschema,read=read,HERE=HERE,need=need);exec(compile(ast.Module(body=[f],type_ignores=[]),'native_validate_apply','exec'),env);apply=env['validate_apply']
empty=dict(records=[],coverage=[],open_tails=[],proposals=[])
j={k:P[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']}
ps=apply(base,P,segments,j)
for k in ['records','coverage','open_tails']:need(ps[k]==cand[k],'candidate replay '+k)
first=apply(empty,read(RD/'FIRST_READING.json'),segments,j); corrected=apply(first,read(RD/'CORRECTION_001.json'),segments,j);resolved=apply(empty,R,segments,j)
active=[{k:v for k,v in r.items() if k!='supersedes'} for r in corrected['records'] if r['release_state']=='valid']
need(active==resolved['records'],'reader resolved lineage');need(corrected['coverage']==resolved['coverage'],'reader coverage lineage')
pr={r['id']:r for r in P['records']};rr={r['id']:r for r in R['records']};ca={r['id']:r for r in cand['records'] if r['release_state']=='valid'}
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
pc={(c['segment_id'],c['layer']):c for c in P['coverage']};rc={(c['segment_id'],c['layer']):c for c in R['coverage']}
need(set(pc)==set(rc)=={(s,l) for s in core for l in layers},'160 cells')
obs=read(PD/'production_observations.json');oh=[]
required={k for k,c in pc.items() if k[1]=='reconciliation' or not c['record_ids'] or c['extraction_result']=='abstained_ambiguous'}
need({(x['segment_id'],x['layer']) for x in obs['cells']}==required,'observation set')
for x in obs['cells']:
 f=PD/x['source_pass_evidence']['path'];need(sha(f)==x['source_pass_evidence']['sha256'],'obs hash');o=read(f);k=(o['segment_id'],o['layer']);t=segments[k[0]]['text']
 need(t[o['start']:o['end']]==o['quote'],'obs evidence');need(o['coverage_cell_sha256']==digest(dict(pc[k],proposal_execution=P['execution'])),'cell binding');need(o['snapshot_sha256']==sha(PD/'candidate_snapshot.json') and o['proposal_sha256']==sha(PD/'proposal.json'),'obs candidate')
 for it in o['observations']:
  for rid,h in it['record_hashes'].items():need(digest(ca[rid])==h,'obs record')
 if k[1]=='reconciliation':need(o['checked_record_hashes']=={rid:digest(r) for rid,r in ca.items() if any(e['segment_id']==k[0] for e in r['evidence'])},'reconciliation all records')
 oh.append(dict(path=str(f),sha256=sha(f),ref=rows[k[0]]['ref'],layer=k[1],assessments=[i['assessment'] for i in o['observations']],technical_status='PASS'))
deps=read(PD/'dependencies.json')
for x in deps['new_records']:
 r=ca[x['record_id']];need(digest(r)==x['record_sha256'],'dependency hash');c=r['content'];expected=set(r['links'])
 if r['layer']=='positions':expected|={c['claim_id']};expected|=({c['question_id']} if c['question_id'] else set())
 if r['layer']=='edges':expected|={c['source_id'],c['target_id']}
 need(expected==set(x['dependencies']),'dependency exact')
for e in deps['context_only_source_spans']:need(segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote'],'context span')
# Manually resolved semantic claim/question mapping. Composite records are not counted as omissions.
cm={'rav_name':'head','head':'nebuch gold','kill':'kill','destroy':'destroy accuse','shmuel_name':'black','yohanan_name':'ache','hanina_name':'poor tax','ahas_wicked':'identity_ahas','esau_wicked':'identity_esau','dathan_wicked':'identity_dathan','ahaz_wicked':'identity_ahaz','abraham':'identity_abraham','aaron_moses':'identity_aaron','david':'identity_david youth kinghumble','selfrule':'selfking','praise':'praise','blame':'blame','india_far':'distant20','india_near':'adjacent20','tipsah_far':'distant21','tipsah_near':'adjacent21','province_stages':'stages','surplus':'redundant derive','three':'three','ahab_witness':'ahabproof','ahab_inference':'ahabproof','nebuchadnezzar_world':'nebuchproof','ahas_world':'ahasproof','solomon_end':'notlast','solomon_version1':'versionone','solomon_version2':'versiontwo','solomon_unique':'abovebelow throne','jerusalem':'jerusalem','darius_seven':'seven satraps','cyrus_boast':'boast','verse_tension':'','settled_answer':'settled','ahas_belief':'confident','seventy_babel':'babylon70','seventy_ruins':'ruins70','belshazzar_sum':'sumfirst','vessels_first':'usefirst','exile_report':'exilecounts','exile_jehoiachin':'jehoiachin','exile_zedekiah':'zedekiah','nineveh':'conquests','release':'release','fortyfive_sum':'fortyfive','evil_23':'twentythree','own_two':'sumrepeat','no_redemption':'noredemption','vessels_repeat':'userepeat'}
qm=dict(amram='amram',why_count='needcount',ahab_oaths='oath',solomon='solomon',solomon_restored='restored',sennacherib='sennacherib',darius='darius',cyrus='cyrus',settled='sitting',calculation='calculation',fortyfive='fortyfive')
sm=dict(name='names',identity='identity',selfrule='accession',extent='extent',provinces='number',worldrule='universal',chronology='chronology')
am=dict(rav_name='rav15',head='rav15',kill='rav15',destroy='rav15',shmuel_name='shmuel16',yohanan_name='yohanan16',hanina_name='hanina16',selfrule='rav19',province_stages='hisda',three='baraita',settled_answer='rava',ahas_belief='ahas',belshazzar_sum='belshazzar',no_redemption='belshazzar',exile_report='master',nineveh='master',india_far='pair20',india_near='pair20',tipsah_far='pair21',tipsah_near='pair21')
maps={};notes={}
def assign(r,ids,n):
 need(all(i in pr for i in ids),'mapped nonexistent '+r['id']);maps[r['id']]=ids;notes[r['id']]=n
for r in R['records']:
 rid=r['id'];l=r['layer'];stem=rid.split('.')[2];ctx=stem.startswith('ctx_')
 if l=='edges':continue
 if ctx:assign(r,[],'Context-only typed expansion, outside declared core; producer records context dependencies/uncertainties rather than equivalent typed record. Zero added core credit.');continue
 if l=='structure':assign(r,['mg35d_s_'+sm[rid.split('.')[-1]]],'Same seven local partitions; chronology remains open at declared core end.');continue
 if l in ['claims','positions']:
  ids=['mg35d_'+('c_' if l=='claims' else 'p_')+x for x in cm[stem].split()]
  n='Semantic content retained; split/composite granularity and status/condition fields assessed with uncertainties, not normalized.'
  if stem=='verse_tension':ids=['mg35d_q_sitting','mg35d_u_11b_6'];n='Reader separately types scriptural juxtaposition as claim/position; producer composite utterance and question preserve tension. Cross-layer representation, not identity.'
  if stem=='ahab_inference':ids+=['mg35d_q_oath'];n='Reader explicit inferential claim/position corresponds to producer citation plus rhetorical oath question. Cross-layer, no exact identity.'
  assign(r,ids,n)
 elif l=='questions':assign(r,['mg35d_q_'+qm[stem]],'Same local question; Rava rephrasing versus encompassing initial juxtaposition distinguished at 11b:6.')
 elif l=='utterances':
  s=r['evidence'][0]['segment_id'];assign(r,[x['id'] for x in P['records'] if x['layer']=='utterances' and any(e['segment_id']==s for e in x['evidence'])],'Atomic reader utterance lies within producer composite; mapping is containment, not speaker equivalence.')
 elif l=='attributions':
  if stem in am:ids=['mg35d_a_'+am[stem]]
  else:
   ref=rows[r['evidence'][0]['segment_id']]['ref'].split()[1].replace(':','_');ids=['mg35d_a_frame_'+ref]
  assign(r,ids,'Scoped speaker/citation/frame mapping; no inference from name proximity. Reader exclusive voice qualifications tracked separately.')
# Edge mappings are explicit correspondences in argument function, not forced graph isomorphism.
em={'explain_head':'head gold','explain_kill':'kill','explain_destroy':'destroy accuse','self_praise':'praise','self_blame':'blame','parallel_far':'parallel_distant','parallel_near':'parallel_adjacent','amram_objection':'amram','amram_answer':'redundantanswer','count_answer':'derive','ahab_support':'oath ahabproof','ahab_witness_support':'oath','nebuchadnezzar_world_support':'nebuchproof','ahas_world_support':'ahasproof','ahas_backref':'','solomon_obj':'solomon','solomon_firstanswer':'notlast','restored_obj':'restored','restored_answer':'abovebelow','sennacherib_objection':'sennacherib','sennacherib_answer':'jerusalem','darius_objection':'darius','darius_answer':'seven','cyrus_objection':'cyrus','cyrus_answer':'boast','settled_answer_edge':'settled','settled_reason':'confident','calculation_answer':'sumanswer','exile_jehoiachin_explain':'align7','exile_zedekiah_explain':'align18','conquest_support':'conquests7','45answer':'fortyfiveanswer','release_support':'releaseproof','exile_support':'exilebase','tradition_support':'sum23','45_support':'sum45','two_support':'','royal_inference':'royalinference'}
for r in R['records']:
 if r['layer']!='edges':continue
 stem=r['id'].split('.')[2]
 if stem.startswith('ctx_'):assign(r,[],'Context-only graph elaboration; not a missing core edge. Endpoint semantics preserved, including limitation on correction target scope.');continue
 need(stem in em,'unmapped edge '+stem)
 assign(r,['mg35d_e_'+x for x in em[stem].split()],'Compared source/target meaning and direction; same argument function can use different split endpoints or relation vocabulary. See literal endpoints below.')
 if stem in ['tradition_support','45_support','two_support','royal_inference']:notes[r['id']]='Reader links to first sum at 11b:7; producer links proof/reported inference to repeated sum at 11b:10. Same narrated calculation, distinct textual occurrences. No occurrence equivalence or direction normalization.'
 if stem=='ahas_backref':notes[r['id']]='Editorial reconstruction selecting nearby-version proof as back-reference; producer keeps generic Ahasuerus already-established claim. Other geographical alternative not negated.'
 if stem=='two_support':notes[r['id']]='Reader connects own-two repeat to first sum; producer contains own-two inside sumrepeat claim. Legitimate extra graph granularity, no missing proposition.'
def ev(r):return [dict(e,ref=rows[e['segment_id']]['ref'],source_sha256=sha(source)) for e in r['evidence']]
rm=[]
for rid,r in rr.items():
 rm.append(dict(reader_id=rid,layer=r['layer'],producer_ids=maps[rid],disposition=notes[rid],reader_content=r['content'],reader_uncertainty=r['uncertainty'],reader_evidence=ev(r),producer_contents={i:pr[i]['content'] for i in maps[rid]},producer_evidence={i:ev(pr[i]) for i in maps[rid]}))
pm=[]
for pid,p in pr.items():
 ids=[rid for rid,pss in maps.items() if pid in pss]
 if ids:n='Mapped explicitly; retain split/composite, voice, status and direction qualifications.'
 elif p['layer']=='edges':n='Producer-only explicit edge among already represented claim/question endpoints; reader represents endpoint content without this separate relation. Not a count-based omission.'
 elif p['layer']=='attributions':n='Producer-only segment connective frame; reader atomic question/claim utterances preserve unmarked narration without separate frame attribution.'
 else:raise AssertionError('unreconciled producer '+pid)
 pm.append(dict(producer_id=pid,layer=p['layer'],reader_ids=ids,disposition=n,content=p['content'],uncertainty=p['uncertainty'],evidence=ev(p)))
save('EXACT_RECORD_MAPPINGS.json',dict(method='Manual source-semantic correspondences, expanded to every record; containment and cross-layer correspondences are not identity.',producer_to_reader=pm,reader_to_producer=rm,producer_records=len(pm),reader_records=len(rm)))
save('TECHNICAL_CHECKS.json',dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),input_pins={str(p):h for p,h in pins.items()},manifest_checks=manifest_checks,source_sha256=sha(source),runner_sha256=sha(HERE/'runner.py'),native_producer_delta_on_pinned34_base='PASS; records/coverage/open_tails equal candidate',historical34_replay='Parent reported PASS; comparator validates delta on pinned base, does not claim a fresh full-chain replay',reader_first_correction_resolved='PASS',source_quote_offsets='PASS every producer and reader record against original text',native_graph_FK_active_dependencies_partitions_tails='PASS both states',producer_record_counts=dict(collections.Counter(x['layer'] for x in P['records'])),reader_record_counts=dict(collections.Counter(x['layer'] for x in R['records'])),producer_tails=P['open_tails'],reader_tails=R['open_tails'],core_cells=len(pc),producer_zero_cells=sum(not x['record_ids'] for x in pc.values()),reader_zero_cells=sum(not x['record_ids'] for x in rc.values()),observation_cells=len(oh),dependencies='PASS exact new record dependency sets and context spans',observations=oh))
print('CHECKS AND MAPS',len(pm),len(rm),'unpaired P',[(x['producer_id'],x['layer']) for x in pm if not x['reader_ids']])
