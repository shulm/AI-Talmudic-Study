from pathlib import Path
import json,hashlib,sys,collections,datetime
O=Path(__file__).parent;R=O.parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');D=B/'megillah_cycle3_detached_20261203';V=D/'repair_v1/final';F=D/'repair_v2';C=B/'compare_megillah_cycle3_20261203';Q=C/'repair_v2_recheck';J=B/'bavli_megillah';pins={};checks=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):p=Path(p);pins[str(p)]=sha(p);return json.loads(p.read_text(encoding='utf-8-sig'))
def rh(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def pin(p,h):ck('pin '+str(p),sha(p)==h);pins[str(p)]=h
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
expected=['2127335c5e30cc8ec43902bcb6ce916275e64d7b7baec26bb90689c3f1633082','a25ef5f5b247c6a106f717bfbadcc1a9b27ed4929a2cc8da4de31b5f02dabd16','f7924edd46b2f44bb31846bae2bcf96af2b8f95ee0f91e8283827e8047ce0e48'];target='83f92afc6acf52acc237686577b34e02ea77fd5d4c00007ab313a29e3eb78484';base='1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5'
for n,h in [('FINAL_BOUNDED_VERDICT.json','d6ebb812b8f7189bf745e51bca2edef401de7055b27c568a038e9fac656ade55'),('RECHECK_MAPPINGS.json','b9b3beac0a3d2013d7ac9706716d7d077bc81701d25241ce6c144ddf0683f71c'),('RECHECK_FREEZE_MANIFEST.json','26ab728d4d4b7ccfcfc7a506a595fb2c8d1c517a9f453a99aacf6b15f3a868bc')]:pin(Q/n,h)
for folder in [C,C/'repair_recheck',Q]:
 m=rd(folder/('COMPARISON_FREEZE_MANIFEST.json' if folder==C else 'RECHECK_FREEZE_MANIFEST.json'))
 for group in ['inputs','outputs']:
  for f,h in m[group].items():pin(Path(f) if Path(f).is_absolute() else folder/f,h)
prior=rd(R/'delegated393_intake/MANIFEST.json')
for f,h in prior.get('files',prior).items():pin(R/'delegated393_intake'/f,h)
mapping=rd(V/'correction_mapping.json');delta=rd(F/'SEMANTIC_DEPENDENCY_DELTA.json')
for x in [mapping,delta]:
 for p,h in x.get('originals',{}).items():pin(p,h)
handoff=rd(B/'megillah_cycle3_lead_20261203/DETACHED_HANDOFF.json');ck('handoff ordered exact',handoff['ordered_detached_proposals']==expected and handoff['candidate']==target)
before={str(p):sha(p) for p in J.rglob('*') if p.is_file()};ck('canonical current unchanged base',rd(J/'CURRENT.json')['snapshot_sha256']==base);ck('owner2',rd(J/'OWNER.json')=={'owner':'/root/bava_kamma_owner','epoch':2})
runnerdir=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');pin(runnerdir/'runner.py','b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0');sys.path.insert(0,str(runnerdir));import runner
job,segs=runner.load(J);state=runner.empty();bs=rd(J/'snapshots'/(base+'.json'));ck('31 historical proposals',len(bs['proposals'])==31);chain=[]
paths=[J/'proposals'/(h+'.json') for h in bs['proposals']]+[D/'proposal.json',V/'correction_proposal.json',F/'correction_proposal.json']
for i,p in enumerate(paths):
 h=bs['proposals'][i] if i<31 else expected[i-31];pin(p,h);q=rd(p);old=state['proposals'];state=runner.validate_apply(state,q,segs,job);state['proposals']=old+[h];chain.append(h)
 if i==30:ck('historical exact bytes',runner.encoded(state)==(J/'snapshots'/(base+'.json')).read_bytes())
 if i>=31:ck('detached exact bytes '+str(i),runner.encoded(state)==(p.parent/'candidate_snapshot.json').read_bytes())
pin(F/'candidate_snapshot.json',target);ck('34 full replay',len(chain)==34);counts=collections.Counter(c['layer'] for c in state['coverage'] if c['extraction_state']=='completed');ck('380 all8',len(counts)==8 and set(counts.values())=={380})
s0=rd(D/'candidate_snapshot.json');s1=rd(V/'candidate_snapshot.json');p0=rd(D/'proposal.json');p1=rd(V/'correction_proposal.json');p2=rd(F/'correction_proposal.json');sr={x['id']:x for x in state['records']};r0={x['id']:x for x in s0['records']};sup=mapping['supersession'];ck('14 exact typed replacements',len(sup)==14 and {x['id'] for x in p1['records']}==set(sup.values()))
recorddiff=[]
for oid,nid in sup.items():
 a=r0[oid];b=sr[nid];ck('source evidence preserved '+oid,a['evidence']==b['evidence']);ck('qualification '+nid,bool(b['uncertainty']) and 'alternatives' in b['uncertainty'][-1]);recorddiff.append({'old':a,'new':b,'changed_fields':[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]})
for oid,a in r0.items():
 if oid not in sup:ck('unaffected record '+oid,sr[oid]==a)
ck('no claims or argument edge replacements',all(x['layer'] not in ['claims','edges'] for x in p1['records']));ck('v2 records tails identical',state['records']==s1['records'] and state['open_tails']==s1['open_tails'] and not p2['records'])
cells={(x['segment_id'],x['layer']):x for x in state['coverage']};oldcells={(x['segment_id'],x['layer']):x for x in s1['coverage']};keys={(x['segment_id'],x['layer']) for x in p0['coverage']};ck('160 exact core cells',len(keys)==160 and len({k[0] for k in keys})==20)
changes=[]
for k,c in cells.items():
 a=oldcells[k]
 if a!=c:
  ck('rationale only '+str(k),{f:v for f,v in a.items() if f!='rationale'}=={f:v for f,v in c.items() if f!='rationale'});changes.append({'before':a,'after':c})
ck('four rationale changes',len(changes)==4 and len(p2['coverage'])==4)
source=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');pin(source,p0['source_sha256']);sourcejson=rd(source);refs={x['id']:x['ref'] for x in rd(B/'review_megillah_cycle3_20261203/SOURCE_INVENTORY.json')['segments']};quotes=0
def evidence(x):
 global quotes
 if isinstance(x,dict):
  sid=x.get('segment_id',x.get('canonical_segment_id'));a=x.get('start_char',x.get('start'));z=x.get('end_char',x.get('end'))
  if sid and 'quote' in x and a is not None and z is not None:ck('quote '+sid,segs[sid]['text'][a:z]==x['quote']);quotes+=1
  for v in x.values():evidence(v)
 elif isinstance(x,list):
  for v in x:evidence(v)
active=[sr[sup.get(x['id'],x['id'])] for x in p0['records']];ck('216 active records',len(active)==216 and all(x['release_state']=='valid' for x in active));evidence(active);evidence(mapping['source_evidence'])
deps=rd(F/'dependencies.json')
for x in deps['new_records']:ck('dependency '+x['record_id'],rh(sr[x['record_id']])==x['record_sha256'])
for k,h in deps['external_record_dependencies'].items():ck('external dependency '+k,rh(sr[k])==h)
origins={}
for p,h in zip([p0,p1,p2],expected):
 for c in p['coverage']:origins[c['segment_id'],c['layer']]=h
obs=[]
for c in rd(F/'production_observations.json')['cells']:
 e=c['source_pass_evidence'];path=F/e['path'];pin(path,e['sha256']);x=rd(path);k=c['segment_id'],c['layer'];ck('observation bindings '+str(k),x['proposal_sha256']==origins[k] and x['snapshot_sha256']==target and x['coverage_cell_sha256']==rh(cells[k]));evidence(x)
 for z in x['observations']:
  for rid,h in z['record_hashes'].items():ck('observation record '+rid,rh(sr[rid])==h and sr[rid]['release_state']=='valid')
 obs.append({'key':k,'path':str(path),'sha256':sha(path),'observations':x['observations']})
ck('46 required observations',len(obs)==46 and {tuple(x['key']) for x in obs}=={k for k in keys if k[1]=='reconciliation' or not cells[k]['record_ids']})
maps=rd(Q/'RECHECK_MAPPINGS.json');ck('160 mapped active cells',len(maps['all_bounded_cells'])==160 and {(x['cell']['segment_id'],x['cell']['layer']) for x in maps['all_bounded_cells']}==keys)
for x in maps['all_bounded_cells']:
 k=x['cell']['segment_id'],x['cell']['layer'];ck('mapped cell '+str(k),x['cell']==cells[k] and x['original_observation_origin']==origins[k] and bool(cells[k]['rationale']))
 if x['ref']=='Megillah 10b:27':ck('10b27 explicit alternatives '+k[1],'unmarked' in cells[k]['rationale'] and ('alternatives' in cells[k]['rationale'] or 'exclusively' in cells[k]['rationale']))
verdict=rd(Q/'FINAL_BOUNDED_VERDICT.json');evidence(verdict);ck('no pending comparator request',verdict['required_remaining_findings']==[]);ck('canonical immutable',before=={str(p):sha(p) for p in J.rglob('*') if p.is_file()})
save('audit.json',{'status':'PASS_BOUNDED_CORRECTED_CHAIN_TECHNICAL_INTAKE','candidate_sha256':target,'ordered_detached_proposals':expected,'native_own_full_replay':chain,'counts':counts,'actual_base_sha256':base,'actual_owner':rd(J/'OWNER.json'),'active_records':216,'active_cells':160,'observations':46,'typed_delta':recorddiff,'coverage_delta':changes,'quote_bindings_checked':quotes,'checks':checks,'attributed_semantic_recheck':verdict,'limitations':['Technical intake, not fresh semantic rereading or independent semantic agreement. Comparator source-backed C3_P1 alternatives remain qualified.','Original C3_P1 REWORK, c273bf09 typed-positive/residual-negative recheck, all intermediate drafts, original393 and missing-freeze-timestamp limitation retained; no retroactive PASS.','C2_R1, R1-R3, D1-D7, prior exposure and repeated occurrence distinctions retained.','Zero source credit, comparison credit, promotion, canonical writes, admission or eligibility.'],'credits':0,'promotion':False,'admission':False,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
save('INPUT_HASHES.json',pins);save('MANIFEST.json',{'files':{p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='MANIFEST.json'}});print('AUDIT',sha(O/'audit.json'));print('MANIFEST',sha(O/'MANIFEST.json'))
