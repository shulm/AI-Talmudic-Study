from pathlib import Path
import json,hashlib,sys,contextlib,io
O=Path(__file__).resolve().parent;C=O.parent
P=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261203_061')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run():
 pins={'repair061.json':'6cc98b6da4f9dfaa3e9b6a7e5555d7c8abb1187fdf6d5814c466ac9ea40ad87e','detached061_snapshot.json':'a875a14cc869e309ce2e80412affe3ec5fc99c68c068f2eb28cfebe13ab8f811','PACKAGE_MANIFEST.json':'c2e537e341686391bbfb174d63e07122e4e4ef28cd70102955ab2b62d70b1b69'}
 for n,v in pins.items():assert h(P/n)==v,n
 for n,v in read(P/'PACKAGE_MANIFEST.json')['files'].items():assert h(P/n)==v,n
 assert h(C/'FINAL_MANIFEST.json')=='395fb3ee0bef9611ecfa0d94c4cd622a1f100f14ba719ce46310cbc7dfae714a'
 for n,v in read(C/'FINAL_MANIFEST.json')['files'].items():assert h(C/n)==v,n
 for p,v in read(C/'ASSIGNMENT_PINS.json').items():assert h(p)==v,p
 # Reexecute frozen comparator in its strict no-write mode:61 accepted native proposals,
 # frozen060 and reader initial+twoerrata. No producer authoring helper is run.
 ns={'__file__':str(C/'compare.py'),'__name__':'frozen_compare_replay'}
 previous_argv=sys.argv;sys.argv=[str(C/'compare.py'),'--verify-only']
 try:
  with contextlib.redirect_stdout(io.StringIO()):exec(compile((C/'compare.py').read_bytes(),str(C/'compare.py'),'exec'),ns)
 finally:sys.argv=previous_argv
 m=ns['m'];parent=ns['candidate'];ss=ns['ss'];job=ns['job'];proposal=read(P/'repair061.json')
 state=m.validate_apply(parent,proposal,ss,job);state['proposals']=parent['proposals']+[h(P/'repair061.json')]
 assert m.encoded(state)==(P/'detached061_snapshot.json').read_bytes()
 old={r['id']:r for r in parent['records']};new={r['id']:r for r in state['records']}
 expected={
 'ta.det061.reading.friday.qualifies':('qualification','ta.det060.reading.friday','ta.det060.reading.times',['Friday Mincha']),
 'ta.det061.blessing.yehuda.meir':('distinction','ta.det060.baraita.yehuda.afternoon','ta.det060.baraita.meir',['Mincha','Neila']),
 'ta.det061.blessing.yosi.meir':('distinction','ta.det058.context.yosi','ta.det060.baraita.meir',['Mincha']),
 'ta.det061.blessing.yosi.yehuda':('distinction','ta.det058.context.yosi','ta.det060.baraita.yehuda.afternoon',['Neila'])}
 assert set(new)-set(old)==set(expected)
 assert all(new[k]==v for k,v in old.items())
 assert len(proposal['records'])==4 and all(r['layer']=='edges' and not r.get('supersedes') for r in proposal['records'])
 rows=[]
 for rid,(relation,sid,tid,services) in expected.items():
  r=new[rid];c=r['content'];assert c==dict(explicitness='source_explicit',relation=relation,source_id=sid,target_id=tid)
  assert set(r['links'])=={sid,tid} and new[sid]['layer']==new[tid]['layer']=='claims'
  assert r['uncertainty']
  if rid=='ta.det061.blessing.yosi.meir':assert 'Scope: Mincha only' in r['uncertainty'][0] and 'No Yosi Shacharit/Musaf' in r['uncertainty'][0]
  if rid=='ta.det061.blessing.yosi.yehuda':assert 'Scope: Neila only' in r['uncertainty'][0] and 'No Yosi Shacharit/Musaf' in r['uncertainty'][0]
  for e in r['evidence']:assert ss[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
  rows.append(dict(record=r,source_record=new[sid],target_record=new[tid],restricted_services=services,assessment='SOURCE_REREAD_CONFIRMED_SCOPED_RELATION',evidence_refs=[ss[e['segment_id']]['ref'] for e in r['evidence']]))
 def cov(s):return {(c['segment_id'],c['layer']):c for c in s['coverage']}
 before,after=cov(parent),cov(state)
 assert set(before)==set(after)
 refs=['Taanit 26a:8','Taanit 26b:9','Taanit 26b:10'];ids={s['id'] for s in ss.values() if s['ref'] in refs}
 changed={k for k in before if before[k]!=after[k]};wanted={(sid,l) for sid in ids for l in ['edges','reconciliation']}
 assert changed==wanted=={(c['segment_id'],c['layer']) for c in proposal['coverage']}
 active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
 core={c['segment_id'] for c in ns['pp']['coverage']}
 cells=[c for c in state['coverage'] if c['segment_id'] in core];assert len(cells)==160
 for c in cells:
  assert c['extraction_state']=='completed'
  if c['layer']!='reconciliation':assert set(c['record_ids'])=={r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 for k in changed:
  assert before[k]['extraction_state']==after[k]['extraction_state']=='completed'
  assert after[k]['rationale'].startswith(before[k]['rationale'])
  if k[1]=='reconciliation':assert before[k]['record_ids']==after[k]['record_ids']==[]
 strict=set(read(C/'STRICT_SCOPE_IDS.json'))|set(expected)
 assert len(strict)==495
 for rid in strict:
  r=active[rid];c=r['content'];assert all(x in active for x in r['links'])
  if r['layer']=='attributions':assert c['scope'] in active and c['scope'] in r['links']
  if r['layer']=='positions':assert active[c['claim_id']]['layer']=='claims' and c['claim_id'] in r['links']
  if r['layer']=='edges':assert {c['source_id'],c['target_id']}<=set(r['links'])
 exceptions=read(C/'SCOPE_EXCEPTIONS.json')
 assert len(exceptions)==4 and all(x['id'] not in strict for x in exceptions)
 for x in exceptions:assert active[x['id']]==old[x['id']] and active[x['id']]['content']['scope']==x['scope']
 assert proposal['open_tails']==ns['pp']['open_tails']
 assert set(m.report(state,ss)['completed_by_layer'].values())=={761}
 assert set(m.report(state,ss)['next_unprocessed_by_layer'].values())=={'Taanit 26b:14'}
 assert h(ns['JOB']/'CURRENT.json')==ns['before']
 for n,v in read(C/'FINAL_MANIFEST.json')['files'].items():assert h(C/n)==v,n
 result=dict(status='PASS_EXACT061_REPAIR_RECHECK_NO_WRITES',native_order='61accepted→060→061',accepted_base_proposals=61,proposal_sha256=pins['repair061.json'],candidate_sha256=pins['detached061_snapshot.json'],new_records=4,changed_existing_cells=6,core_cells=160,new_core_credit=0,context_credit=0,exact_dependency_scope_records=495,full_history_scope_exceptions=exceptions,canonical_completed_each_pass=741,candidate_completed_each_pass=761,next_unprocessed='Taanit 26b:14',original_records_unchanged=True,original_comparison_unchanged=True,reader_unchanged=True,open_tails_unchanged=True,canonical_writes=False,admission=False,ml_eligible=False,closed_producer_findings=['P01','P02'],preserved_reader_findings=['R01','R02'],preserved_unresolved=['U01'],preserved_scope_granularity=['C01','G01','G02','G03'],relations=rows,cell_delta=[dict(ref=ss[k[0]]['ref'],layer=k[1],before=before[k],after=after[k]) for k in sorted(changed)])
 if (O/'RECHECK.json').exists():assert read(O/'RECHECK.json')==result,'frozen result changed'
 if (O/'FINAL_MANIFEST.json').exists():
  for n,v in read(O/'FINAL_MANIFEST.json')['files'].items():assert h(O/n)==v,n
 return result
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,sort_keys=True,indent=2))
