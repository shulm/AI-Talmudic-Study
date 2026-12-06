"""Bounded additive detached correction; never submits to canonical production."""
from pathlib import Path
import copy,json,sys
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
O=Path(__file__).parent
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
BASE='13b774a3766f6b05e5f389181b3c07eebd62a4f48698a95c300b80f64a6d20b9'
j,ss=r.load(JOB)
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
assert r.read(JOB/'OWNER.json')==dict(owner='L04/taanit_resume_20261126',epoch=3)
initial=r.read(O/'proposal.json'); state=r.read(O/'detached_snapshot.json')
assert r.sha((O/'proposal.json').read_bytes())=='6c918f77aa1b7d033511933b6000ebc844854bb273bb1b9110a95c5364df430c'
assert r.sha((O/'detached_snapshot.json').read_bytes())=='26db2275428566f821095903922b16503f583f2881ca82770a7a1e19dfc280f8'
rows={x['id']:x for x in initial['records']}; updates={}; additions=[]
def revise(key,**content):
 old='ta.det058.'+key;x=copy.deepcopy(rows[old]);x['id']='ta.det059.'+key;x['supersedes']=old;x['content'].update(content);updates[old]=x;return x
for key in ['voice.no.ranking','voice.forbearance']:
 revise(key+'.a',candidates=['bat qol'])
 revise(key+'.p',holder_candidates=['bat qol'])
for key in ['depth.dry','depth.ordinary','depth.worked']:
 revise(key+'.a',surface='חכמים',role='collective',candidates=['Sages'])
 revise(key+'.p',holder_candidates=['Sages'])
for key in ['ridya.upper','ridya.lower']:revise(key+'.p',holder_candidates=['Ridya'])
for key in ['people.early.praise','people.late.praise']:
 x=revise(key+'.a',surface='העם',role='collective',candidates=['public'])
 x['uncertainty'].append('Collective holder of a narrated supposition; this role does not assert a directly spoken utterance.')
 revise(key+'.p',holder_candidates=['public'])
x=revise('early.master.a',surface='רבו',role='speaker',candidates=['master'])
x['uncertainty'].append('Fictional speaker within the supplied parable; Shmuel HaKatan is its reporter, not this quoted speaker.')
revise('early.master.p',holder_candidates=['master'])
# The reporter is explicit at the preceding event and in the continuing parable.
ix={v['ref']:v for v in ss.values()}
def evidence(ref,quote):
 s=ix['Taanit '+ref];assert s['text'].count(quote)==1;a=s['text'].index(quote)
 return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
additions.append(dict(id='ta.det059.early.master.reporter',layer='attributions',content=dict(surface='שמואל הקטן',role='transmitter',candidates=['Shmuel HaKatan'],scope='ta.det058.early.master',transmission_chain=['Shmuel HaKatan']),evidence=[evidence('25b:12','שמואל הקטן גזר תעניתא'),evidence('25b:13',ix['Taanit 25b:13']['text'])],links=['ta.det058.early.master'],uncertainty=['Reports an illustrative parable; not an actual master-servant incident.'],origin='source_paraphrase'))
revise('nesia.intends.u',textual_voice='anonymous narrative',discourse_role='narrated intention')
x=revise('nesia.intends.a',role='position_holder')
x['uncertainty'].append('סבר לאשלומינהו reports an intended action, not direct speech. Nesia remains the intention holder.')
additions.append(dict(id='ta.det059.nesia.intends.narrator',layer='attributions',content=dict(surface='anonymous narrator',role='anonymous',candidates=[],scope='ta.det059.nesia.intends.u',transmission_chain=[]),evidence=copy.deepcopy(rows['ta.det058.nesia.intends']['evidence']),links=['ta.det059.nesia.intends.u'],uncertainty=['Narrative voice distinguished from the named intention holder.'],origin='source_paraphrase'))
mapping={old:new['id'] for old,new in updates.items()}
# No unchanged record may retain a dependency on a superseded row.
for x in rows.values():
 if x['id'] not in mapping:assert not(set(x['links'])&set(mapping)),x['id']
P={k:initial[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256','owner','epoch','execution']}
P.update(records=list(updates.values())+additions,coverage=copy.deepcopy(initial['coverage']),open_tails=initial['open_tails'])
for cell in P['coverage']:
 cell['record_ids']=[mapping.get(x,x) for x in cell['record_ids']]
 for x in additions:
  if cell['layer']==x['layer'] and any(e['segment_id']==cell['segment_id'] for e in x['evidence']):cell['record_ids'].append(x['id'])
 if any(x in mapping.values() or x in {a['id'] for a in additions} for x in cell['record_ids']):
  cell['rationale']+=' Additive P01/P02/S01 correction: known holders retained; narrated intention distinguished from speech; parable reporter separated from quoted speaker.'
out=r.validate_apply(state,P,ss,j)
assert set(r.report(out,ss)['completed_by_layer'].values())=={741}
out['proposals']=state['proposals']+[r.sha(r.encoded(P))]
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
receipt=dict(status='DETACHED_BOUNDED_REPAIR_NATIVE_PASS_PENDING_RECHECK',findings=['P01','P02','S01'],superseded=len(updates),additions=len(additions),mapping=mapping,initial_proposal_sha256=r.sha((O/'proposal.json').read_bytes()),proposal_sha256=r.sha(r.encoded(P)),detached_snapshot_sha256=r.sha(r.encoded(out)),author_sha256=r.sha(Path(__file__).read_bytes()),core_cells=160,canonical_coverage=721,projected_coverage=741,canonical_writes=0,reader_originals_unchanged=True,retained=['R01','R02','R03','G01','G02','all inherited restrictions'],ml_eligible=False)
if '--verify-only' in sys.argv:
 assert (O/'repair059.json').read_bytes()==r.encoded(P)
 assert (O/'detached059_snapshot.json').read_bytes()==r.encoded(out)
 assert (O/'REPAIR059_FREEZE.json').read_bytes()==r.encoded(receipt)
 print(json.dumps(receipt))
else:
 for name,obj in [('repair059.json',P),('detached059_snapshot.json',out),('REPAIR059_FREEZE.json',receipt)]:r.immutable(O/name,r.encoded(obj))
 print(json.dumps(receipt))
