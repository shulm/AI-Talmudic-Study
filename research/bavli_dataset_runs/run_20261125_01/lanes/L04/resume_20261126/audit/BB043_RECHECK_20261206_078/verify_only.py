import sys
sys.dont_write_bytecode=True
import json,hashlib,runpy,io,contextlib
from pathlib import Path
O=Path(__file__).resolve().parent;ORIGINAL=O.parent
assert hashlib.sha256((ORIGINAL/'FREEZE.json').read_bytes()).hexdigest()=='e2372bd03082e09efa1a2034d825dcb923f67b04fdfe860fee8e67414a64e1de'
with contextlib.redirect_stdout(io.StringIO()):g=runpy.run_path(str(ORIGINAL/'verify_only.py'))
P=g['P'];R=g['R'];native=g['native'];read=g['read'];sha=g['sha'];need=g['need'];segs=g['segs'];meta=g['meta'];base=g['state'];core=g['core']
for f,h in {'DELIVERY_MANIFEST_043.json':'eac5d97e9642156fbc04062bc10020167af5cea61abc6deb3678900e99f8001c','FREEZE_043.json':'a3436d7d945e63150cd701a527c6e73cd2ce1aff79885ebeeec1e357f089c0bb','REPAIR_PROPOSAL_043.json':'fc6091149540fc4be4b401cc9ef18c3bcb9608ffaae39a19159ab580dd558b4f','DETACHED_SNAPSHOT_043.json':'19003ee49a57e51ccacc9629c9b4f6bb770522ea99b8eb8014fe8a7cb2f6f878','FINDING_DISPOSITIONS_043.json':'ed40b3e86ba98a9f4717f3ee18fa7d43f49664565999e606866cbce795cdeae9'}.items():need(sha(P/f)==h,f)
for manifest in ['FREEZE_043.json','DELIVERY_MANIFEST_043.json']:
 for f,h in read(P/manifest)['files'].items():need(sha(P/f)==h,manifest+' '+f)
p=read(P/'REPAIR_PROPOSAL_043.json');state=native.validate_apply(base,p,segs,meta);state['proposals']=base['proposals']+[sha(P/'REPAIR_PROPOSAL_043.json')]
need(native.encoded(state)==(P/'DETACHED_SNAPSHOT_043.json').read_bytes(),'exact41+042+043 replay');need(len(state['proposals'])==43,'43 proposals')
old={r['id']:r for r in base['records']};active={r['id']:r for r in state['records'] if r['release_state']=='valid'}
revs={r['supersedes']:r['id'] for r in p['records'] if r.get('supersedes')};adds=[r for r in p['records'] if not r.get('supersedes')]
need(len(revs)==48 and len(adds)==22 and len(p['records'])==70,'delta counts');need(revs==read(P/'REVISION_MAP_043.json'),'revision map')
for r in state['records']:
 if r['id'] in old:
  expected=dict(old[r['id']]);
  if r['id'] in revs:expected['release_state']='superseded'
  need(r==expected,'old immutable record '+r['id'])
prose=[];claimscopes=[]
for r in active.values():
 c=r['content'];deps=list(r['links'])
 if r['layer']=='attributions':
  if c['scope'] in active:
   need(active[c['scope']]['layer'] in ['utterances','claims','positions'],'attribution typed scope');deps.append(c['scope'])
   if active[c['scope']]['layer']=='claims':claimscopes.append(r['id'])
  else:prose.append(r['id'])
 if r['layer']=='positions':
  need(active[c['claim_id']]['layer']=='claims','claim FK');deps.append(c['claim_id'])
  if c['question_id']:need(active[c['question_id']]['layer']=='questions','question FK');deps.append(c['question_id'])
 if r['layer']=='edges':deps.extend([c['source_id'],c['target_id']])
 need(all(x in active for x in deps),'active dependency')
 if r['id'].startswith('bb.d043.'):
  need(set(deps)<=set(r['links']),'new typed link closure')
  if r['layer']=='attributions' and c['surface']:need(any(c['surface'] in e['quote'] for e in r['evidence']),'new literal surface')
need(len(prose)==419 and claimscopes==['bb.r036.reopen_lemma.quoted_authority'],'419 prose plus valid claim scope')
need({(c['segment_id'],c['layer']) for c in p['coverage']}=={(sid,l) for sid in core for l in native.LAYERS},'exact160 core cells')
for c in p['coverage']:
 expected={r['id'] for r in active.values() if (c['layer']=='reconciliation' or r['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 need(set(c['record_ids'])==expected and c['extraction_state']=='completed' and c['rationale'].strip(),'160 coverage closure')
need(state['open_tails']==base['open_tails'],'tail inventory unchanged')
report=native.report(state,segs);need(set(report['completed_by_layer'].values())=={377},'377 per pass');need(set(report['next_unprocessed_by_layer'].values())=={'Bava Batra 15a:16'},'next source')
# Verify repair meanings and dependency targets, not simply record counts.
for k,ref,target in [('joshua','Bava Batra 15a:7','joshua_books'),('samuel','Bava Batra 15a:8','samuel_books'),('david','Bava Batra 15a:9','david_psalms'),('moses','Bava Batra 15a:11','moses_books')]:
 pref='bb.d043.'+k+'_reprise';u=active[pref+'.u'];need(segs[u['evidence'][0]['segment_id']]['ref']==ref,'reprise address');need(u['evidence'][0]['start_char']==0,'local reprise opening')
 need(active[pref+'.a']['content']['candidates']==[],'anonymous reprise');e=active[pref+'.quotation']['content'];need(e['source_id']==pref+'.c' and e['target_id']=='bb.d042.'+target+'.c' and e['relation']=='quotation','reprise link')
for k in ['ethan_verse','heman_proof','job_efo_proof','uz_tree']:
 for suffix in ['u','a','c','p']:
  r=active['bb.d043.'+k+'.'+suffix+'.r1'];need(r['origin']=='editorial_inference' and any('neither is resolved' in u for u in r['uncertainty']),'proof uncertainty')
need('בדמע' in active['bb.d043.moses_tears.c.r1']['content']['proposition'] and 'interpretive gloss' in active['bb.d043.moses_tears.c.r1']['content']['proposition'],'qualified gloss')
need(active['bb.d043.baruch_embedded.a']['content']['role']=='quoted_authority','Baruch role');need(active['bb.d043.moses_embedded.a']['origin']=='editorial_inference','Moses reconstructed role')
for k in ['job_named.a','job_named.u','job_named.c','job_named.p','job_namesq.a','job_namesq.q','job_namesq.u']:need(active['bb.d043.'+k+'.r1']['origin']=='editorial_inference','responder inference')
a1={r['id']:r for r in read(R/'selfaudit.additive.native.json')['records']};a2={r['id']:r for r in read(R/'selfaudit.second.native.json')['records']}
bad=a1['sa.e.reading.rule'];fix=a2['sa.e.reading.rule.fix2'];need(bad['content']['relation']=='answer' and bad['content']['source_id'].startswith('reading.rav.') and bad['content']['target_id'].startswith('reading.q.'),'SA8 original semantic error');need(fix['supersedes']=='sa.e.reading.rule' and fix['content']['relation']=='qualification' and fix['content']['source_id'].startswith('reading.both.') and fix['content']['target_id'].startswith('reading.rav.'),'SA8 corrected direction')
if (O/'CELL_RECHECK_160.json').exists():
 cells=read(O/'CELL_RECHECK_160.json');need(len(cells)==160 and {(c['segment_id'],c['layer']) for c in cells}=={(sid,l) for sid in core for l in native.LAYERS},'160 recheck cells')
 cov={(c['segment_id'],c['layer']):c for c in p['coverage']}
 for c in cells:need(c['producer043_record_ids']==cov[(c['segment_id'],c['layer'])]['record_ids'],'recheck matrix')
 cross=read(O/'CLAIM_CROSSWALK_043.json');need({i for z in cross for i in z['producer_claim_ids']}=={i for i,r in active.items() if r['layer']=='claims' and (i.startswith('bb.d042.') or i.startswith('bb.d043.'))},'71 producer claims')
 need({i for z in cross for i in z['reader_claim_ids']}=={r['id'] for r in read(R/'final.standalone.native.json')['records'] if r['layer']=='claims'},'89 reader claims')
 need({r['id'] for r in read(O/'DELTA_REVIEW_70.json')}=={r['id'] for r in p['records']},'all70delta rows')
if (O/'FREEZE.json').exists():
 for f,h in read(O/'FREEZE.json')['files'].items():need(sha(O/f)==h,'recheck freeze '+f)
print(json.dumps(dict(status='PASS_READ_ONLY_043_RECHECK',full_native_replay='41+042+043 exact bytes',original042_comparison_preserved=True,reader_initial_two_additives_standalone_replayed=True,delta=dict(records=70,revisions=48,additions=22,new_reprise_occurrences=4),active_records=len(active),core_cells=160,coverage_added=0,completed_each_layer=377,next_unprocessed='Bava Batra 15a:16',inherited_prose_scopes=419,schema_permitted_claim_scopes=1,open_tails=state['open_tails'],SA8='Historical first-selfaudit answer-edge error mechanically passed; second additive qualification compatibility-answer to Rav-rule correction present before final. Not currently unresolved.',canonical_writes=0,admission=False,ml_eligible=False),ensure_ascii=False,indent=2))
