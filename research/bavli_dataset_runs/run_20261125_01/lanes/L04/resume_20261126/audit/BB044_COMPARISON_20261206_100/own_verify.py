exec((__import__('pathlib').Path(__file__).parent/'source_inspection.py').read_text(encoding='utf-8-sig').split('for i,pg')[0])
cand=read(P/'DETACHED_SNAPSHOT_044.json');active=[z for z in cand['records'] if z['release_state']=='valid']
sha=lambda b:hashlib.sha256(b).hexdigest()
checks={}
for label,d,name in [('producer',P,'DELIVERY_MANIFEST.json'),('reader',R,'FINAL_MANIFEST.json')]:
 m0=read(d/name)
 for n,h in m0['files'].items():assert sha((d/n).read_bytes())==h,(label,n)
 checks[label+'_manifest']={'sha256':sha((d/name).read_bytes()),'members':len(m0['files'])}
spec=importlib.util.spec_from_file_location('native',j['native_validator']['path']);n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
job=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra');meta,ss=n.load(job);auth=read(P/'AUTHORIZATION044.json');base=read(job/'snapshots'/(auth['base_snapshot_sha256']+'.json'))
snap=n.empty()
for h in base['proposals']:
 raw=(job/'proposals'/(h+'.json')).read_bytes();assert sha(raw)==h
 old=snap['proposals'];snap=n.validate_apply(snap,json.loads(raw),ss,meta);snap['proposals']=old+[h]
assert n.encoded(snap)==n.encoded(base)
snap=n.validate_apply(snap,p,ss,meta);snap['proposals']=base['proposals']+[sha(n.encoded(p))]
assert n.encoded(snap)==n.encoded(cand)
checks['own_producer_replay']={'prior':len(base['proposals']),'candidate':1,'exact_bytes':True,'candidate_sha256':sha(n.encoded(snap)),'report':n.report(snap,ss)}
i=read(R/'initial_reading.json');delta=read(R/'additive_errata.json')
a=n.validate_apply(n.empty(),i,ss,i);b=n.validate_apply(a,delta,ss,i);c0=n.validate_apply(n.empty(),r,ss,i)
norm=lambda rr:sorted([{k:v for k,v in z.items() if k not in ['review_state','release_state','ml_eligible','supersedes']} for z in rr if z.get('release_state','valid')=='valid'],key=lambda z:z['id'])
assert norm(b['records'])==norm(c0['records']);assert b['coverage']==c0['coverage'];assert b['open_tails']==c0['open_tails']
checks['own_reader_replay']={'initial':len(i['records']),'additive':len(delta['records']),'final_active':len(r['records']),'equivalence':True}
for label,data,rows in [('producer',p,active),('reader',r,r['records'])]:
 ids={z['id']:z for z in rows};assert len(ids)==len(rows)
 for z in rows:
  for ev in z['evidence']:assert ss[ev['segment_id']]['text'][ev['start_char']:ev['end_char']]==ev['quote']
  for link in z['links']:assert link in ids
  ct=z['content'];deps=[]
  if z['layer']=='positions':
   assert ids[ct['claim_id']]['layer']=='claims'
   if ct['question_id']:assert ids[ct['question_id']]['layer']=='questions'
  if z['layer']=='edges':assert ct['source_id'] in ids and ct['target_id'] in ids
  if z['layer']=='attributions' and ct['scope'] in ids:pass # claim scopes allowed; no invented utterance-only rule
 for cell in data['coverage']:
  if cell['segment_id'] not in refs:continue
  expected={z['id'] for z in rows if (z['layer']==cell['layer'] or (label=='producer' and cell['layer']=='reconciliation')) and any(ev['segment_id']==cell['segment_id'] for ev in z['evidence'])}
  assert set(cell['record_ids'])==expected,(label,cell['layer'])
 assert len(data['coverage'])==160
 checks[label+'_own_checks']={'quotes':True,'duplicates':True,'typed_positions_edges_links':True,'scope_policy':'native accepts claim scopes/prose historical scopes; not forced utterance-only','coverage_closure':160,'partitions':'native validated','open_tail_count':len(data['open_tails']),'open_tail_ids':data['open_tails']}
def write(name,obj):
 raw=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8')
 if (O/name).exists():assert json.loads((O/name).read_text(encoding='utf8'))==obj
 else:(O/name).write_bytes(raw)
write('OWN_CHECKS.json',checks)
print(json.dumps({'pass':True,'checks_file':str(O/'OWN_CHECKS.json')}))




