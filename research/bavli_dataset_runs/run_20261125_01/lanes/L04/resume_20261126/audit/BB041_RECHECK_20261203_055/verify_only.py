"""Independent read-only exact041 recheck; semantic adjudications are frozen separately."""
from pathlib import Path
import json,hashlib,subprocess,sys,collections
D=Path(__file__).parent;C=D.parent
P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/bava_batra')
A=P/'detached_20261203_040';B=P/'detached_20261203_041'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(x):return {k:v for k,v in x.items() if k not in ['release_state','review_state','ml_eligible']}
def verify(run_native=True):
 pins=[(B/'REPAIR_PROPOSAL_041.json','d44595f983cf4af5792d8c6ecf88b8f5474fbc631be6661541358c768adeb192'),(B/'DETACHED_SNAPSHOT_041.json','21a16722597dace6bd37fc6a9b58d4a827278526c9bcf644f8f8ec131befec59'),(B/'FREEZE_041.json','6d2a3f35c88517e36ed05d0b6a7965130fee4d237ebe920ab3677f152f195425'),(B/'DELIVERY_MANIFEST.json','7f54661ff3eed21ac64923bfa5083c4ab2c72ce10e203b0955fb8df57aa992fa'),(C/'COMPARISON_FREEZE.json','ef032ba5b25656c1ffed0e054d5196ca581933be3ad8399ebe5f950b11111d3d')]
 for root,n in [(B,'DELIVERY_MANIFEST.json'),(B,'FREEZE_041.json'),(A,'FREEZE_040.json'),(C,'COMPARISON_FREEZE.json')]:pins.extend((root/f,h) for f,h in read(root/n)['files'].items())
 pins.extend((Path(x['path']),x['sha256']) for x in read(C/'PINS.json'))
 for p,h in pins:assert sha(p)==h,('pin',str(p))
 old=read(A/'DETACHED_SNAPSHOT_040.json');new=read(B/'DETACHED_SNAPSHOT_041.json');prop=read(B/'REPAIR_PROPOSAL_041.json')
 oa={r['id']:r for r in old['records'] if r['release_state']=='valid'};na={r['id']:r for r in new['records'] if r['release_state']=='valid'}
 replacements={r['supersedes']:r for r in prop['records'] if 'supersedes' in r}; additions=[r for r in prop['records'] if 'supersedes' not in r]
 assert len(replacements)==34 and len(additions)==36 and len(prop['records'])==70
 mapping={i:r['id'] for i,r in replacements.items()}
 def remap(v):
  if isinstance(v,str):return mapping.get(v,v)
  if isinstance(v,list):return [remap(x) for x in v]
  if isinstance(v,dict):return {k:remap(x) for k,x in v.items()}
  return v
 # Independent exact delta, no reliance on producer's loss summary.
 assert set(na)==(set(oa)-set(replacements))|{r['id'] for r in prop['records']}
 for i,x in oa.items():
  if i not in replacements:assert x==na[i],('untouched',i)
  else:assert next(r for r in new['records'] if r['id']==i)==dict(x,release_state='superseded')
 assert len(na)==len(oa)+36
 edits=[]
 for i,r in replacements.items():
  before=remap(clean(oa[i]));before['supersedes']=i
  if before!=r:edits.append(dict(old_id=i,new_id=r['id'],before=before,after=r))
 expected={f'bb.d040.{k}.{s}' for k in ['rm_verse','pillar_verse','chest_verse','side_verse','huna_verse','yosef_verse'] for s in ['u','p']}|{'bb.d040.huna_context','bb.d040.acha_context','bb.d040.outside_support'}
 assert {x['old_id'] for x in edits}==expected and len(edits)==15
 for x in edits:
  a,b=x['before'],x['after']
  if a['layer']=='utterances':assert a['content']['textual_voice']==b['content']['textual_voice'] and a['evidence']==b['evidence'] and a['links']==b['links']
  if a['layer']=='positions':assert {k:v for k,v in a['content'].items() if k!='local_status'}=={k:v for k,v in b['content'].items() if k!='local_status'} and a['evidence']==b['evidence']
 for i,x in oa.items():
  if x['layer']=='claims':assert na[mapping.get(i,i)]['content']==x['content'],('claim_fact_loss',i)
 core={c['segment_id'] for c in prop['coverage']};assert len(core)==20 and len(prop['coverage'])==160
 oldcov={(c['segment_id'],c['layer']):c for c in old['coverage']};newcov={(c['segment_id'],c['layer']):c for c in new['coverage']};assert set(oldcov)==set(newcov)
 cells=[]
 for c in prop['coverage']:
  sid,layer=c['segment_id'],c['layer'];prior=oldcov[sid,layer];after=newcov[sid,layer]
  assert c=={k:v for k,v in after.items() if k!='proposal_execution'} and after['proposal_execution']==prop['execution']
  exact={i for i,x in na.items() if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])}
  assert set(c['record_ids'])==exact and len(exact)==len(c['record_ids'])
  remapped={mapping.get(i,i) for i in prior['record_ids']};assert remapped<=exact
  assert bool(prior['record_ids'])==bool(c['record_ids'])
  if not exact:assert c['rationale']==prior['rationale']
  cells.append(dict(segment_id=sid,layer=layer,prior_ids=prior['record_ids'],current_ids=c['record_ids'],new_ids=sorted(exact-remapped),lost_ids=[],zero_preserved=not bool(exact)))
 for key,x in oldcov.items():
  if key[0] not in core:assert x==newcov[key],('outside_core_coverage',key)
 def deps(x):
  z=set(x['links']);c=x['content']
  if x['layer']=='attributions':z.add(c['scope'])
  if x['layer']=='positions':z.add(c['claim_id']);z.update([c['question_id']] if c['question_id'] else [])
  if x['layer']=='edges':z.update([c['source_id'],c['target_id']])
  return z
 for i,x in na.items():
  assert set(x['links'])<=na.keys(),('active_link_dependency',i)
  if i.startswith(('bb.d040.','bb.d041.')):
   assert deps(x)<=na.keys(),('active040_041_dependency',i)
   c=x['content']
   if x['layer']=='attributions':assert c['scope'] in x['links'] and na[c['scope']]['layer']=='utterances'
   if x['layer']=='positions':assert c['claim_id'] in x['links'] and na[c['claim_id']]['layer']=='claims';assert c['question_id'] is None or (c['question_id'] in x['links'] and na[c['question_id']]['layer']=='questions')
   if x['layer']=='edges':assert c['source_id'] in x['links'] and c['target_id'] in x['links']
 closure=set(expected)
 while True:
  nxt=closure|{i for i,x in oa.items() if deps(x)&closure}
  if nxt==closure:break
  closure=nxt
 assert closure==set(replacements)
 # P01 exact eight voices and quotation edges, preserving citing scopes.
 quote_keys=['ami_possible','rm_verse','pillar_verse','chest_verse','side_verse','huna_verse','yosef_verse','resh_lakish']
 for k in quote_keys:
  u=na['bb.d041.quote_'+k+'.u'];a=na['bb.d041.quote_'+k+'.a'];e=na['bb.d041.quote_'+k+'.edge']
  assert a['content']['role']=='quoted_authority' and a['content']['scope']==u['id']
  assert e['content']['relation']=='quotation' and e['content']['source_id']==u['id'] and e['content']['target_id']==mapping.get('bb.d040.'+k+'.u','bb.d040.'+k+'.u')
 # P02 and P03 invariants; semantic acceptability is recorded in source adjudications.
 for k in ['rm_transition','ry_transition']:
  assert na['bb.d041.'+k+'.u']['evidence'][0]['quote']=='פירנסת ארון לארכו צא ופרנס ארון לרחבו'
  assert na['bb.d041.'+k+'.c']['content']['proposition']=='Having accounted for the ark length, proceed to account for its width.'
 for k,target in [('huna','huna_writes'),('acha','acha_writes')]:
  e=na['bb.d041.'+k+'_context']['content'];assert e['source_id']=='bb.d041.'+k+'_result.c' and e['target_id']=='bb.d040.'+target+'.c' and e['relation']=='qualification'
 e=na['bb.d041.outside_support']['content'];assert e==dict(source_id='bb.d040.ry_on_chest.c',target_id='bb.d040.ry_outside.c',relation='qualification',explicitness='editorial_reconstruction')
 assert new['open_tails']==old['open_tails'] and len(old['proposals'])==40 and len(new['proposals'])==41
 native=[]
 if run_native:
  for label,cmd in [('original_comparison',[sys.executable,'-B','-X','utf8',str(C/'verify_only.py')]),('full39_040_041',[sys.executable,'-B','-X','utf8',str(B/'repair_041.py'),'--verify-only'])]:
   z=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8');assert z.returncode==0,(label,z.stderr);native.append(dict(label=label,command=cmd,stdout=z.stdout,stderr=z.stderr,returncode=z.returncode))
 return dict(result='PASS',pins=[dict(path=str(p),sha256=h) for p,h in pins],replacements=34,additions=36,semantic_seed_edits=edits,pure_id_dependency_replacements=19,all_original_claim_contents_preserved=True,all_untouched_active_records_preserved=True,active_dependency_closure=True,typed_scope_limit='040/041 attributions, positions, edges only; prose claim scope exceptions remain; no whole-history typed PASS.',cells=cells,native=native,canonical_writes=0,new_core_credit=0)
if __name__=='__main__':
 for n,h in read(D/'MANIFEST.json')['files'].items():assert sha(D/n)==h,('recheck_artifact',n)
 result=verify();saved=read(D/'MECHANICAL_RECHECK.json');assert result==saved
 print(json.dumps(dict(result='PASS',replacements=34,additions=36,cells=160,original_claim_contents_preserved=True,full_native_chain='39->040->041',canonical_writes=0,new_core_credit=0),indent=2))
