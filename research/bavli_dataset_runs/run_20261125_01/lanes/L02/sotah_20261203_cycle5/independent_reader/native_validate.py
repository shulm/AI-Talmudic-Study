import json,pathlib,importlib.util,hashlib,copy
O=pathlib.Path(__file__).parent
root=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study/research')
rp=root/'bavli_production_v1/runner.py'
assert hashlib.sha256(rp.read_bytes()).hexdigest()=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
spec=importlib.util.spec_from_file_location('neutral_runner',rp);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
m,rows=r.source('F:/Sefaria-Export-master',root/'bavli_sugya_corpus_v1/source_manifest.json','Sotah')
segments={s['id']:s for s in rows}
p=json.loads((O/'SOURCE_ONLY_ORIGINAL.json').read_text(encoding='utf8'))
j=dict(tractate='Sotah',source_sha256=m['source_sha256'],**r.hashes())
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
try:r.validate_apply(r.empty(),p,segments,j)
except Exception as ex:save('NATIVE_INITIAL_FAILURE.json',{'error':str(ex),'original_preserved':True})
else:raise RuntimeError('Unexpected initial success')
q=copy.deepcopy(p)
byid={a['id']:a for a in q['records']}
struct={a['evidence'][0]['segment_id']:a['id'] for a in q['records'] if a['layer']=='structure'}
events=[]
for a in q['records']:
 if a['layer']=='edges' and a['content']['relation']=='continuation':
  old=copy.deepcopy(a)
  # Native contract reserves continuation for structure, not claim adjacency.
  ids=[struct[byid[a['content'][k]]['evidence'][0]['segment_id']] for k in ['source_id','target_id']]
  a['content']['source_id'],a['content']['target_id']=ids;a['links']=ids
  events.append({'record':a['id'],'before':old,'after':a,'reason':'Native continuation endpoints must be structure; semantic original preserved.'})
q['open_tails']=[a['id'] for a in q['records'] if a['layer']=='structure' and a['content']['boundary']!='closed']
events.append({'field':'open_tails','before':p['open_tails'],'after':q['open_tails'],'reason':'Native field requires open structure IDs; prose notes preserved in original.'})
state=r.validate_apply(r.empty(),q,segments,j)
save('SOURCE_ONLY_NATIVE_ADAPTED.json',q)
save('PRECOMPARATOR_TECHNICAL_EVENTS.json',events)
save('NATIVE_VALIDATION.json',{'pass':True,'method':'validate_apply(empty(), proposal, original source dictionary, scratch contract metadata) in memory','runner_sha256':r.sha(rp.read_bytes()),'source_sha256':m['source_sha256'],'source_manifest_sha256':r.PIN,'proposal_sha256':r.sha((O/'SOURCE_ONLY_NATIVE_ADAPTED.json').read_bytes()),'state_sha256':r.sha(r.encoded(state)),'report':r.report(state,segments),'canonical_read_or_mutated':False,'semantic_certification':False})
save('FINAL_SOURCE_ONLY_FREEZE.json',{'blind_at_freeze':True,'comparator_access':False,'files':{a.name:r.sha(a.read_bytes()) for a in sorted(O.iterdir()) if a.is_file()},'context_core_credit':0})
print(json.dumps({a.name:r.sha(a.read_bytes()) for a in O.glob('*.json')},indent=2))
